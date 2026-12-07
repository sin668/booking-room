## Purpose
定义 br-admin 活动管理页面能力，包括活动列表、创建编辑弹窗、富文本正文编辑、关联卡券配置、删除确认、上下架提示和菜单入口，确保运营人员可以安全发布活动和卡券。
## Requirements
### Requirement: Activity list page
系统 SHALL 在 br-admin 中提供活动管理列表页，路径为 `/activity/list`，展示所有活动数据，支持搜索、筛选和分页。

#### Scenario: Display activity list
- **WHEN** 管理员访问活动管理页面
- **THEN** 页面以表格形式展示活动列表，包含列：标题、描述（截断显示）、封面图（缩略图）、参与人数、排序值、状态（上架/下架标签）、创建时间、操作

#### Scenario: Search by keyword
- **WHEN** 管理员在搜索框输入关键词并点击搜索
- **THEN** 表格仅显示标题或描述中包含关键词的活动

#### Scenario: Filter by status
- **WHEN** 管理员选择状态筛选（全部/已上架/已下架）
- **THEN** 表格仅显示对应状态的活动

#### Scenario: Pagination
- **WHEN** 活动数量超过每页显示数量
- **THEN** 表格底部显示分页器，支持切换页码和调整每页数量

### Requirement: Activity create/edit modal
系统 SHALL 提供活动编辑弹窗（Modal），支持新建和编辑活动，包含表单字段：标题（必填）、描述（可选文本域）、封面图（图片上传组件，调用统一 OSS 图片上传接口）、参与人数（可选数字）、排序值（可选数字）、是否上架（开关）。封面图上传成功后 SHALL 将返回的 OSS URL 写入 `cover_image` 字段并展示预览；上传失败时 SHALL 保持原值并提示失败。

#### Scenario: Open create modal
- **WHEN** 管理员点击"新建活动"按钮
- **THEN** 弹出编辑弹窗，表单为空，标题为"新建活动"

#### Scenario: Open edit modal
- **WHEN** 管理员点击某活动的"编辑"操作
- **THEN** 弹出编辑弹窗，表单预填充该活动的当前数据，标题为"编辑活动"

#### Scenario: Submit create form
- **WHEN** 管理员填写表单并点击提交
- **THEN** 调用创建 API，成功后关闭弹窗并刷新列表

#### Scenario: Submit edit form
- **WHEN** 管理员修改表单数据并点击提交
- **THEN** 调用更新 API，成功后关闭弹窗并刷新列表

#### Scenario: Form validation
- **WHEN** 管理员未填写标题直接提交
- **THEN** 表单显示"标题不能为空"校验提示，不提交请求

#### Scenario: Upload activity cover to OSS
- **GIVEN** 管理员打开活动编辑弹窗
- **WHEN** 管理员通过封面图上传组件选择图片
- **THEN** br-admin 调用共享上传 API 客户端
- **AND** 上传请求使用 `activity-cover` scope，图片大小不得超过 5MB
- **AND** 后端返回 OSS 图片 URL
- **AND** 表单 `cover_image` 更新为该 URL
- **AND** 弹窗展示该 OSS URL 的图片预览

#### Scenario: Activity cover upload failure
- **GIVEN** 管理员打开活动编辑弹窗且已有封面图
- **WHEN** 管理员选择新图片但上传失败
- **THEN** 页面展示上传失败提示
- **AND** 表单 `cover_image` 保持原封面 URL

### Requirement: Activity delete confirmation
系统 SHALL 在管理员点击删除按钮时弹出确认对话框，确认后执行删除操作。

#### Scenario: Confirm delete
- **WHEN** 管理员点击"删除"按钮并在确认对话框中点击确认
- **THEN** 调用删除 API，成功后刷新列表

#### Scenario: Cancel delete
- **WHEN** 管理员点击"删除"按钮但在确认对话框中点击取消
- **THEN** 关闭对话框，不执行删除操作

### Requirement: Activity status toggle
系统 SHALL 在活动列表的操作列提供状态切换功能，允许管理员快速上架或下架活动。

