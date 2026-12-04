"""Unit tests for WalletService."""

from __future__ import annotations

import uuid
from datetime import datetime
from decimal import Decimal
from types import SimpleNamespace
from unittest.mock import AsyncMock, MagicMock

import pytest
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import Settings
from app.services.wallet_service import (
    InvalidPaymentCallbackError,
    InvalidPromoCodeError,
    OrderAlreadyProcessedError,
    OrderNotFoundError,
    SimulatedPaymentDisabledError,
    UnsupportedPaymentMethodError,
    WalletService,
    admin_get_statistics,
    admin_list_transactions,
)


@pytest.fixture
def settings() -> Settings:
    return Settings(
        JWT_SECRET_KEY="test-secret-key-for-wallet-tests",
        JWT_ALGORITHM="HS256",
        WECHAT_PAY_APPID="",
        WECHAT_PAY_MCHID="",
    )


@pytest.fixture
def mock_db() -> AsyncMock:
    return AsyncMock(spec=AsyncSession)


@pytest.fixture
def mock_redis() -> AsyncMock:
    return AsyncMock()


@pytest.fixture
def wechat_client() -> AsyncMock:
    client = AsyncMock()
    client.create_jsapi_prepay.return_value = "wx-prepay-id"
    client.build_jsapi_payment_params.return_value = {
        "timeStamp": "1710000000",
        "nonceStr": "nonce",
        "package": "prepay_id=wx-prepay-id",
        "signType": "RSA",
        "paySign": "signature",
    }
    return client


@pytest.fixture
def wallet_service(
    mock_db: AsyncMock,
    mock_redis: AsyncMock,
    settings: Settings,
    wechat_client: AsyncMock,
) -> WalletService:
    return WalletService(mock_db, mock_redis, settings, wechat_client=wechat_client)


def _mock_scalar_result(value):
    result = MagicMock()
    result.scalar_one_or_none.return_value = value
    return result


def _mock_scalar_one_result(value):
    result = MagicMock()
    result.scalar_one.return_value = value
    return result


def _mock_scalars_result(values):
    result = MagicMock()
    result.scalars.return_value.all.return_value = values
    return result


def _test_user_id() -> uuid.UUID:
    return uuid.UUID("aaaaaaaa-bbbb-cccc-dddd-eeeeeeeeeeee")


async def test_get_balance(
    wallet_service: WalletService, mock_db: AsyncMock
) -> None:
    user_id = _test_user_id()
    user = SimpleNamespace(id=user_id, balance=Decimal("256.00"))

    mock_db.execute = AsyncMock(
        side_effect=[
            _mock_scalar_result(user),
            _mock_scalar_one_result(Decimal("1200.00")),
        ]
    )

    result = await wallet_service.get_balance(user_id)

    assert result.balance == Decimal("256.00")
    assert result.total_recharged == Decimal("1200.00")


async def test_list_transactions_returns_current_user_first_page(
    wallet_service: WalletService, mock_db: AsyncMock
) -> None:
    user_id = _test_user_id()
    other_user_id = uuid.UUID("bbbbbbbb-cccc-dddd-eeee-ffffffffffff")
    transactions = [
        SimpleNamespace(
            id=uuid.UUID("11111111-1111-1111-1111-111111111111"),
            user_id=str(user_id),
            type="recharge",
            amount=Decimal("100.00"),
            bonus_amount=Decimal("10.00"),
            balance_after=Decimal("210.00"),
            order_id="aaaaaaaa-bbbb-cccc-dddd-eeeeeeeeeeee",
            status="completed",
            payment_method="wechat",
            paid_at=datetime(2026, 5, 17, 10, 30, 0),
            created_at=datetime(2026, 5, 17, 10, 0, 0),
        )
    ]
    mock_db.execute = AsyncMock(
        side_effect=[
            _mock_scalar_one_result(1),
            _mock_scalars_result(transactions),
        ]
    )

    result = await wallet_service.list_transactions(
        user_id=user_id,
        page=1,
        page_size=20,
        type="all",
    )

    assert result.total == 1
    assert result.page == 1
    assert result.page_size == 20
    assert result.has_more is False
    assert len(result.items) == 1
    assert result.items[0].title == "充值到账"
    assert result.items[0].direction == "income"
    assert result.items[0].completed_at == datetime(2026, 5, 17, 10, 30, 0)
    executed_params = [
        value
        for call in mock_db.execute.await_args_list
        for value in call.args[0].compile().params.values()
    ]
    assert str(user_id) in executed_params
    assert str(other_user_id) not in executed_params


