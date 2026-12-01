# Delta: training-course-list-api

## MODIFIED Requirements

### Requirement: List training rooms API
系统 SHALL 提供 `GET /api/v1/training/rooms` 接口，返回 `room_type` 为 `training` 或 `comprehensive` 的培训室分页列表。支持查询参数 `page`（默认 1）、`page_size`（默认 10，最大 50）、`city_id`（可选）。仅返回 `status=open` 的培训室。每个培训室附带最多 3 条 `is_hot=true` 的热门推荐课程，并包含 `tags`（字符串数组或 null，房间标签）字段。

#### Scenario: Successful list request with default pagination

- **WHEN** 客户端发送 `GET /api/v1/training/rooms` 不带查询参数
- **THEN** 返回 HTTP 200，响应包含 `items`（培训室数组）和 `total`、`page`、`page_size` 字段，`page_size` 默认为 10

#### Scenario: Training rooms include hot courses

- **GIVEN** 培训室 id=1 有 5 门 `is_hot=true` 的课程
- **WHEN** 客户端发送 `GET /api/v1/training/rooms`
- **THEN** 返回的培训室 item 中 `hot_courses` 字段包含最多 3 条热门课程

#### Scenario: Filter training rooms by city

- **WHEN** 客户端发送 `GET /api/v1/training/rooms?city_id=1`
- **THEN** 返回 HTTP 200，`items` 仅包含 `city_id=1` 的培训室

#### Scenario: Comprehensive room appears in training list

- **GIVEN** 一间 room_type 为 comprehensive 的综合室，status=open
- **WHEN** 客户端发送 `GET /api/v1/training/rooms`
- **THEN** 该综合室出现在返回结果中

#### Scenario: Study room excluded from training list

- **GIVEN** 一间 room_type 为 study 的自习室，status=open
- **WHEN** 客户端发送 `GET /api/v1/training/rooms`
- **THEN** 该自习室不出现在返回结果中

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
