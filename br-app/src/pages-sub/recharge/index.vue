<template>
  <view class="page" :class="themeClass">
    <scroll-view class="content-scroll" scroll-y>
      <view class="balance-card">
        <view class="balance-header">
          <text class="balance-label">账户余额</text>
          <view class="detail-entry" @tap="goTransactions">
            <text class="detail-entry-text">交易明细</text>
          </view>
        </view>
        <view v-if="loading" class="balance-skeleton main" />
        <text v-else class="balance-value">¥{{ formatMoney(balance) }}</text>
        <view v-if="loading" class="balance-skeleton sub" />
        <text v-else class="balance-total">累计充值 ¥{{ formatMoney(totalRecharged) }}</text>
      </view>

      <view class="section">
        <text class="section-title">选择充值金额</text>
        <view class="amount-grid">
          <view
            v-for="amount in amounts"
            :key="amount"
            :class="['amount-btn', { selected: selectedAmount === amount }]"
            @tap="selectAmount(amount)"
          >
            <text class="amount-text">¥{{ amount }}</text>
          </view>
          <view
            :class="['amount-btn', 'custom', { selected: isCustomAmount }]"
            @tap="showCustomAmountInput"
          >
            <text class="amount-text">{{ isCustomAmount ? `¥${selectedAmount}` : '自定义' }}</text>
          </view>
        </view>
      </view>

      <view class="payment-card">
        <text class="section-title">支付方式</text>
        <view class="payment-item" @tap="togglePayment('wechat')">
          <view class="payment-main">
            <view class="payment-icon wechat">
              <text class="payment-icon-text">微</text>
            </view>
            <text class="payment-name">微信支付</text>
          </view>
          <view :class="['radio', { active: paymentMethod === 'wechat' }]">
            <view v-if="paymentMethod === 'wechat'" class="radio-dot" />
          </view>
        </view>
        <view class="payment-divider" />
        <view class="payment-item" @tap="togglePayment('alipay')">
          <view class="payment-main">
            <view class="payment-icon alipay">
              <text class="payment-icon-text">支</text>
            </view>
            <text class="payment-name">支付宝</text>
          </view>
          <view :class="['radio', { active: paymentMethod === 'alipay' }]">
            <view v-if="paymentMethod === 'alipay'" class="radio-dot" />
          </view>
        </view>
      </view>

      <view class="promo-card">
        <view class="promo-row">
          <view class="promo-icon">
            <text class="promo-icon-text">券</text>
          </view>
          <input
            v-model.trim="promoCode"
            class="promo-input"
            placeholder="输入优惠码"
            placeholder-class="promo-placeholder"
            confirm-type="done"
            :disabled="isPaymentActive"
          />
          <button class="promo-btn" :class="{ 'is-disabled': isPaymentActive }" :disabled="isPaymentActive" @tap="redeemPromoCode">
            兑换
          </button>
        </view>
        <text v-if="promoInfo" class="promo-info">{{ promoText }}</text>
      </view>

      <view class="tier-bonus">
        <text :class="['tier-bonus-line', { active: activeTier === 1 }]">充值100元及以上，成为VIP会员</text>
        <text :class="['tier-bonus-line', { active: activeTier === 2 }]">充值200及以上送10元，共计到账210元</text>
        <text :class="['tier-bonus-line', { active: activeTier === 3 }]">充值500及以上送30元，共计到账530元</text>
      </view>

      <view class="bottom-safe" />
    </scroll-view>

    <view class="bottom-bar">
      <button class="recharge-btn" :class="{ 'is-disabled': isPaymentActive }" :disabled="isPaymentActive" @tap="handleRecharge">
        {{ paymentButtonText }}
      </button>
    </view>
  </view>
</template>

<script>
import { createPaymentStatusError, pollPaymentStatus, waitForPaymentPoll } from '@/services/paymentPolling'
import {
  PAYMENT_POLL_INTERVAL as RECHARGE_POLL_INTERVAL,
  PAYMENT_POLL_MAX_ATTEMPTS as RECHARGE_POLL_MAX_ATTEMPTS,
  RECHARGE_DEFAULT_AMOUNT as DEFAULT_AMOUNT,
  RECHARGE_MAX_AMOUNT as MAX_AMOUNT,
  RECHARGE_MIN_AMOUNT as MIN_AMOUNT,
} from '@/constants/wallet'
import {
  createRechargePaymentOrder,
  fetchRechargePaymentOrder,
  fetchWalletBalance,
  redeemRechargePromoCode,
} from '@/pages-sub/services/walletPageService'
import { formatAmount, formatMoney } from '@/utils/formatters'
import { ensureLogin } from '@/utils/auth'

