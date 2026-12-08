## 1. 数据模型与迁移

- [x] 1.1 在 `CourseLesson` 模型新增 `price`（Numeric(10,2)，可空）与 `video_url`（String(500)，可空）字段 <!-- comet-task:90084a58-ff74-45d2-8b36-dfe89d9ca075 -->
- [x] 1.2 新增 alembic 迁移，为 `course_lessons` 添加 `price`、`video_url` 列，并实现 downgrade 删除两列 <!-- comet-task:5aaf3e4b-49e0-4d72-844c-5caa468ffd22 -->
- [x] 1.3 扩展 `AdminLessonItem`、`AdminLessonCreate`、`AdminLessonUpdate` schema，支持 `price` 与 `video_url` <!-- comet-task:1b5434b9-d23f-4f4f-943b-7757e5931b1f -->
- [x] 1.4 更新 `admin_course_service` 的课时创建/更新逻辑，持久化 `price` 与 `video_url` <!-- comet-task:942c7876-4032-4805-8523-fbb06b2c0187 -->

## 2. 后端视频上传

- [x] 2.1 扩展上传服务，新增视频校验：允许 `.mp4/.mov/.webm` 及对应 content-type，单文件上限 500MB，对象 key 使用 `videos/course-video/YYYY/MM/DD/{uuid}.{ext}` <!-- comet-task:f2cef243-75e6-4ca1-b8d5-f09e1f08f40b -->
- [x] 2.2 新增管理端视频上传路由 `POST /api/v1/admin/upload/video`，强制 `upload:create` 权限，并保持与图片上传入口相互隔离 <!-- comet-task:ea68a04d-91b3-45a4-860f-a5435a9ebbae -->
- [x] 2.3 补充上传服务单元测试：视频成功上传、图片误传视频入口被拒、视频误传图片入口被拒、格式不支持、体积超限 <!-- comet-task:e2c9f03d-18fe-4458-9c1e-0c5d86357e50 -->

## 3. 后端课时查询与线上视频下单

- [x] 3.1 `GET /api/v1/courses/{course_id}/lessons` 课时项返回 `price` 与 `has_video`，且不返回 `video_url` <!-- comet-task:d974b425-29e1-40b4-9a8b-660f8cdd0e8f -->
- [x] 3.2 扩展 `CourseBookingCreate`：`booking_type` 支持 `video`，`schedule_type` 支持 `video` <!-- comet-task:47fbaf1a-4b3a-445d-8944-ee0b9e639b09 -->
- [x] 3.3 在 `course_booking_service` 增加线上视频分支：校验所选课时均有视频、按课时 `price` 累加计价、不应用全套优惠、不生成排课记录 <!-- comet-task:fa295398-ea58-4561-9b12-b269e387187c -->
- [x] 3.4 线上视频订单落库为 `booking_type='course'`、`schedule_type='video'`；余额支付直接 `completed`，微信支付先 `pending_start` 后由回调置为 `completed` <!-- comet-task:574ea8e0-0d63-4f9c-8453-fbbaa1d92b4e -->
- [x] 3.5 `booking_payment_service._determine_course_booking_status` 对 `schedule_type='video'` 返回 `completed` <!-- comet-task:b8aa480b-38c2-4370-b668-e173b6a2eb3a -->
- [x] 3.6 补充服务层单元测试：视频计价、含无视频课时被拒、余额/微信初始状态、微信回调转已完成 <!-- comet-task:bb241e87-f119-4964-8b12-e7e2a2a219b1 -->

## 4. 后端订单展示与购后视频接口

- [x] 4.1 订单列表与详情序列化：线上视频订单返回 `schedule_type='video'`，`end_date` 取订单下单日期，不返回排课课时时间 <!-- comet-task:590c9fd6-0a09-4af2-a382-c7fdbaae7035 -->
- [x] 4.2 新增 `GET /api/v1/course-bookings/{booking_id}/videos`，校验归属、`schedule_type='video'` 与 `payment_status='paid'`，返回已购课时及 `video_url` <!-- comet-task:f5389b99-e9d0-44ca-bc23-8a6171503351 -->
- [x] 4.3 补充接口测试：正常查询、非视频订单被拒、未支付被拒、越权访问返回 404 <!-- comet-task:5e29e9ab-eabd-4f30-9cb1-15febe67aacc -->

## 5. 管理端课程编辑页

