# app-detail-share Specification

## Purpose
TBD - created by archiving change detail-share-sheet. Update Purpose after archive.
## Requirements
### Requirement: 详情页分享入口避开小程序胶囊

br-app 学习室详情页（含自习室、培训室、综合室）与课程详情页 SHALL 在自定义导航栏提供分享入口，并在微信小程序中根据胶囊按钮位置让位，分享入口不得与胶囊重叠。入口为玻璃质感的圆形图标按钮，仅展示分享图标，与返回按钮尺寸、材质保持一致。

#### Scenario: 小程序导航栏让位

- **Given** 用户在微信小程序打开任一详情页
- **When** 页面完成渲染
- **Then** 分享按钮位于胶囊左侧，二者不重叠

#### Scenario: H5 无胶囊

- **Given** 用户在 H5 打开任一详情页
- **When** 页面完成渲染
- **Then** 分享按钮使用固定的右侧让位，位置与小程序中胶囊让位后的视觉位置一致

### Requirement: 分享面板

点击分享入口 SHALL 打开底部分享面板，包含微信好友、朋友圈与取消操作；H5 额外提供复制链接。面板可通过遮罩、取消或返回关闭。

#### Scenario: 打开分享面板

- **Given** 用户在任一详情页
- **When** 点击导航栏分享按钮
- **Then** 从底部弹出分享面板，展示分享标题与分享操作项

#### Scenario: 关闭分享面板

- **Given** 分享面板已打开
- **When** 点击遮罩或取消
- **Then** 面板关闭并恢复页面交互

### Requirement: 分享到微信好友与朋友圈

小程序中，分享面板的微信好友 SHALL 通过 `open-type="share"` 调起微信好友转发，分享内容为当前门店/课程的名称、详情页路径与封面图；朋友圈入口 SHALL 在点击后展示指向右上角菜单的引导，并在页面开启分享到朋友圈的菜单项。H5 中点击微信好友或朋友圈 SHALL 复制当前页面链接并提示。

#### Scenario: 分享给微信好友

- **Given** 用户在小程序任一详情页打开分享面板
- **When** 点击微信好友
- **Then** 调起微信转发面板，标题为门店名或课程名，路径携带对应 ID

#### Scenario: 分享到朋友圈

- **Given** 用户在小程序任一详情页
- **When** 点击分享面板的朋友圈
- **Then** 展示「点击右上角 ··· 分享到朋友圈」引导层

#### Scenario: H5 复制链接

- **Given** 用户在 H5 任一详情页
- **When** 点击微信好友或朋友圈
- **Then** 复制当前页面链接并提示已复制