export default {
  data() {
    return {
      balance: 0,
      totalRecharged: 0,
      selectedAmount: DEFAULT_AMOUNT,
      paymentMethod: 'wechat',
      promoCode: '',
      promoInfo: null,
      loading: false,
      paymentState: '',
      amounts: [30, 50, 100, 200, 500],
    }
  },

  computed: {
    isCustomAmount() {
      return !this.amounts.includes(Number(this.selectedAmount))
    },

    activeTier() {
      const amount = Number(this.selectedAmount)
      if (amount >= 500) return 3
      if (amount >= 200) return 2
      if (amount >= 100) return 1
      return 0
    },

    rechargeButtonText() {
      return `立即充值 ¥${this.formatAmount(this.selectedAmount)}`
    },

    paymentButtonText() {
      const stateText = {
        creating: '正在创建订单...',
        paying: '等待微信支付...',
        confirming: '支付确认中...',
      }
      return stateText[this.paymentState] || this.rechargeButtonText
    },

    isPaymentActive() {
      return Boolean(this.paymentState)
    },

    promoText() {
      if (!this.promoInfo) return ''
      if (this.promoInfo.description) return this.promoInfo.description
      const bonus = this.promoInfo.bonus_amount || this.promoInfo.bonusAmount || 0
      return `充${this.formatAmount(this.selectedAmount)}送${this.formatAmount(bonus)}`
    },
  },

  onLoad(options = {}) {
    if (!ensureLogin()) return
    this.applyAmountOption(options)
    this.loadBalance()
  },

  methods: {
    applyAmountOption(options) {
      const rawAmount =
        options.amount != null ? String(options.amount) : options.source === 'vip' ? '100' : ''
      if (!rawAmount) return
      const amount = Number(rawAmount)
      if (this.isValidAmount(amount, rawAmount)) {
        this.selectedAmount = amount
      }
    },

    async loadBalance() {
      this.loading = true
      try {
        const data = await fetchWalletBalance()
        this.balance = data.balance || 0
        this.totalRecharged = data.total_recharged || data.totalRecharged || 0
      } catch {
        uni.showToast({ title: '余额加载失败', icon: 'none' })
      } finally {
        this.loading = false
      }
    },

    goTransactions() {
      uni.navigateTo({ url: '/pages-sub/wallet/transactions' })
    },

    selectAmount(amount) {
      this.selectedAmount = amount
    },

    showCustomAmountInput() {
      uni.showModal({
        title: '自定义金额',
        editable: true,
        placeholderText: '请输入1-9999元',
        success: (res) => {
          if (!res.confirm) return
          const inputValue = String(res.content || '').trim()
          const amount = Number(inputValue)
          if (!this.isValidAmount(amount, inputValue)) {
            uni.showToast({ title: '请输入1-9999的整数金额', icon: 'none' })
            return
          }
          this.selectedAmount = amount
        },
      })
    },

    isValidAmount(amount, rawValue) {
      return /^\d+$/.test(rawValue) && amount >= MIN_AMOUNT && amount <= MAX_AMOUNT
    },

    togglePayment(method) {
      if (this.isPaymentActive) return
      this.paymentMethod = method
    },

    async redeemPromoCode() {
      if (!this.promoCode) {
        uni.showToast({ title: '请输入优惠码', icon: 'none' })
        return
      }
      try {
        const data = await redeemRechargePromoCode(this.promoCode)
        this.promoInfo = data
        uni.showToast({ title: '兑换成功' })
      } catch {
        this.promoInfo = null
        uni.showToast({ title: '优惠码无效或已使用', icon: 'none' })
      }
    },

    async handleRecharge() {
      if (this.isPaymentActive) return
      if (this.paymentMethod === 'alipay') {
        uni.showToast({ title: '暂未开通', icon: 'none' })
        return
      }

      const amount = Number(this.selectedAmount)
      if (!this.isValidAmount(amount, String(this.selectedAmount))) {
        uni.showToast({ title: '请选择有效充值金额', icon: 'none' })
        return
      }

      this.paymentState = 'creating'
      try {
        const payload = {
          amount,
          payment_method: this.paymentMethod,
        }
        if (this.promoCode) {
          payload.promo_code = this.promoCode
        }
        const order = await createRechargePaymentOrder(payload)
        const orderId = order.order_id || order.orderId
        const paymentParams = order.payment_params || order.paymentParams
        if (!orderId || !paymentParams) {
          throw new Error('missing payment params')
        }

        this.paymentState = 'paying'
        await this.requestWechatPayment(paymentParams)

        this.paymentState = 'confirming'
        const confirmedOrder = await this.pollRechargeOrder(orderId)
        if (!confirmedOrder) {
          uni.showToast({ title: '支付处理中，请稍后查看余额', icon: 'none' })
          return
        }

        if (confirmedOrder.membership_upgraded) {
          await this.showVipUpgradeSuccess(confirmedOrder)
        } else {
          uni.showToast({ title: '充值成功' })
        }
        this.promoInfo = null
        await this.loadBalance()
      } catch (error) {
        if (this.isPaymentCancel(error)) {
          uni.showToast({ title: '支付已取消', icon: 'none' })
        } else if (this.paymentState === 'confirming' && !error.paymentStatus) {
          uni.showToast({ title: '支付处理中，请稍后查看余额', icon: 'none' })
        } else {
          uni.showToast({ title: '支付失败，请重试', icon: 'none' })
        }
      } finally {
        this.paymentState = ''
      }
    },

    requestWechatPayment(paymentParams) {
      return new Promise((resolve, reject) => {
        uni.requestPayment({
          ...paymentParams,
          success: resolve,
          fail: reject,
        })
      })
    },

    async pollRechargeOrder(orderId) {
      return pollPaymentStatus({
        fetchStatus: () => fetchRechargePaymentOrder(orderId),
        isSuccess: (status) => status === 'completed',
        wait: () => waitForPaymentPoll(RECHARGE_POLL_INTERVAL),
        maxAttempts: RECHARGE_POLL_MAX_ATTEMPTS,
      })
    },

    showVipUpgradeSuccess(order) {
      return new Promise((resolve) => {
        const content = order.vip_coupon_id
          ? '恭喜成为超级会员，VIP专属券已发放至卡券包'
          : '恭喜成为超级会员'
        uni.showModal({
          title: '开通成功',
          content,
          showCancel: false,
          confirmText: '查看我的',
          success: () => {
            resolve()
            uni.switchTab({ url: '/pages/profile/index' })
          },
        })
      })
    },

    createPaymentStatusError(status) {
      return createPaymentStatusError(status)
    },

    isPaymentCancel(error) {
      const message = String((error && (error.errMsg || error.message)) || '')
      return message.toLowerCase().includes('cancel')
    },

    formatMoney(value) {
      return formatMoney(value)
    },

    formatAmount(value) {
      return formatAmount(value)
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

.balance-card {
  margin: 32rpx 32rpx 0;
  padding: 40rpx;
  border-radius: 32rpx;
  background: linear-gradient(135deg, $primary 0%, #6c5ce7 100%);
  color: $white;
  box-shadow: 0 18rpx 42rpx rgba(79, 110, 247, 0.22);
  display: flex;
  flex-direction: column;
}

.balance-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 24rpx;
}

.balance-label,
.balance-total {
  font-size: 24rpx;
  line-height: 34rpx;
  color: rgba(255, 255, 255, 0.68);
}

.detail-entry {
  flex-shrink: 0;
  height: 52rpx;
  padding: 0 24rpx;
  border-radius: 999rpx;
  background: rgba(255, 255, 255, 0.16);
  display: flex;
  align-items: center;
  justify-content: center;
}

.detail-entry-text {
  font-size: 24rpx;
  line-height: 32rpx;
  font-weight: 600;
  color: $white;
}

.balance-value {
  margin-top: 8rpx;
  font-size: 60rpx;
  line-height: 76rpx;
  font-weight: 700;
  color: $white;
}

.balance-total {
  margin-top: 12rpx;
}

.balance-skeleton {
  border-radius: 999rpx;
  background: rgba(255, 255, 255, 0.22);
}

.balance-skeleton.main {
  width: 260rpx;
  height: 64rpx;
  margin-top: 16rpx;
}

.balance-skeleton.sub {
  width: 220rpx;
  height: 28rpx;
  margin-top: 22rpx;
}

.section {
  margin: 32rpx 32rpx 0;
}

.section-title {
  display: block;
  margin-bottom: 24rpx;
  font-size: 28rpx;
  line-height: 40rpx;
  font-weight: 600;
  color: $text-primary;
}

.amount-grid {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 24rpx;
}

.amount-btn {
  height: 96rpx;
  border-radius: 24rpx;
  background: $surface;
  border: 2rpx solid transparent;
  display: flex;
  align-items: center;
  justify-content: center;
  box-shadow: 0 6rpx 18rpx rgba(45, 52, 54, 0.04);
}

.amount-btn.selected {
  background: $primary-light;
  border-color: $primary;
  box-shadow: 0 8rpx 22rpx rgba(79, 110, 247, 0.14);
}

.amount-text {
  font-size: 28rpx;
  line-height: 36rpx;
  font-weight: 600;
  color: $text-primary;
}

.amount-btn.selected .amount-text {
  color: $primary;
  font-weight: 700;
}

.amount-btn.custom .amount-text {
  color: $text-secondary;
}

.amount-btn.custom.selected .amount-text {
  color: $primary;
}

.tier-bonus {
  margin: 32rpx 32rpx 0;
  padding: 16rpx 20rpx;
  border-radius: 16rpx;
  background: rgba(255, 165, 0, 0.1);
  color: #b26a00;
  font-size: 22rpx;
  line-height: 34rpx;
}

.tier-bonus-line {
  display: block;
  margin: 0 -10rpx;
  padding: 2rpx 10rpx;
  border-radius: 10rpx;
  transition: color 0.2s ease, background-color 0.2s ease;
}

.tier-bonus-line.active {
  color: #8a4a00;
  background: rgba(255, 165, 0, 0.22);
  font-weight: 700;
}

.payment-card,
.promo-card {
  margin: 32rpx 32rpx 0;
  padding: 32rpx;
  border-radius: 32rpx;
  background: $surface;
  box-shadow: 0 6rpx 20rpx rgba(45, 52, 54, 0.04);
}

.payment-item {
  min-height: 88rpx;
  display: flex;
  align-items: center;
  justify-content: space-between;
}

.payment-main {
  display: flex;
  align-items: center;
  gap: 24rpx;
}

.payment-icon {
  width: 64rpx;
  height: 64rpx;
  border-radius: 16rpx;
  display: flex;
  align-items: center;
  justify-content: center;
}

.payment-icon.wechat {
  background: $success;
}

.payment-icon.alipay {
  background: $primary;
}

.payment-icon-text {
  font-size: 28rpx;
  line-height: 1;
  font-weight: 700;
  color: $white;
}

.payment-name {
  font-size: 28rpx;
  line-height: 40rpx;
  color: $text-primary;
}

.payment-divider {
  height: 1rpx;
  margin-left: 88rpx;
  background: rgba(45, 52, 54, 0.06);
}

.radio {
  width: 40rpx;
  height: 40rpx;
  border-radius: 50%;
  border: 4rpx solid $text-muted;
  display: flex;
  align-items: center;
  justify-content: center;
  box-sizing: border-box;
}

.radio.active {
  border-color: $primary;
}

.radio-dot {
  width: 20rpx;
  height: 20rpx;
  border-radius: 50%;
  background: $primary;
}

.promo-card {
  padding: 28rpx 32rpx;
}

.promo-row {
  display: flex;
  align-items: center;
  gap: 20rpx;
}

.promo-icon {
  width: 36rpx;
  height: 36rpx;
  border-radius: 10rpx;
  background: $primary-light;
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
}

.promo-icon-text {
  font-size: 20rpx;
  line-height: 1;
  color: $primary;
  font-weight: 700;
}

.promo-input {
  flex: 1;
  min-width: 0;
  height: 56rpx;
  font-size: 28rpx;
  color: $text-primary;
}

.promo-placeholder {
  color: $text-muted;
}

.promo-btn {
  flex-shrink: 0;
  height: 56rpx;
  line-height: 56rpx;
  padding: 0 28rpx;
  border-radius: 999rpx;
  background: $primary-light;
  color: $primary;
  font-size: 24rpx;
  font-weight: 600;
  border: none;
}

.promo-btn::after,
.recharge-btn::after {
  border: none;
}

.promo-btn.is-disabled,
.recharge-btn.is-disabled {
  opacity: 0.62;
}

.promo-info {
  display: block;
  margin-top: 20rpx;
  padding: 16rpx 20rpx;
  border-radius: 16rpx;
  background: rgba(79, 110, 247, 0.08);
  color: $primary;
  font-size: 24rpx;
  line-height: 34rpx;
}

.bottom-safe {
  height: calc(160rpx + env(safe-area-inset-bottom));
}

.bottom-bar {
  position: fixed;
  left: 0;
  right: 0;
  bottom: 0;
  padding: 24rpx 32rpx calc(24rpx + env(safe-area-inset-bottom));
  background: $surface;
  box-shadow: 0 -4rpx 20rpx rgba(45, 52, 54, 0.06);
}

.recharge-btn {
  width: 100%;
  height: 88rpx;
  line-height: 88rpx;
  border-radius: 999rpx;
  background: $primary;
  color: $white;
  font-size: 28rpx;
  font-weight: 700;
  box-shadow: 0 12rpx 26rpx rgba(79, 110, 247, 0.24);
  border: none;
}

.recharge-btn:active {
  background: $primary-dark;
}
</style>
