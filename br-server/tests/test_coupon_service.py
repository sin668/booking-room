"""Unit tests for coupon_service module."""

from datetime import UTC, datetime, timedelta, date, time
from decimal import Decimal
import uuid

import pytest
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.booking import Booking
from app.models.coupon import Coupon, UserCoupon
from app.models.seat import Seat
from app.models.study_room import StudyRoom
from app.models.user import User
from app.services import coupon_service


USER_ID = str(uuid.UUID("11111111-1111-1111-1111-111111111111"))
OTHER_USER_ID = str(uuid.UUID("22222222-2222-2222-2222-222222222222"))
NOW = datetime.now(UTC)


@pytest.fixture
async def seed_room_and_seats(db_session: AsyncSession):
    room = StudyRoom(name="Test Room", address="123 Test St", status="open", min_price=10.00)
    db_session.add(room)
    await db_session.flush()

    quiet_seat = Seat(
        room_id=room.id,
        seat_number="A-01",
        zone="quiet",
        position="window",
        floor=3,
        price_per_hour=Decimal("15.00"),
        status="available",
        row=1,
        col=1,
    )
    vip_seat = Seat(
        room_id=room.id,
        seat_number="B-01",
        zone="vip",
        position="corner",
        floor=3,
        price_per_hour=Decimal("20.00"),
        status="available",
        row=2,
        col=1,
    )
    db_session.add_all([quiet_seat, vip_seat])
    await db_session.flush()

    return {"room": room, "quiet": quiet_seat, "vip": vip_seat}


@pytest.fixture
async def seed_coupons(db_session: AsyncSession):
    active_coupon = Coupon(
        name="满20减3",
        description="全场通用",
        type="threshold_amount_off",
        discount_amount=Decimal("3.00"),
        discount_percent=None,
        min_order_amount=Decimal("20.00"),
        scope="all",
        seat_zone=None,
        valid_from=NOW - timedelta(days=1),
        expires_at=NOW + timedelta(days=1),
        is_active=True,
    )
    expired_coupon = Coupon(
        name="过期券",
        description="已过期",
        type="amount_off",
        discount_amount=Decimal("5.00"),
        discount_percent=None,
        min_order_amount=Decimal("0.00"),
        scope="all",
        seat_zone=None,
        valid_from=NOW - timedelta(days=5),
        expires_at=NOW - timedelta(hours=1),
        is_active=True,
    )
    first_booking_coupon = Coupon(
        name="首单立减20",
        description="首次预约可用",
        type="amount_off",
        discount_amount=Decimal("20.00"),
        discount_percent=None,
        min_order_amount=Decimal("0.00"),
        scope="first_booking",
        seat_zone=None,
        valid_from=NOW - timedelta(days=1),
        expires_at=NOW + timedelta(days=1),
        is_active=True,
    )
    vip_coupon = Coupon(
        name="VIP专享8折",
        description="仅VIP座位",
        type="percentage_off",
        discount_amount=None,
        discount_percent=80,
        min_order_amount=Decimal("0.00"),
        scope="seat_zone",
        seat_zone="vip",
        valid_from=NOW - timedelta(days=1),
        expires_at=NOW + timedelta(days=1),
        is_active=True,
    )
    used_coupon = Coupon(
        name="已使用券",
        description="已使用",
        type="amount_off",
        discount_amount=Decimal("3.00"),
        discount_percent=None,
        min_order_amount=Decimal("0.00"),
        scope="all",
        seat_zone=None,
        valid_from=NOW - timedelta(days=1),
        expires_at=NOW + timedelta(days=1),
        is_active=True,
    )
    future_coupon = Coupon(
        name="未生效券",
        description="明天生效",
        type="amount_off",
        discount_amount=Decimal("3.00"),
        discount_percent=None,
        min_order_amount=Decimal("0.00"),
        scope="all",
        seat_zone=None,
        valid_from=NOW + timedelta(days=1),
        expires_at=NOW + timedelta(days=2),
        is_active=True,
    )
    inactive_coupon = Coupon(
        name="停用券",
        description="已停用",
        type="amount_off",
        discount_amount=Decimal("3.00"),
        discount_percent=None,
        min_order_amount=Decimal("0.00"),
        scope="all",
        seat_zone=None,
        valid_from=NOW - timedelta(days=1),
        expires_at=NOW + timedelta(days=1),
        is_active=False,
    )
    db_session.add_all(
        [
            active_coupon,
            expired_coupon,
            first_booking_coupon,
            vip_coupon,
            used_coupon,
            future_coupon,
            inactive_coupon,
        ]
    )
    await db_session.flush()

    db_session.add_all(
        [
            UserCoupon(user_id=USER_ID, coupon_id=active_coupon.id, status="available"),
            UserCoupon(user_id=USER_ID, coupon_id=expired_coupon.id, status="available"),
            UserCoupon(user_id=USER_ID, coupon_id=first_booking_coupon.id, status="available"),
            UserCoupon(user_id=USER_ID, coupon_id=vip_coupon.id, status="available"),
            UserCoupon(user_id=USER_ID, coupon_id=used_coupon.id, status="used", used_booking_id=99, used_at=NOW),
            UserCoupon(user_id=USER_ID, coupon_id=future_coupon.id, status="available"),
            UserCoupon(user_id=USER_ID, coupon_id=inactive_coupon.id, status="available"),
            UserCoupon(user_id=OTHER_USER_ID, coupon_id=active_coupon.id, status="available"),
        ]
    )
    await db_session.flush()

    return {
        "active": active_coupon,
        "expired": expired_coupon,
        "first_booking": first_booking_coupon,
        "vip": vip_coupon,
        "used": used_coupon,
        "future": future_coupon,
        "inactive": inactive_coupon,
    }


