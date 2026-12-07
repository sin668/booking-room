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
        <view class="hero-orb orb-large" />
        <view class="hero-orb orb-small" />

        <view class="hero-head">
          <view class="hero-main">
            <view class="hero-label-pill">
              <view class="hero-label-dot" />
              <text class="hero-label">当前积分</text>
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
            <view class="hero-medal-ring ring-outer" />
            <view class="hero-medal-ring ring-mid" />
            <view class="hero-medal-core">
              <view class="icon icon-star hero-medal-icon" />
            </view>
          </view>
        </view>

        <view class="hero-panel">
          <view class="hero-panel-head">
            <text class="hero-panel-title">积分轨迹</text>
            <text class="hero-panel-rate">100 积分 = ¥1</text>
          </view>
          <view class="hero-track">
            <view class="hero-track-earned" :style="{ width: earnedPercent + '%' }" />
            <view class="hero-track-spent" :style="{ width: spentPercent + '%' }" />
          </view>
          <view class="hero-panel-row">
            <view class="hero-row-dot earned" />
            <text class="hero-row-label">累计签到获得</text>
            <text class="hero-row-value">{{ totalEarned }}</text>
          </view>
          <view class="hero-panel-row">
            <view class="hero-row-dot spent" />
            <text class="hero-row-label">累计抵扣使用</text>
            <text class="hero-row-value">{{ totalSpent }}</text>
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
  background: linear-gradient(135deg, $primary 0%, $purple 100%);
  box-shadow: $shadow-float;
  overflow: hidden;
}

.hero-orb {
  position: absolute;
  border-radius: 50%;
  background: rgba(255, 255, 255, 0.12);
  pointer-events: none;
}

.orb-large {
  width: 300rpx;
  height: 300rpx;
  top: -130rpx;
  right: -90rpx;
}

.orb-small {
  width: 150rpx;
  height: 150rpx;
  bottom: -60rpx;
  left: -40rpx;
  background: rgba(255, 255, 255, 0.08);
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

.hero-label-pill {
  display: inline-flex;
  align-items: center;
  gap: 10rpx;
  padding: 6rpx 16rpx 6rpx 14rpx;
  border-radius: 999rpx;
  background: rgba(255, 255, 255, 0.14);
  border: 1rpx solid rgba(255, 255, 255, 0.16);
}

.hero-label-dot {
  width: 10rpx;
  height: 10rpx;
  border-radius: 50%;
  background: #ffd98e;
  box-shadow: 0 0 0 6rpx rgba(255, 217, 142, 0.16);
}

.hero-label {
  font-size: 22rpx;
  line-height: 30rpx;
  letter-spacing: 1rpx;
  color: rgba(255, 255, 255, 0.82);
}

.hero-skeleton {
  width: 240rpx;
  height: 72rpx;
  margin-top: 18rpx;
  border-radius: 999rpx;
  background: rgba(255, 255, 255, 0.22);
}

.hero-value-row {
  margin-top: 14rpx;
  display: flex;
  align-items: baseline;
  gap: 12rpx;
}

.hero-value {
  font-size: 86rpx;
  line-height: 96rpx;
  font-weight: 800;
  letter-spacing: -2rpx;
  color: $white;
}

.hero-unit {
  font-size: 26rpx;
  line-height: 34rpx;
  color: rgba(255, 255, 255, 0.75);
}

.hero-convert {
  display: inline-flex;
  align-items: center;
  margin-top: 12rpx;
  padding: 6rpx 16rpx;
  border-radius: 999rpx;
  background: rgba(255, 255, 255, 0.16);
  border: 1rpx solid rgba(255, 255, 255, 0.2);
}

.hero-convert-text {
  font-size: 22rpx;
  line-height: 30rpx;
  font-weight: 600;
  color: rgba(255, 255, 255, 0.92);
}

.hero-error {
  display: block;
  margin-top: 12rpx;
  font-size: 22rpx;
  line-height: 30rpx;
  color: rgba(255, 255, 255, 0.78);
}

.hero-medal {
  position: relative;
  flex-shrink: 0;
  width: 128rpx;
  height: 128rpx;
}

.hero-medal-ring {
  position: absolute;
  border-radius: 50%;
}

.ring-outer {
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  border: 1rpx solid rgba(255, 255, 255, 0.18);
  background: rgba(255, 255, 255, 0.06);
}

.ring-mid {
  top: 14rpx;
  left: 14rpx;
  right: 14rpx;
  bottom: 14rpx;
  border: 1rpx solid rgba(255, 255, 255, 0.16);
  background: rgba(255, 255, 255, 0.08);
}

.hero-medal-core {
  position: absolute;
  top: 32rpx;
  left: 32rpx;
  right: 32rpx;
  bottom: 32rpx;
  border-radius: 50%;
  background: linear-gradient(140deg, rgba(255, 255, 255, 0.34) 0%, rgba(255, 255, 255, 0.16) 100%);
  border: 1rpx solid rgba(255, 255, 255, 0.4);
  display: flex;
  align-items: center;
  justify-content: center;
}

.hero-medal-icon {
  font-size: 40rpx;
  color: $white;
}

.hero-panel {
  position: relative;
  margin-top: 30rpx;
  padding: 22rpx 24rpx 24rpx;
  border-radius: 26rpx;
  background: rgba(255, 255, 255, 0.1);
  border: 1rpx solid rgba(255, 255, 255, 0.14);
}

.hero-panel-head {
  display: flex;
  align-items: center;
  justify-content: space-between;
}

.hero-panel-title {
  font-size: 22rpx;
  line-height: 30rpx;
  letter-spacing: 2rpx;
  color: rgba(255, 255, 255, 0.66);
}

.hero-panel-rate {
  padding: 4rpx 12rpx;
  border-radius: 999rpx;
  background: rgba(255, 255, 255, 0.1);
  font-size: 20rpx;
  line-height: 28rpx;
  color: #ffe3b3;
}

.hero-track {
  margin-top: 14rpx;
  height: 8rpx;
  border-radius: 999rpx;
  background: rgba(255, 255, 255, 0.16);
  display: flex;
  overflow: hidden;
}

.hero-track-earned {
  height: 100%;
  background: linear-gradient(90deg, rgba(255, 255, 255, 0.85) 0%, #ffffff 100%);
  transition: width 0.3s ease;
}

.hero-track-spent {
  height: 100%;
  background: linear-gradient(90deg, #ffd08a 0%, #ffb25c 100%);
  transition: width 0.3s ease;
}

.hero-panel-row {
  display: flex;
  align-items: center;
  gap: 12rpx;
  margin-top: 18rpx;
}

.hero-row-dot {
  flex-shrink: 0;
  width: 10rpx;
  height: 10rpx;
  border-radius: 50%;
}

.hero-row-dot.earned {
  background: $white;
  box-shadow: 0 0 0 6rpx rgba(255, 255, 255, 0.12);
}

.hero-row-dot.spent {
  background: #ffb25c;
  box-shadow: 0 0 0 6rpx rgba(255, 178, 92, 0.16);
}

.hero-row-label {
  flex: 1;
  min-width: 0;
  font-size: 23rpx;
  line-height: 32rpx;
  color: rgba(255, 255, 255, 0.72);
}

.hero-row-value {
  font-size: 30rpx;
  line-height: 40rpx;
  font-weight: 700;
  color: $white;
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
