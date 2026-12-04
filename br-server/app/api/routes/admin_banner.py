from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.dependencies import require_admin_permission
from app.core.database import get_db
from app.schemas.banner import (
    BannerAdminResponse,
    BannerCreate,
    BannerListResponse,
    BannerStatusUpdate,
    BannerUpdate,
)
from app.services import banner_service

router = APIRouter(prefix="/api/v1/admin/banners", tags=["admin-banners"])


async def _get_banner_or_404(db: AsyncSession, banner_id: int):
    banner = await banner_service.get_banner_by_id(db, banner_id)
    if banner is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="轮播图不存在")
    return banner


@router.get("", response_model=BannerListResponse, dependencies=[Depends(require_admin_permission("banner:view"))])
async def list_banners(
    page: int = 1,
    page_size: int = 10,
    keyword: str | None = None,
    is_active: bool | None = None,
    db: AsyncSession = Depends(get_db),
) -> BannerListResponse:
    return await banner_service.list_banners(
        db, page=page, page_size=page_size, keyword=keyword, is_active=is_active
    )


@router.post(
    "",
    response_model=BannerAdminResponse,
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(require_admin_permission("banner:create"))],
)
async def create_banner(
    data: BannerCreate,
    db: AsyncSession = Depends(get_db),
) -> BannerAdminResponse:
    banner = await banner_service.create_banner(db, data.model_dump())
    return BannerAdminResponse.model_validate(banner)


@router.put(
    "/{banner_id}",
    response_model=BannerAdminResponse,
    dependencies=[Depends(require_admin_permission("banner:update"))],
)
async def update_banner(
    banner_id: int,
    data: BannerUpdate,
    db: AsyncSession = Depends(get_db),
) -> BannerAdminResponse:
    banner = await _get_banner_or_404(db, banner_id)
    banner = await banner_service.update_banner(db, banner, data.model_dump(exclude_unset=True))
    return BannerAdminResponse.model_validate(banner)


@router.patch(
    "/{banner_id}/status",
    response_model=BannerAdminResponse,
    dependencies=[Depends(require_admin_permission("banner:status"))],
)
async def update_banner_status(
    banner_id: int,
    data: BannerStatusUpdate,
    db: AsyncSession = Depends(get_db),
) -> BannerAdminResponse:
    banner = await _get_banner_or_404(db, banner_id)
    banner = await banner_service.update_banner(db, banner, {"is_active": data.is_active})
    return BannerAdminResponse.model_validate(banner)


@router.delete(
    "/{banner_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    dependencies=[Depends(require_admin_permission("banner:delete"))],
)
async def delete_banner(
    banner_id: int,
    db: AsyncSession = Depends(get_db),
) -> None:
    banner = await _get_banner_or_404(db, banner_id)
    await banner_service.delete_banner(db, banner)
