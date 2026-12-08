---
change: course-online-video-tutorial
design-doc: openspec/changes/course-online-video-tutorial/design.md
base-ref: 622abc234e5ef121d941087cff32cc6ee7f9a846
archived-with: 2026-12-08-course-online-video-tutorial
---

<!-- comet-task-authority: openspec/changes/course-online-video-tutorial/tasks.md -->

# 课程线上视频教程 · 实施计划

执行方式：autonomous；TDD：tdd；审查：standard。任务状态以 `tasks.md` 为唯一权威，本文件只记录范围、依赖、关键实现口径与验收方式。

## 1. 数据模型与迁移（依赖：无）

范围：`br-server/app/models/course_lesson.py`、`app/schemas/admin_course.py`、`app/services/admin_course_service.py`、新增 alembic 迁移。

口径：
- `price NUMERIC(10,2) NULL`、`video_url VARCHAR(500) NULL`，旧课时按 0 元/无视频处理。
- 管理端 schema 透传两字段；更新时未传字段保持原值（用 `exclude_unset` 或显式判断，避免把已有视频清空）。
- 迁移 revision 接在 `v7w2x4y5z6a7` 之后，downgrade 删除两列。

验收：迁移 upgrade/downgrade 可执行；课时创建/更新后能读回 `price`/`video_url`；pytest 覆盖管理端课时创建与更新。

<!-- comet-task-ref:90084a58-ff74-45d2-8b36-dfe89d9ca075 -->
<!-- comet-task-ref:5aaf3e4b-49e0-4d72-844c-5caa468ffd22 -->
<!-- comet-task-ref:1b5434b9-d23f-4f4f-943b-7757e5931b1f -->
<!-- comet-task-ref:942c7876-4032-4805-8523-fbb06b2c0187 -->

## 2. 后端视频上传（依赖：无）

范围：`app/services/upload_service.py`、`app/api/routes/upload.py`、`app/schemas/upload.py`、`tests/`。

口径：
- 新增视频常量与校验：`.mp4/.mov/.webm`、content-type 白名单、500MB 上限、key `videos/course-video/YYYY/MM/DD/{uuid}{ext}`。
- 视频**不得整体读入内存**：路由按 1MB 分块写入临时文件，超限即中止并清理；OSS 用 `put_object_from_file`，本地用 `shutil.copyfile`，结束删除临时文件。
- 图片入口仍走原一次性读取路径，两个入口互不接受对方类型（图片入口拒非图片，视频入口拒非视频）。
- 新路由 `POST /api/v1/admin/upload/video`，权限 `upload:create`。

验收：pytest 覆盖成功上传、图片/视频入口互拒、格式不支持、超限；本地驱动下临时文件不残留。

<!-- comet-task-ref:f2cef243-75e6-4ca1-b8d5-f09e1f08f40b -->
<!-- comet-task-ref:ea68a04d-91b3-45a4-860f-a5435a9ebbae -->
<!-- comet-task-ref:e2c9f03d-18fe-4458-9c1e-0c5d86357e50 -->

## 3. 课时查询与线上视频下单（依赖：1）

范围：`app/schemas/course_booking.py`、`app/services/course_booking_service.py`、`app/api/routes/course_booking.py`。

口径：
- 公开课时接口返回 `price`、`has_video`，**不返回 `video_url`**。
- `booking_type='video'`：校验所选课时全部存在 `video_url`，否则 422「所选课时缺少视频」；计价 `Σ paid_lesson_ids 的 price`（试听免费），不走全套价；不生成 `course_schedules`/`lesson_schedules`；落库 `booking_type='course'`、`schedule_type='video'`、`date=下单当天`。
- 余额支付创建即 `completed`+`paid`；微信创建 `pending_start`+`pending`，回调置 `completed`。

验收：pytest 覆盖视频计价（含 0 元课时、试听免费）、无视频课时被拒、余额/微信初始状态、微信回调转已完成。

