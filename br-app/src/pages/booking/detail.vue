<template>
  <view class="page" :class="themeClass">
    <view class="nav-overlay">
      <view :style="{ height: statusBarHeight + 'px' }" />
      <view class="nav-bar" :style="navBarStyle">
        <view class="nav-btn" @tap="onBack">
          <view class="nav-chevron" />
        </view>
        <view class="nav-placeholder" />
        <view class="nav-share-btn" @tap="openShare">
          <view class="icon icon-share nav-share-icon" />
        </view>
      </view>
    </view>

    <scroll-view class="content" scroll-y :scroll-into-view="scrollIntoView">
      <view class="hero">
        <image
          class="hero-image"
          :src="heroImage"
          mode="aspectFill"
          @tap="previewHeroImage"
        />
        <view class="hero-gradient" />
        <view class="hero-title">
          <text class="hero-kicker">学习室详情</text>
          <text class="hero-room-name">{{ roomName }}</text>
        </view>
        <view class="hero-counter">
          <view class="counter-icon" />
          <text class="hero-counter-text">1/{{ roomPhotos.length }}</text>
        </view>
      </view>

      <view class="info-card animate-in">
        <view class="info-top">
          <text class="info-name">{{ roomName }}</text>
          <view :class="['status-badge', room.status === 'open' ? 'open' : 'closed']">
            <text class="status-text">{{ room.status === 'open' ? '营业中' : '已打烊' }}</text>
          </view>
        </view>

        <view class="summary-strip">
          <view class="summary-item">
            <text class="summary-value">{{ ratingText }}</text>
            <text class="summary-label">评分</text>
          </view>
          <template v-if="isStudyRoom || isComprehensiveRoom">
            <view class="summary-divider" />
            <view class="summary-item">
              <text class="summary-value">{{ availabilityPercent }}%</text>
              <text class="summary-label">空座率</text>
            </view>
          </template>
          <template v-if="isTrainingRoom || isComprehensiveRoom">
            <view class="summary-divider" />
            <view class="summary-item">
              <text class="summary-value">{{ bookedLessonText }}</text>
              <text class="summary-label">课程（已预订）</text>
            </view>
          </template>
          <view class="summary-divider" />
          <view class="summary-item">
            <text class="summary-value">¥{{ minPrice }}</text>
            <text class="summary-label">起步价</text>
          </view>
        </view>

        <view class="info-row" @tap="handleAddressTap">
          <view class="icon icon-location info-icon primary" />
          <view class="info-main">
            <text class="info-text">{{ displayAddress }}</text>
            <text class="info-sub">{{ addressHint }}</text>
          </view>
          <view class="icon icon-arrow-right info-arrow" />
        </view>

        <view class="info-row">
          <view class="time-icon">
            <view class="time-hand hour" />
            <view class="time-hand minute" />
          </view>
          <text class="info-text">{{ room.business_hours || '营业时间 08:00 - 22:00' }}</text>
        </view>

        <view class="info-tags">
          <view
            v-for="tag in roomTags"
            :key="tag.label"
            :class="['tag', tag.tone]"
          >
            <text class="tag-text">{{ tag.label }}</text>
          </view>
        </view>
      </view>

      <!-- 培训室简介（仅 training/comprehensive） -->
      <view v-if="isTrainingRoom || isComprehensiveRoom" class="section content-section animate-in" style="animation-delay: 0.05s;">
        <view class="section-header">
          <view class="section-title-group">
            <view class="section-bar" />
            <text class="section-title">培训室简介</text>
          </view>
        </view>
        <text class="intro-text">{{ room.description || '暂无简介' }}</text>
      </view>

      <view class="section frame-section animate-in" style="animation-delay: 0.1s;">
        <view class="section-header">
          <view class="section-title-group">
            <view class="section-bar" />
            <text class="section-title">环境照片</text>
          </view>
          <view class="section-more" @tap="onViewAllPhotos">
            <text class="section-sub">共{{ roomPhotos.length }}张</text>
            <view class="icon icon-arrow-right section-more-icon" />
          </view>
        </view>
        <scroll-view class="photo-scroll" scroll-x :show-scrollbar="false">
          <view class="photo-list">
            <view v-for="(photo, idx) in displayPhotos" :key="idx" class="photo-card" @tap="previewRoomPhoto(idx)">
              <image class="photo-image" :src="photo" mode="aspectFill" />
            </view>
            <view v-if="roomPhotos.length > 3" class="photo-card photo-more" @tap="onViewAllPhotos">
              <image class="photo-image" :src="roomPhotos[3]" mode="aspectFill" />
              <view class="photo-more-mask">
                <text class="photo-more-text">+{{ roomPhotos.length - 3 }}</text>
              </view>
            </view>
          </view>
        </scroll-view>
      </view>

      <!-- 座位概况（仅 study/comprehensive） -->
      <view v-if="isStudyRoom || isComprehensiveRoom" class="section frame-section animate-in" style="animation-delay: 0.2s;">
        <view class="section-header">
          <view class="section-title-group">
            <view class="section-bar" />
            <text class="section-title">座位概况</text>
          </view>
          <text class="availability-copy">{{ availabilityLabel }}</text>
        </view>
        <view class="stats-grid">
          <view class="stat-card">
            <view class="stat-icon stat-total">
              <view class="chair-icon" />
            </view>
            <view class="stat-body">
              <text class="stat-count">{{ seatStats.total }}</text>
              <text class="stat-label">总座位</text>
            </view>
          </view>
          <view class="stat-card">
            <view class="stat-icon stat-available">
              <view class="check-mark" />
            </view>
            <view class="stat-body">
              <text class="stat-count">{{ seatStats.available }}</text>
              <text class="stat-label">可用</text>
            </view>
          </view>
          <view class="stat-card">
            <view class="stat-icon stat-occupied">
              <view class="person-icon" />
            </view>
            <view class="stat-body">
              <text class="stat-count">{{ seatStats.occupied }}</text>
              <text class="stat-label">已占</text>
            </view>
          </view>
          <view class="stat-card">
            <view class="stat-icon stat-maintenance">
              <view class="wrench-icon" />
            </view>
            <view class="stat-body">
              <text class="stat-count">{{ seatStats.maintenance }}</text>
              <text class="stat-label">维护中</text>
            </view>
          </view>
        </view>
      </view>

      <!-- 学员评价（仅 study 自习室，数据来自 /api/v1/reviews?room_id=） -->
      <view v-if="isStudyRoom" class="section content-section animate-in" style="animation-delay: 0.25s;">
        <view class="section-header">
          <view class="section-title-group">
            <view class="section-bar" />
            <text class="section-title">学员评价</text>
          </view>
          <text class="section-sub">{{ reviewCount }}条</text>
        </view>
        <view v-for="(review, idx) in reviews" :key="idx" class="review-item">
          <view v-if="idx > 0" class="review-divider" />
          <view class="review-header">
            <image v-if="review.avatar" class="review-avatar" :src="review.avatar" mode="aspectFill" />
            <view v-else class="review-avatar review-avatar-empty">
              <text class="review-avatar-char">{{ review.initial }}</text>
            </view>
            <view class="review-meta">
              <text class="review-name">{{ review.name }}</text>
              <view class="review-stars">
                <text
                  v-for="(starChar, starIdx) in review.stars"
                  :key="starIdx"
                  class="review-star"
                  :class="{ 'review-star-off': starChar === '☆' }"
                >{{ starChar }}</text>
              </view>
            </view>
            <text class="review-time">{{ review.time }}</text>
          </view>
          <text class="review-content">{{ review.content }}</text>
        </view>
        <view v-if="reviews.length" class="review-more-btn" @tap="onViewAllReviews">
          <text class="review-more-text">查看全部评价</text>
        </view>
        <view v-else-if="!reviewsLoading" class="review-empty">
          <text class="review-empty-text">暂无评价</text>
        </view>
      </view>

      <!-- 教室概况（仅 training/comprehensive） -->
      <view v-if="isTrainingRoom || isComprehensiveRoom" class="section frame-section animate-in" style="animation-delay: 0.2s;">
        <view class="section-header">
          <view class="section-title-group">
            <view class="section-bar" />
            <text class="section-title">教室概况</text>
          </view>
        </view>
        <view class="stats-grid">
          <view class="stat-card">
            <view class="stat-icon stat-classroom">
              <view class="door-icon" />
            </view>
            <view class="stat-body">
              <text class="stat-count">{{ trainingStats?.classroom_count || 0 }}</text>
              <text class="stat-label">培训教室</text>
            </view>
          </view>
          <view class="stat-card">
            <view class="stat-icon stat-capacity">
              <view class="group-icon" />
            </view>
            <view class="stat-body">
              <text class="stat-count">{{ trainingStats?.class_capacity || '8-12' }}</text>
              <text class="stat-label">小班容量</text>
            </view>
          </view>
          <view class="stat-card">
            <view class="stat-icon stat-teacher">
              <view class="board-icon" />
            </view>
            <view class="stat-body">
              <text class="stat-count">{{ trainingStats?.teacher_count || 0 }}</text>
              <text class="stat-label">认证讲师</text>
            </view>
          </view>
          <view class="stat-card">
            <view class="stat-icon stat-students">
              <view class="cap-icon" />
            </view>
            <view class="stat-body">
              <text class="stat-count">{{ trainingStats?.total_students || 0 }}</text>
              <text class="stat-label">累计学员</text>
            </view>
          </view>
        </view>
      </view>

      <!-- 名师团队（仅 training/comprehensive） -->
      <view v-if="isTrainingRoom || isComprehensiveRoom" class="section frame-section animate-in" style="animation-delay: 0.3s;">
        <view class="section-header">
          <view class="section-title-group">
            <view class="section-bar" />
            <text class="section-title">名师团队</text>
          </view>
        </view>
        <view v-if="teachers.length === 0" class="empty-state">
          <text class="empty-text">暂无讲师</text>
        </view>
        <scroll-view v-else scroll-x :show-scrollbar="false" class="teacher-scroll">
          <view class="teacher-list">
            <view v-for="teacher in teachers" :key="teacher.id" class="teacher-card" @click="onTeacherTap(teacher)">
              <image class="teacher-avatar" :src="teacher.avatar || ''" mode="aspectFill" />
              <text class="teacher-name">{{ teacher.name }}</text>
              <text class="teacher-title">{{ teacher.title || '' }}</text>
              <view class="teacher-rating">
                <text class="star">★</text>
                <text class="rating-text">{{ teacher.rating }}</text>
              </view>
            </view>
          </view>
        </scroll-view>
      </view>

      <!-- 本培训室课程（仅 training/comprehensive） -->
      <view v-if="isTrainingRoom || isComprehensiveRoom" id="room-courses" class="section frame-section animate-in" style="animation-delay: 0.4s;">
        <view class="section-header">
          <view class="section-title-group">
            <view class="section-bar" />
            <text class="section-title">本培训室课程</text>
          </view>
          <text class="section-sub">共{{ trainingCourses.length }}门</text>
        </view>
        <view v-if="trainingCourses.length === 0" class="empty-state">
          <text class="empty-text">暂无课程</text>
        </view>
        <view v-else class="course-list">
          <view v-for="course in trainingCourses" :key="course.id" class="course-card" @tap="onCourseDetail(course)">
            <image class="course-cover" :src="course.cover_image || ''" mode="aspectFill" />
            <view class="course-body">
              <view class="course-top">
                <text class="course-name">{{ course.name }}</text>
                <view v-if="courseDetailBadge(course)" :class="['course-tag', `ctag-${courseDetailBadge(course).type}`]">
                  <text class="tag-text">{{ courseDetailBadge(course).text }}</text>
                </view>
              </view>
              <view v-if="course.teacher" class="course-teacher">
                <image
                  v-if="course.teacher.avatar"
                  class="course-teacher-avatar"
                  :src="course.teacher.avatar"
                  mode="aspectFill"
                />
                <view v-else class="course-teacher-avatar-ph">
                  <view class="icon icon-user course-teacher-avatar-icon" />
                </view>
                <text class="teacher-name-sm">{{ course.teacher.name }}</text>
              </view>
              <view v-if="startDateText(course)" class="course-start-date">
                <view class="icon icon-book course-start-icon" />
                <text class="start-date-text">{{ startDateText(course) }}</text>
              </view>
              <view class="course-schedule">
                <view class="icon icon-clock course-clock-icon" />
                <view class="schedule-wrap" @tap.stop="toggleSchedule(course)">
                  <text :class="['schedule-text', { expanded: isScheduleExpanded(course) }]">{{ scheduleText(course) }}</text>
                </view>
                <text class="schedule-dot">·</text>
                <text class="schedule-status">可预约</text>
              </view>
              <view class="course-bottom">
                <view class="course-price-wrap">
                  <text class="course-price">¥{{ course.price }}</text>
                  <text class="price-unit">/课时</text>
                </view>
                <view class="book-pill">
                  <text class="book-pill-text">预约</text>
                </view>
              </view>
            </view>
          </view>
        </view>
      </view>

      <view v-if="loading" class="loading-section">
        <view class="loading-pill" />
        <text class="loading-text">正在同步座位状态</text>
      </view>

      <view class="bottom-space" />
    </scroll-view>

    <view class="bottom-bar">
      <!-- 心状关注按钮（所有类型通用） -->
      <view class="action-ico" @tap="onToggleFav">
        <view :class="['action-ico-badge', 'badge-fav', { active: isFav }]">
          <view :class="['icon', isFav ? 'icon-heart-filled' : 'icon-heart', 'action-ico-icon']" />
        </view>
        <text :class="['action-ico-text', { active: isFav }]">关注</text>
      </view>

      <!-- 客服按钮（所有类型通用）：打开与房间创建人会话，创建人为空/自己时回退平台客服 -->
      <view class="action-ico" @tap="onOpenCS">
        <view class="action-ico-badge badge-cs">
          <view class="icon icon-headset action-ico-icon" />
        </view>
        <text class="action-ico-text">客服</text>
      </view>

      <!-- 自习室：立即预约 -->
      <view v-if="isStudyRoom" class="book-btn" @tap="onBook">
        <text class="book-btn-sub">{{ seatStats.available }} 个座位可选</text>
        <text class="book-btn-text">立即预约</text>
      </view>

      <!-- 培训室：查看课程（定位到本培训室课程列表） -->
      <view v-else-if="isTrainingRoom" class="back-btn" @tap="onViewCourses">
        <text class="back-btn-text">查看课程</text>
      </view>

      <!-- 综合室：预约自习室 -->
      <view v-else-if="isComprehensiveRoom" class="book-btn" @tap="onBookStudy">
        <text class="book-btn-sub">{{ seatStats.available }} 个座位可选</text>
        <text class="book-btn-text">预约自习室</text>
      </view>
    </view>

    <DetailShareSheet
      :visible="shareVisible"
      :title="roomName"
      :status-bar-height="statusBarHeight"
      @close="shareVisible = false"
    />
  </view>
