## MODIFIED Requirements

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

## ADDED Requirements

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
