"""积分抵扣测试：座位订单 / 课程订单 / 支付清理与取消退还。"""

import uuid
from datetime import UTC, date, datetime, timedelta, time
from decimal import Decimal
from types import SimpleNamespace
from unittest.mock import AsyncMock

import pytest
from httpx import AsyncClient
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.dependencies import get_current_user_id
from app.models.booking import Booking
from app.models.checkin import UserCheckinStats
from app.models.coupon import Coupon, UserCoupon
from app.models.course import Course
from app.models.course_lesson import CourseLesson
from app.models.course_schedule import CourseSchedule
from app.models.lesson_schedule import LessonSchedule
from app.models.seat import Seat
from app.models.study_room import StudyRoom
from app.models.teacher import Teacher
from app.models.user import User
from app.schemas.course_booking import CourseBookingCreate
from app.services import booking_service, points_service
from app.services.booking_payment_service import BookingPaymentService
from app.services.course_booking_service import CourseBookingService

USER_ID = uuid.UUID("11111111-1111-1111-1111-111111111111")
NOW = datetime.now(UTC)
PAY_CONFIG = SimpleNamespace(WECHAT_PAY_APPID="appid", WECHAT_PAY_MCHID="mchid")


@pytest.fixture
async def seed_room_seat(db_session: AsyncSession):
    room = StudyRoom(name="Test Room", address="123 Test St", status="open", min_price=10.00)
    db_session.add(room)
    await db_session.flush()

    seat_a = Seat(
        room_id=room.id,
        seat_number="A-01",
        zone="quiet",
        position="window",
        floor=3,
        price_per_hour=15.00,
        status="available",
        row=1,
        col=1,
    )
    db_session.add(seat_a)
    await db_session.flush()

    return {"room": room, "seat_a": seat_a}


