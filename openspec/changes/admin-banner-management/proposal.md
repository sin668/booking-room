## Why

首页轮播图数据（`banners` 表）目前只能通过种子数据和数据库直改维护，运营无法在管理后台自助管理。需要提供管理员可视化入口，支持轮播图的列表查看、新增/编辑、上架/下架与删除。

## What Changes

- br-server 新增管理员 banner 管理 API：分页列表（含停用）、新增、编辑、上下架、删除，全部经过 RBAC 权限校验
- br-server 新增菜单种子「内容管理 → 轮播图管理」及按钮权限（`banner:view/create/update/delete/status`），组件白名单登记 `/banner/list/index`
- br-admin 新增轮播图管理页面：搜索/筛选、列表（图片预览、标题、跳转类型、排序、状态）、新增/编辑弹窗（含图片上传）、下架/上架、删除
- br-server 为 banner 管理服务补充单元测试
- 无数据库 schema 变更，复用现有 `banners` 表

## Capabilities

### New Capabilities

- `banner-admin-api`: 管理员 banner 管理接口（列表/新增/编辑/上下架/删除）与权限、菜单种子约定
- `banner-admin-ui`: br-admin 轮播图管理页面（菜单入口、列表、编辑弹窗、操作按钮）

### Modified Capabilities

（无。C 端 `GET /api/v1/banners` 行为不变，`banner-management` 主 spec 不改动）

## Impact

- 模块范围：br-server（schemas / services / api routes / main / seed_admin / admin_menu_service）、br-admin（api / views / router icons）
- API：新增 `/api/v1/admin/banners` 系列接口；C 端接口不变
- 数据库：无迁移、无 schema 变更；`banners` 表无 `created_by`，不参与管理员数据范围过滤
- 回滚方案：还原对应代码提交；如已执行 seed，可删除新增的菜单/按钮记录（`permission_code` 以 `banner:` 开头）或直接重新执行旧版 `seed_admin`。无数据破坏风险
