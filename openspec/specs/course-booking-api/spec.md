# course-booking-api Specification

## Purpose
提供课程预约后端 API，支持查询课程课时列表、创建课程预约订单（含固定班课/1V1/全套课时优惠定价）、课程订单支付与取消，复用现有优惠券和支付基础设施。
## Requirements
### Requirement: Course lessons query API
系统 SHALL 提供 `GET /api/v1/courses/{course_id}/lessons` 接口，返回指定课程的全部课时列表，包含课时序号、标题、时长、状态、课时费用和是否有课时视频。

每节课时 MUST 包含 `price`（课时费用，单位元，未配置时为 0）与 `has_video`（布尔值，表示该课时是否已配置视频）。该接口 MUST NOT 返回课时视频地址。

#### Scenario: Query lessons for active course
- **WHEN** 客户端请求 `GET /api/v1/courses/{course_id}/lessons`
- **THEN** 返回 200，响应包含按 `sort_order` 升序排列的课时数组
- **AND** 每个课时包含 `id`、`title`、`duration_minutes`、`sort_order`、`status`（可预约/已满/已过期）、`price` 与 `has_video`

#### Scenario: Lesson without video
- **GIVEN** 课程下某节课时未配置视频
- **WHEN** 客户端请求课程课时列表
- **THEN** 该课时 `has_video` 为 false
- **AND** 响应中不包含该课时的视频地址

#### Scenario: Query lessons for non-existent course
- **WHEN** 客户端请求不存在的 course_id
- **THEN** 返回 404，错误信息为"课程不存在"

### Requirement: Course booking pricing logic
系统 SHALL 根据预约类型和课时数量计算课程预约价格。定价规则：
- **固定班课（fixed）**：`已选课时数 × course.price`
- **1V1私人定制（custom）**：`已选课时数 × course.custom_price`
- **全套课时（full_package）**：当已选课时数等于课程全部可预约课时数时，使用 `course.full_package_price` 优惠价格
- **线上视频（video）**：`所选各课时 price 之和`，不参与全套课时优惠

优惠券抵扣在课程费基础上计算，实付金额 = 课程费 - 优惠券抵扣金额；积分抵扣在优惠券抵扣后金额上计算。

#### Scenario: Fixed booking type pricing
- **GIVEN** 课程 `price=80`，用户选择 3 节固定班课课时
- **WHEN** 系统计算价格
- **THEN** `original_price = 240.00`（3 × 80）

#### Scenario: Custom 1V1 booking type pricing
- **GIVEN** 课程 `custom_price=200`，用户选择 2 节 1V1 课时
- **WHEN** 系统计算价格
- **THEN** `original_price = 400.00`（2 × 200）

#### Scenario: Full package discount pricing
- **GIVEN** 课程共 12 节可预约课时，`price=80`，`full_package_price=860`
- **WHEN** 用户选择全部 12 节课时
- **THEN** `original_price = 860.00`（全套优惠价）
- **AND** `discount_amount = 100.00`（12 × 80 - 860）

#### Scenario: Partial selection does not trigger full package price
- **GIVEN** 课程共 12 节课时，`full_package_price=860`
- **WHEN** 用户选择 10 节课时（非全部）
- **THEN** `original_price = 800.00`（10 × 80，不享受全套优惠）

#### Scenario: Online video pricing sums lesson prices
- **GIVEN** 课程三节课时费用分别为 ¥59.90、¥39.90、¥0
- **WHEN** 用户选择这三节课时并按线上视频下单
- **THEN** `original_price = 99.80`
- **AND** 不应用全套课时优惠

### Requirement: Course booking creation API
系统 SHALL 提供 `POST /api/v1/course-bookings` 接口创建课程预约订单。请求 MUST 包含 `course_id`、`booking_type`（fixed/custom/video）、`lesson_ids`（课时 ID 数组）、`schedule_type`（fixed/custom/video）、`payment_method`（balance/wechat），可选 `coupon_id`。

