"""课程预约相关 Schema。"""

from datetime import datetime
from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field, model_validator


class CourseLessonItem(BaseModel):
    """课时信息，嵌套在课程预约响应中。"""

    id: int
    title: str
    description: str | None = None
    duration_minutes: int | None = None
    price: Decimal | None = None
    has_video: bool = False
    sort_order: int
    is_free_preview: bool = False

    model_config = ConfigDict(from_attributes=True)


class CourseBookingCreate(BaseModel):
    """课程预约创建请求。"""

    course_id: int
    booking_type: str = Field(..., pattern="^(fixed|custom|video)$")
    lesson_ids: list[int] = Field(..., min_length=1)
    schedule_type: str = Field(..., pattern="^(fixed|custom|video)$")
    points_used: int = 0
    payment_method: str = Field(..., pattern="^(balance|wechat)$")
    coupon_id: int | None = None
    # 自定义预约的时间信息
    start_date: str | None = Field(None, description="课程开始日期，格式 YYYY-MM-DD")
    time_slot: str | None = Field(None, description="上课时间段，如 '09:00-11:00'")

    @model_validator(mode="after")
    def _schedule_type_matches_booking_type(self):
        # 两种类型各由不同分支驱动（booking_type 计价/校验，schedule_type 查询购后视频），
        # 不一致会造成绕过视频课时校验
        if self.schedule_type != self.booking_type:
            raise ValueError("schedule_type 必须与 booking_type 一致")
        return self


class CourseBookingResponse(BaseModel):
    """课程预约创建响应。"""

    booking_id: int
    course_name: str
    lesson_count: int
    lesson_titles: list[str]
    original_price: float
    discount_amount: float
    points_used: int = 0
    points_discount: float = 0.0
    total_price: float
    payment_status: str
    payment_method: str
    booking_type: str
    schedule_type: str | None = None
    payment_params: dict | None = None


class CourseVideoLessonItem(BaseModel):
    """已购线上视频课时。"""

    lesson_id: int
    id: int
    title: str
    duration_minutes: int | None = None
    video_url: str
    sort_order: int
    price: Decimal | None = None


class CourseVideoListResponse(BaseModel):
    """已购线上视频列表。"""

    booking_id: int
    course_name: str | None = None
    course_cover: str | None = None
    lessons: list[CourseVideoLessonItem]


class CourseVideoCourseItem(BaseModel):
    """已购线上视频课程（按订单维度）。"""

    booking_id: int
    course_id: int | None = None
    course_name: str | None = None
    cover_image: str | None = None
    lesson_count: int = 0
    purchased_at: datetime | None = None


class CourseVideoCourseListResponse(BaseModel):
    """已购线上视频课程列表。"""

    items: list[CourseVideoCourseItem]
    total: int
    page: int
    page_size: int