</template>

<script>
import { getSeatStats } from '@/api/seats'
import { getTrainingRoomDetail } from '@/api/training'
import { getReviewList, getReviewSummary } from '@/api/review'
import {
  followRoom as apiFollowRoom,
  unfollowRoom as apiUnfollowRoom,
  getFollowedRooms as apiGetFollowedRooms,
} from '@/api/roomFollows'
import { fetchBookingRoom } from '@/services/bookingPageService'
import { buildStarChars, formatCourseSchedule, formatCourseStartDate, formatRelativeDay } from '@/utils/formatters'
import { isLoggedIn, ensureLogin } from '@/utils/auth'
import { openCSChat } from '@/utils/customerService'
import { formatDistance, haversineDistance } from '@/utils/distance'
import { sendNotification } from '@/utils/notification'
import { getNavBarMetrics } from '@/utils/systemInfo'
import DetailShareSheet from '@/components/DetailShareSheet.vue'

const SCHEDULE_TRUNCATE_THRESHOLD = 12
const ARRIVAL_REMINDER_DISTANCE_METERS = 500

const REAL_ROOM_PHOTOS = [
  'https://images.unsplash.com/photo-1497366754035-f200968a6e72?w=800',
  'https://images.unsplash.com/photo-1568992687947-868a62a9f521?w=800',
  'https://images.unsplash.com/photo-1521587760476-6c12a4b040da?w=800',
  'https://images.unsplash.com/photo-1497366811353-6870744d04b2?w=800',
]

