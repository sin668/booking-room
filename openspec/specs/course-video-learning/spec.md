# course-video-learning Specification

## Purpose
提供 C 端课程「线上视频」学习形态：学员按课时费用购买带有视频的课时，在确认订单页完成优惠与支付，并在购买成功后按课时观看视频。
## Requirements
### Requirement: Course list visibility with online video courses
C 端课程列表、热门课程、培训室课程区和相关课程 SHALL 展示存在进行中固定班课排课或至少一节课时已配置视频的课程。仅有线上视频、没有固定班课排课的课程 MUST 仍然展示，并使用「线上视频」替代单价展示；预约课程页对这类课程 MUST 只允许选择「线上视频」类型。

#### Scenario: Video-only course is visible in course list
- **GIVEN** 课程没有进行中的固定班课排课，但至少一节课时已配置视频
- **WHEN** 用户浏览培训课程列表或培训室课程区
- **THEN** 该课程正常展示
- **AND** 价格位置展示「线上视频」

#### Scenario: Video-only course booking type
- **GIVEN** 用户进入上述课程的预约课程页
- **WHEN** 页面加载完成
- **THEN** 只展示并默认选中「线上视频」类型
- **AND** 不展示「固定班课」与「1V1私人定制」

### Requirement: Online video booking type visibility
预约课程页 SHALL 在课程至少有一个课时配置了视频时展示「线上视频」预约类型卡片；当课程所有课时都未配置视频时，该类型 MUST NOT 出现。

#### Scenario: Course has video lessons
- **GIVEN** 课程下存在至少一节已配置视频的课时
- **WHEN** 用户进入预约课程页
- **THEN** 预约类型区域展示「线上视频」卡片
- **AND** 卡片可被选择

#### Scenario: Course has no video lessons
- **GIVEN** 课程下所有课时都未配置视频
- **WHEN** 用户进入预约课程页
- **THEN** 预约类型区域只展示固定班课和 1V1 私人定制
- **AND** 不展示「线上视频」卡片

### Requirement: Online video lesson selection rules
用户选择「线上视频」类型后，页面 SHALL 隐藏上课时间区域，MUST NOT 展示全套课时优惠条；课时列表 SHALL 展示每节课时自己的课时费用。未配置视频的课时 MUST 置灰且不可选择。

#### Scenario: Select video type hides schedule
- **GIVEN** 用户在预约课程页
- **WHEN** 用户选择「线上视频」类型
- **THEN** 页面不显示上课时间区域
- **AND** 页面不显示全套课时优惠条
- **AND** 课时列表显示每节课时的课时费用

#### Scenario: Lessons without video are disabled
- **GIVEN** 用户已选择「线上视频」类型
- **AND** 某节课时未配置视频
- **WHEN** 用户点击该课时
- **THEN** 该课时保持置灰不可选
- **AND** 已选课时数量不变化

#### Scenario: Select video lesson updates total
- **GIVEN** 用户已选择「线上视频」类型
- **WHEN** 用户选择一节费用为 ¥59.90 的视频课时
- **THEN** 该课时显示选中态
- **AND** 底部合计金额增加 ¥59.90

### Requirement: Online video order creation and status
确认订单页提交支付时 SHALL 创建线上视频课程订单。订单支付成功后 SHALL 为「已完成」状态；订单 MUST NOT 生成排课记录，MUST NOT 关联上课时间。

#### Scenario: Create video order with balance
- **GIVEN** 用户在确认订单页选择账户余额且余额充足
- **WHEN** 用户点击「立即支付」
- **THEN** 系统创建线上视频课程订单
- **AND** 订单状态为「已完成」
- **AND** 不生成排课记录

#### Scenario: Create video order with WeChat payment
- **GIVEN** 用户在确认订单页选择微信支付
- **WHEN** 用户完成微信支付
- **THEN** 系统创建线上视频课程订单
- **AND** 支付成功后订单状态为「已完成」

### Requirement: Course video learning page
已完成线上视频订单 SHALL 提供「查看视频」入口，点击后进入课程视频页。课程视频页 SHALL 在课程名称左侧展示课程封面，并展示该订单已购买的课时，点击课时 SHALL 播放该课时的视频。

#### Scenario: Open course video page
- **GIVEN** 用户有一笔已完成的线上视频订单
- **WHEN** 用户点击订单卡片上的「查看视频」
- **THEN** 跳转到课程视频页
- **AND** 页面展示该订单已购买的课时列表
- **AND** 课程名称左侧展示课程封面

### Requirement: Purchased course video list in profile
「我的」页 SHALL 在学习记录下方展示「课程视频」入口，右侧显示已购课程视频数量（N个课程视频）。点击入口 SHALL 进入已购线上视频课程列表页，列表按订单展示课程封面、名称与课时视频数量；点击课程 SHALL 进入对应订单的课程视频页。

#### Scenario: Profile shows course video entry
- **GIVEN** 用户已登录
- **WHEN** 用户打开「我的」页
- **THEN** 学习记录下方展示「课程视频」入口
- **AND** 右侧显示「N个课程视频」

#### Scenario: Open purchased course video list
- **GIVEN** 用户存在已支付的线上视频订单
- **WHEN** 用户点击「课程视频」入口
- **THEN** 进入已购课程视频列表页
- **AND** 列表只展示本人已支付的线上视频订单
- **AND** 点击课程进入对应订单的课程视频页

#### Scenario: Completed video order provides review entry
- **GIVEN** 用户有一笔已完成的线上视频订单
- **WHEN** 用户在订单「已完成」列表查看该订单
- **THEN** 订单操作区在「查看视频」左侧提供「去评价」按钮

#### Scenario: Play purchased lesson video
- **GIVEN** 用户进入某笔线上视频订单的课程视频页
- **WHEN** 用户点击其中一节课时
- **THEN** 页面播放该课时对应的视频

#### Scenario: Non-owner cannot access videos
- **GIVEN** 用户请求不属于自己的订单视频
- **WHEN** 系统处理该请求
- **THEN** 返回未找到或无权访问
- **AND** 不返回课时视频地址

