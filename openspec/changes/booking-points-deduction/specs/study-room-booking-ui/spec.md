## ADDED Requirements

### Requirement: Points deduction row
座位订单确认页 SHALL 在优惠券行下方展示积分行，包含积分图标、文字"积分"与右侧状态文本：加载中、可用积分数、已选积分抵扣金额（红色，如"-¥2.00"）或加载失败。点击积分行 SHALL 弹出积分选择弹窗；弹窗 SHALL 包含"不使用积分"选项与按 100 积分抵 1 元生成的抵扣选项，选项上限 SHALL 为 `min(用户可用积分取整百, 券后应付金额对应积分)`，仅按 100 的整数倍展示。费用明细 SHALL 新增"积分抵扣"行；选择积分后 SHALL 同步更新实付金额与底部合计。

提交订单时，若已选择积分，请求体 MUST 携带 `points_used`。优惠券、课时或套餐金额变化导致可用上限下降时，已选积分 SHALL 自动收缩到新的上限；上限为 0 时 SHALL 清除已选积分。钱包支付余额校验 SHALL 使用积分抵扣后的实付金额。已存在待支付订单的确认页（`booking_id` 模式）SHALL NOT 允许修改积分，右侧显示"不可更改"。

#### Scenario: Display points row
- **GIVEN** 用户进入座位订单确认页且积分加载完成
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
- **AND** 费用明细"积分抵扣"行显示 -¥2.00
- **AND** 实付金额与底部合计减少 2.00 元

#### Scenario: Submit booking with points
- **GIVEN** 用户已选择 200 积分抵扣
- **WHEN** 用户点击"立即支付"
- **THEN** 创建订单请求体包含 `points_used=200`

#### Scenario: Points options shrink when payable decreases
- **GIVEN** 用户已选择 400 积分抵扣，随后更换优惠券使券后应付金额降为 2.00 元
- **WHEN** 价格重新计算
- **THEN** 已选积分自动收缩为 200 积分，抵扣金额为 ¥2.00

#### Scenario: No usable points
- **GIVEN** 用户可用积分不足 100，或券后应付金额为 0
- **WHEN** 用户点击积分行
- **THEN** 显示提示"暂无可用积分"
- **AND** 不弹出选择弹窗

#### Scenario: Existing pending booking cannot change points
- **GIVEN** 用户进入待支付订单的确认页（`booking_id` 模式）
- **WHEN** 页面渲染
- **THEN** 积分行右侧显示"不可更改"
- **AND** 点击积分行不弹出选择弹窗
