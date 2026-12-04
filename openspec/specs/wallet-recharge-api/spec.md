## Purpose
Define wallet recharge, balance, promo-code, transaction model, and authenticated wallet transaction query API behavior.
## Requirements
### Requirement: Create recharge order API
系统 SHALL 提供 `POST /api/wallet/recharge` 端点，接收金额、支付方式、优惠码（可选），创建充值订单并返回订单信息。

#### Scenario: Create order with preset amount
- **WHEN** 已认证用户发送 `POST /api/wallet/recharge`，body 为 `{"amount": 100, "payment_method": "wechat"}`
- **THEN** 返回 201，包含 `{"order_id": "uuid", "amount": 100, "status": "pending", "balance_after": null}`

#### Scenario: Create order with promo code
- **WHEN** 用户发送充值请求携带有效 `promo_code`
- **THEN** 返回 201，`bonus_amount` 字段反映优惠金额（如充100送30则 bonus_amount=30）

#### Scenario: Create order with invalid promo code
- **WHEN** 用户发送充值请求携带无效 `promo_code`
- **THEN** 返回 422，错误信息为"优惠码无效或已使用"

#### Scenario: Unauthenticated request
- **WHEN** 未携带有效 token 的请求访问该端点
- **THEN** 返回 401

### Requirement: Confirm payment API
系统 SHALL 提供 `POST /api/wallet/recharge/{order_id}/confirm` 端点，模拟支付确认，更新余额。

#### Scenario: Confirm payment successfully
- **WHEN** 用户发送确认支付请求，订单状态为 pending
- **THEN** 返回 200，`users.balance` 原子增加订单金额+优惠金额，订单状态变为 completed，创建 wallet_transaction 记录

#### Scenario: Confirm already completed order
- **WHEN** 用户对已完成的订单发送确认请求
- **THEN** 返回 409，错误信息为"订单已处理"

### Requirement: Query balance API
系统 SHALL 提供 `GET /api/wallet/balance` 端点，返回当前用户余额和累计充值信息。

#### Scenario: Query existing balance
- **WHEN** 已认证用户请求 `GET /api/wallet/balance`
- **THEN** 返回 200，包含 `{"balance": "256.00", "total_recharged": "1200.00"}`

### Requirement: Redeem promo code API
系统 SHALL 提供 `POST /api/wallet/promo-code` 端点，校验并兑换优惠码。

#### Scenario: Redeem valid promo code
- **WHEN** 用户发送 `POST /api/wallet/promo-code`，body 为 `{"code": "SAVE30"}`
- **THEN** 返回 200，包含优惠码信息 `{"code": "SAVE30", "description": "充值100送30", "bonus_amount": 30}`

#### Scenario: Redeem expired or used promo code
- **WHEN** 用户发送已使用或已过期的优惠码
- **THEN** 返回 422

### Requirement: Wallet data model
系统 SHALL 在 `users` 表新增 `balance` 字段，新建 `wallet_transactions` 表记录交易流水。

#### Scenario: Balance atomic update
- **WHEN** 支付确认时更新余额
- **THEN** 使用 SQL 原子操作 `UPDATE users SET balance = balance + :amount`，避免并发问题

#### Scenario: Transaction record creation
- **WHEN** 充值完成
- **THEN** `wallet_transactions` 表新增一条记录，包含 user_id、type(recharge)、amount、bonus_amount、balance_after、promo_code_id、created_at

### Requirement: Query wallet transactions API
系统 SHALL 提供 `GET /api/v1/wallet/transactions` 端点，返回当前认证用户的钱包流水分页列表，并且 MUST 在后端按当前用户身份过滤数据。

#### Scenario: Query first page of all transactions
- **GIVEN** 已认证用户存在钱包流水
- **WHEN** 用户请求 `GET /api/v1/wallet/transactions?page=1&page_size=20&type=all`
- **THEN** 返回 200
- **AND** 响应包含 `items`、`total`、`page`、`page_size` 和 `has_more`
- **AND** `items` 中每条记录只属于当前认证用户

#### Scenario: Query recharge transactions
- **GIVEN** 已认证用户同时存在充值流水和其他类型流水
- **WHEN** 用户请求 `GET /api/v1/wallet/transactions?type=recharge`
- **THEN** 返回 200
- **AND** `items` 中所有记录的 `type` 均为 `recharge`

#### Scenario: Query transactions with invalid type
- **GIVEN** 用户已认证
- **WHEN** 用户请求 `GET /api/v1/wallet/transactions?type=unknown`
- **THEN** 返回 422
- **AND** 错误信息说明流水类型不受支持

#### Scenario: Unauthenticated transaction query
- **GIVEN** 请求未携带有效 token
- **WHEN** 请求访问 `GET /api/v1/wallet/transactions`
- **THEN** 返回 401

### Requirement: Wallet transaction response fields
流水查询 API SHALL 为每条流水返回稳定展示字段，至少包含 `id`、`type`、`title`、`amount`、`bonus_amount`、`direction`、`status`、`payment_method`、`balance_after`、`created_at`、`completed_at` 和 `order_id`。当流水来自预约取消退款时，响应 SHALL 返回 `type='booking_refund'`、标题“取消退款”和关联预约标识，以便前端在钱包流水中展示。

