## Purpose
定义用户端热门活动能力，包括公开活动列表 API、活动详情 API、活动领券 API、响应结构和活动基础数据模型，确保小程序首页与活动详情页可以稳定展示活动内容。
## Requirements
### Requirement: List activities API
系统 SHALL 提供 `GET /api/v1/activities/` 接口，返回热门活动列表。仅返回 `is_active=true` 的活动，按 `sort_order` 升序排列。无需分页（活动数量有限，全量返回）。

#### Scenario: Successful activities request
- **WHEN** 客户端发送 `GET /api/v1/activities/`
- **THEN** 返回 HTTP 200，响应为活动数组，仅包含 `is_active=true` 的记录，按 `sort_order` 升序

#### Scenario: No active activities
- **WHEN** 数据库中无 `is_active=true` 的活动
- **THEN** 返回 HTTP 200，响应为空数组 `[]`

#### Scenario: Admin deactivates activity
- **WHEN** 管理员通过管理端将某活动的 `is_active` 设为 false
- **THEN** 小程序端 `GET /api/v1/activities/` 不再返回该活动

### Requirement: Activity response schema
活动列表响应中每个 item SHALL 包含以下字段：`id`（整数）、`title`（字符串，活动标题）、`description`（字符串，活动描述）、`cover_image`（字符串 URL）、`participant_count`（整数，参与人数展示值）。

#### Scenario: Response field validation
- **WHEN** 客户端请求活动列表
- **THEN** 每个 item 包含 `id`、`title`、`description`、`cover_image`、`participant_count` 字段，类型符合规范

### Requirement: Activity database model
系统 SHALL 创建 `activities` 表，包含字段：`id`（主键，自增）、`title`（VARCHAR，非空）、`description`（VARCHAR，可空）、`cover_image`（VARCHAR，可空）、`participant_count`（整数，默认 0，展示用参与人数）、`sort_order`（整数，默认 0）、`is_active`（布尔，默认 true）、`condition_type`（VARCHAR(32)，非空，默认 `none`，活动条件类型）、`condition_value`（整数，可空，活动条件数值）、`created_at`、`updated_at`。

#### Scenario: Create activity record
- **WHEN** 向 `activities` 表插入一条记录，`title="沉浸式学习挑战赛"`，`description="累计学习24小时赢好礼"`，`participant_count=326`
- **THEN** 记录成功创建，`is_active` 默认为 true，`participant_count` 为 326

#### Scenario: 新活动默认无限制条件
- **WHEN** 创建一条未指定活动条件的记录
- **THEN** `condition_type` 为 `none`，`condition_value` 为 null

### Requirement: 用户端活动详情 API
系统 SHALL 提供 `GET /api/v1/activities/{activity_id}/` 接口，返回已上架活动详情。响应 SHALL 包含活动基础字段、清洗后的活动富文本正文、活动条件信息（`condition_type`、`condition_value`）和活动卡券列表。当请求携带有效登录态时，响应 SHALL 额外返回当前用户的条件进度 `condition_progress` 与是否达成 `condition_met`；未登录或活动无限制条件时，`condition_progress` 与 `condition_met` 返回 null。

#### Scenario: 查询已上架活动详情
- **GIVEN** 活动已上架
- **WHEN** 客户端请求 `GET /api/v1/activities/1/`
- **THEN** 系统返回 HTTP 200
- **AND** 响应包含活动标题、描述、封面、参与人数、`content_html` 和 `activity_coupons`

#### Scenario: 活动详情返回安全富文本
- **GIVEN** 活动存在富文本正文
- **WHEN** 客户端请求活动详情
- **THEN** 系统返回清洗后的 `content_html`
- **AND** 响应不包含可执行脚本或事件属性

#### Scenario: 查询不存在的活动
- **GIVEN** 活动 ID 不存在
- **WHEN** 客户端请求 `GET /api/v1/activities/9999/`
- **THEN** 系统返回 HTTP 404

#### Scenario: 查询已下架活动
- **GIVEN** 活动已下架
- **WHEN** 客户端请求该活动详情
- **THEN** 系统返回 HTTP 404

#### Scenario: 已登录用户查看有条件活动详情
- **GIVEN** 活动已上架且 `condition_type=consecutive_checkin`、`condition_value=15`
- **AND** 当前登录用户的连续打卡天数为 8
- **WHEN** 用户请求该活动详情
- **THEN** 响应返回 `condition_type=consecutive_checkin`、`condition_value=15`
- **AND** `condition_progress=8`、`condition_met=false`

#### Scenario: 未登录用户查看有条件活动详情
- **GIVEN** 活动已上架且配置了活动条件
- **WHEN** 未登录用户请求该活动详情
- **THEN** 响应返回 `condition_type` 与 `condition_value`
- **AND** `condition_progress` 与 `condition_met` 均为 null

#### Scenario: 无限制活动详情
- **GIVEN** 活动已上架且 `condition_type=none`
- **WHEN** 用户请求该活动详情
- **THEN** 响应返回 `condition_type=none`
- **AND** `condition_progress` 与 `condition_met` 均为 null

### Requirement: 用户端活动领券 API
系统 SHALL 提供 `POST /api/v1/activities/{activity_id}/coupons/{activity_coupon_id}/claim` 接口，用于当前登录用户领取活动卡券。领取前 MUST 校验活动条件：当前用户未达成活动条件时，系统 SHALL 拒绝领取。

