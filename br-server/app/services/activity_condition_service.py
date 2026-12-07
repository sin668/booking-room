import uuid
from dataclasses import dataclass

from sqlalchemy.ext.asyncio import AsyncSession

from app.models.activity import Activity
from app.services import checkin_service, study_record_service

CONDITION_TYPES = {
    "none",
    "consecutive_checkin",
    "total_checkin",
    "consecutive_study_days",
    "total_study_hours",
}

_CONDITION_LABELS = {
    "consecutive_checkin": ("连续打卡", "天"),
    "total_checkin": ("累计打卡", "次"),
    "consecutive_study_days": ("连续学习", "天"),
    "total_study_hours": ("累计学习", "小时"),
}


@dataclass
class ConditionEvaluation:
    met: bool
    progress: int | float | None


def condition_label(condition_type: str, condition_value: int) -> str:
    name, unit = _CONDITION_LABELS.get(condition_type, ("活动条件", ""))
    return f"{name}{condition_value}{unit}"


def _normalize_user_id(user_id: str | uuid.UUID) -> uuid.UUID:
    return user_id if isinstance(user_id, uuid.UUID) else uuid.UUID(str(user_id))


async def evaluate_condition(
    db: AsyncSession,
    activity: Activity,
    user_id: str | uuid.UUID | None,
) -> ConditionEvaluation | None:
    """评估用户对活动条件的达成情况；无门槛或无法评估时返回 None。"""
    condition_type = activity.condition_type or "none"
    condition_value = activity.condition_value
    if condition_type == "none" or condition_value is None or user_id is None:
        return None

    user_uuid = _normalize_user_id(user_id)
    if condition_type in ("consecutive_checkin", "total_checkin"):
        streak, total_days = await checkin_service.get_condition_metrics(db, user_uuid)
        progress: int | float = (
            streak if condition_type == "consecutive_checkin" else total_days
        )
    elif condition_type in ("consecutive_study_days", "total_study_hours"):
        max_streak_days, total_hours = await study_record_service.get_condition_metrics(
            db, user_uuid
        )
        progress = (
            max_streak_days
            if condition_type == "consecutive_study_days"
            else total_hours
        )
    else:
        return None

    return ConditionEvaluation(met=progress >= condition_value, progress=progress)
