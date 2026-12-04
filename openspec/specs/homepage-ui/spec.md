## Purpose
定义小程序首页 UI 能力，包括顶部导航、轮播、快捷入口、活动区、活动详情跳转、自习室列表、加载状态和活动领券入口，确保用户可以从首页进入活动详情并领取卡券。
## Requirements
### Requirement: Homepage top navigation bar
首页 SHALL 展示固定顶部导航栏，包含三个区域：左侧城市定位（显示当前城市名+下拉箭头图标，可点击切换城市）、中间搜索框（灰色背景圆形搜索框，显示"搜索自习室"占位文案，点击跳转搜索页面）、右侧通知铃铛（带红色未读提示点）。导航栏背景为白色，固定在页面顶部。通知铃铛 SHALL 作为消息通知页面入口；当 br-server 未读摘要显示存在用户已开启类型的未读消息时，铃铛 SHALL 展示红色未读提示点。

#### Scenario: Display navigation bar
- **WHEN** 用户进入首页
- **THEN** 顶部展示白色导航栏，左侧显示城市定位"茂名市"+下拉箭头，中间显示"搜索自习室"搜索框，右侧显示通知铃铛图标

#### Scenario: Tap search bar
- **WHEN** 用户点击中间搜索框
- **THEN** 系统跳转到搜索页面（V1 暂为占位页面）

#### Scenario: Tap notification bell
- **WHEN** 用户点击通知铃铛
- **THEN** 系统 SHALL 跳转到消息通知页面

#### Scenario: Display unread notification dot
- **GIVEN** br-server 未读摘要返回用户存在已开启类型的未读消息
- **WHEN** 用户进入首页
- **THEN** 通知铃铛 SHALL 展示红色未读提示点

#### Scenario: Hide unread notification dot
- **GIVEN** br-server 未读摘要返回用户不存在未读消息或未读消息类型均已在设置中关闭
- **WHEN** 用户进入首页
- **THEN** 通知铃铛 SHALL 不展示红色未读提示点

#### Scenario: Unread summary load failure
- **GIVEN** br-server 未读摘要接口加载失败
- **WHEN** 用户进入首页
- **THEN** 首页 SHALL 正常展示主要内容
- **AND** 通知铃铛 SHALL 不展示红色未读提示点

### Requirement: Homepage carousel display
首页 SHALL 展示轮播图区域，从后端 `/api/v1/banners/` 接口获取数据，自动轮播，间隔 3.5 秒。仅展示 `is_active=true` 且按 `sort_order` 升序排列的轮播图。每张轮播图 SHALL 展示：底部渐变遮罩层、标题文字、副标题文字、CTA 按钮（圆角胶囊按钮）。支持手势左右滑动切换，底部展示圆点指示器（当前项为长条蓝色，其余为短条灰色）。点击 CTA 按钮根据 `link_type` 执行跳转：`page` 跳转小程序页面，`room` 跳转自习室详情，`none` 不跳转。

#### Scenario: Display active banners with overlay
- **WHEN** 用户进入首页且后端返回 3 条 `is_active=true` 的轮播图（含 title/subtitle/cta_text）
- **THEN** 首页按 `sort_order` 升序展示 3 张轮播图，每张有底部渐变遮罩、标题、副标题和 CTA 按钮，自动轮播间隔 3.5 秒

#### Scenario: Swipe to change banner
- **WHEN** 用户在轮播图区域左滑
- **THEN** 系统切换到下一张轮播图，圆点指示器同步更新

#### Scenario: Click CTA button with page link
- **WHEN** 用户点击 `link_type=page` 的轮播图 CTA 按钮
- **THEN** 系统跳转到 `link_value` 指定的页面

#### Scenario: Click CTA button with no link
- **WHEN** 用户点击 `link_type=none` 的轮播图 CTA 按钮
- **THEN** 系统不执行任何跳转操作

#### Scenario: No active banners
- **WHEN** 后端返回空的轮播图列表
- **THEN** 首页不展示轮播图区域，不影响其他模块显示

### Requirement: Homepage quick entry grid
首页 SHALL 展示快捷入口网格，4 列布局，每项包含圆形图标背景和文字标签。快捷入口 SHALL 包含：钱包充值（蓝色钱包图标）、卡券套餐（橙色票券图标）、学习记录（绿色书本图标）、自习室（紫色定位图标）。点击“卡券套餐” SHALL 跳转到 `/pages/coupon/index` 卡券包页面；点击“学习记录” SHALL 跳转到 `/pages/study-record/index`；点击“自习室” SHALL 通过 tabBar 切换到 `/pages/booking/index`。

