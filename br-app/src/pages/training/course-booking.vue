<template>
  <view class="page" :class="themeClass">
    <!-- Custom Navigation Bar -->
    <view class="nav-bar">
      <view class="nav-back" @tap="goBack">
        <view class="nav-back-arrow" />
      </view>
      <text class="nav-title">预约课程</text>
      <view class="nav-placeholder" />
    </view>

    <scroll-view class="content" scroll-y>
      <!-- Loading state -->
      <view v-if="pageLoading" class="loading-wrap">
        <text class="loading-text">加载中...</text>
      </view>

      <template v-else>
        <!-- Course Info Summary -->
        <view class="card course-card">
          <view class="course-row">
            <image
              v-if="courseInfo.cover_image"
              class="course-cover"
              :src="courseInfo.cover_image"
              mode="aspectFill"
            />
            <view v-else class="course-cover course-cover-placeholder" />
            <view class="course-info">
              <text class="course-name">{{ courseInfo.name }}</text>
              <view class="teacher-row">
                <image
                  v-if="courseInfo.teacher && courseInfo.teacher.avatar"
                  class="teacher-avatar"
                  :src="courseInfo.teacher.avatar"
                  mode="aspectFill"
                />
                <view v-else class="teacher-avatar teacher-avatar-placeholder" />
                <text class="teacher-name">{{ teacherName }} 老师</text>
              </view>
            </view>
            <view v-if="!isVideoMode" class="course-price-wrap">
              <text class="course-price">¥{{ currentUnitPrice }}</text>
              <text class="course-price-unit">/课时</text>
            </view>
          </view>
        </view>

        <!-- Booking Type Selection -->
        <view class="card type-card">
          <view class="section-header">
            <view class="section-bar" />
            <text class="section-title">预约类型</text>
          </view>
          <view class="type-grid" :class="{ 'type-grid--three': typeCount === 3, 'type-grid--one': typeCount === 1 }">
            <view
              v-if="hasVideoLessons"
              :class="['type-item', { active: bookingType === 'video' }]"
              @tap="switchBookingType('video')"
            >
              <view class="type-item-header">
                <text class="type-item-name">线上视频</text>
                <view :class="['type-radio', { active: bookingType === 'video' }]">
                  <view v-if="bookingType === 'video'" class="type-radio-dot" />
                </view>
              </view>
              <text class="type-item-desc">按课时购买，随时观看</text>
              <view class="type-item-price-row">
                <text class="type-item-price">按课时计费</text>
              </view>
            </view>
            <view
              v-if="canBookFixed"
              :class="['type-item', { active: bookingType === 'fixed' }]"
              @tap="switchBookingType('fixed')"
            >
              <view class="type-item-header">
                <text class="type-item-name">固定班课</text>
                <view :class="['type-radio', { active: bookingType === 'fixed' }]">
                  <view v-if="bookingType === 'fixed'" class="type-radio-dot" />
                </view>
              </view>
              <text class="type-item-desc">{{ scheduleDesc || '按课表上课' }}</text>
              <view class="type-item-price-row">
                <text class="type-item-price">¥{{ courseInfo.price }}</text>
                <text class="type-item-unit">/课时</text>
              </view>
            </view>
            <view
              v-if="hasFixedSchedule && Number(courseInfo.custom_price) > 0"
              :class="['type-item', { active: bookingType === 'custom' }]"
              @tap="switchBookingType('custom')"
            >
              <view class="type-item-header">
                <text class="type-item-name">1V1私人定制</text>
                <view :class="['type-radio', { active: bookingType === 'custom' }]">
                  <view v-if="bookingType === 'custom'" class="type-radio-dot" />
                </view>
              </view>
              <text class="type-item-desc">自由选择时间</text>
              <view class="type-item-price-row">
                <text class="type-item-price">¥{{ courseInfo.custom_price }}</text>
                <text class="type-item-unit">/课时</text>
              </view>
            </view>
          </view>
        </view>

        <!-- Lesson Selection -->
        <view class="card lesson-card">
          <view class="lesson-header">
            <view class="section-header">
              <view class="section-bar" />
              <text class="section-title">选择课时</text>
            </view>
            <text class="lesson-count">已选 <text class="lesson-count-num">{{ selectedLessonIds.length }}</text> 节</text>
          </view>

          <view
            v-for="(lesson, index) in visibleLessons"
            :key="lesson.id"
            :class="['lesson-item', { selected: selectedLessonIds.includes(lesson.id), disabled: isLessonDisabled(lesson) }]"
            @tap="toggleLesson(lesson)"
          >
            <view :class="['lesson-checkbox', { disabled: isLessonDisabled(lesson) }]">
              <text v-if="selectedLessonIds.includes(lesson.id)" class="lesson-check-icon">✓</text>
            </view>
            <view class="lesson-icon-wrap">
              <text class="lesson-play-icon">▶</text>
            </view>
            <view class="lesson-info">
              <view class="lesson-title-row">
                <text class="lesson-title">{{ lesson.title }}</text>
                <text v-if="lesson.is_free_preview" class="lesson-free-tag">试听</text>
              </view>
              <view class="lesson-meta">
                <text class="lesson-duration">{{ formatDuration(lesson.duration_minutes) }}</text>
                <text v-if="isVideoMode && !lesson.has_video" class="lesson-status lesson-status-expired">暂无视频</text>
                <text v-else-if="isLessonExpired(lesson.id)" class="lesson-status lesson-status-expired">已过期</text>
                <text v-else class="lesson-status">{{ isVideoMode ? '可观看' : '可预约' }}</text>
              </view>
            </view>
            <text v-if="isVideoMode" :class="['lesson-price', { 'lesson-price-free': !lesson.price || lesson.is_free_preview }]">¥{{ money(lesson.is_free_preview ? 0 : (lesson.price || 0)) }}</text>
            <text v-else :class="['lesson-price', { 'lesson-price-free': lesson.is_free_preview }]">{{ lesson.is_free_preview ? '¥0' : '¥' + currentUnitPrice }}</text>
          </view>

          <!-- Full course promo -->
          <view
            v-if="!isVideoMode && !isFullPackage && currentFullPackagePrice"
            :class="['full-package-bar', { 'full-package-bar-disabled': hasExpiredLessons }]"
            @tap="selectFullPackage"
          >
            <view class="full-package-left">
              <view class="full-package-icon-wrap">
                <text class="full-package-icon-text">¥</text>
              </view>
              <view class="full-package-text">
                <text class="full-package-title">全套{{ lessons.length }}课时更划算</text>
                <text v-if="hasExpiredLessons" class="full-package-save full-package-warn">含过期课时，不可选全套</text>
                <text v-else class="full-package-save">立省¥{{ fullPackageSaveAmount }}</text>
              </view>
            </view>
            <text class="full-package-link">{{ hasExpiredLessons ? '不可选' : '选择全套 ›' }}</text>
          </view>

          <!-- Expand/collapse toggle -->
          <view
            v-if="lessons.length > 4 && !isFullPackage"
            class="lessons-expand-btn"
            @tap="lessonsExpanded = !lessonsExpanded"
          >
            <text class="lessons-expand-text">{{ lessonsExpanded ? '收起课时' : '查看全部' + lessons.length + '节课时' }}</text>
            <text class="lessons-expand-arrow">{{ lessonsExpanded ? '∧' : '›' }}</text>
          </view>
        </view>

        <!-- Schedule: Fixed -->
        <view v-if="scheduleType === 'fixed'" class="card schedule-card">
          <view class="section-header">
            <view class="section-bar" />
            <text class="section-title">上课时间</text>
          </view>
          <view class="schedule-fixed-box">
            <view class="schedule-icon-wrap">
              <text class="schedule-cal-icon">☑</text>
            </view>
            <view class="schedule-info">
              <text v-if="startDateDesc" class="schedule-start-date-big">{{ startDateDesc }}</text>
              <text class="schedule-time-text">{{ scheduleDesc || '按课表上课' }}</text>
              <text class="schedule-desc">固定班课，按课表上课</text>
            </view>
          </view>
        </view>

        <!-- Schedule: Custom -->
        <view v-if="scheduleType === 'custom'" class="card schedule-card">
          <view class="schedule-header">
            <view class="section-header">
              <view class="section-bar" />
              <text class="section-title">选择上课时间</text>
            </view>
            <view class="cs-entry" @tap="onOpenCS">
              <view class="cs-icon-wrap">
                <view class="icon icon-headset cs-icon" />
              </view>
              <text class="cs-text">联系客服</text>
            </view>
          </view>

          <!-- Weekday selector -->
          <scroll-view class="weekday-scroll" scroll-x :show-scrollbar="false">
            <view class="weekday-list">
              <view
                v-for="day in weekdayList"
                :key="day.weekdayNum"
                :class="['weekday-item', { active: selectedWeekday === day.weekdayNum, disabled: !teacherAvailableWeekdays.includes(day.weekdayNum) }]"
                @tap="onSelectWeekday(day)"
              >
                <text class="weekday-name">{{ day.name }}</text>
                <text class="weekday-date">{{ day.date }}</text>
              </view>
            </view>
          </scroll-view>

          <!-- Time slots grid -->
          <view v-if="hasAvailableTimeSlots" class="time-grid">
            <view
              v-for="slot in timeSlots"
              :key="slot.value"
              :class="['time-slot', { selected: selectedTimeSlot === slot.value }]"
              @tap="onSelectTimeSlot(slot)"
            >
              <view class="time-slot-range">
                <text class="time-slot-start">{{ slot.start }}</text>
                <text class="time-slot-sep">-</text>
                <text class="time-slot-end">{{ slot.end }}</text>
              </view>
            </view>
          </view>
          <view v-else class="no-time-slots-tip">
            <text class="no-time-slots-text">请联系客服，确认具体上课时间哈~</text>
          </view>
        </view>

        <!-- Bottom spacing -->
        <view class="bottom-space" />
      </template>
    </scroll-view>

    <!-- Fixed bottom bar -->
    <view v-if="!pageLoading" class="bottom-bar">
      <view class="bottom-info">
        <view class="bottom-seat-info">
          <text class="bottom-lesson-count">已选 {{ selectedLessonIds.length }} 节</text>
          <text class="bottom-sep"> · </text>
          <text class="bottom-zone">{{ bookingTypeLabel }}</text>
        </view>
        <text class="bottom-lesson-titles">{{ selectedLessonTitles || '请选择课时' }}</text>
      </view>
      <view class="bottom-price-row">
        <text class="bottom-price">
          <text class="bottom-price-symbol">¥</text>{{ bottomPrice }}
        </text>
        <view :class="['btn-pay', { disabled: !selectedLessonIds.length }]" @tap="confirmSelection">
          <text class="btn-pay-text">确认选课</text>
        </view>
      </view>
    </view>
  </view>
