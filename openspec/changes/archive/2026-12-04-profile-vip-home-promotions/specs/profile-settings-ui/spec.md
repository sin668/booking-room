## ADDED Requirements

### Requirement: 我的页面头像预览
br-app 我的页面 SHALL 支持点击头像放大查看：存在头像时通过图片预览展示原图；不存在头像时 SHALL 提示「暂无头像」。

#### Scenario: 有头像时放大查看
- **GIVEN** 用户已设置头像
- **WHEN** 用户在我的页面点击头像
- **THEN** 系统打开图片预览并展示该头像原图

#### Scenario: 无头像时提示
- **GIVEN** 用户未设置头像
- **WHEN** 用户在我的页面点击头像
- **THEN** 系统提示「暂无头像」
