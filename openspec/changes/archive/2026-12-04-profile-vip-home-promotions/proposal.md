# 变更提案：我的页头像 VIP 标识与首页推广改造

## Why

首页首屏信息过载，四类关注区块占用大量空间且与底部 Tab/关注页重复；首屏轮播位缺少可直接转化的领券与充值入口。个人页的 VIP 身份仅在昵称旁以小标签提示，头像上缺少醒目的身份标识；后台也无法快速识别 VIP 用户。

## What Changes

- br-app 我的页：点击头像可放大查看；VIP 用户（数据库中 `membership_level` 为 `vip`/`svip`，充值满 100 元已由现有逻辑落库标记）在圆形头像右上角展示醒目的 VIP 徽章（使用 ui-ux-pro-max 技能设计）。
- br-app 首页：移除「关注自习室」「关注培训室」「关注课程」「关注教师」四个区块及其数据请求与样式。
- br-app 首页轮播第一张：改为「新用户首单立减10元」，CTA「立即领取」直接调用领券接口领取「新用户首单立减10」券，每人限领 1 张，成功/失败均提示原因（未登录先引导登录）。
- br-app 首页轮播第二张：改为「充值200送10元」，CTA「了解详情」跳转钱包充值页并预选 200 元。
- br-app 充值页：支持通过 `amount` 参数预选充值金额；按选中金额展示档位赠送提示（≥200 送 10 元，共计到账 210 元；≥500 送 30 元，共计到账 530 元）。
- br-server：新增 `POST /api/v1/coupons/claim-new-user` 领券接口（新用户、每人限 1 张，返回失败原因）；充值下单按金额档位自动写入赠送金额（≥200→10，≥500→30），支付成功后随本金一并入账。
- br-server 数据：种子与 Alembic 数据迁移更新两张轮播（标题/副标题/CTA/跳转）并新增「新用户首单立减10」券模板。
- br-admin：`/system/user` 用户管理列表在「用户来源」列前新增 VIP 标识列；后台用户列表接口返回 `membership_level`。

## Capabilities

### New Capabilities

无。

### Modified Capabilities

- `homepage-ui`：移除首页关注区块；新增轮播领券与充值跳转行为。
- `coupon-api`：新增新用户首单立减券领取 API。
- `wallet-recharge-api`：新增充值档位自动赠送规则。
- `wallet-recharge-ui`：充值页新增金额预选与档位赠送提示。
- `admin-user-management`：用户列表新增 VIP 标识列并暴露 `membership_level`。
- `vip-membership`：我的页面新增头像 VIP 徽章。
- `profile-settings-ui`：我的页面新增头像预览（放大查看）。

## Impact

- **br-server**：`app/api/routes/coupon.py`、`app/services/coupon_service.py`、`app/schemas/coupon.py`、`app/services/wallet_service.py`、`app/schemas/admin_user_management.py`、`app/services/admin_user_service.py`、`app/services/seed_data.py`、`alembic/versions/`（仅数据迁移，无表结构变更）、相关测试。
- **br-app**：`src/pages/index/index.vue`、`src/pages/profile/index.vue`、`src/pages-sub/recharge/index.vue`、`src/api/coupons.js`（可能含 `src/constants/wallet.js`）。
- **br-admin**：`src/views/system/user/columns.ts`、`src/api/system/user.ts`。
- **API**：新增 1 个公开接口；后台用户列表响应新增只读字段。
- **数据**：banner 记录文案与跳转更新；新增 1 条券模板；均通过迁移下发，无表结构变更。

## 回滚方案

- 前端（br-app / br-admin）可直接回退到上一版本，不影响既有数据。
- 后端新接口可下线；充值档位赠送可通过回退 `wallet_service` 版本恢复为仅按优惠码赠送。
- `alembic downgrade -1` 恢复两张轮播的旧文案与跳转；新用户券模板改为停用（`is_active=false`）而非删除，避免已领取用户的外键数据受影响。
