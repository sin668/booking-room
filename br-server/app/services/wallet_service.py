"""Wallet recharge and balance management service."""

from __future__ import annotations

import inspect
import uuid
from datetime import datetime, timedelta
from decimal import Decimal, ROUND_HALF_UP
from typing import Any, NamedTuple

from sqlalchemy import func, select, text
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import Settings
from app.domain.wallet_rules import (
    transaction_completed_at,
    transaction_direction,
    transaction_title,
)
from app.models.booking import Booking
from app.models.coupon import Coupon, UserCoupon
from app.models.course import Course
from app.models.study_room import StudyRoom
from app.models.user import User
from app.models.wallet import WalletTransaction
from app.repositories.wallet_repository import WalletRepository
from app.schemas.wallet import (
    AdminWalletStatisticsResponse,
    AdminWalletTransactionListResponse,
    AdminWalletTransactionResponse,
    BalanceResponse,
    PromoCodeResponse,
    RechargeOrderResponse,
    RechargeResponse,
    WalletTransactionListResponse,
    WalletTransactionResponse,
    WalletTransactionType,
)
from app.services.data_scope import wallet_scope_condition
from app.services.wechat_pay_client import (
    WechatPayConfigError,
    WechatPayDecryptError,
    WechatPayRequestError,
    WechatPaySignatureError,
)


class WalletServiceError(Exception):
    """Base exception for wallet service domain errors."""

    def __init__(self, detail: str) -> None:
        self.detail = detail
        super().__init__(detail)


class UserNotFoundError(WalletServiceError):
    pass


class OrderNotFoundError(WalletServiceError):
    pass


class OrderAlreadyProcessedError(WalletServiceError):
    pass


class InvalidPromoCodeError(WalletServiceError):
    pass


class UnsupportedPaymentMethodError(WalletServiceError):
    pass


class PaymentProviderUnavailableError(WalletServiceError):
    pass


class InvalidPaymentCallbackError(WalletServiceError):
    pass


class PaymentSignatureError(WalletServiceError):
    pass


class SimulatedPaymentDisabledError(WalletServiceError):
    pass


class WechatOpenIdRequiredError(WalletServiceError):
    pass


def _transaction_title(transaction_type: str, status: str) -> str:
    """获取交易标题."""
    return transaction_title(transaction_type, status)


def _transaction_direction(transaction_type: str) -> str:
    """获取交易方向."""
    return transaction_direction(transaction_type)


def _admin_wallet_base_conditions() -> list:
    """管理端钱包流水默认不展示待处理记录."""
    return [WalletTransaction.status != "pending"]


def _wallet_scope_joins(stmt):
    """钱包归属过滤所需的 outerjoin：交易→预约→课程/学习室."""
    return (
        stmt.outerjoin(Booking, WalletTransaction.booking_id == Booking.id)
        .outerjoin(Course, Booking.course_id == Course.id)
        .outerjoin(StudyRoom, Booking.room_id == StudyRoom.id)
    )


async def _wallet_user_info_map(db: AsyncSession, user_ids) -> dict[str, tuple]:
    """按 user_id（字符串）批量取昵称/手机号，UUID 类型感知绑定，跨数据库一致."""
    valid: list[uuid.UUID] = []
    for uid in user_ids:
        try:
            valid.append(uuid.UUID(uid))
        except (ValueError, AttributeError, TypeError):
            continue
    if not valid:
        return {}
    result = await db.execute(
        select(User.id, User.nickname, User.phone).where(User.id.in_(valid))
    )
    return {str(row[0]): (row[1], row[2]) for row in result.all()}


def _transaction_completed_at(transaction: WalletTransaction) -> datetime | None:
    """获取交易完成时间."""
    return transaction_completed_at(transaction)


class VipUpgradeResult(NamedTuple):
    upgraded: bool
    user: Any
    vip_coupon: UserCoupon | None


from app.utils.timezone import CHINA_TIMEZONE


def _now_for_coupon_db() -> datetime:
    return datetime.now(CHINA_TIMEZONE).replace(tzinfo=None)


def _recharge_tier_bonus(amount: Decimal) -> Decimal:
    if amount >= Decimal("500"):
        return Decimal("30.00")
    if amount >= Decimal("200"):
        return Decimal("10.00")
    return Decimal("0.00")


