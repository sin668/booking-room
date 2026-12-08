"""培训室与课程查询服务。"""

from sqlalchemy import and_, func, or_, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.sql.expression import Exists

from app.core.im import to_im_user_id
from app.domain.booking_status import BookingStatus
from app.models.booking import Booking
from app.models.city import City
from app.models.course import Course
from app.models.course_lesson import CourseLesson
from app.models.course_schedule import CourseSchedule
from app.models.study_room import StudyRoom
from app.models.teacher import Teacher
from app.schemas.course import (
    CourseDetailResponse,
    CourseListResponse,
    CourseResponse,
    HotCourseItem,
    LessonResponse,
    RelatedCourseItem,
    RoomBrief,
    TeacherBrief,
    TrainingRoomDetailResponse,
    TrainingRoomListResponse,
    TrainingRoomResponse,
)
from app.schemas.teacher import TeacherResponse

MAX_PAGE_SIZE = 50
DEFAULT_PAGE_SIZE = 10


def _has_in_progress_fixed_schedule() -> Exists:
    """构造存在性过滤：课程至少有一条进行中（in_progress）的固定班课排课。"""
    return (
        select(CourseSchedule.id)
        .where(
            CourseSchedule.course_id == Course.id,
            CourseSchedule.schedule_type == "fixed",
            CourseSchedule.schedule_status == "in_progress",
        )
        # 显式只关联 Course，避免外层查询同时 JOIN CourseSchedule 时被自动关联吞掉子查询 FROM
        .correlate(Course)
        .exists()
    )


def _has_video_lesson() -> Exists:
    """构造存在性过滤：课程至少有一个已上传视频的课时。"""
    return (
        select(CourseLesson.id)
        .where(
            CourseLesson.course_id == Course.id,
            CourseLesson.video_url.isnot(None),
            CourseLesson.video_url != "",
        )
        .correlate(Course)
        .exists()
    )


def _has_course_sales_entry() -> Exists:
    """C 端课程可售口径：有进行中固定班课排课，或存在线上视频课时。

    仅有线上视频的课程没有固定班课排课，仍需在列表/热门/相关课程中展示，
    预约页只允许选择「线上视频」类型。
    """
    return or_(_has_in_progress_fixed_schedule(), _has_video_lesson())


async def _get_first_schedule_for_courses(
    db: AsyncSession, course_ids: list[int]
) -> dict[int, CourseSchedule | None]:
    """批量获取课程的第一条排课记录（按 created_at ASC 取最早的一条）。

    仅取固定班课（schedule_type=fixed）排课，定制课时不对 C 端列表展示。
    """
    if not course_ids:
        return {}
    result = await db.execute(
        select(CourseSchedule)
        .where(
            CourseSchedule.course_id.in_(course_ids),
            CourseSchedule.schedule_type == "fixed",
            CourseSchedule.schedule_status == "in_progress",
        )
        .order_by(CourseSchedule.course_id, CourseSchedule.created_at)
    )
    schedules = result.scalars().all()
    schedule_map: dict[int, CourseSchedule | None] = {}
    for s in schedules:
        if s.course_id not in schedule_map:
            schedule_map[s.course_id] = s
    return schedule_map


