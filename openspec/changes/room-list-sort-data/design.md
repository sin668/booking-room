# 设计说明

## 后端

### 自习室列表新增 available_seats

- `StudyRoomResponse` 增加 `available_seats: int | None = None`（无座位数据时为 null）。
- `list_study_rooms` 在分页查询后，对本页 room_ids 做一次分组统计：

```python
select(Seat.room_id, func.count())
  .where(Seat.room_id.in_(room_ids), Seat.status == "available")
  .group_by(Seat.room_id)
```

- 组装 item 时按 room_id 填充；没有座位记录的房间为 null。
- 详情接口 `get_study_room` 不改动（详情页已有独立座位统计接口）。

### 培训室列表新增 tags

- `TrainingRoomResponse` 增加 `tags: list[str] | None = None`，`model_validate(room)` 经 `from_attributes` 自动透传 `study_rooms.tags`，service 层无需改动。

## 前端（br-app）

### pages/booking/index.vue（自习室/综合室列表）

- `FILTERS` 移除 `quiet`，保留 `nearby`/`available`/`price`。
- 页面加载及城市切换后调用一次 `uni.getLocation({ type: 'gcj02' })` 缓存用户坐标（与详情页同模式；失败/拒绝则坐标为 null）。
- 距离：用已有 `haversineDistance` + `formatDistance`（`utils/distance.js`）按房间 `latitude/longitude` 计算；无坐标或无定位时该格子留空。
- `displayedRooms`：
  - `nearby`：按计算距离升序，无距离的房间排最后（稳定顺序）；
  - `available`：按后端 `available_seats` 降序，缺失（null）排最后；
  - `price`：`min_price` 升序（已有逻辑保留）。
- 卡片字段全部来自后端：标签用 `room.tags`（无则整行不渲染）、营业用 `business_hours`（无则留空）、座位用 `available_seats`（无则留空）、距离用上述计算值（无则留空）。
- 移除硬编码兜底：`'在线选座'/'静音区'/'高性价比'/'环境优选'` 标签、`'附近'/'门店'` 距离、`'可选座'` 座位、`'营业中'/'休息中'` 营业兜底。
- 封面图保留 `REAL_ROOM_COVERS` 兜底（资源兜底，非数据字段）。

### pages/training/index.vue（培训室/综合室列表）

- `roomTags` 仅使用后端 `room.tags`，数组为空/缺失时标签行不渲染；移除 `ROOM_TAG_POOL` 轮询兜底。
- 评分展示后端 `rating` 原值，`rating` 缺失时留空；移除 `'5.0'` 硬编码兜底。

## 验收

- br-server 相关 pytest 通过。
- br-app 构建通过（`pnpm build:h5` 或项目既有构建命令）。