class WalletService:
    def __init__(
        self,
        db: AsyncSession,
        redis,
        config: Settings,
        wechat_client: Any | None = None,
    ) -> None:
        self._db = db
        self._redis = redis
        self._config = config
        self._wechat_client = wechat_client
        self._wallet_repository = WalletRepository(db)

    async def get_balance(self, user_id: uuid.UUID) -> BalanceResponse:
        """Get user's current balance and total recharged amount."""
        stmt = select(User).where(User.id == user_id)
        result = await self._db.execute(stmt)
        user = result.scalar_one_or_none()
        if not user:
            raise UserNotFoundError("User not found")

        total_stmt = select(func.coalesce(func.sum(WalletTransaction.amount), 0)).where(
            WalletTransaction.user_id == str(user_id),
            WalletTransaction.type == "recharge",
            WalletTransaction.status == "completed",
        )
        total_result = await self._db.execute(total_stmt)
        total_recharged = total_result.scalar_one()

        return BalanceResponse(
            balance=user.balance,
            total_recharged=Decimal(str(total_recharged)),
        )

    async def list_transactions(
        self,
        user_id: uuid.UUID,
        page: int,
        page_size: int,
        type: WalletTransactionType,
    ) -> WalletTransactionListResponse:
        """Return a page of user-owned wallet transactions."""
        conditions = [WalletTransaction.user_id == str(user_id)]
        if type != "all":
            conditions.append(WalletTransaction.type == type)

        total_stmt = (
            select(func.count())
            .select_from(WalletTransaction)
            .where(*conditions)
        )
        total_result = await self._db.execute(total_stmt)
        total = int(total_result.scalar_one() or 0)

        offset = (page - 1) * page_size
        stmt = (
            select(WalletTransaction)
            .where(*conditions)
            .order_by(WalletTransaction.created_at.desc(), WalletTransaction.id.desc())
            .offset(offset)
            .limit(page_size)
        )
        result = await self._db.execute(stmt)
        transactions = result.scalars().all()

        return WalletTransactionListResponse(
            items=[
                self._transaction_list_payload(transaction)
                for transaction in transactions
            ],
            total=total,
            page=page,
            page_size=page_size,
            has_more=offset + len(transactions) < total,
        )

    async def create_recharge_order(
        self,
        user_id: uuid.UUID,
        amount: float,
        payment_method: str,
        promo_code: str | None = None,
    ) -> RechargeResponse:
        """Create a pending WeChat JSAPI recharge order."""
        if payment_method == "alipay":
            raise UnsupportedPaymentMethodError("Alipay is not implemented")
        if payment_method != "wechat":
            raise UnsupportedPaymentMethodError("Unsupported payment method")
        if self._wechat_client is None:
            raise PaymentProviderUnavailableError(
                "WeChat Pay is disabled or misconfigured"
            )

        stmt = select(User).where(User.id == user_id)
        result = await self._db.execute(stmt)
        user = result.scalar_one_or_none()
        if not user:
            raise UserNotFoundError("User not found")
        if not getattr(user, "wechat_openid", None):
            raise WechatOpenIdRequiredError("WeChat OpenID is required")

        amount_decimal = Decimal(str(amount)).quantize(Decimal("0.01"))
        bonus_amount = Decimal("0")
        promo_code_id = None
        if promo_code:
            bonus_amount, promo_code_id = await self._validate_promo_code(
                promo_code, amount
            )
        bonus_amount = max(bonus_amount, _recharge_tier_bonus(amount_decimal))

        transaction = await self._wallet_repository.create_transaction(
            user_id=str(user_id),
            transaction_type="recharge",
            amount=amount_decimal,
            bonus_amount=bonus_amount,
            order_id=str(uuid.uuid4()),
            status="pending",
            promo_code_id=promo_code_id,
            payment_method=payment_method,
        )
        self._set_payment_attr(transaction, "payment_provider", "wechat")
        self._set_payment_attr(transaction, "payment_status", "pending")

        try:
            prepay_id = await self._wechat_client.create_jsapi_prepay(
                openid=user.wechat_openid,
                out_trade_no=transaction.order_id[:32],
                amount_cents=self._decimal_to_cents(transaction.amount),
                description="Wallet recharge",
                notify_url=getattr(self._config, "WECHAT_PAY_NOTIFY_URL", ""),
            )
            payment_params = self._wechat_client.build_jsapi_payment_params(prepay_id)
        except (WechatPayConfigError, WechatPayRequestError) as exc:
            raise PaymentProviderUnavailableError(str(exc)) from exc
        if inspect.isawaitable(payment_params):
            payment_params = await payment_params

        self._set_payment_attr(transaction, "prepay_id", prepay_id)

        return self._transaction_payload(
            transaction,
            payment_provider="wechat",
            payment_status="pending",
            payment_params=payment_params,
        )

    async def get_recharge_order(
        self,
        order_id: uuid.UUID,
        user_id: uuid.UUID,
    ) -> RechargeOrderResponse:
        """Return a user-owned recharge order."""
        stmt = select(WalletTransaction).where(
            WalletTransaction.order_id == str(order_id),
            WalletTransaction.user_id == str(user_id),
        )
        result = await self._db.execute(stmt)
        transaction = result.scalar_one_or_none()
        if not transaction:
            raise OrderNotFoundError("Order not found")

        return self._transaction_payload(transaction)

    async def handle_wechat_notify(
        self,
        headers: dict[str, str],
        body: bytes,
    ) -> dict[str, str]:
        """Verify a WeChat Pay callback and credit the wallet exactly once."""
        if self._wechat_client is None:
            raise PaymentProviderUnavailableError(
                "WeChat Pay is disabled or misconfigured"
            )

        try:
            notify = await self._wechat_client.verify_and_decrypt_notify(headers, body)
        except WechatPaySignatureError as exc:
            raise PaymentSignatureError("WeChat Pay callback verification failed") from exc
        except WechatPayDecryptError as exc:
            raise InvalidPaymentCallbackError("Malformed WeChat Pay callback") from exc

        if hasattr(notify, "model_dump"):
            notify = notify.model_dump()

        self._validate_notify_payload(notify)
        order_id = notify["out_trade_no"]

        stmt = (
            select(WalletTransaction)
            .where(WalletTransaction.order_id == order_id)
            .with_for_update()
        )
        result = await self._db.execute(stmt)
        transaction = result.scalar_one_or_none()
        if not transaction:
            raise OrderNotFoundError("Order not found")

        expected_cents = self._decimal_to_cents(transaction.amount)
        paid_cents = int(notify.get("amount", {}).get("total", -1))
        if paid_cents != expected_cents:
            raise InvalidPaymentCallbackError("WeChat Pay amount mismatch")

        payment_status = getattr(transaction, "payment_status", None)
        if transaction.status == "completed" or payment_status == "paid":
            self._set_payment_attr(transaction, "notify_payload", self._sanitize_notify(notify))
            self._set_payment_attr(transaction, "notify_processed_at", datetime.now())
            return {"code": "SUCCESS", "message": "success"}

        if transaction.status != "pending":
            raise OrderAlreadyProcessedError("Order already processed")

        total = Decimal(str(transaction.amount)) + Decimal(str(transaction.bonus_amount))
        await self._db.execute(
            text("UPDATE users SET balance = balance + :amount WHERE id = :uid"),
            {"amount": total, "uid": transaction.user_id},
        )

        user_stmt = select(User).where(User.id == uuid.UUID(transaction.user_id))
        user_result = await self._db.execute(user_stmt)
        user = user_result.scalar_one()

        paid_at = self._parse_wechat_success_time(notify.get("success_time"))
        now = datetime.now()
        vip_result = await self._process_vip_upgrade(self._db, user, Decimal(str(transaction.amount)))
        transaction.membership_upgraded = vip_result.upgraded
        transaction.vip_coupon_id = vip_result.vip_coupon.id if vip_result.vip_coupon else None
        transaction.status = "completed"
        transaction.balance_after = user.balance
        self._set_payment_attr(transaction, "payment_status", "paid")
        self._set_payment_attr(transaction, "transaction_id", notify.get("transaction_id"))
        self._set_payment_attr(transaction, "paid_at", paid_at or now)
        self._set_payment_attr(transaction, "notify_payload", self._sanitize_notify(notify))
        self._set_payment_attr(transaction, "notify_processed_at", now)

        return {"code": "SUCCESS", "message": "success"}

    @staticmethod
    async def _process_vip_upgrade(db: AsyncSession, user: Any, amount: Decimal) -> VipUpgradeResult:
        """检测并执行 VIP 升级和赠券。返回 VipUpgradeResult。"""
        if amount >= Decimal("100") and getattr(user, "membership_level", "none") == "none":
            user.membership_level = "vip"
            now = _now_for_coupon_db()
            coupon = Coupon(
                name=f"VIP专属8折券-{getattr(user, 'nickname', '会员')}",
                type="percentage_off",
                discount_percent=80,
                min_order_amount=Decimal("0"),
                scope="vip_only",
                valid_from=now,
                expires_at=now + timedelta(days=30),
                is_active=True,
            )
            db.add(coupon)
            await db.flush()
            user_coupon = UserCoupon(
                user_id=str(user.id),
                coupon_id=coupon.id,
                status="available",
                source_type="vip_welcome",
            )
            db.add(user_coupon)
            await db.flush()
            return VipUpgradeResult(upgraded=True, user=user, vip_coupon=user_coupon)
        return VipUpgradeResult(upgraded=False, user=user, vip_coupon=None)

    async def confirm_payment(
        self, order_id: uuid.UUID, user_id: uuid.UUID
    ) -> RechargeResponse:
        """Simulate payment confirmation when explicitly enabled for tests/dev."""
        if not getattr(self._config, "WALLET_SIMULATED_CONFIRM_ENABLED", False):
            raise SimulatedPaymentDisabledError("Simulated payment is disabled")

        stmt = (
            select(WalletTransaction)
            .where(
                WalletTransaction.order_id == str(order_id),
                WalletTransaction.user_id == str(user_id),
            )
            .with_for_update()
        )
        result = await self._db.execute(stmt)
        transaction = result.scalar_one_or_none()
        if not transaction:
            raise OrderNotFoundError("Order not found")
        if transaction.status != "pending":
            raise OrderAlreadyProcessedError("Order already processed")

        total = transaction.amount + transaction.bonus_amount
        await self._db.execute(
            text("UPDATE users SET balance = balance + :amount WHERE id = :uid"),
            {"amount": total, "uid": transaction.user_id},
        )

        user_stmt = select(User).where(User.id == user_id)
        user_result = await self._db.execute(user_stmt)
        user = user_result.scalar_one()

        now = datetime.now()
        vip_result = await self._process_vip_upgrade(self._db, user, transaction.amount)
        transaction.membership_upgraded = vip_result.upgraded
        transaction.vip_coupon_id = vip_result.vip_coupon.id if vip_result.vip_coupon else None
        transaction.status = "completed"
        transaction.balance_after = user.balance
        self._set_payment_attr(transaction, "paid_at", now)

        return RechargeResponse(
            order_id=uuid.UUID(transaction.order_id),
            amount=transaction.amount,
            bonus_amount=transaction.bonus_amount,
            status=transaction.status,
            balance_after=transaction.balance_after,
            membership_upgraded=vip_result.upgraded,
            vip_coupon_id=vip_result.vip_coupon.id if vip_result.vip_coupon else None,
        )

    async def redeem_promo_code(self, code: str) -> PromoCodeResponse:
        """Validate and return promo code details."""
        bonus_amount, coupon_id = await self._validate_promo_code(code)

        stmt = select(Coupon).where(Coupon.id == coupon_id)
        result = await self._db.execute(stmt)
        coupon = result.scalar_one()
        return PromoCodeResponse(
            code=code,
            description=coupon.description or "",
            bonus_amount=bonus_amount,
        )

    async def _validate_promo_code(
        self, code: str, min_amount: float | None = None
    ) -> tuple[Decimal, int | None]:
        """Validate promo code and return bonus amount and coupon ID."""
        stmt = select(Coupon).where(
            Coupon.name == code,
            Coupon.is_active == True,
        )
        result = await self._db.execute(stmt)
        coupon = result.scalar_one_or_none()
        if not coupon:
            raise InvalidPromoCodeError("Invalid promo code")

        now = datetime.now()
        if coupon.expires_at < now:
            raise InvalidPromoCodeError("Promo code expired")

        bonus = coupon.discount_amount if coupon.discount_amount else Decimal("0")

        if min_amount is not None and coupon.min_order_amount:
            if float(min_amount) < float(coupon.min_order_amount):
                raise InvalidPromoCodeError(
                    f"Promo code requires minimum recharge {coupon.min_order_amount}"
                )

        return bonus, coupon.id

    def _transaction_payload(
        self,
        transaction: WalletTransaction,
        **overrides: Any,
    ) -> RechargeResponse | RechargeOrderResponse:
        payment_status = overrides.pop(
            "payment_status",
            getattr(transaction, "payment_status", transaction.status),
        )
        payment_provider = overrides.pop(
            "payment_provider",
            getattr(transaction, "payment_provider", "wechat"),
        )
        payload = {
            "order_id": uuid.UUID(transaction.order_id),
            "amount": Decimal(str(transaction.amount)),
            "bonus_amount": Decimal(str(transaction.bonus_amount)),
            "status": transaction.status,
            "payment_provider": payment_provider,
            "payment_status": payment_status,
            "balance_after": (
                Decimal(str(transaction.balance_after))
                if getattr(transaction, "balance_after", None) is not None
                else None
            ),
            "membership_upgraded": bool(getattr(transaction, "membership_upgraded", False)),
            "vip_coupon_id": getattr(transaction, "vip_coupon_id", None),
        }
        payload.update(overrides)
        if "payment_params" in payload:
            return RechargeResponse.model_validate(payload)
        return RechargeOrderResponse.model_validate(payload)

    def _transaction_list_payload(
        self,
        transaction: WalletTransaction,
    ) -> WalletTransactionResponse:
        transaction_type = transaction.type
        status = transaction.status
        return WalletTransactionResponse(
            id=transaction.id,
            type=transaction_type,
            title=_transaction_title(transaction_type, status),
            amount=Decimal(str(transaction.amount)),
            bonus_amount=Decimal(str(transaction.bonus_amount)),
            direction=_transaction_direction(transaction_type),
            status=status,
            payment_method=transaction.payment_method,
            balance_after=(
                Decimal(str(transaction.balance_after))
                if transaction.balance_after is not None
                else None
            ),
            created_at=transaction.created_at,
            completed_at=_transaction_completed_at(transaction),
            order_id=uuid.UUID(transaction.order_id),
            booking_id=getattr(transaction, "booking_id", None),
        )

    def _validate_notify_payload(self, notify: dict[str, Any]) -> None:
        if notify.get("trade_state") != "SUCCESS":
            raise InvalidPaymentCallbackError("WeChat Pay trade state is not SUCCESS")
        if notify.get("amount", {}).get("currency") != "CNY":
            raise InvalidPaymentCallbackError("WeChat Pay currency mismatch")

        expected_appid = getattr(self._config, "WECHAT_PAY_APPID", "")
        if expected_appid and notify.get("appid") != expected_appid:
            raise InvalidPaymentCallbackError("WeChat Pay appid mismatch")

        expected_mchid = getattr(self._config, "WECHAT_PAY_MCHID", "")
        if expected_mchid and notify.get("mchid") != expected_mchid:
            raise InvalidPaymentCallbackError("WeChat Pay mchid mismatch")

        if not notify.get("out_trade_no") or not notify.get("transaction_id"):
            raise InvalidPaymentCallbackError("WeChat Pay callback missing fields")

    def _sanitize_notify(self, notify: dict[str, Any]) -> dict[str, Any]:
        return {
            "appid": notify.get("appid"),
            "mchid": notify.get("mchid"),
            "out_trade_no": notify.get("out_trade_no"),
            "transaction_id": notify.get("transaction_id"),
            "trade_state": notify.get("trade_state"),
            "success_time": notify.get("success_time"),
            "amount": notify.get("amount"),
        }

    def _parse_wechat_success_time(self, value: str | None) -> datetime | None:
        if not value:
            return None
        normalized = value.replace("Z", "+00:00")
        parsed = datetime.fromisoformat(normalized)
        return parsed.replace(tzinfo=None)

    def _decimal_to_cents(self, value: Decimal) -> int:
        cents = (Decimal(str(value)) * Decimal("100")).quantize(
            Decimal("1"),
            rounding=ROUND_HALF_UP,
        )
        return int(cents)

    def _set_payment_attr(
        self,
        transaction: WalletTransaction,
        name: str,
        value: Any,
    ) -> None:
        setattr(transaction, name, value)


