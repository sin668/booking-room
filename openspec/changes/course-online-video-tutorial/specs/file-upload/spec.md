## ADDED Requirements

### Requirement: Lesson video upload API
系统 SHALL 提供管理端课时视频上传接口，接收 multipart/form-data 格式的视频文件，校验通过后上传到阿里 OSS，并返回可访问的视频 URL。该接口 MUST 强制 `upload:create` 权限，且 SHALL 与图片上传入口隔离；图片上传入口 MUST NOT 接受视频文件，视频上传入口 MUST NOT 接受图片文件。

视频文件 MUST 仅允许 `.mp4`、`.mov`、`.webm` 扩展名及对应内容类型，单文件大小上限 SHALL 为 500MB。上传对象 key SHALL 使用 `videos/course-video/YYYY/MM/DD/{uuid}.{ext}` 格式。上传响应 SHALL 至少包含 `url`、`object_key`、`size` 和 `content_type`。系统 MUST 支持通过配置切换到本地上传作为开发和回滚降级路径。

#### Scenario: Successful lesson video upload
- **GIVEN** 管理员拥有 `upload:create` 权限
- **AND** 视频文件为合法的 mp4 且不超过 500MB
- **WHEN** 管理员调用课时视频上传接口
- **THEN** 返回 HTTP 200
- **AND** 响应包含可访问的视频 URL
- **AND** `object_key` 以 `videos/course-video/` 开头
- **AND** 文件内容已写入阿里 OSS

#### Scenario: Reject image on video upload endpoint
- **WHEN** 管理员向课时视频上传接口发送图片文件
- **THEN** 返回 HTTP 422
- **AND** 响应包含"仅支持视频文件"语义的错误信息
- **AND** 系统不向 OSS 写入对象

#### Scenario: Reject video on image upload endpoint
- **WHEN** 管理员向图片上传接口发送视频文件
- **THEN** 返回 HTTP 422
- **AND** 系统不向 OSS 写入对象

#### Scenario: Reject unsupported video extension
- **WHEN** 管理员上传 `.avi` 或 `.mkv` 文件
- **THEN** 返回 HTTP 422
- **AND** 响应包含"仅支持视频文件"语义的错误信息
- **AND** 系统不向 OSS 写入对象

#### Scenario: Video exceeds size limit
- **WHEN** 管理员上传超过 500MB 的视频
- **THEN** 返回 HTTP 422
- **AND** 响应包含文件大小超限错误信息
- **AND** 系统不向 OSS 写入对象

#### Scenario: Video upload requires admin permission
- **WHEN** 无 `upload:create` 权限的用户调用课时视频上传接口
- **THEN** 返回 403
- **AND** 系统不向 OSS 写入对象

#### Scenario: Video upload OSS configuration missing
- **GIVEN** 上传存储驱动配置为 `oss` 且 OSS 必填配置缺失
- **WHEN** 管理员上传课时视频
- **THEN** 返回 HTTP 503
- **AND** 响应说明视频上传服务暂不可用
- **AND** 系统不得泄露 AccessKey、Secret 或内部异常堆栈
