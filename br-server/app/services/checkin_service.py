import calendar
import uuid
from datetime import date, datetime, timedelta
from zoneinfo import ZoneInfo

from fastapi import HTTPException, status
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.booking import Booking
from app.models.checkin import CheckinRecord, UserCheckinStats
from app.models.course import Course
from app.models.seat import Seat
from app.models.study_room import StudyRoom
from app.schemas.checkin import (
    CheckinActionResponse,
    CheckinCalendarMark,
    CheckinSummaryResponse,
    PointsRecordBooking,
    PointsRecordItem,
    PointsRecordsResponse,
)

CHINA_TIMEZONE = ZoneInfo("Asia/Shanghai")
INITIAL_MAKEUP_CARDS = 2
DAILY_REWARD_POINTS = 5
WEEKLY_BONUS_POINTS = 20
WEEKLY_BONUS_INTERVAL = 7
CARD_REWARD_INTERVAL = 30
MAKEUP_WINDOW_DAYS = 30


def _today() -> date:
    return datetime.now(CHINA_TIMEZONE).date()


async def _get_or_create_stats(
    db: AsyncSession, user_id: uuid.UUID
) -> UserCheckinStats:
    stats = await db.get(UserCheckinStats, user_id)
    if stats is None:
        stats = UserCheckinStats(
            user_id=user_id,
            points=0,
            makeup_cards=INITIAL_MAKEUP_CARDS,
        )
        db.add(stats)
        await db.flush()
    return stats


async def _get_signed_dates(db: AsyncSession, user_id: uuid.UUID) -> set[date]:
    result = await db.execute(
        select(CheckinRecord.checkin_date).where(CheckinRecord.user_id == user_id)
    )
    return set(result.scalars().all())


def _calculate_streak(signed_dates: set[date], today: date) -> int:
    cursor = today if today in signed_dates else today - timedelta(days=1)
    streak = 0
    while cursor in signed_dates:
        streak += 1
        cursor -= timedelta(days=1)
    return streak


async def get_condition_metrics(
    db: AsyncSession, user_id: uuid.UUID, today: date | None = None
) -> tuple[int, int]:
    """活动条件口径：当前连续签到天数与历史累计签到天数。"""
    today = today or _today()
    signed_dates = await _get_signed_dates(db, user_id)
    return _calculate_streak(signed_dates, today), len(signed_dates)


def _is_missed(
    day: date, signed_dates: set[date], first_date: date | None, today: date
) -> bool:
    return (
        first_date is not None
        and first_date <= day < today
        and day not in signed_dates
    )


def _collect_makeup_dates(
    signed_dates: set[date], first_date: date | None, today: date
) -> list[date]:
    if first_date is None:
        return []
    cursor = max(first_date, today - timedelta(days=MAKEUP_WINDOW_DAYS))
    dates: list[date] = []
    while cursor < today:
        if cursor not in signed_dates:
            dates.append(cursor)
        cursor += timedelta(days=1)
    return dates


def _build_summary(
    signed_dates: set[date],
    stats: UserCheckinStats,
    today: date,
    month: date,
) -> CheckinSummaryResponse:
    first_date = min(signed_dates) if signed_dates else None
    _, days_in_month = calendar.monthrange(month.year, month.month)

    calendar_mark = []
    for day_number in range(1, days_in_month + 1):
        day = date(month.year, month.month, day_number)
        missed = _is_missed(day, signed_dates, first_date, today)
        calendar_mark.append(
            CheckinCalendarMark(
                date=day,
                signed=day in signed_dates,
                missed=missed,
                makeup_eligible=missed
                and (today - day).days <= MAKEUP_WINDOW_DAYS,
            )
        )

    return CheckinSummaryResponse(
        today=today,
        today_signed=today in signed_dates,
        streak=_calculate_streak(signed_dates, today),
        total_days=len(signed_dates),
        points=stats.points,
        makeup_cards=stats.makeup_cards,
        calendar_mark=calendar_mark,
        missed_dates=_collect_makeup_dates(signed_dates, first_date, today),
    )


async def get_summary(
    db: AsyncSession, user_id: uuid.UUID, month: date
) -> CheckinSummaryResponse:
    stats = await _get_or_create_stats(db, user_id)
    signed_dates = await _get_signed_dates(db, user_id)
    return _build_summary(signed_dates, stats, _today(), month)


