# Tasks

- [x] 1. 后端：自习室列表接口返回 available_seats
  - [x] 1.1 `StudyRoomResponse` 增加 `available_seats: int | None = None`
  - [x] 1.2 `list_study_rooms` 按本页 room_ids 分组统计 `Seat.status == "available"` 数量并填充
- [x] 2. 后端：培训室列表接口返回 tags
  - [x] 2.1 `TrainingRoomResponse` 增加 `tags: list[str] | None = None`
- [x] 3. 前端：自习室/综合室列表（pages/booking/index.vue）
  - [x] 3.1 排序 chips 移除"安静环境"，实现附近优先（定位距离升序）/空座优先（available_seats 降序）/价格友好（min_price 升序）
  - [x] 3.2 卡片字段（标签/营业/座位/距离）全部来自后端，缺失留空，移除硬编码兜底
- [x] 4. 前端：培训室/综合室列表（pages/training/index.vue）
  - [x] 4.1 标签与评分改用后端字段，缺失留空，移除 ROOM_TAG_POOL 与 5.0 兜底
- [x] 5. 验证：br-server 相关 pytest 通过；br-app 构建通过