export default {
  components: { DetailShareSheet },
  data() {
    return {
      statusBarHeight: 0,
      navPaddingRight: 0,
      navBarHeight: 0,
      shareVisible: false,
      roomId: null,
      room: {},
      seatStatsData: null,
      trainingData: null,
      roomType: '',
      loading: true,
      expandedScheduleIds: {},
      isFav: false,
      distanceText: '',
      arrivalNotified: false,
      scrollIntoView: '',
      reviewCount: 0,
      reviews: [],
      reviewsLoading: true,
      reviewSummary: null,
    }
  },

  computed: {
    navBarStyle() {
      const style = {}
      if (this.navPaddingRight) style.paddingRight = this.navPaddingRight + 'px'
      if (this.navBarHeight) style.height = this.navBarHeight + 'px'
      return style
    },

    sharePath() {
      return `/pages/booking/detail?room_id=${this.roomId}`
    },

    roomPhotos() {
      // 优先使用后端 environment_images 数据
      const envImages = this.room.environment_images
      if (envImages && envImages.length > 0) {
        return envImages
      }
      // 后端数据为空时，才使用默认示例图片
      const photos = this.room.cover_image
        ? [this.room.cover_image, ...REAL_ROOM_PHOTOS]
        : REAL_ROOM_PHOTOS
      return [...new Set(photos)]
    },

    displayPhotos() {
      return this.roomPhotos.slice(0, 3)
    },

    heroImage() {
      return this.room.cover_image || this.roomPhotos[0]
    },

    roomName() {
      return this.room.name || '光谷自习室'
    },

    displayAddress() {
      const address = this.room.address || '茂南区光谷大道88号3楼'
      return this.room.city_name ? `${this.room.city_name} ${address}` : address
    },

    hasRoomCoordinates() {
      const latitude = Number(this.room.latitude)
      const longitude = Number(this.room.longitude)
      return (
        Number.isFinite(latitude) &&
        Number.isFinite(longitude) &&
        latitude !== 0 &&
        longitude !== 0
      )
    },

    addressHint() {
      if (this.distanceText) return this.distanceText
      return this.hasRoomCoordinates
        ? '点击查看地图 / 导航'
        : '位置暂未配置，点击复制地址'
    },

    ratingText() {
      // 评分来自后端评价概览，后端按房型统计口径
      // （自习室=自习评价、培训室=课程/老师评价、综合室=两者合并）；无评价时默认 5.0
      const summary = this.reviewSummary
      if (!summary || !summary.count) return '5.0'
      return Number(summary.average || 0).toFixed(1)
    },

    minPrice() {
      // 起步价来自后端学习室详情，去掉硬编码兜底
      const price = this.room.min_price
      return price === undefined || price === null || price === '' ? '-' : price
    },

    availabilityPercent() {
      // 空座率 = 可用座位 / 总座位；无座位数据（如培训室）时默认 100%
      const { total, available } = this.seatStats
      if (!total) return 100
      return Math.round((available / total) * 100)
    },

    availabilityLabel() {
      if (!this.seatStats.total) return '座位状态加载中'
      if (this.seatStats.available > 20) return '空座充足'
      if (this.seatStats.available > 0) return '建议尽快预约'
      return '暂时无空座'
    },

    bookedLessonText() {
      return `${Number(this.room.booked_lesson_count) || 0}课时`
    },

    roomTags() {
      // 标签由后台学习室编辑页配置，按序循环配色
      const tags = Array.isArray(this.room.tags) ? this.room.tags : []
      const tones = ['tag-blue', 'tag-green', 'tag-orange']
      return tags.map((label, index) => ({ label, tone: tones[index % tones.length] }))
    },

    seatStats() {
      const stats = this.seatStatsData || {}
      return {
        total: Number(stats.total || 0),
        available: Number(stats.available || 0),
        occupied: Number(stats.occupied || 0),
        maintenance: Number(stats.maintenance || 0),
      }
    },

    isStudyRoom() {
      return this.roomType === 'study'
    },

    isTrainingRoom() {
      return this.roomType === 'training'
    },

    isComprehensiveRoom() {
      return this.roomType === 'comprehensive'
    },

    trainingStats() {
      if (!this.trainingData) return null
      return {
        classroom_count: this.trainingData.classroom_count || 0,
        class_capacity: this.trainingData.class_capacity || '8-12',
        teacher_count: this.trainingData.teacher_count || 0,
        total_students: this.trainingData.total_students || 0,
      }
    },

    teachers() {
      return this.trainingData?.teachers || []
    },

    trainingCourses() {
      return this.trainingData?.courses || []
    },
  },

  onLoad(options) {
    const nav = getNavBarMetrics()
    this.statusBarHeight = nav.statusBarHeight
    this.navPaddingRight = nav.paddingRight
    this.navBarHeight = nav.barHeight

    // #ifdef MP-WEIXIN
    uni.showShareMenu({ withShareTicket: false, menus: ['shareAppMessage', 'shareTimeline'] })
    // #endif

    if (options.room_id) {
      this.roomId = options.room_id
      this.loadData()
    }
  },

  onShareAppMessage() {
    return {
      title: `${this.roomName}｜去静界`,
      path: this.sharePath,
      imageUrl: this.heroImage || '',
    }
  },

  onShareTimeline() {
    return {
      title: `${this.roomName}｜去静界`,
      query: `room_id=${this.roomId || ''}`,
      imageUrl: this.heroImage || '',
    }
  },

  methods: {
    async loadData() {
      this.loading = true
      try {
        await this.loadRoom()
        if (!this.room || !this.room.id) return
        this.roomType = this.room.room_type || 'study'
        const tasks = []
        // 评分概览：所有房型都需要（后端按房型决定统计口径）
        tasks.push(this.loadReviewSummary())
        if (this.roomType === 'study' || this.roomType === 'comprehensive') {
          tasks.push(this.loadSeatStats())
        }
        // 学员评价区块仅自习室展示
        if (this.roomType === 'study') {
          tasks.push(this.loadReviewList())
        }
        if (this.roomType === 'training' || this.roomType === 'comprehensive') {
          tasks.push(this.loadTrainingDetail())
        }
        await Promise.all(tasks)
      } finally {
        this.loading = false
      }
    },

    async loadTrainingDetail() {
      try {
        const data = await getTrainingRoomDetail(this.roomId)
        this.trainingData = data || null
      } catch {
        this.trainingData = null
      }
    },

    onTeacherTap(teacher) {
      if (!teacher || !teacher.id) return
      uni.navigateTo({
        url: `/pages-sub/teacher/profile?teacher_id=${teacher.id}&room_id=${this.roomId}`,
      })
    },

    async loadFollowStatus() {
      // 关注状态是登录态数据，游客默认未关注
      if (!isLoggedIn()) {
        this.isFav = false
        return
      }
      try {
        const data = await apiGetFollowedRooms()
        const items = data?.items || []
        this.isFav = items.some((r) => Number(r.id) === Number(this.roomId))
      } catch {
        this.isFav = false
      }
    },

    async loadRoom() {
      try {
        const data = await fetchBookingRoom(this.roomId)
        this.room = data || {}
        this.isFav = false
        this.loadRealDistance()
        await this.loadFollowStatus()
      } catch {
        // room stays empty
      }
    },

    // 真实距离依赖用户授权定位；拒绝/失败/无坐标时保持空，由地址行展示降级文案
    loadRealDistance() {
      this.distanceText = ''
      if (!this.hasRoomCoordinates) return
      uni.getLocation({
        type: 'gcj02',
        success: (location) => {
          const meters = haversineDistance(
            location.latitude,
            location.longitude,
            this.room.latitude,
            this.room.longitude
          )
          this.distanceText = formatDistance(meters)
          this.maybeSendArrivalReminder(meters, location)
        },
        fail: () => {
          this.distanceText = ''
        },
      })
    },

    // 到店提醒：一次进入只触发一次，重复访问由后端 24 小时去重兜底
    maybeSendArrivalReminder(meters, location) {
      if (this.arrivalNotified || meters === null || meters > ARRIVAL_REMINDER_DISTANCE_METERS) return
      const roomId = Number(this.roomId)
      if (!Number.isFinite(roomId)) return
      this.arrivalNotified = true
      sendNotification('arrival', {
        room_id: roomId,
        latitude: location.latitude,
        longitude: location.longitude,
      })
    },

    handleAddressTap() {
      if (!this.hasRoomCoordinates) {
        uni.setClipboardData({
          data: this.displayAddress,
          success: () => {
            uni.showToast({ title: '位置暂未配置，已复制地址', icon: 'none' })
          },
        })
        return
      }
      const latitude = Number(this.room.latitude)
      const longitude = Number(this.room.longitude)
      // #ifdef H5
      window.open(
        `https://uri.amap.com/marker?position=${longitude},${latitude}&name=${encodeURIComponent(
          this.roomName
        )}&address=${encodeURIComponent(this.displayAddress)}&coordinate=gaode&callnative=1`
      )
      return
      // #endif
      uni.openLocation({
        latitude,
        longitude,
        name: this.roomName,
        address: this.displayAddress,
        scale: 18,
      })
    },

    async loadSeatStats() {
      try {
        const data = await getSeatStats(this.roomId)
        this.seatStatsData = data || null
      } catch {
        this.seatStatsData = null
      }
    },

    // 评分概览：顶部「评分」统计，后端按房型决定口径（自习/课程/合并）
    async loadReviewSummary() {
      try {
        const summary = await getReviewSummary({ room_id: this.roomId })
        this.reviewSummary = summary || null
      } catch {
        this.reviewSummary = null
      }
    },

    // 学员评价区块：仅自习室展示，取前 3 条
    async loadReviewList() {
      try {
        const list = await getReviewList({ room_id: this.roomId, page: 1, page_size: 3 })
        this.reviewCount = list.total || 0
        this.reviews = (list.items || []).map((item) => {
          const name = item.user_nickname || '匿名用户'
          return {
            avatar: item.user_avatar || '',
            name,
            initial: name.slice(0, 1),
            content: item.content,
            time: formatRelativeDay(item.created_at),
            stars: buildStarChars(item.rating),
          }
        })
      } catch {
        // 降级为空状态，不阻塞详情主体渲染
        this.reviews = []
        this.reviewCount = 0
      } finally {
        this.reviewsLoading = false
      }
    },

    onViewAllReviews() {
      const title = encodeURIComponent(this.room.name || '学员评价')
      uni.navigateTo({ url: `/pages-sub/review/list?room_id=${this.roomId}&title=${title}` })
    },

    onBack() {
      uni.navigateBack()
    },

    openShare() {
      this.shareVisible = true
    },

    onViewAllPhotos() {
      if (!this.roomPhotos.length) return
      uni.previewImage({
        urls: this.roomPhotos,
        current: this.roomPhotos[0],
      })
    },

    previewRoomPhoto(index) {
      if (!this.roomPhotos.length) return
      uni.previewImage({
        urls: this.roomPhotos,
        current: this.roomPhotos[index],
      })
    },

    previewHeroImage() {
      const urls = this.room.cover_image && !this.roomPhotos.includes(this.room.cover_image)
        ? [this.room.cover_image, ...this.roomPhotos]
        : this.roomPhotos
      if (!urls.length) return
      uni.previewImage({
        urls,
        current: this.heroImage,
      })
    },

    async onToggleFav() {
      if (!this.roomId) return
      if (!ensureLogin()) return

      if (this.isFav) {
        try {
          await apiUnfollowRoom(this.roomId)
          this.isFav = false
          uni.showToast({ title: '已取消关注', icon: 'none' })
        } catch {
          uni.showToast({ title: '取消关注失败，请重试', icon: 'none' })
        }
        return
      }

      try {
        await apiFollowRoom(this.roomId)
        this.isFav = true
        uni.showToast({ title: '已加入关注自习室', icon: 'none' })
      } catch {
        uni.showToast({ title: '关注失败，请重试', icon: 'none' })
      }
    },

    onBook() {
      uni.navigateTo({ url: '/pages/booking/seat-select?room_id=' + this.roomId })
    },

    onOpenCS() {
      openCSChat(this.room.creator_username)
    },

    onViewCourses() {
      this.scrollIntoView = ''
      this.$nextTick(() => {
        this.scrollIntoView = 'room-courses'
      })
    },

    onBookStudy() {
      uni.navigateTo({ url: '/pages/booking/seat-select?room_id=' + this.roomId })
    },

    onCourseDetail(course) {
      if (!course || !course.id) return
      uni.navigateTo({ url: '/pages/training/course-detail?course_id=' + course.id })
    },

    courseDetailBadge(course) {
      if (course.is_hot) return { type: 'hot', text: '热销' }
      const tags = course.tags || []
      if (tags.includes('新课')) return { type: 'new', text: '新课' }
      if (tags.includes('名师')) return { type: 'master', text: '名师' }
      if (tags.includes('推荐')) return { type: 'rec', text: '推荐' }
      return null
    },

    scheduleText(course) {
      return formatCourseSchedule(course?.schedule) || '排课待定'
    },

    isScheduleTruncated(course) {
      const text = formatCourseSchedule(course?.schedule)
      return Boolean(text && text.length > SCHEDULE_TRUNCATE_THRESHOLD)
    },

    startDateText(course) {
      return formatCourseStartDate(course?.start_date)
    },

    isScheduleExpanded(course) {
      return Boolean(this.expandedScheduleIds[course?.id])
    },

    toggleSchedule(course) {
      if (!this.isScheduleTruncated(course)) return
      this.expandedScheduleIds[course.id] = !this.expandedScheduleIds[course.id]
    },
  },
}
</script>

