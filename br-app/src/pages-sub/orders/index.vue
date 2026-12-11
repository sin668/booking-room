<template>
  <view class="page" :class="themeClass">
    <!-- Status bar spacer -->
    <view :style="{ height: statusBarHeight + 'px', background: 'var(--surface)' }" />

    <!-- Nav bar -->
    <view class="nav-bar">
      <view class="nav-back" @tap="goBack">
        <view class="nav-back-arrow" />
      </view>
      <text class="nav-title">订单</text>
    </view>

    <!-- Status filter tabs -->
    <view class="tabs">
      <view
        v-for="tab in tabs"
        :key="tab.value"
        :class="['tab-item', { active: currentTab === tab.value }]"
        @tap="onSwitchTab(tab.value)"
      >
        <text class="tab-text">{{ tab.label }}</text>
        <view v-if="currentTab === tab.value" class="tab-indicator" />
      </view>
    </view>

    <!-- Order list -->
    <scroll-view
      class="order-scroll"
      scroll-y
      @scrolltolower="onLoadMore"
      refresher-enabled
      :refresher-triggered="refreshing"
      @refresherrefresh="onPullRefresh"
    >
      <!-- Loading skeleton -->
      <view v-if="loading && orders.length === 0" class="loading-state">
        <view v-for="i in 3" :key="i" class="skeleton-card">
          <view class="skeleton-row skeleton-row-header" />
          <view class="skeleton-divider" />
          <view class="skeleton-row" />
          <view class="skeleton-row" />
          <view class="skeleton-row skeleton-row-short" />
        </view>
      </view>

      <!-- Empty state -->
      <view v-else-if="!loading && orders.length === 0" class="empty-state">
        <view class="empty-icon">
          <view class="empty-icon-body" />
          <view class="empty-icon-line" />
          <view class="empty-icon-line short" />
        </view>
        <text class="empty-text">暂无预约记录</text>
        <view class="empty-btn" @tap="goBooking">
          <text class="empty-btn-text">去预约</text>
        </view>
      </view>

      <!-- Order cards -->
      <view v-else class="order-list">
        <view
          v-for="(order, index) in orders"
          :key="order.id"
          :class="['order-card', `status-${order.status}`, `card-enter-${index % 5}`]"
        >
          <!-- Top row: title + status badge -->
          <view class="card-header">
            <view class="store-title-wrap">
              <view :class="['status-dot', `dot-${order.status}`]" />
              <text v-if="isCourseBooking(order)" class="store-name">{{ order.course_name || '课程预约' }}</text>
              <text v-else class="store-name">{{ order.room ? order.room.name : '未知门店' }}</text>
            </view>
            <view :class="['status-badge', `badge-${order.status}`]">
              <text class="status-badge-text">{{ statusLabel(order) }}</text>
            </view>
          </view>

          <!-- Dashed divider -->
          <view class="dashed-divider">
            <view class="dash" v-for="i in 20" :key="i" />
          </view>

          <!-- Seat info (seat booking) -->
          <template v-if="!isCourseBooking(order)">
            <view class="card-info-row">
              <view class="info-icon seat-icon">
                <view class="seat-icon-shape" />
              </view>
              <text class="info-text">{{ seatInfoText(order) }}</text>
            </view>

            <!-- Time -->
            <view class="card-info-row">
              <view class="info-icon clock-icon">
                <view class="clock-icon-circle" />
                <view class="clock-icon-hand" />
              </view>
              <text class="info-text">{{ order.date }} {{ order.start_time }} - {{ order.end_time }}</text>
            </view>
          </template>

          <!-- Course info (course booking) -->
          <template v-else>
            <!-- Teacher row -->
            <view v-if="!isVideoCourse(order)" class="card-info-row">
              <view class="info-icon teacher-icon">
                <image
                  v-if="order.teacher_avatar"
                  class="teacher-avatar-img"
                  :src="order.teacher_avatar"
                  mode="aspectFill"
                />
                <view v-else class="teacher-avatar-placeholder">
                  <view class="icon icon-user teacher-avatar-icon" />
                </view>
              </view>
              <text class="info-text">{{ order.teacher_name ? order.teacher_name + ' 老师' : '待分配老师' }}</text>
              <!-- 1V1 私人定制订单标签 -->
              <view v-if="order.schedule_type === 'custom'" class="custom-tag">
                <text class="custom-tag-text">定制</text>
              </view>
            </view>
            <!-- Start date row (only for pending start) -->
            <view v-if="isOrderPendingStart(order) && startDateText(order)" class="card-info-row">
              <view class="info-icon start-icon">
                <view class="start-icon-dot" />
              </view>
              <text class="info-text">{{ startDateText(order) }}</text>
            </view>
            <!-- End date row (only for completed) -->
            <view v-if="order.status === 'completed' && endDateText(order)" class="card-info-row">
              <view class="info-icon start-icon">
                <view class="start-icon-dot" />
              </view>
              <text class="info-text">{{ endDateText(order) }}</text>
            </view>
            <!-- Schedule row (not for completed) -->
            <view v-if="order.status !== 'completed' && scheduleText(order)" class="card-info-row">
              <view class="info-icon lesson-icon">
                <view class="lesson-icon-dot" />
              </view>
              <text :class="['info-text', 'schedule-text', { expanded: isScheduleExpanded(order) }]" @tap.stop="toggleSchedule(order)">{{ scheduleText(order) }}</text>
            </view>
            <!-- Room row -->
            <view class="card-info-row">
              <view class="info-icon location-icon">
                <view class="icon icon-location location-icon-shape" />
              </view>
              <text class="info-text">{{ order.room ? order.room.name : '未知培训室' }}</text>
            </view>
            <!-- Lesson row: nearest lesson + expandable list (in_progress / pending_start) -->
            <template v-if="order.status !== 'completed' && order.lesson_schedules && order.lesson_schedules.length">
              <!-- Highlight lesson row: only for in_progress orders with highlighted_lesson_id -->
              <view v-if="order.status === 'in_progress' && getHighlightedLesson(order)" class="card-info-row lesson-highlight-row" @tap.stop="toggleLessons(order)">
                <view class="info-icon lesson-icon">
                  <view class="lesson-icon-dot lesson-icon-dot-active" />
                </view>
                <text class="lesson-highlight-text">{{ getHighlightedLesson(order).lesson_title }}   {{ getHighlightedLesson(order).lesson_date }} {{ formatLessonStartTime(getHighlightedLesson(order).lesson_time_slot) }}上课</text>
              </view>
              <!-- Fallback: in_progress without highlighted_lesson_id, use nearest lesson -->
              <view v-if="order.status === 'in_progress' && !getHighlightedLesson(order) && getNearestLesson(order)" class="card-info-row lesson-highlight-row" @tap.stop="toggleLessons(order)">
                <view class="info-icon lesson-icon">
                  <view class="lesson-icon-dot lesson-icon-dot-active" />
                </view>
                <text class="lesson-highlight-text">{{ getNearestLesson(order).lesson_title }}   {{ getNearestLesson(order).lesson_date }} {{ formatLessonStartTime(getNearestLesson(order).lesson_time_slot) }}上课</text>
              </view>
              <!-- Expand toggle for pending_start orders (no highlight)；待确认订单不展示课时上课时间列表 -->
              <view v-if="order.status === 'pending_start'" class="card-info-row lesson-expand-toggle" @tap.stop="toggleLessons(order)">
                <view class="info-icon lesson-icon">
                  <view class="lesson-icon-dot" />
                </view>
                <text :class="['info-text', 'schedule-text', { expanded: isLessonsExpanded(order) }]">已成功预约 {{ order.lesson_schedules.length }}个课时 {{ isLessonsExpanded(order) ? '收起' : '展开' }}</text>
              </view>
              <!-- Expandable lesson list for both in_progress and pending_start -->
              <view v-if="isLessonsExpanded(order)" class="lesson-expand-list">
                <view v-for="(ls, idx) in order.lesson_schedules" :key="ls.id || 'fb-' + idx" :class="['lesson-expand-item', { 'lesson-expand-item-highlighted': order.highlighted_lesson_id && ls.lesson_id === order.highlighted_lesson_id }]">
                  <view :class="['lesson-expand-dot', { 'lesson-expand-dot-highlighted': order.highlighted_lesson_id && ls.lesson_id === order.highlighted_lesson_id }]" />
                  <text :class="['lesson-expand-text', { 'lesson-expand-text-highlighted': order.highlighted_lesson_id && ls.lesson_id === order.highlighted_lesson_id }]">{{ ls.lesson_title }} <template v-if="ls.lesson_date">  {{ ls.lesson_date }} {{ formatLessonStartTime(ls.lesson_time_slot) }}</template></text>
                </view>
              </view>
            </template>
            <!-- Lesson titles (fallback for completed or no lesson_schedules) -->
            <view v-if="order.status === 'completed' && order.lesson_titles && order.lesson_titles.length" class="card-info-row">
              <view class="info-icon lesson-icon">
                <view class="lesson-icon-dot" />
              </view>
              <text class="info-text lesson-titles">{{ order.lesson_titles.join('、') }}</text>
            </view>
          </template>

          <!-- Duration + Price -->
          <view class="card-bottom-row">
            <text v-if="!isCourseBooking(order)" class="duration-text">{{ calcHours(order) }}小时</text>
            <text v-else class="duration-text">{{ (order.lesson_titles || []).length }}课时</text>
            <text class="price-text">
              <text class="price-symbol">¥</text>{{ order.total_price || '0.00' }}
            </text>
          </view>

          <!-- Action row -->
          <view class="card-action-row">
            <view
              v-if="order.payment_status === 'pending' && order.status !== 'cancelled'"
              class="action-btn pay-action-btn"
              @tap="goPay(order)"
            >
              <text class="action-btn-text pay-action-text">去支付</text>
            </view>
            <view
              v-if="order.payment_status === 'pending' && order.status !== 'cancelled' && order.status !== 'in_progress'"
              :class="['action-btn', 'cancel-action-btn', { disabled: cancellingOrderId === order.id }]"
              @tap.stop="confirmCancelBooking(order)"
            >
              <text class="action-btn-text cancel-action-text">
                {{ cancellingOrderId === order.id ? '取消中' : '取消' }}
              </text>
            </view>
            <view
              v-if="(order.status === 'in_progress' || order.status === 'pending_start') && order.payment_status !== 'pending' && !isCourseBooking(order)"
              class="action-btn"
              @tap="viewSeat(order)"
            >
              <text class="action-btn-text">查看座位</text>
            </view>
            <view
              v-if="(order.status === 'in_progress' || order.status === 'pending_start' || order.status === 'pending_confirm') && order.payment_status !== 'pending' && isCourseBooking(order)"
              class="action-btn"
              @tap="viewCourse(order)"
            >
              <text class="action-btn-text">查看课程</text>
            </view>
            <view
              v-if="(order.can_cancel === true || order.status === 'pending_confirm') && order.status !== 'in_progress' && order.payment_status !== 'pending' && !(isCourseBooking(order) && order.status === 'pending_start')"
              :class="['action-btn', 'cancel-action-btn', { disabled: cancellingOrderId === order.id }]"
              @tap.stop="confirmCancelBooking(order)"
            >
              <text class="action-btn-text cancel-action-text">
                {{ cancellingOrderId === order.id ? '取消中' : '取消' }}
              </text>
            </view>
            <!-- 已评价的订单仍展示入口，由发表页的进入预判与后端 400 兜底，避免列表页逐单查评价 -->
            <view
              v-if="order.status === 'completed'"
              class="action-btn"
              @tap="goReview(order)"
            >
              <text class="action-btn-text">去评价</text>
            </view>
            <view
              v-if="order.status === 'completed' && !isVideoCourse(order)"
              class="action-btn"
              @tap="rebook(order)"
            >
              <text class="action-btn-text">再来一单</text>
            </view>
            <view
              v-if="order.status === 'completed' && isVideoCourse(order)"
              class="action-btn"
              @tap="openVideo(order)"
            >
              <text class="action-btn-text">查看视频</text>
            </view>
            <view
              v-if="order.status === 'cancelled'"
              class="action-btn"
              @tap="rebook(order)"
            >
              <text class="action-btn-text">重新预约</text>
            </view>
          </view>
        </view>

        <!-- Load more indicator -->
        <view class="load-more">
          <text v-if="loading" class="load-more-text">加载中...</text>
          <text v-else-if="!hasMore" class="load-more-text">没有更多了</text>
        </view>
      </view>

      <!-- Bottom spacing for tab bar -->
      <view style="height: 120rpx;" />
    </scroll-view>

    <!-- 座位订单取消确认弹窗 -->
    <view v-if="cancelDialogVisible" class="cancel-dialog-mask" @tap="closeCancelDialog">
      <view class="cancel-dialog" @tap.stop>
        <text class="cancel-dialog-title">取消预约</text>
        <text class="cancel-dialog-message">{{ cancelDialogMessage }}</text>
        <view class="cancel-rule-card">
          <text class="cancel-rule-title">取消座位订单阶梯扣费规则</text>
          <view v-for="(rule, index) in cancelFeeRules" :key="index" class="cancel-rule-item">
            <text class="cancel-rule-index">{{ index + 1 }}.</text>
            <text class="cancel-rule-text">{{ rule }}</text>
          </view>
        </view>
        <view class="cancel-dialog-actions">
          <view class="cancel-dialog-btn" @tap="closeCancelDialog">取消</view>
          <view class="cancel-dialog-btn cancel-dialog-confirm" @tap="confirmCancelDialog">取消预约</view>
        </view>
      </view>
    </view>
  </view>