async def test_list_transactions_filters_by_recharge_type(
    wallet_service: WalletService, mock_db: AsyncMock
) -> None:
    user_id = _test_user_id()
    mock_db.execute = AsyncMock(
        side_effect=[
            _mock_scalar_one_result(0),
            _mock_scalars_result([]),
        ]
    )

    result = await wallet_service.list_transactions(
        user_id=user_id,
        page=1,
        page_size=20,
        type="recharge",
    )

    assert result.items == []
    assert result.total == 0
    executed_sql = " ".join(str(call.args[0]) for call in mock_db.execute.await_args_list)
    assert "wallet_transactions.type" in executed_sql
    assert ":type_1" in executed_sql


async def test_list_transactions_maps_booking_refund_title_and_linkage(
    wallet_service: WalletService, mock_db: AsyncMock
) -> None:
    user_id = _test_user_id()
    transaction = SimpleNamespace(
        id=uuid.UUID("11111111-1111-1111-1111-111111111111"),
        user_id=str(user_id),
        type="booking_refund",
        amount=Decimal("40.50"),
        bonus_amount=Decimal("0.00"),
        balance_after=Decimal("140.50"),
        order_id="aaaaaaaa-bbbb-cccc-dddd-eeeeeeeeeeee",
        status="completed",
        payment_method="wechat",
        paid_at=None,
        notify_processed_at=None,
        created_at=datetime(2026, 5, 28, 10, 0, 0),
        booking_id=123,
    )
    mock_db.execute = AsyncMock(
        side_effect=[
            _mock_scalar_one_result(1),
            _mock_scalars_result([transaction]),
        ]
    )

    result = await wallet_service.list_transactions(
        user_id=user_id,
        page=1,
        page_size=20,
        type="booking_refund",
    )

    item = result.items[0]
    assert item.title == "取消退款"
    assert item.direction == "income"
    assert item.amount == Decimal("40.50")
    assert item.booking_id == 123


async def test_list_transactions_orders_newest_first(
    wallet_service: WalletService, mock_db: AsyncMock
) -> None:
    mock_db.execute = AsyncMock(
        side_effect=[
            _mock_scalar_one_result(0),
            _mock_scalars_result([]),
        ]
    )

    await wallet_service.list_transactions(
        user_id=_test_user_id(),
        page=1,
        page_size=20,
        type="all",
    )

    list_stmt = mock_db.execute.await_args_list[1].args[0]
    assert "ORDER BY wallet_transactions.created_at DESC" in str(list_stmt)
    assert "wallet_transactions.id DESC" in str(list_stmt)


async def test_admin_list_transactions_maps_user_fields_via_batch_lookup(
    mock_db: AsyncMock,
) -> None:
    user_id = _test_user_id()
    transaction = SimpleNamespace(
        id=uuid.UUID("11111111-1111-1111-1111-111111111111"),
        user_id=str(user_id),
        type="recharge",
        amount=Decimal("100.00"),
        bonus_amount=Decimal("10.00"),
        balance_after=Decimal("210.00"),
        order_id="aaaaaaaa-bbbb-cccc-dddd-eeeeeeeeeeee",
        status="completed",
        payment_method="wechat",
        paid_at=datetime(2026, 5, 17, 10, 30, 0),
        notify_processed_at=None,
        created_at=datetime(2026, 5, 17, 10, 0, 0),
    )
    user_map_result = MagicMock()
    user_map_result.all.return_value = [(user_id, "Alice", "13800138000")]
    mock_db.execute = AsyncMock(
        side_effect=[
            _mock_scalar_one_result(1),
            _mock_scalars_result([transaction]),
            user_map_result,
        ]
    )

    result = await admin_list_transactions(
        mock_db,
        page=1,
        page_size=20,
        type="recharge",
        status="completed",
        user_id=str(user_id),
        date_start=datetime(2026, 5, 17, 0, 0, 0),
        date_end=datetime(2026, 5, 17, 23, 59, 59),
    )

    assert result.total == 1
    assert result.has_more is False
    assert result.items[0].user_id == user_id
    assert result.items[0].user_nickname == "Alice"
    assert result.items[0].user_phone == "13800138000"
    list_stmt = mock_db.execute.await_args_list[1].args[0]
    list_sql = str(list_stmt)
    assert "wallet_transactions.status != :status_1" in list_sql
    assert "wallet_transactions.created_at >=" in list_sql
    assert "wallet_transactions.created_at <=" in list_sql
    user_stmt = mock_db.execute.await_args_list[2].args[0]
    assert "users.id IN" in str(user_stmt)