@pytest.fixture
async def seed_booking_coupon(db_session: AsyncSession):
    coupon = Coupon(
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
    db_session.add(coupon)
    await db_session.flush()

    user_coupon = UserCoupon(user_id=str(USER_ID), coupon_id=coupon.id, status="available")
    db_session.add(user_coupon)
    await db_session.flush()
    return user_coupon


@pytest.fixture
async def auth_client(client: AsyncClient):
    app = client._transport.app
    app.dependency_overrides[get_current_user_id] = lambda: USER_ID
    yield client
    app.dependency_overrides.clear()


async def _seed_user_with_points(
    db_session: AsyncSession, points: int, balance: str = "100.00", phone: str = "18800000101"
) -> tuple[User, UserCheckinStats]:
    user = User(
        id=USER_ID,
        phone=phone,
        nickname="Points User",
        password_hash="hash",
        balance=Decimal(balance),
    )
    stats = UserCheckinStats(user_id=USER_ID, points=points)
    db_session.add_all([user, stats])
    await db_session.flush()
    return user, stats


async def _get_stats(db_session: AsyncSession) -> UserCheckinStats:
    return (
        await db_session.execute(
            select(UserCheckinStats).where(UserCheckinStats.user_id == USER_ID)
        )
    ).scalar_one()


async def _count_bookings(db_session: AsyncSession) -> int:
    rows = (await db_session.execute(select(Booking))).scalars().all()
    return len(rows)


class TestSeatBookingPoints:
    """座位订单积分抵扣与退还。"""

    @pytest.mark.asyncio
    async def test_create_booking_with_coupon_and_points(
        self,
        auth_client: AsyncClient,
        db_session: AsyncSession,
        seed_room_seat,
        seed_booking_coupon: UserCoupon,
    ):
        user, stats = await _seed_user_with_points(db_session, points=3000)
        seat = seed_room_seat["seat_a"]

        resp = await auth_client.post(
            "/api/v1/bookings",
            json={
                "seat_id": seat.id,
                "date": "2026-05-01",
                "start_time": "09:00",
                "end_time": "12:00",
                "coupon_id": seed_booking_coupon.id,
                "points_used": 2000,
            },
        )
        assert resp.status_code == 201
        data = resp.json()
        assert data["original_price"] == "45.00"
        assert data["discount_amount"] == "3.00"
        assert data["points_used"] == 2000
        assert float(data["points_discount"]) == 20.0
        assert data["total_price"] == "22.00"

        await db_session.refresh(stats)
        assert stats.points == 1000
        await db_session.refresh(user)
        assert user.balance == Decimal("78.00")

    @pytest.mark.asyncio
    async def test_points_must_be_multiple_of_100(
        self,
        auth_client: AsyncClient,
        db_session: AsyncSession,
        seed_room_seat,
    ):
        _, stats = await _seed_user_with_points(db_session, points=500)
        seat = seed_room_seat["seat_a"]

        resp = await auth_client.post(
            "/api/v1/bookings",
            json={
                "seat_id": seat.id,
                "date": "2026-05-01",
                "start_time": "09:00",
                "end_time": "12:00",
                "points_used": 150,
            },
        )
        assert resp.status_code == 400
        assert resp.json()["detail"] == "积分数必须为100的倍数"
        assert await _count_bookings(db_session) == 0
        await db_session.refresh(stats)
        assert stats.points == 500

    @pytest.mark.asyncio
    async def test_insufficient_points(
        self,
        auth_client: AsyncClient,
        db_session: AsyncSession,
        seed_room_seat,
    ):
        _, stats = await _seed_user_with_points(db_session, points=100)
        seat = seed_room_seat["seat_a"]

        resp = await auth_client.post(
            "/api/v1/bookings",
            json={
                "seat_id": seat.id,
                "date": "2026-05-01",
                "start_time": "09:00",
                "end_time": "12:00",
                "points_used": 200,
            },
        )
        assert resp.status_code == 400
        assert resp.json()["detail"] == "积分不足"
        assert await _count_bookings(db_session) == 0
        await db_session.refresh(stats)
        assert stats.points == 100

    @pytest.mark.asyncio
    async def test_points_discount_exceeds_payable(
        self,
        auth_client: AsyncClient,
        db_session: AsyncSession,
        seed_room_seat,
    ):
        _, stats = await _seed_user_with_points(db_session, points=3000)
        seat = seed_room_seat["seat_a"]

        resp = await auth_client.post(
            "/api/v1/bookings",
            json={
                "seat_id": seat.id,
                "date": "2026-05-01",
                "start_time": "09:00",
                "end_time": "10:00",
                "points_used": 2000,
            },
        )
        assert resp.status_code == 400
        assert resp.json()["detail"] == "积分抵扣金额不能超过应付金额"
        assert await _count_bookings(db_session) == 0
        await db_session.refresh(stats)
        assert stats.points == 3000

    @pytest.mark.asyncio
    async def test_create_booking_without_points_keeps_price(
        self,
        auth_client: AsyncClient,
        db_session: AsyncSession,
        seed_room_seat,
    ):
        _, stats = await _seed_user_with_points(db_session, points=500)
        seat = seed_room_seat["seat_a"]

        resp = await auth_client.post(
            "/api/v1/bookings",
            json={
                "seat_id": seat.id,
                "date": "2026-05-01",
                "start_time": "09:00",
                "end_time": "12:00",
            },
        )
        assert resp.status_code == 201
        data = resp.json()
        assert data["points_used"] == 0
        assert float(data["points_discount"]) == 0.0
        assert data["total_price"] == "45.00"
        await db_session.refresh(stats)
        assert stats.points == 500

    @pytest.mark.asyncio
    async def test_cancel_booking_restores_points(
        self,
        auth_client: AsyncClient,
        db_session: AsyncSession,
        seed_room_seat,
    ):
        user, stats = await _seed_user_with_points(db_session, points=500)
        seat = seed_room_seat["seat_a"]
        target_date = date.today() + timedelta(days=3)

        create_resp = await auth_client.post(
            "/api/v1/bookings",
            json={
                "seat_id": seat.id,
                "date": target_date.isoformat(),
                "start_time": "09:00",
                "end_time": "12:00",
                "points_used": 200,
            },
        )
        assert create_resp.status_code == 201
        booking_id = create_resp.json()["id"]
        assert create_resp.json()["total_price"] == "43.00"
        await db_session.refresh(stats)
        assert stats.points == 300

        cancel_resp = await auth_client.post(f"/api/v1/bookings/{booking_id}/cancel/")
        assert cancel_resp.status_code == 200
        assert cancel_resp.json()["status"] == "cancelled"
        await db_session.refresh(stats)
        assert stats.points == 500
        await db_session.refresh(user)
        assert user.balance == Decimal("100.00")

    @pytest.mark.asyncio
    async def test_admin_cancel_full_refund_restores_points(self, db_session: AsyncSession):
        _, stats = await _seed_user_with_points(db_session, points=300)
        booking = Booking(
            user_id=str(USER_ID),
            room_id=1,
            seat_id=None,
            date=date.today() + timedelta(days=3),
            start_time=time(9, 0),
            end_time=time(12, 0),
            status="pending_confirm",
            original_price=Decimal("45.00"),
            discount_amount=Decimal("0.00"),
            points_used=200,
            points_discount=Decimal("2.00"),
            total_price=Decimal("43.00"),
            payment_method="balance",
            payment_status="paid",
            booking_type="course",
        )
        db_session.add(booking)
        await db_session.flush()

        await booking_service.admin_cancel_booking(db_session, booking.id)

        await db_session.refresh(stats)
        assert stats.points == 500
        assert booking.status == "cancelled"


class TestSeatPaymentCleanupRestoresPoints:
    """微信支付超时/失败清理退还积分。"""

    @pytest.mark.asyncio
    async def test_failed_wechat_state_restores_points(self, db_session: AsyncSession):
        user = User(
            id=USER_ID,
            phone="18800000102",
            nickname="WeChat Points User",
            password_hash="hash",
            balance=Decimal("100.00"),
            wechat_openid="openid-123",
        )
        stats = UserCheckinStats(user_id=USER_ID, points=300)
        room = StudyRoom(name="Alpha Room", address="123 Test St", status="open", min_price=10)
        db_session.add_all([user, stats, room])
        await db_session.flush()

        booking = Booking(
            seat_id=None,
            user_id=str(USER_ID),
            room_id=room.id,
            date=date(2026, 5, 1),
            start_time=time(9, 0),
            end_time=time(12, 0),
            status="pending_start",
            original_price=Decimal("45.00"),
            discount_amount=Decimal("0.00"),
            points_used=200,
            points_discount=Decimal("2.00"),
            total_price=Decimal("43.00"),
            payment_method="wechat",
            payment_status="pending",
            payment_provider="wechat",
            payment_check_count=0,
            next_payment_check_at=datetime(2026, 5, 1, 9, 59, 59),
        )
        db_session.add(booking)
        await db_session.flush()

        wechat_client = AsyncMock()
        wechat_client.query_order.return_value = {"trade_state": "PAYERROR"}
        service = BookingPaymentService(db_session, wechat_client=wechat_client, config=PAY_CONFIG)

        count = await service.reconcile_pending_payments(now=datetime(2026, 5, 1, 10, 0, 0))

        assert count == 1
        assert booking.status == "cancelled"
        await db_session.refresh(stats)
        assert stats.points == 500


class TestCourseBookingPoints:
    """课程订单积分抵扣与退还。"""

    async def _seed_course(self, db_session: AsyncSession, first_lesson_date: date):
        db_session.add(StudyRoom(id=1, name="Room", address="Addr", status="open"))
        db_session.add(
            User(
                id=USER_ID,
                phone="18800000103",
                nickname="Course Points User",
                password_hash="hash",
                balance=Decimal("1000.00"),
            )
        )
        db_session.add(UserCheckinStats(user_id=USER_ID, points=3000))
        db_session.add(Course(id=1, room_id=1, name="固定班课", category="training", status="active"))
        db_session.add(Teacher(id=1, name="张老师"))
        db_session.add(
            CourseSchedule(
                id=1,
                course_id=1,
                teacher_id=1,
                start_date=first_lesson_date - timedelta(days=30),
                time_slots='[{"weekday": 5, "time_slot": "08:00-10:00"}]',
                price=Decimal("80.00"),
                schedule_type="fixed",
            )
        )
        db_session.add(CourseLesson(id=1, course_id=1, title="第1课", sort_order=1))
        db_session.add(CourseLesson(id=2, course_id=1, title="第2课", sort_order=2))
        db_session.add(
            LessonSchedule(
                schedule_id=1,
                lesson_id=1,
                lesson_date=first_lesson_date,
                lesson_time_slot="08:00-10:00",
                sort_order=0,
            )
        )
        db_session.add(
            LessonSchedule(
                schedule_id=1,
                lesson_id=2,
                lesson_date=first_lesson_date + timedelta(days=7),
                lesson_time_slot="08:00-10:00",
                sort_order=1,
            )
        )
        await db_session.flush()

    @pytest.mark.asyncio
    async def test_create_course_booking_with_points(self, db_session: AsyncSession):
        await self._seed_course(db_session, date.today() + timedelta(days=7))

        result = await CourseBookingService().create_course_booking(
            USER_ID,
            CourseBookingCreate(
                course_id=1,
                booking_type="fixed",
                lesson_ids=[1, 2],
                schedule_type="fixed",
                payment_method="balance",
                points_used=200,
            ),
            db_session,
        )

        assert result.points_used == 200
        assert float(result.points_discount) == 2.0
        assert float(result.total_price) == 158.0
        stats = await _get_stats(db_session)
        assert stats.points == 2800

    @pytest.mark.asyncio
    async def test_course_points_must_be_multiple_of_100(self, db_session: AsyncSession):
        await self._seed_course(db_session, date.today() + timedelta(days=7))

        with pytest.raises(points_service.PointsError, match="积分数必须为100的倍数"):
            await CourseBookingService().create_course_booking(
                USER_ID,
                CourseBookingCreate(
                    course_id=1,
                    booking_type="fixed",
                    lesson_ids=[1, 2],
                    schedule_type="fixed",
                    payment_method="balance",
                    points_used=150,
                ),
                db_session,
            )

        stats = await _get_stats(db_session)
        assert stats.points == 3000
        assert await _count_bookings(db_session) == 0

    @pytest.mark.asyncio
    async def test_course_insufficient_points(self, db_session: AsyncSession):
        await self._seed_course(db_session, date.today() + timedelta(days=7))
        stats = await _get_stats(db_session)
        stats.points = 100
        await db_session.flush()

        with pytest.raises(points_service.PointsError, match="积分不足"):
            await CourseBookingService().create_course_booking(
                USER_ID,
                CourseBookingCreate(
                    course_id=1,
                    booking_type="fixed",
                    lesson_ids=[1, 2],
                    schedule_type="fixed",
                    payment_method="balance",
                    points_used=200,
                ),
                db_session,
            )

        assert await _count_bookings(db_session) == 0

    @pytest.mark.asyncio
    async def test_cancel_course_booking_restores_points(self, db_session: AsyncSession):
        await self._seed_course(db_session, date.today() + timedelta(days=7))
        service = CourseBookingService()
        result = await service.create_course_booking(
            USER_ID,
            CourseBookingCreate(
                course_id=1,
                booking_type="fixed",
                lesson_ids=[1, 2],
                schedule_type="fixed",
                payment_method="balance",
                points_used=200,
            ),
            db_session,
        )
        stats = await _get_stats(db_session)
        assert stats.points == 2800

        await service.cancel_course_booking(result.booking_id, USER_ID, db_session)

        booking = (
            await db_session.execute(select(Booking).where(Booking.id == result.booking_id))
        ).scalar_one()
        assert booking.status == "cancelled"
        await db_session.refresh(stats)
        assert stats.points == 3000