</template>

<script>
import { cancelBookingOrder, fetchBookingsPage } from '@/services/bookingPageService'
import { cancelCourseBooking } from '@/api/courseBooking'
import { BOOKING_TABS, PAYMENT_STATUS_LABELS, SEAT_ZONE_LABELS } from '@/constants/booking'
import { ensureLogin } from '@/utils/auth'
import { formatBookingStatus, formatCourseEndDate, formatCourseSchedule, formatCourseStartDate, formatHourCount, formatMoney } from '@/utils/formatters'
import { getWindowInfo } from '@/utils/systemInfo'

const PAGE_SIZE = 20
const SCHEDULE_TRUNCATE_THRESHOLD = 12
const CANCEL_FEE_RULES = [
  '距订单开始超过 48 小时取消：不扣费，全额退款',
  '距订单开始 24 至 48 小时取消：扣除订单金额的 10%',
  '距订单开始 2 至 24 小时取消：扣除订单金额的 20%',
  '距订单开始 2 小时以内取消：扣除订单金额的 50%',
  '订单开始后：不可取消',
]

export default {
  data() {
    return {
      statusBarHeight: 0,
      tabs: BOOKING_TABS,
      currentTab: 'all',
      orders: [],
      page: 1,
      total: 0,
      loading: false,
      refreshing: false,
      hasMore: true,
      cancellingOrderId: null,
      cancelDialogVisible: false,
      cancelDialogOrder: null,
      cancelDialogMessage: '',
      cancelFeeRules: CANCEL_FEE_RULES,
      expandedScheduleIds: {},
      expandedLessons: {},
    }
  },

  onShow() {
    if (!ensureLogin()) return
    this.statusBarHeight = getWindowInfo().statusBarHeight || 0
    this.resetAndLoad()
  },

  onLoad(options) {
    this.currentTab = 'all';
    if (options.currentTab) {
      this.currentTab = options.currentTab;
    }
    this.onSwitchTab(this.currentTab);
  },

  methods: {
    scheduleText(order) {
      return formatCourseSchedule(order?.schedule)
    },

    startDateText(order) {
      return formatCourseStartDate(order?.start_date)
    },

    isScheduleExpanded(order) {
      return Boolean(this.expandedScheduleIds[order?.id])
    },

    toggleSchedule(order) {
      const text = formatCourseSchedule(order?.schedule)
      if (!text || text.length <= SCHEDULE_TRUNCATE_THRESHOLD) return
      this.expandedScheduleIds[order.id] = !this.expandedScheduleIds[order.id]
    },

    isOrderStarted(order) {
      return order.status === 'in_progress'
    },

    isOrderPendingStart(order) {
      if (order.status === 'in_progress' && !order.started) return true
      // 待开始（已支付但预约未开始）
      if (
        order.status === 'pending_start' &&
        order.payment_status === 'paid'
      ) return true
      // 待确认（1V1私人定制已支付待管理员确认）
      if (
        order.status === 'pending_confirm' &&
        order.payment_status === 'paid'
      ) return true
      return false
    },

    endDateText(order) {
      if (this.isVideoCourse(order)) {
        const date = String(order?.end_date || '').slice(0, 10)
        return date ? `于 ${date} 订购` : ''
      }
      return formatCourseEndDate(order?.end_date)
    },

    getTodayStr() {
      const d = new Date()
      const y = d.getFullYear()
      const m = String(d.getMonth() + 1).padStart(2, '0')
      const day = String(d.getDate()).padStart(2, '0')
      return `${y}-${m}-${day}`
    },

    getHighlightedLesson(order) {
      if (!order || !order.highlighted_lesson_id || !order.lesson_schedules) return null
      return order.lesson_schedules.find(ls => ls.lesson_id === order.highlighted_lesson_id) || null
    },

    getNearestLesson(order) {
      // 回退高亮：下一节即将上的课时，即第一个 lesson_date >= today 的课时（含当天）；
      // 若全部课时都已过则回退最后一节；无课时则 null（不高亮）
      const schedules = order?.lesson_schedules
      if (!schedules || !schedules.length) return null
      const todayStr = this.getTodayStr()
      for (const s of schedules) {
        if (s.lesson_date && s.lesson_date >= todayStr) {
          return s
        }
      }
      return schedules[schedules.length - 1]
    },

    formatLessonStartTime(timeSlot) {
      if (!timeSlot || typeof timeSlot !== 'string') return ''
      return timeSlot.split('-')[0] || ''
    },

    isLessonsExpanded(order) {
      return Boolean(this.expandedLessons[order?.id])
    },

    toggleLessons(order) {
      this.expandedLessons[order.id] = !this.expandedLessons[order.id]
    },

    async resetAndLoad() {
      this.page = 1
      this.orders = []
      this.hasMore = true
      await this.loadOrders()
    },

    async loadOrders() {
      if (this.loading) return
      this.loading = true
      try {
        const params = { page: this.page, page_size: PAGE_SIZE }
        if (this.currentTab !== 'all') {
          params.status = this.currentTab
        }
        const data = await fetchBookingsPage(params)
        const items = data.items || []
        if (this.page === 1) {
          this.orders = items
        } else {
          this.orders = this.orders.concat(items)
        }
        this.total = data.total || 0
        this.hasMore = this.orders.length < this.total
      } catch {
        if (this.page === 1) this.orders = []
      } finally {
        this.loading = false
        this.refreshing = false
      }
    },

    onSwitchTab(value) {
      if (this.currentTab === value) return
      this.currentTab = value
      this.resetAndLoad()
    },

    onPullRefresh() {
      this.refreshing = true
      this.resetAndLoad()
    },

    onLoadMore() {
      if (!this.hasMore || this.loading) return
      this.page++
      this.loadOrders()
    },

    statusLabel(order) {
      if (!order) return ''
      // Q13/F23：未支付的待开始订单显示「待支付」，保留原 BOOKING_STATUS_LABELS.pending 承载的支付域语义
      if (order.status === 'pending_start' && order.payment_status !== 'paid') {
        return PAYMENT_STATUS_LABELS.pending
      }
      return formatBookingStatus(order.status)
    },

    isCourseBooking(order) {
      return order.booking_type === 'course'
    },

    isVideoCourse(order) {
      return order?.booking_type === 'course' && order?.schedule_type === 'video'
    },

    openVideo(order) {
      uni.navigateTo({
        url: `/pages/training/course-video?booking_id=${order.id}`,
      })
    },

    courseInfoText(order) {
      const count = (order.lesson_titles || []).length
      return count ? `${count}课时` : '课程预约'
    },

    seatInfoText(order) {
      if (!order.seat) return '暂无座位信息'
      const seat = order.seat
      const zone = SEAT_ZONE_LABELS[seat.zone] || seat.zone || ''
      return zone ? `${seat.seat_number}号座位 · ${zone}` : `${seat.seat_number}号座位`
    },

    calcHours(order) {
      return formatHourCount(order.start_time, order.end_time)
    },

    goPay(order) {
      uni.navigateTo({
        url: `/pages/booking/confirm?booking_id=${order.id}&room_id=${order.room_id}&seat_id=${order.seat_id}&date=${order.date}&start_time=${order.start_time}&end_time=${order.end_time}`,
      })
    },

    viewSeat(order) {
      if (!order.room_id || !order.seat_id) return
      uni.navigateTo({
        url: `/pages/booking/seat-select?room_id=${order.room_id}&seat_id=${order.seat_id}&date=${order.date}&start_time=${order.start_time}&end_time=${order.end_time}&mode=view`,
      })
    },

    confirmCancelBooking(order) {
      if (!order || this.cancellingOrderId === order.id) return
      const penaltyValue = order.cancel_penalty_amount !== undefined
        ? order.cancel_penalty_amount
        : order.penalty_amount
      const penaltyAmount = Number(penaltyValue || 0)
      // 待确认订单（1V1私人定制）取消不扣款，全额退款
      const content = order.status === 'pending_confirm'
        ? '取消订单将全额退款退回钱包，是否继续？'
        : penaltyAmount > 0
          ? `取消后将扣款¥${this.formatMoney(penaltyValue)}，剩余退款将退回钱包，是否继续？`
          : '取消后退款将退回钱包，是否继续？'

      if (this.isCourseBooking(order)) {
        uni.showModal({
          title: '取消预约',
          content,
          confirmText: '取消预约',
          confirmColor: '#FF6B6B',
          success: (res) => {
            if (res.confirm) {
              this.handleCancelBooking(order)
            }
          },
        })
        return
      }

      this.cancelDialogOrder = order
      this.cancelDialogMessage = penaltyAmount > 0
        ? `取消后将扣款¥${this.formatMoney(penaltyValue)}，剩余退款将退回钱包。`
        : '取消后退款将退回钱包。'
      this.cancelDialogVisible = true
    },

    closeCancelDialog() {
      this.cancelDialogVisible = false
      this.cancelDialogOrder = null
    },

    confirmCancelDialog() {
      const order = this.cancelDialogOrder
      this.cancelDialogVisible = false
      this.cancelDialogOrder = null
      if (order) {
        this.handleCancelBooking(order)
      }
    },

    async handleCancelBooking(order) {
      if (!order || this.cancellingOrderId === order.id) return
      this.cancellingOrderId = order.id
      try {
        const result = order.booking_type === 'course'
          ? await cancelCourseBooking(order.id)
          : await cancelBookingOrder(order.id)
        const refund = result && result.refund_amount ? result.refund_amount : '0.00'
        uni.showToast({
          title: `已取消，退款¥${refund}`,
          icon: 'none',
        })
        await this.resetAndLoad()
      } catch (error) {
        const message = error && (error.detail || error.message)
        if (message && message.includes('已开始')) {
          uni.showToast({ title: '已开始不可取消', icon: 'none' })
          await this.resetAndLoad()
        } else {
          uni.showToast({ title: '取消失败，请重试', icon: 'none' })
        }
      } finally {
        this.cancellingOrderId = null
      }
    },

    formatMoney(value) {
      return formatMoney(value)
    },

    viewCourse(order) {
      if (!order.course_id) return
      uni.navigateTo({
        url: `/pages/training/course-detail?course_id=${order.course_id}`,
      })
    },

    rebook(order) {
      if (order.booking_type === 'course' && order.course_id) {
        uni.navigateTo({
          url: `/pages/training/course-booking?course_id=${order.course_id}`,
        })
        return
      }
      uni.switchTab({ url: '/pages/booking/index' })
    },

    goReview(order) {
      uni.navigateTo({ url: `/pages-sub/review/submit?booking_id=${order.id}` })
    },

    goBooking() {
      uni.switchTab({ url: '/pages/booking/index' })
    },

    goBack() {
      const pages = getCurrentPages()
      if (pages.length > 1) {
        uni.navigateBack()
      } else {
        uni.switchTab({ url: '/pages/index/index' })
      }
    },
  },
}
</script>

