# 任务清单：我的页头像 VIP 标识与首页推广改造

## 1. br-server 后端能力

- [x] 1.1 后台用户列表：`AdminUserListItem` 增加 `membership_level`，`admin_user_service.list_users` 映射用户字段
- [x] 1.2 卡券领取：`coupon_service` 新增 `claim_new_user_coupon`（券名定位、新用户校验、每人限领 1 张、用户行锁）
- [x] 1.3 卡券领取：`schemas/coupon.py` 新增领取响应模型，`routes/coupon.py` 新增 `POST /api/v1/coupons/claim-new-user`（失败 409 + 原因）
- [x] 1.4 充值赠送：`wallet_service.create_recharge_order` 按金额档位计算赠送（≥200→10，≥500→30，与优惠码取较大值）
- [x] 1.5 种子数据：更新两张轮播（新用户首单立减10 / 充值200送10），新增「新用户首单立减10」券模板
- [x] 1.6 数据迁移：新增 Alembic 数据迁移，幂等更新轮播文案与跳转、插入新券模板，并提供 downgrade

## 2. br-app 前端

- [x] 2.1 我的页：头像点击使用 `uni.previewImage` 放大查看
- [x] 2.2 我的页：VIP 用户头像右上角 VIP 徽章（先调用 ui-ux-pro-max 技能完成视觉方案）
- [x] 2.3 首页：移除关注自习室/培训室/课程/教师区块及对应数据请求、方法与样式
- [x] 2.4 首页：轮播支持 `claim_new_user_coupon`，调用领券接口并提示成功或失败原因（未登录引导登录）
- [x] 2.5 充值页：支持 `amount` 参数预选金额；按选中金额展示档位赠送提示（210/530 文案）
- [x] 2.6 前端 API：`api/coupons.js` 新增 `claimNewUserCoupon`

## 3. br-admin 后台

- [x] 3.1 用户列表：「用户来源」列前新增 VIP 标识列
- [x] 3.2 类型定义：`UserListItem` 增加 `membership_level`

## 4. 测试与验证

- [x] 4.1 br-server 新增/更新测试（领券限制、充值赠送、后台列表字段）并运行 pytest
- [x] 4.2 br-app 执行 `build:mp-weixin` 构建通过
- [x] 4.3 br-admin 构建通过
- [x] 4.4 手工验证：重复领取提示、非新用户提示、充值 200/500 提示与入账、VIP 徽章展示
