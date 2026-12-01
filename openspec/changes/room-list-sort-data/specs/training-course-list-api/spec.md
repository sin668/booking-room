# Delta: training-course-list-api

## MODIFIED Requirements

### Requirement: List training rooms API
系统 SHALL 提供 `GET /api/v1/training/rooms` 接口，返回 `room_type` 为 `training` 或 `comprehensive` 的培训室分页列表。支持查询参数 `page`（默认 1）、`page_size`（默认 10，最大 50）、`city_id`（可选）。仅返回 `status=open` 的培训室。每个培训室附带最多 3 条 `is_hot=true` 的热门推荐课程，并包含 `tags`（字符串数组或 null，房间标签）字段。

#### Scenario: Training room response includes tags
- **GIVEN** 一间培训室的标签为 ["多媒体", "小班"]
- **WHEN** 客户端发送 `GET /api/v1/training/rooms`
- **THEN** 该培训室 item 的 `tags` 为 ["多媒体", "小班"]

#### Scenario: Training room without tags
- **GIVEN** 一间培训室的标签未配置
- **WHEN** 客户端发送 `GET /api/v1/training/rooms`
- **THEN** 该培训室 item 的 `tags` 为 null

## ADDED Requirements

### Requirement: 培训室列表卡片数据展示
培训室列表页（`pages/training/index.vue`）卡片展示的标签与评分 SHALL 以后端返回数据为准：`tags` 为空或缺失时标签行不渲染，`rating` 缺失时评分位置留空，不使用硬编码标签池或固定默认评分。

#### Scenario: 标签来自后端
- **GIVEN** 后端返回某培训室 `tags=["多媒体", "小班", "1对1"]`
- **WHEN** 列表渲染该卡片
- **THEN** 标签行展示"多媒体""小班""1对1"

#### Scenario: 无标签时不渲染标签行
- **GIVEN** 后端返回某培训室 `tags=null`
- **WHEN** 列表渲染该卡片
- **THEN** 卡片不展示标签行，不出现轮询生成的硬编码标签

#### Scenario: 评分缺失时留空
- **GIVEN** 后端返回某培训室 `rating` 缺失
- **WHEN** 列表渲染该卡片
- **THEN** 评分位置留空，不显示硬编码的"5.0"
