<template>
  <view class="page" :class="themeClass">
    <!-- 自定义导航栏 -->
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

    <!-- 内容区 -->
    <scroll-view class="content" scroll-y>
      <!-- Hero 区域 -->
      <view class="hero">
        <image
          v-if="heroImage"
          class="hero-image"
          :src="heroImage"
          mode="aspectFill"
        />
        <view class="hero-gradient" />
      </view>

      <!-- 课程信息卡 -->
      <view class="info-card animate-in">
        <!-- 标签行 -->
        <view class="tags-row">
          <view
            v-for="(tag, idx) in tagsList"
            :key="idx"
            :class="['tag', idx === 0 && course.is_hot ? 'tag-hot' : 'tag-blue']"
          >
            <text class="tag-text">{{ tag }}</text>
          </view>
        </view>

        <!-- 课程名称 -->
        <text class="course-name">{{ course.name || '课程详情' }}</text>

        <!-- 评分 + 已学人数 + 课时数 -->
        <view class="stats-row">
          <view class="stats-item">
            <text class="star-icon">★</text>
            <text class="stats-value">{{ reviewAverageText }}</text>
            <text class="stats-sub">({{ reviewSummary.count }})</text>
          </view>
          <view class="stats-item">
            <text class="stats-text">{{ course.enrollment_count || 0 }}人已学</text>
          </view>
          <view class="stats-item">
            <text class="stats-text">{{ course.lesson_count || lessons.length }}课时</text>
          </view>
        </view>

        <!-- 价格区域 -->
        <view class="price-area">
          <view class="price-main">
            <template v-if="course.has_fixed_schedule">
              <text class="price-symbol">¥</text>
              <text class="price-value">{{ course.price || 0 }}</text>
              <text class="price-unit">/课时</text>
            </template>
            <text v-else class="price-value">线上视频</text>
          </view>
          <view v-if="course.is_hot" class="hot-badge">
            <text class="hot-text">本周热销Top3</text>
          </view>
        </view>
      </view>

      <!-- 教师信息卡 -->
      <view v-if="teacher" class="teacher-card animate-in" style="animation-delay: 0.08s;" @tap="onTeacherTap">
        <view class="teacher-left">
          <view class="teacher-avatar-wrap">
            <image
              v-if="teacher.avatar"
              class="teacher-avatar"
              :src="teacher.avatar"
              mode="aspectFill"
            />
            <view v-else class="teacher-avatar-ph" />
            <view class="teacher-verify">
              <text class="teacher-verify-icon">✓</text>
            </view>
          </view>
        </view>
        <view class="teacher-body">
          <view class="teacher-name-row">
            <text class="teacher-name">{{ teacher.name }}</text>
            <view class="teacher-badge">
              <text class="teacher-badge-text">认证讲师</text>
            </view>
          </view>
          <text v-if="teacher.bio" class="teacher-bio">{{ teacher.bio }}</text>
          <view class="teacher-stats">
            <text class="star-icon sm">★</text>
            <text class="teacher-rating-val">{{ teacher.rating || '0' }}</text>
            <text class="teacher-students">· {{ teacher.student_count || 0 }}位学员</text>
          </view>
        </view>
        <view class="teacher-arrow">
          <view class="arrow-icon" />
        </view>
      </view>

      <!-- 课程介绍区域 -->
      <view class="section intro-section animate-in" style="animation-delay: 0.16s;">
        <view class="section-header">
          <view class="section-title-group">
            <view class="section-bar" />
            <text class="section-title">课程介绍</text>
          </view>
        </view>
        <text class="intro-text">{{ course.description || '暂无课程介绍' }}</text>
        <view class="feature-grid">
          <view class="feature-item">
            <text class="feature-icon">◎</text>
            <text class="feature-text">高频考点精准梳理</text>
          </view>
          <view class="feature-item">
            <text class="feature-icon">◎</text>
            <text class="feature-text">三步答题法</text>
          </view>
          <view class="feature-item">
            <text class="feature-icon">◎</text>
            <text class="feature-text">配套资料免费送</text>
          </view>
          <view class="feature-item">
            <text class="feature-icon">◎</text>
            <text class="feature-text">课后答疑</text>
          </view>
        </view>
      </view>

      <!-- 课程目录区域 -->
      <view class="section lessons-section animate-in" style="animation-delay: 0.24s;">
        <view class="section-header">
          <view class="section-title-group">
            <view class="section-bar" />
            <text class="section-title">课程目录</text>
          </view>
          <text class="section-sub">共{{ lessons.length }}课时</text>
        </view>
        <view v-if="lessons.length === 0" class="empty-state">
          <text class="empty-text">暂无课程目录</text>
        </view>
        <view v-else class="lessons-list">
          <view
            v-for="(lesson, idx) in displayLessons"
            :key="lesson.id || idx"
            class="lesson-item"
          >
            <view :class="['lesson-icon-wrap', lesson.is_free_preview ? 'active' : 'locked']">
              <text :class="['lesson-icon', lesson.is_free_preview ? 'play' : 'lock']">
                {{ lesson.is_free_preview ? '▶' : '◼' }}
              </text>
            </view>
            <view class="lesson-body">
              <text class="lesson-title">{{ lesson.title }}</text>
              <text class="lesson-meta">
                {{ lesson.duration_minutes ? lesson.duration_minutes + '分钟' : '45分钟' }}{{ lesson.is_free_preview ? ' · 免费试听' : '' }}
              </text>
            </view>
            <text :class="['lesson-status', lesson.is_free_preview ? 'available' : '']">
              {{ lesson.is_free_preview ? '可试听' : '付费' }}
            </text>
          </view>
          <view v-if="lessons.length > 4" class="expand-btn" @tap="toggleLessons">
            <text class="expand-text">
              {{ lessonsExpanded ? '收起' : '查看全部' + lessons.length + '课时' }}
              <text class="expand-arrow">{{ lessonsExpanded ? '▲' : '▼' }}</text>
            </text>
          </view>
        </view>
      </view>

      <!-- 学员评价区域 -->
      <view class="section reviews-section animate-in" style="animation-delay: 0.32s;">
        <view class="section-header">
          <view class="section-title-group">
            <view class="section-bar" />
            <text class="section-title">学员评价</text>
          </view>
          <text class="section-sub">{{ reviewSummary.count }}条</text>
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
            <text class="review-time">{{ review.date }}</text>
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

      <!-- 相关课程 -->
      <view v-if="relatedCourses.length > 0" class="section related-section animate-in" style="animation-delay: 0.40s;">
        <view class="section-header">
          <view class="section-title-group">
            <view class="section-bar" />
            <text class="section-title">相关课程</text>
          </view>
        </view>
        <scroll-view class="related-scroll" scroll-x :show-scrollbar="false">
          <view class="related-list">
            <view
              v-for="rc in relatedCourses"
              :key="rc.id"
              class="related-card"
              @tap="onRelatedCourse(rc)"
            >
              <image
                v-if="rc.cover_image"
                class="related-cover"
                :src="rc.cover_image"
                mode="aspectFill"
              />
              <view v-else class="related-cover-ph" />
              <view class="related-body">
                <text class="related-name">{{ rc.name }}</text>
                <view class="related-price">
                  <template v-if="rc.has_fixed_schedule">
                    <text class="related-price-val">¥{{ rc.price }}</text>
                    <text class="related-price-unit">/课时</text>
                  </template>
                  <text v-else class="related-price-val">线上视频</text>
                </view>
              </view>
            </view>
          </view>
        </scroll-view>
      </view>

      <!-- 底部留白 -->
      <view class="bottom-space" />
    </scroll-view>

    <!-- 底部操作栏 -->
    <view class="bottom-bar">
      <view class="action-ico" @tap="onToggleFav">
        <view :class="['action-ico-badge', 'badge-fav', { active: isFav }]">
          <view :class="['icon', isFav ? 'icon-heart-filled' : 'icon-heart', 'action-ico-icon']" />
        </view>
        <text :class="['action-ico-text', { active: isFav }]">关注</text>
      </view>
      <view class="action-ico" @tap="onOpenCS">
        <view class="action-ico-badge badge-cs">
          <view class="icon icon-headset action-ico-icon" />
        </view>
        <text class="action-ico-text">客服</text>
      </view>
      <view class="bottom-price">
        <text class="bottom-price-label">{{ course.has_fixed_schedule ? '单课时' : '线上视频' }}</text>
        <view v-if="course.has_fixed_schedule" class="bottom-price-row">
          <text class="bottom-price-val">¥{{ course.price || 0 }}</text>
          <text class="bottom-price-suffix">起</text>
        </view>
        <text v-else class="bottom-price-suffix">按课时购买</text>
      </view>
      <view class="book-btn" @tap="onBook">
        <text class="book-btn-text">立即预约</text>
      </view>
    </view>

    <DetailShareSheet
      :visible="shareVisible"
      :title="course.name || '课程详情'"
      :status-bar-height="statusBarHeight"
      @close="shareVisible = false"
    />
  </view>