async def admin_list_transactions(
    db: AsyncSession,
    page: int = 1,
    page_size: int = 10,
    type: str | None = None,
    status: str | None = None,
    user_id: str | None = None,
    date_start: datetime | None = None,
    date_end: datetime | None = None,
    viewer=None,
) -> AdminWalletTransactionListResponse:
    """管理端查询钱包交易列表，支持多种筛选条件."""
    conditions = _admin_wallet_base_conditions()
    if type is not None:
        conditions.append(WalletTransaction.type == type)
    if status is not None:
        conditions.append(WalletTransaction.status == status)
    if user_id is not None:
        conditions.append(WalletTransaction.user_id == user_id)
    if date_start is not None:
        conditions.append(WalletTransaction.created_at >= date_start)
    if date_end is not None:
        conditions.append(WalletTransaction.created_at <= date_end)

    scope = wallet_scope_condition(viewer)
    if scope is not None:
        conditions.append(scope)

    count_stmt = select(func.count()).select_from(WalletTransaction)
    if scope is not None:
        count_stmt = _wallet_scope_joins(count_stmt)
    count_result = await db.execute(count_stmt.where(*conditions))
    total = count_result.scalar_one()

    offset = (page - 1) * page_size
    stmt = select(WalletTransaction)
    if scope is not None:
        stmt = _wallet_scope_joins(stmt)
    stmt = (
        stmt.where(*conditions)
        .order_by(WalletTransaction.created_at.desc(), WalletTransaction.id.desc())
        .offset(offset)
        .limit(page_size)
    )
    result = await db.execute(stmt)
    transactions = result.scalars().all()
    user_map = await _wallet_user_info_map(db, [t.user_id for t in transactions])

    items = []
    for transaction in transactions:
        nickname, phone = user_map.get(transaction.user_id, (None, None))
        transaction_type = transaction.type
        status = transaction.status
        items.append(
            AdminWalletTransactionResponse(
                id=transaction.id,
                type=transaction_type,
                title=_transaction_title(transaction_type, status),
                amount=Decimal(str(transaction.amount)),
                bonus_amount=Decimal(str(transaction.bonus_amount)),
                direction=_transaction_direction(transaction_type),
                status=status,
                payment_method=transaction.payment_method,
                balance_after=(
                    Decimal(str(transaction.balance_after))
                    if transaction.balance_after is not None
                    else None
                ),
                created_at=transaction.created_at,
                completed_at=_transaction_completed_at(transaction),
                order_id=uuid.UUID(transaction.order_id),
                booking_id=getattr(transaction, "booking_id", None),
                user_id=uuid.UUID(transaction.user_id),
                user_nickname=nickname,
                user_phone=phone,
            )
        )

    return AdminWalletTransactionListResponse(
        items=items,
        total=total,
        page=page,
        page_size=page_size,
        has_more=offset + len(items) < total,
    )


