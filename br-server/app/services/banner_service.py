from typing import Any

from sqlalchemy import func, or_, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.banner import Banner
from app.schemas.banner import BannerAdminResponse, BannerListResponse


async def list_active_banners(db: AsyncSession) -> list[Banner]:
    """Return all active banners ordered by sort_order ascending."""
    result = await db.execute(
        select(Banner)
        .where(Banner.is_active.is_(True))
        .order_by(Banner.sort_order.asc())
    )
    return list(result.scalars().all())


async def get_banner_by_id(db: AsyncSession, banner_id: int) -> Banner | None:
    return await db.get(Banner, banner_id)


async def list_banners(
    db: AsyncSession,
    page: int = 1,
    page_size: int = 10,
    keyword: str | None = None,
    is_active: bool | None = None,
) -> BannerListResponse:
    page = max(page, 1)
    page_size = min(max(page_size, 1), 100)
    conditions = []
    if keyword:
        like = f"%{keyword.strip()}%"
        conditions.append(or_(Banner.title.ilike(like), Banner.subtitle.ilike(like)))
    if is_active is not None:
        conditions.append(Banner.is_active == is_active)

    stmt = select(Banner).where(*conditions)
    total = int(await db.scalar(select(func.count()).select_from(stmt.subquery())) or 0)
    result = await db.execute(
        stmt.order_by(Banner.sort_order.asc(), Banner.id.asc())
        .offset((page - 1) * page_size)
        .limit(page_size)
    )
    items = list(result.scalars().all())
    return BannerListResponse(
        total=total,
        page=page,
        page_size=page_size,
        items=[BannerAdminResponse.model_validate(item) for item in items],
    )


async def create_banner(db: AsyncSession, data: dict[str, Any]) -> Banner:
    banner = Banner(**data)
    db.add(banner)
    await db.flush()
    await db.refresh(banner)
    return banner


async def update_banner(db: AsyncSession, banner: Banner, data: dict[str, Any]) -> Banner:
    for key, value in data.items():
        setattr(banner, key, value)
    await db.flush()
    await db.refresh(banner)
    return banner


async def delete_banner(db: AsyncSession, banner: Banner) -> None:
    await db.delete(banner)
    await db.flush()