</template>

<script>
import { getCourseLessons } from '@/api/courseBooking'
import { formatMoney, formatCourseSchedule, formatCourseStartDate } from '@/utils/formatters'
import { ensureLogin } from '@/utils/auth'
import { openCSChat } from '@/utils/customerService'
import { computeFullPackageSaveAmount, computePriceSummary } from '@/utils/coursePricing'


export default {
  data() {
    return {
      courseId: null,
      courseInfo: {},
      lessons: [],
      selectedLessonIds: [],
      bookingType: 'fixed',
      scheduleType: 'fixed',
      isFullPackage: false,
      lessonsExpanded: false,
      lessonScheduleMap: {},  // lesson_id -> date string (YYYY-MM-DD)
      hasFixedSchedule: false,

      // Custom schedule time picker
      // 不默认选中周几：未选择时统一展示「请联系客服」提示，避免不同课程因老师可排课时段
      // 分布不同而出现「默认展示时间段 / 默认展示提示」的不一致
      selectedWeekday: null,
      selectedTimeSlot: '',
      teacherAvailableSlots: [],

      // UI
      pageLoading: true,
    }
  },

  computed: {
    teacherName() {
      if (this.courseInfo.teacher) {
        return this.courseInfo.teacher.name || ''
      }
      return ''
    },

    currentUnitPrice() {
      return this.bookingType === 'fixed'
        ? this.courseInfo.price
        : this.courseInfo.custom_price
    },

    isVideoMode() {
      return this.bookingType === 'video'
    },

    hasVideoLessons() {
      return this.lessons.some(lesson => lesson.has_video)
    },

    // 固定班课所有课时均已过期（含今天），视为已结课，不再展示该预约类型
    fixedAllExpired() {
      if (!this.hasFixedSchedule || !this.lessons.length) return false
      if (!Object.keys(this.lessonScheduleMap).length) return false
      const todayStr = this.getTodayStr()
      return this.lessons.every(lesson => {
        const lessonDate = this.lessonScheduleMap[lesson.id]
        return !!lessonDate && lessonDate <= todayStr
      })
    },

    canBookFixed() {
      return this.hasFixedSchedule && !this.fixedAllExpired
    },

    typeCount() {
      return (this.canBookFixed ? 1 : 0)
        + (this.hasFixedSchedule && Number(this.courseInfo.custom_price) > 0 ? 1 : 0)
        + (this.hasVideoLessons ? 1 : 0)
    },

    bookingTypeLabel() {
      return { fixed: '固定班课', custom: '1V1私人定制', video: '线上视频' }[this.bookingType] || ''
    },

    selectedLessonTitles() {
      return this.lessons
        .filter(lesson => this.selectedLessonIds.includes(lesson.id))
        .map(lesson => lesson.title)
        .join('、')
    },

    bottomPrice() {
      return computePriceSummary({
        courseInfo: this.courseInfo,
        lessons: this.lessons,
        selectedIds: this.selectedLessonIds,
        bookingType: this.bookingType,
        isFullPackage: this.isFullPackage,
      }).totalPrice
    },

    scheduleDesc() {
      if (this.courseInfo.schedule) {
        return formatCourseSchedule(this.courseInfo.schedule)
      }
      return ''
    },

    startDateDesc() {
      return formatCourseStartDate(this.courseInfo.start_date)
    },

    startDateFormatted() {
      const sd = this.courseInfo.start_date
      if (!sd) return ''
      const text = String(sd).trim()
      return text.includes('T') ? text.slice(0, text.indexOf('T')) : text.slice(0, 10)
    },

    hasExpiredLessons() {
      if (this.bookingType !== 'fixed') return false
      if (!Object.keys(this.lessonScheduleMap).length) return false
      const todayStr = this.getTodayStr()
      return this.lessons.some(l => {
        const d = this.lessonScheduleMap[l.id]
        return d && d <= todayStr
      })
    },

    fullPackageSaveAmount() {
      return computeFullPackageSaveAmount({
        courseInfo: this.courseInfo,
        lessons: this.lessons,
        bookingType: this.bookingType,
      })
    },

    currentFullPackagePrice() {
      return this.bookingType === 'fixed'
        ? this.courseInfo.full_package_price
        : this.courseInfo.full_custom_price
    },

    weekdayList() {
      const weekdays = ['周一', '周二', '周三', '周四', '周五', '周六', '周日']
      const today = new Date()
      const currentDay = today.getDay() || 7 // Convert Sunday (0) to 7
      // 1V1私人定制：从3天后的日期开始列出一周
      const startOffset = this.bookingType === 'custom' ? 3 : 0
      const list = []
      for (let i = 0; i < 7; i++) {
        const dayIndex = (currentDay + startOffset + i - 1) % 7
        const d = new Date(today)
        d.setDate(today.getDate() + startOffset + i)
        list.push({
          weekdayNum: dayIndex + 1, // 1=Monday, 7=Sunday
          name: weekdays[dayIndex],
          date: `${d.getMonth() + 1}/${d.getDate()}`,
          dateValue: `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, '0')}-${String(d.getDate()).padStart(2, '0')}`,
        })
      }
      return list
    },

    selectedWeekdayDate() {
      // 选中星期几对应的日期（YYYY-MM-DD），作为定制订单下单基准日期，
      // 服务端据此推算课时上课日期，管理员确认时以第一课时日期为开课日期
      const day = this.weekdayList.find(d => d.weekdayNum === this.selectedWeekday)
      return day ? day.dateValue : ''
    },

    teacherAvailableWeekdays() {
      // 从老师的可排课时间段中提取可用的星期几（去重）
      if (!this.teacherAvailableSlots || !this.teacherAvailableSlots.length) return []
      const days = new Set()
      this.teacherAvailableSlots.forEach(slot => {
        if (typeof slot === 'object' && slot !== null && slot.weekday) {
          days.add(Number(slot.weekday))
        }
      })
      return Array.from(days).sort((a, b) => a - b)
    },

    timeSlots() {
      if (!this.teacherAvailableSlots || !this.teacherAvailableSlots.length) return []
      // 按选中的星期几过滤时间段
      const selectedWeekday = this.selectedWeekday
      return this.teacherAvailableSlots
        .filter(slot => {
          if (typeof slot === 'object' && slot !== null && slot.weekday) {
            return Number(slot.weekday) === selectedWeekday
          }
          // 字符串格式（无weekday信息）不过滤，全部显示
          return true
        })
        .map(slot => {
          let timeSlotStr
          if (typeof slot === 'object' && slot !== null) {
            timeSlotStr = slot.time_slot || ''
          } else if (typeof slot === 'string') {
            timeSlotStr = slot
          } else {
            return null
          }
          const parts = timeSlotStr.split('-')
          return {
            value: timeSlotStr,
            start: parts[0] || '',
            end: parts[1] || '',
          }
        })
        .filter(Boolean)
    },

    hasAvailableTimeSlots() {
      return this.timeSlots.length > 0
    },

    visibleLessons() {
      if (this.lessonsExpanded || this.isFullPackage) {
        return this.lessons
      }
      return this.lessons.slice(0, 4)
    },
  },

  onLoad(options) {
    if (!ensureLogin()) return
    this.courseId = options.course_id || options.id
    if (this.courseId) {
      this.loadCourseData()
    } else {
      uni.showToast({ title: '缺少课程参数', icon: 'none' })
    }
  },

  methods: {
    async loadCourseData() {
      this.pageLoading = true
      try {
        const res = await getCourseLessons(this.courseId)
        this.courseInfo = res.course || res
        this.lessons = res.lessons || []
        // 没有进行中的固定班课排课：只保留线上视频（若有），否则课程不可售
        this.hasFixedSchedule = !!res.schedule
        if (!this.hasFixedSchedule && this.hasVideoLessons) {
          this.bookingType = 'video'
          this.scheduleType = 'video'
          this.isFullPackage = false
        }

        // 从 schedule dict 获取开课日期（start_date 在 schedule 上，不在 course 上）
        if (res.schedule) {
          if (!this.courseInfo.start_date && res.schedule.start_date) {
            this.courseInfo.start_date = res.schedule.start_date
          }

          // 解析新表 lesson_schedules，建立 lesson_id -> date 映射
          if (Array.isArray(res.schedule.lesson_schedules)) {
            const map = {}
            res.schedule.lesson_schedules.forEach(item => {
              if (item.lesson_id && item.lesson_date) {
                map[item.lesson_id] = item.lesson_date
              }
            })
            this.lessonScheduleMap = map
          }

          // 从排课表获取教师信息
          if (res.schedule.teacher_id) {
            this.courseInfo.teacher = res.schedule.teacher || this.courseInfo.teacher
          }
        }

        // 固定班课已结课（全部课时过期）时，自动切换到其他可预约类型
        if (this.hasFixedSchedule && this.fixedAllExpired) {
          if (this.hasVideoLessons) {
            this.bookingType = 'video'
            this.scheduleType = 'video'
          } else if (Number(this.courseInfo.custom_price) > 0) {
            this.bookingType = 'custom'
            this.scheduleType = 'custom'
          }
          this.isFullPackage = false
          this.selectedLessonIds = []
        }

        // 解析老师可排课时间段
        if (this.courseInfo.teacher && this.courseInfo.teacher.available_time_slots) {
          this.teacherAvailableSlots = this.courseInfo.teacher.available_time_slots
        } else {
          this.teacherAvailableSlots = []
        }
      } catch (err) {
        uni.showToast({ title: '加载失败', icon: 'none' })
      } finally {
        this.pageLoading = false
      }
    },

    onSelectWeekday(day) {
      // 老师没有该天的可排课时间段时不可选
      if (!this.teacherAvailableWeekdays.includes(day.weekdayNum)) return
      this.selectedWeekday = day.weekdayNum
      // 切换星期几时清除已选时间段
      this.selectedTimeSlot = ''
    },

    onSelectTimeSlot(slot) {
      this.selectedTimeSlot = slot.value
    },

    toggleLesson(lesson) {
      if (this.isLessonDisabled(lesson)) return
      const idx = this.selectedLessonIds.indexOf(lesson.id)
      if (idx > -1) {
        this.selectedLessonIds.splice(idx, 1)
      } else {
        this.selectedLessonIds.push(lesson.id)
      }
      this.isFullPackage = !this.isVideoMode && this.selectedLessonIds.length === this.lessons.length
    },

    isLessonDisabled(lesson) {
      if (this.isVideoMode) return !lesson.has_video
      return this.isLessonExpired(lesson.id)
    },

    selectFullPackage() {
      // 存在过期课时时不允许选全套
      if (this.hasExpiredLessons) {
        uni.showToast({ title: '含过期课时，无法选择全套', icon: 'none' })
        return
      }
      this.selectedLessonIds = this.lessons.map(l => l.id)
      this.isFullPackage = true
      this.lessonsExpanded = true
      uni.showToast({ title: `已选择全套${this.lessons.length}课时，立省¥${this.fullPackageSaveAmount}`, icon: 'none' })
    },

    isLessonExpired(lessonId) {
      // 过期规则仅对固定班课有效，1V1私人定制不受此限制
      if (this.bookingType !== 'fixed') return false
      if (!this.lessonScheduleMap || !this.lessonScheduleMap[lessonId]) return false
      const lessonDate = this.lessonScheduleMap[lessonId]
      const todayStr = this.getTodayStr()
      return lessonDate <= todayStr
    },

    getTodayStr() {
      const now = new Date()
      // 使用 Asia/Shanghai 时区
      const shanghaiStr = now.toLocaleDateString('sv-SE', { timeZone: 'Asia/Shanghai' })
      return shanghaiStr
    },

    switchBookingType(type) {
      if (type === 'fixed' && !this.hasFixedSchedule) {
        uni.showToast({ title: '该课程暂无固定班课排课', icon: 'none' })
        return
      }
      if (type === 'custom' && !(this.hasFixedSchedule && Number(this.courseInfo.custom_price) > 0)) {
        uni.showToast({ title: '该课程暂不支持1V1私人定制', icon: 'none' })
        return
      }
      if (type === 'video' && !this.hasVideoLessons) {
        uni.showToast({ title: '该课程暂无线上视频', icon: 'none' })
        return
      }
      this.bookingType = type
      this.scheduleType = type
      // 切换预约类型时清除自定义时间选择
      this.selectedTimeSlot = ''
      // 线上视频只允许选择有视频的课时
      if (type === 'video') {
        const videoLessonIds = this.lessons.filter(l => l.has_video).map(l => l.id)
        this.selectedLessonIds = this.selectedLessonIds.filter(id => videoLessonIds.includes(id))
      }
      // 切回固定班课时，固定班课下不可选的过期课时需要取消选中
      if (type === 'fixed') {
        this.selectedLessonIds = this.selectedLessonIds.filter(id => !this.isLessonExpired(id))
      }
      // 全套优惠只取决于是否选中全部课时，切换类型后需重算，保持与确认订单页一致
      this.isFullPackage = type !== 'video' && this.selectedLessonIds.length === this.lessons.length
    },

    confirmSelection() {
      if (!this.selectedLessonIds.length) {
        uni.showToast({ title: '请至少选择一节课时', icon: 'none' })
        return
      }
      if (this.scheduleType === 'custom' && !this.selectedWeekdayDate) {
        uni.showToast({ title: '请选择上课日期', icon: 'none' })
        return
      }
      if (this.scheduleType === 'custom' && !this.selectedTimeSlot) {
        uni.showToast({ title: '请选择上课时段', icon: 'none' })
        return
      }
      const params = [
        `course_id=${this.courseId}`,
        `booking_type=${this.bookingType}`,
        `schedule_type=${this.scheduleType}`,
        `lesson_ids=${this.selectedLessonIds.join(',')}`,
      ]
      if (this.scheduleType === 'custom') {
        params.push(`start_date=${this.selectedWeekdayDate}`)
        if (this.selectedTimeSlot) params.push(`time_slot=${encodeURIComponent(this.selectedTimeSlot)}`)
      }
      uni.navigateTo({ url: `/pages/training/course-confirm?${params.join('&')}` })
    },

    onOpenCS() {
      openCSChat(this.courseInfo.creator_username)
    },

    goBack() {
      uni.navigateBack()
    },

    formatDuration(minutes) {
      if (!minutes) return ''
      if (minutes >= 60) {
        const h = Math.floor(minutes / 60)
        const m = minutes % 60
        return m > 0 ? `${h}小时${m}分钟` : `${h}小时`
      }
      return `${minutes}分钟`
    },

    money(value) {
      return money(value)
    },
  },
}