#### Scenario: Toggle to active
- **WHEN** 管理员点击已下架活动的"上架"按钮
- **THEN** 调用状态切换 API，成功后该活动状态更新为"已上架"，列表刷新

#### Scenario: Toggle to inactive
- **WHEN** 管理员点击已上架活动的"下架"按钮
- **THEN** 调用状态切换 API，成功后该活动状态更新为"已下架"，列表刷新

### Requirement: Activity admin menu entry
系统 SHALL 在 br-admin 侧边栏菜单中添加"活动管理"菜单项，图标使用日历图标。

#### Scenario: Menu visibility
- **WHEN** 管理员登录 br-admin
- **THEN** 侧边栏显示"活动管理"菜单项，点击后跳转到 `/activity/list`

### Requirement: 活动表单富文本正文编辑
br-admin SHALL 在活动创建和编辑表单中提供活动详情富文本编辑能力，用于维护活动规则、图文说明和使用须知。富文本编辑器 SHALL 支持基础排版、字体颜色、图片、链接、列表和强调样式。插入图片时 SHALL 通过统一 OSS 上传接口上传，上传成功后以返回的 https URL 插入正文并可直接预览；系统 MUST NOT 将 base64 或 blob 形式的图片数据写入 `content_html`。

#### Scenario: 编辑活动详情富文本
- **GIVEN** 管理员打开活动创建或编辑表单
- **WHEN** 管理员在富文本编辑区域输入图文内容并提交
- **THEN** 页面将富文本正文作为 `content_html` 提交给后端
- **AND** 保存成功后再次打开编辑表单可回显该正文

#### Scenario: 富文本正文为空
- **GIVEN** 管理员创建普通活动
- **WHEN** 管理员未填写富文本正文并提交
- **THEN** 页面允许保存活动
- **AND** 小程序活动详情页不展示空正文区域

#### Scenario: 富文本插入图片上传 OSS
- **GIVEN** 管理员打开活动编辑表单
- **WHEN** 管理员点击富文本工具栏图片按钮并选择一张图片
- **THEN** 页面调用统一 OSS 图片上传接口上传该图片
- **AND** 上传成功后编辑器在光标处插入 OSS 返回的 https 图片 URL
- **AND** 编辑器内即时展示该图片
- **AND** 提交后后端保存的 `content_html` 包含该 https 图片地址

#### Scenario: 富文本图片上传失败
- **GIVEN** 管理员打开活动编辑表单
- **WHEN** 管理员通过图片按钮选择图片但上传失败
- **THEN** 页面展示上传失败提示
- **AND** 编辑器不插入任何图片内容

#### Scenario: 设置字体颜色
- **GIVEN** 管理员打开活动编辑表单
- **WHEN** 管理员选中文本并通过工具栏设置字体颜色
- **THEN** 编辑器内选中文本以所选颜色展示
- **AND** 提交后保存的 `content_html` 保留对应颜色样式

### Requirement: 活动表单关联卡券配置
br-admin SHALL 在活动创建和编辑表单中提供关联卡券配置区域，支持添加、删除、启停和排序活动卡券配置。卡券模板 SHALL 通过卡券选择器选择（支持搜索和预览卡券信息），而非手动输入卡券 ID。选中卡券后 SHALL 自动回显卡券类型、优惠规则和有效期等只读信息。

#### Scenario: 新增活动卡券配置
- **GIVEN** 管理员打开活动创建或编辑表单
- **WHEN** 管理员点击新增卡券配置
- **THEN** 页面新增一组卡券配置表单项
- **AND** 卡券模板字段显示为选择器，支持搜索卡券名称
- **AND** 管理员选中卡券后自动回显卡券类型、优惠规则和有效期

#### Scenario: 卡券选择器搜索
- **GIVEN** 管理员打开卡券选择器
- **WHEN** 管理员输入关键词搜索
- **THEN** 选择器展示名称匹配的启用卡券列表
- **AND** 每个选项展示卡券名称、类型和优惠规则

