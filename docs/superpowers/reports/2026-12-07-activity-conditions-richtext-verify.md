# 验证报告：activity-conditions-richtext

## 验证方式

- 流程：Comet Tweak（Classic preset），`verify_mode: full`
- 规模评估：16 任务 / 4 个 delta spec 能力 / 21 个变更文件 → 建议并采用 full
- Review 模式：`off`（tweak 预设、非 autonomous full；跳过自动 code review，改用逐条静态核对 + Runtime 真实命令验证，原因记录于此）
- 验证证据：`comet check run activity-conditions-richtext verify --local`，exit=0
  - 日志：`openspec/changes/activity-conditions-richtext/.comet/checks/08eb0935-7e84-48fa-94b9-60fbfbbfbceb.log`
  - 命令：`pytest tests/test_activity_coupon_campaign.py`（24 passed）→ `br-admin pnpm build`（DONE Build complete）→ `br-app npm run build:mp-weixin`（subpackage layout checks passed, 193 js）
- 日期：2026-12-07

## 维度汇总

| 维度 | 状态 |
| --- | --- |
| Completeness | 16/16 任务完成；4 个 delta spec 全部核对 |
| Correctness | 需求实现与场景覆盖通过（本轮补齐 3 个测试后 24 passed） |
| Coherence | design.md 决策 1–7 全部落地；1 项技术细节偏差（上传 scope，见 SUGGESTION 1） |

## 检查项（OpenSpec 完整验证）

1. **tasks.md 全部完成**：16/16 `[x]`，OpenSpec 返回 `state: all_done`。
2. **实现符合 design.md 高层设计**：
   - 决策 1（条件字段内联 + 迁移）：`br-server/app/models/activity.py`、迁移 `2026_12_07_1000-u6v1w3x4y5z6`（add/drop column，`server_default='none'`）✓
   - 决策 2（条件评估归一）：`activity_condition_service.evaluate_condition`，打卡复用 `checkin_service` 连续口径、学习复用 `study_record_service.get_condition_metrics` ✓
   - 决策 3（详情条件放顶层、未达成置 `is_claimable=false` 且 `claim_status` 不变）：`activity_service.get_activity_detail` ✓
   - 决策 4（领券服务层校验、未达成 409）：`claim_activity_coupon` 在既有状态校验后评估并抛 `ActivityCouponClaimError` ✓
   - 决策 5（Pydantic Literal/ge=1 + 服务层 none 清空双保险）：`schemas/activity.py`、`_validate_and_normalize_condition` ✓
   - 决策 6（沿用 vue-quill 增强）：工具栏 `color/background`、image handler 覆盖、paste/drop 拦截、失败提示不插入 ✓
   - 决策 7（App 以 `condition_met === false` 为唯一拦截）：置灰、提示文案、按类跳转 ✓
3. **Design Doc（`docs/superpowers/specs/`）**：不适用——tweak 流程不产出独立 Design Doc。
4. **能力规格场景**（4 个 delta spec）：
   - `activity-list`：数据模型两字段、详情 API 条件字段与 `condition_progress/condition_met`、领券 API 条件校验、五种条件口径、App 提示与跳转，均实现并有测试/静态核对证据。
   - `activity-coupon-campaign`：领券条件未达成 409 且 `claimed_quantity` 不变；详情未达成全部 `is_claimable=false` 且 `claim_status` 保持（测试断言 `available`）。
   - `activity-admin-api`：响应/请求字段、默认 `none`、缺值与 0 值 422、切 `none` 清空、存量活动默认无限制（迁移 `server_default`）。
   - `activity-admin-ui`：条件下拉与动态单位输入、必填校验、编辑回显、payload 归一；富文本颜色与 OSS 图片上传（按钮/粘贴/拖拽）。
5. **proposal 目标**：条件落库与强制校验、用户端进度展示与拦截、富文本 OSS 图片与颜色、存量活动默认无限制——全部满足。
6. **delta spec 与 Design Doc 矛盾**：不适用（无 Design Doc）；delta spec 与 `design.md` 无实质矛盾。
7. **Design Doc 可定位**：不适用。

## 场景覆盖证据

后端自动化（`br-server/tests/test_activity_coupon_campaign.py`，24 passed）：

- 连续打卡：未达成详情 `progress=0/met=false/is_claimable=false` + 领券 409（`您未完成连续打卡15天`）；达成（今天+昨天）恢复可领并 201。
- 今日未签到边界：由共享函数 `_calculate_streak` 覆盖，既有用例 `test_streak_counts_from_yesterday_when_today_unsigned`（`br-server/tests/test_checkin.py:93`）验证从昨天起算。
- 累计打卡：新增用例 `test_total_checkin_condition_uses_total_days`，`progress=2/met=false`。
- 连续学习（天数）：新增用例 `test_consecutive_study_days_condition_uses_max_streak`，`progress=5/met=true`。
- 累计学习（时长）：`test_study_hours_condition_uses_study_metrics`，`progress=12.5/met=true`。
- 未登录详情：新增用例 `test_guest_detail_returns_condition_without_progress`，返回 `condition_type/value` 且 `condition_progress/condition_met` 为 null。
- 管理端：带条件创建 201、缺值 422、0 值 422、更新切 `none` 清空数值。

前端（构建通过 + 静态核对）：

- br-admin：条件区块与校验、回显、`normalizeActivityPayload`；工具栏颜色；图片按钮/粘贴/拖拽统一走 `uploadImage`，失败仅提示不插入（`br-admin/src/views/activity/list/edit.vue`）。
- br-app：`condition_met === false` 时 `canClaim` 返回 false 且 `onClaimCoupon` 提前 return（不发请求）；提示文案格式与 spec 一致；打卡类跳 `/pages-sub/checkin/index`、学习类跳 `/pages-sub/study-record/index`（`br-app/src/pages-sub/activity/detail.vue`）。

## 问题清单

### CRITICAL

无。

### WARNING

无。首轮核对发现的测试覆盖缺口（累计打卡、连续学习天数、未登录详情）已在 build 阶段补齐（提交 `6abc692`），verify 重新取得真实证据。

### SUGGESTION

1. `design.md` 决策 6 写图片上传 scope 为 `activity-cover`，实现使用 `common`；两者均在 `UPLOAD_SCOPES` 白名单且行为等价，属文档细节偏差，可后续统一措辞。
2. br-app 条件未达成时按钮文案沿用 `claimButtonText` 兜底显示"已结束"（`claim_status` 仍为 `available`）；spec 仅要求置灰禁用，文案可后续优化为"条件未达成"。
3. 前端 UI 场景（颜色选择、图片上传交互、条件提示点击跳转）未做浏览器/真机交互验证，仅构建通过 + 静态核对；发布前建议人工过一遍。

## 最终评估

无 CRITICAL / WARNING 阻塞项，3 项 SUGGESTION 供后续优化。验证通过，可进入归档。
