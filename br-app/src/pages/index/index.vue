<template>
  <view class="page" :class="themeClass">
    <!-- Status bar spacer -->
    <view :style="{ height: statusBarHeight + 'px', background: 'var(--surface)' }" />

    <!-- Custom nav bar -->
    <view class="nav-bar">
      <view class="nav-location" @tap="onTapLocation">
        <view class="icon icon-location nav-location-icon" />
        <text class="nav-location-text">{{ currentCityName }}</text>
        <view class="icon icon-arrow-down nav-location-arrow" />
      </view>
      <view class="nav-search" @tap="onTapSearch">
        <view class="icon icon-search nav-search-icon" />
        <text class="nav-search-placeholder">搜索学习室、课程</text>
      </view> 
      <view class="nav-bell" @tap="onTapBell">
        <view class="icon icon-bell nav-bell-icon" />
        <view v-if="bellUnreadCount > 0" class="nav-bell-badge">
          <text class="nav-bell-badge-text">{{ bellBadgeText }}</text>
        </view>
      </view>
    </view>

    <!-- Main content -->
    <scroll-view
      class="content"
      :style="{ height: contentHeight }"
      scroll-y
      refresher-enabled
      :refresher-triggered="refreshing"
      @refresherrefresh="onPullDownRefresh"
      @scrolltolower="onReachBottom"
    >
      <!-- Banner carousel -->
      <view v-if="banners.length > 0" class="banner-section">
        <swiper
          class="banner-swiper"
          :autoplay="true"
          :interval="3500"
          :circular="true"
          :indicator-dots="false"
          @change="onBannerChange"
        >
          <swiper-item v-for="banner in banners" :key="banner.id">
            <view class="banner-slide" @tap="onTapBanner(banner)">
              <image class="banner-image" :src="banner.image_url" mode="aspectFill" />
              <view class="banner-overlay">
                <view class="banner-text">
                  <text class="banner-title">{{ banner.title }}</text>
                  <text v-if="banner.subtitle" class="banner-subtitle">{{ banner.subtitle }}</text>
                </view>
                <view v-if="banner.cta_text" class="banner-cta">
                  <text class="banner-cta-text">{{ banner.cta_text }}</text>
                </view>
              </view>
            </view>
          </swiper-item>
        </swiper>
        <view class="banner-dots">
          <view
            v-for="(_, index) in banners"
            :key="index"
            :class="['banner-dot', { active: currentBanner === index }]"
          />
        </view>
      </view>

      <!-- Quick entry grid -->
      <view class="quick-entry">
        <view
          v-for="entry in quickEntries"
          :key="entry.label"
          class="quick-entry-item"
          @tap="onTapQuickEntry(entry)"
        >
          <view class="quick-entry-icon" :style="{ background: entry.bgColor }">
            <view :class="['icon', entry.iconClass]" :style="{ color: entry.color }" />
          </view>
          <text class="quick-entry-label">{{ entry.label }}</text>
        </view>
      </view>

      <!-- Study code card -->
      <view class="code-card" @tap="onTapStudyCode">
        <view class="code-card-content">
          <text class="code-card-title">我的学习码</text>
          <text class="code-card-desc">到店出示即可核销</text>
          <text class="code-card-action">立即查看</text>
        </view>
        <view class="code-card-qr">
          <view class="icon icon-qrcode code-card-qr-icon" />
        </view>
      </view>

      <!-- Hot activities -->
      <view v-if="activities.length > 0" class="section">
        <view class="section-header">
          <text class="section-title">热门活动</text>
          <text class="section-more" @tap="onTapMoreActivities">查看更多</text>
        </view>
        <view class="activity-grid">
          <view
            v-for="activity in displayedActivities"
            :key="activity.id"
            class="activity-card"
            @tap="onTapActivity(activity)"
          >
            <image class="activity-cover" :src="activity.cover_image" mode="aspectFill" />
            <view class="activity-info">
              <text class="activity-title">{{ activity.title }}</text>
              <text class="activity-desc">{{ activity.description }}</text>
              <text class="activity-count">已有{{ activity.participant_count }}人参与</text>
            </view>
          </view>
        </view>
      </view>

      <!-- Bottom spacing for tab bar -->
      <view class="bottom-space" />
    </scroll-view>
  </view>
