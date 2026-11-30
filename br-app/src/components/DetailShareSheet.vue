<template>
  <view v-if="visible" class="share-root">
    <view class="share-mask" @tap="onClose" @touchmove.stop.prevent="noop" />
    <view class="share-sheet" @touchmove.stop.prevent="noop">
      <view class="sheet-handle" />
      <view class="sheet-head">
        <text class="sheet-title">分享到</text>
        <text class="sheet-name">{{ title }}</text>
      </view>

      <view class="share-targets">
        <!-- #ifdef MP-WEIXIN -->
        <button class="share-target" open-type="share" hover-class="share-target-hover" @tap="scheduleClose">
          <view class="target-icon target-wechat">
            <view class="wechat-bubble">
              <view class="wechat-tail" />
            </view>
          </view>
          <text class="target-label">微信好友</text>
        </button>
        <view class="share-target" @tap="onTimeline">
          <view class="target-icon target-moments">
            <view class="moments-ring">
              <view class="moments-dot" />
            </view>
          </view>
          <text class="target-label">朋友圈</text>
        </view>
        <!-- #endif -->
        <!-- #ifdef H5 -->
        <view class="share-target" @tap="copyLink">
          <view class="target-icon target-wechat">
            <view class="wechat-bubble">
              <view class="wechat-tail" />
            </view>
          </view>
          <text class="target-label">微信好友</text>
        </view>
        <view class="share-target" @tap="copyLink">
          <view class="target-icon target-moments">
            <view class="moments-ring">
              <view class="moments-dot" />
            </view>
          </view>
          <text class="target-label">朋友圈</text>
        </view>
        <view class="share-target" @tap="copyLink">
          <view class="target-icon target-link">
            <view class="link-ring" />
          </view>
          <text class="target-label">复制链接</text>
        </view>
        <!-- #endif -->
      </view>

      <view class="sheet-cancel" @tap="onClose">
        <text class="sheet-cancel-text">取消</text>
      </view>
    </view>

    <!-- #ifdef MP-WEIXIN -->
    <view v-if="timelineGuide" class="guide-layer" @tap="timelineGuide = false">
      <view class="guide-arrow" :style="{ top: statusBarHeight + 12 + 'px' }" />
      <view class="guide-card" :style="{ marginTop: statusBarHeight + 52 + 'px' }" @tap.stop>
        <text class="guide-title">分享到朋友圈</text>
        <text class="guide-text">点击右上角「···」按钮，选择「分享到朋友圈」</text>
        <view class="guide-btn" @tap="timelineGuide = false">
          <text class="guide-btn-text">我知道了</text>
        </view>
      </view>
    </view>
    <!-- #endif -->
  </view>
</template>

<script>
export default {
  name: 'DetailShareSheet',
  props: {
    visible: { type: Boolean, default: false },
    title: { type: String, default: '' },
    statusBarHeight: { type: Number, default: 0 },
  },
  data() {
    return {
      timelineGuide: false,
    }
  },
  watch: {
    visible(value) {
      if (!value) this.timelineGuide = false
    },
  },
  methods: {
    noop() {},

    onClose() {
      this.timelineGuide = false
      this.$emit('close')
    },

    onTimeline() {
      this.timelineGuide = true
    },

    // open-type=share 与 tap 同时触发，稍后关闭面板避免抢先卸载按钮
    scheduleClose() {
      setTimeout(() => this.onClose(), 260)
    },

    copyLink() {
      // #ifdef H5
      uni.setClipboardData({
        data: window.location.href,
        success: () => {
          this.onClose()
          uni.showToast({ title: '已复制，快去分享吧', icon: 'none' })
        },
      })
      // #endif
    },
  },
}
</script>

<style lang="scss" scoped>
.share-root {
  position: fixed;
  inset: 0;
  z-index: 900;
}

.share-mask {
  position: absolute;
  inset: 0;
  background: rgba(12, 17, 32, 0.46);
  backdrop-filter: blur(4px);
  animation: mask-in 0.2s ease-out;
}

