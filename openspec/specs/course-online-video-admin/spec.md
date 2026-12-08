# course-online-video-admin Specification

## Purpose
提供管理端在课程目录中为单个课时配置课时费用、上传课时视频到阿里 OSS，并在保存后播放对应视频的能力，作为课程「线上视频」学习形态的内容基础。
## Requirements
### Requirement: Lesson price configuration in course editor
管理端课程编辑页的课程目录区域 SHALL 在每个处于编辑态的课时行展示「课时费用」输入项，位置在课时时长之后；输入的课时费用 MUST 以元为单位保存到 `course_lessons.price`，允许为空，为空时按 0 处理。

#### Scenario: Save lesson price
- **GIVEN** 管理员在课程编辑页展开某节课时的编辑态
- **WHEN** 管理员在课时费用输入框填写 `59.9` 并点击保存
- **THEN** 系统保存该课时的费用为 `59.90`
- **AND** 再次进入编辑态时输入框回显 `59.9`

#### Scenario: Lesson price is optional
- **GIVEN** 管理员保存课时时不填写课时费用
- **WHEN** 课时保存成功
- **THEN** 该课时费用按 0 处理
- **AND** 课时仍可正常保存

### Requirement: Lesson video upload and playback in course editor
管理端课时编辑态 SHALL 在课时费用之后提供「上传视频」按钮，点击后选择视频文件并上传到阿里 OSS，上传成功后 MUST 将返回的视频地址保存到 `course_lessons.video_url`。课时保存后，课时行 SHALL 展示视频播放图标；点击该图标 SHALL 打开视频播放层并播放该课时视频。

#### Scenario: Upload lesson video
- **GIVEN** 管理员在课程编辑页展开某节课时的编辑态
- **WHEN** 管理员点击「上传视频」并选择一个 mp4 文件
- **THEN** 前端调用管理端视频上传接口并显示上传中状态
- **AND** 上传成功后课时保存请求包含视频地址
- **AND** 保存成功后课时行展示视频播放图标

#### Scenario: Play saved lesson video
- **GIVEN** 某节课时已保存视频地址
- **WHEN** 管理员点击该课时的视频播放图标
- **THEN** 页面打开视频播放层并播放该视频
- **AND** 管理员可关闭播放层返回课时列表

#### Scenario: Upload failure keeps lesson data unchanged
- **GIVEN** 管理员正在编辑某节课时
- **WHEN** 视频上传失败
- **THEN** 页面提示上传失败
- **AND** 该课时原有视频地址保持不变

### Requirement: Admin course detail returns lesson price and video
管理端课程详情接口 SHALL 在课时项中返回 `price` 与 `video_url` 字段，供课程编辑页回显课时费用和视频状态；`video_url` 为空的课时 MUST 不展示播放图标。

#### Scenario: Course detail includes lesson video fields
- **GIVEN** 课程下存在已配置费用和视频的课时
- **WHEN** 管理员请求课程详情
- **THEN** 该课时项包含 `price` 与 `video_url`
- **AND** `video_url` 非空的课时在编辑页展示播放图标

#### Scenario: Lesson without video
- **GIVEN** 课程下存在未配置视频的课时
- **WHEN** 管理员请求课程详情
- **THEN** 该课时项 `video_url` 为空
- **AND** 编辑页不展示该课时的播放图标