async def check_in(
    db: AsyncSession, user_id: uuid.UUID
) -> CheckinActionResponse:
    today = _today()
    stats = await _get_or_create_stats(db, user_id)

    existing = await db.execute(
        select(CheckinRecord.id).where(
            CheckinRecord.user_id == user_id,
            CheckinRecord.checkin_date == today,
        )
    )
    if existing.scalar_one_or_none() is not None:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="今日已签到",
        )

    db.add(CheckinRecord(user_id=user_id, checkin_date=today, source="daily"))
    try:
        await db.flush()
    except IntegrityError:
        await db.rollback()
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="今日已签到",
        )

    signed_dates = await _get_signed_dates(db, user_id)
    streak = _calculate_streak(signed_dates, today)

    reward_points = DAILY_REWARD_POINTS
    if streak % WEEKLY_BONUS_INTERVAL == 0:
        reward_points += WEEKLY_BONUS_POINTS

    reward_cards = 0
    if streak % CARD_REWARD_INTERVAL == 0:
        reward_cards = 1
        stats.makeup_cards += reward_cards

    stats.points += reward_points
    await db.flush()

    return CheckinActionResponse(
        summary=_build_summary(signed_dates, stats, today, today.replace(day=1)),
        reward_points=reward_points,
        reward_cards=reward_cards,
    )


async def make_up(
    db: AsyncSession, user_id: uuid.UUID, dates: list[date]
) -> CheckinActionResponse:
    today = _today()
    unique_dates = set(dates)
    if len(unique_dates) != len(dates):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="补签日期不能重复",
        )

    stats = await _get_or_create_stats(db, user_id)
    signed_dates = await _get_signed_dates(db, user_id)
    first_date = min(signed_dates) if signed_dates else None
    if first_date is None:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="暂无可补签的漏签日期",
        )

    ordered_dates = sorted(unique_dates)
    for day in ordered_dates:
        if day >= today:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"{day.isoformat()} 不是可补签的历史日期",
            )
        if (today - day).days > MAKEUP_WINDOW_DAYS:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"{day.isoformat()} 超出近 {MAKEUP_WINDOW_DAYS} 天补签范围",
            )
        if day < first_date:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"{day.isoformat()} 早于首次签到日期",
            )
        if day in signed_dates:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"{day.isoformat()} 已签到",
            )

    if stats.makeup_cards < len(ordered_dates):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="补签卡不足",
        )

    db.add_all(
        [
            CheckinRecord(user_id=user_id, checkin_date=day, source="makeup")
            for day in ordered_dates
        ]
    )
    try:
        await db.flush()
    except IntegrityError:
        await db.rollback()
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="补签日期已存在签到记录",
        )

    stats.makeup_cards -= len(ordered_dates)
    await db.flush()

    signed_dates |= unique_dates
    return CheckinActionResponse(
        summary=_build_summary(signed_dates, stats, today, today.replace(day=1)),
        restored_dates=ordered_dates,
    )


async def _build_checkin_point_events(
    db: AsyncSession, user_id: uuid.UUID
) -> list[PointsRecordItem]:
    """按签到记录创建顺序重放，还原每条签到当时的奖励积分。"""
    result = await db.execute(
        select(CheckinRecord)
        .where(CheckinRecord.user_id == user_id)
        .order_by(CheckinRecord.created_at.asc(), CheckinRecord.id.asc())
    )
    signed_dates: set[date] = set()
    items: list[PointsRecordItem] = []
    for record in result.scalars().all():
        signed_dates.add(record.checkin_date)
        if record.source != "daily":
            continue
        streak = _calculate_streak(signed_dates, record.checkin_date)
        bonus = WEEKLY_BONUS_POINTS if streak % WEEKLY_BONUS_INTERVAL == 0 else 0
        items.append(
            PointsRecordItem(
                id=f"checkin-{record.id}",
                type="checkin",
                points=DAILY_REWARD_POINTS + bonus,
                occurred_at=record.created_at,
                checkin_date=record.checkin_date,
                streak=streak,
                bonus_points=bonus,
            )
        )
    return items


def _format_clock(value: object) -> str:
    return value.strftime("%H:%M") if hasattr(value, "strftime") else ""


