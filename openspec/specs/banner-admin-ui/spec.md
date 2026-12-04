# banner-admin-ui Specification

## Purpose
TBD - created by archiving change admin-banner-management. Update Purpose after archive.
## Requirements
### Requirement: 轮播图管理页面入口
br-admin SHALL 提供「内容管理 → 轮播图管理」菜单入口，路由组件为 `views/banner/list/index.vue`（动态路由 component `/banner/list/index`），菜单受 `banner:view` 权限控制。

#### Scenario: 打开轮播图管理页面
- **GIVEN** 超级管理员已登录
- **WHEN** 点击侧边栏「内容管理 → 轮播图管理」
- **THEN** 打开轮播图列表页面，展示搜索区与数据表格

### Requirement: 轮播图列表展示
列表页 SHALL 以分页表格展示轮播图，列包括：图片预览、标题、副标题、跳转类型、排序值、启用状态、更新时间、操作。页面 SHALL 支持按关键词（标题/副标题）和启用状态筛选。

#### Scenario: 默认加载列表
- **GIVEN** 数据库中已有轮播图
- **WHEN** 页面加载完成
- **THEN** 表格展示当前页轮播图，图片列渲染缩略图，状态列以标签显示启用/停用

#### Scenario: 状态筛选
- **WHEN** 管理员在状态筛选选择「停用」并查询
- **THEN** 表格仅展示停用的轮播图

### Requirement: 新增与编辑轮播图弹窗
列表页 SHALL 提供「新建轮播图」按钮（`banner:create` 权限）与每行「编辑」操作（`banner:update` 权限），点击后打开表单弹窗。弹窗字段 SHALL 包括：图片上传（必填，支持预览）、标题（必填）、副标题、CTA 文案、跳转类型（无跳转/页面路径/自习室/外部链接/领取新人券）、跳转值（跳转类型为 `none` 之外时填写）、排序值、启用开关。

#### Scenario: 新建轮播图
- **GIVEN** 管理员具有 `banner:create` 权限
- **WHEN** 填写图片与标题并提交
- **THEN** 调用新增接口成功后关闭弹窗、刷新列表并提示成功

#### Scenario: 编辑轮播图回填
- **GIVEN** 列表中存在轮播图
- **WHEN** 点击该行「编辑」
- **THEN** 弹窗回填该记录全部字段，提交后调用编辑接口并刷新列表

#### Scenario: 表单校验
- **WHEN** 未上传图片或未填写标题即提交
- **THEN** 表单展示校验错误且不发起请求

### Requirement: 上架/下架与删除操作
列表操作列 SHALL 提供「下架/上架」操作（`banner:status` 权限，依据当前状态切换）与「删除」操作（`banner:delete` 权限，删除前需二次确认）。

#### Scenario: 下架轮播图
- **GIVEN** 轮播图当前为启用状态
- **WHEN** 管理员点击「下架」
- **THEN** 调用状态接口后该行状态变为停用

#### Scenario: 删除轮播图
- **GIVEN** 管理员具有 `banner:delete` 权限
- **WHEN** 点击「删除」并在确认弹窗确认
- **THEN** 调用删除接口成功后刷新列表并提示成功

#### Scenario: 无权限隐藏操作
- **GIVEN** 管理员无对应按钮权限
- **THEN** 相关按钮/操作不可见（后端仍强制校验）