</template>

<script>
import { getCourseDetail } from '@/api/training'
import { getReviewList, getReviewSummary } from '@/api/review'
import { buildStarChars, formatRelativeDay } from '@/utils/formatters'
import { followCourse, isCourseFollowed, unfollowCourse } from '@/services/followedCourses'
import { ensureLogin } from '@/utils/auth'
import { openCSChat } from '@/utils/customerService'
import { getNavBarMetrics } from '@/utils/systemInfo'
import DetailShareSheet from '@/components/DetailShareSheet.vue'

export default {
  components: { DetailShareSheet },
  data() {
    return {
      statusBarHeight: 0,
      navPaddingRight: 0,
      navBarHeight: 0,
      shareVisible: false,
      courseId: null,
      course: {},
      teacher: null,
      room: null,
      lessons: [],
      relatedCourses: [],
      loading: true,
      isFav: false,
      lessonsExpanded: false,
      reviews: [],
      reviewsLoading: true,
      reviewSummary: { average: 0, count: 0 },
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
      return `/pages/training/course-detail?course_id=${this.courseId}`
    },

    // 均分与条数取自概览接口：course schema 不返回 review_count，
    // 且只应统计已通过审核的评价，course.rating 的口径与之不一致
    reviewAverageText() {
      return Number(this.reviewSummary.average || 0).toFixed(1)
    },

    displayLessons() {
      if (this.lessonsExpanded || this.lessons.length <= 4) return this.lessons
      return this.lessons.slice(0, 4)
    },

    heroImage() {
      return this.course.cover_image || ''
    },

    tagsList() {
      const tags = this.course.tags || []
      if (this.course.is_hot) {
        return ['热销', ...tags]
      }
      return tags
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

    if (options.course_id) {
      this.courseId = Number(options.course_id)
      this.isFav = isCourseFollowed(this.courseId)
      this.loadCourseDetail()
      this.loadReviews()
    }
  },

  onShareAppMessage() {
    return {
      title: `${this.course.name || '课程详情'}｜去静界`,
      path: this.sharePath,
      imageUrl: this.heroImage || '',
    }
  },

  onShareTimeline() {
    return {
      title: `${this.course.name || '课程详情'}｜去静界`,
      query: `course_id=${this.courseId || ''}`,
      imageUrl: this.heroImage || '',
    }
  },

  methods: {
    async loadCourseDetail() {
      this.loading = true
      try {
        const data = await getCourseDetail(this.courseId)
        if (data) {
          this.course = data.course || data
          this.teacher = data.teacher || this.course.teacher || null
          this.lessons = data.lessons || this.course.lessons || []
          this.relatedCourses = data.related_courses || []
          this.isFav = isCourseFollowed(this.courseId)
        }
      } catch {
        // keep defaults
      } finally {
        this.loading = false
      }
    },

    // 学员评价：区块只取前 3 条，均分与条数走概览接口
    async loadReviews() {
      try {
        const [list, summary] = await Promise.all([
          getReviewList({ course_id: this.courseId, page: 1, page_size: 3 }),
          getReviewSummary({ course_id: this.courseId }),
        ])
        this.reviewSummary = summary || { average: 0, count: 0 }
        this.reviews = (list?.items || []).map((item) => {
          const name = item.user_nickname || '匿名用户'
          return {
            avatar: item.user_avatar || '',
            name,
            initial: name.slice(0, 1),
            content: item.content,
            date: formatRelativeDay(item.created_at),
            stars: buildStarChars(item.rating),
          }
        })
      } catch {
        // 降级为空状态，不阻塞课程详情主体渲染
        this.reviews = []
        this.reviewSummary = { average: 0, count: 0 }
      } finally {
        this.reviewsLoading = false
      }
    },

    onViewAllReviews() {
      const title = encodeURIComponent(this.course.name || '学员评价')
      uni.navigateTo({ url: `/pages-sub/review/list?course_id=${this.courseId}&title=${title}` })
    },

    onBack() {
      uni.navigateBack()
    },

    openShare() {
      this.shareVisible = true
    },

    async onToggleFav() {
      if (!this.courseId) return
      if (!ensureLogin()) return

      if (this.isFav) {
        try {
          await unfollowCourse(this.courseId)
          this.isFav = false
          uni.showToast({ title: '已取消关注', icon: 'none' })
        } catch {
          uni.showToast({ title: '取消关注失败，请重试', icon: 'none' })
        }
        return
      }

      try {
        await followCourse({
          ...this.course,
          id: this.course.id || this.courseId,
          name: this.course.name || '未命名课程',
        })
        this.isFav = true
        uni.showToast({ title: '已加入关注课程', icon: 'none' })
      } catch {
        uni.showToast({ title: '关注失败，请重试', icon: 'none' })
      }
    },

    onBook() {
      if (!this.courseId) return
      uni.navigateTo({
        url: `/pages/training/course-booking?course_id=${this.courseId}`,
      })
    },

    onOpenCS() {
      openCSChat(this.course.creator_username)
    },

    toggleLessons() {
      this.lessonsExpanded = !this.lessonsExpanded
    },

    onTeacherTap() {
      if (!this.teacher || !this.teacher.id) return
      const roomId = this.course.room && this.course.room.id
      uni.navigateTo({
        url: `/pages-sub/teacher/profile?teacher_id=${this.teacher.id}${roomId ? `&room_id=${roomId}` : ''}`,
      })
    },

    onRelatedCourse(course) {
      if (!course || !course.id) return
      uni.redirectTo({ url: '/pages/training/course-detail?course_id=' + course.id })
    },
  },
}
</script>

<style lang="scss" scoped>
.page {
  background: linear-gradient(180deg, $bg-hero 0, $bg-color 520rpx);
  min-height: 100vh;
}

/* === 导航栏 === */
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

/* === Hero === */
.hero {
  position: relative;
  height: 420rpx;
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
  background: linear-gradient(180deg, rgba(24, 31, 54, 0.18) 0%, rgba(24, 31, 54, 0.02) 40%, rgba(24, 31, 54, 0.42) 100%);
}

/* === 课程信息卡 === */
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

.tags-row {
  display: flex;
  flex-wrap: wrap;
  gap: 12rpx;
  margin-bottom: 14rpx;
}

.tag {
  padding: 7rpx 18rpx;
  border-radius: 999rpx;
}

.tag-hot {
  background: rgba(255, 71, 87, 0.1);
}

.tag-hot .tag-text {
  color: $danger;
  font-size: 22rpx;
  font-weight: 500;
}

.tag-blue {
  background: $primary-soft;
  border: 1rpx solid rgba(79, 110, 247, 0.08);
}

.tag-blue .tag-text {
  color: $primary;
  font-size: 22rpx;
  font-weight: 500;
}

.course-name {
  font-size: 36rpx;
  font-weight: 700;
  color: $text-primary;
  line-height: 1.3;
  display: block;
}

.stats-row {
  display: flex;
  align-items: center;
  gap: 20rpx;
  margin-top: 16rpx;
}

.stats-item {
  display: flex;
  align-items: center;
  gap: 6rpx;
}

.star-icon {
  color: #ffc107;
  font-size: 28rpx;
}

.star-icon.sm {
  font-size: 22rpx;
}

.stats-value {
  font-size: 28rpx;
  font-weight: 600;
  color: $text-primary;
}

.stats-sub {
  font-size: 22rpx;
  color: $text-muted;
}

.stats-text {
  font-size: 24rpx;
  color: $text-secondary;
}

.price-area {
  display: flex;
  align-items: flex-end;
  justify-content: space-between;
  margin-top: 20rpx;
  padding-top: 20rpx;
  border-top: 1rpx solid rgba(99, 110, 114, 0.08);
}

.price-main {
  display: flex;
  align-items: baseline;
}

.price-symbol {
  font-size: 28rpx;
  font-weight: 700;
  color: $primary;
}

.price-value {
  font-size: 44rpx;
  font-weight: 700;
  color: $primary;
  line-height: 1;
}

.price-unit {
  font-size: 22rpx;
  color: $text-muted;
  margin-left: 4rpx;
}

.hot-badge {
  display: flex;
  align-items: center;
  gap: 4rpx;
}

.hot-text {
  font-size: 22rpx;
  color: #e67900;
  font-weight: 500;
}

/* === 教师信息卡 === */
.teacher-card {
  margin: 24rpx 28rpx 0;
  background: $surface;
  border-radius: 32rpx;
  padding: 28rpx;
  box-shadow: $shadow-card;
  border: 1rpx solid $border-soft;
  display: flex;
  align-items: center;
  gap: 20rpx;
}

.teacher-card:active {
  background: $surface-soft;
}

.teacher-avatar-wrap {
  position: relative;
  flex-shrink: 0;
}

.teacher-avatar {
  width: 96rpx;
  height: 96rpx;
  border-radius: 50%;
}

.teacher-avatar-ph {
  width: 96rpx;
  height: 96rpx;
  border-radius: 50%;
  background: $surface-soft;
}

.teacher-verify {
  position: absolute;
  right: -4rpx;
  bottom: -4rpx;
  width: 36rpx;
  height: 36rpx;
  border-radius: 50%;
  background: $success;
  border: 4rpx solid $surface;
  display: flex;
  align-items: center;
  justify-content: center;
}

.teacher-verify-icon {
  font-size: 18rpx;
  color: $white;
  font-weight: 700;
}

.teacher-body {
  flex: 1;
  min-width: 0;
}

.teacher-name-row {
  display: flex;
  align-items: center;
  gap: 12rpx;
}

.teacher-name {
  font-size: 28rpx;
  font-weight: 600;
  color: $text-primary;
}

.teacher-badge {
  padding: 4rpx 14rpx;
  border-radius: 999rpx;
  background: $primary-soft;
}

.teacher-badge-text {
  font-size: 20rpx;
  color: $primary;
  font-weight: 500;
}

.teacher-bio {
  font-size: 22rpx;
  color: $text-muted;
  margin-top: 6rpx;
  display: block;
}

.teacher-stats {
  display: flex;
  align-items: center;
  gap: 6rpx;
  margin-top: 8rpx;
}

.teacher-rating-val {
  font-size: 24rpx;
  font-weight: 500;
  color: $text-primary;
}

.teacher-students {
  font-size: 22rpx;
  color: $text-muted;
}

.teacher-arrow {
  flex-shrink: 0;
}

.arrow-icon {
  width: 16rpx;
  height: 16rpx;
  border-right: 4rpx solid $text-muted;
  border-bottom: 4rpx solid $text-muted;
  transform: rotate(-45deg);
}

/* === 通用 section === */
.section {
  margin: 28rpx 28rpx 0;
}

.section-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin-bottom: 20rpx;
}

