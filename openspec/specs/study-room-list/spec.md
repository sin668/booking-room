## Purpose

自习室列表 API 与自习室/综合室列表展示规范：定义列表响应字段（含可用座位数）、城市过滤口径，以及列表排序选项与"数据以后端为准、缺失留空"的卡片展示口径。
## Requirements
### Requirement: List study rooms API
系统 SHALL 提供 `GET /api/v1/rooms/` 接口，返回自习室分页列表。支持查询参数 `page`（默认 1）、`page_size`（默认 10，最大 50）、`city_id`（可选，整数，按城市过滤）。仅返回 `status=open` 的自习室。当 `city_id` 为空时返回全部城市的自习室。

#### Scenario: Successful list request with default pagination
- **WHEN** 客户端发送 `GET /api/v1/rooms/` 不带查询参数
- **THEN** 返回 HTTP 200，响应包含 `items`（自习室数组）和 `total`、`page`、`page_size` 字段，`page_size` 默认为 10，返回全部城市的自习室

#### Scenario: List request with custom page size
- **WHEN** 客户端发送 `GET /api/v1/rooms/?page=2&page_size=5`
- **THEN** 返回 HTTP 200，`page` 为 2，`page_size` 为 5，`items` 包含第 2 页的 5 条记录

#### Scenario: Page size exceeds maximum
- **WHEN** 客户端发送 `GET /api/v1/rooms/?page_size=100`
- **THEN** 返回 HTTP 200，`page_size` 被限制为最大值 50

#### Scenario: Filter rooms by city
- **WHEN** 客户端发送 `GET /api/v1/rooms/?city_id=1`
- **THEN** 返回 HTTP 200，`items` 仅包含 `city_id=1` 的自习室

#### Scenario: Filter by non-existent city
- **WHEN** 客户端发送 `GET /api/v1/rooms/?city_id=999`（不存在或 inactive 的城市）
- **THEN** 返回 HTTP 200，`items` 为空数组，`total` 为 0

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

### Requirement: Study room database model
系统 SHALL 创建 `study_rooms` 表，包含字段：`id`（主键，自增）、`name`（VARCHAR，非空）、`description`（TEXT，可空）、`cover_image`（VARCHAR，可空）、`address`（VARCHAR，非空）、`city_id`（INTEGER，可空，外键关联 cities.id）、`business_hours`（VARCHAR，可空）、`status`（VARCHAR，默认 "open"，枚举值 "open"/"closed"）、`min_price`（DECIMAL(10,2)，默认 0）、`created_at`、`updated_at`。

#### Scenario: Create study room record
- **WHEN** 向 `study_rooms` 表插入一条记录，`name="安静自习室"`，`address="北京市海淀区"`，`min_price=15.00`
- **THEN** 记录成功创建，`id` 自增，`status` 默认为 "open"，`created_at` 和 `updated_at` 自动填充

### Requirement: Homepage study room list
首页（`pages/index/index.vue`）自习室列表 SHALL 按当前选中城市过滤。页面顶部 SHALL 显示城市选择器（与预约页一致），点击可跳转城市选择页。切换城市后列表自动刷新。

#### Scenario: Display homepage with city filter
- **WHEN** 用户进入首页
- **THEN** 首页顶部显示当前城市名，自习室列表按当前城市过滤

#### Scenario: Switch city from homepage
- **WHEN** 用户在首页点击城市名并选择新城市
- **THEN** 返回首页后城市名更新，自习室列表按新城市刷新

#### Scenario: Homepage without city selection
- **WHEN** 用户首次使用，无本地存储的城市偏好
- **THEN** 首页使用默认城市（服务端 sort_order 最小的 active 城市），自习室列表按默认城市过滤

### Requirement: Store detail page
系统 SHALL 提供门店详情页（`pages/booking/detail.vue`）。页面包含：顶部封面大图、门店名称和营业状态标签、评分、地址（含距离）、营业时间、区域标签、环境照片横向滚动列表、座位概况统计卡片（总座位/可用/已占/维护中）、底部固定栏（收藏按钮 + "立即预约"按钮）。地址前 SHALL 显示城市名称（当 `city_name` 不为空时）。详情页统计条按房型展示：自习室为"评分 / 空座率 / 起步价"，培训室为"评分 / 课程（已预订）/ 起步价"，综合室为"评分 / 空座率 / 课程（已预订）/ 起步价"；"课程（已预订）"的值显示为"N课时"（N 为该房间待开始、进行中和已完成课程订单的课时总数）。

#### Scenario: 培训室详情统计条
- **GIVEN** 培训室 `booked_lesson_count=23`
- **WHEN** 用户进入该培训室详情页
- **THEN** 统计条展示"评分""23课时 课程（已预订）""起步价"，不展示空座率

#### Scenario: 综合室详情统计条
- **GIVEN** 综合室 `booked_lesson_count=7`
- **WHEN** 用户进入该综合室详情页
- **THEN** 统计条展示"评分""空座率""7课时 课程（已预订）""起步价"

#### Scenario: 自习室详情统计条
- **WHEN** 用户进入自习室详情页
- **THEN** 统计条展示"评分""空座率""起步价"，不展示课程已预订

#### Scenario: Display store detail with city
- **WHEN** 用户进入详情页，自习室关联了城市
- **THEN** 地址显示为"茂名市 茂南区油城三路88号"格式（城市名 + 地址）

#### Scenario: Display store detail without city
- **WHEN** 用户进入详情页，自习室未关联城市（`city_name` 为 null）
- **THEN** 地址仅显示原始 address 字段内容，不添加城市名前缀

### Requirement: 自习室列表排序与数据展示
自习室列表页（`pages/booking/index.vue`）SHALL 提供"附近优先""空座优先""价格友好"三个排序选项，不再展示"安静环境"选项。"附近优先"按用户定位与房间坐标计算的直线距离升序排列，无距离数据的房间排在最后；"空座优先"按 `available_seats` 降序排列，缺失值排在最后；"价格友好"按 `min_price` 升序排列。列表卡片展示的标签、评分、空座数、距离 SHALL 以后端返回或定位计算的数据为准，后端未返回且无法计算时对应展示位置留空，不使用硬编码兜底文案；评分缺失或为 0 时默认展示 5.0。卡片名称右侧 SHALL 展示营业状态标签（`status=open` 显示"营业中"，否则显示"休息中"），地址字号与培训室列表地址保持一致。

#### Scenario: 名称右侧展示营业状态
- **GIVEN** 某自习室 `status=open`
- **WHEN** 列表渲染该房间卡片
- **THEN** 名称右侧展示"营业中"标签；`status` 非 open 时展示"休息中"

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
- **GIVEN** 某间房的 `tags` 为 null、`available_seats` 为 null
- **WHEN** 列表渲染该房间卡片
- **THEN** 标签行不渲染，座位格留空，不出现"在线选座""静音区""营业中"等硬编码文案

#### Scenario: 评分缺失时默认 5.0
- **GIVEN** 某间房的 `rating` 为 null 或 0
- **WHEN** 列表渲染该房间卡片
- **THEN** 评分格显示星标与 5.0