async def list_training_rooms(
    db: AsyncSession,
    page: int = 1,
    page_size: int = DEFAULT_PAGE_SIZE,
    city_id: int | None = None,
    keyword: str | None = None,
) -> TrainingRoomListResponse:
    """返回分页培训室列表，每间培训室附带最多 3 门热门课程。

    两步查询：
    Step1: 查询培训室（分页）
    Step2: 批量查询热门课程（JOIN teachers + course_schedules），Python 分组限制每间 3 门
    """
    page_size = min(page_size, MAX_PAGE_SIZE)
    offset = (page - 1) * page_size

    filters = [
        StudyRoom.status == "open",
        StudyRoom.room_type.in_(["training", "comprehensive"]),
    ]
    if city_id is not None:
        filters.append(or_(StudyRoom.city_id == city_id, StudyRoom.city_id.is_(None)))
    if keyword:
        filters.append(StudyRoom.name.ilike(f"%{keyword}%"))

    # Step1: 统计总数 + 分页查询培训室
    count_result = await db.execute(
        select(func.count()).select_from(StudyRoom).where(*filters)
    )
    total = count_result.scalar_one()

    result = await db.execute(
        select(StudyRoom, City.name.label("city_name"))
        .outerjoin(City, StudyRoom.city_id == City.id)
        .where(*filters)
        .order_by(StudyRoom.id.asc())
        .offset(offset)
        .limit(page_size)
    )
    rooms = result.all()

    if not rooms:
        return TrainingRoomListResponse(
            items=[], total=total, page=page, page_size=page_size
        )

    # Step2: 批量查询热门课程
    room_ids = [room.id for room, _ in rooms]

    booked_result = await db.execute(
        select(Course.room_id, Booking.lesson_ids)
        .join(Booking, Booking.course_id == Course.id)
        .where(
            Course.room_id.in_(room_ids),
            Booking.booking_type == "course",
            Booking.status.in_(
                [
                    BookingStatus.PENDING_START.value,
                    BookingStatus.IN_PROGRESS.value,
                    BookingStatus.COMPLETED.value,
                ]
            ),
        )
    )
    booked_lesson_map: dict[int, int] = {}
    for room_id, lesson_ids in booked_result.all():
        booked_lesson_map[room_id] = booked_lesson_map.get(room_id, 0) + len(lesson_ids or [])

    hot_result = await db.execute(
        select(
            Course,
            CourseSchedule,
            Teacher,
            _has_video_lesson().label("has_video"),
        )
        .outerjoin(
            CourseSchedule,
            and_(
                Course.id == CourseSchedule.course_id,
                CourseSchedule.schedule_type == "fixed",
                CourseSchedule.schedule_status == "in_progress",
            ),
        )
        .outerjoin(Teacher, CourseSchedule.teacher_id == Teacher.id)
        .where(
            Course.room_id.in_(room_ids),
            Course.is_hot == True,  # noqa: E712
            Course.status == "active",
            # 没有固定班课排课且没有线上视频的课程不展示为热门课程
            _has_course_sales_entry(),
        )
        .order_by(Course.room_id.asc(), Course.sort_order.asc(), Course.id.asc())
    )
    hot_rows = hot_result.all()

    # Python 分组，每间房最多 3 门热门课程
    hot_by_room: dict[int, list[HotCourseItem]] = {}
    for course, schedule, teacher, has_video in hot_rows:
        if course.room_id not in hot_by_room:
            hot_by_room[course.room_id] = []
        if len(hot_by_room[course.room_id]) < 3:
            hot_by_room[course.room_id].append(
                HotCourseItem(
                    id=course.id,
                    name=course.name,
                    cover_image=course.cover_image,
                    teacher=TeacherResponse.model_validate(teacher)
                    if teacher and teacher.status != "inactive"
                    else None,
                    price=schedule.price if schedule else 0,
                    enrollment_count=course.enrollment_count,
                    schedule=schedule.time_slots if schedule else None,
                    start_date=schedule.start_date.isoformat() if schedule and schedule.start_date else None,
                    has_fixed_schedule=schedule is not None,
                    has_video=bool(has_video),
                    tags=course.tags or [],
                )
            )

    # 组装响应
    items = []
    for room, city_name in rooms:
        item = TrainingRoomResponse.model_validate(room)
        item.city_name = city_name
        item.booked_lesson_count = booked_lesson_map.get(room.id, 0)
        item.hot_courses = hot_by_room.get(room.id, [])
        items.append(item)

    return TrainingRoomListResponse(
        items=items, total=total, page=page, page_size=page_size
    )


