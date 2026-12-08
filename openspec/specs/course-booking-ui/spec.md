# course-booking-ui Specification

## Purpose
提供课程预约前端页面，用户可在培训课程详情页进入预约流程，选择预约类型和课时，享受全套课时优惠，选择优惠券和支付方式后完成下单。UI 严格参考 `prototype/course-booking.html` 高保真原型图。
## Requirements
### Requirement: Course booking page entry
系统 SHALL 在培训课程详情页（`pages/training/course-detail.vue`）提供"立即预约"入口，点击后跳转到课程预约页面（`pages/training/course-booking.vue`），传递 `course_id` 参数。

#### Scenario: Navigate to course booking page
- **WHEN** 用户在课程详情页点击"立即预约"按钮
- **THEN** 跳转到 `/pages/training/course-booking?course_id={id}`

### Requirement: Course info summary display
页面顶部 SHALL 展示课程摘要信息，包含课程封面图、课程名称、教师名称与头像、单价。UI 参照原型图 Course Info Summary 区域。

#### Scenario: Display course summary
- **GIVEN** 用户进入课程预约页面
- **WHEN** 页面加载完成
- **THEN** 顶部显示课程封面图（圆角方形）、课程名称、教师头像与姓名
- **AND** 右侧显示单价（如 ¥80/课时）

### Requirement: Booking type selection
页面 SHALL 提供预约类型选择：固定班课（课程存在进行中的固定班课排课时）、1V1 私人定制（课程配置了定制价时）和线上视频（课程至少有一节已配置视频的课时时）。仅有线上视频、没有进行中固定班课排课的课程 MUST 只展示并默认选中线上视频。以卡片形式展示，选中态显示蓝色边框和勾选图标。UI 参照原型图 Booking Type Selection 区域，线上视频卡片沿用同一视觉规范。

#### Scenario: Default booking type is fixed
- **GIVEN** 课程存在进行中的固定班课排课
- **WHEN** 页面加载完成
- **THEN** "固定班课"卡片显示选中态（蓝色边框 + 勾选图标）
- **AND** 显示固定班课时间表（如"每周二 14:00-16:00"）和单价

#### Scenario: Default booking type is online video for video-only course
- **GIVEN** 课程没有进行中的固定班课排课，且至少一节课时已配置视频
- **WHEN** 页面加载完成
- **THEN** 预约类型区域只展示"线上视频"卡片
- **AND** "线上视频"卡片显示选中态
- **AND** 不展示"固定班课"与"1V1私人定制"卡片

#### Scenario: Switch to custom 1V1
- **WHEN** 用户点击"1V1私人定制"卡片
- **THEN** "1V1私人定制"显示选中态，"固定班课"取消选中
- **AND** 单价更新为 1V1 价格（如 ¥200/课时）
- **AND** 上课时间区域切换为日期+时段选择器

#### Scenario: Switch back to fixed
- **WHEN** 用户从 1V1 切换回固定班课
- **THEN** 固定班课卡片恢复选中态
- **AND** 单价恢复为固定班课价格
- **AND** 上课时间区域显示固定时间表

#### Scenario: Deselect unselectable lessons when switching to fixed
- **GIVEN** 用户在线上视频或 1V1 私人定制下选中了课时
- **AND** 其中部分课时在固定班课下已过期不可选
- **WHEN** 用户切换到固定班课
- **THEN** 已过期课时取消选中
- **AND** 其余可选课时保持选中

#### Scenario: Show online video type only when course has video lessons
- **GIVEN** 课程下至少一节课时已配置视频
- **WHEN** 页面加载完成
- **THEN** 预约类型区域展示"线上视频"卡片
- **AND** 其描述文案表明按课时购买视频课程

#### Scenario: Hide online video type when no video lessons
- **GIVEN** 课程下所有课时都未配置视频
- **WHEN** 页面加载完成
- **THEN** 预约类型区域不展示"线上视频"卡片

### Requirement: Lesson multi-select
页面 SHALL 展示课程课时列表，每节课时显示序号、标题、时长、可预约状态和单价。用户可通过点击切换选中/取消，支持多选。选择线上视频类型时，每节课时 SHALL 显示该课时自身的课时费用，未配置视频的课时 MUST 置灰且不可选择。UI 参照原型图 Lesson Selection 区域。

