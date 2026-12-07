## 实现说明

### 数据模型

- `bookings` 新增两列（Alembic 迁移，`down_revision = "u6v1w3x4y5z6"`）：
  - `points_used`：Integer，非空，默认 0，已用积分数。
  - `points_discount`：Numeric(10,2)，非空，默认 0，积分抵扣金额（元）。
- 积分余额复用 `user_checkin_stats.points`（签到积分），不新增表。

### 后端

- 新增 `app/services/points_service.py`：
  - `validate_points_usage(db, user_id, points_used, payable)`：校验 100 的整数倍、积分充足、抵扣金额不超过券后应付；通过后对 `user_checkin_stats` 行加锁并扣减，返回抵扣金额。
  - `restore_points_for_booking(db, booking)`：`points_used > 0` 时将积分退回用户（行锁；缺记录时补建）。
  - 错误统一抛 `PointsError`，由两个创建路由映射为 HTTP 400（与既有错误同为异常路径，`get_db` 依赖会回滚事务）。
- `booking_service.create_booking`：先算券后应付金额，再调用积分校验/扣减，`total_price = 券后应付 - 积分抵扣`，订单写入 `points_used`/`points_discount`；余额校验使用抵扣后金额。
- `course_booking_service.create_course_booking`：同样在优惠券逻辑之后接入积分。
- 退还接入点与既有 `coupon_service.restore_user_coupon_for_booking` 调用并列（共 6 处）：座位用户取消（待支付/已支付）、管理端取消、课程取消（待支付/已支付）、支付超时与失败清理。
- Schema：`BookingCreate`、`CourseBookingCreate` 增加 `points_used: int = 0`；`BookingResponse`、`CourseBookingResponse` 增加 `points_used`、`points_discount`；`_build_booking_response` 填充。

### 前端（br-app）

- 积分余额通过现有 `GET /api/v1/checkin/summary?month=YYYY-MM` 获取（`points` 字段），不新增接口。
- 座位确认页与课程确认页在优惠券卡片下方新增积分行，复用优惠券行的布局与弹窗样式类，新增积分图标样式。
- 计算口径：`券后应付 = 原价 - 套餐优惠 - 优惠券抵扣`；`最大可用积分 = min(floor(可用积分/100), floor(券后应付)) * 100`；`实付 = 券后应付 - 已选积分/100`。
- 积分选择弹窗列出「不使用积分」与 100 的整数倍档位；监听最大可用积分变化，已选值超出时下发收缩、上限为 0 时清除。
- 提交订单携带 `points_used`；余额不足校验与底部合计使用积分抵扣后的实付金额。

### 测试

- 后端新增/扩展集成测试：积分抵扣成功、非 100 倍数、积分不足、超出应付、取消退还、支付失败清理退还；座位与课程各覆盖。
- 前端以 `npm run build:mp-weixin`（br-app）验证编译通过。

### 回滚

见 proposal「回滚方案」：先回退前端，再回退后端逻辑与迁移；回滚前统计 `points_used > 0` 的订单，人工补还积分。