#### Scenario: 领取成功
- **GIVEN** 用户已登录且满足领取条件
- **WHEN** 客户端请求活动领券接口
- **THEN** 系统返回 HTTP 200
- **AND** 响应包含新创建的用户卡券信息和最新领取状态

#### Scenario: 重复领取超限
- **GIVEN** 用户已达到该活动卡券每人限领数量
- **WHEN** 客户端请求活动领券接口
- **THEN** 系统返回 HTTP 409
- **AND** 响应包含可读错误信息

#### Scenario: 未达成活动条件
- **GIVEN** 活动配置 `condition_type=consecutive_checkin`、`condition_value=15`
- **AND** 当前用户的连续打卡天数为 8
- **WHEN** 用户请求活动领券接口
- **THEN** 系统返回 HTTP 409
- **AND** 响应包含可读错误信息，说明未达成连续打卡条件
- **AND** 不创建用户卡券记录

### Requirement: 活动条件类型与达成口径
系统 SHALL 支持五种活动条件类型：`none`（无限制）、`consecutive_checkin`（连续打卡）、`total_checkin`（累计打卡）、`consecutive_study_days`（连续学习-天数）、`total_study_hours`（累计学习-时长）。活动条件数值 `condition_value` 表示达成门槛，条件达成判定口径 MUST 为：

- `none`：视为无限制，始终达成。
- `consecutive_checkin`：当前连续签到天数（今天已签到则从今天起算，今天未签到则从昨天起算）大于等于 `condition_value`。
- `total_checkin`：历史累计签到天数大于等于 `condition_value`。
- `consecutive_study_days`：历史最长连续学习天数（已完成的自习室学习记录与已完成的课程课时按日期去重）大于等于 `condition_value`。
- `total_study_hours`：累计学习总时长（小时，沿用学习记录统计口径）大于等于 `condition_value`。

进度值 `condition_progress` 的口径：打卡类与连续学习类返回天数，累计学习返回小时（保留两位小数）。

#### Scenario: 连续打卡条件达成
- **GIVEN** 活动条件为 `consecutive_checkin`、`condition_value=7`
- **AND** 用户当前连续签到 7 天
- **WHEN** 系统评估该用户的活动条件
- **THEN** `condition_met=true`，`condition_progress=7`

#### Scenario: 今日未签到但昨日已连续签到
- **GIVEN** 活动条件为 `consecutive_checkin`、`condition_value=3`
- **AND** 用户昨天及之前连续签到 3 天，今天尚未签到
- **WHEN** 系统评估该用户的活动条件
- **THEN** `condition_progress=3`，`condition_met=true`

#### Scenario: 累计打卡条件未达成
- **GIVEN** 活动条件为 `total_checkin`、`condition_value=20`
- **AND** 用户历史累计签到 12 天
- **WHEN** 系统评估该用户的活动条件
- **THEN** `condition_progress=12`，`condition_met=false`

#### Scenario: 累计学习时长达标
- **GIVEN** 活动条件为 `total_study_hours`、`condition_value=24`
- **AND** 用户累计学习时长为 30.5 小时
- **WHEN** 系统评估该用户的活动条件
- **THEN** `condition_progress=30.5`，`condition_met=true`

#### Scenario: 无限制活动始终达成
- **GIVEN** 活动条件为 `none`
- **WHEN** 系统评估任意用户的活动条件
- **THEN** 判定为无门槛，不产生条件拦截

### Requirement: 活动详情页活动条件提示与跳转
br-app 活动详情页 SHALL 根据后端返回的 `condition_met` 控制卡券领取交互：当 `condition_met=false` 时，该活动下全部卡券的领取按钮 MUST 置灰禁用，并在卡券区块上方展示条件提示文案，文案格式为"您未完成{条件名称}{数值}{单位}，{引导动作}~"。提示可点击：打卡类条件（连续打卡、累计打卡）SHALL 跳转签到打卡页（`/pages-sub/checkin/index`）；学习类条件（连续学习、累计学习）SHALL 跳转学习记录页（`/pages-sub/study-record/index`）。当 `condition_met` 为 true 或 null 时，页面 SHALL 保持现有领取按钮行为。

#### Scenario: 未达成连续打卡条件时置灰并提示
- **GIVEN** 活动详情返回 `condition_type=consecutive_checkin`、`condition_value=15`、`condition_met=false`
- **WHEN** 用户查看活动卡券区块
- **THEN** 全部卡券领取按钮置灰且不可触发领券请求
- **AND** 卡券区块上方展示提示"您未完成连续打卡15天，去签到打卡~"

#### Scenario: 点击打卡类条件提示跳转签到页
- **GIVEN** 活动条件为累计打卡且用户未达成
- **WHEN** 用户点击条件提示
- **THEN** 页面跳转至 `/pages-sub/checkin/index`

#### Scenario: 点击学习类条件提示跳转学习记录页
- **GIVEN** 活动条件为累计学习时长且用户未达成
- **WHEN** 用户点击条件提示
- **THEN** 页面跳转至 `/pages-sub/study-record/index`

#### Scenario: 达成条件后恢复领取
- **GIVEN** 用户此前未达成活动条件，领取按钮置灰
- **WHEN** 用户完成签到后重新进入活动详情，`condition_met=true`
- **THEN** 卡券领取按钮恢复为可领取状态
- **AND** 不再展示条件未达成提示

#### Scenario: 未登录与无限制活动不受影响
- **GIVEN** `condition_met` 为 null（未登录或无限制活动）
- **WHEN** 用户查看活动卡券区块
- **THEN** 领取按钮保持现有行为，不展示条件拦截提示