#### Scenario: Display lesson list
- **WHEN** 页面加载完成
- **THEN** 显示课时列表，每节包含 checkbox、图标、标题（如"第1讲 · 马克思主义基本原理"）、时长和单价
- **AND** 头部显示"已选 N 节"计数

#### Scenario: Toggle lesson selection
- **WHEN** 用户点击一节未选中的课时
- **THEN** 该课时显示选中态（蓝色背景 + checkbox 勾选）
- **AND** "已选"计数 +1
- **AND** 底部价格实时更新

#### Scenario: Deselect a lesson
- **WHEN** 用户点击一节已选中的课时
- **THEN** 该课时取消选中态
- **AND** "已选"计数 -1
- **AND** 底部价格实时更新

#### Scenario: Display per-lesson price in video mode
- **GIVEN** 用户选择"线上视频"类型
- **WHEN** 课时列表渲染
- **THEN** 每节课时显示其 `price` 作为课时费用
- **AND** 课时费用为 0 的课时显示 ¥0

#### Scenario: Disable lesson without video in video mode
- **GIVEN** 用户选择"线上视频"类型
- **AND** 某节课时 `has_video=false`
- **WHEN** 用户点击该课时
- **THEN** 该课时置灰且不进入选中态
- **AND** "已选"计数不变

### Requirement: Full package expand and discount
页面 SHALL 在固定班课或 1V1 私人定制模式下，于课时列表底部展示"全套课时更划算"推广条。点击后展开全部课时并自动全选，显示全套优惠价格。线上视频模式 MUST NOT 展示该推广条。UI 参照原型图 Full course promo 区域。

#### Scenario: Show full package promo bar
- **GIVEN** 课程有多节课时可选
- **AND** 用户选择固定班课或 1V1 私人定制
- **WHEN** 课时列表渲染完成
- **THEN** 列表底部显示推广条，包含"全套N课时更划算"和"立省¥XX"以及"查看全套 →"文字链

#### Scenario: Expand all lessons with full package price
- **WHEN** 用户点击"查看全套 →"
- **THEN** 展开全部课时（如果之前只显示部分）
- **AND** 所有课时自动全选
- **AND** 显示 toast 提示"已选择全套N课时，立省¥XX"
- **AND** 价格区域显示全套优惠价格

#### Scenario: Hide full package promo in video mode
- **GIVEN** 用户选择"线上视频"类型
- **WHEN** 课时列表渲染完成
- **THEN** 不展示"全套课时更划算"推广条
- **AND** 不显示全套优惠价格

### Requirement: Schedule display
页面 SHALL 根据预约类型显示对应的上课时间信息。固定班课显示固定时间表，1V1 显示日期+时段选择器。UI 参照原型图 Schedule 区域。

#### Scenario: Display fixed schedule
- **GIVEN** 用户选择固定班课
- **THEN** 显示固定时间表区域（如"每周二 14:00-16:00"）
- **AND** 显示下次上课时间标签

#### Scenario: Display custom schedule picker
- **GIVEN** 用户选择 1V1 私人定制
- **THEN** 显示横向日期选择器（今天/明天/周几）
- **AND** 显示时段网格（如 09:00-11:00、14:00-16:00 等）
- **AND** 已满时段显示为不可选（灰色+删除线）

### Requirement: Coupon selection
页面 SHALL 提供优惠券选择入口，展示已选优惠券的抵扣金额。UI 参照原型图 Coupon Row 区域。

#### Scenario: Select coupon
- **WHEN** 用户点击优惠券行
- **THEN** 弹出优惠券选择弹窗
- **AND** 展示当前可用优惠券列表

#### Scenario: Display selected coupon discount
- **GIVEN** 用户已选择一张优惠券
- **THEN** 优惠券行显示抵扣金额（如"-¥5.00"，红色文字）

### Requirement: Payment method selection
页面 SHALL 提供支付方式选择，支持账户余额和微信支付。UI 参照原型图 Payment Method 区域。

#### Scenario: Display payment methods
- **WHEN** 页面加载完成
- **THEN** 显示"账户余额"选项（含当前余额金额）和"微信支付"选项
- **AND** 默认选中"账户余额"

### Requirement: Price summary and checkout
预约课程页在固定班课、1V1 私人定制、线上视频三种类型下 SHALL 仅用于选课，MUST NOT 展示优惠券、积分、支付方式与价格明细。底部固定操作栏 SHALL 展示已选课时数量、预约类型、已选课时标题，以及所选课时的课程费合计，并提供「确认选课」按钮，点击后跳转确认订单页；优惠券、积分、支付方式与最终实付金额统一在确认订单页完成。UI 参照自习室座位预约底部栏（信息区两行 + 价格与主按钮同行）。

