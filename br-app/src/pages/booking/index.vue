<template>
  <view class="page" :class="themeClass">
    <!-- Status bar spacer -->
    <view :style="{ height: statusBarHeight + 'px', background: 'var(--surface)' }" />
    
    <!-- 自定义导航栏 -->
    <view class="nav-bar">
      <text class="nav-title">培训课程</text>
    </view>

    <view class="search-section">
      <!-- 
      <view class="hero-topline">
        <view>
          <text class="hero-kicker">预约自习</text>
          <text class="hero-title">选择自习室</text>
        </view>
        <view class="hero-city" @tap="onTapCity">
          <view class="icon icon-location hero-city-icon" />
          <text class="hero-city-text">{{ currentCityName }}</text>
        </view>
      </view>
      -->

      <view class="search-bar">
        <view class="city-pill" @tap="onTapCity">
          <view class="icon icon-location city-pill-icon" />
          <text class="city-pill-text">{{ currentCityName }}</text>
          <view class="icon icon-arrow-down city-pill-arrow" />
        </view>
        <view class="search-divider" />
        <view class="search-bar-inner">
          <view class="icon icon-search search-icon" />
          <input
            class="search-input"
            v-model="searchKeyword"
            placeholder="搜索自习室、地址"
            placeholder-class="search-placeholder"
            confirm-type="search"
            @input="onSearchInput"
            @confirm="onSearchInput"
          />
          <view v-if="searchKeyword" class="search-clear" @tap="clearSearch">
            <text class="clear-text">×</text>
          </view>
        </view>
      </view>

      <scroll-view class="filter-scroll" scroll-x :show-scrollbar="false">
        <view class="filter-row">
          <view
            v-for="filter in filters"
            :key="filter.value"
            :class="['filter-pill', { active: selectedFilter === filter.value }]"
            @tap="onSelectFilter(filter)"
          >
            <text class="filter-pill-text">{{ filter.label }}</text>
          </view>
        </view>
      </scroll-view>
    </view>

    <scroll-view
      class="content"
      scroll-y
      refresher-enabled
      :refresher-triggered="refreshing"
      @refresherrefresh="onPullDownRefresh"
      @scrolltolower="onReachBottom"
    >
      <view class="list-header">
        <view>
          <text class="section-title">全部自习室</text>
          <text class="section-subtitle">{{ roomTotalText }}</text>
        </view>
        <view class="sort-pill" @tap="onTapSort">
          <text class="sort-text">{{ currentSortLabel }}</text>
          <view class="icon icon-arrow-down sort-icon" />
        </view>
      </view>

      <view v-if="roomsLoading && rooms.length === 0" class="room-skeleton">
        <view v-for="i in 4" :key="i" class="room-card-skeleton">
          <view class="skeleton-image" />
          <view class="skeleton-info">
            <view class="skeleton-line long" />
            <view class="skeleton-line short" />
            <view class="skeleton-line medium" />
          </view>
        </view>
      </view>

      <view v-else-if="rooms.length === 0" class="empty-state">
        <view class="icon icon-book empty-icon" />
        <text class="empty-title">暂无可预约自习室</text>
        <text class="empty-text">下拉刷新试试</text>
      </view>

      <view v-else class="room-list">
        <view
          v-for="(room, index) in displayedRooms"
          :key="room.id"
          class="room-card"
          @tap="onTapRoom(room)"
        >
          <view class="room-cover-wrap">
            <image class="room-cover" :src="roomCover(room, index)" mode="aspectFill" />
            <view :class="['cover-status', room.status === 'open' ? 'open' : 'closed']">
              <text class="cover-status-text">{{ room.status === 'open' ? '可预约' : '休息中' }}</text>
            </view>
            <view class="cover-chip">
              <text class="cover-chip-text">实景</text>
            </view>
          </view>
          <view class="room-info">
            <view>
              <view class="room-title-row">
                <text class="room-name">{{ room.name }}</text>
                <text :class="['room-status', room.status === 'open' ? 'status-open' : 'status-closed']">
                  {{ room.status === 'open' ? '营业中' : '休息中' }}
                </text>
              </view>
              <view class="room-location-row">
                <view class="icon icon-location room-location-icon" />
                <text class="room-address">{{ room.address || '地址待完善' }}</text>
              </view>
            </view>

            <view class="room-detail-grid">
              <view class="room-detail-item">
                <text class="detail-value">{{ roomDistance(room, index) }}</text>
                <text class="detail-label">距离</text>
              </view>
              <view class="room-detail-item">
                <view class="detail-value detail-rating">
                  <view class="icon icon-star detail-star" />
                  <text>{{ roomRating(room) }}</text>
                </view>
                <text class="detail-label">评分</text>
              </view>
              <view class="room-detail-item">
                <text class="detail-value">{{ roomSeatHint(room, index) }}</text>
                <text class="detail-label">座位</text>
              </view>
            </view>

            <view class="room-meta">
              <view class="room-tags">
                <text
                  v-for="(tag, tagIndex) in roomTags(room)"
                  :key="tag"
                  :class="['room-tag', tagTone(tagIndex)]"
                >{{ tag }}</text>
              </view>
              <text class="room-price">
                <text class="room-price-symbol">¥</text>{{ room.min_price || 0 }}
                <text class="room-price-unit">起</text>
              </text>
            </view>
          </view>
        </view>
      </view>

      <view v-if="rooms.length > 0" class="load-more">
        <text class="load-more-text">{{ loadMoreText }}</text>
      </view>

      <view style="height: 120rpx;" />
    </scroll-view>
  </view>
