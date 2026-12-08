"""线上视频订单序列化与购后视频接口测试（TDD）。"""

import uuid
from datetime import datetime
from decimal import Decimal

import pytest
from httpx import AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.dependencies import get_current_user_id
from app.models.booking import Booking
from app.models.course import Course
from app.models.course_lesson import CourseLesson
from app.models.study_room import StudyRoom
from app.models.user import User
from app.utils.timezone import CHINA_TIMEZONE

USER_ID = uuid.UUID("44444444-4444-4444-4444-444444444444")
OTHER_USER_ID = uuid.UUID("55555555-5555-5555-5555-555555555555")
TODAY = datetime.now(CHINA_TIMEZONE).date()


@pytest.fixture
async def auth_client(client: AsyncClient):
    app = client._transport.app
    app.dependency_overrides[get_current_user_id] = lambda: USER_ID
    yield client
    app.dependency_overrides.pop(get_current_user_id, None)


@pytest.fixture
async def seed(db_session: AsyncSession):
    room = StudyRoom(name="视频教室", address="测试地址", status="open", min_price=10.0)
    db_session.add(room)
    await db_session.flush()

    course = Course(
        room_id=room.id,
        name="线上视频课",
        category="music",
        status="active",
        cover_image="https://cdn.example.com/covers/video.png",
    )
    db_session.add(course)
    await db_session.flush()

    lessons = [
        CourseLesson(
            course_id=course.id,
            title="第1讲",
            duration_minutes=30,
            price=Decimal("10.00"),
            video_url="https://cdn.example.com/videos/1.mp4",
            sort_order=1,
        ),
        CourseLesson(
            course_id=course.id,
            title="第2讲",
            duration_minutes=45,
            price=Decimal("25.50"),
            video_url="https://cdn.example.com/videos/2.mp4",
            sort_order=2,
        ),
    ]
    db_session.add_all(lessons)

    user = User(
        id=USER_ID,
        phone="18800000444",
        nickname="视频订单用户",
        password_hash="hash",
        balance=Decimal("1000.00"),
    )
    db_session.add(user)
    await db_session.flush()

    return {"room": room, "course": course, "lessons": lessons, "user": user}


async def _create_video_booking(
    client: AsyncClient,
    seed,
    lesson_indexes: list[int],
) -> int:
    course = seed["course"]
    lessons = seed["lessons"]
    resp = await client.post(
        "/api/v1/course-bookings",
        json={
            "course_id": course.id,
            "booking_type": "video",
            "schedule_type": "video",
            "lesson_ids": [lessons[i].id for i in lesson_indexes],
            "payment_method": "balance",
        },
    )
    assert resp.status_code == 201, resp.text
    return resp.json()["booking_id"]


@pytest.mark.asyncio
async def test_list_video_booking_serialization(
    auth_client: AsyncClient, seed
):
    booking_id = await _create_video_booking(auth_client, seed, [0, 1])

    resp = await auth_client.get("/api/v1/bookings", params={"status": "completed"})

    assert resp.status_code == 200, resp.text
    item = next(i for i in resp.json()["items"] if i["id"] == booking_id)
    assert item["schedule_type"] == "video"
    assert item["end_date"] == TODAY.isoformat()
    assert item["schedule"] is None
    assert item["lesson_schedules"] == []


@pytest.mark.asyncio
async def test_get_video_booking_detail_serialization(
    auth_client: AsyncClient, seed
):
    booking_id = await _create_video_booking(auth_client, seed, [1])

    resp = await auth_client.get(f"/api/v1/bookings/{booking_id}")

    assert resp.status_code == 200, resp.text
    data = resp.json()
    assert data["schedule_type"] == "video"
    assert data["end_date"] == TODAY.isoformat()
    assert data["schedule"] is None
    assert data["lesson_schedules"] == []
    assert data["lesson_titles"] == ["第2讲"]


@pytest.mark.asyncio
async def test_get_purchased_videos_success(auth_client: AsyncClient, seed):
    booking_id = await _create_video_booking(auth_client, seed, [1, 0])

    resp = await auth_client.get(f"/api/v1/course-bookings/{booking_id}/videos")

    assert resp.status_code == 200, resp.text
    data = resp.json()
    assert data["booking_id"] == booking_id
    assert data["course_name"] == "线上视频课"
    assert data["course_cover"] == "https://cdn.example.com/covers/video.png"
    assert [lesson["lesson_id"] for lesson in data["lessons"]] == [
        seed["lessons"][0].id,
        seed["lessons"][1].id,
    ]
    assert data["lessons"][0]["video_url"] == "https://cdn.example.com/videos/1.mp4"
    assert data["lessons"][0]["title"] == "第1讲"
    assert data["lessons"][0]["id"] == seed["lessons"][0].id
    assert data["lessons"][0]["duration_minutes"] == 30
    assert data["lessons"][1]["price"] == "25.50"


