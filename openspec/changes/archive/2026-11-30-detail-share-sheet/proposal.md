# 详情页分享入口重构

## Why

自习室/培训室/综合室详情页（`pages/booking/detail.vue`）与课程详情页（`pages/training/course-detail.vue`）的分享按钮位于导航栏最右侧，被微信小程序右上角胶囊（··· 与 ◎）遮挡，且 `onShare` 为空实现，用户无法分享给微信好友或朋友圈。

## What Changes

- 导航栏分享入口改为玻璃质感胶囊按钮，并按胶囊实际位置左移，避免被遮挡。
- 新增通用底部分享面板组件：微信好友、朋友圈、复制链接、取消。
- 微信小程序：通过 `open-type="share"` 触发好友分享，提供 `onShareAppMessage` 分享标题/路径/封面；朋友圈通过 `showShareMenu` 开启菜单，并提供指向胶囊的引导层。
- H5：降级为复制当前页面链接并提示。
- 两个详情页按自身内容（门店名/课程名、封面、ID）提供分享配置。

## Capabilities

### New Capabilities

- `app-detail-share`：详情页分享入口位置、分享面板与微信好友/朋友圈分享行为。

### Modified Capabilities

无。

## Impact

- 代码：`br-app/src/pages/booking/detail.vue`、`br-app/src/pages/training/course-detail.vue`、新增 `br-app/src/components/DetailShareSheet.vue`。
- 无后端、无接口、无依赖变更。
- 回滚：还原上述三个文件即可，分享入口恢复为空实现。