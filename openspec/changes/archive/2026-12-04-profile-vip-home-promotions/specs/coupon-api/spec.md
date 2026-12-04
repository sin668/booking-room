## ADDED Requirements

### Requirement: 新用户首单立减券领取 API
系统 SHALL 提供 `POST /api/v1/coupons/claim-new-user` 接口，为当前登录用户领取「新用户首单立减10」券。接口 SHALL 按券名定位启用的券模板；仅当用户没有 `in_progress`/`completed` 预约历史且未领取过该券时创建用户券；同一用户 MUST 最多持有 1 张该来源券。失败时 SHALL 返回 HTTP 409 并携带中文原因。

#### Scenario: 领取成功
- **GIVEN** 已登录用户没有预约历史且未领取过该券
- **WHEN** 客户端请求 `POST /api/v1/coupons/claim-new-user`
- **THEN** 返回 HTTP 201
- **AND** 创建一条 `source_type=new_user_banner`、`status=available` 的用户券

#### Scenario: 重复领取
- **GIVEN** 用户已领取过「新用户首单立减10」券
- **WHEN** 用户再次请求领取
- **THEN** 返回 HTTP 409
- **AND** 提示「您已领取过该优惠券」

#### Scenario: 非新用户领取
- **GIVEN** 用户存在 `in_progress` 或 `completed` 的预约历史
- **WHEN** 用户请求领取
- **THEN** 返回 HTTP 409
- **AND** 提示「仅限新用户领取」

#### Scenario: 券模板未开放
- **GIVEN** 券模板不存在、已停用或已过期
- **WHEN** 用户请求领取
- **THEN** 返回 HTTP 409
- **AND** 提示「活动暂未开放」或「活动已结束」

#### Scenario: 未登录领取
- **GIVEN** 用户未登录
- **WHEN** 客户端请求领取接口
- **THEN** 返回 HTTP 401