class TestListUserCoupons:
    @pytest.mark.asyncio
    async def test_filters_current_user_only(self, db_session: AsyncSession, seed_coupons):
        result = await coupon_service.list_user_coupons(db_session, USER_ID)
        assert len(result) == 7
        assert {item.name for item in result} == {
            "满20减3",
            "过期券",
            "首单立减20",
            "VIP专享8折",
            "已使用券",
            "未生效券",
            "停用券",
        }

    @pytest.mark.asyncio
    async def test_filters_available_status(self, db_session: AsyncSession, seed_coupons):
        result = await coupon_service.list_user_coupons(db_session, USER_ID, status="available")
        assert len(result) == 3
        assert {item.status for item in result} == {"available"}
        assert {item.name for item in result} == {"满20减3", "首单立减20", "VIP专享8折"}

    @pytest.mark.asyncio
    async def test_filters_expired_status(self, db_session: AsyncSession, seed_coupons):
        result = await coupon_service.list_user_coupons(db_session, USER_ID, status="expired")
        assert len(result) == 3
        assert {item.name for item in result} == {"过期券", "未生效券", "停用券"}
        assert {item.status for item in result} == {"expired"}


class TestAvailableCouponsForBooking:
    @pytest.mark.asyncio
    async def test_amount_off_threshold_and_first_booking(self, db_session: AsyncSession, seed_room_and_seats, seed_coupons):
        result = await coupon_service.list_available_coupons_for_booking(
            db_session,
            USER_ID,
            seat_id=seed_room_and_seats["quiet"].id,
            date=date(2026, 5, 1),
            start_time=time(9, 0),
            end_time=time(12, 0),
        )
        assert result.original_price == Decimal("45.00")
        names = [item.name for item in result.items]
        assert "满20减3" in names
        assert "首单立减20" in names
        # 区域不匹配的券仍返回但标记不可选，供前端灰显
        vip_item = next(item for item in result.items if item.name == "VIP专享8折")
        assert vip_item.selectable is False
        assert vip_item.unavailable_reason == "仅限指定区域座位"

    @pytest.mark.asyncio
    async def test_discount_and_zone_scope(self, db_session: AsyncSession, seed_room_and_seats, seed_coupons):
        db_session.add(
            Booking(
                seat_id=seed_room_and_seats["quiet"].id,
                user_id=USER_ID,
                room_id=seed_room_and_seats["room"].id,
                date=date(2026, 4, 30),
                start_time=time(8, 0),
                end_time=time(10, 0),
                status="in_progress",
                total_price=Decimal("30.00"),
            )
        )
        await db_session.flush()

        result = await coupon_service.list_available_coupons_for_booking(
            db_session,
            USER_ID,
            seat_id=seed_room_and_seats["vip"].id,
            date=date(2026, 5, 1),
            start_time=time(9, 0),
            end_time=time(12, 0),
        )
        vip_item = next(item for item in result.items if item.name == "VIP专享8折")
        assert vip_item.discount_amount == Decimal("12.00")
        assert vip_item.payable_amount == Decimal("48.00")

    @pytest.mark.asyncio
    async def test_threshold_coupon_returned_for_frontend_check(self, db_session: AsyncSession, seed_room_and_seats, seed_coupons):
        # 满减门槛由前端按订单金额判定，后端不因门槛剔除券
        result = await coupon_service.list_available_coupons_for_booking(
            db_session,
            USER_ID,
            seat_id=seed_room_and_seats["quiet"].id,
            date=date(2026, 5, 1),
            start_time=time(9, 0),
            end_time=time(10, 0),
        )
        item = next(item for item in result.items if item.name == "满20减3")
        assert item.selectable is True
        assert item.min_order_amount == Decimal("20.00")

    @pytest.mark.asyncio
    async def test_expired_coupon_excluded(self, db_session: AsyncSession, seed_room_and_seats, seed_coupons):
        result = await coupon_service.list_available_coupons_for_booking(
            db_session,
            USER_ID,
            seat_id=seed_room_and_seats["quiet"].id,
            date=date(2026, 5, 1),
            start_time=time(9, 0),
            end_time=time(12, 0),
        )
        assert "过期券" not in [item.name for item in result.items]

    @pytest.mark.asyncio
    async def test_future_and_inactive_coupons_excluded(self, db_session: AsyncSession, seed_room_and_seats, seed_coupons):
        result = await coupon_service.list_available_coupons_for_booking(
            db_session,
            USER_ID,
            seat_id=seed_room_and_seats["quiet"].id,
            date=date(2026, 5, 1),
            start_time=time(9, 0),
            end_time=time(12, 0),
        )
        names = [item.name for item in result.items]
        assert "停用券" not in names
        assert "未生效券" not in names

    @pytest.mark.asyncio
    async def test_first_booking_excluded_with_history(self, db_session: AsyncSession, seed_room_and_seats, seed_coupons):
        db_session.add(
            Booking(
                seat_id=seed_room_and_seats["quiet"].id,
                user_id=USER_ID,
                room_id=seed_room_and_seats["room"].id,
                date=date(2026, 4, 29),
                start_time=time(8, 0),
                end_time=time(10, 0),
                status="completed",
                total_price=Decimal("30.00"),
            )
        )
        await db_session.flush()

        result = await coupon_service.list_available_coupons_for_booking(
            db_session,
            USER_ID,
            seat_id=seed_room_and_seats["quiet"].id,
            date=date(2026, 5, 1),
            start_time=time(9, 0),
            end_time=time(12, 0),
        )
        first_booking_item = next(item for item in result.items if item.name == "首单立减20")
        assert first_booking_item.selectable is False
        assert first_booking_item.unavailable_reason == "仅限首单用户"

    @pytest.mark.asyncio
    async def test_multiple_booking_history_rows_do_not_fail(self, db_session: AsyncSession, seed_room_and_seats, seed_coupons):
        db_session.add_all(
            [
                Booking(
                    seat_id=seed_room_and_seats["quiet"].id,
                    user_id=USER_ID,
                    room_id=seed_room_and_seats["room"].id,
                    date=date(2026, 4, 29),
                    start_time=time(8, 0),
                    end_time=time(10, 0),
                    status="in_progress",
                    total_price=Decimal("30.00"),
                ),
                Booking(
                    seat_id=seed_room_and_seats["vip"].id,
                    user_id=USER_ID,
                    room_id=seed_room_and_seats["room"].id,
                    date=date(2026, 4, 30),
                    start_time=time(10, 0),
                    end_time=time(12, 0),
                    status="completed",
                    total_price=Decimal("40.00"),
                ),
            ]
        )
        await db_session.flush()

        result = await coupon_service.list_available_coupons_for_booking(
            db_session,
            USER_ID,
            seat_id=seed_room_and_seats["vip"].id,
            date=date(2026, 5, 1),
            start_time=time(9, 0),
            end_time=time(12, 0),
        )

        items = {item.name: item for item in result.items}
        assert items["首单立减20"].selectable is False
        assert items["首单立减20"].unavailable_reason == "仅限首单用户"
        assert items["满20减3"].selectable is True
        assert items["VIP专享8折"].selectable is True

    @pytest.mark.asyncio
    async def test_available_result_not_include_used_coupon(self, db_session: AsyncSession, seed_room_and_seats, seed_coupons):
        result = await coupon_service.list_available_coupons_for_booking(
            db_session,
            USER_ID,
            seat_id=seed_room_and_seats["quiet"].id,
            date=date(2026, 5, 1),
            start_time=time(9, 0),
            end_time=time(12, 0),
        )
        assert "已使用券" not in [item.name for item in result.items]


