<template>
  <view class="page" :class="themeClass">
    <scroll-view
      class="content-scroll"
      scroll-y
      refresher-enabled
      :refresher-triggered="refreshing"
      @refresherrefresh="onPullDownRefresh"
      @scrolltolower="loadMore"
    >
      <view class="hero">
        <view class="hero-glow" />

        <view class="hero-head">
          <view class="hero-main">
            <view class="hero-eyebrow">
              <view class="icon icon-star hero-eyebrow-icon" />
              <text class="hero-label">积分账户</text>
            </view>
            <view v-if="heroLoading" class="hero-skeleton" />
            <view v-if="!heroLoading" class="hero-value-row">
              <text class="hero-value">{{ balance }}</text>
              <text class="hero-unit">积分</text>
            </view>
            <view v-if="!heroLoading && balance >= 100" class="hero-convert">
              <text class="hero-convert-text">可抵扣 {{ deductValueText }}</text>
            </view>
            <text v-if="heroError" class="hero-error">积分加载失败，下拉刷新重试</text>
          </view>
          <view class="hero-medal">
            <view class="hero-medal-inner">
              <view class="icon icon-star hero-medal-icon" />
            </view>
          </view>
        </view>

        <view class="hero-flow">
          <view class="hero-flow-head">
            <text class="hero-flow-title">积分轨迹</text>
            <text class="hero-flow-rate">100 积分 = ¥1</text>
          </view>
          <view class="hero-flow-track">
            <view class="hero-flow-earned" :style="{ width: earnedPercent + '%' }" />
            <view class="hero-flow-spent" :style="{ width: spentPercent + '%' }" />
          </view>
          <view class="hero-stats">
            <view class="hero-stat">
              <view class="hero-stat-dot earned" />
              <view class="hero-stat-main">
                <text class="hero-stat-label">累计签到获得</text>
                <text class="hero-stat-value">{{ totalEarned }}</text>
              </view>
            </view>
            <view class="hero-stat">
              <view class="hero-stat-dot spent" />
              <view class="hero-stat-main">
                <text class="hero-stat-label">累计抵扣使用</text>
                <text class="hero-stat-value">{{ totalSpent }}</text>
              </view>
            </view>
          </view>
        </view>
      </view>

      <view class="filter-card">
        <view
          v-for="item in filters"
          :key="item.value"
          :class="['filter-item', { active: currentType === item.value }]"
          @tap="changeFilter(item.value)"
        >
          <text class="filter-text">{{ item.label }}</text>
        </view>
      </view>

      <view class="list-section">
        <view v-if="initialLoading" class="skeleton-card">
          <view v-for="index in 4" :key="index" class="skeleton-row">
            <view class="skeleton-icon" />
            <view class="skeleton-main">
              <view class="skeleton-line title" />
              <view class="skeleton-line sub" />
            </view>
            <view class="skeleton-amount" />
          </view>
        </view>

        <view v-if="!initialLoading && loadError" class="state-card">
          <view class="state-icon error">
            <text class="state-icon-text">!</text>
          </view>
          <text class="state-title">积分记录加载失败</text>
          <text class="state-desc">请检查网络后重试</text>
          <view class="state-btn" @tap="retryLoad">
            <text class="state-btn-text">重新加载</text>
          </view>
        </view>

        <view v-if="!initialLoading && !loadError && records.length === 0" class="state-card">
          <view class="state-icon empty">
            <view class="icon icon-star state-icon-glyph" />
          </view>
          <text class="state-title">还没有积分记录</text>
          <text class="state-desc">签到获得积分、下单抵扣积分后，都会在这里留下明细</text>
          <view class="state-btn" @tap="goCheckin">
            <text class="state-btn-text">去签到赚积分</text>
          </view>
        </view>

        <view v-if="!initialLoading && !loadError && records.length > 0" class="record-groups">
          <view v-for="group in groups" :key="group.key" class="month-group">
            <text class="month-label">{{ group.label }}</text>
            <view class="record-card">
              <view
                v-for="(item, index) in group.items"
                :key="item.id"
                class="record-item"
                :class="{ 'record-item-last': index === group.items.length - 1 }"
              >
                <view :class="['record-icon', item.type]">
                  <view :class="['icon', iconClass(item), 'record-icon-glyph']" />
                </view>

                <view class="record-main">
                  <view class="record-title-row">
                    <text class="record-title">{{ recordTitle(item) }}</text>
                    <view v-if="item.bonus_points > 0" class="bonus-tag">
                      <text class="bonus-tag-text">周奖励 +{{ item.bonus_points }}</text>
                    </view>
                  </view>

                  <text v-if="item.type === 'checkin'" class="record-sub">{{ checkinSub(item) }}</text>
                  <text
                    v-if="item.type !== 'checkin' && item.booking"
                    class="record-sub strong"
                  >{{ item.booking.title }}</text>
                  <text
                    v-if="item.type !== 'checkin' && item.booking"
                    class="record-sub"
                  >{{ item.booking.subtitle }}</text>
                  <text class="record-time">{{ formatTime(item.occurred_at) }}</text>
                </view>

                <view class="record-amount">
                  <text :class="['record-points', item.points > 0 ? 'income' : 'expense']">
                    {{ pointsText(item) }}
                  </text>
                  <text v-if="item.points_discount > 0" class="record-discount">
                    {{ item.type === 'refund' ? '退回' : '抵扣' }} ¥{{ formatDiscount(item.points_discount) }}
                  </text>
                </view>
              </view>
            </view>
          </view>

          <view class="load-footer">
            <text v-if="loadingMore" class="footer-text">加载中...</text>
            <text v-if="!loadingMore && !hasMore" class="footer-text">没有更多记录了</text>
          </view>
        </view>
      </view>

      <view class="bottom-safe" />
    </scroll-view>
  </view>
