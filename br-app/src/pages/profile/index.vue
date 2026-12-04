<template>
  <view class="page" :class="themeClass">
    <view v-if="userStore.isLoggedIn" class="profile">
      <view class="profile-header">
        <view class="settings-entry" @tap="navigateTo('/pages-sub/settings/index')">
          <view class="settings-dot" />
          <view class="settings-dot" />
          <view class="settings-dot" />
        </view>
        <view class="avatar-wrap" :class="{ 'is-vip': userStore.isVip }" @tap="onTapAvatar">
          <view class="avatar">
            <image v-if="userStore.avatar" class="avatar-image" :src="userStore.avatar" mode="aspectFill" />
            <text v-else class="avatar-text">{{ avatarText }}</text>
          </view>
          <view v-if="userStore.isVip" class="avatar-crown" aria-hidden="true">
            <view class="crown-glow" />
            <view class="crown-peak p1" />
            <view class="crown-peak p2" />
            <view class="crown-peak p3" />
            <view class="crown-peak p4" />
            <view class="crown-peak p5" />
            <view class="crown-band">
              <view class="crown-stud" />
              <text class="crown-vip-text">VIP</text>
              <view class="crown-stud" />
            </view>
          </view>
        </view>
        <view class="user-info">
          <view class="name-row">
            <text class="nickname">{{ userStore.nickname || '学习达人' }}</text>
          </view>
          <text class="phone">已累计学习 {{ studyHoursText }}</text>
          <text v-if="userStore.signature" class="signature">{{ signatureDisplay }}</text>
        </view>
      </view>

      <view class="stats-card">
        <view class="stat-item wide" @tap="navigateTo('/pages-sub/wallet/transactions')">
          <text class="stat-value">¥{{ walletBalanceText }}</text>
          <text class="stat-label">钱包余额</text>
        </view>
        <view class="stat-divider" />
        <view class="stat-item narrow" @tap="navigateTo('/pages-sub/checkin/index')">
          <text class="stat-value purple">{{ checkinPoints }}</text>
          <text class="stat-label">积分</text>
        </view>
        <view class="stat-divider" />
        <view class="stat-item narrow" @tap="navigateTo('/pages-sub/coupon/index')">
          <text class="stat-value orange">{{ availableCouponCount }}</text>
          <text class="stat-label">卡券</text>
        </view>
        <view class="stat-divider" />
        <view class="stat-item wide" @tap="navigateTo('/pages-sub/study-record/index')">
          <text class="stat-value green">{{ studyHoursText }}</text>
          <text class="stat-label">学习时长</text>
        </view>
      </view>

      <view class="menu-list">
        <view class="menu-section-label">
          <text class="menu-section-text">学习服务</text>
        </view>
        <view class="menu-item" @tap="goToOrders">
          <view class="menu-icon purple">
            <view class="order-clipboard-icon" />
          </view>
          <text class="menu-item-text">学习订单</text>
          <text class="menu-item-meta">{{ inProgressOrderText }}</text>
          <view class="icon icon-arrow-right menu-arrow" />
        </view>
        <view class="menu-item" @tap="navigateTo('/pages-sub/study-record/index')">
          <view class="menu-icon blue">
            <view class="history-icon" />
          </view>
          <text class="menu-item-text">学习记录</text>
          <text class="menu-item-meta">查看全部</text>
          <view class="icon icon-arrow-right menu-arrow" />
        </view>
        <view class="menu-item" @tap="navigateTo('/pages-sub/checkin/index')">
          <view class="menu-icon orange">
            <view class="icon icon-fire fire-icon" />
          </view>
          <text class="menu-item-text">每日签到</text>
          <text class="menu-item-meta">{{ checkinMetaText }}</text>
          <view class="icon icon-arrow-right menu-arrow" />
        </view>
        <view class="menu-item" @tap="navigateTo('/pages-sub/favorites/index')">
          <view class="menu-icon teal">
            <view class="store-icon" />
          </view>
          <text class="menu-item-text">我的关注</text>
          <text class="menu-item-meta">{{ followSummary }}</text>
          <view class="icon icon-arrow-right menu-arrow" />
        </view>
        <!-- 整块菜单已在 v-if="userStore.isLoggedIn" 内，无需重复登录判定 -->
        <view class="menu-item" @tap="navigateTo('/pages-sub/review/list?mine=1')">
          <view class="menu-icon orange">
            <text class="review-star-icon">★</text>
          </view>
          <text class="menu-item-text">我的评价</text>
          <text class="menu-item-meta">{{ reviewSummary }}</text>
          <view class="icon icon-arrow-right menu-arrow" />
        </view>
        <view class="menu-item" @tap="navigateTo('/pages-sub/notifications/index')">
          <view class="menu-icon blue">
            <view class="icon icon-bell message-icon" />
          </view>
          <text class="menu-item-text">我的消息</text>
          <text class="menu-item-meta">{{ unreadMessageSummary }}</text>
          <view class="icon icon-arrow-right menu-arrow" />
        </view>

        <view class="menu-divider" />
        <view class="menu-section-label">
          <text class="menu-section-text">会员服务</text>
        </view>
        <view class="menu-item" @tap="navigateTo('/pages-sub/qrcode/index')">
          <view class="menu-icon purple">
            <view class="qr-icon" />
          </view>
          <text class="menu-item-text">我的学习码</text>
          <text class="menu-item-meta">到店核销</text>
          <view class="icon icon-arrow-right menu-arrow" />
        </view>
        <view class="menu-item" @tap="navigateTo('/pages-sub/certification/index')">
          <view class="menu-icon orange">
            <view class="cert-shield-icon" />
          </view>
          <text class="menu-item-text">认证管理</text>
          <text class="menu-item-meta">{{ verifiedCertificationText }}</text>
          <view class="icon icon-arrow-right menu-arrow" />
        </view>
        <view class="menu-item" @tap="navigateTo('/pages-sub/recharge/index')">
          <view class="menu-icon green">
            <view class="wallet-icon" />
          </view>
          <text class="menu-item-text">钱包充值</text>
          <text class="menu-item-meta">充值钱包</text>
          <view class="icon icon-arrow-right menu-arrow" />
        </view>
        <view class="menu-item" @tap="navigateTo('/pages-sub/wallet/transactions')">
          <view class="menu-icon blue">
            <view class="bill-icon" />
          </view>
          <text class="menu-item-text">钱包流水</text>
          <text class="menu-item-meta">交易明细</text>
          <view class="icon icon-arrow-right menu-arrow" />
        </view>
        <view class="menu-item" @tap="navigateTo('/pages-sub/coupon/index')">
          <view class="menu-icon orange">
            <view class="ticket-icon" />
          </view>
          <text class="menu-item-text">卡券包</text>
          <text class="menu-item-meta">{{ availableCouponCount }}张可用</text>
          <view class="icon icon-arrow-right menu-arrow" />
        </view>

        <view class="menu-divider" />
        <view class="menu-section-label">
          <text class="menu-section-text">其他</text>
        </view>
        <view class="menu-item" @tap="navigateTo('/pages-sub/settings/index')">
          <view class="menu-icon gray">
            <view class="settings-icon" />
          </view>
          <text class="menu-item-text">设置</text>
          <view class="icon icon-arrow-right menu-arrow" />
        </view>
      </view>

      <view class="member-card" @tap="handleMemberCardTap">
        <view>
          <text class="member-title">{{ userStore.isVip ? '超级会员' : '升级超级会员' }}</text>
          <text class="member-desc">
            {{ userStore.isVip ? '8折优惠与专属权益已生效' : '享8折优惠 + 专属座位 + 优先预约' }}
          </text>
        </view>
        <view :class="['member-action', { disabled: userStore.isVip }]">
          <text class="member-action-text">{{ userStore.isVip ? '已是会员' : '立即开通' }}</text>
        </view>
      </view>

      <button class="logout-btn" @tap="handleLogout">退出登录</button>
    </view>
    <view v-else class="not-logged-in">
      <image class="logo" src="https://img.yichengpai.cn/images/logo/logo.png" mode="aspectFit" />
      <text class="title">去静界</text>
      <text class="desc">觅知几，好好学习，遇见更好的自己~</text>
      <button class="login-btn" @tap="goLogin">去登录</button>
    </view>
  </view>