</template>

<script>
import { getBanners } from '@/api/banners'
import { getActivities } from '@/api/activities'
import { getNotificationUnreadSummary } from '@/api/notifications'
import { claimCoupon } from '@/api/coupons'
import { StoreName, TUIStore } from '@tencentcloud/chat-uikit-engine-lite'
import { ensureIM } from '@/utils/im'
import { useCityStore } from '@/store/modules/city'
import { isLoggedIn, ensureLogin } from '@/utils/auth'
import { getWindowInfo } from '@/utils/systemInfo'

export default {
  data() {
    return {
      statusBarHeight: 0,
      refreshing: false,
      notificationUnread: 0,
      imUnread: 0,
      imUnreadWatched: false,
      banners: [],
      currentBanner: 0,
      activities: [],
      lastCityId: null,
      quickEntries: [
        { label: '钱包充值', iconClass: 'icon-wallet', bgColor: 'rgba(79,110,247,0.1)', color: '#4F6EF7', path: '/pages-sub/recharge/index' },
        { label: '积分签到', iconClass: 'icon-calendar-plus', bgColor: 'rgba(255,165,0,0.1)', color: '#FF8C00', path: '/pages-sub/checkin/index' },
        { label: '学习记录', iconClass: 'icon-book', bgColor: 'rgba(7,193,96,0.1)', color: '#07C160', path: '/pages-sub/study-record/index' },
        { label: '预约订单', iconClass: 'icon-order', bgColor: 'rgba(108,92,231,0.1)', color: '#6C5CE7', path: '/pages-sub/orders/index' },
      ],
    }
  },
  onShow() {
    this.loadData()
  },
  onLoad() {
    this.statusBarHeight = getWindowInfo().statusBarHeight || 0
  },
  onHide() {
    this.unwatchIMUnread()
  },
  onUnload() {
    this.unwatchIMUnread()
  },
  computed: {
    contentHeight() {
      // 与顶部占位块同用真实状态栏高度，避免小程序端 --status-bar-height 固定 25px 导致整页可被上推
      return `calc(100vh - ${this.statusBarHeight}px - 88rpx)`
    },

    bellUnreadCount() {
      return this.notificationUnread + this.imUnread
    },

    bellBadgeText() {
      return this.bellUnreadCount > 99 ? '99+' : String(this.bellUnreadCount)
    },

    cityStore() {
      return useCityStore()
    },

    currentCityName() {
      return this.cityStore.currentCityName
    },

    currentCityId() {
      return this.cityStore.currentCity?.id || null
    },

    displayedActivities() {
      return this.activities.slice(0, 4)
    },
  },
  methods: {
    async loadData() {
      const cityChanged = this.lastCityId !== this.currentCityId
      if (cityChanged) {
        this.lastCityId = this.currentCityId
      }
      await Promise.allSettled([
        this.loadNotificationUnreadSummary(),
        this.loadIMUnread(),
        this.loadBanners(),
        this.loadActivities(),
      ])
    },

    onTotalUnreadUpdated(count) {
      this.imUnread = Number(count || 0)
    },

    async loadIMUnread() {
      // 游客无 IM 会话，跳过；未读会话消息也要计入铃铛角标
      if (!isLoggedIn()) {
        this.imUnread = 0
        return
      }
      const ok = await ensureIM()
      if (!ok) return
      if (!this.imUnreadWatched) {
        TUIStore.watch(StoreName.CONV, { totalUnreadCount: this.onTotalUnreadUpdated })
        this.imUnreadWatched = true
      }
      this.imUnread = Number(TUIStore.getData(StoreName.CONV, 'totalUnreadCount') || 0)
    },

    unwatchIMUnread() {
      if (!this.imUnreadWatched) return
      TUIStore.unwatch(StoreName.CONV, { totalUnreadCount: this.onTotalUnreadUpdated })
      this.imUnreadWatched = false
    },

    async loadNotificationUnreadSummary() {
      // 游客无消息中心数据，跳过请求避免 401
      if (!isLoggedIn()) {
        this.notificationUnread = 0
        return
      }
      try {
        const summary = await getNotificationUnreadSummary()
        this.notificationUnread = Number(summary?.total_unread || 0)
      } catch {
        this.notificationUnread = 0
      }
    },

    async loadBanners() {
      try {
        const data = await getBanners()
        this.banners = data || []
      } catch {
        this.banners = []
      }
    },

    async loadActivities() {
      try {
        const data = await getActivities()
        this.activities = data || []
      } catch {
        this.activities = []
      }
    },

    onBannerChange(e) {
      this.currentBanner = e.detail.current
    },

    onPullDownRefresh() {
      this.refreshing = true
      this.loadData().finally(() => {
        this.refreshing = false
      })
    },

    onReachBottom() {},

    onTapBanner(banner) {
      if (!banner.link_type || banner.link_type === 'none') return
      if (banner.link_type === 'claim_coupon') {
        this.onClaimCoupon(banner)
        return
      }
      if (banner.link_type === 'page' && banner.link_value) {
        uni.navigateTo({ url: banner.link_value })
      }
    },

    async onClaimCoupon(banner) {
      const couponId = Number(banner.link_value)
      if (!Number.isFinite(couponId) || couponId <= 0) return
      if (!ensureLogin()) return
      try {
        await claimCoupon(couponId)
        uni.showToast({ title: '领取成功，已放入卡券包', icon: 'none' })
      } catch (error) {
        uni.showToast({ title: error?.detail || '领取失败，请稍后重试', icon: 'none' })
      }
    },

    onTapQuickEntry(entry) {
      if (entry.path) {
        const navigate = entry.openType === 'switchTab' ? uni.switchTab : uni.navigateTo
        navigate({ url: entry.path })
      }
    },

    onTapStudyCode() {
      uni.navigateTo({ url: '/pages-sub/qrcode/index' })
    },

    onTapMoreActivities() {
      // Future: navigate to activity list page
    },

    onTapActivity(activity) {
      if (!activity?.id) return
      uni.navigateTo({ url: `/pages-sub/activity/detail?id=${activity.id}` })
    },

    onTapLocation() {
      uni.navigateTo({ url: '/pages-sub/city-select/index' })
    },

    onTapSearch() {
      uni.navigateTo({ url: '/pages-sub/search/index' })
    },

    onTapBell() {
      uni.navigateTo({ url: '/pages-sub/notifications/index' })
    },
  },
}
</script>