</template>

<script>
import { getPointsRecords } from '@/api/checkin'
import { ensureLogin } from '@/utils/auth'
import { formatDateTime, formatMoney } from '@/utils/formatters'

const PAGE_SIZE = 20

export default {
  data() {
    return {
      balance: 0,
      totalEarned: 0,
      totalSpent: 0,
      heroLoading: true,
      heroError: false,
      currentType: 'all',
      filters: [
        { label: '全部', value: 'all' },
        { label: '签到', value: 'checkin' },
        { label: '抵扣', value: 'deduction' },
        { label: '退还', value: 'refund' },
      ],
      records: [],
      page: 1,
      hasMore: true,
      initialLoading: false,
      loadingMore: false,
      refreshing: false,
      loadError: false,
      requestVersion: 0,
    }
  },

  computed: {
    groups() {
      const groups = []
      const index = {}
      this.records.forEach((item) => {
        const key = this.monthKey(item.occurred_at)
        if (!index[key]) {
          index[key] = {
            key,
            label: this.monthLabel(item.occurred_at),
            items: [],
          }
          groups.push(index[key])
        }
        index[key].items.push(item)
      })
      return groups
    },

    deductValueText() {
      return `¥${formatMoney(Math.floor(this.balance / 100))}`
    },

    earnedPercent() {
      const total = this.totalEarned + this.totalSpent
      return total > 0 ? Math.round((this.totalEarned / total) * 100) : 0
    },

    spentPercent() {
      const total = this.totalEarned + this.totalSpent
      return total > 0 ? 100 - Math.round((this.totalEarned / total) * 100) : 0
    },
  },

  onLoad() {
    if (!ensureLogin()) return
    this.loadRecords({ reset: true })
  },

  methods: {
    async loadRecords({ reset = false } = {}) {
      if (!reset && (this.initialLoading || this.loadingMore)) return
      if (!reset && !this.hasMore) return

      const requestVersion = this.requestVersion + 1
      this.requestVersion = requestVersion
      const requestType = this.currentType
      const nextPage = reset ? 1 : this.page + 1

      if (reset) {
        this.initialLoading = true
        this.loadError = false
      } else {
        this.loadingMore = true
      }

      try {
        const data = await getPointsRecords({
          page: nextPage,
          page_size: PAGE_SIZE,
          type: requestType,
        })
        if (requestVersion !== this.requestVersion || requestType !== this.currentType) return

        const items = Array.isArray(data.items) ? data.items : []
        this.balance = Number(data.balance) || 0
        this.totalEarned = Number(data.total_earned) || 0
        this.totalSpent = Number(data.total_spent) || 0
        this.heroError = false
        this.records = reset ? items : this.records.concat(items)
        this.page = Number(data.page) || nextPage
        this.hasMore = Boolean(data.has_more)
        this.loadError = false
      } catch {
        if (requestVersion !== this.requestVersion || requestType !== this.currentType) return
        if (reset) {
          this.records = []
          this.loadError = true
          this.heroError = true
        } else {
          uni.showToast({ title: '加载更多失败，请重试', icon: 'none' })
        }
      } finally {
        if (requestVersion === this.requestVersion) {
          this.initialLoading = false
          this.loadingMore = false
          this.refreshing = false
          this.heroLoading = false
          uni.stopPullDownRefresh()
        }
      }
    },

    changeFilter(type) {
      if (this.currentType === type) return
      this.currentType = type
      this.records = []
      this.page = 1
      this.hasMore = true
      this.loadRecords({ reset: true })
    },

    onPullDownRefresh() {
      this.refreshing = true
      this.loadRecords({ reset: true })
    },

    loadMore() {
      this.loadRecords()
    },

    retryLoad() {
      this.loadRecords({ reset: true })
    },

    goCheckin() {
      uni.navigateTo({ url: '/pages-sub/checkin/index' })
    },

    recordTitle(item) {
      if (item.type === 'checkin') return '签到奖励'
      if (item.type === 'refund') return '取消订单退还积分'
      return '积分抵扣'
    },

    checkinSub(item) {
      const dateText = this.formatDate(item.checkin_date)
      const streakText = item.streak > 0 ? ` · 连续签到 ${item.streak} 天` : ''
      return `签到日期 ${dateText}${streakText}`
    },

    iconClass(item) {
      if (item.type === 'checkin') return 'icon-calendar-plus'
      if (item.type === 'refund') return 'icon-shield-check'
      return 'icon-order'
    },

    pointsText(item) {
      const points = Number(item.points) || 0
      return points > 0 ? `+${points}` : String(points)
    },

    formatDiscount(value) {
      return formatMoney(value)
    },

    formatTime(value) {
      return formatDateTime(value)
    },

    formatDate(value) {
      if (!value) return '-'
      return String(value).slice(0, 10).replace(/-/g, '.')
    },

    monthKey(value) {
      if (!value) return 'unknown'
      return String(value).slice(0, 7)
    },

    monthLabel(value) {
      if (!value) return '更早'
      const [year, month] = String(value).slice(0, 7).split('-')
      return `${year}年${Number(month)}月`
    },
  },
}
</script>

