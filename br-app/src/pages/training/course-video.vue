<template>
  <view class="page" :class="themeClass">
    <!-- 自定义导航栏需先占位真实状态栏高度，否则小程序端整页会被顶到状态栏上方 -->
    <view :style="{ height: statusBarHeight + 'px' }" class="status-spacer" />

    <view class="nav-bar">
      <view class="nav-back" @tap="goBack">
        <view class="nav-back-arrow" />
      </view>
      <text class="nav-title">课程视频</text>
      <view class="nav-placeholder" />
    </view>

    <scroll-view class="content" :style="{ height: contentHeight }" scroll-y>
      <view v-if="pageLoading" class="loading-wrap">
        <text class="loading-text">加载中...</text>
      </view>

      <view v-else-if="loadError" class="empty-wrap">
        <text class="empty-text">{{ loadError }}</text>
        <text class="retry-text" @tap="loadVideos">点击重试</text>
      </view>

      <template v-else-if="!lessons.length">
        <view class="empty-wrap">
          <text class="empty-text">暂无视频内容</text>
        </view>
      </template>

      <template v-else>
        <view class="card course-card">
          <view class="course-header">
            <image
              v-if="courseCover"
              class="course-cover"
              :src="courseCover"
              mode="aspectFill"
            />
            <view v-else class="course-cover course-cover-placeholder" />
            <view class="course-header-info">
              <text class="course-name">{{ courseName || '课程视频' }}</text>
              <text class="course-meta">共 {{ lessons.length }} 个课时视频</text>
            </view>
          </view>
        </view>

        <view v-if="currentLesson" class="card player-card">
          <video
            class="player-video"
            :src="currentLesson.video_url"
            controls
            autoplay
            object-fit="contain"
          ></video>
          <text class="player-title">{{ currentLesson.title }}</text>
        </view>

        <view class="card lesson-card">
          <view class="section-header">
            <view class="section-bar" />
            <text class="section-title">课时列表</text>
          </view>

          <view
            v-for="lesson in lessons"
            :key="lesson.lesson_id"
            :class="['lesson-item', { active: currentLesson && currentLesson.lesson_id === lesson.lesson_id }]"
            @tap="playLesson(lesson)"
          >
            <view class="lesson-icon-wrap">
              <text class="lesson-play-icon">▶</text>
            </view>
            <view class="lesson-info">
              <text class="lesson-title">{{ lesson.title }}</text>
              <text class="lesson-hint">{{ currentLesson && currentLesson.lesson_id === lesson.lesson_id ? '正在播放' : '点击播放' }}</text>
            </view>
            <text class="lesson-index">{{ lesson.sort_order }}</text>
          </view>
        </view>

        <view class="bottom-space" />
      </template>
    </scroll-view>
  </view>
</template>

<script>
import { getBookedLessonVideos } from '@/api/courseBooking'
import { ensureLogin } from '@/utils/auth'
import { getWindowInfo } from '@/utils/systemInfo'