<style lang="scss" scoped>
.page {
  height: 100vh;
  background: linear-gradient(180deg, $surface 0, $bg-warm 180rpx, $bg-color 420rpx);
  display: flex;
  flex-direction: column;
}

.nav-bar {
  display: flex;
  align-items: center;
  height: 88rpx;
  padding: 0 28rpx;
  background: $surface;
  position: relative;
}

.nav-back {
  width: 72rpx;
  height: 72rpx;
  display: flex;
  align-items: center;
  justify-content: center;
}

.nav-back-arrow {
  width: 20rpx;
  height: 20rpx;
  border-left: 4rpx solid $text-primary;
  border-bottom: 4rpx solid $text-primary;
  transform: rotate(45deg);
}

.nav-title {
  position: absolute;
  left: 50%;
  transform: translateX(-50%);
  font-size: 32rpx;
  font-weight: 600;
  color: $text-primary;
}

/* Tabs */
.tabs {
  display: flex;
  align-items: center;
  background: $surface;
  padding: 0 16rpx;
  height: 88rpx;
  position: sticky;
  top: 0;
  z-index: 10;
  border-bottom: 1rpx solid rgba(79, 110, 247, 0.06);
  backdrop-filter: blur(18rpx);
}

.tab-item {
  flex: 1;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  height: 100%;
  position: relative;
}