<style lang="scss" scoped>
.page {
  min-height: 100vh;
  background: $bg-color;
}

.content-scroll {
  height: 100vh;
}

.hero {
  position: relative;
  margin: 32rpx 32rpx 0;
  padding: 36rpx 36rpx 30rpx;
  border-radius: $radius-xl;
  background: linear-gradient(158deg, #2b251d 0%, #1b1814 52%, #141110 100%);
  border: 1rpx solid rgba(234, 179, 8, 0.22);
  box-shadow: 0 24rpx 56rpx rgba(28, 25, 23, 0.28);
  overflow: hidden;
}

.hero-glow {
  position: absolute;
  width: 440rpx;
  height: 440rpx;
  top: -210rpx;
  right: -150rpx;
  border-radius: 50%;
  background: linear-gradient(
    150deg,
    rgba(250, 204, 21, 0.28) 0%,
    rgba(202, 138, 4, 0.08) 52%,
    rgba(20, 17, 16, 0) 72%
  );
  pointer-events: none;
}

.hero-head {
  position: relative;
  display: flex;
  align-items: flex-start;
  justify-content: space-between;
  gap: 24rpx;
}

.hero-main {
  flex: 1;
  min-width: 0;
}

.hero-eyebrow {
  display: flex;
  align-items: center;
  gap: 10rpx;
}

.hero-eyebrow-icon {
  font-size: 24rpx;
  color: #eab308;
}

.hero-label {
  font-size: 24rpx;
  line-height: 34rpx;
  letter-spacing: 2rpx;
  color: rgba(250, 247, 240, 0.6);
}

.hero-skeleton {
  width: 240rpx;
  height: 72rpx;
  margin-top: 14rpx;
  border-radius: 999rpx;
  background: rgba(250, 247, 240, 0.14);
}

.hero-value-row {
  margin-top: 8rpx;
  display: flex;
  align-items: baseline;
  gap: 12rpx;
}

.hero-value {
  font-size: 84rpx;
  line-height: 92rpx;
  font-weight: 800;
  letter-spacing: -2rpx;
  color: #faf7f0;
}

.hero-unit {
  font-size: 26rpx;
  line-height: 34rpx;
  color: #e8c766;
}

.hero-convert {
  display: inline-flex;
  align-items: center;
  margin-top: 16rpx;
  padding: 6rpx 18rpx;
  border-radius: 999rpx;
  background: rgba(234, 179, 8, 0.12);
  border: 1rpx solid rgba(234, 179, 8, 0.26);
}

.hero-convert-text {
  font-size: 22rpx;
  line-height: 30rpx;
  font-weight: 600;
  color: #f3d27a;
}

.hero-error {
  display: block;
  margin-top: 12rpx;
  font-size: 22rpx;
  line-height: 30rpx;
  color: rgba(250, 247, 240, 0.7);
}

.hero-medal {
  flex-shrink: 0;
  width: 100rpx;
  height: 100rpx;
  padding: 5rpx;
  border-radius: 50%;
  background: linear-gradient(140deg, #fde68a 0%, #eab308 48%, #a16207 100%);
  box-shadow: 0 10rpx 24rpx rgba(202, 138, 4, 0.32);
}

.hero-medal-inner {
  width: 100%;
  height: 100%;
  border-radius: 50%;
  border: 2rpx solid rgba(253, 230, 138, 0.32);
  background: #1b1814;
  display: flex;
  align-items: center;
  justify-content: center;
}

.hero-medal-icon {
  font-size: 42rpx;
  color: #facc15;
}

.hero-flow {
  position: relative;
  margin-top: 34rpx;
}

.hero-flow-head {
  display: flex;
  align-items: center;
  justify-content: space-between;
}

.hero-flow-title {
  font-size: 22rpx;
  line-height: 30rpx;
  letter-spacing: 2rpx;
  color: rgba(250, 247, 240, 0.48);
}

.hero-flow-rate {
  padding: 4rpx 14rpx;
  border-radius: 999rpx;
  background: rgba(234, 179, 8, 0.1);
  font-size: 20rpx;
  line-height: 28rpx;
  color: #e8c766;
}

.hero-flow-track {
  margin-top: 16rpx;
  height: 10rpx;
  border-radius: 999rpx;
  background: rgba(250, 247, 240, 0.08);
  display: flex;
  overflow: hidden;
}

.hero-flow-earned {
  height: 100%;
  background: linear-gradient(90deg, #facc15 0%, #eab308 100%);
  transition: width 0.3s ease;
}

.hero-flow-spent {
  height: 100%;
  background: linear-gradient(90deg, #fb923c 0%, #f97316 100%);
  transition: width 0.3s ease;
}

.hero-stats {
  margin-top: 22rpx;
  display: flex;
  gap: 18rpx;
}

.hero-stat {
  flex: 1;
  min-width: 0;
  padding: 18rpx 20rpx;
  border-radius: 20rpx;
  background: rgba(250, 247, 240, 0.05);
  border: 1rpx solid rgba(250, 247, 240, 0.07);
  display: flex;
  align-items: center;
  gap: 14rpx;
}

.hero-stat-dot {
  flex-shrink: 0;
  width: 12rpx;
  height: 12rpx;
  border-radius: 50%;
}

.hero-stat-dot.earned {
  background: #eab308;
  box-shadow: 0 0 0 6rpx rgba(234, 179, 8, 0.14);
}

.hero-stat-dot.spent {
  background: #fb923c;
  box-shadow: 0 0 0 6rpx rgba(251, 146, 60, 0.14);
}

.hero-stat-main {
  flex: 1;
  min-width: 0;
}

.hero-stat-label {
  display: block;
  font-size: 20rpx;
  line-height: 28rpx;
  color: rgba(250, 247, 240, 0.55);
}

.hero-stat-value {
  display: block;
  margin-top: 2rpx;
  font-size: 34rpx;
  line-height: 42rpx;
  font-weight: 700;
  color: #faf7f0;
}

.filter-card {
  margin: 28rpx 32rpx 0;
  padding: 8rpx;
  border-radius: 999rpx;
  background: $surface;
  display: flex;
  box-shadow: $shadow-sm;
}

.filter-item {
  flex: 1;
  height: 64rpx;
  border-radius: 999rpx;
  display: flex;
  align-items: center;
  justify-content: center;
}

.filter-item.active {
  background: $primary;
  box-shadow: $shadow-md;
}

.filter-text {
  font-size: 26rpx;
  line-height: 36rpx;
  font-weight: 600;
  color: $text-secondary;
}

.filter-item.active .filter-text {
  color: $white;
}

.list-section {
  margin: 30rpx 32rpx 0;
}

.month-group {
  margin-bottom: 28rpx;
}

.month-label {
  display: block;
  margin: 0 8rpx 14rpx;
  font-size: 24rpx;
  line-height: 32rpx;
  font-weight: 600;
  color: $text-muted;
  letter-spacing: 1rpx;
}

.record-card {
  border-radius: $radius-lg;
  background: $surface;
  box-shadow: $shadow-card;
  overflow: hidden;
}

.record-item {
  padding: 28rpx;
  display: flex;
  align-items: flex-start;
  gap: 20rpx;
  border-bottom: 1rpx solid $border-soft;
}

.record-item-last {
  border-bottom: none;
}

.record-icon {
  flex-shrink: 0;
  width: 72rpx;
  height: 72rpx;
  border-radius: 20rpx;
  display: flex;
  align-items: center;
  justify-content: center;
}

.record-icon.checkin {
  background: rgba(255, 140, 0, 0.12);
  color: #e67900;
}

.record-icon.deduction {
  background: $primary-light;
  color: $primary;
}

.record-icon.refund {
  background: $success-light;
  color: $success;
}

.record-icon-glyph {
  font-size: 34rpx;
}

.record-main {
  flex: 1;
  min-width: 0;
}

.record-title-row {
  display: flex;
  align-items: center;
  flex-wrap: wrap;
  gap: 10rpx;
}

.record-title {
  font-size: 28rpx;
  line-height: 38rpx;
  font-weight: 700;
  color: $text-primary;
}

.bonus-tag {
  flex-shrink: 0;
  padding: 4rpx 12rpx;
  border-radius: 999rpx;
  background: rgba(255, 140, 0, 0.12);
}

.bonus-tag-text {
  font-size: 20rpx;
  line-height: 28rpx;
  font-weight: 600;
  color: #e67900;
}

.record-sub {
  display: block;
  margin-top: 8rpx;
  font-size: 24rpx;
  line-height: 34rpx;
  color: $text-secondary;
  word-break: break-all;
}

.record-sub.strong {
  margin-top: 10rpx;
  font-weight: 600;
  color: $text-primary;
}

.record-time {
  display: block;
  margin-top: 10rpx;
  font-size: 22rpx;
  line-height: 30rpx;
  color: $text-muted;
}

.record-amount {
  flex-shrink: 0;
  padding-left: 8rpx;
  display: flex;
  flex-direction: column;
  align-items: flex-end;
}

.record-points {
  font-size: 34rpx;
  line-height: 44rpx;
  font-weight: 700;
}

.record-points.income {
  color: $success;
}

.record-points.expense {
  color: #e67900;
}

.record-discount {
  margin-top: 6rpx;
  font-size: 20rpx;
  line-height: 28rpx;
  color: $text-muted;
}

.skeleton-card {
  padding: 8rpx 28rpx;
  border-radius: $radius-lg;
  background: $surface;
  box-shadow: $shadow-sm;
}

.skeleton-row {
  padding: 26rpx 0;
  display: flex;
  align-items: center;
  gap: 20rpx;
}

.skeleton-icon {
  width: 72rpx;
  height: 72rpx;
  border-radius: 20rpx;
  background: $surface-muted;
}

.skeleton-main {
  flex: 1;
  display: flex;
  flex-direction: column;
  gap: 16rpx;
}

.skeleton-line {
  border-radius: 999rpx;
  background: $surface-muted;
}

.skeleton-line.title {
  width: 60%;
  height: 28rpx;
}

.skeleton-line.sub {
  width: 78%;
  height: 22rpx;
}

.skeleton-amount {
  width: 96rpx;
  height: 32rpx;
  border-radius: 999rpx;
  background: $surface-muted;
}

.state-card {
  min-height: 420rpx;
  border-radius: $radius-lg;
  background: $surface;
  box-shadow: $shadow-sm;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  padding: 48rpx 32rpx;
  text-align: center;
}

.state-icon {
  width: 96rpx;
  height: 96rpx;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
}

.state-icon.empty {
  color: $primary;
  background: $primary-light;
}

.state-icon.error {
  color: $danger;
  background: $danger-light;
}

.state-icon-glyph {
  font-size: 42rpx;
}

.state-icon-text {
  font-size: 42rpx;
  font-weight: 700;
}

.state-title {
  display: block;
  margin-top: 24rpx;
  font-size: 30rpx;
  line-height: 42rpx;
  font-weight: 700;
  color: $text-primary;
}

.state-desc {
  display: block;
  margin-top: 10rpx;
  font-size: 24rpx;
  line-height: 34rpx;
  color: $text-muted;
}

.state-btn {
  margin-top: 30rpx;
  height: 68rpx;
  padding: 0 34rpx;
  border-radius: 999rpx;
  background: $primary;
  display: flex;
  align-items: center;
  justify-content: center;
  box-shadow: $shadow-md;
}

.state-btn-text {
  font-size: 24rpx;
  font-weight: 600;
  color: $white;
}

.load-footer {
  height: 82rpx;
  display: flex;
  align-items: center;
  justify-content: center;
}

.footer-text {
  font-size: 22rpx;
  color: $text-muted;
}

.bottom-safe {
  height: calc(40rpx + env(safe-area-inset-bottom));
}
</style>
