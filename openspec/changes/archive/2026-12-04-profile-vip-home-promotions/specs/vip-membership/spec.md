## ADDED Requirements

### Requirement: 我的页面头像 VIP 徽章
br-app 我的页面 SHALL 在用户 `membership_level` 为 `vip` 或 `svip` 时，于圆形头像右上角展示 VIP 徽章。徽章 SHALL 围绕头像上沿展示且 MUST NOT 拦截头像点击。非 VIP 用户 SHALL NOT 展示该徽章。

#### Scenario: VIP 用户展示头像徽章
- **GIVEN** 用户 `membership_level` 为 `vip`
- **WHEN** 用户进入我的页面
- **THEN** 圆形头像右上角展示醒目的 VIP 徽章

#### Scenario: 非 VIP 用户不展示徽章
- **GIVEN** 用户 `membership_level` 为 `none`
- **WHEN** 用户进入我的页面
- **THEN** 头像区域不展示 VIP 徽章

#### Scenario: 徽章不拦截头像点击
- **GIVEN** 用户为 VIP 且我的页面展示头像徽章
- **WHEN** 用户点击头像
- **THEN** 仍触发头像放大查看逻辑