.tab-text {
  font-size: 28rpx;
  color: $text-secondary;
  transition: color 0.2s;
}

.tab-item.active .tab-text {
  font-weight: 600;
  color: $text-primary;
}

.tab-indicator {
  position: absolute;
  bottom: 8rpx;
  width: 48rpx;
  height: 6rpx;
  border-radius: 3rpx;
  background: $gradient-primary;
}

/* Scroll view */
.order-scroll {
  flex: 1;
  height: 0;
}

/* Loading skeleton */
.loading-state {
  padding: 24rpx 32rpx;
}

.skeleton-card {
  background: $surface;
  border-radius: 32rpx;
  padding: 32rpx;
  margin-bottom: 24rpx;
  box-shadow: $shadow-sm;
  border: 1rpx solid $border-soft;
}

.skeleton-row {
  height: 32rpx;
  border-radius: 8rpx;
  background: $bg-color;
  margin-bottom: 16rpx;
  animation: skeleton-pulse 1.2s ease-in-out infinite;
}

.skeleton-row-header {
  width: 60%;
  margin-bottom: 20rpx;
}

.skeleton-row-short {
  width: 40%;
}

.skeleton-divider {
  height: 2rpx;
  border-radius: 1rpx;
  background: $bg-color;
  margin-bottom: 20rpx;
}

