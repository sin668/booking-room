---
comet_change: course-online-video-tutorial
role: technical-design
canonical_spec: openspec
archived-with: 2026-12-08-course-online-video-tutorial
status: final
---

## Context

现有课程预约由 `course_booking_service` 统一下单，订单统一以 `booking_type='course'` 落库，再用 `schedule_type` 区分固定班课（`fixed`）与 1V1 定制（`custom`）；订单列表、取消、评价、支付回调、定时状态推进均围绕 `booking_type='course'` 与 `schedule_type` 展开。课时数据由 `course_lessons` 承载，管理端课程编辑页直接对课时增删改。上传服务当前只处理图片，并已有 OSS/本地双存储适配器。详见 `proposal.md`。

## Goals / Non-Goals

**Goals:**

- 以最小侵入方式把「线上视频」接入现有课程订单体系，复用优惠券、积分、余额/微信支付与订单列表。
- 视频上传、课时费用、购后观看形成完整闭环，并保证视频地址不会在未购买时下发。

**Non-Goals:**

- 不做视频转码、HLS 切片、断点续传、防盗链签名 URL。
- 不改动固定班课与 1V1 定制的计价、排课、取消与状态推进语义。
- 不为线上视频提供试看、退款、按期更新等额外能力。

## Decisions

### 1. 线上视频订单复用 `booking_type='course'` + `schedule_type='video'`

新订单请求使用 `booking_type='video'`、`schedule_type='video'`，落库时仍写 `booking_type='course'`、`schedule_type='video'`。

- **理由**：订单列表富化、取消、评价、支付回调、定时任务等大量逻辑都以 `booking_type='course'` 为入口；新增 `course_video` 需要改动十余处过滤条件，回归面大。用 `schedule_type='video'` 判别线上视频，改动集中在计价、状态判定和展示层。
- **备选方案**：新增 `booking_type='course_video'`。已否决：跨模块过滤条件过多，收益不足以抵消风险。

### 2. 课时新增字段：`price` 与 `video_url`

`course_lessons` 新增 `price NUMERIC(10,2) NULL`、`video_url VARCHAR(500) NULL`。两者均可空，历史课时按无费用、无视频处理。

- **理由**：字段直接属于课时，语义清晰；可空保证旧数据与旧流程零迁移成本。
- **备选方案**：单独建课时视频表。当前只需单视频，单独建表属于过度设计。

### 3. 视频上传使用独立管理与校验入口

新增 `POST /api/v1/admin/upload/video`，强制 `upload:create` 权限，复用现有 `StorageAdapter`，对象 key 为 `videos/course-video/YYYY/MM/DD/{uuid}.{ext}`；仅允许 `.mp4/.mov/.webm`，上限 500MB。图片上传入口与视频入口互不接受对方类型。

- **理由**：图片校验包含图片签名检查，直接放宽会削弱图片安全边界；独立入口可以独立定义类型、体积与错误文案。
- **备选方案**：前端直传 OSS（STS 临时凭证）。已否决：需要新增凭证下发与跨域配置，且会扩大前端权限面。
- **实现要点**：视频不得整体读入内存。路由层按固定块大小（1MB）从 `UploadFile` 分块写入临时文件，累计超 500MB 立即中止并清理；随后 OSS 适配器用 `oss2.bucket.put_object_from_file` 上传临时文件，本地适配器用 `shutil.copyfile` 落盘，最后统一删除临时文件。图片上传保持现有一次性读取方式不变，避免影响既有路径。

### 4. 公开课时接口只返回 `has_video`，不返回视频地址

`GET /api/v1/courses/{course_id}/lessons` 返回每节课时的 `price` 与 `has_video`；视频地址只在购后接口返回。

- **理由**：避免未购买用户通过公开接口拿到视频链接。
- **残余风险**：OSS 视频对象本身是公开读 URL，拿到链接即可播放。通过 UUID 对象名降低可枚举性，并在购后接口做归属校验；真正的防盗链需要签名 URL 或私有 Bucket，列为非目标。

### 5. 线上视频计价按课时费用累加

`booking_type='video'` 时 `original_price = Σ(所选计费课时 price)`，不参与全套优惠；优惠券与积分按现有顺序叠加。未配置费用的课时按 0 计费。

- **理由**：符合「每节课时显示对应课时费用」的产品口径，且避免与班课套餐价产生歧义。
- **试听口径**：沿用现有 `paid_lesson_ids`（排除 `is_free_preview=True` 的课时）累加，试听课时仍免费但保留在订单 `lesson_ids` 中，订单课时展示与固定班课一致。

### 6. 线上视频订单状态

- 余额支付：创建即 `status='completed'`、`payment_status='paid'`。
- 微信支付：创建 `status='pending_start'`、`payment_status='pending'`，回调成功后 `status='completed'`。
- `booking_payment_service._determine_course_booking_status` 对 `schedule_type='video'` 直接返回 `completed`，避免无排课时被误判为 `in_progress`。
- 不生成 `course_schedules` / `lesson_schedules`；`booking.date` 取下单当天，订单列表复用 `end_date` 输出该日期，br-app 据此展示「于 YYYY-MM-DD 订购」。不新增 `ordered_at` 字段：`paid_at`、`created_at` 已在响应中，但下单日期语义已由 `date` 覆盖，避免再多一个日期来源。

