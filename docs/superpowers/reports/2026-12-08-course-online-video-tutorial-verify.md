# 验证报告：course-online-video-tutorial（课程线上视频教程）

- 日期：2026-12-08
- 验证模式：full（39 任务 / 5 个 delta spec 能力 / 40 个变更文件）
- 代码基线：622abc2 → 9fc95b8 → 222fdb6
- 审查模式：standard（autonomous 独立审查者执行最终集成审查）

## 1. 结论

通过。最终集成审查共两轮：第一轮发现 1 个 CRITICAL、3 个 IMPORTANT，均已在 9fc95b8 修复并复验；第二轮复核确认 8 项问题全部闭环，并补充 222fdb6 对齐 `/videos` 响应字段。构建、H5 构建与相关 pytest 全部通过。

## 2. 完整性

| 项目 | 结果 | 证据 |
|------|------|------|
| tasks.md 全部完成 | PASS | 39/39（`comet state tasks`） |
| 变更文件与任务描述一致 | PASS | 40 文件：br-server 模型/schema/服务/路由/迁移/测试，br-admin 课程编辑，br-app 预约/确认/视频/订单，docs/api.md |
| delta spec 场景覆盖 | PASS | course-booking-api、course-booking-ui、course-online-video-admin、course-video-learning、file-upload 均有对应实现与测试 |
| proposal 目标满足 | PASS | 管理端课时费用与视频上传、C 端线上视频选课、确认订单页、购后视频播放、订单文案全部落地 |

## 3. 正确性

| 检查项 | 结果 | 证据 |
|--------|------|------|
| br-admin 构建 | PASS | `pnpm build`（check run 日志 79a00712…） |
| br-app H5 构建 | PASS | `npm run build:h5`（同上） |
| br-server 相关测试 | PASS | 8 个测试文件，0 failed（同上） |
| 安全 | PASS | 上传接口 `upload:create` 权限、扩展名+签名+500MB 限制；`/videos` 校验归属、video 类型与已支付状态；lessons 接口不返回 `video_url` |
| 核心成功场景 | PASS | 余额下单直接 completed；微信下单 pending_start→回调 completed；无排课记录；订单「于 … 订购」+「查看视频」 |
| 关键失败/边界场景 | PASS | 无视频课时拒单 400、`booking_type/schedule_type` 不一致 422、非视频/未支付/越权查询 `/videos` 400/404、mov 以 moov 开头可上传、试听课时 0 元展示与计价一致 |

## 4. 集成审查问题闭环

| 级别 | 问题 | 处理 |
|------|------|------|
| CRITICAL | `booking_type` 与 `schedule_type` 可任意组合，绕过视频课时校验 | 已修复：schema `model_validator` 强制一致，返回 422，并补 spec 场景 |
| IMPORTANT | 待支付视频订单余额补支付后被置为 in_progress，永远无法进入视频页 | 已修复：视频订单余额支付直接 completed |
| IMPORTANT | `/videos` 按 `lesson_ids` 顺序返回，spec 要求 `sort_order` | 已修复：按 `sort_order` 排序并更新测试 |
| IMPORTANT | 成功弹窗缺少「上课时间」 | 已修复：补充上课时间行，线上视频显示「无需上课时间，可随时观看」 |
| WARNING | `.mov` 以 moov/mdat 开头被拒 | 已修复：签名白名单扩展并补测试 |
| WARNING | 试听课时视频模式展示费用与合计口径不一致 | 已修复：试听课时展示 ¥0 |
| WARNING | br-admin 课时费用为字符串传入 n-input-number | 已修复：加载与新增统一转数字 |
| WARNING | 视频订单仍显示「去评价」 | 已修复：视频订单隐藏 |

## 5. 已接受的偏差（WARNING）

1. 视频签名仅校验首个 box 类型（ftyp/moov/wide/mdat/free/skip），未解析 box 长度。影响：管理员 token 保护、扩展名决定 content-type、体积受限，风险可接受；后续如开放非管理员上传需加强。
2. 成功弹窗对线上视频订单不展示「老师」。spec 的教师字段面向固定班课/1V1；视频订单本身无教师绑定，展示空值反而误导。
3. `/videos` 响应同时保留 `lesson_id` 与 `id`（前端已按 `lesson_id` 对接），重复字段为避免破坏已发布客户端；两者取值相同。

## 6. Spec 漂移

Build 阶段按小规模增量补充了 `course-booking-api` 的「booking_type 与 schedule_type 必须一致」场景，已通过 `comet handoff design --write` 同步交接包；design.md 无与实现矛盾的决策，无需追加 Implementation Divergence。

## 7. 复用的检查命令

```
cd br-admin && pnpm build
cd br-app && npm run build:h5
cd br-server && .venv/bin/python -m pytest \
  tests/test_course_video_order_videos.py tests/test_course_video_booking.py \
  tests/test_admin_lesson_price_video.py tests/test_api_upload_video.py \
  tests/test_course_booking_service.py tests/test_api_course_booking.py \
  tests/test_booking_payment_service.py tests/test_booking_model.py -q -p no:cacheprovider
```