def _build_booking_context(
    booking: Booking,
    room: StudyRoom | None,
    seat: Seat | None,
    course: Course | None,
) -> PointsRecordBooking:
    if booking.booking_type == "course" or course is not None:
        title = course.name if course is not None else (room.name if room else "课程预约")
        subtitle = (
            f"开课日期 {booking.date:%Y-%m-%d}" if booking.date else "课程预约"
        )
        return PointsRecordBooking(
            id=booking.id,
            booking_type="course",
            title=title,
            subtitle=subtitle,
            booking_date=booking.date,
        )

    title = room.name if room is not None else "自习室座位"
    parts: list[str] = []
    if seat is not None:
        parts.append(f"{seat.seat_number}号座")
    date_text = f"{booking.date:%m月%d日}" if booking.date else ""
    clock = f"{_format_clock(booking.start_time)}-{_format_clock(booking.end_time)}".strip("-")
    period = " ".join(part for part in (date_text, clock) if part)
    if period:
        parts.append(period)
    return PointsRecordBooking(
        id=booking.id,
        booking_type="seat",
        title=title,
        subtitle=" · ".join(parts) or "座位预约",
        booking_date=booking.date,
    )


async def _load_booking_contexts(
    db: AsyncSession, bookings: list[Booking]
) -> dict[int, PointsRecordBooking]:
    room_ids = {booking.room_id for booking in bookings if booking.room_id}
    seat_ids = {booking.seat_id for booking in bookings if booking.seat_id}
    course_ids = {booking.course_id for booking in bookings if booking.course_id}

    rooms: dict[int, StudyRoom] = {}
    if room_ids:
        rows = (await db.execute(select(StudyRoom).where(StudyRoom.id.in_(room_ids)))).scalars()
        rooms = {row.id: row for row in rows}

    seats: dict[int, Seat] = {}
    if seat_ids:
        rows = (await db.execute(select(Seat).where(Seat.id.in_(seat_ids)))).scalars()
        seats = {row.id: row for row in rows}

    courses: dict[int, Course] = {}
    if course_ids:
        rows = (await db.execute(select(Course).where(Course.id.in_(course_ids)))).scalars()
        courses = {row.id: row for row in rows}

    return {
        booking.id: _build_booking_context(
            booking,
            rooms.get(booking.room_id),
            seats.get(booking.seat_id) if booking.seat_id else None,
            courses.get(booking.course_id) if booking.course_id else None,
        )
        for booking in bookings
    }


async def _build_booking_point_events(
    db: AsyncSession, user_id: uuid.UUID
) -> list[PointsRecordItem]:
    result = await db.execute(
        select(Booking)
        .where(Booking.user_id == str(user_id), Booking.points_used > 0)
        .order_by(Booking.created_at.asc(), Booking.id.asc())
    )
    bookings = list(result.scalars().all())
    if not bookings:
        return []

    contexts = await _load_booking_contexts(db, bookings)
    items: list[PointsRecordItem] = []
    for booking in bookings:
        points_used = int(booking.points_used or 0)
        if points_used <= 0:
            continue
        context = contexts.get(booking.id)
        discount = float(booking.points_discount or 0)
        items.append(
            PointsRecordItem(
                id=f"booking-{booking.id}-deduct",
                type="deduction",
                points=-points_used,
                occurred_at=booking.created_at,
                points_discount=discount,
                booking=context,
            )
        )
        if booking.status == "cancelled":
            items.append(
                PointsRecordItem(
                    id=f"booking-{booking.id}-refund",
                    type="refund",
                    points=points_used,
                    occurred_at=booking.cancelled_at or booking.updated_at,
                    points_discount=discount,
                    booking=context,
                )
            )
    return items


async def get_points_records(
    db: AsyncSession,
    user_id: uuid.UUID,
    *,
    page: int,
    page_size: int,
    record_type: str = "all",
) -> PointsRecordsResponse:
    stats = await _get_or_create_stats(db, user_id)
    events = await _build_checkin_point_events(db, user_id)
    events.extend(await _build_booking_point_events(db, user_id))

    total_earned = sum(item.points for item in events if item.type == "checkin")
    total_deducted = sum(-item.points for item in events if item.type == "deduction")
    total_refunded = sum(item.points for item in events if item.type == "refund")
    total_spent = max(total_deducted - total_refunded, 0)

    if record_type != "all":
        events = [item for item in events if item.type == record_type]

    events.sort(
        key=lambda item: (item.occurred_at or datetime.min, item.id),
        reverse=True,
    )
    total = len(events)
    start = (page - 1) * page_size
    return PointsRecordsResponse(
        balance=int(stats.points),
        total_earned=total_earned,
        total_spent=total_spent,
        total=total,
        page=page,
        page_size=page_size,
        has_more=page * page_size < total,
        items=events[start : start + page_size],
    )
