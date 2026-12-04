from __future__ import annotations

import uuid
from datetime import date, datetime, time
from decimal import Decimal, ROUND_HALF_UP
from typing import Any, NamedTuple

from sqlalchemy import and_, exists, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.domain.booking_status import BookingStatus
from app.models.booking import Booking
from app.models.coupon import Coupon, UserCoupon
from app.models.seat import Seat
from app.models.user import User
from app.schemas.coupon import (
    AvailableCouponForBookingResponse,
    AvailableCouponsForBookingListResponse,
    CouponResponse,
)


class CouponError(ValueError):
    pass


class CouponNotFoundError(CouponError):
    pass


class CouponUnavailableError(CouponError):
    pass


class CouponAlreadyClaimedError(CouponError):
    pass


class CouponNotEligibleError(CouponError):
    pass


NEW_USER_COUPON_NAME = "新用户首单立减10"


class BookingCouponCalculation(NamedTuple):
    original_price: Decimal
    discount_amount: Decimal
    payable_amount: Decimal
    user_coupon: UserCoupon


from app.utils.timezone import CHINA_TIMEZONE


def _now() -> datetime:
    return datetime.now(CHINA_TIMEZONE)


def _now_for_db() -> datetime:
    return _now().replace(tzinfo=None)


def _ensure_aware(value: datetime) -> datetime:
    if value.tzinfo is None:
        return value.replace(tzinfo=CHINA_TIMEZONE)
    return value.astimezone(CHINA_TIMEZONE)


def _money(value: Decimal | float | int | str) -> Decimal:
    return Decimal(str(value)).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)


def _calculate_hours(start_time: time, end_time: time) -> Decimal:
    start_seconds = start_time.hour * 3600 + start_time.minute * 60 + start_time.second
    end_seconds = end_time.hour * 3600 + end_time.minute * 60 + end_time.second
    hours = Decimal(end_seconds - start_seconds) / Decimal(3600)
    return hours.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)


def _calculate_original_price(price_per_hour: Decimal, start_time: time, end_time: time) -> Decimal:
    return _money(Decimal(str(price_per_hour)) * _calculate_hours(start_time, end_time))


def calculate_original_price(price_per_hour: Decimal, start_time: time, end_time: time) -> Decimal:
    return _calculate_original_price(price_per_hour, start_time, end_time)


def _get_coupon_status(user_coupon: UserCoupon, coupon: Coupon, now: datetime | None = None) -> str:
    if user_coupon.status == "used":
        return "used"
    if not coupon.is_active:
        return "expired"
    now = _ensure_aware(now or _now())
    valid_from = _ensure_aware(coupon.valid_from)
    expires_at = _ensure_aware(coupon.expires_at)
    if valid_from > now or expires_at < now:
        return "expired"
    return "available"


def _calc_discount(coupon: Coupon, original_price: Decimal) -> Decimal:
    original_price = _money(original_price)
    if coupon.type == "amount_off":
        discount = Decimal(str(coupon.discount_amount or 0))
    elif coupon.type == "threshold_amount_off":
        if original_price < Decimal(str(coupon.min_order_amount or 0)):
            return Decimal("0.00")
        discount = Decimal(str(coupon.discount_amount or 0))
    elif coupon.type == "percentage_off":
        percent = Decimal(str(coupon.discount_percent or 100))
        discount = original_price * (Decimal("100") - percent) / Decimal("100")
    else:
        raise CouponUnavailableError("不支持的卡券类型")
    discount = min(_money(discount), original_price)
    return _money(discount)


def _calc_display_discount(coupon: Coupon, original_price: Decimal) -> Decimal:
    """展示用减额：不校验满减门槛，门槛由前端按订单金额重新判定。"""
    if coupon.type in ("amount_off", "threshold_amount_off"):
        discount = Decimal(str(coupon.discount_amount or 0))
    elif coupon.type == "percentage_off":
        percent = Decimal(str(coupon.discount_percent if coupon.discount_percent is not None else 100))
        discount = _money(original_price) * (Decimal("100") - percent) / Decimal("100")
    else:
        return Decimal("0.00")
    discount = _money(discount)
    if original_price > Decimal("0.00"):
        discount = min(discount, _money(original_price))
    return discount


