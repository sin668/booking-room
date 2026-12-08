## MODIFIED Requirements

### Requirement: Booking type selection
页面 SHALL 提供预约类型选择：固定班课、1V1 私人定制（课程配置了定制价时）和线上视频（课程至少有一节已配置视频的课时时）。以卡片形式展示，选中态显示蓝色边框和勾选图标。UI 参照原型图 Booking Type Selection 区域，线上视频卡片沿用同一视觉规范。

#### Scenario: Default booking type is fixed
- **WHEN** 页面加载完成
- **THEN** "固定班课"卡片显示选中态（蓝色边框 + 勾选图标）
- **AND** 显示固定班课时间表（如"每周二 14:00-16:00"）和单价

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

### Requirement: Price summary and checkout
预约课程页在固定班课、1V1 私人定制、线上视频三种类型下 SHALL 仅用于选课，MUST NOT 展示优惠券、积分、支付方式、价格摘要和实付金额。底部固定操作栏 SHALL 仅显示「确认选课」按钮，点击后跳转确认订单页；价格明细、优惠与支付操作统一在确认订单页完成。UI 参照原型图 Price Summary 和 Bottom Action 区域。

#### Scenario: Booking page shows confirm button
- **GIVEN** 用户进入预约课程页
- **WHEN** 页面渲染底部操作栏
- **THEN** 主按钮显示「确认选课」
- **AND** 不展示优惠券、积分、支付方式、价格摘要与底部合计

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
- **THEN** 主按钮显示「确认选课」
- **AND** 不展示价格摘要、优惠券、积分与支付方式区域

## ADDED Requirements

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
