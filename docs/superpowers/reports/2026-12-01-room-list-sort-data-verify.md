# 验证报告：room-list-sort-data

- 日期：2026-12-01
- 工作流：tweak（verify_mode=full，含 delta spec）
- change：openspec/changes/room-list-sort-data
- 基线：7b4a883（main）

## 规模与模式

- `comet state scale` 未单独重跑：delta spec 能力数 = 2（study-room-list、training-course-list-api），按 tweak 规则含 delta spec 显式使用 full 验证（OpenSpec 原生验证）。
- review_mode=off：跳过自动集成代码审查（tweak 初始化配置），其余 6 项检查全部执行。

## 检查结果

| # | 检查项 | 结果 | 证据 |
| - | ------ | ---- | ---- |
| 1 | tasks.md 全部任务完成 | PASS | 11/11 勾选（含子任务） |
| 2 | 实现符合 design.md 高层设计 | PASS | 见下方 Coherence |
| 3 | 实现符合 Design Doc | 不适用 | tweak 预设无 Design Doc（docs/superpowers/specs/ 下无关联文档，符合 tweak 产物约定） |
| 4 | 能力规格场景全部通过 | PASS | 见下方 Correctness 逐场景核对 |
| 5 | proposal.md 目标已满足 | PASS | 目标 1-4 均落地，见 Correctness |
| 6 | delta spec 与 design doc 无矛盾 | PASS | delta spec 两项能力（响应字段、前端展示/排序）均在 design.md 有对应决策，Build 阶段无 spec 增量修改 |
| 7 | 关联设计文档可定位 | 不适用 | 同第 3 项 |

构建/测试证据（Runtime verify 记录，exit=0）：

- `sh -c "cd br-server && .venv/bin/python -m pytest tests/test_study_room_service.py tests/test_training_routes.py tests/test_training_service.py tests/test_schemas_import.py tests/test_api_homepage.py -q && cd ../br-app && pnpm build:h5"`
- log：openspec/changes/room-list-sort-data/.comet/checks/152835d4-454f-4dfc-98f8-a8ffa7a6c815.log（47 项 pytest 通过 + H5 构建成功）

## Completeness

- 任务完成度：11/11（5 项主任务含子任务全部勾选）。
- 需求覆盖：delta spec 共 4 条 Requirement（study-room-list 2 条、training-course-list-api 2 条），均在代码中找到实现。

## Correctness（逐场景核对）

### study-room-list delta

1. **MODIFIED Study room response schema**
   - 场景 Response field validation：`StudyRoomResponse` 含 id/name/description/cover_image/address/business_hours/status/min_price/city_id/city_name/latitude/longitude/tags/room_type/available_seats（br-server/app/schemas/study_room.py:7-25）。PASS
   - 场景 Room with available seats：`test_available_seats` 断言 1 个 available 座位计数为 1（br-server/tests/test_study_room_service.py:79-99）。PASS
   - 场景 Room without seats：同一测试断言无座位房间 `available_seats is None`；`list_study_rooms` 用 `available_seat_map.get(room.id)` 填充（br-server/app/services/study_room_service.py:77-101）。PASS
2. **ADDED 自习室列表排序与数据展示**
   - 排序选项不含安静环境：`FILTERS` 仅 nearby/available/price（br-app/src/pages/booking/index.vue:179-183）。PASS
   - 附近优先按距离升序：`ensureUserLocation`（gcj02）+ `distanceMeters`（haversineDistance）+ `nearbySortValue` 升序（booking/index.vue:262-318）。PASS
   - 拒绝定位保持原顺序、距离留空：`userLocation=null` 时排序值 MAX_SAFE_INTEGER（稳定排后），`formatDistance(null)` 返回空串（booking/index.vue:274-278、utils/distance.js:43-52）。PASS
   - 空座优先降序、缺失排后：`seatSortValue` 缺失返回 -1（booking/index.vue:345-350）。PASS
   - 后端未返回字段留空：`roomHours`/`roomSeatHint`/`roomTags` 无硬编码兜底（booking/index.vue:327-351）。PASS

### training-course-list-api delta

3. **MODIFIED List training rooms API（tags）**
   - 场景 Training room response includes tags：`TrainingRoomResponse.tags` 经 from_attributes 透传（br-server/app/schemas/course.py:41-58）。PASS
   - 场景 Training room without tags：tags 列可空，未配置时为 null。PASS
4. **ADDED 培训室列表卡片数据展示**
   - 标签来自后端 / 无标签不渲染：`roomTags` 仅返回 `room.tags` 数组，`ROOM_TAG_POOL` 已删除（br-app/src/pages/training/index.vue:417-419）。PASS
   - 评分缺失留空：`roomRating` 缺失返回空串，模板改用该方法，移除 '5.0' 兜底（training/index.vue:133、421-424）。PASS

## Coherence

- design.md 决策全部落实：后端分组统计实现与 design 一致；培训室 tags 透传无需 service 改动（与 design 预判一致）；前端复用 `utils/distance.js` 与详情页 `uni.getLocation` gcj02 模式；封面图保留本地兜底（design 明确资源兜底非数据字段）。
- 代码模式一致性：选项式 API / `<script setup>` 均沿用各自文件既有风格。无偏差。

## 安全问题检查

- 无硬编码密钥、无新增 unsafe 操作；列表接口为既有公开接口，仅扩充响应字段，不改变过滤口径。

## 问题清单

- CRITICAL：无
- IMPORTANT：无
- WARNING：无
- SUGGESTION：
  1. `pages/booking/index.vue` 列表头 `onTapSort` 仍为空实现（点击排序 pill 无响应）。排序已由顶部 chips 承担，该 pill 为既有遗留交互，不在本次范围；建议后续迭代移除或接入 chips 选择器。

## 最终结论

**All checks passed. Ready for archive.**（含 1 条 SUGGESTION，不阻塞归档。）