@pytest.mark.asyncio
async def test_list_purchased_video_courses(auth_client: AsyncClient, seed):
    booking_id = await _create_video_booking(auth_client, seed, [0, 1])

    resp = await auth_client.get("/api/v1/course-bookings/video-courses")

    assert resp.status_code == 200, resp.text
    data = resp.json()
    assert data["total"] == 1
    item = data["items"][0]
    assert item["booking_id"] == booking_id
    assert item["course_id"] == seed["course"].id
    assert item["course_name"] == "线上视频课"
    assert item["cover_image"] == "https://cdn.example.com/covers/video.png"
    assert item["lesson_count"] == 2


@pytest.mark.asyncio
async def test_list_purchased_video_courses_excludes_unpaid_and_other_users(
    auth_client: AsyncClient, db_session: AsyncSession, seed
):
    course = seed["course"]
    lessons = seed["lessons"]
    common = dict(
        room_id=course.room_id,
        seat_id=None,
        date=TODAY,
        start_time=datetime.now(CHINA_TIMEZONE).time(),
        end_time=datetime.now(CHINA_TIMEZONE).time(),
        original_price=Decimal("25.50"),
        discount_amount=Decimal("0.00"),
        total_price=Decimal("25.50"),
        payment_method="wechat",
        booking_type="course",
        course_id=course.id,
        lesson_ids=[lessons[1].id],
        schedule_type="video",
    )
    db_session.add_all([
        Booking(user_id=str(USER_ID), status="pending_start", payment_status="pending", **common),
        Booking(user_id=str(OTHER_USER_ID), status="completed", payment_status="paid", **common),
    ])
    await db_session.flush()

    resp = await auth_client.get("/api/v1/course-bookings/video-courses")

    assert resp.status_code == 200, resp.text
    assert resp.json()["total"] == 0
    assert resp.json()["items"] == []


@pytest.mark.asyncio
async def test_get_purchased_videos_rejects_non_video_order(
    auth_client: AsyncClient, db_session: AsyncSession, seed
):
    course = seed["course"]
    lessons = seed["lessons"]
    booking = Booking(
        user_id=str(USER_ID),
        room_id=course.room_id,
        seat_id=None,
        date=TODAY,
        start_time=datetime.now(CHINA_TIMEZONE).time(),
        end_time=datetime.now(CHINA_TIMEZONE).time(),
        status="completed",
        original_price=Decimal("25.50"),
        discount_amount=Decimal("0.00"),
        total_price=Decimal("25.50"),
        payment_method="balance",
        payment_status="paid",
        booking_type="course",
        course_id=course.id,
        lesson_ids=[lessons[1].id],
        schedule_type="fixed",
    )
    db_session.add(booking)
    await db_session.flush()

    resp = await auth_client.get(f"/api/v1/course-bookings/{booking.id}/videos")

    assert resp.status_code == 400


@pytest.mark.asyncio
async def test_get_purchased_videos_rejects_unpaid_order(
    auth_client: AsyncClient, db_session: AsyncSession, seed
):
    course = seed["course"]
    lessons = seed["lessons"]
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
        booking_type="course",
        course_id=course.id,
        lesson_ids=[lessons[1].id],
        schedule_type="video",
    )
    db_session.add(booking)
    await db_session.flush()

    resp = await auth_client.get(f"/api/v1/course-bookings/{booking.id}/videos")

    assert resp.status_code == 400


@pytest.mark.asyncio
async def test_get_purchased_videos_other_user_returns_404(
    auth_client: AsyncClient, db_session: AsyncSession, seed
):
    course = seed["course"]
    lessons = seed["lessons"]
    other = User(
        id=OTHER_USER_ID,
        phone="18800000555",
        nickname="别人",
        password_hash="hash",
        balance=Decimal("0.00"),
    )
    db_session.add(other)
    await db_session.flush()
    booking = Booking(
        user_id=str(OTHER_USER_ID),
        room_id=course.room_id,
        seat_id=None,
        date=TODAY,
        start_time=datetime.now(CHINA_TIMEZONE).time(),
        end_time=datetime.now(CHINA_TIMEZONE).time(),
        status="completed",
        original_price=Decimal("25.50"),
        discount_amount=Decimal("0.00"),
        total_price=Decimal("25.50"),
        payment_method="balance",
        payment_status="paid",
        booking_type="course",
        course_id=course.id,
        lesson_ids=[lessons[1].id],
        schedule_type="video",
    )
    db_session.add(booking)
    await db_session.flush()

    resp = await auth_client.get(f"/api/v1/course-bookings/{booking.id}/videos")

    assert resp.status_code == 404