function money(value) {
  return formatMoney(value)
}
</script>

<style lang="scss" scoped>
.page {
  background: linear-gradient(180deg, $bg-warm 0, $bg-color 420rpx);
  height: 100vh;
  overflow: hidden;
  display: flex;
  flex-direction: column;
  position: relative;
}

/* 滚动容器占满导航栏以外区域，避免整页与 scroll-view 双重滚动 */
.content {
  flex: 1;
  height: 0;
  padding-bottom: 0;
}

/* Navigation Bar */
.nav-bar {
  display: flex;
  align-items: center;
  justify-content: space-between;
  flex-shrink: 0;
  height: 88rpx;
  padding: 0 24rpx;
  padding-top: env(safe-area-inset-top);
  background: $surface;
  border-bottom: 1rpx solid $border-color;
  position: relative;
  z-index: 50;
}

.nav-back {
  width: 72rpx;
  height: 72rpx;
  display: flex;
  align-items: center;
  justify-content: center;
}

/* 与订单列表 /pages-sub/orders/index 的返回箭头保持一致的尺寸 */
.nav-back-arrow {
  width: 20rpx;
  height: 20rpx;
  border-left: 4rpx solid $text-primary;
  border-bottom: 4rpx solid $text-primary;
  transform: rotate(45deg);
}