- [x] 5.1 `br-admin` 课时类型与 API 客户端补充 `price`、`video_url` 字段 <!-- comet-task:ef9d021a-63c4-4909-a6e5-40a5dc4ed48c -->
- [x] 5.2 上传客户端新增 `uploadVideo`，调用管理端视频上传接口 <!-- comet-task:37926ac7-aacd-43be-ab3f-5d9c3d2f2563 -->
- [x] 5.3 课程编辑页课时编辑态新增「课时费用」输入项（位于时长之后）并随保存提交 <!-- comet-task:4a0981ec-72fb-409b-83b3-55eaf5e2289a -->
- [x] 5.4 课时编辑态新增「上传视频」按钮，上传成功后回写 `video_url`；保存后课时行展示播放图标 <!-- comet-task:ad96a620-3cf2-4bcb-a0a8-27b049896091 -->
- [x] 5.5 点击播放图标打开视频播放层并播放课时视频，支持关闭 <!-- comet-task:a3da33e1-edd2-48d6-b9b4-6e9958101ec0 -->
- [x] 5.6 运行 br-admin 构建与 lint 验证 <!-- comet-task:9626c166-0ff4-4176-a533-d9716e0e3cf7 -->

## 6. C 端预约页与确认订单页

- [x] 6.1 `course-booking` API 客户端类型注释更新，新增 `getBookedLessonVideos` <!-- comet-task:68f50275-7f39-4591-90b1-cc1dbceae58d -->
- [x] 6.2 预约页预约类型新增「线上视频」卡片，仅在存在 `has_video` 课时时展示 <!-- comet-task:e5f46266-3377-4007-aec3-a7793a348a29 -->
- [x] 6.3 线上视频模式隐藏上课时间、全套优惠条、优惠券/积分/支付方式/价格汇总与底部支付栏；课时显示各自费用，无视频课时置灰不可选 <!-- comet-task:2c6c9a95-1a47-4fac-bb84-85ac170c11f5 -->
- [x] 6.4 预约页三种类型统一为「确认选课」：移除优惠券、积分、支付方式、价格汇总与底部支付栏，校验已选课时（1V1 还需校验上课日期）后携带课程、类型、课时与时间信息跳转确认订单页 <!-- comet-task:b27c9384-6bce-48ab-8f13-a303ae2159d7 -->
- [x] 6.5 新增 `pages/training/course-video-confirm.vue`：只读展示课程/预约类型/课时/上课时间（线上视频不展示上课时间），提供优惠券、积分、支付方式、金额汇总与「立即支付」 <!-- comet-task:40518457-99cc-47fc-91ae-f7c9616ab41f -->
- [x] 6.6 确认订单页按固定班课、1V1 私人定制、线上视频三种类型提交订单：固定班课/定制复用现有排课逻辑，线上视频按课时费用计价；余额/微信支付流程复用，支付成功后进入订单列表 <!-- comet-task:21abef62-9045-4ba4-b223-fe12a1031af0 -->
- [x] 6.7 在 `pages.json` 注册确认订单页与课程视频页 <!-- comet-task:b84eea1d-e270-4b01-89b4-ce759373822d -->

## 7. C 端视频页与订单列表

- [x] 7.1 新增 `pages/training/course-video.vue`：按 `booking_id` 加载已购课时，点击课时播放对应视频 <!-- comet-task:80da62e6-1282-4e98-b3dc-7759aa82c845 -->
- [x] 7.2 订单列表识别 `schedule_type='video'`：已完成订单日期文案改为「于 YYYY-MM-DD 订购」 <!-- comet-task:fe860fdd-bc6e-41f5-92aa-a3e8c607d02c -->
- [x] 7.3 订单列表已完成视频订单将「再来一单」替换为「查看视频」，点击跳转课程视频页 <!-- comet-task:6711ff6a-1b2c-43c2-b181-5c517a3e3cee -->
- [x] 7.4 确认固定班课/1V1 订单的结课文案与「再来一单」保持不变 <!-- comet-task:eea5351e-a67b-4ab0-9c38-9c3d56dde1a1 -->
- [x] 7.5 运行 br-app H5 构建验证 <!-- comet-task:c66d69fd-3031-45c1-ab3f-6d97b608e586 -->

## 8. 文档、审查与整体验证

- [x] 8.1 更新 `docs/api.md`：课时查询新增字段、预约创建支持 video、视频上传接口、购后视频接口 <!-- comet-task:284cd1f7-8f88-462d-92a3-3477d37d07ce -->
- [x] 8.2 代码审查与重构：确认 api/routes → services → models → schemas 分层，抽离重复的视频校验常量，避免在路由层散落业务判断 <!-- comet-task:8e22234e-ded1-4380-8b98-d4726b40cb5c -->
- [x] 8.3 运行 br-server 相关 pytest 与整体测试 <!-- comet-task:bc6341b4-865f-433b-b99c-57a3beadb788 -->
- [x] 8.4 手动验证关键链路：管理端上传视频并保存 → C 端出现线上视频类型 → 选课 → 确认订单支付 → 订单显示订购/查看视频 → 播放视频 <!-- comet-task:c62eb499-14d4-421e-8d22-eec571403878 -->
- [ ] 8.5 在 main 分支提交并推送 GitHub <!-- comet-task:5849ee6c-17f0-4be0-a9b4-6141cc322ff0 -->