<!-- comet-task-ref:d974b425-29e1-40b4-9a8b-660f8cdd0e8f -->
<!-- comet-task-ref:47fbaf1a-4b3a-445d-8944-ee0b9e639b09 -->
<!-- comet-task-ref:fa295398-ea58-4561-9b12-b269e387187c -->
<!-- comet-task-ref:574ea8e0-0d63-4f9c-8453-fbbaa1d92b4e -->
<!-- comet-task-ref:b8aa480b-38c2-4370-b668-e173b6a2eb3a -->
<!-- comet-task-ref:bb241e87-f119-4964-8b12-e7e2a2a219b1 -->

## 4. 订单展示与购后视频接口（依赖：3）

范围：`app/services/booking_service.py`、`app/services/booking_payment_service.py`、`app/api/routes/course_booking.py`、`app/schemas/course_booking.py`。

口径：
- 列表/详情：视频订单返回 `schedule_type='video'`、`course_name`、`lesson_titles`、`end_date=booking.date`，不附带排课时间与 lesson_schedules。
- 新接口 `GET /api/v1/course-bookings/{booking_id}/videos`：校验归属（越权返回 404）、`schedule_type='video'`、`payment_status='paid'`，按 `lesson_ids` 原序返回 `{lesson_id, title, video_url, sort_order, price}`。

验收：pytest 覆盖正常查询、非视频订单被拒、未支付被拒、越权 404。

<!-- comet-task-ref:590c9fd6-0a09-4af2-a382-c7fdbaae7035 -->
<!-- comet-task-ref:f5389b99-e9d0-44ca-bc23-8a6171503351 -->
<!-- comet-task-ref:5e29e9ab-eabd-4f30-9cb1-15febe67aacc -->

## 5. 管理端课程编辑页（依赖：1、2）

范围：`br-admin/src/api/course/index.ts`、`br-admin/src/api/upload/index.ts`、`br-admin/src/views/training/courses/edit.vue`。

口径：
- 课时行在时长后新增「课时费用」`n-input-number`（precision 2、min 0、可空）；再新增「上传视频」按钮与已上传标识。
- 上传期间禁用保存/重复上传并展示加载态；上传成功后回写 `video_url`，需随保存一起提交。
- 已保存且有视频的课时显示播放图标，点击用 `n-modal` + 原生 `<video controls>` 播放。
- 删除课时或替换视频时不清空未编辑字段。

验收：`pnpm --prefix br-admin build` 通过；lint 通过；编辑保存后刷新仍能看到费用与视频。

<!-- comet-task-ref:ef9d021a-63c4-4909-a6e5-40a5dc4ed48c -->
<!-- comet-task-ref:37926ac7-aacd-43be-ab3f-5d9c3d2f2563 -->
<!-- comet-task-ref:4a0981ec-72fb-409b-83b3-55eaf5e2289a -->
<!-- comet-task-ref:ad96a620-3cf2-4bcb-a0a8-27b049896091 -->
<!-- comet-task-ref:a3da33e1-edd2-48d6-b9b4-6e9958101ec0 -->
<!-- comet-task-ref:9626c166-0ff4-4176-a533-d9716e0e3cf7 -->

## 6. C 端预约页与确认订单页（依赖：3）

范围：`br-app/src/pages/training/course-booking.vue`、新增 `course-video-confirm.vue`、新增 `br-app/src/utils/coursePricing.js`、`br-app/src/api/courseBooking.js`、`br-app/src/pages.json`。

口径：
- 预约页三种类型统一为纯选课：保留类型卡、课时列表、全套优惠条（仅 fixed/custom）、上课时间（仅 fixed/custom），底部为「确认选课」；优惠券/积分/支付方式/价格汇总/支付栏迁出。
- 线上视频卡片仅在至少一节课时 `has_video` 时出现；该模式下隐藏上课时间与全套条，课时显示 `price`，无视频课时置灰不可选。
- 计价抽到 `utils/coursePricing.js`（fixed/custom/video 三分支，含全套与试听免费），预约页摘要与确认页共用。
- 「确认选课」校验后 `navigateTo` 确认页，query 携带 `course_id`、`booking_type`、`schedule_type`、`lesson_ids`（逗号分隔），1V1 追加 `start_date`、`time_slot`。
- 确认页重新拉取课程与课时，只读展示类型/课时/上课时间（video 不展示），复刻优惠券、积分、支付方式、金额汇总与「立即支付」；提交 payload 与原预约页一致，video 按课时费用计价。
- `pages.json` 注册两个新页面（确认页、视频页）。