@keyframes skeleton-pulse {
  0%, 100% { opacity: 1; }
  50% { opacity: 0.5; }
}

/* Empty state */
.empty-state {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  padding-top: 200rpx;
}

.empty-icon {
  width: 160rpx;
  height: 180rpx;
  display: flex;
  flex-direction: column;
  align-items: center;
  margin-bottom: 32rpx;
}

.empty-icon-body {
  width: 120rpx;
  height: 140rpx;
  border-radius: 16rpx;
  background: $bg-color;
  border: 4rpx dashed $text-muted;
}

.empty-icon-line {
  width: 80rpx;
  height: 6rpx;
  border-radius: 3rpx;
  background: $text-muted;
  margin-top: 12rpx;
}

.empty-icon-line.short {
  width: 56rpx;
  margin-top: 8rpx;
}

.empty-text {
  font-size: 28rpx;
  color: $text-muted;
  margin-bottom: 40rpx;
}

.empty-btn {
  height: 72rpx;
  padding: 0 48rpx;
  border-radius: 36rpx;
  border: 2rpx solid $primary;
  display: flex;
  align-items: center;
  justify-content: center;
  background: $surface;
  box-shadow: $shadow-sm;
}

.empty-btn:active {
  background: $primary-light;
}

.empty-btn-text {
  font-size: 26rpx;
  color: $primary;
}

