"""Unit tests for study_room_service module."""

import pytest
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.study_room import StudyRoom
from app.services import study_room_service


# ---------------------------------------------------------------------------
# Fixtures
# ---------------------------------------------------------------------------


@pytest.fixture
async def seed_study_rooms(db_session: AsyncSession):
    """Seed study rooms for tests."""
    rooms = [
        StudyRoom(
            name=f"Room {i}",
            description=f"Description {i}",
            cover_image="https://example.com/img.jpg",
            address=f"Address {i}",
            business_hours="08:00-22:00",
            status="open",
            min_price=10.0 + i,
        )
        for i in range(3)
    ]
    # One closed room
    rooms.append(
        StudyRoom(
            name="Closed Room",
            address="Nowhere",
            status="closed",
            min_price=5.0,
        )
    )
    for room in rooms:
        db_session.add(room)
    await db_session.flush()


# ---------------------------------------------------------------------------
# list_study_rooms
# ---------------------------------------------------------------------------


class TestListStudyRooms:
    @pytest.mark.asyncio
    async def test_list_open_only(self, db_session: AsyncSession, seed_study_rooms):
        """Only open rooms are returned."""
        result = await study_room_service.list_study_rooms(db_session)
        assert result.total == 3
        assert len(result.items) == 3

    @pytest.mark.asyncio
    async def test_pagination(self, db_session: AsyncSession, seed_study_rooms):
        """Pagination works correctly."""
        result = await study_room_service.list_study_rooms(db_session, page=1, page_size=2)
        assert result.total == 3
        assert len(result.items) == 2
        assert result.page_size == 2

    @pytest.mark.asyncio
    async def test_page_size_capped(self, db_session: AsyncSession, seed_study_rooms):
        """Page size is capped at MAX_PAGE_SIZE (50)."""
        result = await study_room_service.list_study_rooms(db_session, page_size=100)
        assert result.page_size == 50

    @pytest.mark.asyncio
    async def test_empty_db(self, db_session: AsyncSession):
        """Empty DB returns zero total and empty items."""
        result = await study_room_service.list_study_rooms(db_session)
        assert result.total == 0
        assert result.items == []

    @pytest.mark.asyncio
    async def test_available_seats(self, db_session: AsyncSession, seed_study_rooms):
        """available_seats counts seats with status=available; rooms without seats get None."""
        from app.models.seat import Seat

        rooms = (
            await db_session.execute(StudyRoom.__table__.select().where(StudyRoom.status == "open").order_by(StudyRoom.id))
        ).all()
        db_session.add(
            Seat(room_id=rooms[0].id, seat_number="A01", zone="A", price_per_hour=10.0, row=1, col=1)
        )
        db_session.add(
            Seat(room_id=rooms[0].id, seat_number="A02", zone="A", price_per_hour=10.0, row=1, col=2, status="occupied")
        )
        await db_session.flush()

        result = await study_room_service.list_study_rooms(db_session)
        by_id = {item.id: item.available_seats for item in result.items}
        assert by_id[rooms[0].id] == 1
        assert by_id[rooms[1].id] is None


# ---------------------------------------------------------------------------
# get_study_room
# ---------------------------------------------------------------------------


class TestGetStudyRoomBookedLessons:
    @pytest.mark.asyncio
    async def test_counts_only_active_statuses(self, db_session: AsyncSession):
        """培训室/综合室详情只统计待开始、进行中和已完成订单的课时。"""
        from datetime import date, time

        from app.models.booking import Booking
        from app.models.course import Course

        room = StudyRoom(
            name="培训室",
            address="地址",
            status="open",
            room_type="training",
            min_price=10.0,
        )
        db_session.add(room)
        await db_session.flush()
        course = Course(
            room_id=room.id, name="课程", category="skills", status="active"
        )
        db_session.add(course)
        await db_session.flush()

        def make_booking(status: str, lesson_ids: list[int]) -> Booking:
            return Booking(
                user_id="test-user",
                room_id=room.id,
                date=date(2026, 12, 1),
                start_time=time(9, 0),
                end_time=time(11, 0),
                status=status,
                total_price=100,
                booking_type="course",
                course_id=course.id,
                lesson_ids=lesson_ids,
            )

        db_session.add_all([
            make_booking("pending_start", [1, 2]),
            make_booking("in_progress", [3, 4, 5]),
            make_booking("completed", [6]),
            make_booking("cancelled", [7, 8]),
            make_booking("pending_confirm", [9]),
        ])
        await db_session.flush()

        item = await study_room_service.get_study_room(db_session, room.id)
        assert item.booked_lesson_count == 6

    @pytest.mark.asyncio
    async def test_study_room_has_no_booked_lessons(self, db_session: AsyncSession):
        """纯自习室不统计课程课时。"""
        room = StudyRoom(
            name="自习室", address="地址", status="open", room_type="study", min_price=10.0
        )
        db_session.add(room)
        await db_session.flush()

        item = await study_room_service.get_study_room(db_session, room.id)
        assert item.booked_lesson_count == 0