.nav-title {
  font-size: 32rpx;
  font-weight: 600;
  color: $text-primary;
}

.nav-placeholder {
  width: 64rpx;
}

/* Loading */
.loading-wrap {
  display: flex;
  align-items: center;
  justify-content: center;
  height: 400rpx;
}

.loading-text {
  font-size: 28rpx;
  color: $text-muted;
}

/* Cards */
.card {
  background: $surface;
  border-radius: 34rpx;
  padding: 32rpx;
  margin: 24rpx 28rpx;
  box-shadow: $shadow-card;
  border: 1rpx solid $border-soft;
  animation: fadeInUp 0.3s ease both;
}

.course-card { animation-delay: 0s; }
.type-card { animation-delay: 0.05s; }
.lesson-card { animation-delay: 0.1s; }
.schedule-card { animation-delay: 0.12s; }
.benefit-card { animation-delay: 0.15s; }
.payment-card { animation-delay: 0.18s; }
.price-card { animation-delay: 0.2s; }

/* Section header */
.section-header {
  display: flex;
  align-items: center;
  gap: 12rpx;
  margin-bottom: 20rpx;
}

.section-bar {
  width: 8rpx;
  height: 28rpx;
  background: $primary;
  border-radius: 4rpx;
}

.section-title {
  font-size: 28rpx;
  font-weight: 700;
  color: $text-primary;
}

