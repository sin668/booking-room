"""签到积分在订单中的校验、扣减与退还。"""

from __future__ import annotations

import uuid
from decimal import Decimal

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.booking import Booking
from app.models.checkin import UserCheckinStats

POINTS_PER_YUAN = 100


class PointsError(Exception):
    """积分校验失败。"""


def calculate_points_discount(points_used: int) -> Decimal:
    """100 积分抵 1 元。"""
    return (Decimal(points_used) / Decimal(POINTS_PER_YUAN)).quantize(Decimal("0.01"))


async def validate_and_deduct_points(
    db: AsyncSession,
    user_id: uuid.UUID,
    points_used: int,
    payable_amount: Decimal,
) -> Decimal:
    """校验积分使用是否合法并扣减，返回抵扣金额（元）。"""
    points_used = int(points_used or 0)
    if points_used <= 0:
        return Decimal("0.00")

    if points_used % POINTS_PER_YUAN != 0:
        raise PointsError("积分数必须为100的倍数")

    payable = Decimal(str(payable_amount)).quantize(Decimal("0.01"))
    discount = calculate_points_discount(points_used)
    if discount > payable:
        raise PointsError("积分抵扣金额不能超过应付金额")

    result = await db.execute(
        select(UserCheckinStats)
        .where(UserCheckinStats.user_id == user_id)
        .with_for_update()
    )
    stats = result.scalar_one_or_none()
    if stats is None or int(stats.points) < points_used:
        raise PointsError("积分不足")

    stats.points = int(stats.points) - points_used
    return discount


async def restore_points_for_booking(db: AsyncSession, booking: Booking) -> None:
    """取消或清理订单时全额退还已用积分。"""
    points_used = int(getattr(booking, "points_used", 0) or 0)
    if points_used <= 0:
        return

    user_id = uuid.UUID(str(booking.user_id))
    result = await db.execute(
        select(UserCheckinStats)
        .where(UserCheckinStats.user_id == user_id)
        .with_for_update()
    )
    stats = result.scalar_one_or_none()
    if stats is None:
        db.add(UserCheckinStats(user_id=user_id, points=points_used))
        return

    stats.points = int(stats.points) + points_used