</template>

<script>
import { useUserStore } from '@/store/modules/user'
import { getCoupons } from '@/api/coupons'
import { getMonthlySummary } from '@/api/studyRecords'
import { getBalance } from '@/api/wallet'
import { getReviewList } from '@/api/review'
import { getNotificationUnreadSummary } from '@/api/notifications'
import { getAllFollowedCategories } from '@/services/followedRooms'
import { formatAmount, formatMoney } from '@/utils/formatters'
import { fetchBookingsPage } from '@/services/bookingPageService'
import { getUserCertifications } from '@/api/certification'
import { getCheckinSummary } from '@/api/checkin'

export default {
  data() {
    return {
      userStore: useUserStore(),
      checkinStreak: 0,
      checkinPoints: 0,
      walletBalance: 0,
      availableCouponCount: 0,
      totalStudyHours: 0,
      profileRequestId: 0,
      followedRooms: [],
      followTotalCount: 0,
      reviewCount: 0,
      unreadMessageCount: 0,
      inProgressOrderCount: 0,
      verifiedCertificationCount: 0,
    }
  },
  computed: {
    avatarText() {
      return (this.userStore.nickname || this.userStore.phone || 'U').charAt(0).toUpperCase()
    },
    signatureDisplay() {
      const sig = this.userStore.signature || ''
      return sig.length > 20 ? sig.slice(0, 20) + '......' : sig
    },
    walletBalanceText() {
      return this.formatMoney(this.walletBalance)
    },
    studyHoursText() {
      return `${this.formatHours(this.totalStudyHours)}h`
    },
    followedRoomsSummary() {
      return this.followTotalCount > 0 ? `${this.followTotalCount}项关注` : '暂无关注'
    },
    followSummary() {
      return this.followTotalCount > 0 ? `${this.followTotalCount}项关注` : ''
    },
    reviewSummary() {
      return this.reviewCount > 0 ? `${this.reviewCount}条评论` : ''
    },
    unreadMessageSummary() {
      return this.unreadMessageCount > 0 ? `${this.unreadMessageCount}条未读` : ''
    },
    inProgressOrderText() {
      return this.inProgressOrderCount > 0 ? `${this.inProgressOrderCount}项进行中` : ''
    },
    verifiedCertificationText() {
      return this.verifiedCertificationCount > 0 ? `${this.verifiedCertificationCount}项已认证` : ''
    },
    checkinMetaText() {
      return this.checkinStreak > 0 ? `已连签${this.checkinStreak}天` : '今日签到领积分'
    },
  },
  onShow() {
    if (this.userStore.isLoggedIn) {
      this.loadFollowedRooms()
      this.loadProfileStats()
    }
  },
  methods: {
    goLogin() {
      uni.navigateTo({ url: '/pages-sub/login/login' })
    },
    handleLogout() {
      uni.showModal({
        title: '确认退出登陆？',
        content: '退出后需要重新登录才能使用预约功能',
        confirmText: '确认退出',
        confirmColor: '#f87171',
        success: async (res) => {
          if (res.confirm) {
            await this.userStore.logout()
          }
        },
      })
    },
    navigateTo(url) {
      uni.navigateTo({ url })
    },
    onTapAvatar() {
      if (!this.userStore.avatar) {
        uni.showToast({ title: '暂无头像', icon: 'none' })
        return
      }
      uni.previewImage({
        urls: [this.userStore.avatar],
        current: this.userStore.avatar,
      })
    },
    goToOrders() {
      uni.navigateTo({ url: '/pages-sub/orders/index?currentTab=in_progress' })
    },
    handleMemberCardTap() {
      if (this.userStore.isVip) return
      this.navigateTo('/pages-sub/membership/index')
    },
    async loadFollowedRooms() {
      try {
        const categories = await getAllFollowedCategories()
        this.followedRooms = [
          ...categories.studyRooms,
          ...categories.trainingRooms,
          ...categories.courses,
          ...categories.teachers,
        ]
        this.followTotalCount = this.followedRooms.length
      } catch {
        this.followTotalCount = 0
      }
    },
    async loadProfileStats() {
      const requestId = ++this.profileRequestId
      const month = this.currentMonthString()
      const [balanceResult, couponResult, studyResult, , reviewResult, unreadResult, orderResult, certResult, checkinResult] = await Promise.allSettled([
        getBalance(),
        getCoupons('available'),
        getMonthlySummary({ month }),
        this.userStore.fetchUserInfo(),
        getReviewList({ mine: true, page_size: 1 }),
        getNotificationUnreadSummary(),
        fetchBookingsPage({ page: 1, page_size: 1, status: 'in_progress' }),
        getUserCertifications(),
        getCheckinSummary({ month }),
      ])

      if (requestId !== this.profileRequestId) return

      this.walletBalance = balanceResult.status === 'fulfilled'
        ? (balanceResult.value?.balance || 0)
        : 0

      if (couponResult.status === 'fulfilled') {
        const coupons = Array.isArray(couponResult.value)
          ? couponResult.value
          : (couponResult.value?.items || [])
        this.availableCouponCount = coupons.length
      } else {
        this.availableCouponCount = 0
      }

      this.totalStudyHours = studyResult.status === 'fulfilled'
        ? (studyResult.value?.total_hours || 0)
        : 0

      this.reviewCount = reviewResult.status === 'fulfilled'
        ? (reviewResult.value?.total || 0)
        : 0

      this.unreadMessageCount = unreadResult.status === 'fulfilled'
        ? (unreadResult.value?.total_unread || 0)
        : 0

      // 进行中的订单数量
      if (orderResult.status === 'fulfilled') {
        this.inProgressOrderCount = orderResult.value?.total || 0
      } else {
        this.inProgressOrderCount = 0
      }

      // 已认证的数量
      if (certResult.status === 'fulfilled') {
        const certs = certResult.value || []
        this.verifiedCertificationCount = certs.filter(c => ['approved', 'verified'].includes(c.status)).length
      } else {
        this.verifiedCertificationCount = 0
      }

      if (checkinResult.status === 'fulfilled') {
        this.checkinStreak = checkinResult.value?.streak || 0
        this.checkinPoints = checkinResult.value?.points || 0
      } else {
        this.checkinStreak = 0
        this.checkinPoints = 0
      }
    },
    currentMonthString() {
      const now = new Date()
      const month = String(now.getMonth() + 1).padStart(2, '0')
      return `${now.getFullYear()}-${month}`
    },
    formatMoney(value) {
      return formatMoney(value)
    },
    formatHours(value) {
      return formatAmount(value)
    },
  },
}
</script>