/* Order list */
.order-list {
  padding: 24rpx 0;
}

/* Order card */
.order-card {
  position: relative;
  background: $surface;
  border-radius: 32rpx;
  padding: 30rpx;
  margin: 0 32rpx 24rpx;
  box-shadow: $shadow-card;
  overflow: hidden;
  border: 1rpx solid $border-soft;
}

.order-card.status-cancelled {
  opacity: 0.65;
}

/* Card entrance animation */
@keyframes fadeInUp {
  from {
    opacity: 0;
    transform: translateY(20rpx);
  }
  to {
    opacity: 1;
    transform: translateY(0);
  }
}

.order-card.card-enter-0 { animation: fadeInUp 0.4s ease-out 0s both; }
.order-card.card-enter-1 { animation: fadeInUp 0.4s ease-out 0.06s both; }
.order-card.card-enter-2 { animation: fadeInUp 0.4s ease-out 0.12s both; }
.order-card.card-enter-3 { animation: fadeInUp 0.4s ease-out 0.18s both; }
.order-card.card-enter-4 { animation: fadeInUp 0.4s ease-out 0.24s both; }

/* Card header */
.card-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 16rpx;
}

.store-title-wrap {
  display: flex;
  align-items: center;
  gap: 12rpx;
  min-width: 0;
}

.status-dot {
  width: 16rpx;
  height: 16rpx;
  border-radius: 50%;
  flex-shrink: 0;
}

.dot-cancelled {
  background: $danger;
  box-shadow: 0 0 0 8rpx rgba(255, 107, 107, 0.1);
}

.dot-completed {
  background: $text-muted;
  box-shadow: 0 0 0 8rpx rgba(99, 110, 114, 0.08);
}

