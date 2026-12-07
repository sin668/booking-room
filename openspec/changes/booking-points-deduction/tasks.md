# 任务清单

## 1. 后端数据模型与迁移

- [x] 1.1 Booking 模型新增 `points_used`、`points_discount` 字段，并新增 Alembic 迁移（`down_revision = "u6v1w3x4y5z6"`）

## 2. 后端积分服务与订单接入

- [x] 2.1 新增 `points_service`（校验/扣减/退还），在座位订单创建、用户取消、管理端取消、支付超时/失败清理中接入积分
- [x] 2.2 课程订单创建与取消接入积分扣减/退还
- [x] 2.3 Schema 与响应构造新增积分字段（`BookingCreate`、`CourseBookingCreate`、`BookingResponse`、`CourseBookingResponse`）

## 3. 后端测试

- [x] 3.1 座位订单积分抵扣、校验失败与取消退还测试
- [x] 3.2 课程订单积分抵扣、校验失败与取消退还测试

## 4. 前端确认页

- [x] 4.1 座位订单确认页新增积分行、选择弹窗、价格联动与提交字段
- [x] 4.2 课程订单确认页新增积分行、选择弹窗、价格联动与提交字段

## 5. 验证

- [x] 5.1 运行后端相关测试与 br-app 构建验证
