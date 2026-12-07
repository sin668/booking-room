## MODIFIED Requirements

### Requirement: Admin activity response schema
管理端活动响应 SHALL 包含所有字段：`id`（整数）、`title`（字符串）、`description`（字符串，可空）、`cover_image`（字符串 URL，可空）、`participant_count`（整数）、`sort_order`（整数）、`is_active`（布尔）、`condition_type`（字符串，活动条件类型）、`condition_value`（整数，可空，活动条件数值）、`created_at`（日期时间字符串）、`updated_at`（日期时间字符串）。

#### Scenario: Response field validation
- **WHEN** 管理员请求活动详情或列表
- **THEN** 每个 item 包含上述所有字段，类型符合规范

#### Scenario: 存量活动默认无限制
- **GIVEN** 活动创建于活动条件功能上线之前
- **WHEN** 管理员请求该活动详情
- **THEN** 响应中 `condition_type` 为 `none`，`condition_value` 为 null

### Requirement: Admin activity request schema
创建/更新活动请求 SHALL 包含：`title`（字符串，必填，最长 100 字符）、`description`（字符串，可空，最长 500 字符）、`cover_image`（字符串 URL，可空，最长 512 字符）、`participant_count`（整数，默认 0，最小 0）、`sort_order`（整数，默认 0）、`is_active`（布尔，默认 true）、`condition_type`（字符串，默认 `none`，取值 `none`/`consecutive_checkin`/`total_checkin`/`consecutive_study_days`/`total_study_hours`）、`condition_value`（整数，可空）。创建或更新完成后，若活动条件类型不为 `none`，`condition_value` MUST 为大于等于 1 的整数；若条件类型为 `none`，系统 SHALL 将 `condition_value` 置空。

#### Scenario: Create request with all fields
- **WHEN** 管理员提交包含所有字段的创建请求
- **THEN** 系统使用提供的值创建活动记录

#### Scenario: Create request with defaults
- **WHEN** 管理员仅提交 `title` 字段
- **THEN** 系统使用默认值创建：`participant_count=0`、`sort_order=0`、`is_active=true`、`condition_type=none`、`condition_value=null`

#### Scenario: 提交有效活动条件
- **WHEN** 管理员提交 `condition_type=consecutive_checkin`、`condition_value=15`
- **THEN** 系统保存该活动条件
- **AND** 管理端活动详情响应返回相同的 `condition_type` 与 `condition_value`

#### Scenario: 条件类型非无限制但缺少条件数值
- **WHEN** 管理员提交 `condition_type=total_study_hours` 且未提交 `condition_value`
- **THEN** 系统返回 HTTP 422
- **AND** 不保存该活动

#### Scenario: 条件数值非法
- **WHEN** 管理员提交 `condition_type=consecutive_study_days`、`condition_value=0`
- **THEN** 系统返回 HTTP 422
- **AND** 不保存该活动

#### Scenario: 无限制条件清空数值
- **WHEN** 管理员提交 `condition_type=none`、`condition_value=10`
- **THEN** 系统保存活动时 `condition_value` 为 null

#### Scenario: 更新活动时将条件切换为无限制
- **GIVEN** 活动当前 `condition_type=total_checkin`、`condition_value=20`
- **WHEN** 管理员仅更新 `condition_type=none`
- **THEN** 系统返回 HTTP 200
- **AND** 响应中 `condition_value` 为 null