<style lang="scss" scoped>
.page {
  background: linear-gradient(180deg, $bg-hero 0, $bg-color 520rpx);
  min-height: 100vh;
}

.nav-overlay {
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  z-index: 100;
}

.nav-bar {
  display: flex;
  align-items: center;
  justify-content: space-between;
  height: 88rpx;
  padding: 0 28rpx;
}

.nav-btn,
.nav-share-btn {
  flex-shrink: 0;
  box-sizing: border-box;
  width: 72rpx;
  height: 72rpx;
  border-radius: 50%;
  background: $surface;
  border: 1rpx solid $border-soft;
  backdrop-filter: blur(18px) saturate(160%);
  display: flex;
  align-items: center;
  justify-content: center;
  box-shadow: 0 10rpx 26rpx rgba(20, 26, 50, 0.16);
  transition: transform 0.18s ease;
}

.nav-btn:active,
.nav-share-btn:active {
  transform: scale(0.94);
}

.nav-chevron {
  width: 20rpx;
  height: 20rpx;
  border-left: 4rpx solid $text-primary;
  border-bottom: 4rpx solid $text-primary;
  transform: rotate(45deg);
  margin-left: 8rpx;
}

.nav-share-icon {
  font-size: 34rpx;
  color: $text-primary;
}

.nav-placeholder {
  flex: 1;
}

