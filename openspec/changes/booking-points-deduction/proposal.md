## Why

用户通过每日签到获得的积分目前只能在个人中心查看，没有任何消费出口。座位与课程订单确认页只有优惠券一种抵扣方式；本次变更为用户提供「积分抵扣」能力：100 积分抵 1 元，只能按 100 的整数倍使用，让签到积分形成价值闭环。

## What Changes

- br-server：`bookings` 表新增 `points_used`（使用积分数，整数）与 `points_discount`（积分抵扣金额，元）字段，并新增 Alembic 迁移。
- br-server：座位订单创建接口 `POST /api/v1/bookings/` 与课程订单创建接口 `POST /api/v1/course-bookings` 的请求体新增可选字段 `points_used`。后端 MUST 校验：为 100 的整数倍、用户签到积分充足、抵扣金额不超过券后应付金额；创建订单时原子扣减积分并写入订单。
- br-server：订单响应新增 `points_used`、`points_discount` 字段；用户取消、管理端取消、未支付超时与支付失败清理订单时 MUST 全额退还已用积分（与优惠券恢复同一时机）。
- br-app：座位订单确认页（`pages/booking/confirm.vue`）与课程订单确认页（`pages/training/course-booking.vue`）在优惠券行下方新增积分行；点击弹出选择弹窗（不使用积分 / 100 积分抵 1 元 / 200 积分抵 2 元 …，按用户可用积分与券后应付金额取上限）；费用明细新增「积分抵扣」行，合计金额同步更新；提交订单时携带 `points_used`。

## Capabilities

### New Capabilities

无（全部为现有能力的增量需求）。

### Modified Capabilities

- `study-room-booking-api`: 座位订单创建支持 `points_used` 校验与扣减，订单表与响应新增积分字段，取消/清理订单时退还积分。
- `study-room-booking-ui`: 座位订单确认页新增积分抵扣行与积分选择弹窗。
- `course-booking-api`: 课程订单创建支持 `points_used` 校验与扣减，取消/清理订单时退还积分。
- `course-booking-ui`: 课程订单确认页新增积分抵扣行与积分选择弹窗。

## Impact

- **影响模块**：br-server（models / schemas / services / api routes / alembic / tests）、br-app（两个订单确认页及其 API 调用）。
- **数据库**：`bookings` 表新增 `points_used`、`points_discount` 两列，均有默认值（0），不破坏存量数据；积分余额复用现有 `user_checkin_stats.points`，无表结构变更。
- **接口**：两个创建订单接口请求体新增可选字段（向后兼容）；订单响应新增字段（向后兼容）。
- **回滚方案**：
  1. br-app 移除积分行、积分弹窗与提交字段，恢复原价格明细展示。
  2. br-server 移除创建/取消中的积分逻辑与响应字段，执行迁移 `downgrade` 删除 `points_used`、`points_discount` 两列。
  3. 回滚前须统计 `points_used > 0` 的存量订单；回滚后这些订单的积分不再自动退还，需人工核对补还。