#### Scenario: Booking page shows selected lessons and price
- **GIVEN** 用户进入预约课程页
- **WHEN** 页面渲染底部操作栏
- **THEN** 信息区显示「已选 N 节」、当前预约类型与已选课时标题
- **AND** 显示所选课时的课程费合计（命中全套优惠时按全套价计算）
- **AND** 主按钮显示「确认选课」
- **AND** 不展示优惠券、积分与支付方式

#### Scenario: Confirm with fixed lessons
- **GIVEN** 用户选择固定班课并选择了至少一节课时
- **WHEN** 用户点击「确认选课」
- **THEN** 跳转确认订单页并携带课程、预约类型、课时与上课时间信息

#### Scenario: Confirm with custom lessons
- **GIVEN** 用户选择 1V1 私人定制并已选择上课日期与时段
- **WHEN** 用户点击「确认选课」
- **THEN** 跳转确认订单页并携带课程、预约类型、课时、上课日期与时段

#### Scenario: Display price breakdown
- **GIVEN** 用户在确认订单页选择了 N 节课时和优惠券
- **THEN** 价格摘要显示对应预约类型的课程费小计
- **AND** 显示优惠券抵扣金额
- **AND** 显示实付金额（小计 - 优惠券 - 积分）

#### Scenario: Submit course booking
- **WHEN** 用户在确认订单页点击「立即支付」
- **THEN** 按钮显示加载状态"支付中..."
- **AND** 根据支付方式执行余额扣款或微信支付
- **AND** 支付成功后显示预约成功弹窗
- **AND** 弹窗包含课程名称、教师、课时数、上课时间和支付金额

#### Scenario: Payment success completion
- **WHEN** 用户在成功弹窗点击"完成"
- **THEN** 关闭弹窗并跳转到订单列表页

#### Scenario: Video mode uses confirm button
- **GIVEN** 用户选择「线上视频」类型
- **WHEN** 页面渲染底部操作栏
- **THEN** 信息区显示「线上视频」与已选课时标题
- **AND** 显示所选课时的课时费用合计
- **AND** 主按钮显示「确认选课」
- **AND** 不展示优惠券、积分与支付方式区域

### Requirement: Course booking order display in order list
订单列表页（`pages/orders/index.vue`）SHALL 支持展示课程预约订单，与自习室预约订单共存。课程预约订单展示差异化的信息。

状态标签 SHALL 使用新词表，与自习室预约共用 `constants/booking.js` 的 `BOOKING_STATUS_LABELS` 单一映射：待确认（`pending_confirm`）/待开始（`pending_start`）/进行中（`in_progress`）/已完成（`completed`）/已取消（`cancelled`）。「待支付」不由 `status` 派生，而由 `payment_status='pending'` 派生（详见 `study-room-booking-ui` 的 My bookings list page）。映射表中旧词表键 `pending` 与 `confirmed` SHALL 被删除。

课时高亮区块的可见性判定 SHALL 直接引用 `order.status`：`in_progress` 时展示高亮课时（`highlighted_lesson_id`）或最近课时，`pending_start` 时展示课时展开开关。原基于 `displayStatus(order)` 的三处判定 SHALL 随该派生函数一并移除。

课程订单的操作按钮判定（"查看课程"）SHALL 覆盖 `in_progress`、`pending_start`、`pending_confirm` 三种状态且 `payment_status !== 'pending'`，原判定中对旧词表 `confirmed` 与 `in_progress` 的重复比较 SHALL 收敛为对新词表的一次判定。

`time_slots` 的**展示文案**属 br-app 自身职责，SHALL 保持现有实现（1-based 的 `COURSE_WEEKDAY_NAMES` 查表、口语化输出如「每周三 14:00上课」、「工作日 14:00上课」、旧版纯文本原样返回），SHALL NOT 为与 br-admin 统一文案而改变输出；仅 JSON **数据契约**（`weekday` 取值 1-7、`time_slot` 为 `HH:MM-HH:MM`）与后端统一。

#### Scenario: Display course booking in order list
- **GIVEN** 用户有课程预约订单
- **WHEN** 用户进入订单列表页
- **THEN** 课程预约订单卡片显示课程名称（替代门店名）
- **AND** 显示课时信息（如"第1讲 · 共3课时"替代座位信息）
- **AND** 显示上课时间和价格
- **AND** 状态标签与自习室预约共用同一映射表（待支付/待确认/待开始/进行中/已完成/已取消）

