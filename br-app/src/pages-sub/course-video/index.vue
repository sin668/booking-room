<template>
  <view class="page" :class="themeClass">
    <view v-if="pageLoading && !items.length" class="state">
      <text class="state-text">加载中...</text>
    </view>

    <view v-else-if="!items.length" class="state">
      <text class="state-text">暂无课程视频</text>
    </view>

    <view v-else class="list">
      <view
        v-for="item in items"
        :key="item.booking_id"
        class="course-item"
        @tap="openVideo(item)"
      >
        <image
          v-if="item.cover_image"
          class="course-cover"
          :src="item.cover_image"
          mode="aspectFill"
        />
        <view v-else class="course-cover course-cover-placeholder">
          <text class="course-cover-text">视频</text>
        </view>
        <view class="course-info">
          <text class="course-name">{{ item.course_name || '课程视频' }}</text>
          <text class="course-meta">{{ item.lesson_count }} 个课时视频</text>
        </view>
        <view class="arrow" />
      </view>

      <view class="load-more">
        <text v-if="loadingMore" class="load-more-text">加载中...</text>
        <text v-else-if="!hasMore" class="load-more-text">没有更多了</text>
      </view>
    </view>
  </view>
</template>

<script setup>
import { ref } from 'vue'
import { onLoad, onReachBottom } from '@dcloudio/uni-app'
import { getPurchasedVideoCourses } from '@/api/courseBooking'
import { ensureLogin } from '@/utils/auth'

const PAGE_SIZE = 10

const items = ref([])
const page = ref(1)
const total = ref(0)
const pageLoading = ref(true)
const loadingMore = ref(false)
const hasMore = ref(true)

async function loadItems(reset = false) {
  if (reset) {
    page.value = 1
    total.value = 0
    hasMore.value = true
  }
  if (!hasMore.value) return

  if (reset) {
    pageLoading.value = true
  } else {
    loadingMore.value = true
  }

  try {
    const res = await getPurchasedVideoCourses({ page: page.value, page_size: PAGE_SIZE })
    const list = Array.isArray(res?.items) ? res.items : []
    items.value = reset ? list : items.value.concat(list)
    total.value = res?.total || 0
    hasMore.value = items.value.length < total.value && list.length === PAGE_SIZE
  } catch (err) {
    if (reset) items.value = []
    uni.showToast({ title: err?.message || err?.detail || '加载失败', icon: 'none' })
  } finally {
    pageLoading.value = false
    loadingMore.value = false
  }
}

function openVideo(item) {
  if (!item?.booking_id) return
  uni.navigateTo({
    url: `/pages/training/course-video?booking_id=${item.booking_id}`,
  })
}

onLoad(() => {
  if (!ensureLogin()) {
    pageLoading.value = false
    return
  }
  loadItems(true)
})

onReachBottom(() => {
  if (!hasMore.value || pageLoading.value || loadingMore.value) return
  page.value += 1
  loadItems()
})
</script>

<style lang="scss" scoped>
.page {
  min-height: 100vh;
  background: $bg-color;
  padding: 24rpx;
  box-sizing: border-box;
}

.state {
  padding: 160rpx 0;
  display: flex;
  justify-content: center;
}

.state-text {
  font-size: 26rpx;
  color: $text-muted;
}

.list {
  display: flex;
  flex-direction: column;
  gap: 20rpx;
}

.course-item {
  display: flex;
  align-items: center;
  gap: 20rpx;
  padding: 24rpx;
  background: $surface;
  border-radius: $radius-lg;
  box-shadow: $shadow-card;
}

.course-cover {
  width: 160rpx;
  height: 112rpx;
  border-radius: 12rpx;
  flex-shrink: 0;
  background: $surface-soft;
}

.course-cover-placeholder {
  display: flex;
  align-items: center;
  justify-content: center;
}

.course-cover-text {
  font-size: 22rpx;
  color: $text-muted;
}

.course-info {
  flex: 1;
  min-width: 0;
  display: flex;
  flex-direction: column;
  gap: 10rpx;
}

.course-name {
  font-size: 30rpx;
  font-weight: 600;
  color: $text-primary;
}

.course-meta {
  font-size: 24rpx;
  color: $text-muted;
}

.arrow {
  width: 16rpx;
  height: 16rpx;
  border-top: 3rpx solid $text-muted;
  border-right: 3rpx solid $text-muted;
  transform: rotate(45deg);
  flex-shrink: 0;
}

.load-more {
  padding: 24rpx 0;
  display: flex;
  justify-content: center;
}

.load-more-text {
  font-size: 24rpx;
  color: $text-muted;
}
</style>