<style lang="scss" scoped>
.page {
  min-height: 100vh;
  background: linear-gradient(180deg, $bg-warm 0, $bg-color 460rpx);
}

.profile {
  padding-bottom: 40rpx;
}

.not-logged-in {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  height: 100vh;
  gap: 24rpx;

  .logo {
    width: 160rpx;
    height: 160rpx;
    margin-bottom: 16rpx;
  }
}

.title {
  font-size: 48rpx;
  font-weight: 700;
  color: $text-primary;
}

.desc {
  font-size: 28rpx;
  color: $text-secondary;
}

.login-btn {
  margin-top: 40rpx;
  width: 400rpx;
  height: 88rpx;
  line-height: 88rpx;
  text-align: center;
  border-radius: 16rpx;
  font-size: 30rpx;
  background: linear-gradient(135deg, $primary, $purple);
  color: #fff;
  box-shadow: 0 8rpx 24rpx rgba(79, 110, 247, 0.25);
  border: none;

  &::after { border: none; }
}

.profile-header {
  position: relative;
  display: flex;
  align-items: center;
  gap: 24rpx;
  padding: 108rpx 32rpx 76rpx;
  background: $gradient-primary;
  overflow: hidden;
}

.profile-header::after {
  content: '';
  position: absolute;
  width: 240rpx;
  height: 240rpx;
  right: -80rpx;
  bottom: -100rpx;
  border-radius: 50%;
  background: rgba(255, 255, 255, 0.08);
}