#### Scenario: Course booking order actions
> 标题沿用主 spec 原名（MODIFIED 整块替换语义要求）。主 spec 该 Scenario 的“`pending` 状态”指**待支付**（`payment_status='pending'`），与订单状态重命名无关；重构后该判定 SHALL 明确依据 `payment_status` 而非 `status`。
- **GIVEN** 课程预约订单 `status='pending_start'` 且 `payment_status='pending'`（待支付）
- **WHEN** 订单卡片渲染操作按钮
- **THEN** 显示"去支付"和"取消"按钮，行为与自习室预约一致
- **AND** 该判定 SHALL 依据 `payment_status` 而非 `status`

#### Scenario: Course booking order actions for pending-confirm booking
- **GIVEN** 课程预约订单 `status='pending_confirm'`（1V1 定制待管理员确认）且已支付
- **WHEN** 订单卡片渲染操作按钮
- **THEN** 显示"查看课程"与"取消"按钮
- **AND** SHALL NOT 显示"去支付"按钮

#### Scenario: Course booking order actions for in-progress booking
- **GIVEN** 课程预约订单 `status='in_progress'` 且已支付
- **WHEN** 订单卡片渲染操作按钮
- **THEN** 显示"查看课程"按钮
- **AND** SHALL NOT 显示"去支付"按钮

#### Scenario: Lesson highlight block visibility uses status directly
- **GIVEN** 课程预约订单 `status='in_progress'`
- **WHEN** 订单卡片渲染课时区块
- **THEN** 存在 `highlighted_lesson_id` 时展示高亮课时，否则展示最近课时
- **AND** 判定 SHALL 直接引用 `order.status`，SHALL NOT 经过 `displayStatus()` 派生

#### Scenario: Lesson expand toggle for pending-start booking
- **GIVEN** 课程预约订单 `status='pending_start'`
- **WHEN** 订单卡片渲染课时区块
- **THEN** 展示课时展开开关

#### Scenario: Course schedule text formatting is unchanged
- **WHEN** 课程订单渲染上课时间文案
- **THEN** br-app SHALL 保持其现有输出口径（如「每周三 14:00上课」、「工作日 14:00上课」、旧版纯文本原样返回）
- **AND** SHALL NOT 改为 br-admin 的「周三 10:00-12:00、周六 12:00-14:00」格式

#### Scenario: Mixed order list
- **GIVEN** 用户同时有自习室预约和课程预约订单
- **WHEN** 用户查看订单列表
- **THEN** 两种订单按创建时间倒序混合展示
- **AND** 各自显示差异化的信息内容
- **AND** 状态标签来自同一映射表

### Requirement: Points deduction selection
课程订单确认页 SHALL 在优惠券行下方展示积分行，包含积分图标、文字"积分"与右侧状态文本：加载中、可用积分数、已选积分抵扣金额（红色，如"-¥2.00"）或加载失败。点击积分行 SHALL 弹出积分选择弹窗；弹窗 SHALL 包含"不使用积分"选项与按 100 积分抵 1 元生成的抵扣选项，选项上限 SHALL 为 `min(用户可用积分取整百, 券后应付金额对应积分)`，仅按 100 的整数倍展示。价格摘要 SHALL 新增"积分抵扣"行；选择积分后 SHALL 同步更新实付金额与底部合计。

提交订单时，若已选择积分，请求体 MUST 携带 `points_used`。切换课时、全套课时或优惠券导致券后应付金额变化时，已选积分 SHALL 自动收缩到新的上限；上限为 0 时 SHALL 清除已选积分。钱包支付余额校验 SHALL 使用积分抵扣后的实付金额。

#### Scenario: Display points row
- **GIVEN** 用户进入课程订单确认页且积分加载完成
- **WHEN** 页面渲染
- **THEN** 优惠券行下方显示积分行，右侧显示"可用 X 积分"

#### Scenario: Open points selection sheet
- **GIVEN** 用户有 250 可用积分，且券后应付金额为 12.00 元
- **WHEN** 用户点击积分行
- **THEN** 弹出积分选择弹窗
- **AND** 包含"不使用积分"选项
- **AND** 抵扣选项为"100 积分抵 ¥1.00"与"200 积分抵 ¥2.00"两档（上限 200 积分）