<style lang="scss" scoped>
.page {
  background: linear-gradient(180deg, $surface 0, $bg-warm 180rpx, $bg-color 420rpx);
  min-height: 100vh;
}

/* Nav bar */
.nav-bar {
  display: flex;
  align-items: center;
  height: 88rpx;
  padding: 0 28rpx;
  background: $surface;
  box-shadow: 0 1rpx 0 0 rgba(79, 110, 247, 0.06);
  backdrop-filter: blur(18rpx);
}

.nav-location {
  display: flex;
  align-items: center;
  flex-shrink: 0;
}

.nav-location-icon {
  font-size: 28rpx;
  color: $primary;
}

.nav-location-text {
  font-size: 28rpx;
  font-weight: 600;
  color: $text-primary;
  margin-left: 6rpx;
}

.nav-location-arrow {
  font-size: 14rpx;
  color: $text-secondary;
  margin-left: 4rpx;
}

.nav-search {
  display: flex;
  align-items: center;
  height: 62rpx;
  margin: 0 20rpx;
  padding: 0 24rpx;
  border-radius: 36rpx;
  background: $surface;
  border: 1rpx solid $border-soft;
  box-shadow: $shadow-sm;
}

.nav-search-icon {
  font-size: 26rpx;
  color: $text-muted;
  margin-right: 10rpx;
}