.content {
  height: 100vh;
}

.hero {
  position: relative;
  height: 480rpx;
  overflow: hidden;
  background: $bg-hero;
}

.hero-image {
  width: 100%;
  height: 100%;
}

.hero-gradient {
  position: absolute;
  inset: 0;
  background: linear-gradient(180deg, rgba(24, 31, 54, 0.22) 0%, rgba(24, 31, 54, 0.02) 38%, rgba(24, 31, 54, 0.48) 100%);
}

.hero-title {
  position: absolute;
  left: 28rpx;
  right: 140rpx;
  /* 与老师页 hero-info 同样上移 40rpx，避免被下方 info-card（margin-top:-42rpx）遮挡 */
  bottom: 74rpx;
  display: flex;
  flex-direction: column;
  gap: 8rpx;
}

.hero-kicker {
  font-size: 22rpx;
  font-weight: 600;
  color: rgba(249, 250, 255, 0.82);
}

.hero-room-name {
  font-size: 38rpx;
  font-weight: 700;
  color: $white;
  line-height: 1.25;
}

.hero-counter {
  position: absolute;
  right: 28rpx;
  /* 与 hero-title 同步上移 40rpx，保持两者基线对齐 */
  bottom: 76rpx;
  display: flex;
  align-items: center;
  gap: 8rpx;
  background: rgba(23, 29, 48, 0.58);
  border-radius: 32rpx;
  padding: 8rpx 18rpx;
}

.counter-icon {
  width: 20rpx;
  height: 16rpx;
  border: 2rpx solid rgba(249, 250, 255, 0.88);
  border-radius: 4rpx;
  position: relative;
}

.counter-icon::after {
  content: '';
  position: absolute;
  width: 6rpx;
  height: 6rpx;
  right: 2rpx;
  top: 2rpx;
  border-radius: 50%;
  background: rgba(249, 250, 255, 0.88);
}

.hero-counter-text {
  font-size: 22rpx;
  color: $white;
}

.info-card {
  margin: -42rpx 28rpx 0;
  background: $surface;
  border-radius: 32rpx;
  padding: 30rpx;
  box-shadow: $shadow-card;
  border: 1rpx solid $border-soft;
  position: relative;
  z-index: 10;
}

.info-top {
  display: flex;
  align-items: flex-start;
  gap: 16rpx;
}

.info-name {
  font-size: 36rpx;
  line-height: 1.25;
  font-weight: 700;
  color: $text-primary;
  flex: 1;
}

.status-badge {
  padding: 7rpx 18rpx;
  border-radius: 999rpx;
  flex-shrink: 0;
}

