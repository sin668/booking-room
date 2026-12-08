"""线上视频课时查询、下单与状态推进测试（TDD）。"""

import uuid
from datetime import datetime
from decimal import Decimal

import pytest
from httpx import AsyncClient
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.dependencies import get_current_user_id
from app.models.booking import Booking
from app.models.course import Course
from app.models.course_lesson import CourseLesson
from app.models.course_schedule import CourseSchedule
from app.models.study_room import StudyRoom
from app.models.user import User
from app.utils.timezone import CHINA_TIMEZONE

USER_ID = uuid.UUID("33333333-3333-3333-3333-333333333333")
TODAY = datetime.now(CHINA_TIMEZONE).date()


@pytest.fixture
async def auth_client(client: AsyncClient):
    app = client._transport.app
    app.dependency_overrides[get_current_user_id] = lambda: USER_ID
    yield client
    app.dependency_overrides.pop(get_current_user_id, None)


@pytest.fixture
async def seed_video_course(db_session: AsyncSession):
    room = StudyRoom(name="视频教室", address="测试地址", status="open", min_price=10.0)
    db_session.add(room)
    await db_session.flush()

    course = Course(
        room_id=room.id,
        name="线上视频课",
        category="music",
        status="active",
    )
    db_session.add(course)
    await db_session.flush()

    db_session.add(
        CourseSchedule(
            course_id=course.id,
            price=Decimal("80.00"),
            custom_price=Decimal("200.00"),
            schedule_type="fixed",
            schedule_status="in_progress",
        )
    )

    lessons = [
        CourseLesson(
            course_id=course.id,
            title="第1讲 试听",
            duration_minutes=30,
            price=Decimal("0.00"),
            video_url="https://cdn.example.com/videos/1.mp4",
            sort_order=1,
            is_free_preview=True,
        ),
        CourseLesson(
            course_id=course.id,
            title="第2讲",
            duration_minutes=45,
            price=Decimal("25.50"),
            video_url="https://cdn.example.com/videos/2.mp4",
            sort_order=2,
        ),
        CourseLesson(
            course_id=course.id,
            title="第3讲 无视频",
            duration_minutes=45,
            price=Decimal("30.00"),
            video_url=None,
            sort_order=3,
        ),
    ]
    db_session.add_all(lessons)

    user = User(
        id=USER_ID,
        phone="18800000123",
        nickname="视频用户",
        password_hash="hash",
        balance=Decimal("1000.00"),
        wechat_openid="openid-video-user",
    )
    db_session.add(user)
    await db_session.flush()

    return {"room": room, "course": course, "lessons": lessons, "user": user}


@pytest.mark.asyncio
async def test_lessons_api_returns_price_and_has_video(
    auth_client: AsyncClient, seed_video_course
):
    course = seed_video_course["course"]

    resp = await auth_client.get(f"/api/v1/courses/{course.id}/lessons")

    assert resp.status_code == 200
    lessons = resp.json()["lessons"]
    assert [lesson["has_video"] for lesson in lessons] == [True, True, False]
    assert lessons[1]["price"] == "25.50"
    for lesson in lessons:
        assert "video_url" not in lesson


@pytest.mark.asyncio
async def test_create_video_booking_with_balance_completes(
    auth_client: AsyncClient, db_session: AsyncSession, seed_video_course
):
    course = seed_video_course["course"]
    lessons = seed_video_course["lessons"]

    resp = await auth_client.post(
        "/api/v1/course-bookings",
        json={
            "course_id": course.id,
            "booking_type": "video",
            "schedule_type": "video",
            "lesson_ids": [lessons[0].id, lessons[1].id],
            "payment_method": "balance",
        },
    )

    assert resp.status_code == 201, resp.text
    data = resp.json()
    assert data["booking_type"] == "course"
    assert data["schedule_type"] == "video"
    assert data["original_price"] == 25.5
    assert data["total_price"] == 25.5

    booking = (
        await db_session.execute(select(Booking).where(Booking.id == data["booking_id"]))
    ).scalar_one()
    assert booking.status == "completed"
    assert booking.payment_status == "paid"
    assert booking.schedule_type == "video"
    assert booking.schedule_id is None
    assert booking.time_slots is None
    assert booking.date == TODAY


@pytest.mark.asyncio
async def test_create_video_booking_rejects_lesson_without_video(
    auth_client: AsyncClient, db_session: AsyncSession, seed_video_course
):
    course = seed_video_course["course"]
    lessons = seed_video_course["lessons"]

    resp = await auth_client.post(
        "/api/v1/course-bookings",
        json={
            "course_id": course.id,
            "booking_type": "video",
            "schedule_type": "video",
            "lesson_ids": [lessons[1].id, lessons[2].id],
            "payment_method": "balance",
        },
    )

    assert resp.status_code == 400
    assert "视频" in resp.json()["detail"]
    bookings = (await db_session.execute(select(Booking))).scalars().all()
    assert bookings == []