async def test_admin_get_statistics_aggregates_totals_and_active_users(
    mock_db: AsyncMock,
) -> None:
    type_stats_result = MagicMock()
    type_stats_result.all.return_value = [
        SimpleNamespace(type="recharge", status="completed", total_amount=Decimal("500.00"), count=2),
        SimpleNamespace(type="consume", status="completed", total_amount=Decimal("120.00"), count=2),
        SimpleNamespace(type="refund", status="completed", total_amount=Decimal("20.00"), count=1),
        SimpleNamespace(type="booking_refund", status="completed", total_amount=Decimal("30.00"), count=1),
    ]
    mock_db.execute = AsyncMock(
        side_effect=[
            type_stats_result,
            _mock_scalar_one_result(2),
        ]
    )

    result = await admin_get_statistics(
        mock_db,
        date_start=datetime(2026, 5, 1, 0, 0, 0),
        date_end=datetime(2026, 5, 31, 23, 59, 59),
    )

    assert result.total_recharge == Decimal("500.00")
    assert result.total_consume == Decimal("120.00")
    assert result.total_refund == Decimal("50.00")
    assert result.net_income == Decimal("70.00")
    assert result.active_users == 2
    assert result.total_transactions == 6
    stats_stmt = mock_db.execute.await_args_list[0].args[0]
    assert "wallet_transactions.status" in str(stats_stmt)
    assert "wallet_transactions.status != :status_1" in str(stats_stmt)
    active_users_stmt = mock_db.execute.await_args_list[1].args[0]
    assert "count(distinct(wallet_transactions.user_id))" in str(active_users_stmt)


async def test_list_transactions_maps_recharge_status_titles(
    wallet_service: WalletService, mock_db: AsyncMock
) -> None:
    user_id = _test_user_id()
    transactions = [
        SimpleNamespace(
            id=uuid.UUID("11111111-1111-1111-1111-111111111111"),
            user_id=str(user_id),
            type="recharge",
            amount=Decimal("100.00"),
            bonus_amount=Decimal("10.00"),
            balance_after=Decimal("210.00"),
            order_id="aaaaaaaa-bbbb-cccc-dddd-eeeeeeeeeeee",
            status="completed",
            payment_method="wechat",
            paid_at=datetime(2026, 5, 17, 10, 30, 0),
            created_at=datetime(2026, 5, 17, 10, 0, 0),
        ),
        SimpleNamespace(
            id=uuid.UUID("22222222-2222-2222-2222-222222222222"),
            user_id=str(user_id),
            type="recharge",
            amount=Decimal("50.00"),
            bonus_amount=Decimal("0.00"),
            balance_after=None,
            order_id="bbbbbbbb-cccc-dddd-eeee-ffffffffffff",
            status="pending",
            payment_method="wechat",
            paid_at=None,
            created_at=datetime(2026, 5, 17, 9, 0, 0),
        ),
        SimpleNamespace(
            id=uuid.UUID("33333333-3333-3333-3333-333333333333"),
            user_id=str(user_id),
            type="recharge",
            amount=Decimal("80.00"),
            bonus_amount=Decimal("0.00"),
            balance_after=None,
            order_id="cccccccc-dddd-eeee-ffff-000000000000",
            status="failed",
            payment_method="wechat",
            paid_at=None,
            created_at=datetime(2026, 5, 17, 8, 0, 0),
        ),
    ]
    mock_db.execute = AsyncMock(
        side_effect=[
            _mock_scalar_one_result(3),
            _mock_scalars_result(transactions),
        ]
    )

    result = await wallet_service.list_transactions(
        user_id=user_id,
        page=1,
        page_size=20,
        type="all",
    )

    assert [item.title for item in result.items] == [
        "充值到账",
        "充值待支付",
        "充值失败",
    ]
    assert [item.status for item in result.items] == ["completed", "pending", "failed"]
    assert all(item.direction == "income" for item in result.items)