.status-badge.open {
  background: rgba(7, 193, 96, 0.11);
}

.status-badge.closed {
  background: rgba(255, 107, 107, 0.12);
}

.status-text {
  font-size: 22rpx;
  font-weight: 600;
}

.status-badge.open .status-text {
  color: $success;
}

.status-badge.closed .status-text {
  color: $danger;
}

.summary-strip {
  display: flex;
  align-items: center;
  margin: 24rpx 0 26rpx;
  padding: 18rpx 0;
  border-radius: 22rpx;
  background: $gradient-card;
  border: 1rpx solid rgba(79, 110, 247, 0.05);
}

.summary-item {
  flex: 1;
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 4rpx;
}

.summary-value {
  font-size: 30rpx;
  font-weight: 700;
  color: $text-primary;
}

.summary-label {
  font-size: 20rpx;
  color: $text-muted;
  white-space: nowrap;
}

.summary-divider {
  width: 1rpx;
  height: 42rpx;
  background: rgba(99, 110, 114, 0.12);
}

.info-row {
  display: flex;
  align-items: center;
  gap: 14rpx;
  margin-top: 18rpx;
}

.info-icon {
  width: 30rpx;
  height: 30rpx;
  font-size: 30rpx;
  color: $text-muted;
}

.info-icon.primary {
  color: $primary;
}

.info-main {
  flex: 1;
  display: flex;
  flex-direction: column;
  gap: 5rpx;
}

.info-text {
  flex: 1;
  font-size: 26rpx;
  line-height: 1.45;
  color: $text-secondary;
}

.info-sub {
  font-size: 22rpx;
  color: $primary;
}

.info-arrow {
  width: 24rpx;
  height: 24rpx;
  font-size: 24rpx;
  color: $text-muted;
}

.time-icon {
  width: 30rpx;
  height: 30rpx;
  border: 3rpx solid $text-muted;
  border-radius: 50%;
  position: relative;
  flex-shrink: 0;
}

.time-hand {
  position: absolute;
  left: 0;
  top: 50%;
  height: 3rpx;
  border-radius: 3rpx;
  background: $text-muted;
  transform-origin: right center;
}

.time-hand.hour {
  width: 9rpx;
  margin-left: 4rpx;
  transform: rotate(0deg);
}

.time-hand.minute {
  width: 12rpx;
  margin-left: 2rpx;
  transform: rotate(90deg);
}

.info-tags {
  display: flex;
  flex-wrap: wrap;
  gap: 14rpx;
  margin-top: 24rpx;
}

.tag {
  padding: 9rpx 22rpx;
  border-radius: 999rpx;
}

.tag-blue {
  background: $primary-soft;
  border: 1rpx solid rgba(79, 110, 247, 0.08);
}

.tag-blue .tag-text {
  color: $primary;
}

.tag-green {
  background: $success-light;
  border: 1rpx solid rgba(7, 193, 96, 0.08);
}

.tag-green .tag-text {
  color: $success;
}

.tag-orange {
  background: $orange-light;
  border: 1rpx solid rgba(255, 140, 0, 0.08);
}

.tag-orange .tag-text {
  color: #e67900;
}

.tag-text {
  font-size: 22rpx;
  font-weight: 500;
}

.section {
  margin: 32rpx 28rpx 0;
  padding: 28rpx;
}

/* 简介/座位概况/学员评价/教室概况保留白色卡片；环境照片/名师团队/本培训室课程为无卡片区块 */
.frame-section {
  border-radius: 32rpx;
  box-shadow: $shadow-card;
  border: 1rpx solid $border-soft;
}

.content-section {
  background: $surface;
  border-radius: 32rpx;
  box-shadow: $shadow-card;
  border: 1rpx solid $border-soft;
}

.section-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin-bottom: 20rpx;
}

.section-title {
  font-size: 31rpx;
  font-weight: 700;
  color: $text-primary;
}

.section-more {
  display: flex;
  align-items: center;
  gap: 2rpx;
}

.section-sub,
.availability-copy {
  font-size: 24rpx;
  color: $text-muted;
}

.section-more-icon {
  width: 22rpx;
  height: 22rpx;
  font-size: 22rpx;
  color: $text-muted;
}

.photo-scroll {
  white-space: nowrap;
}

.photo-list {
  display: inline-flex;
  gap: 18rpx;
  padding-bottom: 4rpx;
}

.photo-card {
  width: 250rpx;
  height: 176rpx;
  border-radius: 24rpx;
  overflow: hidden;
  flex-shrink: 0;
  background: $bg-hero;
  box-shadow: $shadow-card;
  border: 1rpx solid rgba(255, 255, 255, 0.8);
}

.photo-image {
  width: 100%;
  height: 100%;
}

.photo-more {
  position: relative;
  display: flex;
  align-items: center;
  justify-content: center;
}

.photo-more-mask {
  position: absolute;
  inset: 0;
  display: flex;
  align-items: center;
  justify-content: center;
  background: rgba(24, 31, 54, 0.42);
}

.photo-more-text {
  font-size: 36rpx;
  font-weight: 600;
  color: $white;
}

.stats-grid {
  display: grid;
  grid-template-columns: repeat(2, 1fr);
  gap: 18rpx;
}

.stat-card {
  border-radius: 24rpx;
  padding: 22rpx 18rpx;
  background: $surface-soft;
  border: 1rpx solid rgba(79, 110, 247, 0.05);
  display: flex;
  align-items: center;
  gap: 16rpx;
  min-width: 0;
}

.stat-icon {
  width: 68rpx;
  height: 68rpx;
  border-radius: 20rpx;
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
}

.stat-total {
  background: rgba(79, 110, 247, 0.1);
}

.stat-available {
  background: rgba(7, 193, 96, 0.11);
}

.stat-occupied {
  background: rgba(255, 107, 107, 0.12);
}

.stat-maintenance {
  background: rgba(255, 149, 0, 0.13);
}

.chair-icon {
  width: 28rpx;
  height: 30rpx;
  border: 4rpx solid $primary;
  border-top-left-radius: 8rpx;
  border-top-right-radius: 8rpx;
  position: relative;
}

.chair-icon::before,
.chair-icon::after {
  content: '';
  position: absolute;
  bottom: -14rpx;
  width: 4rpx;
  height: 14rpx;
  background: $primary;
}

.chair-icon::before {
  left: 2rpx;
}

.chair-icon::after {
  right: 2rpx;
}

.check-mark {
  width: 26rpx;
  height: 14rpx;
  border-left: 5rpx solid $success;
  border-bottom: 5rpx solid $success;
  transform: rotate(-45deg);
  margin-top: -6rpx;
}

.person-icon {
  width: 32rpx;
  height: 32rpx;
  border-radius: 50%;
  background: $danger;
  position: relative;
}