#### Scenario: Select points updates price
- **GIVEN** 积分选择弹窗已打开
- **WHEN** 用户选择"200 积分抵 ¥2.00"
- **THEN** 弹窗关闭，积分行显示"-¥2.00"
- **AND** 价格摘要"积分抵扣"行显示 -¥2.00
- **AND** 实付金额与底部合计减少 2.00 元

#### Scenario: Submit course booking with points
- **GIVEN** 用户已选择 200 积分抵扣
- **WHEN** 用户点击"立即支付"
- **THEN** 创建课程预约请求体包含 `points_used=200`

#### Scenario: Points options shrink when lesson selection changes
- **GIVEN** 用户已选择 400 积分抵扣，随后减少所选课时使券后应付金额降为 2.00 元
- **WHEN** 价格重新计算
- **THEN** 已选积分自动收缩为 200 积分，抵扣金额为 ¥2.00

#### Scenario: No usable points
- **GIVEN** 用户可用积分不足 100，或券后应付金额为 0
- **WHEN** 用户点击积分行
- **THEN** 显示提示"暂无可用积分"
- **AND** 不弹出选择弹窗

### Requirement: Course confirm order page
确认订单页 SHALL 接收课程、预约类型、课时以及必要的时间信息（固定班课课表、1V1 的上课日期与时段），并只读展示课程信息、预约类型、课时明细与上课时间。页面 SHALL 提供优惠券、积分、支付方式、金额汇总与「立即支付」，提交时按预约类型创建对应课程订单。

#### Scenario: Display fixed course confirm page
- **GIVEN** 用户从固定班课选课进入确认订单页
- **WHEN** 页面加载完成
- **THEN** 展示课程、固定班课类型、已选课时与固定课表
- **AND** 课程、类型、课时与上课时间不允许修改

#### Scenario: Display custom course confirm page
- **GIVEN** 用户从 1V1 私人定制选课进入确认订单页
- **WHEN** 页面加载完成
- **THEN** 展示课程、1V1 私人定制类型、已选课时与所选上课日期和时段
- **AND** 课程、类型、课时与上课时间不允许修改

#### Scenario: Display video course confirm page
- **GIVEN** 用户从线上视频选课进入确认订单页
- **WHEN** 页面加载完成
- **THEN** 展示课程、线上视频类型与已选课时及各自课时费用
- **AND** 页面不展示上课时间

#### Scenario: Apply coupon and points on confirm page
- **GIVEN** 用户在确认订单页
- **WHEN** 用户选择优惠券和积分
- **THEN** 金额汇总按对应预约类型的计价规则更新
- **AND** 优惠券抵扣、积分抵扣与实付金额同步展示

#### Scenario: Pay order from confirm page
- **GIVEN** 用户在确认订单页
- **WHEN** 用户点击「立即支付」并完成支付
- **THEN** 按预约类型创建课程订单
- **AND** 显示支付成功提示并可进入订单列表

### Requirement: Online video order display in order list
订单列表中的已完成线上视频课程订单 SHALL 将结课文案替换为订购文案：「于 YYYY-MM-DD 结课」显示为「于 YYYY-MM-DD 订购」；操作按钮中的「再来一单」SHALL 替换为「查看视频」，点击跳转课程视频页。其他类型课程订单展示保持不变。

#### Scenario: Video order shows order date
- **GIVEN** 订单列表中有一笔已完成的线上视频课程订单
- **WHEN** 订单卡片渲染
- **THEN** 日期行显示「于 YYYY-MM-DD 订购」
- **AND** 显示订单课时数量与实付金额

#### Scenario: Video order shows view video action
- **GIVEN** 订单列表中有一笔已完成的线上视频课程订单
- **WHEN** 订单卡片渲染操作按钮
- **THEN** 显示「查看视频」按钮
- **AND** 不显示「再来一单」

#### Scenario: View video navigates with booking id
- **GIVEN** 已完成线上视频订单卡片展示「查看视频」
- **WHEN** 用户点击「查看视频」
- **THEN** 跳转课程视频页并携带该订单 `booking_id`

#### Scenario: Non-video course order unchanged
- **GIVEN** 订单列表中有一笔已完成的固定班课或 1V1 课程订单
- **WHEN** 订单卡片渲染
- **THEN** 日期行仍显示「于 YYYY-MM-DD 结课」
- **AND** 操作按钮仍为「再来一单」