/* Course Info */
.course-row {
  display: flex;
  align-items: center;
  gap: 20rpx;
}

.course-cover {
  width: 112rpx;
  height: 112rpx;
  border-radius: 20rpx;
  flex-shrink: 0;
}

.course-cover-placeholder {
  background: $primary-light;
}

.course-info {
  flex: 1;
  min-width: 0;
  display: flex;
  flex-direction: column;
  gap: 8rpx;
}

.course-name {
  font-size: 28rpx;
  font-weight: 700;
  color: $text-primary;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.teacher-row {
  display: flex;
  align-items: center;
  gap: 10rpx;
}

.teacher-avatar {
  width: 32rpx;
  height: 32rpx;
  border-radius: 50%;
  flex-shrink: 0;
}

.teacher-avatar-placeholder {
  background: $primary-light;
}

.teacher-name {
  font-size: 24rpx;
  color: $text-secondary;
}

.course-price-wrap {
  flex-shrink: 0;
  text-align: right;
}

.course-price {
  font-size: 28rpx;
  font-weight: 700;
  color: $primary;
}

.course-price-unit {
  font-size: 20rpx;
  color: $text-muted;
}

/* Booking Type */
.type-grid {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 16rpx;
}

.type-grid--three {
  grid-template-columns: repeat(3, 1fr);
  gap: 12rpx;
}

.type-grid--one {
  grid-template-columns: 1fr;
}

.type-grid--three .type-item {
  padding: 16rpx;
  border-radius: 20rpx;
}

.type-grid--three .type-item-name {
  font-size: 22rpx;
}

.type-grid--three .type-item-desc {
  font-size: 18rpx;
  margin-bottom: 8rpx;
}

.type-grid--three .type-item-price {
  font-size: 24rpx;
}

.type-item {
  border: 3rpx solid $border-color;
  border-radius: 24rpx;
  padding: 24rpx;
  transition: all 0.2s;
}

.type-item.active {
  border-color: $primary;
  background: $primary-soft;
}

.type-item-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin-bottom: 8rpx;
}

.type-item-name {
  font-size: 26rpx;
  font-weight: 600;
  color: $text-primary;
}

.type-radio {
  width: 32rpx;
  height: 32rpx;
  border-radius: 50%;
  border: 3rpx solid $border-color;
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
}

.type-radio.active {
  border-color: $primary;
}

.type-radio-dot {
  width: 16rpx;
  height: 16rpx;
  border-radius: 50%;
  background: $primary;
}

.type-item-desc {
  font-size: 20rpx;
  color: $text-muted;
  margin-bottom: 12rpx;
}

.type-item-price-row {
  display: flex;
  align-items: baseline;
}

.type-item-price {
  font-size: 28rpx;
  font-weight: 700;
  color: $primary;
}

.type-item-unit {
  font-size: 18rpx;
  color: $text-muted;
  font-weight: 400;
}

/* Lesson Selection */
.lesson-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin-bottom: 16rpx;
}

.lesson-header .section-header {
  margin-bottom: 0;
}

.lesson-count {
  font-size: 24rpx;
  color: $text-muted;
}

.lesson-count-num {
  color: $primary;
  font-weight: 600;
}

.lesson-item {
  display: flex;
  align-items: center;
  gap: 20rpx;
  padding: 24rpx 16rpx;
  border-bottom: 1rpx solid rgba(0, 0, 0, 0.04);
  border-radius: 16rpx;
  transition: all 0.2s;
}

.lesson-item:last-of-type {
  border-bottom: none;
}

.lesson-item.selected {
  background: $primary-light;
}

.lesson-item.disabled {
  opacity: 0.45;
  pointer-events: none;
}

.lesson-item.disabled .lesson-checkbox {
  border-color: $border-color;
  background: $surface-muted;
}

