# 验证报告：booking-points-deduction

- 日期：2026-12-07
- 验证模式：full（`comet state scale` 建议 full：9 任务 / 4 delta spec / 21 变更文件）
- 工作流：tweak（classic_profile: tweak）
- review_mode：off（跳过自动集成代码审查，原因记录于下方“集成审查”）

## 结论

**PASS** — 无 CRITICAL / IMPORTANT 问题，可进入归档。

| 维度 | 结果 |
| --- | --- |
| Completeness | 9/9 任务完成；4 个 delta spec 共 4 条 Requirement 均有实现 |
| Correctness | 17 个后端场景由集成测试覆盖；14 个 UI 场景由代码核对 + 构建覆盖 |
| Coherence | 实现符合 design.md 决策；1 处文档估算差异（无行为影响） |

## 完整验证清单

| # | 检查项 | 结果 | 证据 |
| --- | --- | --- | --- |
| 1 | tasks.md 全部任务完成 | PASS | 9/9 `[x]` |
| 2 | 实现符合 design.md 高层设计 | PASS | 见下方“设计一致性” |
| 3 | 无独立 Design Doc（tweak 流程 design.md 即设计产物） | PASS | `openspec/changes/booking-points-deduction/design.md` |
| 4 | 能力规格场景全部通过 | PASS | 见场景覆盖表 |
| 5 | proposal.md 目标已满足 | PASS | 积分抵扣闭环、校验、退还、前端选择均已落地 |
| 6 | delta spec 与 design.md 无矛盾 | PASS | 语义一致；仅“6 处”退还接入点估算与实际 7 处不同（见备注） |
| 7 | Design Doc 可定位 | PASS | 本 change 无 `docs/superpowers/specs/` 设计文档（tweak 不生成） |

## 验证命令证据

- `comet check run booking-points-deduction verify --local -- ...`：exit=0，log：`openspec/changes/booking-points-deduction/.comet/checks/2edec32c-4e5e-4b9e-98ba-94c55a6c99c7.log`
- 命令内容：br-server 相关测试 6 个文件 + br-app `npm run build:mp-weixin`
- 测试结果：`test_points_deduction.py`（12 项）+ `test_api_booking.py` + `test_api_course_booking.py` + `test_booking_model.py` + `test_course_booking_service.py` + `test_booking_payment_service.py` 全部通过
- 构建结果：`DONE Build complete.`，主包 1.20MB，`mp subpackage layout checks passed`
- OpenSpec：`comet classic openspec -- validate booking-points-deduction --json` → passed 1 / failed 0

## 场景覆盖

### 座位订单 API（8/8）

| 场景 | 覆盖证据 |
| --- | --- |
| Create booking with points | `tests/test_points_deduction.py::test_create_booking_with_coupon_and_points` |
| Points must be a multiple of 100 | `test_points_must_be_multiple_of_100` |
| Insufficient points | `test_insufficient_points` |
| Points discount exceeds payable | `test_points_discount_exceeds_payable` |
| Booking without points keeps price | `test_create_booking_without_points_keeps_price` |
| Cancel booking restores points | `test_cancel_booking_restores_points` |
| Admin cancel restores points | `test_admin_cancel_full_refund_restores_points` |
| Unpaid booking cleanup restores points | `test_failed_wechat_state_restores_points`（`reconcile_pending_payments` PAYERROR 路径） |

### 课程订单 API（6/6）

| 场景 | 覆盖证据 |
| --- | --- |
| Create course booking with points | `test_create_course_booking_with_points` |
| Points must be a multiple of 100 | `test_course_points_must_be_multiple_of_100` |
| Insufficient points | `test_course_insufficient_points` |
| Points discount exceeds payable | 共享 `points_service.validate_and_deduct_points` 规则，由座位同规则测试覆盖；课程路由 `points_service.PointsError → HTTP 400` 映射已核对 |
| Cancel course booking restores points | `test_cancel_course_booking_restores_points` |
| Cancel unpaid course booking restores points | 代码核对：`course_booking_service.py:652`（未支付取消分支）与 `:693`（已支付分支）均调用退还；退还函数由座位测试覆盖 |

### 座位订单 UI（7/7，代码核对 + 构建）

| 场景 | 代码证据 |
| --- | --- |
| Display points row（可用 X 积分） | `confirm.vue:96`、`pointsSummaryText`（:478-479） |
| Open points selection sheet | 弹窗 :284-313；`maxUsablePoints`（:460）上限公式 |
| Select points updates price | :95、:152 价格行联动 |
| Submit booking with points | :805-806 `payload.points_used` |
| Points options shrink | watcher :533-535 收缩已选积分 |
| No usable points | :755-756 toast「暂无可用积分」 |
| Existing pending booking cannot change points | :92、:500「不可更改」+ `openPointsSheet` 跳过逻辑 |

### 课程订单 UI（6/6，代码核对 + 构建）

| 场景 | 代码证据 |
| --- | --- |
| Display points row | `course-booking.vue:253`、`pointsSummaryText`（:786） |
| Open points selection sheet | 弹窗 :434-463；`maxUsablePoints`（:767-769） |
| Select points updates price | :253、:312 联动 |
| Submit course booking with points | :1151-1152 `bookingData.points_used` |
| Points options shrink | watcher :797-799；`pointsBaseAmount` 联动券后金额 |
| No usable points | :1094-1099（未选课时提示「请先选择课时」，无可用积分提示「暂无可用积分」） |

### 高风险项

- 并发与原子性：`points_service.validate_and_deduct_points` 对 `user_checkin_stats` 行 `with_for_update` 后校验并扣减；失败抛 `PointsError`，路由映射 HTTP 400，`get_db` 回滚保证不扣积分/不建订单/不用券。
- 退还一致性：7 处退还调用与优惠券恢复同点（座位用户取消 2、管理端取消 1、课程取消 2、支付清理 2）。
- 金额边界：非 100 倍数、积分不足、超出券后应付均返回 400 且余额不变，均有测试。

## 集成审查

`review_mode: off`，按 comet-verify 规则跳过自动代码审查。本报告记录原因：tweak 轻量预设且用户选择继续 tweak；投入以完整测试 + OpenSpec 场景核对 + 构建证据替代。

## 备注

1. 全量后端套件（`python -m pytest -q`）存在 9 个与本变更无关的既有失败（`test_admin_user_management`、`test_im_callback_sync`、`test_models_import` 中的 Course 列断言），涉及 Course 模型重构与 IM 回调返回结构，本变更未修改对应模块；相关测试集全部通过。
2. design.md 描述“退还接入点共 6 处”，实际实现 7 处（支付清理分支两处），覆盖更完整，不影响验收。
3. UI 场景通过代码核对与 `build:mp-weixin` 编译验证；未在微信开发者工具/真机做交互回归，属本次验证范围限制。
4. 工作区存在与本变更无关的既有脏文件（`.graphify/`、`prototype/`、`br-app/src/TUIKit.zip` 等），未纳入验证与提交。
