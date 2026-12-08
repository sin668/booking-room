"""课时费用与视频字段持久化测试（TDD）。"""

from decimal import Decimal

import pytest
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.course import Course
from app.models.study_room import StudyRoom
from app.schemas.admin_course import AdminLessonCreate, AdminLessonUpdate
from app.services.admin_course_service import AdminCourseService


@pytest.fixture
async def seed_course(db_session: AsyncSession):
    room = StudyRoom(name="测试教室", address="测试地址", status="open", min_price=10.0)
    db_session.add(room)
    await db_session.flush()
    course = Course(room_id=room.id, name="测试课程", category="music", status="active")
    db_session.add(course)
    await db_session.flush()
    return course


@pytest.mark.asyncio
async def test_create_lesson_persists_price_and_video(db_session, seed_course):
    service = AdminCourseService()

    item = await service.create_lesson(
        db_session,
        seed_course.id,
        AdminLessonCreate(
            title="第1课",
            price=Decimal("19.90"),
            video_url="https://cdn.example.com/videos/1.mp4",
        ),
    )

    assert item.price == Decimal("19.90")
    assert item.video_url == "https://cdn.example.com/videos/1.mp4"


@pytest.mark.asyncio
async def test_update_lesson_keeps_omitted_video(db_session, seed_course):
    service = AdminCourseService()
    created = await service.create_lesson(
        db_session,
        seed_course.id,
        AdminLessonCreate(
            title="第1课",
            price=Decimal("9.00"),
            video_url="https://cdn.example.com/videos/1.mp4",
        ),
    )

    updated = await service.update_lesson(
        db_session, created.id, AdminLessonUpdate(title="第1课（改）")
    )

    assert updated is not None
    assert updated.title == "第1课（改）"
    assert updated.price == Decimal("9.00")
    assert updated.video_url == "https://cdn.example.com/videos/1.mp4"


@pytest.mark.asyncio
async def test_update_lesson_can_clear_video_explicitly(db_session, seed_course):
    service = AdminCourseService()
    created = await service.create_lesson(
        db_session,
        seed_course.id,
        AdminLessonCreate(
            title="第1课",
            video_url="https://cdn.example.com/videos/1.mp4",
        ),
    )

    updated = await service.update_lesson(
        db_session, created.id, AdminLessonUpdate(video_url=None)
    )

    assert updated is not None
    assert updated.video_url is None
