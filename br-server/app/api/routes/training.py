"""培训课程列表 API 路由。"""

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.schemas.course import (
    CourseDetailResponse,
    CourseListResponse,
    TrainingRoomDetailResponse,
    TrainingRoomListResponse,
)
from app.services import training_service

router = APIRouter(prefix="/api/v1/training", tags=["training"])


@router.get("/rooms", response_model=TrainingRoomListResponse)
async def list_training_rooms(
    page: int = Query(1, ge=1),
    page_size: int = Query(10, ge=1),
    city_id: int | None = Query(None, ge=1),
    keyword: str | None = Query(None, max_length=100),
    db: AsyncSession = Depends(get_db),
) -> TrainingRoomListResponse:
    return await training_service.list_training_rooms(
        db, page=page, page_size=page_size, city_id=city_id, keyword=keyword
    )


@router.get("/courses", response_model=CourseListResponse)
async def list_training_courses(
    page: int = Query(1, ge=1),
    page_size: int = Query(10, ge=1),
    category: str | None = Query(
        None,
        pattern="^(primaryschool|middleschool|postgraduate|civil_service|language|skills|professional)$",
    ),
    city_id: int | None = Query(None, ge=1),
    keyword: str | None = Query(None, max_length=100),
    is_hot: bool | None = Query(None),
    db: AsyncSession = Depends(get_db),
) -> CourseListResponse:
    return await training_service.list_courses(
        db,
        page=page,
        page_size=page_size,
        category=category,
        city_id=city_id,
        keyword=keyword,
        is_hot=is_hot,
    )


@router.get("/courses/{course_id}", response_model=CourseDetailResponse)
async def get_course_detail(
    course_id: int,
    db: AsyncSession = Depends(get_db),
) -> CourseDetailResponse:
    result = await training_service.get_course_detail(db, course_id)
    if not result:
        raise HTTPException(status_code=404, detail="课程不存在或未上架")
    return result


@router.get("/rooms/{room_id}", response_model=TrainingRoomDetailResponse)
async def get_training_room_detail(
    room_id: int,
    db: AsyncSession = Depends(get_db),
) -> TrainingRoomDetailResponse:
    result = await training_service.get_training_room_detail(db, room_id)
    if not result:
        raise HTTPException(status_code=404, detail="培训室不存在或不是培训室类型")
    return result