.nav-search-placeholder {
  font-size: 26rpx;
  color: $text-muted;
}

.nav-bell {
  position: relative;
  flex-shrink: 0;
  width: 72rpx;
  height: 72rpx;
  display: flex;
  align-items: center;
  justify-content: center;
  border-radius: 50%;
  background: $surface-soft;
  border: 1rpx solid $border-soft;
}

.nav-bell:active {
  background: $bg-color;
}

.nav-bell-icon {
  font-size: 38rpx;
  color: $text-primary;
}

.nav-bell-badge {
  position: absolute;
  top: -6rpx;
  right: -8rpx;
  min-width: 30rpx;
  height: 30rpx;
  padding: 0 6rpx;
  display: flex;
  align-items: center;
  justify-content: center;
  border-radius: 15rpx;
  background: $danger;
  border: 2rpx solid $surface;
}

.nav-bell-badge-text {
  font-size: 18rpx;
  font-weight: 700;
  line-height: 1;
  color: #fff;
}

/* Content */

.bottom-space {
  height: 24rpx;
}

/* #ifdef H5 */
.bottom-space {
  height: calc(50px + env(safe-area-inset-bottom) + 24rpx);
}
/* #endif */

/* Banner */
.banner-section {
  margin: 20rpx 28rpx 0;
  border-radius: 32rpx;
  overflow: hidden;
  position: relative;
  box-shadow: $shadow-card;
  border: 1rpx solid rgba(255, 255, 255, 0.66);
}

.banner-swiper {
  height: 340rpx;
}

.banner-slide {
  position: relative;
  width: 100%;
  height: 100%;
}

.banner-image {
  width: 100%;
  height: 100%;
}

.banner-overlay {
  position: absolute;
  bottom: 0;
  left: 0;
  right: 0;
  display: flex;
  align-items: flex-end;
  justify-content: space-between;
  padding: 28rpx;
  background: linear-gradient(to top, rgba(0, 0, 0, 0.55), rgba(0, 0, 0, 0.1) 60%, transparent);
}

.banner-title {
  font-size: 32rpx;
  font-weight: 700;
  color: #fff;
  letter-spacing: 0.5rpx;
}

.banner-subtitle {
  display: block;
  font-size: 22rpx;
  color: rgba(255, 255, 255, 0.8);
  margin-top: 6rpx;
}

.banner-cta {
  flex-shrink: 0;
  padding: 10rpx 30rpx;
  background: rgba(255, 255, 255, 0.95);
  border-radius: 30rpx;
  margin-left: 16rpx;
  backdrop-filter: blur(8rpx);
}

.banner-cta-text {
  font-size: 22rpx;
  font-weight: 600;
  color: $primary;
}

.banner-dots {
  position: absolute;
  bottom: 16rpx;
  left: 50%;
  transform: translateX(-50%);
  display: flex;
  gap: 10rpx;
}

.banner-dot {
  width: 12rpx;
  height: 6rpx;
  border-radius: 3rpx;
  background: rgba(255, 255, 255, 0.5);
  transition: all 0.35s cubic-bezier(0.4, 0, 0.2, 1);
}

.banner-dot.active {
  width: 36rpx;
  background: $surface;
}

/* Quick entry */
.quick-entry {
  display: flex;
  justify-content: space-around;
  margin: 24rpx 28rpx 0;
  padding: 28rpx 8rpx 24rpx;
  background: $surface;
  border-radius: 28rpx;
  border: 1rpx solid $border-soft;
  box-shadow: $shadow-sm;
}

.quick-entry-item {
  display: flex;
  flex-direction: column;
  align-items: center;
  transition: transform 0.2s;
}