初始订单状态 SHALL 由预约类型与开课日期决定，判定逻辑 SHALL 收敛为领域层单一纯函数（不再由 `course_booking_service` 与 `booking_payment_service` 各持一份）：

- `booking_type='custom'`（1V1 私人定制）→ `status='pending_confirm'`（待管理员确认）
- `booking_type='fixed'`（固定班课）→ 取已预约第一课时日期 `first_lesson_date` 与今天（业务本地时区）比较：`first_lesson_date > today` → `status='pending_start'`；否则 → `status='in_progress'`
- `booking_type='video'`（线上视频）→ 余额支付订单直接为 `status='completed'`；微信支付下单时为 `status='pending_start'`、`payment_status='pending'`，支付成功后转为 `status='completed'`
- 当 `first_lesson_date` 无法确定时 SHALL 回退为 `in_progress`（保持现行 `else` 分支行为）

线上视频订单 MUST 校验所选课时全部已配置视频；存在未配置视频的课时时 SHALL 返回 400，且 MUST NOT 创建订单。线上视频订单 MUST NOT 生成排课记录。

`status='pending_confirm'` 的订单 SHALL NOT 被微信支付回调提前推进状态；其余订单在支付成功后 SHALL 按同一判定函数重新计算状态。线上视频订单的支付回调 SHALL 直接判定为 `completed`。

未支付订单（微信支付下单后）SHALL 为 `status='pending_start'` 且 `payment_status='pending'`。该组合同时被支付对账任务用作查询条件（`status='pending_start' AND payment_status='pending' AND payment_provider='wechat'`），是两个 `pending` 字面量在同一查询中共现的点，重命名 SHALL 只改动 `status` 侧。

#### Scenario: Create course booking with balance payment
- **GIVEN** 用户已登录，课程存在且状态为 active
- **WHEN** 用户提交课程预约，选择余额支付，余额充足
- **THEN** 系统创建 booking 记录，`booking_type='course'`、`course_id`、`lesson_ids`、`payment_method='balance'`、`payment_status='paid'`
- **AND** `status` 按预约类型与开课日期判定为 `pending_confirm`、`pending_start` 或 `in_progress`
- **AND** 返回 201，响应包含 `booking_id` 和订单摘要

#### Scenario: Create fixed course booking before first lesson date
- **GIVEN** 用户提交 `booking_type='fixed'` 的课程预约
- **AND** 已预约第一课时日期晚于今天
- **WHEN** 系统创建订单
- **THEN** `status` 为 "pending_start"

#### Scenario: Create fixed course booking on or after first lesson date
- **GIVEN** 用户提交 `booking_type='fixed'` 的课程预约
- **AND** 已预约第一课时日期早于或等于今天
- **WHEN** 系统创建订单
- **THEN** `status` 为 "in_progress"

#### Scenario: Create custom 1V1 course booking
- **GIVEN** 用户提交 `booking_type='custom'` 的 1V1 私人定制预约
- **WHEN** 系统创建订单
- **THEN** `status` 为 "pending_confirm"，等待管理员确认
- **AND** 用户选择的日期与时间段 SHALL 存入 booking 记录供管理员确认时使用

#### Scenario: Create online video course booking with balance
- **GIVEN** 用户选择全部已配置视频的课时并选择余额支付
- **WHEN** 提交 `booking_type='video'`、`schedule_type='video'` 的订单且余额充足
- **THEN** 返回 201
- **AND** 订单 `status='completed'`、`payment_status='paid'`
- **AND** 不生成 `course_schedules` 或 `lesson_schedules` 记录

#### Scenario: Create online video course booking with WeChat payment
- **GIVEN** 用户选择线上视频课时并选择微信支付
- **WHEN** 系统创建订单
- **THEN** 订单 `status='pending_start'`、`payment_status='pending'`
- **AND** 返回 `payment_params`
- **AND** 微信支付回调成功后订单 `status='completed'`、`payment_status='paid'`