.person-icon::after {
  content: '';
  position: absolute;
  left: -8rpx;
  right: -8rpx;
  top: 28rpx;
  height: 18rpx;
  border-radius: 18rpx 18rpx 6rpx 6rpx;
  background: $danger;
}

.wrench-icon {
  width: 38rpx;
  height: 8rpx;
  border-radius: 8rpx;
  background: #e67900;
  transform: rotate(-38deg);
  position: relative;
}

.wrench-icon::after {
  content: '';
  position: absolute;
  right: -8rpx;
  top: -6rpx;
  width: 14rpx;
  height: 14rpx;
  border: 4rpx solid #e67900;
  border-left-color: transparent;
  border-radius: 50%;
}

.stat-body {
  min-width: 0;
  display: flex;
  flex-direction: column;
}

.stat-count {
  display: block;
  font-size: 34rpx;
  line-height: 1.1;
  font-weight: 700;
  color: $text-primary;
}

.stat-label {
  display: block;
  margin-top: 4rpx;
  font-size: 23rpx;
  color: $text-muted;
}

/* === 学员评价 === */
.review-item {
  padding-bottom: 20rpx;
}

.review-divider {
  height: 2rpx;
  background: rgba(0, 0, 0, 0.03);
  margin-bottom: 20rpx;
}

.review-header {
  display: flex;
  align-items: center;
  gap: 12rpx;
  margin-bottom: 10rpx;
}

.review-avatar {
  width: 72rpx;
  height: 72rpx;
  border-radius: 50%;
  flex-shrink: 0;
}

.review-avatar-empty {
  display: flex;
  align-items: center;
  justify-content: center;
  background: $primary-soft;
}

.review-avatar-char {
  font-size: 28rpx;
  color: $primary;
}

.review-meta {
  flex: 1;
}

.review-name {
  font-size: 26rpx;
  font-weight: 500;
  color: $text-primary;
}

.review-stars {
  display: flex;
  gap: 2rpx;
}

.review-star {
  font-size: 18rpx;
  color: #FFD700;
}

.review-star-off {
  color: $text-muted;
}

.review-time {
  font-size: 20rpx;
  color: $text-muted;
}

.review-content {
  font-size: 24rpx;
  color: $text-secondary;
  line-height: 1.6;
}

.review-more-btn {
  margin-top: 20rpx;
  padding: 16rpx 0;
  border: 2rpx solid $border-color;
  border-radius: 20rpx;
  text-align: center;
}

.review-more-text {
  font-size: 26rpx;
  color: $text-secondary;
}

.review-empty {
  padding: 32rpx 0;
  text-align: center;
}

.review-empty-text {
  font-size: 24rpx;
  color: $text-muted;
}

.loading-section {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 14rpx;
  padding: 50rpx 0 8rpx;
}

.loading-pill {
  width: 36rpx;
  height: 12rpx;
  border-radius: 12rpx;
  background: linear-gradient(90deg, $primary-light, $primary);
  animation: loadingPulse 0.9s ease-out infinite;
}

.loading-text {
  font-size: 26rpx;
  color: $text-muted;
}

.bottom-space {
  height: calc(160rpx + env(safe-area-inset-bottom));
}

.bottom-bar {
  position: fixed;
  bottom: 0;
  left: 0;
  right: 0;
  display: flex;
  align-items: center;
  gap: 18rpx;
  padding: 16rpx 28rpx;
  padding-bottom: calc(16rpx + env(safe-area-inset-bottom));
  background: $surface;
  border-top: 1rpx solid rgba(45, 52, 54, 0.06);
  box-shadow: $shadow-bottom;
  backdrop-filter: blur(18rpx);
  z-index: 100;
}

.action-ico {
  display: flex;
  flex-direction: column;
  align-items: flex-start;
  gap: 8rpx;
  min-width: 88rpx;
  padding: 6rpx 0;
  border-radius: 20rpx;
  cursor: pointer;
}

.action-ico-badge {
  display: flex;
  align-items: center;
  justify-content: center;
  width: 64rpx;
  height: 64rpx;
  border-radius: 50%;
  border: 2rpx solid transparent;
  transition: transform 0.2s $ease-out, background-color 0.2s $ease-out,
    border-color 0.2s $ease-out, box-shadow 0.2s $ease-out;
}

.action-ico:active .action-ico-badge {
  transform: scale(0.9);
}

.badge-fav {
  background: $bg-color;
  border-color: rgba(45, 52, 54, 0.05);
}

.badge-fav .action-ico-icon {
  color: $text-secondary;
}

.badge-fav.active {
  background: $danger-light;
  border-color: rgba(255, 107, 107, 0.2);
  box-shadow: 0 4rpx 12rpx rgba(255, 107, 107, 0.18);
}

.badge-fav.active .action-ico-icon {
  color: $danger;
}

.badge-cs {
  background: $primary-soft;
  border-color: rgba(79, 110, 247, 0.1);
}

.badge-cs .action-ico-icon {
  color: $primary;
}

.action-ico:active .badge-cs {
  background: $primary-light;
}

.action-ico-icon {
  font-size: 34rpx;
}

.action-ico-text {
  width: 64rpx;
  text-align: center;
  font-size: 20rpx;
  line-height: 1;
  color: $text-secondary;
  font-weight: 500;
  letter-spacing: 0.3rpx;
  transition: color 0.2s $ease-out;
}

.action-ico-text.active {
  color: $danger;
  font-weight: 600;
}

.book-btn {
  flex: 1;
  height: 92rpx;
  background: $gradient-primary;
  border-radius: 44rpx;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  box-shadow: $shadow-float;
}

.book-btn:active {
  background: $primary-dark;
  transform: translateY(1rpx);
}

.book-btn-sub {
  font-size: 20rpx;
  color: rgba(249, 250, 255, 0.78);
  line-height: 1.1;
}

.book-btn-text {
  font-size: 30rpx;
  font-weight: 600;
  color: $white;
  line-height: 1.2;
}

.back-btn {
  flex: 1;
  height: 92rpx;
  border-radius: 44rpx;
  border: 2rpx solid $border-color;
  background: $surface;
  display: flex;
  align-items: center;
  justify-content: center;
  box-shadow: $shadow-card;
}

.back-btn:active {
  background: $surface-soft;
  transform: translateY(1rpx);
}

.back-btn-text {
  font-size: 30rpx;
  font-weight: 600;
  color: $text-secondary;
}

.animate-in {
  animation: fadeInUp 0.4s ease both;
}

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

@keyframes loadingPulse {
  0% {
    opacity: 0.45;
    transform: scaleX(0.7);
  }
  100% {
    opacity: 1;
    transform: scaleX(1);
  }
}
/* === 培训室新增样式 === */

.section-title-group {
  display: flex;
  align-items: center;
  gap: 12rpx;
}

/* === 培训室简介 === */
.intro-text {
  font-size: 26rpx;
  line-height: 1.6;
  color: $text-secondary;
}