#### Scenario: Completed recharge response mapping
- **GIVEN** 当前用户存在一条已完成充值流水
- **WHEN** 用户请求钱包流水列表
- **THEN** 该流水的 `title` 为“充值到账”
- **AND** `direction` 为 `income`
- **AND** `amount`、`bonus_amount` 和 `balance_after` 以十进制金额字符串返回
- **AND** `completed_at` 使用支付完成时间或等价完成时间

#### Scenario: Pending recharge response mapping
- **GIVEN** 当前用户存在一条待支付充值流水
- **WHEN** 用户请求钱包流水列表
- **THEN** 该流水的 `title` 为“充值待支付”
- **AND** `status` 为 `pending`
- **AND** `balance_after` 可以为 null

#### Scenario: Failed recharge response mapping
- **GIVEN** 当前用户存在一条失败充值流水
- **WHEN** 用户请求钱包流水列表
- **THEN** 该流水的 `title` 为“充值失败”
- **AND** `status` 为 `failed`
- **AND** `direction` 为 `income`

#### Scenario: Booking cancellation refund response mapping
- **GIVEN** 当前用户存在一条预约取消退款流水
- **WHEN** 用户请求钱包流水列表
- **THEN** 该流水的 `type` 为 `booking_refund`
- **AND** 该流水的 `title` 为“取消退款”
- **AND** `direction` 为 `income`
- **AND** `status` 为 `completed`
- **AND** `amount` 等于实际退回钱包金额
- **AND** 响应包含可追踪到预约单的 `order_id` 或等价关联字段

### Requirement: Wallet transaction type supports booking_refund
钱包流水查询 API SHALL 支持 `booking_refund` 预约取消退款流水。若接口支持按 `type` 过滤，系统 MUST 支持 `type=booking_refund` 查询该退款类型，且 `type=all` 时 MUST 返回该类流水。

#### Scenario: Query all includes booking refund
- **GIVEN** 当前用户存在预约取消退款流水
- **WHEN** 用户请求 `GET /api/v1/wallet/transactions?type=all`
- **THEN** 响应 `items` 包含该退款流水

#### Scenario: Query booking_refund type
- **GIVEN** 当前用户存在预约取消退款流水和充值流水
- **WHEN** 用户请求 `GET /api/v1/wallet/transactions?type=booking_refund`
- **THEN** 响应仅包含预约取消退款流水
- **AND** 每条流水的 `type` 均为 `booking_refund`
- **AND** 每条流水只属于当前认证用户

### Requirement: Wallet transactions pagination constraints
流水查询 API SHALL 对分页参数进行约束，`page` 最小为 1，`page_size` 最小为 1 且最大为 50，默认 `page=1`、`page_size=20`。

#### Scenario: Default pagination
- **GIVEN** 用户已认证
- **WHEN** 用户请求 `GET /api/v1/wallet/transactions` 且未传分页参数
- **THEN** 系统按 `page=1` 和 `page_size=20` 返回结果

#### Scenario: Reserved transaction type returns empty page
- **GIVEN** 用户已认证且暂无消费流水
- **WHEN** 用户请求 `GET /api/v1/wallet/transactions?type=consume`
- **THEN** 返回 200
- **AND** `items` 为空数组
- **AND** `total` 为 0

#### Scenario: Page size exceeds limit
- **GIVEN** 用户已认证
- **WHEN** 用户请求 `GET /api/v1/wallet/transactions?page_size=100`
- **THEN** 返回 422
- **AND** 错误信息说明 `page_size` 超出允许范围

### Requirement: Wallet transaction ordering
流水查询 API SHALL 按交易创建时间倒序返回记录；当创建时间相同时，SHALL 使用记录 ID 或稳定字段保证排序结果确定。

#### Scenario: Newest transaction first
- **GIVEN** 当前用户存在多条不同创建时间的钱包流水
- **WHEN** 用户请求第一页流水
- **THEN** 最新创建的流水排在更早创建的流水之前

### Requirement: 充值档位自动赠送
系统 SHALL 在创建充值订单时按金额档位计算赠送金额：充值金额 ≥500 时赠送 30 元；≥200 且 <500 时赠送 10 元；其余金额赠送 0 元。赠送金额 MUST 记录在订单 `bonus_amount`，支付成功后与本金一并计入钱包余额。若同时使用优惠码，订单赠送金额 SHALL 取档位赠送与优惠码赠送的较大值，不重复叠加。

#### Scenario: 200 元档位赠送
- **GIVEN** 用户创建 200 元充值订单且未使用优惠码
- **WHEN** 订单创建成功
- **THEN** 订单 `bonus_amount` 为 10 元
- **AND** 支付成功后钱包实际增加 210 元

#### Scenario: 500 元档位赠送
- **GIVEN** 用户创建 500 元充值订单且未使用优惠码
- **WHEN** 订单创建成功
- **THEN** 订单 `bonus_amount` 为 30 元
- **AND** 支付成功后钱包实际增加 530 元

#### Scenario: 低于 200 元不赠送
- **GIVEN** 用户创建 100 元充值订单且未使用优惠码
- **WHEN** 订单创建成功
- **THEN** 订单 `bonus_amount` 为 0 元
- **AND** 支付成功后钱包实际增加 100 元

#### Scenario: 优惠码与档位取较大值
- **GIVEN** 用户创建 200 元充值订单并携带赠送 5 元的有效优惠码
- **WHEN** 订单创建成功
- **THEN** 订单 `bonus_amount` 为 10 元（档位赠送与优惠码赠送取较大值）