async def _seed_claim_user(db_session: AsyncSession) -> User:
    user = User(
        id=uuid.UUID(USER_ID),
        phone="13800138000",
        nickname="新用户",
        password_hash="hashed",
    )
    db_session.add(user)
    await db_session.flush()
    return user


async def _seed_new_user_coupon(
    db_session: AsyncSession,
    *,
    is_active: bool = True,
    expires_at: datetime | None = None,
) -> Coupon:
    coupon = Coupon(
        name=coupon_service.NEW_USER_COUPON_NAME,
        description="新用户专享，首单立减10元",
        type="amount_off",
        discount_amount=Decimal("10.00"),
        discount_percent=None,
        min_order_amount=Decimal("0.00"),
        scope="first_booking",
        seat_zone=None,
        valid_from=NOW - timedelta(days=1),
        expires_at=expires_at or NOW + timedelta(days=30),
        is_active=is_active,
    )
    db_session.add(coupon)
    await db_session.flush()
    return coupon


class TestClaimNewUserCoupon:
    @pytest.mark.asyncio
    async def test_claim_success(self, db_session: AsyncSession):
        await _seed_claim_user(db_session)
        coupon = await _seed_new_user_coupon(db_session)

        result = await coupon_service.claim_new_user_coupon(db_session, USER_ID)

        assert result.coupon_id == coupon.id
        assert result.name == coupon_service.NEW_USER_COUPON_NAME
        assert result.status == "available"
        assert result.source_type == "new_user_banner"
        saved = await db_session.scalar(
            select(UserCoupon).where(UserCoupon.user_id == USER_ID)
        )
        assert saved is not None
        assert saved.coupon_id == coupon.id
        assert saved.status == "available"

    @pytest.mark.asyncio
    async def test_claim_twice_rejected(self, db_session: AsyncSession):
        await _seed_claim_user(db_session)
        coupon = await _seed_new_user_coupon(db_session)
        db_session.add(UserCoupon(user_id=USER_ID, coupon_id=coupon.id, status="used"))
        await db_session.flush()

        with pytest.raises(coupon_service.CouponAlreadyClaimedError) as exc_info:
            await coupon_service.claim_new_user_coupon(db_session, USER_ID)

        assert str(exc_info.value) == "您已领取过该优惠券"

    @pytest.mark.asyncio
    async def test_claim_rejected_for_user_with_booking_history(self, db_session: AsyncSession):
        await _seed_claim_user(db_session)
        await _seed_new_user_coupon(db_session)
        db_session.add(
            Booking(
                user_id=USER_ID,
                room_id=1,
                date=date(2026, 12, 1),
                start_time=time(9, 0),
                end_time=time(10, 0),
                status="in_progress",
                total_price=Decimal("10.00"),
            )
        )
        await db_session.flush()

        with pytest.raises(coupon_service.CouponNotEligibleError) as exc_info:
            await coupon_service.claim_new_user_coupon(db_session, USER_ID)

        assert str(exc_info.value) == "仅限新用户领取"

    @pytest.mark.asyncio
    async def test_claim_rejected_when_template_missing(self, db_session: AsyncSession):
        await _seed_claim_user(db_session)

        with pytest.raises(coupon_service.CouponUnavailableError) as exc_info:
            await coupon_service.claim_new_user_coupon(db_session, USER_ID)

        assert str(exc_info.value) == "活动暂未开放"

    @pytest.mark.asyncio
    async def test_claim_rejected_when_template_expired(self, db_session: AsyncSession):
        await _seed_claim_user(db_session)
        await _seed_new_user_coupon(
            db_session, expires_at=NOW - timedelta(hours=1)
        )

        with pytest.raises(coupon_service.CouponUnavailableError) as exc_info:
            await coupon_service.claim_new_user_coupon(db_session, USER_ID)

        assert str(exc_info.value) == "活动已结束"