#### Scenario: Display quick entries
- **GIVEN** 用户进入首页
- **WHEN** 首页渲染快捷入口区域
- **THEN** 首页展示 4 个快捷入口图标，横向等分排列
- **AND** 入口文字依次包含“钱包充值”、“卡券套餐”、“学习记录”、“自习室”

#### Scenario: Tap coupon package quick entry
- **GIVEN** 用户位于首页
- **WHEN** 用户点击“卡券套餐”快捷入口
- **THEN** 系统跳转到 `/pages/coupon/index` 卡券包页面

#### Scenario: Tap study record quick entry
- **GIVEN** 用户位于首页
- **WHEN** 用户点击“学习记录”快捷入口
- **THEN** 系统跳转到 `/pages/study-record/index`

#### Scenario: Tap study room quick entry
- **GIVEN** 用户位于首页
- **WHEN** 用户点击“自习室”快捷入口
- **THEN** 系统通过 tabBar 切换到 `/pages/booking/index`

### Requirement: Homepage study code card
首页 SHALL 展示学习码入口卡片，使用主色到紫色的渐变背景（`#4F6EF7` → `#6C5CE7`），圆角卡片样式。左侧展示标题"我的学习码"、副标题"到店出示即可核销"、操作文字"立即查看 >"，右侧展示虚线边框的二维码图标占位。点击卡片跳转到个人二维码页面。

#### Scenario: Display study code card
- **WHEN** 用户进入首页
- **THEN** 首页展示渐变背景的学习码卡片，包含标题、副标题和二维码图标

#### Scenario: Tap study code card
- **WHEN** 用户点击学习码卡片
- **THEN** 系统跳转到个人二维码页面

### Requirement: Homepage hot activities section
首页 SHALL 展示"热门活动"区域，标题"热门活动"+ 右侧"查看更多"链接。活动列表为 2×2 网格布局，每个活动卡片包含：封面图（等比裁切）、活动标题、活动描述（单行截断）、参与人数（如"已有326人参与"）。数据从后端 `/api/v1/activities/` 接口获取。

#### Scenario: Display hot activities
- **WHEN** 用户进入首页且后端返回 4 个活动
- **THEN** 首页展示 2×2 网格的活动卡片，每个卡片含封面图、标题、描述和参与人数

#### Scenario: No activities
- **WHEN** 后端返回空的活动列表
- **THEN** 首页不展示热门活动区域

### Requirement: Homepage study room list
首页 SHALL 展示自习室列表区域（位于热门活动下方），从后端 `/api/v1/rooms/` 接口分页获取数据。每个自习室卡片展示：封面图、名称、地址、营业状态（营业中/已打烊）、最低价格。列表支持下拉刷新和上拉加载更多。

#### Scenario: Display study room cards
- **WHEN** 用户进入首页且后端返回自习室列表
- **THEN** 首页展示自习室卡片列表，每张卡片包含封面图、名称、地址、营业状态标签和最低价格

#### Scenario: Pull down to refresh
- **WHEN** 用户在首页下拉刷新
- **THEN** 系统重新请求第一页自习室列表数据并更新显示

#### Scenario: Pull up to load more
- **WHEN** 用户在列表底部上拉触底
- **THEN** 系统请求下一页数据并追加到列表中

#### Scenario: Empty room list
- **WHEN** 后端返回空的自习室列表
- **THEN** 首页展示空状态占位图和"暂无自习室"提示文案

### Requirement: Homepage TabBar navigation
应用 SHALL 配置底部 TabBar，包含四个 Tab：首页（首页图标）、预约（日历图标）、订单（收据图标）、我的（用户图标）。首页 Tab 默认选中。TabBar 使用原生配置，底部包含 iOS 安全区适配。

#### Scenario: Switch tab to homepage
- **WHEN** 用户点击底部"首页"Tab
- **THEN** 系统切换到首页 `/pages/index/index` 并高亮"首页"Tab

#### Scenario: Switch tab to booking
- **WHEN** 用户点击底部"预约"Tab
- **THEN** 系统切换到预约页面（V1 占位页）并高亮"预约"Tab

#### Scenario: Switch tab to orders
- **WHEN** 用户点击底部"订单"Tab
- **THEN** 系统切换到订单页面（V1 占位页）并高亮"订单"Tab

#### Scenario: Switch tab to profile
- **WHEN** 用户点击底部"我的"Tab
- **THEN** 系统切换到个人中心页面并高亮"我的"Tab

### Requirement: Homepage loading state
首页 SHALL 在数据加载中展示骨架屏或 loading 占位，加载完成后显示实际内容。单个模块请求失败不影响其他模块展示。

