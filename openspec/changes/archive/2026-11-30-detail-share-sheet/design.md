# 实现说明

## 导航入口

- 两页均使用 `navigationStyle: custom`。小程序中 `uni.getMenuButtonBoundingClientRect()` 返回胶囊矩形，用 `windowWidth - rect.left` 计算右侧让位宽度（px），作为 `nav-bar` 的 `padding-right`，使分享按钮落在胶囊左侧。
- 非小程序（H5）没有胶囊，使用固定的右侧让位（约窗口宽 26%，上限 100px），与小程序中胶囊让位后的视觉位置保持一致，也避免预览时误判为按钮贴边。
- 分享按钮改为玻璃圆形图标按钮：复用项目 mask 图标体系新增 `.icon-share`（iOS 分享框 + 上箭头），与返回按钮同尺寸（72rpx）、同材质，无文字标签。
- 两页按钮均设置 `flex-shrink: 0`，避免窄屏或胶囊让位时被压缩导致视觉大小不一致。

## 分享面板

新增 `DetailShareSheet.vue`：

- 遮罩 + 底部圆角面板，120ms/240ms 过渡；顶部拖动条、标题、说明文案。
- 操作项：微信好友（绿色）、朋友圈（蓝色）、复制链接（中性，仅 H5）。图标用 CSS 绘制，不引入图片或第三方图标库。
- 微信好友使用 `<button open-type="share">`（仅 `MP-WEIXIN`），由页面 `onShareAppMessage` 提供内容。
- 朋友圈无法由代码直接拉起，面板点击后关闭并展示引导层，箭头指向右上角胶囊并提示点击「··· → 分享到朋友圈」。
- H5：两项均走复制当前链接 + toast 提示。

## 页面接入

- 分享配置：门店页 `title=roomName`、`path=/pages/booking/detail?room_id=...`、`imageUrl=heroImage`；课程页 `title=course.name`、`path=/pages/training/course-detail?course_id=...`、`imageUrl=heroImage`。
- 小程序 `onLoad` 调用 `showShareMenu({ menus: ['shareAppMessage','shareTimeline'] })`，实现 `onShareAppMessage` / `onShareTimeline`。

## 验证

- `npm run build:mp-weixin` 与 `npm run build:h5` 构建通过。
- 无新增依赖。