### 7. C 端预约页改为纯选课页，三种类型统一进入确认订单页

- 预约页在固定班课、1V1 私人定制、线上视频三种类型下都只负责确定预约类型与课时（1V1 还包含上课日期与时段），底部统一为「确认选课」，不再展示优惠券、积分、支付方式、价格汇总与支付栏。
- 新增 `pages/training/course-video-confirm.vue`，接收 `course_id`、`booking_type`、`schedule_type`、`lesson_ids`，1V1 额外携带 `start_date`、`time_slot`；页面只读展示课程/类型/课时/上课时间，并复刻原预约页从优惠券往下的结算区。
- 线上视频仍额外隐藏上课时间并展示每节课时费用；无视频课时不可选。
- 新增 `pages/training/course-video.vue`，按订单加载已购课时并播放。
- **理由**：三种类型共用同一结算页，避免结算逻辑分叉；同时让预约页专注选课，交互一致。
- **状态传递**：预约页通过 `uni.navigateTo` query 传 `course_id`、`booking_type`、`schedule_type`、`lesson_ids`（逗号分隔）以及 1V1 的 `start_date`、`time_slot`；确认页重新拉取课时与课程信息，刷新页面或前进后退不丢状态，无需引入 Pinia/Vuex 或 eventChannel。
- **计价复用**：把预约页现有本地计价逻辑抽到 `br-app/src/utils/coursePricing.js`（固定班课/定制/线上视频三分支，含全套优惠与试听免费），预约页底部摘要与确认页金额汇总共同调用，避免两页价格口径漂移。后端仍是最终计价权威，前端只做展示预估。
- **权衡**：确认订单页与预约页会保留少量课程信息展示的重复；相比在原页面内做条件分支，拆分后对固定班课/定制流程的回归风险更低。若后续结算区继续膨胀，再抽取共享结算组件。

### 8. 订单列表基于 `schedule_type='video'` 切换文案与入口

已完成线上视频订单：日期文案改为「于 YYYY-MM-DD 订购」，`再来一单` 替换为 `查看视频`，跳转 `/pages/training/course-video?booking_id={id}`。其他类型保持原逻辑。

### 关键流程

```mermaid
sequenceDiagram
    participant Admin as 管理端
    participant API as br-server
    participant OSS as 阿里OSS
    participant User as 用户(br-app)

    Admin->>API: POST /api/v1/admin/upload/video
    API->>OSS: put_object(videos/course-video/...)
    OSS-->>API: url
    API-->>Admin: { url, object_key, size, content_type }
    Admin->>API: PUT /courses/{id}/lessons/{lid} { price, video_url }
    API-->>Admin: 课时保存成功

    User->>API: GET /courses/{id}/lessons
    API-->>User: lessons[{ price, has_video }]
    User->>User: 选择预约类型与课时 → 确认选课 → 确认订单页
    User->>API: POST /course-bookings { booking_type: video, schedule_type: video }
    API->>API: 校验课时视频/计价/优惠券/积分
    API-->>User: 201 { booking_id, payment_params? }
    Note over API: 余额支付→completed；微信→pending_start
    API-->>API: 微信回调成功 → completed

    User->>API: GET /course-bookings/{id}/videos
    API->>API: 校验归属/已支付/视频订单
    API-->>User: lessons[{ video_url }]
    User->>User: 播放课时视频
```

## Risks / Trade-offs

- [OSS 视频公开可播放] → 只在购后接口下发地址，使用 UUID 对象名；签名 URL 列为后续增强。
- [大文件上传占用内存] → 视频走分块落盘 + `put_object_from_file`，内存占用与文件大小解耦；仍需运维确认反向代理 `client_max_body_size` 不低于 500MB，否则会先于应用层返回 413。
- [管理员上传等待时间长] → 前端上传期间禁用保存与重复上传按钮并展示进度/加载态，避免 500MB 上传中出现重复提交。
- [`schedule_type='video'` 语义扩展] → 所有读取 `schedule_type` 的旧逻辑需确认对 `video` 的处理；取消/退款逻辑不会命中已完成订单。
- [确认页结算逻辑重复] → 以最小改动优先，后续出现第三处时再抽取共享组件。
- [微信支付对账] → 线上视频待支付订单沿用 `pending_start + pending`，可被现有对账任务覆盖。

## Migration Plan

1. 新增 alembic 迁移：`course_lessons` 增加 `price`、`video_url`，均可空；`downgrade` 删除两列。
2. 先发布 br-server（字段可空、接口向后兼容），再发布 br-admin 与 br-app。
3. 回滚：三端代码整体回退即可；字段保留不影响旧代码。如需彻底回滚，执行迁移 downgrade。
4. 回滚前确认无未支付的线上视频订单；已支付订单数据保留，视频入口随代码回退消失。
