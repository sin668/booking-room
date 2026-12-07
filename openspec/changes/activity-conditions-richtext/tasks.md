## 1. 数据模型与 Schema

- [x] 1.1 `br-server/app/models/activity.py` 的 `Activity` 增加 `condition_type`（VARCHAR(32)，非空，默认 `none`）与 `condition_value`（Integer，可空）；新增 Alembic 迁移（基于当前 head）实现 add/drop column。
- [x] 1.2 `br-server/app/schemas/activity.py`：`ActivityCreate`/`ActivityUpdate` 增加 `condition_type`（Literal 枚举，默认 `none`）与 `condition_value`（ge=1，可空）；`ActivityAdminResponse` 与 `ActivityDetailResponse` 增加条件字段及 `condition_progress`、`condition_met`。

## 2. 条件评估与接口

- [x] 2.1 新增 `br-server/app/services/activity_condition_service.py`：实现五种条件的达成判定与进度计算（打卡查询签到日期集合；学习复用统计口径），提供 `evaluate_condition(db, activity, user_id)`。
- [x] 2.2 `br-server/app/services/study_record_service.py` 增加公共函数 `get_condition_metrics(db, user_id)` 返回 `(max_streak_days, total_hours)`，复用既有 `_collect_items` 口径。
- [x] 2.3 `activity_service.get_activity_detail` 接入条件评估：返回条件字段，未达成时将全部卡券 `is_claimable` 置 false（`claim_status` 不变）；未登录/无限制不评估。
- [x] 2.4 `activity_service.create_activity`/`update_activity` 增加条件一致性校验（非 `none` 必填数值、`none` 清空数值，违规抛 `ActivityCouponError` → 422）；`claim_activity_coupon` 增加条件校验（未达成抛 `ActivityCouponClaimError` → 409）。
- [x] 2.5 后端测试：条件评估口径（连续/累计打卡、连续学习、累计学习、今日未签到边界）、详情接口进度与 `is_claimable`、领券条件拦截、管理端条件校验 422。

## 3. br-admin 管理端

- [x] 3.1 `src/views/activity/list/edit.vue` 基本信息区块新增"活动条件"：类型下拉 + 条件数值输入（按类型显示单位），表单必填校验与编辑回显。
- [x] 3.2 `src/api/activity` 表单/详情类型增加活动条件字段。
- [x] 3.3 `edit.vue` 富文本编辑器：工具栏增加字体颜色；覆盖图片按钮为 OSS 上传后插入 https URL；拦截图片粘贴走同一上传流程；失败提示且不插入内容。
- [x] 3.4 br-admin 构建验证（`pnpm build`）通过。

## 4. br-app 小程序端

- [x] 4.1 `src/pages-sub/activity/detail.vue`：`condition_met === false` 时全部卡券领取按钮置灰禁用，卡券区上方展示条件提示文案；点击提示按打卡类/学习类分别跳转签到打卡页或学习记录页。
- [x] 4.2 br-app 小程序构建验证（`build:mp-weixin`）通过。

## 5. 文档与质量

- [ ] 5.1 `docs/api.md` 更新活动详情、活动领券、管理端活动创建/更新/详情接口的条件字段说明。
- [ ] 5.2 代码审查与重构：确认 service/schema/route 分层符合 Clean Architecture，消除条件判定重复代码。
- [ ] 5.3 运行后端相关测试与 br-admin/br-app 构建，确认全部通过。