async def _load_user_coupons(db: AsyncSession, user_id: str) -> list[tuple[UserCoupon, Coupon]]:
    result = await db.execute(
        select(UserCoupon, Coupon)
        .join(Coupon, Coupon.id == UserCoupon.coupon_id)
        .where(UserCoupon.user_id == user_id)
        .order_by(UserCoupon.id.asc())
    )
    return list(result.all())


async def _load_user(db: AsyncSession, user_id: str | uuid.UUID) -> User | None:
    try:
        normalized_user_id = uuid.UUID(str(user_id))
    except (TypeError, ValueError):
        return None
    return await db.get(User, normalized_user_id)


def _to_response(user_coupon: UserCoupon, coupon: Coupon, now: datetime | None = None) -> CouponResponse:
    status = _get_coupon_status(user_coupon, coupon, now=now)
    return CouponResponse(
        id=user_coupon.id,
        coupon_id=coupon.id,
        name=coupon.name,
        description=coupon.description,
        type=coupon.type,
        scope=coupon.scope,
        status=status,
        discount_amount=coupon.discount_amount,
        discount_percent=coupon.discount_percent,
        min_order_amount=_money(coupon.min_order_amount),
        valid_from=_ensure_aware(coupon.valid_from),
        expires_at=_ensure_aware(coupon.expires_at),
        used_at=user_coupon.used_at,
        used_booking_id=user_coupon.used_booking_id,
        seat_zone=coupon.seat_zone,
        source_type=user_coupon.source_type,
        source_activity_id=user_coupon.source_activity_id,
        source_activity_coupon_id=user_coupon.source_activity_coupon_id,
    )


async def list_user_coupons(
    db: AsyncSession,
    user_id: str | uuid.UUID,
    status: str | None = None,
) -> list[CouponResponse]:
    rows = await _load_user_coupons(db, str(user_id))
    user = await _load_user(db, user_id)
    now = _now()
    items: list[CouponResponse] = []
    for user_coupon, coupon in rows:
        if not _check_scope(user, coupon):
            continue
        item = _to_response(user_coupon, coupon, now=now)
        if status is None or item.status == status:
            items.append(item)
    return items


async def _lock_user_for_claim(db: AsyncSession, user_id: str | uuid.UUID) -> User:
    normalized_user_id = uuid.UUID(str(user_id))
    user_result = await db.execute(
        select(User).where(User.id == normalized_user_id).with_for_update()
    )
    user = user_result.scalar_one_or_none()
    if user is None:
        raise CouponNotFoundError("用户不存在")
    return user


async def _issue_coupon(
    db: AsyncSession, user: User, coupon: Coupon | None, source_type: str
) -> CouponResponse:
    now = _now()
    if coupon is None or not coupon.is_active:
        raise CouponUnavailableError("活动暂未开放")
    if _ensure_aware(coupon.valid_from) > now:
        raise CouponUnavailableError("活动暂未开放")
    if _ensure_aware(coupon.expires_at) < now:
        raise CouponUnavailableError("活动已结束")

    has_history = await _has_booking_history(db, str(user.id))
    if not _check_scope(user, coupon, has_prior_bookings=has_history):
        raise CouponNotEligibleError(
            "仅限新用户领取" if coupon.scope == "first_booking" else "仅限VIP会员领取"
        )

    existing = await db.scalar(
        select(UserCoupon).where(
            UserCoupon.user_id == str(user.id),
            UserCoupon.coupon_id == coupon.id,
        )
    )
    if existing is not None:
        raise CouponAlreadyClaimedError("您已领取过该优惠券")

    user_coupon = UserCoupon(
        user_id=str(user.id),
        coupon_id=coupon.id,
        status="available",
        source_type=source_type,
    )
    db.add(user_coupon)
    await db.flush()
    return _to_response(user_coupon, coupon, now=now)


async def claim_coupon(
    db: AsyncSession, user_id: str | uuid.UUID, coupon_id: int
) -> CouponResponse:
    user = await _lock_user_for_claim(db, user_id)
    coupon = await db.get(Coupon, coupon_id)
    return await _issue_coupon(db, user, coupon, "banner")