async def test_list_transactions_completed_recharge_falls_back_completed_at(
    wallet_service: WalletService, mock_db: AsyncMock
) -> None:
    user_id = _test_user_id()
    created_at = datetime(2026, 5, 17, 8, 0, 0)
    transaction = SimpleNamespace(
        id=uuid.UUID("11111111-1111-1111-1111-111111111111"),
        user_id=str(user_id),
        type="recharge",
        amount=Decimal("100.00"),
        bonus_amount=Decimal("0.00"),
        balance_after=Decimal("200.00"),
        order_id="aaaaaaaa-bbbb-cccc-dddd-eeeeeeeeeeee",
        status="completed",
        payment_method="wechat",
        paid_at=None,
        notify_processed_at=None,
        created_at=created_at,
    )
    mock_db.execute = AsyncMock(
        side_effect=[
            _mock_scalar_one_result(1),
            _mock_scalars_result([transaction]),
        ]
    )

    result = await wallet_service.list_transactions(
        user_id=user_id,
        page=1,
        page_size=20,
        type="all",
    )

    assert result.items[0].completed_at == created_at


async def test_create_wechat_recharge_order_returns_payment_params(
    wallet_service: WalletService,
    mock_db: AsyncMock,
    wechat_client: AsyncMock,
) -> None:
    user_id = _test_user_id()
    user = SimpleNamespace(id=user_id, balance=Decimal("256.00"), wechat_openid="openid-1")

    mock_db.execute = AsyncMock(return_value=_mock_scalar_result(user))
    mock_db.flush = AsyncMock()

    result = await wallet_service.create_recharge_order(user_id, 100, "wechat")

    assert result.amount == Decimal("100.00")
    assert result.status == "pending"
    assert result.payment_provider == "wechat"
    assert result.payment_status == "pending"
    assert result.payment_params is not None
    assert result.payment_params.package == "prepay_id=wx-prepay-id"
    wechat_client.create_jsapi_prepay.assert_awaited_once()
    _, kwargs = wechat_client.create_jsapi_prepay.await_args
    assert kwargs["openid"] == "openid-1"
    assert kwargs["amount_cents"] == 10000
    mock_db.add.assert_called_once()
    mock_db.flush.assert_awaited_once()


async def test_create_recharge_order_rejects_unsupported_alipay(
    wallet_service: WalletService,
    mock_db: AsyncMock,
    wechat_client: AsyncMock,
) -> None:
    with pytest.raises(UnsupportedPaymentMethodError):
        await wallet_service.create_recharge_order(_test_user_id(), 100, "alipay")

    mock_db.execute.assert_not_called()
    wechat_client.create_jsapi_prepay.assert_not_called()


async def test_get_recharge_order_for_owner_succeeds(
    wallet_service: WalletService,
    mock_db: AsyncMock,
) -> None:
    user_id = _test_user_id()
    order_id = uuid.UUID("11111111-2222-3333-4444-555555555555")
    transaction = SimpleNamespace(
        order_id=str(order_id),
        user_id=str(user_id),
        amount=Decimal("100.00"),
        bonus_amount=Decimal("10.00"),
        status="completed",
        payment_status="paid",
        balance_after=Decimal("366.00"),
        membership_upgraded=True,
        vip_coupon_id=18,
    )
    mock_db.execute = AsyncMock(return_value=_mock_scalar_result(transaction))

    result = await wallet_service.get_recharge_order(order_id, user_id)

    assert result.order_id == order_id
    assert result.status == "completed"
    assert result.payment_status == "paid"
    assert result.balance_after == Decimal("366.00")
    assert result.membership_upgraded is True
    assert result.vip_coupon_id == 18