.settings-entry {
  position: absolute;
  top: 102rpx;
  right: 180rpx;
  width: 56rpx;
  height: 56rpx;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 5rpx;
  background: rgba(255, 255, 255, 0.16);
  border: 1rpx solid rgba(255, 255, 255, 0.24);
  z-index: 5;
}

.settings-dot {
  width: 6rpx;
  height: 6rpx;
  border-radius: 50%;
  background: rgba(255, 255, 255, 0.78);
}

.avatar-wrap {
  position: relative;
  flex-shrink: 0;
  z-index: 1;
}

.avatar {
  width: 128rpx;
  height: 128rpx;
  border-radius: 50%;
  background: rgba(255, 255, 255, 0.2);
  border: 3rpx solid rgba(255, 255, 255, 0.35);
  display: flex;
  align-items: center;
  justify-content: center;
  box-sizing: border-box;
}

.avatar-wrap.is-vip .avatar {
  border-color: rgba(245, 206, 91, 0.95);
  box-shadow: 0 0 0 3rpx rgba(245, 206, 91, 0.28), 0 10rpx 22rpx rgba(90, 56, 0, 0.26);
}

.avatar-crown {
  position: absolute;
  top: -30rpx;
  right: -12rpx;
  z-index: 2;
  width: 96rpx;
  height: 64rpx;
  transform: rotate(10deg);
  transform-origin: 55% 95%;
  pointer-events: none;
}