.store-name {
  font-size: 30rpx;
  font-weight: 600;
  color: $text-primary;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

/* Status badge */
.status-badge {
  padding: 6rpx 20rpx;
  border-radius: 24rpx;
  border: 1rpx solid rgba(255, 255, 255, 0.6);
}

.status-badge-text {
  font-size: 22rpx;
}

.badge-cancelled {
  background: rgba(255, 107, 107, 0.1);
}

.badge-cancelled .status-badge-text {
  color: $danger;
}

.badge-completed {
  background: rgba(99, 110, 114, 0.1);
}

.badge-completed .status-badge-text {
  color: $text-secondary;
}

/* Dashed divider */
.dashed-divider {
  display: flex;
  justify-content: space-between;
  padding: 20rpx 0;
}

.dash {
  flex: 1;
  height: 2rpx;
  border-top: 2rpx dashed $border-color;
  margin-right: 4rpx;
}

.dash:last-child {
  margin-right: 0;
}

/* Info row */
.card-info-row {
  display: flex;
  align-items: center;
  margin-bottom: 14rpx;
}

/* 1V1 私人定制标签（老师行右上角） */
.custom-tag {
  margin-left: auto;
  padding: 4rpx 16rpx;
  border-radius: 20rpx;
  background: rgba(156, 39, 176, 0.1);
}

.custom-tag-text {
  font-size: 22rpx;
  color: #8E24AA;
}

.info-icon {
  width: 36rpx;
  height: 36rpx;
  display: flex;
  align-items: center;
  justify-content: center;
  margin-right: 14rpx;
  flex-shrink: 0;
}

/* Seat icon (simplified couch shape) */
.seat-icon-shape {
  width: 28rpx;
  height: 20rpx;
  border-radius: 6rpx;
  background: $text-muted;
  position: relative;

  &::before,
  &::after {
    content: '';
    position: absolute;
    bottom: -6rpx;
    width: 8rpx;
    height: 6rpx;
    border-radius: 0 0 4rpx 4rpx;
    background: $text-muted;
  }

  &::before { left: 2rpx; }
  &::after { right: 2rpx; }
}

/* Course icon */
.course-icon {
  background: $primary-light;
  border-radius: 8rpx;
}

.course-icon-text {
  font-size: 22rpx;
  font-weight: 700;
  color: $primary;
}

/* Teacher icon */
.teacher-icon {
  background: $primary-light;
  border-radius: 50%;
}

.teacher-avatar-img {
  width: 32rpx;
  height: 32rpx;
  border-radius: 50%;
}

.teacher-avatar-placeholder {
  width: 32rpx;
  height: 32rpx;
  border-radius: 50%;
  background: rgba(79, 110, 247, 0.1);
  display: flex;
  align-items: center;
  justify-content: center;
}

.teacher-avatar-icon {
  font-size: 18rpx;
  color: $primary;
}

/* Location icon */
.location-icon {
  background: transparent;
}

.location-icon-shape {
  font-size: 28rpx;
  color: $text-muted;
}

/* Lesson icon */
.lesson-icon-dot {
  width: 12rpx;
  height: 12rpx;
  border-radius: 50%;
  background: $primary;
}

.lesson-titles {
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

/* Clock icon */
.clock-icon-circle {
  width: 28rpx;
  height: 28rpx;
  border-radius: 50%;
  border: 3rpx solid $text-muted;
}

.clock-icon-hand {
  position: absolute;
  width: 3rpx;
  height: 10rpx;
  background: $text-muted;
  border-radius: 2rpx;
  bottom: 50%;
  left: 50%;
  transform-origin: bottom center;
  transform: translateX(-50%) rotate(-30deg);
}

.info-text {
  font-size: 26rpx;
  color: $text-secondary;
}

.schedule-text {
  max-width: 420rpx;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.schedule-text.expanded {
  white-space: normal;
  overflow: visible;
}

.start-icon-dot {
  width: 12rpx;
  height: 12rpx;
  border-radius: 3rpx;
  background: $text-muted;
}

/* Lesson highlight row (nearest lesson) */
.lesson-icon-dot-active {
  background: $success;
}

.lesson-highlight-row {
  background: rgba(7, 193, 96, 0.06);
  border-radius: 12rpx;
  padding: 10rpx 14rpx;
  margin-bottom: 14rpx;
}

.lesson-highlight-text {
  font-size: 24rpx;
  font-weight: 500;
  color: $success;
}

/* Lesson expand toggle (pending_start - no highlight) */
.lesson-expand-toggle {
  background: rgba(33, 150, 243, 0.04);
  border-radius: 12rpx;
  padding: 10rpx 14rpx;
  margin-bottom: 14rpx;
}

/* Lesson expand list */
.lesson-expand-list {
  padding: 8rpx 14rpx 8rpx 50rpx;
  margin-bottom: 14rpx;
  background: rgba(33, 150, 243, 0.04);
  border-radius: 12rpx;
}

.lesson-expand-item {
  display: flex;
  align-items: center;
  gap: 12rpx;
  padding: 8rpx 0;
}

.lesson-expand-dot {
  width: 8rpx;
  height: 8rpx;
  border-radius: 50%;
  background: $text-muted;
  flex-shrink: 0;
}

.lesson-expand-text {
  font-size: 24rpx;
  color: $text-secondary;
}

.lesson-expand-item-highlighted {
  background: rgba(7, 193, 96, 0.08);
  border-radius: 8rpx;
  padding: 8rpx 12rpx;
  margin: 0 -12rpx;
}

.lesson-expand-dot-highlighted {
  background: $success;
  width: 10rpx;
  height: 10rpx;
}

.lesson-expand-text-highlighted {
  font-weight: 600;
  color: $success;
}

/* Pending-confirm (1V1 custom, awaiting admin confirmation) status dot & badge */
.dot-pending_confirm {
  background: #FF9800;
  box-shadow: 0 0 0 8rpx rgba(255, 152, 0, 0.12);
}

.badge-pending_confirm {
  background: rgba(255, 152, 0, 0.1);
}

.badge-pending_confirm .status-badge-text {
  color: #E65100;
}

/* Pending-start (paid, course not yet started) status dot & badge */
.dot-pending_start {
  background: #2196F3;
  box-shadow: 0 0 0 8rpx rgba(33, 150, 243, 0.12);
}

.badge-pending_start {
  background: rgba(33, 150, 243, 0.1);
}

.badge-pending_start .status-badge-text {
  color: #1976D2;
}

/* In-progress status dot & badge */
.dot-in_progress {
  background: $success;
  box-shadow: 0 0 0 8rpx rgba(7, 193, 96, 0.1);
}

.badge-in_progress {
  background: $success-light;
}

.badge-in_progress .status-badge-text {
  color: $success;
}

/* Bottom row: duration + price */
.card-bottom-row {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding-top: 10rpx;
}

.duration-text {
  font-size: 24rpx;
  color: $text-muted;
}

.price-text {
  font-size: 32rpx;
  font-weight: 600;
  color: $primary;
}

.price-symbol {
  font-size: 22rpx;
}

/* Action row */
.card-action-row {
  display: flex;
  justify-content: flex-end;
  gap: 16rpx;
  padding-top: 20rpx;
  border-top: 2rpx solid $bg-color;
  margin-top: 16rpx;
}

.action-btn {
  height: 56rpx;
  padding: 0 32rpx;
  border-radius: 28rpx;
  border: 2rpx solid $primary;
  display: flex;
  align-items: center;
  justify-content: center;
  background: $surface;
  box-shadow: 0 4rpx 10rpx rgba(79, 110, 247, 0.06);
}

.action-btn:active {
  background: $primary-light;
}

.action-btn.disabled {
  opacity: 0.55;
}

.action-btn-text {
  font-size: 24rpx;
  color: $primary;
}

.pay-action-btn {
  border: none;
  background: $gradient-primary;
}

.pay-action-btn:active {
  opacity: 0.85;
}

.pay-action-text {
  color: #fff;
}

.cancel-action-btn {
  border-color: $danger;
}

.cancel-action-btn:active {
  background: rgba(255, 107, 107, 0.08);
}

.cancel-action-text {
  color: $danger;
}

/* Load more */
.load-more {
  display: flex;
  align-items: center;
  justify-content: center;
  padding: 24rpx 0;
}

.load-more-text {
  font-size: 24rpx;
  color: $text-muted;
}

/* Cancel dialog */
.cancel-dialog-mask {
  position: fixed;
  top: 0;
  right: 0;
  bottom: 0;
  left: 0;
  z-index: 999;
  display: flex;
  align-items: center;
  justify-content: center;
  padding: 0 64rpx;
  background: rgba(0, 0, 0, 0.45);
}

.cancel-dialog {
  width: 100%;
  padding: 40rpx 36rpx 0;
  box-sizing: border-box;
  background: $surface;
  border-radius: 28rpx;
}

.cancel-dialog-title {
  display: block;
  text-align: center;
  font-size: 34rpx;
  font-weight: 700;
  color: $text-primary;
}

.cancel-dialog-message {
  display: block;
  margin-top: 24rpx;
  text-align: center;
  font-size: 28rpx;
  line-height: 1.7;
  color: $text-secondary;
}

.cancel-rule-card {
  margin-top: 24rpx;
  padding: 20rpx 24rpx;
  border-radius: 16rpx;
  background: $bg-color;
}

.cancel-rule-title {
  display: block;
  font-size: 24rpx;
  font-weight: 600;
  color: $text-primary;
}

.cancel-rule-item {
  display: flex;
  align-items: flex-start;
  margin-top: 10rpx;
}

.cancel-rule-index {
  flex-shrink: 0;
  width: 32rpx;
  font-size: 24rpx;
  line-height: 1.7;
  color: $text-secondary;
}

.cancel-rule-text {
  flex: 1;
  font-size: 24rpx;
  line-height: 1.7;
  color: $text-secondary;
}

.cancel-dialog-actions {
  display: flex;
  margin: 32rpx -36rpx 0;
  border-top: 1rpx solid $border-color;
}

.cancel-dialog-btn {
  flex: 1;
  height: 96rpx;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 30rpx;
  color: $text-primary;
}

.cancel-dialog-btn + .cancel-dialog-btn {
  border-left: 1rpx solid $border-color;
}

.cancel-dialog-confirm {
  color: $danger;
  font-weight: 600;
}
</style>
