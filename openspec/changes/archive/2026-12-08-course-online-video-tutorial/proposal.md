## Why

当前课程只能按固定班课或 1V1 定制预约线下上课，管理端课时仅有标题、时长等信息，无法配置课时费用和教学视频；希望在现有课程体系上增加「线上视频」学习形态，让学员按课时购买并观看视频，拓宽课程的交付方式。

## What Changes

- 管理端课程编辑页课时行新增「课时费用」和「课时视频」能力：可上传视频到阿里 OSS、保存到 `course_lessons`，保存后课时行展示可点击播放的视频图标。
- 后端 `course_lessons` 表新增 `price`（课时费用）与 `video_url`（课时视频地址）字段及对应迁移。
- 上传服务新增视频上传场景（mp4/mov/webm，单文件上限 500MB），与现有图片上传隔离。
- 课程课时查询接口返回课时费用与「是否有视频」标记，不直接下发视频地址。
- 课程预约创建接口扩展「线上视频」类型：按所选课时的课时费用累加计价，不支持全套课时优惠，不生成排课；订单支付后直接为「已完成」状态。
- 新增「已购课时视频」查询接口，仅订单归属用户可获取已支付订单的课时视频地址。
- C 端预约课程页新增「线上视频」预约类型：所有课时都无视频时不展示该类型；选择后隐藏上课时间、展示每节课时费用、无视频课时置灰不可选。
- C 端预约课程页改为纯选课页：固定班课、1V1 私人定制、线上视频三种类型都只负责确定预约类型、课时（定制类型还包括上课时间），底部按钮统一为「确认选课」，不再展示优惠券、积分、支付方式、金额汇总与支付栏。
- 新增「确认订单」页：承接三种预约类型的选课结果，展示只读的课程/类型/课时/上课时间，并提供优惠券、积分、支付方式、金额汇总与支付操作。
- 新增「课程视频」页：从已完成线上视频订单进入，按课时观看视频。
- C 端订单列表：已完成线上视频订单将「于 YYYY-MM-DD 结课」显示为「于 YYYY-MM-DD 订购」，「再来一单」替换为「查看视频」。
- 同步更新 `docs/api.md` 中新增/变更接口。

## Capabilities

### New Capabilities

- `course-online-video-admin`: 管理端课时的课时费用配置、课时视频上传与播放能力。
- `course-video-learning`: C 端线上视频选课、确认订单、支付后观看课时视频及订单入口展示能力。

### Modified Capabilities

- `course-booking-api`: 课时查询返回课时费用与视频标记；预约创建支持线上视频类型与按课时费用计价；新增已购视频查询接口；线上视频订单初始/支付后状态口径。
- `course-booking-ui`: 预约页改为纯选课页并统一「确认选课」入口；新增确认订单页承接三种类型的结算；订单列表线上视频订单文案与入口。
- `file-upload`: 新增视频上传场景、格式与体积限制，并保持与图片上传隔离。

## Impact

- **br-server**：`app/models/course_lesson.py`、`app/schemas/admin_course.py`、`app/schemas/course_booking.py`、`app/services/admin_course_service.py`、`app/services/course_booking_service.py`、`app/services/upload_service.py`、`app/api/routes/upload.py`、`app/api/routes/course_booking.py`、`app/services/booking_service.py`、`app/services/booking_payment_service.py`、`app/services/order_status_scheduler.py`、`alembic/versions/` 新迁移、`docs/api.md`。
- **br-admin**：`src/views/training/courses/edit.vue`、`src/api/course/index.ts`、`src/api/upload/index.ts`。
- **br-app**：`src/pages/training/course-booking.vue`、新增确认订单页、新增课程视频页、`src/pages-sub/orders/index.vue`、`src/api/courseBooking.js`、`src/utils/formatters.js`、`src/pages.json`。
- **数据**：`course_lessons` 新增两个可空字段，历史课时默认无费用、无视频，不影响现有固定班课/定制流程。
- **回滚方案**：
  - 代码回滚：按提交整体回退三端改动，新增页面与 API 无历史调用方，可直接移除。
  - 数据回滚：新增字段均可空，保留字段不影响旧代码；如需彻底回滚，执行迁移 downgrade 删除 `price`、`video_url`。
  - 已生成的线上视频订单：回滚前需确认无待处理支付；回滚后订单按普通课程订单读取，视频入口消失但订单数据保留。