#### Scenario: Loading state display
- **WHEN** 用户进入首页且数据尚未返回
- **THEN** 轮播图区域、活动区域和列表区域分别展示对应的骨架屏/loading 状态

#### Scenario: Partial API failure
- **WHEN** 轮播图接口返回错误但自习室列表接口正常返回
- **THEN** 轮播图区域隐藏或展示错误占位，自习室列表正常展示

### Requirement: 首页活动卡片跳转详情
br-app 首页热门活动区域 SHALL 支持点击活动卡片跳转到活动详情页，目标路径 SHALL 携带活动 ID。

#### Scenario: 点击活动卡片
- **GIVEN** 首页展示热门活动卡片
- **WHEN** 用户点击其中一个活动卡片
- **THEN** 系统跳转到活动详情页
- **AND** 页面参数包含该活动 ID

### Requirement: 活动详情页展示与领券
br-app SHALL 提供活动详情页，展示活动封面、标题、摘要描述、富文本正文、参与人数、活动卡券列表和领取按钮。页面 SHALL 根据后端返回的领取状态展示可领取、已领取、已抢光、未开始或已结束状态。

#### Scenario: 展示活动富文本正文
- **GIVEN** 用户进入活动详情页
- **AND** 后端返回 `content_html`
- **WHEN** 页面渲染完成
- **THEN** 页面使用安全富文本组件展示活动正文
- **AND** 正文展示在活动基础信息与卡券列表之间

#### Scenario: 展示可领取卡券
- **GIVEN** 用户进入活动详情页
- **AND** 后端返回一张可领取活动卡券
- **WHEN** 页面渲染完成
- **THEN** 页面展示卡券优惠规则、有效期、剩余库存和领取按钮

#### Scenario: 领取卡券成功
- **GIVEN** 用户已登录并位于活动详情页
- **WHEN** 用户点击领取按钮且后端返回成功
- **THEN** 页面展示领取成功提示
- **AND** 该卡券状态更新为已领取或继续展示剩余可领取次数

#### Scenario: 未登录用户领取
- **GIVEN** 用户未登录并位于活动详情页
- **WHEN** 用户点击领取按钮
- **THEN** 系统引导用户登录
- **AND** 不直接发起未授权领券成功状态

#### Scenario: 领券失败刷新状态
- **GIVEN** 用户点击领取按钮
- **WHEN** 后端返回库存不足或超出限领错误
- **THEN** 页面展示错误提示
- **AND** 重新请求活动详情以刷新卡券状态

### Requirement: 首页不展示关注区块
br-app 首页 SHALL NOT 展示「关注自习室」「关注培训室」「关注课程」「关注教师」四个区块；首页 MUST NOT 为这些区块请求关注列表数据作为首屏内容。

#### Scenario: 首页首屏无关注区块
- **GIVEN** 用户已登录且存在关注数据
- **WHEN** 用户进入首页
- **THEN** 首页不展示四类关注区块
- **AND** 首页不因关注数据缺失而出现空白或报错

#### Scenario: 关注入口保留在我的页
- **GIVEN** 用户已登录
- **WHEN** 用户进入「我的」页面
- **THEN** 「我的关注」入口仍可用并展示关注汇总
- **AND** 点击后跳转关注列表页

### Requirement: 首页轮播推广操作
首页轮播 SHALL 支持 `link_type=claim_new_user_coupon`：点击 CTA 时直接调用新用户券领取接口，并按结果显示成功或失败原因。未登录用户点击领券 CTA 时 SHALL 先引导登录。`link_type=page` 且 `link_value` 指向充值页时 SHALL 跳转钱包充值页并携带预选金额。

#### Scenario: 领取新用户券成功
- **GIVEN** 已登录的新用户
- **WHEN** 用户点击「新用户首单立减10元」轮播的「立即领取」
- **THEN** 系统调用新用户券领取接口
- **AND** 提示领取成功，券进入卡券包

#### Scenario: 领取新用户券失败提示原因
- **GIVEN** 用户已领取过该券或存在预约历史
- **WHEN** 用户点击「立即领取」
- **THEN** 系统提示对应失败原因（如「您已领取过该优惠券」「仅限新用户领取」）

#### Scenario: 未登录点击领券
- **GIVEN** 用户未登录
- **WHEN** 用户点击「立即领取」
- **THEN** 系统引导用户登录
- **AND** 不发起领取请求

#### Scenario: 充值轮播预选金额
- **GIVEN** 首页展示「充值200送10元」轮播
- **WHEN** 用户点击「了解详情」
- **THEN** 系统跳转钱包充值页
- **AND** 充值页预选 200 元金额