#### Scenario: Reject video booking containing lesson without video
- **GIVEN** 用户提交线上视频订单
- **AND** 所选课时中存在未配置视频的课时
- **WHEN** 系统校验订单
- **THEN** 返回 400，提示课时不可用于线上视频
- **AND** 不创建订单、不扣减余额、不使用优惠券、不扣减积分

#### Scenario: Reject mismatched booking_type and schedule_type
- **WHEN** 用户提交 `booking_type` 与 `schedule_type` 不一致的课程预约（如 `booking_type='fixed'`、`schedule_type='video'`）
- **THEN** 返回 422，且不创建订单
- **AND** 服务端 SHALL NOT 允许客户端通过两者不一致绕过线上视频课时校验

#### Scenario: Create course booking with WeChat payment
- **GIVEN** 用户已登录，选择微信支付
- **WHEN** 用户提交课程预约
- **THEN** 系统创建 booking 记录，`payment_status='pending'`、`status='pending_start'`
- **AND** 调用微信支付 JSAPI 下单
- **AND** 返回 201，响应包含 `payment_params`（用于前端 `uni.requestPayment`）

#### Scenario: WeChat payment callback does not advance pending-confirm booking
- **GIVEN** 一笔 `status='pending_confirm'` 的 1V1 定制课程预约
- **WHEN** 微信支付回调成功
- **THEN** `payment_status` 变为 "paid"
- **AND** `status` SHALL 保持 "pending_confirm"，SHALL NOT 被推进为 `in_progress` 或 `pending_start`

#### Scenario: WeChat payment callback recomputes other course booking status
- **GIVEN** 一笔 `status='pending_start'`、`payment_status='pending'` 的固定班课预约
- **WHEN** 微信支付回调成功
- **THEN** `payment_status` 变为 "paid"
- **AND** `status` SHALL 由与创建时相同的领域判定函数按开课日期重新计算

#### Scenario: Payment reconciliation query touches only status side
- **WHEN** 支付对账任务查询待核对的微信支付订单
- **THEN** 查询条件 SHALL 为 `status='pending_start' AND payment_status='pending' AND payment_provider='wechat'`
- **AND** `payment_status='pending'`（待支付）SHALL NOT 被重命名触及

#### Scenario: Create booking with coupon
- **GIVEN** 用户选择一张有效优惠券
- **WHEN** 用户提交课程预约
- **THEN** 系统将优惠券关联到 booking
- **AND** `total_price = original_price - coupon_discount`
- **AND** 优惠券标记为已使用

#### Scenario: Create booking with invalid course
- **WHEN** 用户提交不存在的 course_id
- **THEN** 返回 404，错误信息为"课程不存在"

#### Scenario: Create booking with empty lesson selection
- **WHEN** 用户提交 `lesson_ids` 为空数组
- **THEN** 返回 422，错误信息为"请至少选择一节课时"

#### Scenario: Create booking with insufficient balance
- **GIVEN** 用户选择余额支付，余额不足
- **WHEN** 用户提交课程预约
- **THEN** 返回 400，错误信息为"余额不足"

### Requirement: Course booking list query
系统 SHALL 在现有 `GET /api/v1/bookings` 列表中支持返回课程预约订单。课程预约通过 `booking_type='course'` 标识，与自习室预约共存于 bookings 表。

#### Scenario: Query all bookings including course bookings
- **WHEN** 用户请求预约列表
- **THEN** 返回结果包含自习室预约和课程预约
- **AND** 课程预约记录包含 `course_name`、`lesson_titles`、`booking_type='course'` 信息

### Requirement: Course booking cancellation
系统 SHALL 支持取消课程预约订单，复用现有取消退款逻辑。课程预约取消后，已使用的优惠券 MUST 恢复为可用状态。

