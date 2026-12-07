## ADDED Requirements

### Requirement: Seat booking points deduction
系统 SHALL 支持座位订单使用签到积分抵扣。创建订单请求体可选 `points_used`（整数，默认 0），其值 MUST 为 100 的整数倍（100 积分 = ¥1.00）。后端 MUST 校验用户 `user_checkin_stats.points` 充足，且积分抵扣金额不超过优惠券抵扣后的应付金额；校验通过后 SHALL 在创建订单的同一事务内原子扣减用户积分，并将 `points_used` 与 `points_discount`（= `points_used` / 100，单位元）写入订单。`total_price` SHALL 等于券后应付金额减去积分抵扣金额。

积分校验失败时系统 SHALL 返回 HTTP 400，且 SHALL NOT 创建订单、SHALL NOT 扣减积分、SHALL NOT 使用优惠券。

订单取消（用户取消、管理端取消）或未支付订单被支付超时/失败清理时，系统 SHALL 将订单已用积分全额退还给用户，与优惠券恢复同一时机。

订单列表/详情响应 SHALL 新增 `points_used`（整数）与 `points_discount`（数字，单位元）字段。

#### Scenario: Create booking with points
- **GIVEN** 用户有 2000 可用积分，且订单优惠券抵扣后应付金额为 42.00 元
- **WHEN** 用户发送 `POST /api/v1/bookings/`，请求体包含 `points_used=2000`
- **THEN** 返回 HTTP 201
- **AND** 订单 `points_used=2000`、`points_discount=20.00`、`total_price=22.00`
- **AND** 用户积分余额减少 2000
- **AND** 响应包含 `points_used` 与 `points_discount` 字段

#### Scenario: Points must be a multiple of 100
- **GIVEN** 用户有 500 可用积分
- **WHEN** 用户发送创建请求且 `points_used=150`
- **THEN** 返回 HTTP 400，错误信息为"积分数必须为100的倍数"
- **AND** 不创建订单，用户积分余额不变

#### Scenario: Insufficient points
- **GIVEN** 用户只有 100 可用积分
- **WHEN** 用户发送创建请求且 `points_used=200`
- **THEN** 返回 HTTP 400，错误信息为"积分不足"
- **AND** 不创建订单，用户积分余额不变

#### Scenario: Points discount exceeds payable amount
- **GIVEN** 订单优惠券抵扣后应付金额为 10.00 元
- **WHEN** 用户发送创建请求且 `points_used=1100`（抵扣 11.00 元）
- **THEN** 返回 HTTP 400，错误信息为"积分抵扣金额不能超过应付金额"
- **AND** 不创建订单，用户积分余额不变

#### Scenario: Booking without points keeps price unchanged
- **GIVEN** 用户未提交 `points_used`
- **WHEN** 用户创建座位订单
- **THEN** 订单 `points_used=0`、`points_discount=0.00`
- **AND** `total_price` 等于券后应付金额

#### Scenario: Cancel booking restores points
- **GIVEN** 一笔使用 2000 积分抵扣的已支付座位订单尚未开始
- **WHEN** 用户取消该订单
- **THEN** 订单状态变为 `cancelled`
- **AND** 用户积分余额增加 2000

#### Scenario: Admin cancel restores points
- **GIVEN** 一笔使用积分抵扣的待开始或待确认订单
- **WHEN** 管理员取消该订单
- **THEN** 订单状态变为 `cancelled`
- **AND** 用户积分余额增加该订单已用积分数

#### Scenario: Unpaid booking cleanup restores points
- **GIVEN** 一笔使用积分、微信支付待支付的座位订单
- **WHEN** 支付超时或支付失败导致订单被清理取消
- **THEN** 订单状态变为 `cancelled`
- **AND** 用户积分余额增加该订单已用积分数