.lesson-checkbox {
  width: 36rpx;
  height: 36rpx;
  border-radius: 8rpx;
  border: 3rpx solid $border-color;
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
  transition: all 0.2s;
}

.lesson-item.selected .lesson-checkbox {
  background: $primary;
  border-color: $primary;
}

.lesson-check-icon {
  font-size: 20rpx;
  color: #fff;
  font-weight: 700;
}

.lesson-icon-wrap {
  width: 64rpx;
  height: 64rpx;
  border-radius: 16rpx;
  background: $success-light;
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
}

.lesson-play-icon {
  font-size: 20rpx;
  color: $success;
}

.lesson-info {
  flex: 1;
  min-width: 0;
}

.lesson-title {
  font-size: 26rpx;
  color: $text-primary;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.lesson-title-row {
  display: flex;
  align-items: center;
  gap: 10rpx;
}

.lesson-free-tag {
  font-size: 18rpx;
  font-weight: 600;
  color: #fff;
  background: linear-gradient(135deg, #43A047, #66BB6A);
  padding: 2rpx 12rpx;
  border-radius: 8rpx;
  flex-shrink: 0;
  line-height: 1.4;
}

.lesson-status-expired {
  color: $text-muted !important;
}

.lesson-meta {
  display: flex;
  align-items: center;
  gap: 12rpx;
  margin-top: 6rpx;
}

.lesson-duration {
  font-size: 20rpx;
  color: $text-muted;
}

.lesson-status {
  font-size: 20rpx;
  color: $success;
}

.lesson-price {
  font-size: 26rpx;
  font-weight: 500;
  color: $text-primary;
  flex-shrink: 0;
}

.lesson-price-free {
  color: $success;
  font-weight: 700;
}

/* Full package promo */
.full-package-bar {
  margin-top: 20rpx;
  background: linear-gradient(to right, rgba(79, 110, 247, 0.05), rgba(108, 92, 231, 0.05));
  border-radius: 20rpx;
  padding: 24rpx;
  display: flex;
  align-items: center;
  justify-content: space-between;
}

.full-package-left {
  display: flex;
  align-items: center;
  gap: 16rpx;
}

.full-package-icon-wrap {
  width: 48rpx;
  height: 48rpx;
  border-radius: 14rpx;
  background: $primary;
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
}

.full-package-icon-text {
  font-size: 24rpx;
  font-weight: 700;
  color: #fff;
}

.full-package-text {
  display: flex;
  flex-direction: column;
  gap: 4rpx;
}

.full-package-title {
  font-size: 24rpx;
  font-weight: 600;
  color: $text-primary;
}

.full-package-save {
  font-size: 20rpx;
  color: $text-muted;
}

.full-package-link {
  font-size: 24rpx;
  color: $primary;
  font-weight: 600;
}

.full-package-bar-disabled {
  opacity: 0.5;
  pointer-events: none;
}

.full-package-warn {
  color: #E64A19 !important;
  font-weight: 600;
}

/* Lessons expand toggle */
.lessons-expand-btn {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 8rpx;
  padding: 20rpx 0 4rpx;
}

.lessons-expand-text {
  font-size: 24rpx;
  color: $primary;
  font-weight: 500;
}

.lessons-expand-arrow {
  font-size: 24rpx;
  color: $primary;
  font-weight: 700;
  transform: rotate(90deg);
}

/* Schedule */
.schedule-fixed-box {
  background: $primary-soft;
  border-radius: 20rpx;
  padding: 24rpx;
  display: flex;
  align-items: flex-start;
  gap: 20rpx;
}

.schedule-icon-wrap {
  width: 72rpx;
  height: 72rpx;
  border-radius: 16rpx;
  background: $primary-light;
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
}

.schedule-cal-icon {
  font-size: 32rpx;
}

.schedule-info {
  flex: 1;
  min-width: 0;
  display: flex;
  flex-direction: column;
  gap: 6rpx;
}

.schedule-start-text {
  font-size: 24rpx;
  color: $text-secondary;
}

.schedule-start-date-big {
  font-size: 26rpx;
  font-weight: 600;
  color: $primary;
  margin-bottom: 4rpx;
}

.schedule-time-text {
  font-size: 26rpx;
  font-weight: 600;
  color: $text-primary;
  word-wrap: break-word;
  overflow-wrap: break-word;
  white-space: normal;
  line-height: 1.5;
}

.schedule-desc {
  font-size: 22rpx;
  color: $text-muted;
}

/* Custom schedule time picker */
.schedule-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin-bottom: 20rpx;
}

.schedule-header .section-header {
  margin-bottom: 0;
}

.cs-entry {
  display: flex;
  align-items: center;
  gap: 8rpx;
}

.cs-entry:active {
  opacity: 0.7;
}

.cs-icon-wrap {
  width: 40rpx;
  height: 40rpx;
  border-radius: 10rpx;
  background: $primary-soft;
  display: flex;
  align-items: center;
  justify-content: center;
}

.cs-icon {
  font-size: 26rpx;
  color: $primary;
}

.cs-text {
  font-size: 24rpx;
  color: $primary;
}

.weekday-scroll {
  margin-bottom: 16rpx;
}

.weekday-list {
  display: flex;
  gap: 12rpx;
  padding: 4rpx 0;
}

.weekday-item {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  width: 104rpx;
  height: 120rpx;
  border-radius: 22rpx;
  background: $surface;
  box-shadow: $shadow-sm;
  border: 1rpx solid $border-soft;
  flex-shrink: 0;
  transition: all 0.2s;
}

.weekday-item.active {
  background: $gradient-primary;
  box-shadow: $shadow-float;
  border-color: transparent;
}

.weekday-name {
  font-size: 20rpx;
  color: $text-secondary;
}

.weekday-item.active .weekday-name {
  color: rgba(255, 255, 255, 0.8);
}

.weekday-date {
  font-size: 24rpx;
  font-weight: 600;
  color: $text-primary;
  margin-top: 4rpx;
}

.weekday-item.active .weekday-date {
  color: #fff;
}

.weekday-item.disabled {
  opacity: 0.35;
  pointer-events: none;
  background: $surface-muted;
  border-color: $border-soft;
}

.weekday-item.disabled .weekday-name,
.weekday-item.disabled .weekday-date {
  color: $text-muted;
}

/* Time slots grid */
.time-grid {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 12rpx;
}

.time-slot {
  min-width: 0;
  display: flex;
  align-items: center;
  justify-content: center;
  height: 72rpx;
  padding: 0 8rpx;
  border-radius: 18rpx;
  border: 2rpx solid $border-soft;
  background: $surface;
  transition: all 0.2s;
}

.time-slot.selected {
  background: $gradient-primary;
  border-color: $primary;
  box-shadow: 0 8rpx 18rpx rgba(79, 110, 247, 0.18);
}

.time-slot-range {
  display: flex;
  align-items: center;
  justify-content: center;
  min-width: 0;
}

.time-slot-start,
.time-slot-end,
.time-slot-sep {
  font-size: 23rpx;
  line-height: 1;
  color: $text-secondary;
}

.time-slot-sep {
  margin: 0 2rpx;
}

.time-slot.selected .time-slot-start,
.time-slot.selected .time-slot-end,
.time-slot.selected .time-slot-sep {
  color: #fff;
}

/* Coupon + Points */
.benefit-card {
  padding: 0;
  overflow: hidden;
}

.coupon-row-left {
  display: flex;
  align-items: center;
  gap: 16rpx;
  flex: 1;
  min-width: 0;
}

.coupon-row-right {
  display: flex;
  align-items: center;
  gap: 12rpx;
}

.coupon-row-title {
  font-size: 28rpx;
  color: $text-primary;
}

.coupon-row-muted {
  font-size: 24rpx;
  color: $text-muted;
}

.coupon-row-discount {
  font-size: 24rpx;
  font-weight: 600;
  color: #E64A19;
}

.chevron {
  font-size: 38rpx;
  line-height: 1;
  color: $text-muted;
}

.small-icon-wrap {
  width: 64rpx;
  height: 64rpx;
  border-radius: 16rpx;
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
}

.coupon-icon {
  background: rgba(255, 107, 107, 0.12);
}

.points-icon {
  background: rgba(250, 173, 20, 0.14);
}

.coin-icon {
  width: 34rpx;
  height: 34rpx;
  border-radius: 50%;
  background: #FAAD14;
  position: relative;
}

.coin-icon::after {
  content: '';
  position: absolute;
  top: 8rpx;
  left: 8rpx;
  right: 8rpx;
  bottom: 8rpx;
  border-radius: 50%;
  border: 3rpx solid rgba(255, 255, 255, 0.9);
}

.ticket-icon {
  width: 34rpx;
  height: 24rpx;
  border-radius: 6rpx;
  background: $danger;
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
  left: -4rpx;
}

.ticket-icon::after {
  right: -4rpx;
}

/* Payment */
.payment-card {
  padding: 0;
  overflow: hidden;
}

.payment-title {
  padding: 30rpx 32rpx 14rpx;
  font-size: 28rpx;
  font-weight: 700;
  color: $text-primary;
}

.payment-option {
  min-height: 104rpx;
  padding: 24rpx 32rpx;
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 24rpx;
  transition: background 0.2s;
}

.payment-option:active {
  background: $surface-soft;
}

.payment-option-left {
  display: flex;
  align-items: center;
  gap: 16rpx;
  flex: 1;
}

.payment-option-right {
  display: flex;
  align-items: center;
  gap: 12rpx;
}

.payment-copy {
  min-width: 0;
}

.payment-name-row {
  display: flex;
  align-items: center;
  gap: 12rpx;
}

.payment-name {
  font-size: 28rpx;
  color: $text-primary;
}

.payment-balance {
  font-size: 24rpx;
  color: $text-muted;
}

.balance-warning {
  font-size: 24rpx;
  font-weight: 600;
  color: #E64A19;
}

.payment-divider {
  height: 1rpx;
  margin: 0 32rpx;
  background: $border-color;
}

.payment-radio {
  width: 36rpx;
  height: 36rpx;
  border-radius: 50%;
  border: 3rpx solid $border-color;
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
}

.payment-radio.active {
  border-color: $primary;
}

.payment-radio-dot {
  width: 18rpx;
  height: 18rpx;
  border-radius: 50%;
  background: $primary;
}

.balance-icon {
  background: $primary-light;
}

.wallet-shape-icon {
  width: 34rpx;
  height: 28rpx;
  border-radius: 8rpx;
  border: 4rpx solid $primary;
  position: relative;
}

.wallet-shape-icon::after {
  content: '';
  position: absolute;
  right: -4rpx;
  top: 7rpx;
  width: 12rpx;
  height: 10rpx;
  border-radius: 6rpx 0 0 6rpx;
  background: $primary;
}

.wechat-icon {
  background: rgba(34, 197, 94, 0.12);
}

.wechat-mark {
  font-size: 24rpx;
  font-weight: 700;
  color: $success;
}

/* Price Summary */
.price-row {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 24rpx;
  margin-bottom: 14rpx;
}

.price-row:last-child {
  margin-bottom: 0;
}

.price-label {
  font-size: 28rpx;
  color: $text-secondary;
}

.price-value {
  font-size: 28rpx;
  color: $text-primary;
}

.price-value.discount {
  color: #E64A19;
}

.price-divider {
  border-top: 2rpx dashed $border-color;
  margin: 16rpx 0;
}

.price-total-section {
  display: flex;
  align-items: center;
  justify-content: space-between;
}

.total-value-wrap {
  display: flex;
  align-items: baseline;
}

.total-row {
  margin-top: 0;
}

.total-label {
  font-size: 28rpx;
  font-weight: 600;
  color: $text-primary;
}

.total-value {
  font-size: 44rpx;
  font-weight: 700;
  color: $primary;
  letter-spacing: -0.5rpx;
}

.total-symbol {
  font-size: 24rpx;
  font-weight: 600;
  margin-right: 2rpx;
}

/* Fixed bottom bar */
.bottom-space {
  height: calc(224rpx + env(safe-area-inset-bottom));
}

.bottom-bar {
  position: fixed;
  bottom: 0;
  left: 0;
  right: 0;
  background: $surface;
  padding: 20rpx 28rpx;
  padding-bottom: calc(20rpx + env(safe-area-inset-bottom));
  box-shadow: $shadow-bottom;
  z-index: 100;
}

.bottom-info {
  display: flex;
  flex-direction: column;
  gap: 6rpx;
  margin-bottom: 16rpx;
  min-width: 0;
}

.bottom-seat-info {
  display: flex;
  align-items: baseline;
}

.bottom-lesson-count {
  font-size: 28rpx;
  font-weight: 600;
  color: $text-primary;
}

.bottom-lesson-titles {
  font-size: 24rpx;
  color: $text-secondary;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

.bottom-sep {
  font-size: 24rpx;
  color: $text-muted;
}

.bottom-zone {
  font-size: 24rpx;
  color: $primary;
}

.bottom-price-row {
  display: flex;
  align-items: center;
  justify-content: space-between;
}

.bottom-price {
  font-size: 40rpx;
  font-weight: 700;
  color: $primary;
}

.bottom-price-symbol {
  font-size: 26rpx;
}

.btn-pay {
  height: 88rpx;
  padding: 0 64rpx;
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 12rpx;
  border-radius: 44rpx;
  background: $gradient-primary;
  box-shadow: $shadow-float;
  transition: all 0.2s;
}

.btn-pay.disabled {
  opacity: 0.6;
}

.btn-pay:active {
  background: $primary-dark;
}

.btn-pay-text {
  font-size: 30rpx;
  font-weight: 600;
  color: #fff;
}

.spinner {
  width: 32rpx;
  height: 32rpx;
  border: 4rpx solid rgba(255, 255, 255, 0.3);
  border-top-color: #fff;
  border-radius: 50%;
  animation: spin 0.6s linear infinite;
}

@keyframes spin {
  to { transform: rotate(360deg); }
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

/* Success Modal */
.modal-overlay {
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background: rgba(0, 0, 0, 0.5);
  z-index: 200;
  display: flex;
  align-items: flex-end;
}

.modal-sheet {
  width: 100%;
  background: $surface;
  border-radius: 48rpx 48rpx 0 0;
  padding: 32rpx 48rpx;
  padding-bottom: calc(48rpx + env(safe-area-inset-bottom));
  display: flex;
  flex-direction: column;
  align-items: center;
}

.drag-handle {
  width: 80rpx;
  height: 8rpx;
  border-radius: 4rpx;
  background: $border-color;
  margin-bottom: 48rpx;
}

.success-icon-wrap {
  margin-bottom: 24rpx;
}

.success-circle {
  width: 96rpx;
  height: 96rpx;
  border-radius: 50%;
  background: $success;
  display: flex;
  align-items: center;
  justify-content: center;
}

.success-check {
  font-size: 48rpx;
  color: #fff;
  font-weight: 700;
}

.success-title {
  font-size: 36rpx;
  font-weight: 700;
  color: $text-primary;
  margin-bottom: 8rpx;
}

.success-order-id {
  font-size: 24rpx;
  color: $text-muted;
  margin-bottom: 32rpx;
}

.summary-card {
  width: 100%;
  background: $surface-soft;
  border: 1rpx solid $border-soft;
  border-radius: 32rpx;
  padding: 28rpx 32rpx;
  margin-bottom: 40rpx;
}

.summary-row {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 12rpx 0;
}

.summary-label {
  font-size: 26rpx;
  color: $text-muted;
}

.summary-value {
  font-size: 26rpx;
  color: $text-primary;
  text-align: right;
}

.summary-price {
  font-weight: 600;
  color: $primary;
}

.btn-done {
  width: 100%;
  height: 96rpx;
  display: flex;
  align-items: center;
  justify-content: center;
  border-radius: 48rpx;
  background: $gradient-primary;
  box-shadow: $shadow-float;
}

.btn-done:active {
  background: $primary-dark;
}

.btn-done-text {
  font-size: 32rpx;
  font-weight: 600;
  color: #fff;
}

/* Coupon Sheet */
.sheet-overlay {
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  z-index: 210;
  background: rgba(0, 0, 0, 0.45);
  display: flex;
  align-items: flex-end;
}

.coupon-sheet {
  width: 100%;
  max-height: 76vh;
  background: $surface;
  border-radius: 48rpx 48rpx 0 0;
  padding: 24rpx 32rpx;
  padding-bottom: calc(32rpx + env(safe-area-inset-bottom));
}

.coupon-sheet .drag-handle {
  margin: 0 auto 28rpx;
}

.sheet-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin-bottom: 24rpx;
}

.sheet-title {
  font-size: 32rpx;
  font-weight: 700;
  color: $text-primary;
}

.sheet-close {
  width: 56rpx;
  height: 56rpx;
  border-radius: 28rpx;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 38rpx;
  line-height: 1;
  color: $text-muted;
  background: $surface-muted;
}

.sheet-coupon-option {
  min-height: 96rpx;
  padding: 20rpx;
  border: 2rpx solid $border-soft;
  border-radius: 20rpx;
  background: $surface-soft;
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 20rpx;
  transition: all 0.2s;
  margin-bottom: 16rpx;
}

.sheet-coupon-option.active {
  border-color: $primary;
  background: $primary-soft;
}

.sheet-coupon-option.disabled {
  background: $surface-muted;
  opacity: 0.6;
}

.sheet-coupon-option.disabled .coupon-discount {
  color: $text-muted;
}

.sheet-coupon-reason {
  font-size: 23rpx;
  color: #E64A19;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.sheet-coupon-main {
  min-width: 0;
  flex: 1;
  display: flex;
  flex-direction: column;
  gap: 8rpx;
}

.coupon-name-row {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 16rpx;
}

.sheet-coupon-name {
  font-size: 28rpx;
  font-weight: 600;
  color: $text-primary;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.coupon-discount {
  flex-shrink: 0;
  font-size: 28rpx;
  font-weight: 700;
  color: #E64A19;
}

.sheet-coupon-desc {
  font-size: 23rpx;
  color: $text-secondary;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.coupon-radio {
  width: 36rpx;
  height: 36rpx;
  border-radius: 50%;
  border: 3rpx solid $border-color;
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
}

.sheet-coupon-option.active .coupon-radio {
  border-color: $primary;
}

.coupon-radio-dot {
  width: 18rpx;
  height: 18rpx;
  border-radius: 50%;
  background: $primary;
}

.sheet-coupon-list {
  max-height: 52vh;
}

.coupon-empty {
  min-height: 160rpx;
  display: flex;
  align-items: center;
  justify-content: center;
}

.coupon-empty-text {
  font-size: 26rpx;
  color: $text-muted;
}

/* No time slots tip */
.no-time-slots-tip {
  display: flex;
  align-items: center;
  justify-content: center;
  padding: 40rpx 24rpx;
  background: $surface-soft;
  border-radius: 16rpx;
  border: 2rpx dashed $border-soft;
}

.no-time-slots-text {
  font-size: 26rpx;
  color: $text-muted;
}
</style>
