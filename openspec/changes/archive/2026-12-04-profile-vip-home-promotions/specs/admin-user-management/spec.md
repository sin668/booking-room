## ADDED Requirements

### Requirement: 用户列表 VIP 标识列
br-admin 用户管理列表 SHALL 在「用户来源」列前展示 VIP 标识列，数据来自后台用户列表接口返回的 `membership_level`。`membership_level` 为 `vip` 或 `svip` 时显示 VIP 标签，其余显示「否」。

#### Scenario: VIP 用户显示标签
- **GIVEN** 用户 `membership_level` 为 `vip`
- **WHEN** 管理员打开用户管理列表
- **THEN** 该用户在「用户来源」列前显示 VIP 标签

#### Scenario: 非 VIP 用户显示否
- **GIVEN** 用户 `membership_level` 为 `none`
- **WHEN** 管理员打开用户管理列表
- **THEN** 该用户在 VIP 列显示「否」

#### Scenario: 列表接口返回 membership_level
- **WHEN** 客户端请求 `GET /api/v1/admin/users`
- **THEN** 每个列表项包含 `membership_level` 字段
