## Context

`banners` 表已存在（`app/models/banner.py`），C 端仅有 `GET /api/v1/banners`（仅启用项）。管理后台（br-admin）为动态路由 + RBAC 的 Naive UI 应用，管理接口统一在 `/api/v1/admin/*` 下并按 `资源:动作` 权限码校验。管理员数据范围（`created_by`）仅覆盖课程/活动/自习室/优惠券/教师，banner 不参与。

## Decisions

### 后端

- `app/schemas/banner.py` 新增：`BannerAdminResponse`（含 `is_active`、`created_at`、`updated_at`）、`BannerCreate`、`BannerUpdate`（全部可选）、`BannerStatusUpdate`、`BannerListResponse`（total/page/page_size/items）
- `link_type` 取值：`none` / `page` / `room` / `url` / `claim_new_user_coupon`（后两者与现有种子及 C 端跳转逻辑对齐），Pydantic `Literal` 校验
- `app/services/banner_service.py` 新增管理函数：`list_banners`（分页、keyword 匹配 title/subtitle、is_active 过滤，`sort_order` 升序 + `id` 升序）、`create_banner`、`update_banner`、`delete_banner`；保留现有 `list_active_banners`
- 新增 `app/api/routes/admin_banner.py`，前缀 `/api/v1/admin/banners`：
  - `GET ""`（`banner:view`）、`POST ""`（`banner:create`，201）、`PUT /{id}`（`banner:update`）、`PATCH /{id}/status`（`banner:status`）、`DELETE /{id}`（`banner:delete`，204）
  - 404 统一返回「轮播图不存在」
- `app/main.py` 注册 `admin_banner_router`
- `app/services/admin_menu_service.py` 的 `COMPONENT_WHITELIST` 增加 `/banner/list/index`
- `app/services/seed_admin.py` 新增菜单种子：目录「内容管理」(`banner:manage`, path `/content`, sort 58) + 菜单「轮播图管理」(`banner:view`, path `list`, name `BannerList`, component `/banner/list/index`, sort 59)；按钮种子 `banner:create/update/delete/status`

### 前端（br-admin）

- 新增 `src/api/banner/index.ts`：类型定义 + 列表/新增/编辑/上下架/删除 API；图片上传复用 `uploadImage(file, 'common')`
- 新增 `src/views/banner/list/index.vue`：`BasicTable` + `BasicForm` 搜索（keyword、is_active），参照 `views/coupon/list/index.vue` 的弹窗编辑模式
- 新增 `src/views/banner/list/columns.ts`：表格列（图片预览、标题、副标题、跳转类型、排序、状态、更新时间、操作）
- 新增 `src/views/banner/list/BannerEditModal.vue`：新建/编辑弹窗，图片上传 + 预览、标题必填、副标题、CTA 文案、跳转类型与跳转值联动、排序、启停开关
- 操作列：编辑、下架/上架（`banner:status`）、删除（确认后调用），按钮通过 `v-permission` / `auth` 控制
- `src/router/icons.ts` 注册 `PictureOutlined`（`@vicons/antd`）用于菜单图标

## Risks / Trade-offs

- `link_type=room` 为 spec 预留值，C 端当前未实现对应跳转；管理端仍允许配置，不做额外拦截
- 菜单依赖 DB 种子生效：部署后需执行 `python -m app.services.seed_admin`（幂等）
- 无 schema 变更，回滚仅需还原代码；种子残留可通过删除 `banner:` 前缀记录处理
