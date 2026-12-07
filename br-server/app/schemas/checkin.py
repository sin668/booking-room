from datetime import date, datetime

from pydantic import BaseModel, ConfigDict, Field


class CheckinCalendarMark(BaseModel):
    date: date
    signed: bool = False
    missed: bool = False
    makeup_eligible: bool = False

    model_config = ConfigDict(from_attributes=True)


class CheckinSummaryResponse(BaseModel):
    today: date
    today_signed: bool
    streak: int
    total_days: int
    points: int
    makeup_cards: int
    calendar_mark: list[CheckinCalendarMark]
    missed_dates: list[date]

    model_config = ConfigDict(from_attributes=True)


class MakeupRequest(BaseModel):
    dates: list[date] = Field(..., min_length=1, max_length=30)


class CheckinActionResponse(BaseModel):
    summary: CheckinSummaryResponse
    reward_points: int = 0
    reward_cards: int = 0
    restored_dates: list[date] = Field(default_factory=list)

    model_config = ConfigDict(from_attributes=True)


class PointsRecordBooking(BaseModel):
    id: int
    booking_type: str
    title: str
    subtitle: str
    booking_date: date | None = None

    model_config = ConfigDict(from_attributes=True)


class PointsRecordItem(BaseModel):
    id: str
    type: str
    points: int
    occurred_at: datetime | None = None
    checkin_date: date | None = None
    streak: int | None = None
    bonus_points: int = 0
    points_discount: float = 0
    booking: PointsRecordBooking | None = None

    model_config = ConfigDict(from_attributes=True)


class PointsRecordsResponse(BaseModel):
    balance: int
    total_earned: int
    total_spent: int
    total: int
    page: int
    page_size: int
    has_more: bool
    items: list[PointsRecordItem]