/* === 教室概况 === */
.section-bar {
  width: 6rpx;
  height: 28rpx;
  border-radius: 6rpx;
  background: $primary;
  margin-right: 12rpx;
}

.stat-classroom {
  background: rgba(79, 110, 247, 0.1);
}

.stat-capacity {
  background: rgba(7, 193, 96, 0.11);
}

.stat-teacher {
  background: rgba(255, 149, 0, 0.13);
}

.stat-students {
  background: rgba(168, 85, 247, 0.12);
}

.door-icon {
  width: 30rpx;
  height: 36rpx;
  border: 4rpx solid $primary;
  border-radius: 8rpx 8rpx 0 0;
}

.group-icon {
  width: 34rpx;
  height: 18rpx;
  border: 3rpx solid $success;
  border-radius: 10rpx;
  position: relative;
}

.group-icon::before,
.group-icon::after {
  content: '';
  position: absolute;
  bottom: -10rpx;
  width: 4rpx;
  height: 10rpx;
  background: $success;
}

.group-icon::before { left: 4rpx; }
.group-icon::after { right: 4rpx; }

.board-icon {
  width: 30rpx;
  height: 22rpx;
  border: 4rpx solid #e67900;
  border-radius: 4rpx;
}

.cap-icon {
  width: 32rpx;
  height: 32rpx;
  border-radius: 50% 50% 50% 0;
  border: 4rpx solid #a855f7;
  transform: rotate(-45deg);
}

/* === 名师团队 === */
.teacher-scroll {
  white-space: nowrap;
}

.teacher-list {
  display: inline-flex;
  gap: 18rpx;
  padding-bottom: 4rpx;
}

.teacher-card {
  width: 200rpx;
  background: $surface;
  border-radius: 24rpx;
  padding: 24rpx 16rpx;
  box-shadow: $shadow-card;
  border: 1rpx solid $border-soft;
  display: flex;
  flex-direction: column;
  align-items: center;
  flex-shrink: 0;
}

.teacher-avatar {
  width: 96rpx;
  height: 96rpx;
  border-radius: 50%;
  margin-bottom: 12rpx;
}

.teacher-name {
  font-size: 26rpx;
  font-weight: 600;
  color: $text-primary;
}

.teacher-title {
  font-size: 20rpx;
  color: $text-muted;
  margin-top: 4rpx;
  text-align: center;
}

.teacher-rating {
  display: flex;
  align-items: center;
  gap: 4rpx;
  margin-top: 8rpx;
}

.star {
  font-size: 20rpx;
  color: #ffc107;
}

.rating-text {
  font-size: 22rpx;
  font-weight: 500;
  color: $text-primary;
}

/* === 课程列表 === */
.course-list {
  display: flex;
  flex-direction: column;
  gap: 18rpx;
}

.course-card {
  display: flex;
  background: $surface;
  border-radius: 24rpx;
  overflow: hidden;
  box-shadow: $shadow-card;
  border: 1rpx solid $border-soft;
}

.course-cover {
  width: 180rpx;
  height: 180rpx;
  flex-shrink: 0;
}

.course-body {
  flex: 1;
  padding: 18rpx;
  display: flex;
  flex-direction: column;
  justify-content: space-between;
  min-width: 0;
}

.course-top {
  display: flex;
  align-items: flex-start;
  justify-content: space-between;
  gap: 8rpx;
}

.course-name {
  font-size: 26rpx;
  font-weight: 600;
  color: $text-primary;
  line-height: 1.3;
  flex: 1;
}

.course-tag {
  padding: 4rpx 12rpx;
  border-radius: 999rpx;
  flex-shrink: 0;
}

.tag-hot {
  background: rgba(255, 107, 107, 0.12);
}

.tag-hot .tag-text {
  color: $danger;
  font-size: 20rpx;
}

.ctag-hot {
  background: rgba(255, 71, 87, 0.1);
}

.ctag-hot .tag-text {
  color: $danger;
  font-size: 20rpx;
}

.ctag-new {
  background: rgba(7, 193, 96, 0.1);
}

.ctag-new .tag-text {
  color: $success;
  font-size: 20rpx;
}

.ctag-master {
  background: rgba(255, 140, 0, 0.1);
}

.ctag-master .tag-text {
  color: #e67900;
  font-size: 20rpx;
}

.ctag-rec {
  background: $primary-soft;
}

.ctag-rec .tag-text {
  color: $primary;
  font-size: 20rpx;
}

.course-teacher {
  margin-top: 8rpx;
  display: flex;
  align-items: center;
  gap: 8rpx;
}

.course-teacher-avatar {
  width: 32rpx;
  height: 32rpx;
  border-radius: 50%;
  flex-shrink: 0;
}

.course-teacher-avatar-ph {
  width: 32rpx;
  height: 32rpx;
  border-radius: 50%;
  background: $surface-soft;
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
}

.course-teacher-avatar-icon {
  font-size: 18rpx;
  color: $text-muted;
}

.teacher-name-sm {
  font-size: 22rpx;
  color: $text-secondary;
}

.course-schedule {
  margin-top: 6rpx;
  display: flex;
  align-items: center;
  gap: 6rpx;
  min-width: 0;
}

.course-clock-icon {
  font-size: 18rpx;
  color: $text-muted;
  flex-shrink: 0;
}

.schedule-wrap {
  position: relative;
  display: flex;
  align-items: center;
  max-width: 300rpx;
  min-width: 0;
}

.schedule-text {
  font-size: 22rpx;
  color: $text-muted;
  max-width: 300rpx;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.schedule-text.expanded {
  white-space: normal;
  overflow: visible;
}

.course-start-date {
  display: flex;
  align-items: center;
  gap: 6rpx;
  margin-top: 6rpx;
}

.course-start-icon {
  font-size: 18rpx;
  color: $text-muted;
  flex-shrink: 0;
}

.start-date-text {
  font-size: 22rpx;
  color: $text-muted;
}

.schedule-dot {
  font-size: 18rpx;
  color: $text-muted;
}

.schedule-status {
  font-size: 22rpx;
  color: $success;
}

.course-bottom {
  display: flex;
  align-items: flex-end;
  justify-content: space-between;
  margin-top: 8rpx;
}

.course-price-wrap {
  display: flex;
  align-items: baseline;
}

.course-price {
  font-size: 28rpx;
  font-weight: 700;
  color: $primary;
}

.price-unit {
  font-size: 20rpx;
  color: $text-muted;
}

.book-pill {
  padding: 6rpx 20rpx;
  border-radius: 999rpx;
  background: $primary-soft;
}

.book-pill-text {
  font-size: 22rpx;
  font-weight: 500;
  color: $primary;
}

/* === 空状态 === */
.empty-state {
  padding: 40rpx 0;
  text-align: center;
}

.empty-text {
  font-size: 26rpx;
  color: $text-muted;
}
</style>