@pytest.mark.asyncio
async def test_create_video_booking_with_wechat_returns_payment_params(
    auth_client: AsyncClient,
    db_session: AsyncSession,
    seed_video_course,
    monkeypatch,
):
    import app.api.routes.course_booking as course_booking_route

    class FakeWechatClient:
        async def create_jsapi_prepay(self, **kwargs):
            return "prepay-id"

        async def build_jsapi_payment_params(self, prepay_id):
            return {
                "timeStamp": "1",
                "nonceStr": "n",
                "package": f"prepay_id={prepay_id}",
                "signType": "RSA",
                "paySign": "s",
            }

    monkeypatch.setattr(
        course_booking_route, "build_wechat_pay_client", lambda: FakeWechatClient()
    )

    course = seed_video_course["course"]
    lessons = seed_video_course["lessons"]

    resp = await auth_client.post(
        "/api/v1/course-bookings",
        json={
            "course_id": course.id,
            "booking_type": "video",
            "schedule_type": "video",
            "lesson_ids": [lessons[1].id],
            "payment_method": "wechat",
        },
    )

    assert resp.status_code == 201, resp.text
    data = resp.json()
    assert data["payment_params"]["package"] == "prepay_id=prepay-id"
    booking = (
        await db_session.execute(select(Booking).where(Booking.id == data["booking_id"]))
    ).scalar_one()
    assert booking.status == "pending_start"
    assert booking.payment_status == "pending"


@pytest.mark.asyncio
async def test_video_wechat_callback_marks_completed(db_session: AsyncSession, seed_video_course):
    from app.services.booking_payment_service import BookingPaymentService

    course = seed_video_course["course"]
    lessons = seed_video_course["lessons"]
    user = seed_video_course["user"]
    booking = Booking(
        user_id=str(USER_ID),
        room_id=course.room_id,
        seat_id=None,
        date=TODAY,
        start_time=datetime.now(CHINA_TIMEZONE).time(),
        end_time=datetime.now(CHINA_TIMEZONE).time(),
        status="pending_start",
        original_price=Decimal("25.50"),
        discount_amount=Decimal("0.00"),
        total_price=Decimal("25.50"),
        payment_method="wechat",
        payment_status="pending",
        payment_provider="wechat",
        booking_type="course",
        course_id=course.id,
        lesson_ids=[lessons[1].id],
        schedule_type="video",
    )
    db_session.add(booking)
    await db_session.flush()

    service = BookingPaymentService(db_session, wechat_client=None)
    status = await service._determine_course_booking_status(booking)

    assert status == "completed"


def test_booking_type_must_match_schedule_type():
    """booking_type 与 schedule_type 不一致时应被 Schema 拒绝。"""
    from pydantic import ValidationError

    from app.schemas.course_booking import CourseBookingCreate

    with pytest.raises(ValidationError):
        CourseBookingCreate(
            course_id=1,
            booking_type="fixed",
            lesson_ids=[1],
            schedule_type="video",
            payment_method="balance",
        )


@pytest.mark.asyncio
async def test_pay_pending_video_booking_with_balance_completes(
    auth_client: AsyncClient,
    db_session: AsyncSession,
    seed_video_course,
    monkeypatch,
):
    """微信下单后的线上视频订单，用余额补支付后应直接 completed。"""
    import app.api.routes.course_booking as course_booking_route

    class FakeWechatClient:
        async def create_jsapi_prepay(self, **kwargs):
            return "prepay-id"

        async def build_jsapi_payment_params(self, prepay_id):
            return {"package": f"prepay_id={prepay_id}"}

    monkeypatch.setattr(
        course_booking_route, "build_wechat_pay_client", lambda: FakeWechatClient()
    )

    course = seed_video_course["course"]
    lessons = seed_video_course["lessons"]

    create_resp = await auth_client.post(
        "/api/v1/course-bookings",
        json={
            "course_id": course.id,
            "booking_type": "video",
            "schedule_type": "video",
            "lesson_ids": [lessons[1].id],
            "payment_method": "wechat",
        },
    )
    assert create_resp.status_code == 201, create_resp.text
    booking_id = create_resp.json()["booking_id"]

    pay_resp = await auth_client.post(
        f"/api/v1/bookings/{booking_id}/pay",
        json={"payment_method": "balance"},
    )
    assert pay_resp.status_code == 200, pay_resp.text

    booking = (await db_session.execute(select(Booking).where(Booking.id == booking_id))).scalar_one()
    assert booking.status == "completed"
    assert booking.payment_status == "paid"