可取消的课程预约状态 SHALL 为 `pending_start`（待开始）与 `pending_confirm`（待确认，1V1 定制）；`in_progress` 状态的课程订单按通用取消策略处理。取消管理端课程订单时，仅删除该订单专属的 `schedule_type='custom'`（定制）排课与对应课时记录，`schedule_type='fixed'`（固定班课）排课一律保留。

#### Scenario: Cancel paid course booking
- **GIVEN** 用户有一笔已支付且状态为 `in_progress` 的课程预约
- **WHEN** 用户请求取消
- **THEN** 预约状态变为 `cancelled`
- **AND** 退款金额按现有取消政策计算
- **AND** 使用的优惠券恢复为可用

#### Scenario: Cancel pending course booking
> 标题沿用主 spec 原名（MODIFIED 整块替换语义要求）。主 spec 该 Scenario 的“pending”指**待支付**（`payment_status='pending'`），与订单状态重命名无关，语义保持不变。
- **GIVEN** 用户有一笔 `status='pending_start'`、`payment_status='pending'`（待支付）的课程预约
- **WHEN** 用户请求取消
- **THEN** 预约状态变为 `cancelled`
- **AND** 不产生退款
- **AND** 使用的优惠券恢复为可用

#### Scenario: Cancel paid pending-start course booking
- **GIVEN** 用户有一笔 `status='pending_start'`、`payment_status='paid'` 的课程预约
- **WHEN** 用户请求取消
- **THEN** 预约状态变为 `cancelled`
- **AND** 全额退款，`penalty_amount` 为 0
- **AND** 使用的优惠券恢复为可用

#### Scenario: Cancel pending-confirm custom course booking
- **GIVEN** 用户有一笔 `status='pending_confirm'` 且已支付的 1V1 定制课程预约
- **WHEN** 用户请求取消
- **THEN** 预约状态变为 `cancelled`，全额退款
- **AND** 该订单专属的 `schedule_type='custom'` 排课与课时记录被删除

#### Scenario: Cancel course booking keeps fixed schedule
- **GIVEN** 用户取消的课程预约关联 `schedule_type='fixed'` 的排课
- **WHEN** 取消成功
- **THEN** `course_schedules` 与 `lesson_schedules` 记录 SHALL 保留不删除

### Requirement: Course booking points deduction
系统 SHALL 支持课程订单使用签到积分抵扣，规则与座位订单一致：创建请求体可选 `points_used`（整数，默认 0），其值 MUST 为 100 的整数倍（100 积分 = ¥1.00）。后端 MUST 校验用户签到积分充足，且积分抵扣金额不超过优惠券抵扣后的应付金额；校验通过后 SHALL 在创建订单的同一事务内原子扣减用户积分，并将 `points_used` 与 `points_discount`（= `points_used` / 100，单位元）写入订单。`total_price` SHALL 等于券后应付金额减去积分抵扣金额。

积分校验失败时系统 SHALL 返回 HTTP 400，且 SHALL NOT 创建订单、SHALL NOT 扣减积分、SHALL NOT 使用优惠券。

课程订单被取消（含 `pending_confirm` 待确认、待支付取消、用户取消与管理端取消）或因支付超时/失败被清理时，系统 SHALL 将订单已用积分全额退还给用户，与优惠券恢复同一时机。

创建响应 SHALL 包含 `points_used`（整数）与 `points_discount`（数字，单位元）字段。

#### Scenario: Create course booking with points
- **GIVEN** 用户有 3000 可用积分，且课程订单优惠券抵扣后应付金额为 42.00 元
- **WHEN** 用户发送 `POST /api/v1/course-bookings`，请求体包含 `points_used=2000`
- **THEN** 返回 HTTP 201
- **AND** 订单 `points_used=2000`、`points_discount=20.00`、`total_price=22.00`
- **AND** 用户积分余额减少 2000
- **AND** 响应包含 `points_used` 与 `points_discount` 字段

