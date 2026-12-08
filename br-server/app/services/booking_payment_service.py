"""Booking direct payment orchestration."""

from __future__ import annotations

import inspect
import uuid
from datetime import datetime
from decimal import Decimal
from typing import Any

from sqlalchemy import or_, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import settings
from app.domain.booking_status import BookingStatus, resolve_course_status, resolve_seat_status
from app.domain.payment_rules import (
    PAYMENT_QUERY_DELAYS,
    is_failed_trade_state,
    is_pending_trade_state,
    money_to_cents,
    next_payment_check_delay,
)
from app.models.booking import Booking
from app.models.course import Course
from app.models.seat import Seat
from app.models.study_room import StudyRoom
from app.models.user import User
from app.schemas.booking import PaymentStatusResponse
from app.services import coupon_service, points_service
from app.services.notification_service import NotificationService
from app.services.wechat_pay_client import (
    WechatPayConfigError,
    WechatPayDecryptError,
    WechatPayRequestError,
    WechatPaySignatureError,
)
from app.utils.timezone import booking_now


class BookingPaymentError(ValueError):
    """Base exception for booking payment operations."""

    @property
    def detail(self) -> str:
        return str(self)


class PaymentProviderUnavailableError(BookingPaymentError):
    pass


class WechatOpenIdRequiredError(BookingPaymentError):
    pass


class BookingPaymentNotFoundError(BookingPaymentError):
    pass


class InvalidBookingPaymentCallbackError(BookingPaymentError):
    pass


class BookingPaymentSignatureError(BookingPaymentError):
    pass


class BookingPaymentAlreadyProcessedError(BookingPaymentError):
    pass