async def get_training_room_detail(
    db: AsyncSession, room_id: int
) -> TrainingRoomDetailResponse | None:
    """返回培训室详情，包含课程列表和教师团队。

    仅 room_type 为 training 或 comprehensive 的房间有效。
    """
    # Step 1: 查询房间，验证 room_type，过滤已下架房间
    room_result = await db.execute(
        select(StudyRoom).where(
            StudyRoom.id == room_id,
            StudyRoom.status == "open",
            StudyRoom.room_type.in_(["training", "comprehensive"]),
        )
    )
    room_obj = room_result.scalar_one_or_none()
    if not room_obj:
        return None

    # Step 2: 查询该房间下 status=active 的课程，LEFT JOIN course_schedules + teachers
    courses_result = await db.execute(
        select(
            Course,
            CourseSchedule,
            Teacher,
            _has_video_lesson().label("has_video"),
        )
        .outerjoin(
            CourseSchedule,
            and_(
                Course.id == CourseSchedule.course_id,
                CourseSchedule.schedule_type == "fixed",
                CourseSchedule.schedule_status == "in_progress",
            ),
        )
        .outerjoin(Teacher, CourseSchedule.teacher_id == Teacher.id)
        .where(
            Course.room_id == room_id,
            Course.status == "active",
            # 没有固定班课排课且没有线上视频的课程不展示（统计口径同步排除）
            _has_course_sales_entry(),
        )
        .order_by(Course.sort_order)
    )
    rows = courses_result.all()

    # Step 3: 组装课程列表 + 去重教师
    courses_data = []
    teachers_map: dict[int, TeacherBrief] = {}

    for course, schedule, teacher, has_video in rows:
        teacher_brief = None
        # 未激活（inactive）的老师对 C 端不可见，不计入教师团队与统计
        if teacher and teacher.status != "inactive":
            if teacher.id not in teachers_map:
                teachers_map[teacher.id] = TeacherBrief(
                    id=teacher.id,
                    name=teacher.name,
                    avatar=teacher.avatar,
                    title=teacher.title,
                    rating=teacher.rating,
                )
            teacher_brief = teachers_map[teacher.id]

        course_dict = {c.name: getattr(course, c.name) for c in course.__table__.columns}
        course_dict["room_name"] = room_obj.name
        course_dict["teacher"] = teacher_brief
        course_dict["price"] = schedule.price if schedule else 0
        course_dict["custom_price"] = schedule.custom_price if schedule else 0
        course_dict["full_package_price"] = schedule.full_package_price if schedule else None
        course_dict["schedule"] = schedule.time_slots if schedule else None
        course_dict["start_date"] = schedule.start_date.isoformat() if schedule and schedule.start_date else None
        course_dict["has_fixed_schedule"] = schedule is not None
        course_dict["has_video"] = bool(has_video)
        courses_data.append(CourseResponse(**course_dict))

    # Step 4: 聚合统计
    # 教室数量/小班容量来自后台「管理教室」配置
    classroom_count = room_obj.classroom_count or 0
    teacher_count = len(teachers_map)

    # 累计学员 = 订过该培训室/综合室且状态为待开始/进行中/已完成的去重人数
    total_students = (
        await db.execute(
            select(func.count(func.distinct(Booking.user_id))).where(
                Booking.room_id == room_id,
                Booking.status.in_(
                    [
                        BookingStatus.PENDING_START.value,
                        BookingStatus.IN_PROGRESS.value,
                        BookingStatus.COMPLETED.value,
                    ]
                ),
            )
        )
    ).scalar_one()

    city_name = room_obj.city.name if room_obj.city else None

    return TrainingRoomDetailResponse(
        id=room_obj.id,
        name=room_obj.name,
        description=room_obj.description,
        cover_image=room_obj.cover_image,
        environment_images=room_obj.environment_images,
        address=room_obj.address,
        business_hours=room_obj.business_hours,
        status=room_obj.status,
        room_type=room_obj.room_type,
        min_price=room_obj.min_price,
        city_id=room_obj.city_id,
        city_name=city_name,
        rating=room_obj.rating,
        classroom_count=classroom_count,
        class_capacity=room_obj.class_capacity or "8-12",
        teacher_count=teacher_count,
        total_students=total_students,
        teachers=list(teachers_map.values()),
        courses=courses_data,
    )


async def list_courses(
    db: AsyncSession,
    page: int = 1,
    page_size: int = DEFAULT_PAGE_SIZE,
    category: str | None = None,
    city_id: int | None = None,
    keyword: str | None = None,
    is_hot: bool | None = None,
) -> CourseListResponse:
    """返回分页课程列表，附带教室名和教师信息。

    单条查询：JOIN StudyRoom + CourseSchedule + Teacher。
    city_id 过滤与培训室列表口径一致：所属培训室为指定城市或未设置城市均可见。
    """
    page_size = min(page_size, MAX_PAGE_SIZE)
    offset = (page - 1) * page_size

    filters = [
        Course.status == "active",
        _has_course_sales_entry(),
    ]
    if category is not None:
        filters.append(Course.category == category)
    if city_id is not None:
        filters.append(or_(StudyRoom.city_id == city_id, StudyRoom.city_id.is_(None)))
    if is_hot is not None:
        filters.append(Course.is_hot.is_(is_hot))
    if keyword:
        filters.append(or_(
            Course.name.ilike(f"%{keyword}%"),
            Teacher.name.ilike(f"%{keyword}%"),
        ))

    # city_id 条件引用 StudyRoom，count 需显式 JOIN，否则隐式笛卡尔积放大 total
    count_stmt = select(func.count()).select_from(Course)
    if city_id is not None:
        count_stmt = count_stmt.join(StudyRoom, Course.room_id == StudyRoom.id)
    count_result = await db.execute(count_stmt.where(*filters))
    total = count_result.scalar_one()

    result = await db.execute(
        select(
            Course,
            StudyRoom.name.label("room_name"),
            CourseSchedule,
            Teacher,
            _has_video_lesson().label("has_video"),
        )
        .join(StudyRoom, Course.room_id == StudyRoom.id)
        .outerjoin(
            CourseSchedule,
            and_(
                Course.id == CourseSchedule.course_id,
                CourseSchedule.schedule_type == "fixed",
                CourseSchedule.schedule_status == "in_progress",
            ),
        )
        .outerjoin(Teacher, CourseSchedule.teacher_id == Teacher.id)
        .where(*filters)
        .order_by(Course.sort_order.asc(), Course.id.asc())
        .offset(offset)
        .limit(page_size)
    )
    rows = result.all()

    items = []
    for course, room_name, schedule, teacher, has_video in rows:
        course_data = {c.name: getattr(course, c.name) for c in course.__table__.columns}
        course_data["room_name"] = room_name
        course_data["teacher"] = TeacherResponse.model_validate(teacher) if teacher else None
        course_data["price"] = schedule.price if schedule else 0
        course_data["custom_price"] = schedule.custom_price if schedule else 0
        course_data["full_package_price"] = schedule.full_package_price if schedule else None
        course_data["schedule"] = schedule.time_slots if schedule else None
        course_data["start_date"] = schedule.start_date.isoformat() if schedule and schedule.start_date else None
        course_data["has_fixed_schedule"] = schedule is not None
        course_data["has_video"] = bool(has_video)
        items.append(CourseResponse(**course_data))

    return CourseListResponse(
        items=items, total=total, page=page, page_size=page_size
    )