.quick-entry-item:active {
  transform: scale(0.92);
}

.quick-entry-icon {
  width: 96rpx;
  height: 96rpx;
  border-radius: 28rpx;
  display: flex;
  align-items: center;
  justify-content: center;
  box-shadow: 0 8rpx 18rpx rgba(35, 41, 68, 0.06);
  transition: box-shadow 0.2s;
}

.quick-entry-item:active .quick-entry-icon {
  box-shadow: 0 2rpx 6rpx rgba(0, 0, 0, 0.08);
}

.quick-entry-icon .icon {
  font-size: 42rpx;
}

.quick-entry-label {
  margin-top: 14rpx;
  font-size: 22rpx;
  color: $text-secondary;
}

/* Study code card */
.code-card {
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin: 24rpx 28rpx 0;
  padding: 32rpx;
  border-radius: 30rpx;
  background: $gradient-primary;
  box-shadow: $shadow-float;
  transition: transform 0.2s;
}

.code-card:active {
  transform: scale(0.98);
}

.code-card-title {
  font-size: 30rpx;
  font-weight: 700;
  color: #fff;
}

.code-card-desc {
  display: block;
  font-size: 22rpx;
  color: rgba(255, 255, 255, 0.75);
  margin-top: 6rpx;
}

.code-card-action {
  display: inline-flex;
  align-items: center;
  gap: 4rpx;
  font-size: 22rpx;
  font-weight: 500;
  color: rgba(255, 255, 255, 0.95);
  margin-top: 18rpx;
  padding: 6rpx 20rpx;
  background: rgba(255, 255, 255, 0.18);
  border-radius: 20rpx;
}

.code-card-qr {
  width: 108rpx;
  height: 108rpx;
  border: 3rpx dashed rgba(255, 255, 255, 0.35);
  border-radius: 16rpx;
  display: flex;
  align-items: center;
  justify-content: center;
  background: rgba(255, 255, 255, 0.12);
}

.code-card-qr-icon {
  font-size: 52rpx;
  color: #fff;
}

/* Section */
.section {
  margin-top: 32rpx;
}

.section-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 0 28rpx 20rpx;
}

.section-title {
  font-size: 32rpx;
  font-weight: 700;
  color: $text-primary;
  position: relative;
  padding-left: 16rpx;

  &::before {
    content: '';
    position: absolute;
    left: 0;
    top: 4rpx;
    bottom: 4rpx;
    width: 6rpx;
    border-radius: 3rpx;
    background: linear-gradient(180deg, $primary, $purple);
  }
}

.section-more {
  font-size: 22rpx;
  color: $text-muted;
  display: flex;
  align-items: center;
  gap: 4rpx;
}

/* Activity grid */
.activity-grid {
  display: flex;
  flex-wrap: wrap;
  justify-content: space-between;
  padding: 0 28rpx;
  row-gap: 20rpx;
}

.activity-card {
  width: 337rpx;
  box-sizing: border-box;
  margin-bottom: 20rpx;
  background: $surface;
  border-radius: 24rpx;
  overflow: hidden;
  box-shadow: $shadow-card;
  border: 1rpx solid $border-soft;
  transition: transform 0.2s;
}

.activity-card:active {
  transform: scale(0.97);
}

.activity-cover {
  width: 100%;
  height: 200rpx;
}

.activity-info {
  padding: 18rpx;
}

.activity-title {
  font-size: 26rpx;
  font-weight: 600;
  color: $text-primary;
  display: -webkit-box;
  -webkit-line-clamp: 1;
  -webkit-box-orient: vertical;
  overflow: hidden;
}

.activity-desc {
  display: block;
  font-size: 22rpx;
  color: $text-secondary;
  margin-top: 6rpx;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.activity-count {
  display: block;
  font-size: 20rpx;
  color: $text-muted;
  margin-top: 10rpx;
}
</style>