#### Scenario: 选择已关联的卡券提示
- **GIVEN** 当前活动已关联某卡券
- **WHEN** 管理员在卡券选择器中选择同一卡券
- **THEN** 页面提示该卡券已被当前活动关联

#### Scenario: 表单校验必填字段
- **GIVEN** 管理员新增了一组活动卡券配置
- **WHEN** 管理员未选择卡券模板或未填写总库存直接提交
- **THEN** 页面显示字段校验提示
- **AND** 不提交保存请求

#### Scenario: 未关联卡券时不显示卡券配置区域
- **GIVEN** 管理员打开活动创建表单且未添加任何卡券配置
- **WHEN** 查看活动表单
- **THEN** 卡券配置区域不展开或显示为折叠状态
- **AND** 不影响活动其他字段的正常提交

### Requirement: 活动列表卡券状态提示
br-admin SHALL 在活动列表中展示活动是否关联卡券，以及关联卡券数量和领取概况。

#### Scenario: 活动存在关联卡券
- **GIVEN** 活动关联了 3 个活动卡券
- **WHEN** 管理员查看活动列表
- **THEN** 该活动行展示卡券数量
- **AND** 展示已领取数量汇总

### Requirement: 发布活动时提示卡券同步发布
br-admin SHALL 在管理员发布包含启用卡券配置的活动时提示“将同步展示关联卡券”。发布失败时 SHALL 展示后端返回的校验原因。

#### Scenario: 发布包含卡券的活动
- **GIVEN** 活动包含启用的活动卡券配置
- **WHEN** 管理员点击上架
- **THEN** 页面展示同步发布关联卡券的确认提示
- **AND** 管理员确认后调用状态切换接口

#### Scenario: 卡券配置无效导致发布失败
- **GIVEN** 后端返回卡券配置校验错误
- **WHEN** 管理员发布活动
- **THEN** 页面展示错误原因
- **AND** 活动列表刷新后仍显示原状态

### Requirement: 活动表单活动条件配置
br-admin SHALL 在活动创建和编辑页"基本信息"区块提供"活动条件"配置，包含条件类型选择与条件数值输入。条件类型 SHALL 提供：无限制（`none`）、连续打卡（`consecutive_checkin`）、累计打卡（`total_checkin`）、连续学习-天数（`consecutive_study_days`）、累计学习-时长（`total_study_hours`）。选择非"无限制"类型时，页面 MUST 展示条件数值输入框，并按类型标注单位（打卡为次/天、学习天数为天、学习时长为小时）。条件数值 MUST 为大于等于 1 的整数，未填写时 MUST 阻止提交并提示。

#### Scenario: 默认选择无限制
- **WHEN** 管理员打开新建活动表单
- **THEN** "活动条件"默认显示"无限制"
- **AND** 不展示条件数值输入框

#### Scenario: 选择连续打卡显示次数输入
- **GIVEN** 管理员打开活动编辑表单
- **WHEN** 管理员将活动条件切换为"连续打卡"
- **THEN** 页面展示条件数值输入框，并提示单位为次
- **AND** 页面可输入"连续打卡 N 次"

#### Scenario: 提交活动条件
- **GIVEN** 管理员选择"累计学习-时长"并填写 24
- **WHEN** 管理员提交保存活动
- **THEN** 保存请求包含 `condition_type=total_study_hours`、`condition_value=24`
- **AND** 保存成功后再次打开编辑页回显该条件

#### Scenario: 条件数值缺失阻止提交
- **GIVEN** 管理员将活动条件切换为"连续学习"但未填写天数
- **WHEN** 管理员点击保存
- **THEN** 页面显示条件数值校验提示
- **AND** 不提交保存请求

#### Scenario: 编辑页回显已有活动条件
- **GIVEN** 活动已配置 `condition_type=total_checkin`、`condition_value=20`
- **WHEN** 管理员打开该活动编辑页
- **THEN** "活动条件"显示"累计打卡"
- **AND** 条件数值输入框显示 20