.section-title-group {
  display: flex;
  align-items: center;
  gap: 12rpx;
}

.section-bar {
  width: 6rpx;
  height: 28rpx;
  border-radius: 6rpx;
  background: $primary;
}

.section-title {
  font-size: 31rpx;
  font-weight: 700;
  color: $text-primary;
}

.section-sub {
  font-size: 24rpx;
  color: $text-muted;
}

/* === 课程介绍 === */
.intro-section {
  background: $surface;
  border-radius: 32rpx;
  padding: 28rpx;
  box-shadow: $shadow-card;
  border: 1rpx solid $border-soft;
}

.intro-text {
  font-size: 26rpx;
  line-height: 1.7;
  color: $text-secondary;
  display: block;
}

.feature-grid {
  display: grid;
  grid-template-columns: repeat(2, 1fr);
  gap: 14rpx;
  margin-top: 20rpx;
}

.feature-item {
  display: flex;
  align-items: center;
  gap: 10rpx;
  background: $primary-soft;
  border-radius: 16rpx;
  padding: 16rpx 20rpx;
}

.feature-icon {
  font-size: 22rpx;
  color: $primary;
}

.feature-text {
  font-size: 24rpx;
  color: $text-secondary;
}

/* === 课程目录 === */
.lessons-section {
  background: $surface;
  border-radius: 32rpx;
  padding: 28rpx;
  box-shadow: $shadow-card;
  border: 1rpx solid $border-soft;
}

