<template>
  <view v-if="visible" class="rule-popup-mask" @tap="close">
    <view class="rule-popup" @tap.stop>
      <text class="rule-popup-title">取消订单扣费规则</text>
      <text class="rule-popup-subtitle">仅适用于自习室座位订单</text>
      <view class="rule-list">
        <view v-for="(rule, index) in rules" :key="index" class="rule-item">
          <text class="rule-index">{{ index + 1 }}.</text>
          <text class="rule-text">{{ rule }}</text>
        </view>
      </view>
      <text class="rule-note">扣费按订单实付金额计算，剩余款项将在取消后原路退回钱包。</text>
      <view class="rule-popup-action" @tap="close">
        <text class="rule-popup-action-text">我知道了</text>
      </view>
    </view>
  </view>
</template>

<script>
export default {
  name: 'CancelFeeRulesPopup',
  props: {
    visible: {
      type: Boolean,
      default: false,
    },
  },
  data() {
    return {
      rules: [
        '距订单开始超过 48 小时取消：不扣费，全额退款',
        '距订单开始 24 至 48 小时取消：扣除订单金额的 10%',
        '距订单开始 2 至 24 小时取消：扣除订单金额的 20%',
        '距订单开始 2 小时以内取消：扣除订单金额的 50%',
        '订单开始后：不可取消',
      ],
    }
  },
  methods: {
    close() {
      this.$emit('close')
    },
  },
}
</script>

<style lang="scss" scoped>
.rule-popup-mask {
  position: fixed;
  top: 0;
  right: 0;
  bottom: 0;
  left: 0;
  z-index: 1100;
  display: flex;
  align-items: center;
  justify-content: center;
  padding: 0 64rpx;
  background: rgba(0, 0, 0, 0.45);
}

.rule-popup {
  width: 100%;
  padding: 40rpx 36rpx 0;
  box-sizing: border-box;
  background: $surface;
  border-radius: 28rpx;
}

.rule-popup-title {
  display: block;
  text-align: center;
  font-size: 34rpx;
  font-weight: 700;
  color: $text-primary;
}

.rule-popup-subtitle {
  display: block;
  margin-top: 8rpx;
  text-align: center;
  font-size: 24rpx;
  color: $text-muted;
}

.rule-list {
  margin-top: 28rpx;
  padding: 20rpx 24rpx;
  border-radius: 16rpx;
  background: $bg-color;
}

.rule-item {
  display: flex;
  align-items: flex-start;
  margin-top: 10rpx;
}

.rule-item:first-child {
  margin-top: 0;
}

.rule-index {
  flex-shrink: 0;
  width: 32rpx;
  font-size: 24rpx;
  line-height: 1.7;
  color: $text-secondary;
}

.rule-text {
  flex: 1;
  font-size: 24rpx;
  line-height: 1.7;
  color: $text-secondary;
}

.rule-note {
  display: block;
  margin-top: 20rpx;
  font-size: 24rpx;
  line-height: 1.7;
  color: $text-muted;
}

.rule-popup-action {
  display: flex;
  align-items: center;
  justify-content: center;
  height: 96rpx;
  margin: 32rpx -36rpx 0;
  border-top: 1rpx solid $border-color;
}

.rule-popup-action-text {
  font-size: 30rpx;
  font-weight: 600;
  color: $primary;
}
</style>
