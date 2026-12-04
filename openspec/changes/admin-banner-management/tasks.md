## 1. 后端接口

- [x] 1.1 扩展 `br-server/app/schemas/banner.py`：新增 `BannerAdminResponse`、`BannerCreate`、`BannerUpdate`、`BannerStatusUpdate`、`BannerListResponse`
- [x] 1.2 扩展 `br-server/app/services/banner_service.py`：新增 `list_banners`（分页/关键词/状态过滤）、`create_banner`、`update_banner`、`delete_banner`
- [x] 1.3 新增 `br-server/app/api/routes/admin_banner.py`（`/api/v1/admin/banners`，RBAC 权限码 banner:view/create/update/status/delete），并在 `br-server/app/main.py` 注册
- [x] 1.4 扩展 `br-server/tests/test_banner_service.py`：覆盖管理列表/创建/更新/删除

## 2. 菜单与权限

- [x] 2.1 `br-server/app/services/admin_menu_service.py` 的 `COMPONENT_WHITELIST` 登记 `/banner/list/index`
- [x] 2.2 `br-server/app/services/seed_admin.py` 新增「内容管理」目录、「轮播图管理」菜单与 `banner:create/update/delete/status` 按钮种子

## 3. br-admin 前端

- [ ] 3.1 新增 `br-admin/src/api/banner/index.ts`：类型定义与列表/新增/编辑/上下架/删除接口
- [ ] 3.2 新增 `br-admin/src/views/banner/list/columns.ts`：表格列与跳转类型映射
- [ ] 3.3 新增 `br-admin/src/views/banner/list/BannerEditModal.vue`：新建/编辑弹窗（图片上传、字段校验）
- [ ] 3.4 新增 `br-admin/src/views/banner/list/index.vue`：搜索 + 列表 + 操作列
- [ ] 3.5 `br-admin/src/router/icons.ts` 注册 `PictureOutlined` 图标

## 4. 验证

- [ ] 4.1 运行 br-server banner 相关 pytest 全部通过
- [ ] 4.2 运行 br-admin 构建通过
- [ ] 4.3 本地手动验证：列表查询、新增、编辑、下架/上架、删除