.lessons-list {
  display: flex;
  flex-direction: column;
}

.lesson-item {
  display: flex;
  align-items: center;
  gap: 18rpx;
  padding: 22rpx 0;
  border-bottom: 1rpx solid rgba(99, 110, 114, 0.06);
}

.lesson-item:last-child {
  border-bottom: none;
}

.lesson-icon-wrap {
  width: 60rpx;
  height: 60rpx;
  border-radius: 16rpx;
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
}

.lesson-icon-wrap.active {
  background: rgba(7, 193, 96, 0.1);
}

.lesson-icon-wrap.locked {
  background: $surface-soft;
}

.lesson-icon {
  font-size: 22rpx;
}

.lesson-icon.play {
  color: $success;
}

.lesson-icon.lock {
  color: $text-muted;
}

.lesson-body {
  flex: 1;
  min-width: 0;
}

.lesson-title {
  font-size: 26rpx;
  color: $text-primary;
  display: block;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.lesson-meta {
  font-size: 22rpx;
  color: $text-muted;
  margin-top: 4rpx;
  display: block;
}

.lesson-status {
  font-size: 24rpx;
  color: $text-muted;
  flex-shrink: 0;
}

.lesson-status.available {
  color: $success;
  font-weight: 500;
}

.expand-btn {
  padding: 20rpx 0 4rpx;
  text-align: center;
}

.expand-text {
  font-size: 26rpx;
  color: $primary;
  font-weight: 500;
}

.expand-arrow {
  font-size: 20rpx;
  color: $primary;
  margin-left: 6rpx;
}

/* === 学员评价 === */
.reviews-section {
  background: $surface;
  border-radius: 32rpx;
  padding: 28rpx;
  box-shadow: $shadow-card;
  border: 1rpx solid $border-soft;
}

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

.review-star-off {
  color: $text-muted;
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

.review-empty {
  padding: 32rpx 0;
  text-align: center;
}

.review-empty-text {
  font-size: 24rpx;
  color: $text-muted;
}

/* === 相关课程 === */
.related-section {
  border-radius: 32rpx;
  padding: 28rpx;
  box-shadow: $shadow-card;
  border: 1rpx solid $border-soft;
}

.related-scroll {
  white-space: nowrap;
}

.related-list {
  display: inline-flex;
  gap: 18rpx;
  padding-bottom: 4rpx;
}

.related-card {
  width: 280rpx;
  background: $surface;
  border-radius: 24rpx;
  overflow: hidden;
  box-shadow: $shadow-card;
  border: 1rpx solid $border-soft;
  flex-shrink: 0;
}

.related-card:active {
  opacity: 0.85;
}

.related-cover {
  width: 100%;
  height: 168rpx;
}

.related-cover-ph {
  width: 100%;
  height: 168rpx;
  background: $surface-soft;
}

.related-body {
  padding: 16rpx 18rpx;
}

.related-name {
  font-size: 26rpx;
  font-weight: 500;
  color: $text-primary;
  display: block;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.related-price {
  display: flex;
  align-items: baseline;
  margin-top: 8rpx;
}

.related-price-val {
  font-size: 28rpx;
  font-weight: 700;
  color: $primary;
}

.related-price-unit {
  font-size: 20rpx;
  color: $text-muted;
  margin-left: 4rpx;
}

/* === 底部操作栏 === */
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

.bottom-price {
  display: flex;
  flex-direction: column;
  flex-shrink: 0;
}

.bottom-price-label {
  font-size: 20rpx;
  color: $text-muted;
  line-height: 1.1;
}

.bottom-price-row {
  display: flex;
  align-items: baseline;
}

.bottom-price-val {
  font-size: 36rpx;
  font-weight: 700;
  color: $primary;
  line-height: 1.1;
}

.bottom-price-suffix {
  font-size: 22rpx;
  color: $text-muted;
  margin-left: 2rpx;
}

.book-btn {
  flex: 1;
  height: 92rpx;
  background: $gradient-primary;
  border-radius: 44rpx;
  display: flex;
  align-items: center;
  justify-content: center;
  box-shadow: $shadow-float;
}

.book-btn:active {
  background: $primary-dark;
  transform: translateY(1rpx);
}

.book-btn-text {
  font-size: 30rpx;
  font-weight: 600;
  color: $white;
}

/* === 动画 === */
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