</template>

<script>
import { getRooms } from '@/api/rooms'
import { useCityStore } from '@/store/modules/city'
import { haversineDistance, formatDistance } from '@/utils/distance'

const REAL_ROOM_COVERS = [
  'https://images.unsplash.com/photo-1497366216548-37526070297c?w=720&h=520&fit=crop&q=85',
  'https://images.unsplash.com/photo-1524758631624-e2822e304c36?w=720&h=520&fit=crop&q=85',
  'https://images.unsplash.com/photo-1527192491265-7e15c55b1ed2?w=720&h=520&fit=crop&q=85',
  'https://images.unsplash.com/photo-1519389950473-47ba0277781c?w=720&h=520&fit=crop&q=85',
  'https://images.unsplash.com/photo-1504384308090-c894fdcc538d?w=720&h=520&fit=crop&q=85',
]

const FILTERS = [
  { label: '附近优先', value: 'nearby' },
  { label: '空座优先', value: 'available' },
  { label: '价格友好', value: 'price' },
]

const TAG_TONES = ['tag-blue', 'tag-green', 'tag-orange']

export default {
  data() {
    return {
      refreshing: false,
      rooms: [],
      roomsLoading: false,
      roomPage: 1,
      roomPageSize: 10,
      roomTotal: 0,
      lastCityId: null,
      selectedFilter: FILTERS[0].value,
      filters: FILTERS,
      searchKeyword: '',
      searchTimer: null,
      userLocation: null,
      locationRequested: false,
    }
  },

  computed: {
    cityStore() {
      return useCityStore()
    },

    currentCity() {
      return this.cityStore.currentCity
    },

    currentCityName() {
      return this.cityStore.currentCityName
    },

    currentCityId() {
      return this.currentCity?.id || null
    },

    hasMoreRooms() {
      return this.rooms.length < this.roomTotal
    },

    roomTotalText() {
      if (this.roomsLoading && this.rooms.length === 0) return '正在加载附近门店'
      if (this.roomTotal > 0) return `共 ${this.roomTotal} 家可预约`
      return '选择门店后查看详情与座位'
    },

    loadMoreText() {
      if (this.roomsLoading) return '加载更多...'
      return this.hasMoreRooms ? '上拉加载更多' : '没有更多了'
    },

    currentSortLabel() {
      const current = this.filters.find(filter => filter.value === this.selectedFilter)
      return current ? current.label : '附近优先'
    },

    displayedRooms() {
      const rooms = [...this.rooms]
      if (this.selectedFilter === 'price') {
        return rooms.sort(
          (a, b) =>
            Number(a.min_price || 0) - Number(b.min_price || 0) ||
            this.distanceCompare(a, b)
        )
      }
      if (this.selectedFilter === 'available') {
        return rooms.sort(
          (a, b) =>
            this.seatSortValue(b) - this.seatSortValue(a) ||
            this.distanceCompare(a, b)
        )
      }
      return rooms.sort(
        (a, b) =>
          this.distanceCompare(a, b) ||
          this.seatSortValue(b) - this.seatSortValue(a)
      )
    },
  },

  onShow() {
    this.ensureUserLocation()
    const cityChanged = this.lastCityId !== this.currentCityId
    if (this.rooms.length === 0 || cityChanged) {
      this.loadRooms(true)
    }
  },

  methods: {
    ensureUserLocation() {
      if (this.locationRequested) return
      this.locationRequested = true
      uni.getLocation({
        type: 'gcj02',
        success: (location) => {
          this.userLocation = {
            latitude: location.latitude,
            longitude: location.longitude,
          }
        },
        fail: () => {
          this.userLocation = null
        },
      })
    },

    distanceMeters(room) {
      if (!this.userLocation || !room) return null
      const latitude = Number(room.latitude)
      const longitude = Number(room.longitude)
      if (
        !Number.isFinite(latitude) ||
        !Number.isFinite(longitude) ||
        latitude === 0 ||
        longitude === 0
      ) {
        return null
      }
      return haversineDistance(
        this.userLocation.latitude,
        this.userLocation.longitude,
        latitude,
        longitude
      )
    },

    nearbySortValue(room) {
      const meters = this.distanceMeters(room)
      return meters === null ? Number.MAX_SAFE_INTEGER : meters
    },

    distanceCompare(a, b) {
      return this.nearbySortValue(a) - this.nearbySortValue(b)
    },
    roomCover(room, index = 0) {
      if (room.cover_image) return room.cover_image
      const key = Number(room.id || index)
      return REAL_ROOM_COVERS[key % REAL_ROOM_COVERS.length]
    },

    roomDistance(room) {
      return formatDistance(this.distanceMeters(room)).replace(/^距您/, '')
    },

    roomRating(room) {
      const rating = Number(room.rating)
      return Number.isFinite(rating) && rating > 0 ? rating : '5.0'
    },

    roomSeatHint(room) {
      if (room.available_seats !== undefined && room.available_seats !== null) {
        return `${room.available_seats}空座`
      }
      return ''
    },

    seatSortValue(room) {
      if (room.available_seats !== undefined && room.available_seats !== null) {
        return Number(room.available_seats)
      }
      return -1
    },

    roomTags(room) {
      return Array.isArray(room.tags) ? room.tags.slice(0, 4) : []
    },

    tagTone(index) {
      return TAG_TONES[index % TAG_TONES.length]
    },

    async loadRooms(reset = false) {
      if (this.roomsLoading) return
      if (reset) {
        this.roomPage = 1
        this.roomTotal = 0
      }

      this.roomsLoading = true
      try {
        if (!this.cityStore.initialized) {
          await this.cityStore.initCity()
        }
        const params = { page: this.roomPage, page_size: this.roomPageSize }
        if (this.currentCityId) {
          params.city_id = this.currentCityId
        }
        const kw = this.searchKeyword.trim()
        if (kw) {
          params.keyword = kw
        }
        const data = await getRooms(params)
        const items = data.items || []
        this.rooms = reset ? items : [...this.rooms, ...items]
        this.roomTotal = data.total || this.rooms.length
        this.lastCityId = this.currentCityId
      } catch {
        if (reset) {
          this.rooms = []
          this.roomTotal = 0
        }
      } finally {
        this.roomsLoading = false
      }
    },

    onPullDownRefresh() {
      this.refreshing = true
      this.loadRooms(true).finally(() => {
        this.refreshing = false
      })
    },

    onReachBottom() {
      if (!this.hasMoreRooms || this.roomsLoading) return
      this.roomPage += 1
      this.loadRooms()
    },

    onSelectFilter(filter) {
      this.selectedFilter = filter.value
    },

    onTapRoom(room) {
      uni.navigateTo({ url: `/pages/booking/detail?room_id=${room.id}` })
    },

    onTapCity() {
      uni.navigateTo({ url: '/pages-sub/city-select/index' })
    },

    onSearchInput() {
      clearTimeout(this.searchTimer)
      this.searchTimer = setTimeout(() => {
        this.loadRooms(true)
      }, 400)
    },

    clearSearch() {
      this.searchKeyword = ''
      clearTimeout(this.searchTimer)
      this.loadRooms(true)
    },

    onTapSort() {
      uni.showActionSheet({
        itemList: this.filters.map(filter => filter.label),
        success: ({ tapIndex }) => {
          const filter = this.filters[tapIndex]
          if (filter) this.selectedFilter = filter.value
        },
      })
    },
  },
}
</script>