验收：`pnpm --prefix br-app build:h5` 通过；三种类型均可进入确认页并完成支付；返回预约页状态不丢失。

<!-- comet-task-ref:68f50275-7f39-4591-90b1-cc1dbceae58d -->
<!-- comet-task-ref:e5f46266-3377-4007-aec3-a7793a348a29 -->
<!-- comet-task-ref:2c6c9a95-1a47-4fac-bb84-85ac170c11f5 -->
<!-- comet-task-ref:b27c9384-6bce-48ab-8f13-a303ae2159d7 -->
<!-- comet-task-ref:40518457-99cc-47fc-91ae-f7c9616ab41f -->
<!-- comet-task-ref:21abef62-9045-4ba4-b223-fe12a1031af0 -->
<!-- comet-task-ref:b84eea1d-e270-4b01-89b4-ce759373822d -->

## 7. C 端视频页与订单列表（依赖：4、6）

范围：新增 `br-app/src/pages/training/course-video.vue`、`br-app/src/pages-sub/orders/index.vue`、`br-app/src/utils/formatters.js`、`br-app/src/api/courseBooking.js`。

口径：
- 视频页按 `booking_id` 调购后接口，左侧/顶部课时列表 + 播放器，点击课时切换 `video_url`；处理加载中、空数据、请求失败。
- 订单列表：`booking_type==='course' && schedule_type==='video'` 时，日期文案用 `end_date` 输出「于 YYYY-MM-DD 订购」；已完成订单「再来一单」替换为「查看视频」跳视频页；fixed/custom 文案与入口不变。

验收：`pnpm --prefix br-app build:h5` 通过；视频订单文案/按钮正确，fixed/custom 无回归。

<!-- comet-task-ref:80da62e6-1282-4e98-b3dc-7759aa82c845 -->
<!-- comet-task-ref:fe860fdd-bc6e-41f5-92aa-a3e8c607d02c -->
<!-- comet-task-ref:6711ff6a-1b2c-43c2-b181-5c517a3e3cee -->
<!-- comet-task-ref:eea5351e-a67b-4ab0-9c38-9c3d56dde1a1 -->
<!-- comet-task-ref:c66d69fd-3031-45c1-ab3f-6d97b608e586 -->

## 8. 文档、审查与整体验证（依赖：1–7）

范围：`docs/api.md`、代码审查记录、全量测试与手动链路。

口径：
- 补充课时字段、video 预约创建、视频上传、购后视频接口文档。
- 审查分层与重复校验常量；CRITICAL/IMPORTANT 必须修复。
- 运行 br-server pytest、br-admin/br-app 构建。
- 手动链路：管理端上传并保存 → C 端出现线上视频类型 → 选课 → 确认订单支付 → 订单「订购/查看视频」→ 播放。
- main 分支提交并推送 GitHub（只暂存本 change 相关文件）。

验收：pytest 全绿；两端构建通过；手动链路走通。

<!-- comet-task-ref:284cd1f7-8f88-462d-92a3-3477d37d07ce -->
<!-- comet-task-ref:8e22234e-ded1-4380-8b98-d4726b40cb5c -->
<!-- comet-task-ref:bc6341b4-865f-433b-b99c-57a3beadb788 -->
<!-- comet-task-ref:c62eb499-14d4-421e-8d22-eec571403878 -->
<!-- comet-task-ref:5849ee6c-17f0-4be0-a9b4-6141cc322ff0 -->