const API_BASE_URL = (import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000').replace(/\/$/, '')

// 本地存储的视频地址是 /uploads/... 相对路径，小程序端无法解析，需补全为绝对地址
function resolveMediaUrl(url) {
  if (!url) return ''
  if (/^(https?:)?\/\//.test(url) || /^(data|blob|cloud):/.test(url)) return url
  return `${API_BASE_URL}${url.startsWith('/') ? '' : '/'}${url}`
}

export default {
  data() {
    return {
      bookingId: null,
      courseName: '',
      courseCover: '',
      lessons: [],
      currentLesson: null,
      pageLoading: true,
      loadError: '',
      statusBarHeight: 0,
    }
  },

  onLoad(options) {
    this.statusBarHeight = getWindowInfo().statusBarHeight || 0
    if (!ensureLogin()) return
    this.bookingId = options.booking_id || options.id
    if (!this.bookingId) {
      uni.showToast({ title: '缺少订单参数', icon: 'none' })
      this.pageLoading = false
      return
    }
    this.loadVideos()
  },

  computed: {
    contentHeight() {
      // scroll-view 在小程序端必须有确定高度，仅靠 flex:1 真机会塌陷为 0 高度导致整页空白
      return `calc(100vh - ${this.statusBarHeight}px - 88rpx)`
    },
  },

  methods: {
    async loadVideos() {
      this.pageLoading = true
      this.loadError = ''
      try {
        const res = await getBookedLessonVideos(this.bookingId)
        this.courseName = res?.course_name || ''
        this.courseCover = resolveMediaUrl(res?.course_cover)
        this.lessons = (Array.isArray(res?.lessons) ? res.lessons : []).map((item) => ({
          ...item,
          video_url: resolveMediaUrl(item.video_url),
        }))
        if (this.lessons.length) {
          this.currentLesson = this.lessons[0]
        }
      } catch (err) {
        this.loadError = err?.message || err?.detail || '视频加载失败，请检查网络后重试'
        uni.showToast({ title: this.loadError, icon: 'none' })
      } finally {
        this.pageLoading = false
      }
    },

    playLesson(lesson) {
      if (this.currentLesson && this.currentLesson.lesson_id === lesson.lesson_id) return
      this.currentLesson = lesson
    },

    goBack() {
      uni.navigateBack()
    },
  },
}
</script>

<style lang="scss" scoped>
.page {
  background: $bg-color;
  min-height: 100vh;
}

.status-spacer {
  background: $surface;
}

.nav-bar {
  position: sticky;
  top: 0;
  z-index: 10;
  display: flex;
  align-items: center;
  justify-content: space-between;
  height: 88rpx;
  padding: 0 24rpx;
  background: $surface;
  border-bottom: 1rpx solid $border-soft;
}

.nav-back {
  width: 64rpx;
  height: 64rpx;
  display: flex;
  align-items: center;
}

.nav-back-arrow {
  width: 20rpx;
  height: 20rpx;
  border-left: 4rpx solid $text-primary;
  border-bottom: 4rpx solid $text-primary;
  transform: rotate(45deg);
}

.nav-title {
  font-size: 32rpx;
  font-weight: 700;
  color: $text-primary;
}

.nav-placeholder {
  width: 64rpx;
}

.content {
  padding: 24rpx;
  box-sizing: border-box;
}

.loading-wrap,
.empty-wrap {
  padding: 120rpx 0;
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 20rpx;
}

.loading-text,
.empty-text {
  font-size: 26rpx;
  color: $text-muted;
}

.retry-text {
  font-size: 26rpx;
  color: $primary;
}

.card {
  background: $surface;
  border-radius: $radius-lg;
  padding: 28rpx;
  margin-bottom: 24rpx;
  box-shadow: $shadow-card;
}

.course-card {
  display: flex;
  flex-direction: column;
  gap: 8rpx;
}

.course-header {
  display: flex;
  align-items: center;
  gap: 20rpx;
}

.course-cover {
  width: 128rpx;
  height: 96rpx;
  border-radius: 12rpx;
  flex-shrink: 0;
  background: $surface-soft;
}

.course-header-info {
  flex: 1;
  min-width: 0;
  display: flex;
  flex-direction: column;
  gap: 8rpx;
}

.course-name {
  font-size: 32rpx;
  font-weight: 700;
  color: $text-primary;
}

.course-meta {
  font-size: 24rpx;
  color: $text-muted;
}

.player-card {
  padding: 0;
  overflow: hidden;
}

.player-video {
  width: 100%;
  height: 400rpx;
  background: #000;
  display: block;
}

.player-title {
  display: block;
  padding: 20rpx 28rpx;
  font-size: 28rpx;
  font-weight: 600;
  color: $text-primary;
}

.section-header {
  display: flex;
  align-items: center;
  gap: 12rpx;
  margin-bottom: 20rpx;
}

.section-bar {
  width: 6rpx;
  height: 28rpx;
  border-radius: 4rpx;
  background: $primary;
}

.section-title {
  font-size: 28rpx;
  font-weight: 700;
  color: $text-primary;
}

.lesson-item {
  display: flex;
  align-items: center;
  gap: 20rpx;
  padding: 24rpx 20rpx;
  border-radius: $radius-md;
  background: $surface-soft;
  margin-bottom: 16rpx;
}

.lesson-item.active {
  background: $primary-light;
}

.lesson-icon-wrap {
  width: 56rpx;
  height: 56rpx;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  background: $primary;
  flex-shrink: 0;
}

.lesson-play-icon {
  font-size: 22rpx;
  color: #fff;
}

.lesson-info {
  flex: 1;
  min-width: 0;
  display: flex;
  flex-direction: column;
  gap: 4rpx;
}

.lesson-title {
  font-size: 28rpx;
  font-weight: 600;
  color: $text-primary;
}

.lesson-hint {
  font-size: 22rpx;
  color: $text-muted;
}

.lesson-index {
  font-size: 24rpx;
  color: $text-muted;
}

.bottom-space {
  height: 40rpx;
}
</style>