<style lang="scss" scoped>
.page {
  background: linear-gradient(180deg, $surface 0, $bg-warm 260rpx, $bg-color 520rpx);
  min-height: 100vh;
}

/* ── Nav bar ── */
.nav-bar {
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  z-index: 100;
  height: 88rpx;
  background: $surface;
  display: flex;
  align-items: center;
  justify-content: center;
  box-shadow: 0 1rpx 0 rgba(0, 0, 0, 0.03);
}

.nav-title {
  font-size: 34rpx;
  font-weight: 600;
  color: $text-primary;
  letter-spacing: 0.5rpx;
}

.search-section {
  padding: 70rpx 28rpx 28rpx 28rpx;
  background: linear-gradient(180deg, $surface 0%, $surface-soft 100%);
  box-shadow: 0 1rpx 0 rgba(79, 110, 247, 0.06);
}

.city-pill {
  display: flex;
  align-items: center;
  gap: 6rpx;
  padding: 10rpx 16rpx;
  background: $primary-soft;
  border-radius: 999rpx;
  flex-shrink: 0;
}

.city-pill-icon {
  font-size: 24rpx;
  color: $primary;
}

.city-pill-text {
  font-size: 24rpx;
  font-weight: 500;
  color: $primary;
  max-width: 120rpx;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.city-pill-arrow {
  font-size: 18rpx;
  color: $primary;
  opacity: 0.7;
}

.search-bar {
  display: flex;
  align-items: center;
  height: 72rpx;
  margin-top: 26rpx;
}

.search-divider {
  width: 1rpx;
  height: 32rpx;
  background: $border-soft;
  flex-shrink: 0;
  margin: 0 16rpx;
}

.search-bar-inner {
  display: flex;
  align-items: center;
  height: 62rpx;
  width: 43%;
  padding: 0 24rpx;
  border-radius: 36rpx;
  background: $surface;
  border: 1rpx solid $border-soft;
  box-shadow: $shadow-sm;
}

.search-icon {
  font-size: 28rpx;
  color: $text-muted;
  margin-right: 8rpx;
  flex-shrink: 0;
}

.search-input {
  flex: 1;
  font-size: 26rpx;
  color: $text-primary;
  min-width: 0;
}

.search-placeholder {
  color: $text-muted;
}

.search-clear {
  width: 40rpx;
  height: 40rpx;
  display: flex;
  align-items: center;
  justify-content: center;
  border-radius: 50%;
  background: rgba(0, 0, 0, 0.08);
  margin-left: 12rpx;
  flex-shrink: 0;
}

.clear-text {
  font-size: 28rpx;
  color: $text-secondary;
  line-height: 1;
}

.filter-scroll {
  white-space: nowrap;
  margin-top: 20rpx;
}

.filter-row {
  display: inline-flex;
  gap: 14rpx;
}

.filter-pill {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  height: 56rpx;
  padding: 0 22rpx;
  border-radius: 28rpx;
  background: $surface;
  border: 1rpx solid $border-soft;
  box-shadow: $shadow-sm;
  transition: transform 0.18s ease-out, background-color 0.18s ease-out, border-color 0.18s ease-out;
}

.filter-pill:active {
  transform: scale(0.96);
}

.filter-pill.active {
  background: $gradient-primary;
  border-color: $primary;
  box-shadow: $shadow-float;
}

.filter-pill-text {
  font-size: 24rpx;
  font-weight: 600;
  color: $text-secondary;
}

.filter-pill.active .filter-pill-text {
  color: #fdfdff;
}

.content {
  height: calc(100vh - 282rpx - 100rpx);
}

.list-header {
  display: flex;
  align-items: flex-end;
  justify-content: space-between;
  padding: 30rpx 28rpx 20rpx;
}

.section-title {
  display: block;
  font-size: 34rpx;
  font-weight: 800;
  color: $text-primary;
}

.section-subtitle {
  display: block;
  margin-top: 6rpx;
  font-size: 22rpx;
  color: $text-muted;
}

.sort-pill {
  display: flex;
  align-items: center;
  height: 52rpx;
  padding: 0 18rpx;
  border-radius: 26rpx;
  background: $surface;
  border: 1rpx solid $border-soft;
  box-shadow: $shadow-sm;
  transition: transform 0.18s ease-out;
}

.sort-pill:active {
  transform: scale(0.96);
}

.sort-text {
  font-size: 22rpx;
  color: $text-secondary;
}

.sort-icon {
  margin-left: 6rpx;
  font-size: 14rpx;
  color: $text-muted;
}

.room-list {
  padding: 0 28rpx;
  display: flex;
  flex-direction: column;
  gap: 22rpx;
}

.room-card {
  display: flex;
  min-height: 244rpx;
  background: $surface;
  border-radius: 28rpx;
  overflow: hidden;
  box-shadow: $shadow-card;
  border: 1rpx solid $border-soft;
  transition: transform 0.18s ease-out, box-shadow 0.18s ease-out;
}

.room-card:active {
  transform: scale(0.985);
  box-shadow: 0 4rpx 14rpx rgba(45, 52, 54, 0.07);
}

.room-cover-wrap {
  position: relative;
  width: 236rpx;
  min-height: 244rpx;
  flex-shrink: 0;
  overflow: hidden;
  background: $bg-hero;
}

.room-cover {
  width: 100%;
  height: 244rpx;
}

.cover-status {
  position: absolute;
  top: 14rpx;
  left: 14rpx;
  padding: 7rpx 13rpx;
  border-radius: 18rpx;
  background: rgba(255, 255, 255, 0.94);
  box-shadow: 0 4rpx 12rpx rgba(35, 41, 68, 0.08);
}

.cover-status.open .cover-status-text {
  color: $success;
}

.cover-status.closed .cover-status-text {
  color: $danger;
}

.cover-status-text {
  font-size: 20rpx;
  font-weight: 700;
}

.cover-chip {
  position: absolute;
  right: 14rpx;
  bottom: 14rpx;
  padding: 6rpx 12rpx;
  border-radius: 16rpx;
  background: rgba(45, 52, 54, 0.54);
}

.cover-chip-text {
  font-size: 19rpx;
  font-weight: 600;
  color: #fdfdff;
}

.room-info {
  flex: 1;
  min-width: 0;
  padding: 20rpx 22rpx 18rpx;
  display: flex;
  flex-direction: column;
  justify-content: space-between;
}

.room-title-row {
  display: flex;
  align-items: flex-start;
  justify-content: space-between;
  gap: 12rpx;
}

.room-status {
  font-size: 19rpx;
  font-weight: 500;
  padding: 4rpx 14rpx;
  border-radius: 999rpx;
  flex-shrink: 0;
  letter-spacing: 0.5rpx;
}

.status-open {
  background: $success-light;
  color: $success;
}

.status-closed {
  background: $orange-light;
  color: $orange;
}

.room-name {
  flex: 1;
  min-width: 0;
  font-size: 29rpx;
  font-weight: 700;
  color: $text-primary;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.room-location-row {
  display: flex;
  align-items: center;
  margin-top: 12rpx;
  min-width: 0;
}

.room-location-icon {
  flex-shrink: 0;
  margin-right: 6rpx;
  font-size: 22rpx;
  color: $text-muted;
}

.room-address {
  flex: 1;
  min-width: 0;
  font-size: 21rpx;
  line-height: 1.35;
  color: $text-secondary;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.room-detail-grid {
  display: grid;
  grid-template-columns: repeat(3, minmax(0, 1fr));
  gap: 8rpx;
  margin: 16rpx 0;
}

.room-detail-item {
  min-width: 0;
  padding: 10rpx 8rpx;
  border-radius: 14rpx;
  background: $primary-soft;
  border: 1rpx solid rgba(79, 110, 247, 0.04);
}

.detail-value {
  display: block;
  font-size: 22rpx;
  line-height: 1.1;
  font-weight: 800;
  color: $text-primary;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.detail-label {
  display: block;
  margin-top: 5rpx;
  font-size: 18rpx;
  color: $text-muted;
}

.detail-rating {
  display: flex;
  align-items: center;
  gap: 4rpx;
}

.detail-star {
  flex-shrink: 0;
  font-size: 20rpx;
  color: #FFC107;
}

.room-meta {
  display: flex;
  align-items: flex-end;
  justify-content: space-between;
  flex-wrap: wrap;
  gap: 12rpx;
}

.room-tags {
  display: flex;
  align-items: center;
  gap: 8rpx;
  min-width: 0;
  flex: 1 1 100%;
  flex-wrap: wrap;
}

.room-tag {
  flex: 0 1 auto;
  box-sizing: border-box;
  padding: 6rpx 10rpx;
  border-radius: 18rpx;
  background: $surface-soft;
  border: 1rpx solid rgba(99, 110, 114, 0.06);
  color: $text-secondary;
  font-size: 20rpx;
  line-height: 1.3;
  text-align: center;
  white-space: normal;
  word-break: break-word;
}

.room-tag.tag-blue {
  background: $primary-soft;
  border-color: rgba(79, 110, 247, 0.08);
  color: $primary;
}

.room-tag.tag-green {
  background: $success-light;
  border-color: rgba(7, 193, 96, 0.08);
  color: $success;
}

.room-tag.tag-orange {
  background: $orange-light;
  border-color: rgba(255, 140, 0, 0.08);
  color: #e67900;
}

.room-price {
  flex-shrink: 0;
  margin-left: auto;
  font-size: 34rpx;
  font-weight: 800;
  color: $danger;
  line-height: 1;
}

.room-price-symbol {
  font-size: 22rpx;
}

.room-price-unit {
  font-size: 20rpx;
  font-weight: 400;
}

.room-skeleton {
  padding: 0 28rpx;
  display: flex;
  flex-direction: column;
  gap: 20rpx;
}

.room-card-skeleton {
  display: flex;
  background: $surface;
  border-radius: 24rpx;
  overflow: hidden;
  padding: 16rpx;
  box-shadow: 0 8rpx 24rpx rgba(45, 52, 54, 0.05);
}

.skeleton-image {
  width: 200rpx;
  height: 160rpx;
  border-radius: 14rpx;
  background: linear-gradient(90deg, var(--surface-muted) 25%, var(--surface-soft) 50%, var(--surface-muted) 75%);
  background-size: 200% 100%;
  animation: shimmer 1.5s infinite;
}

.skeleton-info {
  flex: 1;
  padding: 8rpx 16rpx;
  display: flex;
  flex-direction: column;
  gap: 16rpx;
  justify-content: center;
}

.skeleton-line {
  height: 24rpx;
  border-radius: 6rpx;
  background: linear-gradient(90deg, var(--surface-muted) 25%, var(--surface-soft) 50%, var(--surface-muted) 75%);
  background-size: 200% 100%;
  animation: shimmer 1.5s infinite;
}

.skeleton-line.long { width: 80%; }
.skeleton-line.medium { width: 60%; }
.skeleton-line.short { width: 40%; }

@keyframes shimmer {
  0% { background-position: -200% 0; }
  100% { background-position: 200% 0; }
}

.empty-state {
  display: flex;
  flex-direction: column;
  align-items: center;
  margin: 30rpx 28rpx 0;
  padding: 132rpx 0;
  border-radius: 24rpx;
  background: $surface;
  border: 1rpx solid $border-soft;
  box-shadow: $shadow-card;
}

.empty-icon {
  font-size: 84rpx;
  color: $text-muted;
}

.empty-title {
  margin-top: 22rpx;
  font-size: 28rpx;
  font-weight: 600;
  color: $text-secondary;
}

.empty-text {
  margin-top: 8rpx;
  font-size: 24rpx;
  color: $text-muted;
}

.load-more {
  display: flex;
  justify-content: center;
  padding: 34rpx 0;
}

.load-more-text {
  font-size: 24rpx;
  color: $text-muted;
}
</style>