async def claim_new_user_coupon(
    db: AsyncSession, user_id: str | uuid.UUID
) -> CouponResponse:
    user = await _lock_user_for_claim(db, user_id)
    coupon = await db.scalar(
        select(Coupon).where(Coupon.name == NEW_USER_COUPON_NAME)
    )
    return await _issue_coupon(db, user, coupon, "new_user_banner")


async def _has_booking_history(db: AsyncSession, user_id: str) -> bool:
    statement = select(
        exists().where(
            Booking.user_id == user_id,
            Booking.status.in_([BookingStatus.IN_PROGRESS.value, BookingStatus.COMPLETED.value]),
        )
    )
    return bool(await db.scalar(statement))


def _check_scope(user: Any, coupon: Coupon, has_prior_bookings: bool = False) -> bool:
    """统一校验卡券适用范围。座位区域由预约查询携带 seat 后单独判断。"""
    if coupon.scope == "all":
        return True
    if coupon.scope == "first_booking":
        return not has_prior_bookings
    if coupon.scope == "vip_only":
        return getattr(user, "membership_level", "none") in ("vip", "svip")
    if coupon.scope == "seat_zone":
        return True
    raise CouponUnavailableError("不支持的适用范围")


def _scope_allows(user: Any, coupon: Coupon, seat: Seat, has_history: bool) -> bool:
    if not _check_scope(user, coupon, has_prior_bookings=has_history):
        return False
    if coupon.scope == "seat_zone":
        return coupon.seat_zone == seat.zone
    return True


async def list_available_coupons_for_booking(
    db: AsyncSession,
    user_id: str | uuid.UUID,
    *,
    seat_id: int | None = None,
    date: date | None = None,
    start_time: time | None = None,
    end_time: time | None = None,
    course_id: int | None = None,
    booking_type: str | None = None,
) -> AvailableCouponsForBookingListResponse:
    # 座位预约场景
    if seat_id is not None:
        seat_result = await db.execute(select(Seat).where(Seat.id == seat_id))
        seat = seat_result.scalar_one_or_none()
        if seat is None:
            raise CouponNotFoundError("座位不存在")
        original_price = _calculate_original_price(Decimal(str(seat.price_per_hour)), start_time, end_time)
    # 课程预约场景
    elif course_id is not None:
        from app.models.course import Course
        from app.models.course_schedule import CourseSchedule
        from sqlalchemy import and_

        # 同一课程可能存在多条排课（固定班课 + 多个定制排课），
        # 按预约类型选择对应排课，避免多行报错；取最早创建的一条保证价格稳定
        sched_type = "custom" if booking_type == "custom" else "fixed"
        result = await db.execute(
            select(Course, CourseSchedule)
            .outerjoin(
                CourseSchedule,
                and_(
                    Course.id == CourseSchedule.course_id,
                    CourseSchedule.schedule_type == sched_type,
                ),
            )
            .where(Course.id == course_id)
            .order_by(CourseSchedule.created_at.asc())
        )
        row = result.first()
        if row is None:
            raise CouponNotFoundError("课程不存在")
        course, schedule = row
        # 课程价格作为原价（单课时价格，前端会根据选择课时数计算总价）
        # 定制预约使用定制单价，固定班课使用班课单价；无匹配排课时回退到另一类型
        if schedule:
            price_value = (
                schedule.custom_price if sched_type == "custom" else schedule.price
            )
            if price_value is None or float(price_value) <= 0:
                price_value = schedule.price if sched_type == "custom" else schedule.custom_price
            original_price = Decimal(str(price_value or "0"))
        else:
            original_price = Decimal("0")
        seat = None  # 课程预约无座位
    else:
        raise CouponError("缺少必要参数：seat_id 或 course_id")

    has_history = await _has_booking_history(db, str(user_id))
    user = await _load_user(db, user_id)
    rows = await _load_user_coupons(db, str(user_id))
    now = _now()

    items: list[AvailableCouponForBookingResponse] = []
    for user_coupon, coupon in rows:
        if not coupon.is_active:
            continue
        status = _get_coupon_status(user_coupon, coupon, now=now)
        # 过期、未生效、已使用的券不进入选择列表；门槛等软条件由前端按订单金额判定
        if status != "available":
            continue
        # 可用券全部返回，当前订单不满足的灰显并展示原因
        selectable = True
        unavailable_reason = None
        if coupon.scope == "seat_zone" and seat is None:
            selectable = False
            unavailable_reason = "仅限座位预约使用"
        elif coupon.scope == "seat_zone" and coupon.seat_zone != seat.zone:
            selectable = False
            unavailable_reason = "仅限指定区域座位"
        elif coupon.scope in ("first_booking", "vip_only") and not _check_scope(
            user, coupon, has_prior_bookings=has_history
        ):
            selectable = False
            unavailable_reason = (
                "仅限首单用户" if coupon.scope == "first_booking" else "仅限VIP会员"
            )
        discount_amount = _calc_display_discount(coupon, original_price)
        payable_amount = _money(max(original_price - discount_amount, Decimal("0.00")))
        items.append(
            AvailableCouponForBookingResponse(
                id=user_coupon.id,
                coupon_id=coupon.id,
                name=coupon.name,
                description=coupon.description,
                type=coupon.type,
                scope=coupon.scope,
                status=status,
                discount_amount=discount_amount,
                discount_percent=coupon.discount_percent,
                min_order_amount=_money(coupon.min_order_amount),
                valid_from=_ensure_aware(coupon.valid_from),
                expires_at=_ensure_aware(coupon.expires_at),
                used_at=user_coupon.used_at,
                used_booking_id=user_coupon.used_booking_id,
                seat_zone=coupon.seat_zone,
                source_type=user_coupon.source_type,
                source_activity_id=user_coupon.source_activity_id,
                source_activity_coupon_id=user_coupon.source_activity_coupon_id,
                payable_amount=payable_amount,
                selectable=selectable,
                unavailable_reason=unavailable_reason,
            )
        )

    return AvailableCouponsForBookingListResponse(original_price=original_price, items=items)


