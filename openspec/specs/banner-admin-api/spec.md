# banner-admin-api Specification

## Purpose
TBD - created by archiving change admin-banner-management. Update Purpose after archive.
## Requirements
### Requirement: 管理后台轮播图列表接口
系统 SHALL 提供 `GET /api/v1/admin/banners` 接口，返回轮播图分页列表（包含停用记录）。接口 SHALL 支持按关键词（匹配 `title` 或 `subtitle`）和启用状态（`is_active`）筛选。结果 MUST 按 `sort_order` 升序、`id` 升序排列。接口 MUST 经过 `banner:view` 权限校验。

#### Scenario: 分页查询轮播图列表
- **GIVEN** 管理员已登录并具有轮播图管理权限
- **WHEN** 管理员请求 `GET /api/v1/admin/banners?page=1&page_size=10`
- **THEN** 系统返回 HTTP 200
- **AND** 响应包含 `total`、`page`、`page_size`、`items`
- **AND** 每个 item 包含 `id`、`image_url`、`title`、`subtitle`、`cta_text`、`link_type`、`link_value`、`sort_order`、`is_active`、`created_at`、`updated_at`

#### Scenario: 按启用状态筛选
- **GIVEN** 系统同时存在启用和停用的轮播图
- **WHEN** 管理员请求 `GET /api/v1/admin/banners?is_active=false`
- **THEN** 响应 `items` 仅包含停用的轮播图

#### Scenario: 按关键词搜索
- **GIVEN** 系统存在标题包含「充值」的轮播图
- **WHEN** 管理员请求 `GET /api/v1/admin/banners?keyword=充值`
- **THEN** 响应 `items` 仅包含标题或副标题匹配的轮播图

#### Scenario: 无权限访问
- **GIVEN** 管理员无 `banner:view` 权限
- **WHEN** 请求 `GET /api/v1/admin/banners`
- **THEN** 系统返回 HTTP 403

### Requirement: 管理后台新增轮播图接口
系统 SHALL 提供 `POST /api/v1/admin/banners` 接口创建轮播图。必填字段为 `image_url` 和 `title`；`subtitle`、`cta_text`、`link_type`、`link_value`、`sort_order`、`is_active` 可选，`link_type` 默认为 `none`，`sort_order` 默认为 0，`is_active` 默认为 true。`link_type` MUST 属于 `none`/`page`/`room`/`url`/`claim_new_user_coupon`。接口 MUST 经过 `banner:create` 权限校验。

#### Scenario: 成功创建轮播图
- **GIVEN** 管理员具有 `banner:create` 权限
- **WHEN** 管理员提交 `{ "image_url": "https://cdn.example.com/a.jpg", "title": "新年活动", "sort_order": 1 }`
- **THEN** 系统返回 HTTP 201
- **AND** 创建的记录 `link_type` 为 `none`、`is_active` 为 true

#### Scenario: 缺少必填字段
- **WHEN** 管理员提交 `{ "title": "缺图片" }`
- **THEN** 系统返回 HTTP 422

#### Scenario: 非法 link_type
- **WHEN** 管理员提交 `link_type` 不在枚举范围内的数据
- **THEN** 系统返回 HTTP 422

### Requirement: 管理后台编辑轮播图接口
系统 SHALL 提供 `PUT /api/v1/admin/banners/{id}` 接口，对给定字段做部分更新。记录不存在时 MUST 返回 HTTP 404。接口 MUST 经过 `banner:update` 权限校验。

#### Scenario: 编辑轮播图
- **GIVEN** 系统存在 id 为 1 的轮播图
- **WHEN** 管理员提交 `{ "title": "新标题", "sort_order": 5 }`
- **THEN** 系统返回 HTTP 200，且该记录的 `title`、`sort_order` 已更新，其余字段保持不变

#### Scenario: 编辑不存在的轮播图
- **WHEN** 管理员请求 `PUT /api/v1/admin/banners/999`
- **THEN** 系统返回 HTTP 404

### Requirement: 管理后台轮播图上下架接口
系统 SHALL 提供 `PATCH /api/v1/admin/banners/{id}/status` 接口，接收 `{ "is_active": boolean }` 切换上架/下架状态。记录不存在时 MUST 返回 HTTP 404。接口 MUST 经过 `banner:status` 权限校验。

#### Scenario: 下架轮播图
- **GIVEN** 系统存在启用中的轮播图
- **WHEN** 管理员提交 `{ "is_active": false }`
- **THEN** 系统返回 HTTP 200，该记录 `is_active` 变为 false
- **AND** C 端 `GET /api/v1/banners` 不再返回该记录

#### Scenario: 无权限切换状态
- **GIVEN** 管理员无 `banner:status` 权限
- **WHEN** 请求上下架接口
- **THEN** 系统返回 HTTP 403

### Requirement: 管理后台删除轮播图接口
系统 SHALL 提供 `DELETE /api/v1/admin/banners/{id}` 接口删除轮播图，成功返回 HTTP 204。记录不存在时 MUST 返回 HTTP 404。接口 MUST 经过 `banner:delete` 权限校验。

#### Scenario: 删除轮播图
- **GIVEN** 系统存在 id 为 2 的轮播图
- **WHEN** 管理员请求 `DELETE /api/v1/admin/banners/2`
- **THEN** 系统返回 HTTP 204，记录被删除

#### Scenario: 删除不存在的轮播图
- **WHEN** 管理员请求 `DELETE /api/v1/admin/banners/999`
- **THEN** 系统返回 HTTP 404

### Requirement: 轮播图管理菜单与组件注册
系统 SHALL 在管理员菜单种子中注册「内容管理」目录与「轮播图管理」菜单（component 为 `/banner/list/index`），并提供 `banner:create`、`banner:update`、`banner:delete`、`banner:status` 四个按钮权限。`/banner/list/index` MUST 存在于后端组件白名单中。

#### Scenario: 种子执行后菜单可用
- **GIVEN** 已执行 `seed_admin`
- **WHEN** 超级管理员登录 br-admin
- **THEN** 侧边栏出现「内容管理 → 轮播图管理」入口并可打开页面

#### Scenario: 白名单校验通过
- **WHEN** 菜单设置接口收到 component 为 `/banner/list/index` 的节点
- **THEN** 白名单校验通过