async def admin_get_statistics(
    db: AsyncSession,
    date_start: datetime | None = None,
    date_end: datetime | None = None,
    viewer=None,
) -> AdminWalletStatisticsResponse:
    """管理端获取钱包统计信息，包括充值、消费、退款金额和活跃用户数."""
    conditions = _admin_wallet_base_conditions()
    if date_start is not None:
        conditions.append(WalletTransaction.created_at >= date_start)
    if date_end is not None:
        conditions.append(WalletTransaction.created_at <= date_end)

    scope = wallet_scope_condition(viewer)
    if scope is not None:
        conditions.append(scope)

    # 按类型分组统计金额
    stmt = select(
        WalletTransaction.type,
        WalletTransaction.status,
        func.coalesce(func.sum(WalletTransaction.amount), Decimal("0")).label("total_amount"),
        func.count(WalletTransaction.id).label("count"),
    ).select_from(WalletTransaction)
    if scope is not None:
        stmt = _wallet_scope_joins(stmt)
    stmt = stmt.where(*conditions).group_by(WalletTransaction.type, WalletTransaction.status)
    result = await db.execute(stmt)
    rows = result.all()

    total_recharge = sum(
        row.total_amount
        for row in rows
        if row.type == "recharge" and row.status == "completed"
    )
    total_consume = sum(row.total_amount for row in rows if row.type == "consume")
    total_refund = sum(
        row.total_amount for row in rows if row.type in ("refund", "booking_refund")
    )
    total_transactions = sum(row.count for row in rows)

    # 统计活跃用户数
    active_users_stmt = select(func.count(func.distinct(WalletTransaction.user_id))).select_from(
        WalletTransaction
    )
    if scope is not None:
        active_users_stmt = _wallet_scope_joins(active_users_stmt)
    active_users_result = await db.execute(active_users_stmt.where(*conditions))
    active_users = active_users_result.scalar_one() or 0

    return AdminWalletStatisticsResponse(
        total_recharge=total_recharge,
        total_consume=total_consume,
        total_refund=total_refund,
        net_income=total_consume - total_refund,
        active_users=active_users,
        total_transactions=total_transactions,
    )