#### Scenario: Points must be a multiple of 100
- **GIVEN** 用户有 500 可用积分
- **WHEN** 用户提交课程预约且 `points_used=150`
- **THEN** 返回 HTTP 400，错误信息为"积分数必须为100的倍数"
- **AND** 不创建订单，用户积分余额不变

#### Scenario: Insufficient points
- **GIVEN** 用户只有 100 可用积分
- **WHEN** 用户提交课程预约且 `points_used=200`
- **THEN** 返回 HTTP 400，错误信息为"积分不足"
- **AND** 不创建订单，用户积分余额不变

#### Scenario: Points discount exceeds payable amount
- **GIVEN** 课程订单优惠券抵扣后应付金额为 0.00 元（全部为免费试听课时）
- **WHEN** 用户提交 `points_used=100`
- **THEN** 返回 HTTP 400，错误信息为"积分抵扣金额不能超过应付金额"
- **AND** 不创建订单，用户积分余额不变

#### Scenario: Cancel course booking restores points
- **GIVEN** 一笔使用 2000 积分抵扣的已支付课程订单
- **WHEN** 用户或管理员取消该订单
- **THEN** 订单状态变为 `cancelled`
- **AND** 用户积分余额增加 2000

#### Scenario: Cancel unpaid course booking restores points
- **GIVEN** 一笔使用积分、待支付的课程订单
- **WHEN** 用户取消该订单或支付超时导致订单被清理
- **THEN** 订单状态变为 `cancelled`
- **AND** 用户积分余额增加该订单已用积分数

### Requirement: Online video booking order representation
课程订单列表与详情 SHALL 对线上视频订单返回可区分的信息：`booking_type='course'`、`schedule_type='video'`，并包含所选课时标题、支付金额与完成状态；线上视频订单的 `end_date` SHALL 取订单下单日期，用于展示「于 YYYY-MM-DD 订购」。

#### Scenario: List online video order
- **GIVEN** 用户有一笔已完成的线上视频课程订单
- **WHEN** 用户请求订单列表
- **THEN** 该订单 `booking_type='course'`、`schedule_type='video'`
- **AND** 返回 `course_name`、`lesson_titles`、`total_price`
- **AND** 返回的 `end_date` 等于订单下单日期

#### Scenario: Video order has no lesson schedule
- **GIVEN** 用户有一笔线上视频课程订单
- **WHEN** 用户请求订单详情
- **THEN** 订单不包含排课课时时间信息
- **AND** 不返回上课时间相关字段的排课数据

### Requirement: Purchased lesson video query API
系统 SHALL 提供 `GET /api/v1/course-bookings/{booking_id}/videos` 接口，返回该订单已购买课时及其视频播放地址。仅订单归属用户可访问；订单 MUST 为 `booking_type='course'`、`schedule_type='video'` 且 `payment_status='paid'`。

响应 SHALL 包含 `booking_id`、`course_name` 与按 `sort_order` 排列的 `lessons` 数组，每节课时包含 `id`、`title`、`duration_minutes`、`price`、`video_url`。

#### Scenario: Query purchased videos
- **GIVEN** 用户拥有一笔已支付、已完成的线上视频订单
- **WHEN** 用户请求 `GET /api/v1/course-bookings/{booking_id}/videos`
- **THEN** 返回 200
- **AND** 响应包含该订单全部已购课时及各自的 `video_url`

#### Scenario: Reject video query for non-video order
- **GIVEN** 订单为固定班课或 1V1 定制订单
- **WHEN** 用户请求该订单的课时视频
- **THEN** 返回 400，提示订单不支持课时视频

#### Scenario: Reject video query for unpaid order
- **GIVEN** 线上视频订单尚未支付
- **WHEN** 用户请求该订单的课时视频
- **THEN** 返回 400 或 403
- **AND** 不返回课时视频地址

#### Scenario: Reject video query for other user's order
- **GIVEN** 订单属于其他用户
- **WHEN** 当前用户请求该订单的课时视频
- **THEN** 返回 404，错误信息为"预约不存在"

