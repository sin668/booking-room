## Why

运营活动目前对所有人无条件发券，无法激励用户持续签到与学习；同时活动编辑页富文本编辑器插入图片时使用 base64，被后端富文本清洗器按 URL 安全策略剥离，保存后图片消失，且工具栏缺少字体颜色，运营无法正常编排图文活动内容。

## What Changes

- `activities` 表新增 `condition_type`（活动条件类型，默认 `none`）与 `condition_value`（条件数值，可空）字段。
- 管理端活动创建/更新/详情接口支持活动条件字段；条件类型非"无限制"时，条件数值必填且为正整数。
- 用户端活动详情接口返回活动条件类型、条件数值、当前用户进度值与是否达成条件。
- 用户端活动领券接口增加活动条件校验：未达成条件时拒绝领取并返回可读错误。
- br-admin 活动编辑页"基本信息"区块新增"活动条件"：五种类型选择 + 条件数值输入（按类型展示对应单位）。
- br-app 活动详情页"活动卡券"区块：当前用户未达成条件时领取按钮置灰，卡券上方展示提示文案，点击跳转签到打卡页（打卡类）或学习记录页（学习类）。
- br-admin 活动编辑页富文本编辑器：图片按钮改为上传阿里 OSS 后插入返回的 https URL；工具栏新增字体颜色。
- 非 BREAKING：新字段带默认值，存量活动默认"无限制"，行为与现状一致。

## Capabilities

### New Capabilities

（无新增 capability，本次全部为现有能力的行为扩展。）

### Modified Capabilities

- `activity-admin-api`: 活动创建/更新/响应 schema 增加活动条件字段与校验。
- `activity-admin-ui`: 活动编辑页新增活动条件配置；富文本编辑器支持 OSS 图片上传与字体颜色。
- `activity-list`: 活动数据模型与用户端活动详情 API 增加活动条件及用户进度评估；领券 API 增加条件校验；活动详情页新增条件提示与跳转。
- `activity-coupon-campaign`: 活动领券校验规则扩展活动条件。

## Impact

**模块范围**

| 模块 | 影响 |
| --- | --- |
| br-server | `models/activity.py`、`schemas/activity.py`、`services/activity_service.py`、新增活动条件评估服务、`api/routes/activity.py` 错误映射、alembic 迁移（新增两列） |
| br-admin | `src/views/activity/list/edit.vue`（活动条件区块、富文本工具栏与图片上传）、`src/api/activity` 类型 |
| br-app | `src/pages-sub/activity/detail.vue`（领取按钮置灰、条件提示与跳转） |

**依赖**：复用现有 `POST /api/v1/admin/upload/` OSS 上传接口与已安装的 `@vueup/vue-quill`（Quill 1.3.7），不新增依赖。

**数据**：`activities` 表新增两列，存量数据默认 `condition_type='none'`，不影响既有活动与卡券领取。

**回滚方案**：回滚前后端代码后执行 `alembic downgrade` 删除 `condition_type`/`condition_value` 两列；因默认值为"无限制"，回滚前已产生的条件配置仅丢失门槛限制，不影响活动与卡券数据完整性。