.share-sheet {
  position: absolute;
  left: 0;
  right: 0;
  bottom: 0;
  background: var(--surface, #ffffff);
  border-radius: 44rpx 44rpx 0 0;
  padding: 16rpx 40rpx calc(28rpx + env(safe-area-inset-bottom));
  box-shadow: 0 -16rpx 48rpx rgba(20, 26, 50, 0.18);
  animation: sheet-in 0.28s cubic-bezier(0.2, 0.8, 0.2, 1);
}

.sheet-handle {
  width: 72rpx;
  height: 8rpx;
  border-radius: 8rpx;
  margin: 8rpx auto 24rpx;
  background: var(--border-color, #e2e6f0);
}

.sheet-head {
  display: flex;
  flex-direction: column;
  gap: 8rpx;
}

.sheet-title {
  font-size: 34rpx;
  font-weight: 700;
  letter-spacing: 1rpx;
  color: var(--text-primary, #1b2138);
}

.sheet-name {
  font-size: 24rpx;
  color: var(--text-muted, #8b93a8);
  overflow: hidden;
  white-space: nowrap;
  text-overflow: ellipsis;
}

.share-targets {
  display: flex;
  justify-content: space-around;
  padding: 32rpx 0 16rpx;
}

.share-target {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 14rpx;
  padding: 0;
  margin: 0;
  background: transparent;
  border: none;
  line-height: 1;
  font-size: inherit;
  color: inherit;
}

.share-target::after {
  border: none;
}

.share-target-hover {
  opacity: 0.82;
  transform: scale(0.96);
}

.target-icon {
  width: 108rpx;
  height: 108rpx;
  border-radius: 36rpx;
  display: flex;
  align-items: center;
  justify-content: center;
  box-shadow: 0 10rpx 24rpx rgba(24, 34, 64, 0.14);
}

.target-wechat {
  background: linear-gradient(140deg, #38d97a 0%, #07c160 100%);
}

.target-moments {
  background: linear-gradient(140deg, #3f7bf7 0%, #2f5fe0 100%);
}

.target-link {
  background: linear-gradient(140deg, #8a93a8 0%, #5f6879 100%);
}

.target-label {
  font-size: 24rpx;
  color: var(--text-secondary, #4d556b);
}

.wechat-bubble {
  position: relative;
  width: 58rpx;
  height: 46rpx;
  border-radius: 24rpx;
  background: #ffffff;
}

.wechat-bubble::before,
.wechat-bubble::after {
  content: '';
  position: absolute;
  top: 18rpx;
  width: 7rpx;
  height: 7rpx;
  border-radius: 50%;
  background: #07c160;
}

.wechat-bubble::before {
  left: 20rpx;
}

.wechat-bubble::after {
  right: 20rpx;
}

.wechat-tail {
  position: absolute;
  left: 12rpx;
  bottom: -8rpx;
  width: 16rpx;
  height: 16rpx;
  background: #ffffff;
  border-radius: 4rpx;
  transform: rotate(38deg);
}

.moments-ring {
  position: relative;
  width: 52rpx;
  height: 52rpx;
  border-radius: 50%;
  border: 6rpx solid #ffffff;
}

.moments-dot {
  position: absolute;
  right: 2rpx;
  top: 2rpx;
  width: 14rpx;
  height: 14rpx;
  border-radius: 50%;
  background: #ffffff;
}

.link-ring {
  width: 46rpx;
  height: 26rpx;
  border: 6rpx solid #ffffff;
  border-radius: 16rpx;
  transform: rotate(-45deg);
}

.sheet-cancel {
  margin-top: 24rpx;
  height: 92rpx;
  border-radius: 26rpx;
  background: var(--surface-muted, #f2f4f9);
  display: flex;
  align-items: center;
  justify-content: center;
}

.sheet-cancel-text {
  font-size: 28rpx;
  font-weight: 600;
  color: var(--text-secondary, #4d556b);
}

.guide-layer {
  position: fixed;
  inset: 0;
  z-index: 1000;
  background: rgba(12, 17, 32, 0.62);
  padding: 0 48rpx;
}

.guide-arrow {
  position: absolute;
  right: 32rpx;
  width: 28rpx;
  height: 28rpx;
  border-top: 6rpx solid #ffffff;
  border-right: 6rpx solid #ffffff;
  transform: rotate(-45deg);
}

.guide-card {
  background: #ffffff;
  border-radius: 32rpx;
  padding: 40rpx 36rpx 32rpx;
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 18rpx;
}

.guide-title {
  font-size: 32rpx;
  font-weight: 700;
  color: #1b2138;
}

.guide-text {
  font-size: 26rpx;
  line-height: 1.6;
  text-align: center;
  color: #5b6478;
}

.guide-btn {
  margin-top: 12rpx;
  width: 100%;
  height: 84rpx;
  border-radius: 22rpx;
  background: linear-gradient(135deg, #4f6ef7 0%, #6c5ce7 100%);
  display: flex;
  align-items: center;
  justify-content: center;
}

.guide-btn-text {
  font-size: 28rpx;
  font-weight: 600;
  color: #ffffff;
}

@keyframes mask-in {
  from { opacity: 0; }
  to { opacity: 1; }
}

@keyframes sheet-in {
  from { transform: translateY(100%); }
  to { transform: translateY(0); }
}
</style>