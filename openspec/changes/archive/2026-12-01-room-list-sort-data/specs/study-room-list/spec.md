# Delta: study-room-list

## Purpose

自习室列表 API 与自习室/综合室列表页展示规范：定义列表响应字段（含可用座位数）、城市过滤口径，以及列表排序选项与"数据以后端为准、缺失留空"的卡片展示口径。

## MODIFIED Requirements

### Requirement: Study room response schema
自习室列表响应中每个 item SHALL 包含以下字段：`id`（整数）、`name`（字符串）、`description`（字符串，可空）、`cover_image`（字符串 URL）、`address`（字符串）、`business_hours`（字符串，如 "08:00-22:00"）、`status`（枚举 "open"/"closed"）、`min_price`（数字，单位元）、`city_id`（整数或 null）、`city_name`（字符串或 null，城市名称）、`latitude`（数字或 null）、`longitude`（数字或 null）、`tags`（字符串数组或 null）、`room_type`（枚举 "study"/"training"/"comprehensive"）、`available_seats`（整数或 null，当前可用座位数）。

#### Scenario: Response field validation
- **WHEN** 客户端请求自习室列表
- **THEN** 每个 item 包含 `id`、`name`、`description`、`cover_image`、`address`、`business_hours`、`status`、`min_price`、`city_id`、`city_name`、`latitude`、`longitude`、`tags`、`room_type`、`available_seats` 字段，类型符合规范

#### Scenario: Room without city
- **WHEN** 客户端请求包含 `city_id=null` 的自习室
- **THEN** 该 item 的 `city_id` 为 null，`city_name` 为 null

#### Scenario: Room with available seats
- **GIVEN** 一间自习室有 3 个 status=available 的座位
- **WHEN** 客户端请求自习室列表
- **THEN** 该 item 的 `available_seats` 为 3

#### Scenario: Room without seats
- **GIVEN** 一间自习室没有任何座位记录
- **WHEN** 客户端请求自习室列表
- **THEN** 该 item 的 `available_seats` 为 null

## ADDED Requirements

### Requirement: 自习室列表排序与数据展示
自习室列表页（`pages/booking/index.vue`）SHALL 提供"附近优先""空座优先""价格友好"三个排序选项，不再展示"安静环境"选项。"附近优先"按用户定位与房间坐标计算的直线距离升序排列，无距离数据的房间排在最后；"空座优先"按 `available_seats` 降序排列，缺失值排在最后；"价格友好"按 `min_price` 升序排列。列表卡片展示的标签、营业时间、空座数、距离 SHALL 以后端返回或定位计算的数据为准，后端未返回且无法计算时对应展示位置留空，不使用硬编码兜底文案。

#### Scenario: 排序选项不包含安静环境
- **WHEN** 用户进入自习室列表页
- **THEN** 排序 chips 仅包含"附近优先""空座优先""价格友好"，不包含"安静环境"

#### Scenario: 附近优先按距离升序
- **GIVEN** 用户已授权定位，列表中房间 A 距用户 500m、房间 B 距用户 2km
- **WHEN** 用户选择"附近优先"
- **THEN** 房间 A 排在房间 B 之前，卡片距离格显示对应距离文案

#### Scenario: 拒绝定位时附近优先保持原顺序
- **GIVEN** 用户拒绝定位授权
- **WHEN** 用户选择"附近优先"
- **THEN** 列表保持后端返回顺序，所有卡片距离格留空

#### Scenario: 空座优先按可用座位降序
- **GIVEN** 房间 A `available_seats=10`，房间 B `available_seats=3`，房间 C `available_seats=null`
- **WHEN** 用户选择"空座优先"
- **THEN** 排序为 A、B、C，房间 C 排在最后

#### Scenario: 后端未返回的字段留空
- **GIVEN** 某间房的 `tags` 为 null、`business_hours` 为 null
- **WHEN** 列表渲染该房间卡片
- **THEN** 标签行不渲染，营业格留空，不出现"在线选座""静音区""营业中"等硬编码文案