async def test_get_recharge_order_for_another_user_fails(
    wallet_service: WalletService,
    mock_db: AsyncMock,
) -> None:
    mock_db.execute = AsyncMock(return_value=_mock_scalar_result(None))

    with pytest.raises(OrderNotFoundError):
        await wallet_service.get_recharge_order(
            uuid.UUID("11111111-2222-3333-4444-555555555555"),
            _test_user_id(),
        )


async def test_successful_wechat_callback_credits_balance_once(
    wallet_service: WalletService,
    mock_db: AsyncMock,
    wechat_client: AsyncMock,
) -> None:
    user_id = _test_user_id()
    order_id = uuid.UUID("11111111-2222-3333-4444-555555555555")
    transaction = SimpleNamespace(
        order_id=str(order_id),
        user_id=str(user_id),
        status="pending",
        payment_status="pending",
        amount=Decimal("100.00"),
        bonus_amount=Decimal("5.00"),
        balance_after=None,
        transaction_id=None,
        paid_at=None,
        notify_payload=None,
        notify_processed_at=None,
    )
    user = SimpleNamespace(id=user_id, balance=Decimal("200.00"), membership_level="none", nickname="测试用户")
    notify = {
        "appid": "",
        "mchid": "",
        "out_trade_no": str(order_id),
        "transaction_id": "wx-txn-1",
        "trade_state": "SUCCESS",
        "success_time": "2026-05-16T10:20:30+08:00",
        "amount": {"total": 10000, "currency": "CNY"},
    }
    wechat_client.verify_and_decrypt_notify.return_value = notify

    async def execute_side_effect(*args, **kwargs):
        call_number = mock_db.execute.await_count
        if call_number == 1:
            return _mock_scalar_result(transaction)
        if call_number == 2:
            assert args[1] == {"amount": Decimal("105.00"), "uid": str(user_id)}
            user.balance += args[1]["amount"]
            return MagicMock()
        return _mock_scalar_one_result(user)

    mock_db.execute = AsyncMock(side_effect=execute_side_effect)

    result = await wallet_service.handle_wechat_notify({"Wechatpay-Signature": "ok"}, b"{}")

    assert result == {"code": "SUCCESS", "message": "success"}
    assert transaction.status == "completed"
    assert transaction.payment_status == "paid"
    assert transaction.transaction_id == "wx-txn-1"
    assert transaction.balance_after == Decimal("305.00")
    assert transaction.paid_at.tzinfo is None
    assert transaction.notify_processed_at.tzinfo is None


async def test_duplicate_wechat_callback_does_not_double_credit(
    wallet_service: WalletService,
    mock_db: AsyncMock,
    wechat_client: AsyncMock,
) -> None:
    order_id = uuid.UUID("11111111-2222-3333-4444-555555555555")
    transaction = SimpleNamespace(
        order_id=str(order_id),
        status="completed",
        payment_status="paid",
        amount=Decimal("100.00"),
        bonus_amount=Decimal("0.00"),
        transaction_id="wx-txn-1",
        notify_payload=None,
        notify_processed_at=None,
    )
    wechat_client.verify_and_decrypt_notify.return_value = {
        "appid": "",
        "mchid": "",
        "out_trade_no": str(order_id),
        "transaction_id": "wx-txn-1",
        "trade_state": "SUCCESS",
        "amount": {"total": 10000, "currency": "CNY"},
    }
    mock_db.execute = AsyncMock(return_value=_mock_scalar_result(transaction))

    result = await wallet_service.handle_wechat_notify({}, b"{}")

    assert result == {"code": "SUCCESS", "message": "success"}
    assert mock_db.execute.await_count == 1