class TestClaimCouponById:
    async def _seed_coupon(
        self,
        db_session: AsyncSession,
        *,
        scope: str = "all",
        is_active: bool = True,
        expires_at: datetime | None = None,
    ) -> Coupon:
        coupon = Coupon(
            name="轮播图活动券",
            description="轮播图领取",
            type="amount_off",
            discount_amount=Decimal("5.00"),
            discount_percent=None,
            min_order_amount=Decimal("0.00"),
            scope=scope,
            seat_zone=None,
            valid_from=NOW - timedelta(days=1),
            expires_at=expires_at or NOW + timedelta(days=30),
            is_active=is_active,
        )
        db_session.add(coupon)
        await db_session.flush()
        return coupon

    @pytest.mark.asyncio
    async def test_claim_by_id_success(self, db_session: AsyncSession):
        await _seed_claim_user(db_session)
        coupon = await self._seed_coupon(db_session)

        result = await coupon_service.claim_coupon(db_session, USER_ID, coupon.id)

        assert result.coupon_id == coupon.id
        assert result.status == "available"
        assert result.source_type == "banner"
        saved = await db_session.scalar(
            select(UserCoupon).where(UserCoupon.user_id == USER_ID)
        )
        assert saved is not None
        assert saved.coupon_id == coupon.id

    @pytest.mark.asyncio
    async def test_claim_by_id_twice_rejected(self, db_session: AsyncSession):
        await _seed_claim_user(db_session)
        coupon = await self._seed_coupon(db_session)
        db_session.add(UserCoupon(user_id=USER_ID, coupon_id=coupon.id, status="used"))
        await db_session.flush()

        with pytest.raises(coupon_service.CouponAlreadyClaimedError) as exc_info:
            await coupon_service.claim_coupon(db_session, USER_ID, coupon.id)

        assert str(exc_info.value) == "您已领取过该优惠券"

    @pytest.mark.asyncio
    async def test_claim_by_id_missing_coupon(self, db_session: AsyncSession):
        await _seed_claim_user(db_session)

        with pytest.raises(coupon_service.CouponUnavailableError) as exc_info:
            await coupon_service.claim_coupon(db_session, USER_ID, 99999)

        assert str(exc_info.value) == "活动暂未开放"

    @pytest.mark.asyncio
    async def test_claim_by_id_inactive_or_expired(self, db_session: AsyncSession):
        await _seed_claim_user(db_session)
        inactive = await self._seed_coupon(db_session, is_active=False)
        expired = await self._seed_coupon(
            db_session, expires_at=NOW - timedelta(hours=1)
        )

        with pytest.raises(coupon_service.CouponUnavailableError) as exc_info:
            await coupon_service.claim_coupon(db_session, USER_ID, inactive.id)
        assert str(exc_info.value) == "活动暂未开放"

        with pytest.raises(coupon_service.CouponUnavailableError) as exc_info:
            await coupon_service.claim_coupon(db_session, USER_ID, expired.id)
        assert str(exc_info.value) == "活动已结束"

    @pytest.mark.asyncio
    async def test_claim_by_id_first_booking_requires_new_user(self, db_session: AsyncSession):
        await _seed_claim_user(db_session)
        coupon = await self._seed_coupon(db_session, scope="first_booking")
        db_session.add(
            Booking(
                user_id=USER_ID,
                room_id=1,
                date=date(2026, 12, 1),
                start_time=time(9, 0),
                end_time=time(10, 0),
                status="completed",
                total_price=Decimal("10.00"),
            )
        )
        await db_session.flush()

        with pytest.raises(coupon_service.CouponNotEligibleError) as exc_info:
            await coupon_service.claim_coupon(db_session, USER_ID, coupon.id)

        assert str(exc_info.value) == "仅限新用户领取"

    @pytest.mark.asyncio
    async def test_claim_by_id_vip_only_requires_membership(self, db_session: AsyncSession):
        await _seed_claim_user(db_session)
        coupon = await self._seed_coupon(db_session, scope="vip_only")

        with pytest.raises(coupon_service.CouponNotEligibleError) as exc_info:
            await coupon_service.claim_coupon(db_session, USER_ID, coupon.id)

        assert str(exc_info.value) == "仅限VIP会员领取"
