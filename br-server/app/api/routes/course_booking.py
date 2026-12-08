"""课程预约 API 路由。"""

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.dependencies import get_current_user_id
from app.core.config import settings
from app.core.database import get_db
from app.schemas.course_booking import (
    CourseBookingCreate,
    CourseBookingResponse,
    CourseLessonItem,
    CourseVideoCourseListResponse,
    CourseVideoListResponse,
)
from app.services.booking_service import BookingNotFoundError
from app.services.course_booking_service import (
    CourseBookingService,
    CourseBookingError,
    CourseNotFoundError,
    CouponUnavailableError,
    LessonValidationError,
    WalletBalanceInsufficientError,
)
from app.services import points_service
from app.services.wechat_pay_client import build_wechat_pay_client as _build_wechat_pay_client

router = APIRouter(tags=["course-booking"])


def build_wechat_pay_client():
    return _build_wechat_pay_client(settings)


@router.get("/api/v1/courses/{course_id}/lessons")
async def get_course_lessons(
    course_id: int,
    db: AsyncSession = Depends(get_db),
    user_id=Depends(get_current_user_id),
):
    """获取课程详情 + 课时列表 + 定价信息。"""
    service = CourseBookingService()
    result = await service.get_course_with_lessons(course_id, db)
    if result is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="课程不存在")
    # 公开展示课时费用与是否有视频，不下发视频地址
    result["lessons"] = [
        CourseLessonItem(
            id=lesson.id,
            title=lesson.title,
            description=lesson.description,
            duration_minutes=lesson.duration_minutes,
            price=lesson.price,
            has_video=bool(lesson.video_url),
            sort_order=lesson.sort_order,
            is_free_preview=lesson.is_free_preview,
        )
        for lesson in result["lessons"]
    ]
    return result


@router.post(
    "/api/v1/course-bookings",
    response_model=CourseBookingResponse,
    status_code=status.HTTP_201_CREATED,
)
async def create_course_booking(
    data: CourseBookingCreate,
    db: AsyncSession = Depends(get_db),
    user_id=Depends(get_current_user_id),
) -> CourseBookingResponse:
    """创建课程预约订单。"""
    service = CourseBookingService()
    try:
        return await service.create_course_booking(
            user_id, data, db, wechat_client=build_wechat_pay_client()
        )
    except CourseNotFoundError:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="课程不存在")
    except LessonValidationError as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc))
    except CouponUnavailableError as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc))
    except points_service.PointsError as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc))
    except WalletBalanceInsufficientError as exc:
        raise HTTPException(
            status_code=status.HTTP_402_PAYMENT_REQUIRED,
            detail=str(exc),
        )
    except CourseBookingError as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc))


@router.post(
    "/api/v1/course-bookings/{booking_id}/cancel",
    status_code=status.HTTP_200_OK,
)
async def cancel_course_booking(
    booking_id: int,
    db: AsyncSession = Depends(get_db),
    user_id=Depends(get_current_user_id),
):
    """取消课程预约。"""
    from app.services.booking_service import (
        BookingAlreadyCancelledError,
        BookingCancellationNotAllowedError,
    )

    service = CourseBookingService()
    try:
        return await service.cancel_course_booking(booking_id, user_id, db)
    except BookingNotFoundError:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="预约不存在")
    except BookingAlreadyCancelledError:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="该预约已取消")
    except BookingCancellationNotAllowedError as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc))
    except CourseBookingError as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc))


@router.get(
    "/api/v1/course-bookings/video-courses",
    response_model=CourseVideoCourseListResponse,
)
async def list_purchased_video_courses(
    page: int = Query(1, ge=1),
    page_size: int = Query(10, ge=1, le=50),
    db: AsyncSession = Depends(get_db),
    user_id=Depends(get_current_user_id),
) -> CourseVideoCourseListResponse:
    """查询当前用户已购的线上视频课程（我的-课程视频）。"""
    service = CourseBookingService()
    return await service.list_purchased_video_courses(
        user_id, db, page=page, page_size=page_size
    )


@router.get(
    "/api/v1/course-bookings/{booking_id}/videos",
    response_model=CourseVideoListResponse,
)
async def get_course_booking_videos(
    booking_id: int,
    db: AsyncSession = Depends(get_db),
    user_id=Depends(get_current_user_id),
) -> CourseVideoListResponse:
    """查询线上视频订单的已购课时视频。"""
    service = CourseBookingService()
    try:
        return await service.get_purchased_videos(booking_id, user_id, db)
    except BookingNotFoundError:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="预约不存在")
    except CourseBookingError as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc))