async def get_course_detail(
    db: AsyncSession, course_id: int
) -> CourseDetailResponse | None:
    """返回课程详情，含教师、教室、课时和相关课程。

    3 步查询，避免 N+1：
    Step 1: courses + LEFT JOIN course_schedules + LEFT JOIN teachers + JOIN study_rooms
    Step 2: course_lessons WHERE course_id ORDER BY sort_order
    Step 3: 同分类其他活跃课程 LIMIT 6
    """
    # Step 1: 课程基本信息 + 排课 + 教师 + 教室
    result = await db.execute(
        select(Course, CourseSchedule, Teacher, StudyRoom)
        .outerjoin(
            CourseSchedule,
            and_(
                Course.id == CourseSchedule.course_id,
                CourseSchedule.schedule_type == "fixed",
                CourseSchedule.schedule_status == "in_progress",
            ),
        )
        .outerjoin(Teacher, CourseSchedule.teacher_id == Teacher.id)
        .outerjoin(StudyRoom, Course.room_id == StudyRoom.id)
        .where(Course.id == course_id, Course.status == "active")
    )
    row = result.one_or_none()
    if row is None:
        return None
    course, schedule, teacher, study_room = row

    # Step 2: 课时列表
    lessons_result = await db.execute(
        select(CourseLesson)
        .where(CourseLesson.course_id == course_id)
        .order_by(CourseLesson.sort_order.asc())
    )
    lessons = [LessonResponse.model_validate(l) for l in lessons_result.scalars().all()]

    # Step 3: 相关课程（同分类，排除当前课程，最多 6 门）
    related_result = await db.execute(
        select(
            Course,
            CourseSchedule,
            _has_video_lesson().label("has_video"),
        )
        .outerjoin(
            CourseSchedule,
            and_(
                Course.id == CourseSchedule.course_id,
                CourseSchedule.schedule_type == "fixed",
                CourseSchedule.schedule_status == "in_progress",
            ),
        )
        .where(
            Course.category == course.category,
            Course.id != course_id,
            Course.status == "active",
            # 没有固定班课排课且没有线上视频的课程不展示为相关课程
            _has_course_sales_entry(),
        )
        .order_by(Course.sort_order.asc())
        .limit(6)
    )
    related_courses = []
    for c, sched, has_video in related_result.all():
        related_courses.append(
            RelatedCourseItem(
                id=c.id,
                name=c.name,
                cover_image=c.cover_image,
                price=sched.price if sched else 0,
                has_fixed_schedule=sched is not None,
                has_video=bool(has_video),
            )
        )

    # 组装响应
    teacher_brief = None
    if teacher:
        teacher_brief = TeacherBrief(
            id=teacher.id, name=teacher.name,
            avatar=teacher.avatar, title=teacher.title, rating=teacher.rating,
        )

    room_brief = None
    if study_room:
        room_brief = RoomBrief(
            id=study_room.id, name=study_room.name,
            address=study_room.address, cover_image=study_room.cover_image,
        )

    return CourseDetailResponse(
        id=course.id,
        name=course.name,
        cover_image=course.cover_image,
        category=course.category,
        price=schedule.price if schedule else 0,
        custom_price=schedule.custom_price if schedule else 0,
        full_package_price=schedule.full_package_price if schedule else None,
        rating=course.rating,
        enrollment_count=course.enrollment_count,
        schedule=schedule.time_slots if schedule else None,
        start_date=schedule.start_date.isoformat() if schedule and schedule.start_date else None,
        has_fixed_schedule=schedule is not None,
        has_video=any(bool(getattr(lesson, "video_url", None)) for lesson in lessons),
        tags=course.tags or [],
        status=course.status,
        is_hot=course.is_hot,
        description=course.description,
        teacher=teacher_brief,
        room=room_brief,
        creator_username=(
            to_im_user_id(study_room.created_by)
            if study_room and study_room.created_by
            else None
        ),
        lessons=lessons,
        related_courses=related_courses,
    )