class BookingPaymentService:
    """Service for booking WeChat payment creation and callbacks."""

    def __init__(
        self,
        db: AsyncSession,
        *,
        wechat_client: Any | None,
        config=settings,
    ) -> None:
        self._db = db
        self._wechat_client = wechat_client
        self._config = config

    async def create_booking_payment(
        self,
        booking: Booking,
        user: User,
    ) -> dict[str, str]:
        """Create a WeChat JSAPI payment order for a pending booking."""
        if self._wechat_client is None:
            raise PaymentProviderUnavailableError("WeChat Pay is disabled or misconfigured")
        if not getattr(user, "wechat_openid", None):
            raise WechatOpenIdRequiredError("WeChat OpenID is required")

        description = await self._build_description(booking)
        out_trade_no = self._booking_out_trade_no(booking.id)
        notify_url = (
            getattr(self._config, "WECHAT_PAY_BOOKING_NOTIFY_URL", "")
            or getattr(self._config, "WECHAT_PAY_NOTIFY_URL", "")
        )
        try:
            prepay_id = await self._wechat_client.create_jsapi_prepay(
                openid=user.wechat_openid,
                out_trade_no=out_trade_no,
                amount_cents=self._decimal_to_cents(Decimal(str(booking.total_price))),
                description=description,
                notify_url=notify_url,
            )
            payment_params = self._wechat_client.build_jsapi_payment_params(prepay_id)
            if inspect.isawaitable(payment_params):
                payment_params = await payment_params
        except (WechatPayConfigError, WechatPayRequestError) as exc:
            raise PaymentProviderUnavailableError(str(exc)) from exc

        booking.prepay_id = prepay_id
        booking.payment_check_count = 0
        booking.next_payment_check_at = datetime.now() + PAYMENT_QUERY_DELAYS[0]
        await self._db.flush()
        return payment_params

    async def process_wechat_notify(
        self,
        *,
        headers: dict[str, str],
        body: bytes,
    ) -> dict[str, str]:
        """Verify a WeChat callback and mark a booking payment as paid once."""
        if self._wechat_client is None:
            raise PaymentProviderUnavailableError("WeChat Pay is disabled or misconfigured")

        try:
            notify = await self._wechat_client.verify_and_decrypt_notify(headers, body)
        except WechatPaySignatureError as exc:
            raise BookingPaymentSignatureError(
                "WeChat Pay callback verification failed"
            ) from exc
        except WechatPayDecryptError as exc:
            raise InvalidBookingPaymentCallbackError(
                "Malformed WeChat Pay callback"
            ) from exc

        if hasattr(notify, "model_dump"):
            notify = notify.model_dump()

        self._validate_notify_payload(notify)
        booking_id = self._parse_booking_out_trade_no(notify["out_trade_no"])
        result = await self._db.execute(
            select(Booking).where(Booking.id == booking_id).with_for_update()
        )
        booking = result.scalar_one_or_none()
        if booking is None:
            raise BookingPaymentNotFoundError("Booking payment not found")

        expected_cents = self._decimal_to_cents(Decimal(str(booking.total_price)))
        paid_cents = int(notify.get("amount", {}).get("total", -1))
        if paid_cents != expected_cents:
            raise InvalidBookingPaymentCallbackError("WeChat Pay amount mismatch")

        if booking.payment_status == "paid":
            return {"code": "SUCCESS", "message": "success"}
        if booking.payment_status != "pending":
            raise BookingPaymentAlreadyProcessedError("Booking payment already processed")

        # 课程预约根据开课日期决定状态：已开课 → confirmed，未开课 → pending；
        # 定制订单保持待确认状态，开课口径在管理员确认时才回写生效，且待确认订单可取消退款，
        # 不应被支付回调提前推进状态；座位预约直接按 _determine_course_booking_status 判断
        if booking.status == "pending_confirm":
            paid_status = "pending_confirm"
        else:
            paid_status = await self._determine_course_booking_status(booking)
        booking.status = paid_status
        booking.payment_status = "paid"
        booking.transaction_id = notify.get("transaction_id")
        booking.paid_at = self._parse_wechat_success_time(notify.get("success_time")) or datetime.now()
        booking.next_payment_check_at = None
        await self._db.flush()
        await NotificationService(self._db).notify_booking_paid(booking)
        return {"code": "SUCCESS", "message": "success"}

    async def reconcile_pending_payments(self, *, now: datetime | None = None) -> int:
        """Query due pending WeChat bookings and advance their payment state."""
        if self._wechat_client is None:
            raise PaymentProviderUnavailableError("WeChat Pay is disabled or misconfigured")

        now = now or datetime.now()
        result = await self._db.execute(
            select(Booking)
            .where(
                Booking.status == BookingStatus.PENDING_START.value,
                Booking.payment_status == "pending",
                Booking.payment_provider == "wechat",
                or_(
                    Booking.next_payment_check_at.is_(None),
                    Booking.next_payment_check_at <= now,
                ),
            )
            .with_for_update()
        )
        bookings = result.scalars().all()

        for booking in bookings:
            trade = await self._wechat_client.query_order(
                self._booking_out_trade_no(booking.id)
            )
            await self._apply_query_result(booking, trade, now)

        await self._db.flush()
        return len(bookings)

    async def query_payment_status(
        self,
        booking_id: int,
        user_id: uuid.UUID,
    ) -> PaymentStatusResponse:
        result = await self._db.execute(
            select(Booking).where(
                Booking.id == booking_id,
                Booking.user_id == str(user_id),
            )
        )
        booking = result.scalar_one_or_none()
        if booking is None:
            raise BookingPaymentNotFoundError("Booking payment not found")

        return PaymentStatusResponse(
            booking_id=booking.id,
            payment_status=booking.payment_status,
            paid_at=booking.paid_at,
            transaction_id=booking.transaction_id,
        )

    async def _build_description(self, booking: Booking) -> str:
        if booking.booking_type == "course" or booking.seat_id is None:
            course_name = None
            if booking.course_id:
                course_name = (
                    await self._db.execute(
                        select(Course.name).where(Course.id == booking.course_id)
                    )
                ).scalar_one_or_none()
            return f"{course_name or '课程'} 课程预约"[:127]

        seat_result = await self._db.execute(select(Seat).where(Seat.id == booking.seat_id))
        seat = seat_result.scalar_one()
        room_result = await self._db.execute(select(StudyRoom).where(StudyRoom.id == booking.room_id))
        room = room_result.scalar_one()
        return (
            f"{room.name} {seat.seat_number} {booking.date.isoformat()} "
            f"{booking.start_time.strftime('%H:%M')}-{booking.end_time.strftime('%H:%M')}"
        )[:127]

    def _validate_notify_payload(self, notify: dict[str, Any]) -> None:
        if notify.get("trade_state") != "SUCCESS":
            raise InvalidBookingPaymentCallbackError("WeChat Pay trade state is not SUCCESS")
        if notify.get("amount", {}).get("currency") != "CNY":
            raise InvalidBookingPaymentCallbackError("WeChat Pay currency mismatch")

        expected_appid = getattr(self._config, "WECHAT_PAY_APPID", "")
        if expected_appid and notify.get("appid") != expected_appid:
            raise InvalidBookingPaymentCallbackError("WeChat Pay appid mismatch")

        expected_mchid = getattr(self._config, "WECHAT_PAY_MCHID", "")
        if expected_mchid and notify.get("mchid") != expected_mchid:
            raise InvalidBookingPaymentCallbackError("WeChat Pay mchid mismatch")

        if not notify.get("out_trade_no") or not notify.get("transaction_id"):
            raise InvalidBookingPaymentCallbackError("WeChat Pay callback missing fields")

    def _parse_booking_out_trade_no(self, value: str) -> int:
        prefix = "BK-"
        if not value.startswith(prefix):
            raise InvalidBookingPaymentCallbackError("Invalid booking payment order")
        try:
            return int(value[len(prefix):])
        except ValueError as exc:
            raise InvalidBookingPaymentCallbackError("Invalid booking payment order") from exc

    def _booking_out_trade_no(self, booking_id: int) -> str:
        return f"BK-{booking_id:03d}"

    def _parse_wechat_success_time(self, value: str | None) -> datetime | None:
        if not value:
            return None
        parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
        return parsed.replace(tzinfo=None)

    async def _determine_course_booking_status(self, booking: Booking) -> str:
        """课程预约按开课日期、座位预约按时段开始时间返回状态（分派领域纯函数）。

        课程（开课日期取第一课时，下单时已回写至 booking.date）:
          first_lesson_date <= today → IN_PROGRESS("in_progress")；> today → PENDING_START("pending_start")；None → IN_PROGRESS
        线上视频订单支付成功即已完成，不按开课日期推进
        座位:
          now >= date+start_time → IN_PROGRESS；< → PENDING_START；date/start_time 为 None → IN_PROGRESS
        """
        if booking.course_id:
            if getattr(booking, "schedule_type", None) == "video":
                return BookingStatus.COMPLETED.value
            return resolve_course_status(
                today=booking_now(settings.BOOKING_TIMEZONE).date(),
                first_lesson_date=booking.date,
            ).value
        return resolve_seat_status(
            now=booking_now(settings.BOOKING_TIMEZONE),
            booking_date=booking.date,
            start_time=booking.start_time,
        ).value

    def _decimal_to_cents(self, value: Decimal) -> int:
        return money_to_cents(value)

    async def _apply_query_result(
        self,
        booking: Booking,
        trade: dict[str, Any],
        now: datetime,
    ) -> None:
        trade_state = trade.get("trade_state")
        if trade_state == "SUCCESS":
            expected_cents = self._decimal_to_cents(Decimal(str(booking.total_price)))
            paid_cents = int(trade.get("amount", {}).get("total", -1))
            if paid_cents != expected_cents:
                raise InvalidBookingPaymentCallbackError("WeChat Pay amount mismatch")
            paid_status = await self._determine_course_booking_status(booking)
            booking.status = paid_status
            booking.payment_status = "paid"
            booking.transaction_id = trade.get("transaction_id")
            booking.paid_at = self._parse_wechat_success_time(trade.get("success_time")) or now
            booking.next_payment_check_at = None
            await self._db.flush()
            await NotificationService(self._db).notify_booking_paid(booking)
            return

        booking.payment_check_count = int(booking.payment_check_count or 0) + 1
        next_delay = next_payment_check_delay(booking.payment_check_count)
        if is_failed_trade_state(trade_state) or next_delay is None:
            booking.status = "cancelled"
            booking.payment_status = "failed"
            booking.next_payment_check_at = None
            await coupon_service.restore_user_coupon_for_booking(self._db, booking)
            await points_service.restore_points_for_booking(self._db, booking)
            return

        if is_pending_trade_state(trade_state) or not trade_state:
            booking.next_payment_check_at = now + next_delay
            return

        booking.status = "cancelled"
        booking.payment_status = "failed"
        booking.next_payment_check_at = None
        await coupon_service.restore_user_coupon_for_booking(self._db, booking)
        await points_service.restore_points_for_booking(self._db, booking)