.crown-glow {
  position: absolute;
  left: 50%;
  bottom: -10rpx;
  width: 112rpx;
  height: 32rpx;
  transform: translateX(-50%);
  border-radius: 50%;
  background: radial-gradient(ellipse at center, rgba(255, 220, 128, 0.5) 0%, rgba(255, 220, 128, 0) 70%);
}

.crown-peak {
  position: absolute;
  bottom: 17rpx;
  width: 12rpx;
  height: 22rpx;
  border-radius: 999rpx 999rpx 4rpx 4rpx;
  background: linear-gradient(180deg, #fff6d6 0%, #ffe08a 30%, #f7c948 62%, #d99a14 100%);
  box-shadow: inset 0 2rpx 1rpx rgba(255, 255, 255, 0.95), inset 1rpx 0 1rpx rgba(255, 255, 255, 0.4), 0 2rpx 4rpx rgba(122, 74, 0, 0.3);
}

.crown-peak::after {
  content: '';
  position: absolute;
  top: -5rpx;
  left: 50%;
  width: 11rpx;
  height: 11rpx;
  transform: translateX(-50%);
  border-radius: 50%;
  background: radial-gradient(circle at 32% 26%, #fffdf0 0%, #ffe9a6 40%, #eab63a 78%, #c98d16 100%);
  box-shadow: inset -1rpx -1rpx 1rpx rgba(146, 88, 6, 0.35), 0 1rpx 2rpx rgba(122, 74, 0, 0.3);
}

.crown-peak.p1 {
  left: 1rpx;
  transform: rotate(-16deg);
}

.crown-peak.p2 {
  left: 22rpx;
  height: 28rpx;
  transform: rotate(-8deg);
}

.crown-peak.p3 {
  left: 50%;
  width: 14rpx;
  height: 34rpx;
  transform: translateX(-50%);
}

.crown-peak.p3::after {
  top: -6rpx;
  width: 12rpx;
  height: 12rpx;
}

.crown-peak.p4 {
  right: 22rpx;
  height: 28rpx;
  transform: rotate(8deg);
}

.crown-peak.p5 {
  right: 1rpx;
  transform: rotate(16deg);
}

.crown-band {
  position: absolute;
  left: 2rpx;
  right: 2rpx;
  bottom: 0;
  height: 20rpx;
  border-radius: 8rpx 8rpx 12rpx 12rpx;
  background: linear-gradient(180deg, #fff3c4 0%, #ffe08a 22%, #f7c948 52%, #e0a51c 78%, #b97607 100%);
  box-shadow: inset 0 2rpx 1rpx rgba(255, 255, 255, 0.9), inset 0 -1rpx 2rpx rgba(146, 88, 6, 0.45), inset 2rpx 0 2rpx rgba(255, 255, 255, 0.35), 0 4rpx 8rpx rgba(122, 74, 0, 0.32);
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 8rpx;
  overflow: hidden;
}

.crown-band::before {
  content: '';
  position: absolute;
  top: 0;
  left: 6%;
  right: 6%;
  height: 3rpx;
  border-radius: 999rpx;
  background: linear-gradient(90deg, rgba(255, 255, 255, 0) 0%, rgba(255, 255, 255, 0.85) 50%, rgba(255, 255, 255, 0) 100%);
}

.crown-vip-text {
  font-family: Georgia, 'Times New Roman', serif;
  font-size: 12rpx;
  line-height: 1;
  font-weight: 700;
  letter-spacing: 1.2rpx;
  text-indent: 1.2rpx;
  color: #7a4a00;
  text-shadow: 0 1rpx 0 rgba(255, 244, 200, 0.75);
}

.crown-stud {
  width: 6rpx;
  height: 6rpx;
  border-radius: 50%;
  background: radial-gradient(circle at 35% 30%, #fff6d6 0%, #f7c948 55%, #b97607 100%);
  box-shadow: 0 1rpx 1rpx rgba(122, 74, 0, 0.4), inset 0 -1rpx 1rpx rgba(146, 88, 6, 0.4);
}

.avatar-text {
  font-size: 44rpx;
  font-weight: 700;
  color: $white;
}

.avatar-image {
  width: 122rpx;
  height: 122rpx;
  border-radius: 50%;
}

.user-info {
  position: relative;
  z-index: 1;
  min-width: 0;
  flex: 1;
}

.name-row {
  display: flex;
  align-items: center;
  gap: 14rpx;
}

.nickname {
  font-size: 36rpx;
  font-weight: 700;
  color: $white;
  display: block;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.phone {
  font-size: 24rpx;
  color: rgba(255, 255, 255, 0.72);
  display: block;
  margin-top: 10rpx;
}

.signature {
  font-size: 22rpx;
  color: rgba(255, 255, 255, 0.56);
  display: block;
  margin-top: 6rpx;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
  max-width: 100%;
}

.stats-card {
  margin: -34rpx 28rpx 0;
  position: relative;
  z-index: 2;
  background: $surface;
  border-radius: 32rpx;
  padding: 28rpx 0;
  box-shadow: $shadow-card;
  border: 1rpx solid $border-soft;
  display: flex;
  align-items: center;
}

.stat-item {
  flex: 1;
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 8rpx;
}

.stat-item.wide {
  flex: 1.3;
}

.stat-item.narrow {
  flex: 0.8;
}

.stat-value {
  font-size: 32rpx;
  line-height: 1.1;
  font-weight: 700;
  color: $primary;
}

.stat-value.orange {
  color: #e67900;
}

.stat-value.purple {
  color: $purple;
}

.stat-value.green {
  color: $success;
}

.stat-label {
  font-size: 22rpx;
  color: $text-muted;
}

.stat-divider {
  width: 1rpx;
  height: 50rpx;
  background: rgba(45, 52, 54, 0.07);
}

.menu-list {
  margin-top: 24rpx;
  margin-left: 28rpx;
  margin-right: 28rpx;
  background: $surface;
  border-radius: 32rpx;
  overflow: hidden;
  box-shadow: $shadow-card;
  border: 1rpx solid $border-soft;
}

.menu-section-label {
  padding: 22rpx 28rpx 6rpx;
}

.menu-section-text {
  font-size: 22rpx;
  font-weight: 600;
  color: $text-muted;
}

.menu-divider {
  height: 1rpx;
  background: rgba(45, 52, 54, 0.06);
  margin: 12rpx 28rpx;
}

.menu-item {
  display: flex;
  align-items: center;
  padding: 24rpx 28rpx;
  gap: 20rpx;
  transition: background 0.18s $ease-out;
}

.menu-item:active {
  background: $surface-soft;
}

.menu-icon {
  width: 64rpx;
  height: 64rpx;
  border-radius: 18rpx;
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
}

.menu-icon.blue {
  background: $primary-light;
}

.menu-icon.green {
  background: rgba(7, 193, 96, 0.1);
}

.menu-icon.orange {
  background: rgba(255, 149, 0, 0.12);
}

.menu-icon.purple {
  background: rgba(108, 92, 231, 0.1);
}

.menu-icon.gray {
  background: rgba(99, 110, 114, 0.1);
}

.menu-icon.teal {
  background: rgba(0, 184, 148, 0.11);
}

.menu-item-text {
  flex: 1;
  font-size: 28rpx;
  color: $text-primary;
}

.menu-item-meta {
  font-size: 22rpx;
  color: $text-muted;
}

.menu-arrow {
  width: 24rpx;
  height: 24rpx;
  font-size: 24rpx;
  color: $text-muted;
}

.store-icon {
  width: 36rpx;
  height: 30rpx;
  border: 4rpx solid #00a884;
  border-top: none;
  border-radius: 0 0 7rpx 7rpx;
  position: relative;
}

.store-icon::before {
  content: '';
  position: absolute;
  left: -5rpx;
  right: -5rpx;
  top: -14rpx;
  height: 14rpx;
  border-radius: 8rpx 8rpx 4rpx 4rpx;
  background: $success;
}

.store-icon::after {
  content: '';
  position: absolute;
  left: 12rpx;
  bottom: -4rpx;
  width: 8rpx;
  height: 16rpx;
  border-radius: 4rpx 4rpx 0 0;
  background: $success;
}

/* 评价图标直接用 ★ 字形：仓内无 clip-path 先例，而 ★ 已是全站统一的星级表现 */
.review-star-icon {
  font-size: 34rpx;
  line-height: 1;
  color: #ff9500;
}

.message-icon {
  font-size: 34rpx;
  color: $primary;
}

.fire-icon {
  font-size: 34rpx;
  color: #ff9500;
}

.history-icon {
  width: 32rpx;
  height: 32rpx;
  border-radius: 50%;
  border: 4rpx solid $primary;
  position: relative;
}

.history-icon::after {
  content: '';
  position: absolute;
  left: 13rpx;
  top: 5rpx;
  width: 4rpx;
  height: 13rpx;
  border-radius: 4rpx;
  background: $primary;
  transform-origin: bottom center;
  transform: rotate(-42deg);
}

.wallet-icon {
  width: 36rpx;
  height: 28rpx;
  border-radius: 7rpx;
  border: 4rpx solid $success;
  position: relative;
}

.wallet-icon::after {
  content: '';
  position: absolute;
  right: -4rpx;
  top: 7rpx;
  width: 14rpx;
  height: 10rpx;
  border-radius: 5rpx;
  background: $success;
}

.bill-icon {
  width: 34rpx;
  height: 40rpx;
  border-radius: 7rpx;
  border: 4rpx solid $primary;
  position: relative;
}

.bill-icon::before,
.bill-icon::after {
  content: '';
  position: absolute;
  left: 7rpx;
  right: 7rpx;
  height: 4rpx;
  border-radius: 4rpx;
  background: $primary;
}

.bill-icon::before {
  top: 10rpx;
}

.bill-icon::after {
  top: 22rpx;
}

.ticket-icon {
  width: 38rpx;
  height: 26rpx;
  border-radius: 8rpx;
  border: 4rpx solid #e67900;
  position: relative;
}

.ticket-icon::before,
.ticket-icon::after {
  content: '';
  position: absolute;
  top: 8rpx;
  width: 8rpx;
  height: 8rpx;
  border-radius: 50%;
  background: $surface;
}

.ticket-icon::before {
  left: -8rpx;
}

.ticket-icon::after {
  right: -8rpx;
}

.qr-icon {
  width: 36rpx;
  height: 36rpx;
  border: 4rpx solid $purple;
  border-radius: 7rpx;
  position: relative;
}

.qr-icon::before,
.qr-icon::after {
  content: '';
  position: absolute;
  width: 8rpx;
  height: 8rpx;
  background: $purple;
  border-radius: 2rpx;
}

.qr-icon::before {
  left: 6rpx;
  top: 6rpx;
  box-shadow: 16rpx 0 0 $purple, 0 16rpx 0 $purple;
}

.qr-icon::after {
  right: 6rpx;
  bottom: 6rpx;
}

.settings-icon {
  width: 34rpx;
  height: 34rpx;
  border-radius: 50%;
  border: 5rpx solid $text-muted;
  position: relative;
}

.settings-icon::after {
  content: '';
  position: absolute;
  width: 10rpx;
  height: 10rpx;
  border-radius: 50%;
  background: $text-muted;
  left: 50%;
  top: 50%;
  transform: translate(-50%, -50%);
}

.order-clipboard-icon {
  width: 30rpx;
  height: 36rpx;
  border: 4rpx solid $purple;
  border-radius: 6rpx;
  position: relative;
}

.order-clipboard-icon::before {
  content: '';
  position: absolute;
  top: -8rpx;
  left: 50%;
  transform: translateX(-50%);
  width: 16rpx;
  height: 8rpx;
  border-radius: 4rpx 4rpx 0 0;
  background: $purple;
}

.order-clipboard-icon::after {
  content: '';
  position: absolute;
  left: 6rpx;
  right: 6rpx;
  top: 10rpx;
  height: 4rpx;
  border-radius: 2rpx;
  background: $purple;
  box-shadow: 0 8rpx 0 $purple, 0 16rpx 0 $purple;
}

.cert-shield-icon {
  width: 34rpx;
  height: 38rpx;
  position: relative;
}

.cert-shield-icon::before {
  content: '';
  position: absolute;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background: #e67900;
  clip-path: polygon(50% 0%, 100% 12%, 100% 60%, 50% 100%, 0% 60%, 0% 12%);
}

.cert-shield-icon::after {
  content: '';
  position: absolute;
  left: 10rpx;
  top: 12rpx;
  width: 14rpx;
  height: 8rpx;
  border-left: 4rpx solid $white;
  border-bottom: 4rpx solid $white;
  transform: rotate(-45deg);
}

.member-card {
  margin: 24rpx 28rpx 0;
  padding: 28rpx;
  border-radius: 28rpx;
  background: linear-gradient(135deg, #2d356f 0%, $primary 48%, $purple 100%);
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 20rpx;
  overflow: hidden;
  box-shadow: $shadow-float;
}

.member-title {
  display: block;
  font-size: 30rpx;
  font-weight: 700;
  color: $white;
}

.member-desc {
  display: block;
  margin-top: 8rpx;
  font-size: 22rpx;
  color: rgba(255, 255, 255, 0.68);
}

.member-action {
  height: 56rpx;
  padding: 0 24rpx;
  border-radius: 999rpx;
  background: rgba(255, 255, 255, 0.96);
  box-shadow: 0 8rpx 18rpx rgba(35, 41, 68, 0.12);
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
}

.member-action.disabled {
  opacity: 0.72;
}

.member-action-text {
  font-size: 22rpx;
  font-weight: 600;
  color: $primary;
}

.logout-btn {
  margin: 36rpx 28rpx 0;
  height: 88rpx;
  line-height: 88rpx;
  text-align: center;
  border-radius: 22rpx;
  font-size: 28rpx;
  background: $surface;
  box-shadow: $shadow-sm;
  color: $danger;
  border: 1rpx solid rgba(255, 107, 107, 0.18);

  &::after { border: none; }
}
</style>