async def validate_coupon_for_booking(
    db: AsyncSession,
    user_id: str | uuid.UUID,
    user_coupon_id: int,
    seat: Seat,
    start_time: time,
    end_time: time,
) -> BookingCouponCalculation:
    result = await db.execute(
        select(UserCoupon, Coupon)
        .join(Coupon, Coupon.id == UserCoupon.coupon_id)
        .where(UserCoupon.id == user_coupon_id)
        .with_for_update()
    )
    row = result.one_or_none()
    if row is None:
        raise CouponUnavailableError("卡券不可用")

    user_coupon, coupon = row
    original_price = _calculate_original_price(
        Decimal(str(seat.price_per_hour)), start_time, end_time
    )

    if user_coupon.user_id != str(user_id):
        raise CouponUnavailableError("卡券不可用")
    if not coupon.is_active:
        raise CouponUnavailableError("卡券不可用")
    if _get_coupon_status(user_coupon, coupon) != "available":
        raise CouponUnavailableError("卡券不可用")

    has_history = await _has_booking_history(db, str(user_id))
    user = await _load_user(db, user_id)
    if not _scope_allows(user, coupon, seat, has_history):
        raise CouponUnavailableError("卡券不可用")

    discount_amount = _calc_discount(coupon, original_price)
    if discount_amount <= Decimal("0.00"):
        raise CouponUnavailableError("卡券不可用")

    payable_amount = _money(original_price - discount_amount)
    return BookingCouponCalculation(
        original_price=original_price,
        discount_amount=discount_amount,
        payable_amount=payable_amount,
        user_coupon=user_coupon,
    )


def mark_coupon_used(user_coupon: UserCoupon, booking_id: int) -> None:
    user_coupon.status = "used"
    user_coupon.used_booking_id = booking_id
    user_coupon.used_at = _now_for_db()


async def restore_user_coupon_for_booking(db: AsyncSession, booking: Booking) -> None:
    if booking.coupon_id is None:
        return

    result = await db.execute(select(UserCoupon).where(UserCoupon.id == booking.coupon_id))
    user_coupon = result.scalar_one_or_none()
    if user_coupon is None or user_coupon.used_booking_id != booking.id:
        return

    user_coupon.status = "available"
    user_coupon.used_booking_id = None
    user_coupon.used_at = None