async def test_wechat_callback_amount_mismatch_does_not_credit(
    wallet_service: WalletService,
    mock_db: AsyncMock,
    wechat_client: AsyncMock,
) -> None:
    order_id = uuid.UUID("11111111-2222-3333-4444-555555555555")
    transaction = SimpleNamespace(
        order_id=str(order_id),
        status="pending",
        payment_status="pending",
        amount=Decimal("100.00"),
        bonus_amount=Decimal("0.00"),
    )
    wechat_client.verify_and_decrypt_notify.return_value = {
        "appid": "",
        "mchid": "",
        "out_trade_no": str(order_id),
        "transaction_id": "wx-txn-1",
        "trade_state": "SUCCESS",
        "amount": {"total": 1, "currency": "CNY"},
    }
    mock_db.execute = AsyncMock(return_value=_mock_scalar_result(transaction))

    with pytest.raises(InvalidPaymentCallbackError):
        await wallet_service.handle_wechat_notify({}, b"{}")

    assert transaction.status == "pending"
    assert mock_db.execute.await_count == 1


async def test_confirm_payment_disabled_in_production(
    wallet_service: WalletService,
) -> None:
    with pytest.raises(SimulatedPaymentDisabledError):
        await wallet_service.confirm_payment(
            uuid.UUID("11111111-2222-3333-4444-555555555555"),
            _test_user_id(),
        )


async def test_redeem_promo_code_invalid(
    wallet_service: WalletService,
    mock_db: AsyncMock,
) -> None:
    mock_db.execute = AsyncMock(return_value=_mock_scalar_result(None))

    with pytest.raises(InvalidPromoCodeError) as exc_info:
        await wallet_service.redeem_promo_code("INVALID")

    assert exc_info.value.detail == "Invalid promo code"


async def test_create_recharge_order_applies_200_tier_bonus(
    wallet_service: WalletService,
    mock_db: AsyncMock,
) -> None:
    user_id = _test_user_id()
    user = SimpleNamespace(id=user_id, balance=Decimal("0.00"), wechat_openid="openid-1")
    mock_db.execute = AsyncMock(return_value=_mock_scalar_result(user))
    mock_db.flush = AsyncMock()

    await wallet_service.create_recharge_order(user_id, 200, "wechat")

    transaction = mock_db.add.call_args.args[0]
    assert transaction.amount == Decimal("200.00")
    assert transaction.bonus_amount == Decimal("10.00")


async def test_create_recharge_order_applies_500_tier_bonus(
    wallet_service: WalletService,
    mock_db: AsyncMock,
) -> None:
    user_id = _test_user_id()
    user = SimpleNamespace(id=user_id, balance=Decimal("0.00"), wechat_openid="openid-1")
    mock_db.execute = AsyncMock(return_value=_mock_scalar_result(user))
    mock_db.flush = AsyncMock()

    await wallet_service.create_recharge_order(user_id, 500, "wechat")

    transaction = mock_db.add.call_args.args[0]
    assert transaction.bonus_amount == Decimal("30.00")


async def test_create_recharge_order_no_tier_bonus_below_200(
    wallet_service: WalletService,
    mock_db: AsyncMock,
) -> None:
    user_id = _test_user_id()
    user = SimpleNamespace(id=user_id, balance=Decimal("0.00"), wechat_openid="openid-1")
    mock_db.execute = AsyncMock(return_value=_mock_scalar_result(user))
    mock_db.flush = AsyncMock()

    await wallet_service.create_recharge_order(user_id, 100, "wechat")

    transaction = mock_db.add.call_args.args[0]
    assert transaction.bonus_amount == Decimal("0.00")


async def test_create_recharge_order_takes_larger_of_tier_and_promo(
    wallet_service: WalletService,
    mock_db: AsyncMock,
) -> None:
    user_id = _test_user_id()
    user = SimpleNamespace(id=user_id, balance=Decimal("0.00"), wechat_openid="openid-1")
    mock_db.execute = AsyncMock(return_value=_mock_scalar_result(user))
    mock_db.flush = AsyncMock()
    wallet_service._validate_promo_code = AsyncMock(
        return_value=(Decimal("5.00"), 1)
    )

    await wallet_service.create_recharge_order(user_id, 200, "wechat", promo_code="PROMO")

    transaction = mock_db.add.call_args.args[0]
    assert transaction.bonus_amount == Decimal("10.00")
