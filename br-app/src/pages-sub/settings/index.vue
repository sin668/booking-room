<template>
  <view class="page" :class="themeClass">
    <view class="nav-bar">
      <view class="nav-back press-effect" @tap="goBack">
        <text class="nav-back-text">‹</text>
      </view>
      <text class="nav-title">设置</text>
      <view class="nav-spacer" />
    </view>

    <scroll-view scroll-y class="content">
      <view class="profile-card">
        <view class="avatar-wrap" :class="{ uploading: avatarUploading }" @tap="handleAvatarTap">
          <image v-if="userStore.avatar" class="avatar-img" :src="userStore.avatar" mode="aspectFill" />
          <view v-else class="avatar-fallback">
            <text class="avatar-text">{{ avatarText }}</text>
          </view>
          <view class="avatar-camera">
            <text class="camera-text">{{ avatarUploading ? '传' : '相' }}</text>
          </view>
        </view>
        <view class="profile-main">
          <view class="profile-name-row">
            <text class="profile-name">{{ displayNickname }}</text>
            <view v-if="userStore.isVip" class="vip-badge">
              <text class="vip-text">VIP</text>
            </view>
          </view>
          <text class="profile-id">ID: {{ userStore.username || '未设置' }}</text>
        </view>
        <view class="edit-icon" @tap="openUsernameEditor">
          <text class="edit-icon-text">✎</text>
        </view>
      </view>

      <view class="section-card">
        <view class="section-title-wrap">
          <text class="section-title">个人资料</text>
        </view>
        <view class="simple-row press-effect" @tap="openNicknameEditor">
          <text class="row-label">昵称</text>
          <view class="row-value-wrap">
            <text class="row-value">{{ displayNickname }}</text>
            <text class="chevron">›</text>
          </view>
        </view>
        <view class="simple-row press-effect" @tap="openEmailEditor">
          <text class="row-label">邮箱</text>
          <view class="row-value-wrap">
            <text class="row-value" :class="{ muted: !userStore.email }">{{ userStore.email || '去设置' }}</text>
            <text class="chevron">›</text>
          </view>
        </view>
        <view class="simple-row press-effect" @tap="openPhoneBinding">
          <text class="row-label">手机号</text>
          <view class="row-value-wrap">
            <text class="row-value" :class="{ muted: !hasBoundPhone }">{{ maskedPhone }}</text>
            <view v-if="!hasBoundPhone" class="status-pill warning"><text class="status-pill-text warning-text">未绑定</text></view>
            <text class="chevron">›</text>
          </view>
        </view>
        <view class="simple-row press-effect" @tap="openGenderEditor">
          <text class="row-label">性别</text>
          <view class="row-value-wrap">
            <text class="row-value" :class="{ muted: !displayGender }">{{ displayGender || '未设置' }}</text>
            <text class="chevron">›</text>
          </view>
        </view>
        <view class="simple-row press-effect" @tap="openBirthdayEditor">
          <text class="row-label">生日</text>
          <view class="row-value-wrap">
            <text class="row-value" :class="{ muted: !displayBirthday }">{{ displayBirthday || '未设置' }}</text>
            <text class="chevron">›</text>
          </view>
        </view>
        <view class="simple-row press-effect" @tap="openSignatureEditor">
          <text class="row-label">个性签名</text>
          <view class="row-value-wrap value-limited">
            <text class="row-value" :class="{ muted: !displaySignature }">{{ displaySignature || '介绍一下自己吧' }}</text>
            <text class="chevron">›</text>
          </view>
        </view>
      </view>

      <view class="section-card">
        <view class="section-title-wrap">
          <text class="section-title">账号与安全</text>
        </view>
        <view class="icon-row press-effect" @tap="openPasswordSheet">
          <view class="row-icon orange"><text class="row-icon-text">锁</text></view>
          <text class="row-label">修改密码</text>
          <text class="chevron">›</text>
        </view>
        <view class="icon-row press-effect" @tap="openWechatBinding">
          <view class="row-icon green"><text class="row-icon-text">微</text></view>
          <text class="row-label">微信绑定</text>
          <view class="status-pill" :class="securitySummary.wechat_bound ? 'success' : 'warning'">
            <text class="status-pill-text" :class="securitySummary.wechat_bound ? 'success-text' : 'warning-text'">{{ wechatStatusText }}</text>
          </view>
          <text class="chevron">›</text>
        </view>
        <view class="icon-row press-effect" @tap="openDeactivationSheet">
          <view class="row-icon red"><text class="row-icon-text">销</text></view>
          <text class="row-label danger-text">注销账号</text>
          <text class="chevron">›</text>
        </view>
      </view>

      <view class="section-card">
        <view class="section-title-wrap">
          <text class="section-title">通知设置</text>
        </view>
        <view
          v-for="item in notificationTypes"
          :key="item.key"
          class="setting-row"
        >
          <view class="row-icon" :class="item.colorClass"><text class="row-icon-text">{{ item.iconText }}</text></view>
          <view class="setting-copy">
            <text class="row-label">{{ item.settingLabel }}</text>
            <text class="row-desc">{{ item.settingDescription }}</text>
          </view>
          <view
            class="toggle"
            :class="{
              active: notifications[item.key],
              disabled: notificationPreferencesLoading || savingNotificationPreferenceKey === item.key,
            }"
            @tap="toggleNotify(item.key)"
          >
            <view class="toggle-dot" />
          </view>
        </view>
        <text v-if="notificationPreferencesLoading" class="preference-loading">通知设置同步中</text>
      </view>

      <view class="section-card">
        <view class="section-title-wrap">
          <text class="section-title">通用</text>
        </view>
        <view class="setting-row">
          <view class="row-icon indigo-soft"><text class="row-icon-text">月</text></view>
          <text class="row-label">深色模式</text>
          <view class="toggle" :class="{ active: darkMode }" @tap="darkMode = !darkMode">
            <view class="toggle-dot" />
          </view>
        </view>
        <view class="icon-row press-effect" @tap="showUnsupported('当前仅支持简体中文')">
          <view class="row-icon cyan-soft"><text class="row-icon-text">文</text></view>
          <text class="row-label">语言</text>
          <text class="row-value">简体中文</text>
          <text class="chevron">›</text>
        </view>
        <view class="icon-row press-effect" @tap="clearCache">
          <view class="row-icon gray-soft"><text class="row-icon-text">扫</text></view>
          <text class="row-label">清除缓存</text>
          <text class="row-value">{{ cacheSize }}</text>
          <text class="chevron">›</text>
        </view>
      </view>

      <view class="section-card">
        <view class="section-title-wrap">
          <text class="section-title">关于</text>
        </view>
        <view class="icon-row">
          <view class="row-icon blue"><text class="row-icon-text">i</text></view>
          <text class="row-label">当前版本</text>
          <text class="row-value muted">v2.1.0</text>
        </view>
        <view class="icon-row press-effect" @tap="openAgreement('service')">
          <view class="row-icon gray-soft"><text class="row-icon-text">协</text></view>
          <text class="row-label">用户协议</text>
          <text class="chevron">›</text>
        </view>
        <view class="icon-row press-effect" @tap="openAgreement('privacy')">
          <view class="row-icon gray-soft"><text class="row-icon-text">盾</text></view>
          <text class="row-label">隐私政策</text>
          <text class="chevron">›</text>
        </view>
        <view class="icon-row press-effect" @tap="showToast('已是最新版本')">
          <view class="row-icon green-soft"><text class="row-icon-text">更</text></view>
          <text class="row-label">检查更新</text>
          <view class="status-pill success"><text class="status-pill-text success-text">已是最新</text></view>
          <text class="chevron">›</text>
        </view>
      </view>

      <button class="logout-btn" @tap="showLogoutSheet = true">退出登录</button>
      <text class="copyright">去静界 v2.1.0 · © 2024 All Rights Reserved</text>
    </scroll-view>

    <view v-if="showUsernameSheet" class="sheet-mask" @tap="closeUsernameEditor">
      <view class="sheet" @tap.stop>
        <view class="sheet-handle" />
        <text class="sheet-title">修改用户名</text>
        <text class="sheet-desc">用户名修改后 30 天内不可再次修改</text>
        <input
          v-model="usernameDraft"
          class="username-input"
          maxlength="32"
          placeholder="请输入用户名"
          placeholder-class="input-placeholder"
          confirm-type="done"
          @confirm="saveUsername"
        />
        <text class="input-hint">仅支持 6-32 位字母、数字或下划线</text>
        <text v-if="usernameError" class="input-error">{{ usernameError }}</text>
        <view class="sheet-actions">
          <button class="sheet-cancel" @tap="closeUsernameEditor">取消</button>
          <button class="sheet-confirm" :loading="savingUsername" :disabled="savingUsername" @tap="saveUsername">保存</button>
        </view>
      </view>
    </view>

    <view v-if="showEmailSheet" class="sheet-mask" @tap="closeEmailEditor">
      <view class="sheet" @tap.stop>
        <view class="sheet-handle" />
        <text class="sheet-title">修改邮箱</text>
        <text class="sheet-desc">邮箱用于接收通知和账号找回</text>
        <input
          v-model="emailDraft"
          class="username-input"
          maxlength="255"
          placeholder="请输入邮箱地址"
          placeholder-class="input-placeholder"
          confirm-type="done"
          @confirm="saveEmail"
        />
        <text v-if="emailError" class="input-error">{{ emailError }}</text>
        <view class="sheet-actions">
          <button class="sheet-cancel" @tap="closeEmailEditor">取消</button>
          <button class="sheet-confirm" :loading="savingEmail" :disabled="savingEmail" @tap="saveEmail">保存</button>
        </view>
      </view>
    </view>

    <view v-if="showNicknameSheet" class="sheet-mask" @tap="closeNicknameEditor">
      <view class="sheet" @tap.stop>
        <view class="sheet-handle" />
        <text class="sheet-title">修改昵称</text>
        <text class="sheet-desc">昵称将展示在个人主页和评论区</text>
        <input
          v-model="nicknameDraft"
          class="username-input"
          maxlength="50"
          placeholder="请输入昵称"
          placeholder-class="input-placeholder"
          confirm-type="done"
          @confirm="saveNickname"
        />
        <text v-if="nicknameError" class="input-error">{{ nicknameError }}</text>
        <view class="sheet-actions">
          <button class="sheet-cancel" @tap="closeNicknameEditor">取消</button>
          <button class="sheet-confirm" :loading="savingNickname" :disabled="savingNickname" @tap="saveNickname">保存</button>
        </view>
      </view>
    </view>

    <view v-if="showGenderSheet" class="sheet-mask" @tap="closeGenderEditor">
      <view class="sheet" @tap.stop>
        <view class="sheet-handle" />
        <text class="sheet-title">选择性别</text>
        <view class="gender-options">
          <view
            v-for="item in genderOptions"
            :key="item.value"
            class="gender-option"
            :class="{ active: genderDraft === item.value }"
            @tap="genderDraft = item.value"
          >
            <text class="gender-option-text">{{ item.label }}</text>
            <view v-if="genderDraft === item.value" class="gender-check">
              <text class="gender-check-text">✓</text>
            </view>
          </view>
        </view>
        <view class="sheet-actions">
          <button class="sheet-cancel" @tap="closeGenderEditor">取消</button>
          <button class="sheet-confirm" :loading="savingGender" :disabled="savingGender" @tap="saveGender">保存</button>
        </view>
      </view>
    </view>

    <view v-if="showBirthdaySheet" class="sheet-mask" @tap="closeBirthdayEditor">
      <view class="sheet" @tap.stop>
        <view class="sheet-handle" />
        <text class="sheet-title">设置生日</text>
        <text class="sheet-desc">设置后将在个人主页展示</text>
        <picker mode="date" :value="birthdayDraft" :start="'1920-01-01'" :end="todayDateStr" @change="onBirthdayPick">
          <view class="birthday-picker">
            <text class="birthday-picker-text" :class="{ muted: !birthdayDraft }">{{ birthdayDraft || '请选择日期' }}</text>
          </view>
        </picker>
        <view class="sheet-actions">
          <button class="sheet-cancel" @tap="closeBirthdayEditor">取消</button>
          <button class="sheet-confirm" :loading="savingBirthday" :disabled="savingBirthday" @tap="saveBirthday">保存</button>
        </view>
      </view>
    </view>

    <view v-if="showSignatureSheet" class="sheet-mask" @tap="closeSignatureEditor">
      <view class="sheet" @tap.stop>
        <view class="sheet-handle" />
        <text class="sheet-title">个性签名</text>
        <text class="sheet-desc">一句话介绍自己</text>
        <textarea
          v-model="signatureDraft"
          class="signature-textarea"
          maxlength="200"
          placeholder="写点什么吧..."
          placeholder-class="input-placeholder"
        />
        <text class="input-hint">{{ signatureDraft.length }}/200</text>
        <text v-if="signatureError" class="input-error">{{ signatureError }}</text>
        <view class="sheet-actions">
          <button class="sheet-cancel" @tap="closeSignatureEditor">取消</button>
          <button class="sheet-confirm" :loading="savingSignature" :disabled="savingSignature" @tap="saveSignature">保存</button>
        </view>
      </view>
    </view>

    <view v-if="showLogoutSheet" class="sheet-mask" @tap="showLogoutSheet = false">
      <view class="sheet" @tap.stop>
        <view class="sheet-handle" />
        <text class="sheet-title">确认退出登录？</text>
        <text class="sheet-desc">退出后需要重新登录才能使用预约功能</text>
        <view class="sheet-actions">
          <button class="sheet-cancel" @tap="showLogoutSheet = false">取消</button>
          <button class="sheet-confirm danger" :loading="logoutLoading" :disabled="logoutLoading" @tap="confirmLogout">确认退出</button>
        </view>
      </view>
    </view>

    <view v-if="showPhoneBindSheet" class="sheet-mask" @tap="closePhoneBinding">
      <view class="sheet" @tap.stop>
        <view class="sheet-handle" />
        <text class="sheet-title">{{ hasBoundPhone ? '修改手机号' : '绑定手机号' }}</text>
        <text class="sheet-desc">{{ hasBoundPhone ? '手机号修改后 30 天内不可再次修改' : '绑定后可用于账号找回、订单通知和余额安全校验' }}</text>

        <view v-if="hasBoundPhone" class="sms-bind-form">
          <view class="bind-input-row">
            <input
              v-model="bindPhoneForm.phone"
              class="bind-input"
              type="number"
              maxlength="11"
              placeholder="请输入新手机号"
              placeholder-class="input-placeholder"
            />
          </view>
          <view class="bind-input-row code-input-row">
            <input
              v-model="bindPhoneForm.smsCode"
              class="bind-input"
              type="number"
              maxlength="6"
              placeholder="请输入验证码"
              placeholder-class="input-placeholder"
            />
            <button
              class="bind-code-btn"
              :disabled="bindCodeCountdown > 0 || sendingBindCode"
              :loading="sendingBindCode"
              @tap="sendBindSmsCode"
            >
              {{ bindCodeCountdown > 0 ? bindCodeCountdown + 's' : '获取验证码' }}
            </button>
          </view>
        </view>

        <template v-else>
          <button
            class="wechat-bind-btn"
            open-type="getPhoneNumber"
            :loading="bindingWechatPhone"
            :disabled="bindingWechatPhone || bindingBySms"
            @getphonenumber="handleWechatPhoneAuth"
          >
            微信手机号一键绑定
          </button>

          <view v-if="bindError" class="bind-error-box">
            <text class="bind-error-text">{{ bindError }}</text>
          </view>

          <view v-if="showSmsBinding" class="sms-bind-form">
            <view class="bind-input-row">
              <input
                v-model="bindPhoneForm.phone"
                class="bind-input"
                type="number"
                maxlength="11"
                placeholder="请输入手机号"
                placeholder-class="input-placeholder"
              />
            </view>
            <view class="bind-input-row code-input-row">
              <input
                v-model="bindPhoneForm.smsCode"
                class="bind-input"
                type="number"
                maxlength="6"
                placeholder="请输入验证码"
                placeholder-class="input-placeholder"
              />
              <button
                class="bind-code-btn"
                :disabled="bindCodeCountdown > 0 || sendingBindCode"
                :loading="sendingBindCode"
                @tap="sendBindSmsCode"
              >
                {{ bindCodeCountdown > 0 ? bindCodeCountdown + 's' : '获取验证码' }}
              </button>
            </view>
          </view>
        </template>

        <view v-if="bindError" class="bind-error-box">
          <text class="bind-error-text">{{ bindError }}</text>
        </view>

        <view class="sheet-actions">
          <button v-if="!hasBoundPhone" class="sheet-cancel" @tap="showSmsBinding = true">短信绑定</button>
          <button class="sheet-cancel" @tap="closePhoneBinding">取消</button>
          <button
            v-if="hasBoundPhone"
            class="sheet-confirm"
            :loading="bindingBySms"
            :disabled="bindingBySms"
            @tap="submitPhoneChange"
          >
            确认修改
          </button>
          <button
            v-else
            class="sheet-confirm"
            :loading="bindingBySms"
            :disabled="!showSmsBinding || bindingWechatPhone || bindingBySms"
            @tap="submitSmsBinding"
          >
            确认绑定
          </button>
        </view>
      </view>
    </view>

    <view v-if="showWechatBindSheet" class="sheet-mask" @tap="closeWechatBinding">
      <view class="sheet" @tap.stop>
        <view class="sheet-handle" />
        <text class="sheet-title">微信绑定</text>
        <text class="sheet-desc">绑定微信后可使用微信快捷登录</text>
        <button
          class="wechat-bind-btn"
          :loading="bindingWechat"
          :disabled="bindingWechat"
          @tap="submitWechatBind"
        >
          一键绑定微信
        </button>
        <view v-if="bindError" class="bind-error-box">
          <text class="bind-error-text">{{ bindError }}</text>
        </view>
        <view class="sheet-actions">
          <button class="sheet-cancel" @tap="closeWechatBinding">取消</button>
        </view>
      </view>
    </view>

    <view v-if="showPasswordSheet" class="sheet-mask" @tap="closePasswordSheet">
      <view class="sheet" @tap.stop>
        <view class="sheet-handle" />
        <text class="sheet-title">修改密码</text>
        <text class="sheet-desc">密码更新后，其他设备需要重新登录</text>
        <view class="security-form">
          <input v-model="passwordForm.oldPassword" class="security-input" password placeholder="旧密码" placeholder-class="input-placeholder" />
          <input v-model="passwordForm.newPassword" class="security-input" password placeholder="新密码" placeholder-class="input-placeholder" />
          <input v-model="passwordForm.confirmPassword" class="security-input" password placeholder="确认新密码" placeholder-class="input-placeholder" />
        </view>
        <text v-if="passwordError" class="input-error">{{ passwordError }}</text>
        <view class="sheet-actions">
          <button class="sheet-cancel" @tap="closePasswordSheet">取消</button>
          <button class="sheet-confirm" :loading="passwordSubmitting" :disabled="passwordSubmitting" @tap="submitPasswordChange">保存</button>
        </view>
      </view>
    </view>

    <view v-if="showDeactivationSheet" class="sheet-mask" @tap="closeDeactivationSheet">
      <view class="sheet" @tap.stop>
        <view class="sheet-handle" />
        <text class="sheet-title">注销账号</text>
        <text class="sheet-desc">注销后账号将不可登录，历史业务记录会保留用于审计</text>
        <view v-if="deactivationRiskTexts.length" class="risk-list">
          <view v-for="item in deactivationRiskTexts" :key="item" class="risk-item">
            <text class="risk-dot">!</text>
            <text class="risk-text">{{ item }}</text>
          </view>
        </view>
        <view v-else class="deactivation-ready">
          <text class="deactivation-ready-text">当前未发现余额、预约、卡券或待处理支付风险</text>
        </view>
        <text v-if="deactivationError" class="input-error">{{ deactivationError }}</text>
        <view class="sheet-actions">
          <button class="sheet-cancel" @tap="closeDeactivationSheet">取消</button>
          <button class="sheet-confirm danger" :loading="deactivationSubmitting" :disabled="deactivationSubmitting" @tap="confirmDeactivation">确认注销</button>
        </view>
      </view>
    </view>
  </view>
</template>

<script>
import { changePassword, deactivateAccount, getAccountSecuritySummary } from '@/pages-sub/api/accountSecurity'
import { getNotificationPreferences, updateNotificationPreferences } from '@/api/notifications'
import { uploadImage } from '@/pages-sub/api/upload'
import { useUserStore } from '@/store/modules/user'
import { useThemeStore } from '@/store/modules/theme'
import {
  formatDeactivationRiskReasons,
  formatWechatBindingStatus,
  mapAccountSecurityError,
} from '@/pages-sub/utils/accountSecurity'
import { NOTIFICATION_TYPE_CONFIGS, getNotificationPreferenceField } from '@/pages-sub/utils/notificationTypes'
import { ensureLogin } from '@/utils/auth'

const EMAIL_PATTERN = /^[^@\s]+@[^@\s]+\.[^@\s]+$/
const USERNAME_PATTERN = /^[a-zA-Z0-9_]{6,32}$/

export default {
  data() {
    return {
      userStore: useUserStore(),
      themeStore: useThemeStore(),
      notificationTypes: NOTIFICATION_TYPE_CONFIGS,
      notifications: {
        booking: true,
        activity: true,
        report: true,
        arrival: true,
      },
      notificationPreferencesLoading: false,
      savingNotificationPreferenceKey: '',
      cacheSize: '23.6 MB',
      showEmailSheet: false,
      emailDraft: '',
      emailError: '',
      savingEmail: false,
      showUsernameSheet: false,
      usernameDraft: '',
      usernameError: '',
      savingUsername: false,
      showLogoutSheet: false,
      logoutLoading: false,
      showPhoneBindSheet: false,
      showWechatBindSheet: false,
      bindingWechat: false,
      showSmsBinding: false,
      bindingWechatPhone: false,
      bindingBySms: false,
      sendingBindCode: false,
      avatarUploading: false,
      bindCodeCountdown: 0,
      bindCountdownTimer: null,
      bindError: '',
      bindPhoneForm: {
        phone: '',
        smsCode: '',
      },
      securitySummary: {
        phone_bound: false,
        phone_masked: null,
        wechat_bound: false,
        identity_status: 'unverified',
        identity_masked: null,
        account_status: 'active',
        deactivation_blocked: false,
        deactivation_risks: [],
      },
      securityLoading: false,
      showPasswordSheet: false,
      passwordSubmitting: false,
      passwordError: '',
      passwordForm: {
        oldPassword: '',
        newPassword: '',
        confirmPassword: '',
      },
      showDeactivationSheet: false,
      deactivationSubmitting: false,
      deactivationError: '',
      showNicknameSheet: false,
      nicknameDraft: '',
      nicknameError: '',
      savingNickname: false,
      showGenderSheet: false,
      genderDraft: '',
      savingGender: false,
      genderOptions: [
        { label: '男', value: 'male' },
        { label: '女', value: 'female' },
        { label: '保密', value: 'secret' },
      ],
      showBirthdaySheet: false,
      birthdayDraft: '',
      savingBirthday: false,
      showSignatureSheet: false,
      signatureDraft: '',
      signatureError: '',
      savingSignature: false,
    }
  },
  computed: {
    darkMode: {
      get() {
        return this.themeStore.isDark
      },
      set(value) {
        this.themeStore.setMode(value ? 'dark' : 'light')
      },
    },
    displayNickname() {
      return this.userStore.nickname || '学习达人'
    },
    avatarText() {
      return (this.displayNickname || this.userStore.phone || 'U').charAt(0).toUpperCase()
    },
    maskedPhone() {
      const phone = this.userStore.phone || ''
      if (!phone || phone.length < 7) return phone || '未绑定'
      return `${phone.slice(0, 3)}****${phone.slice(-4)}`
    },
    hasBoundPhone() {
      return !!this.userStore.phone
    },
    wechatStatusText() {
      if (this.securityLoading) return '--'
      return formatWechatBindingStatus(this.securitySummary)
    },
    deactivationRiskTexts() {
      return formatDeactivationRiskReasons(this.securitySummary.deactivation_risks)
    },
    displayGender() {
      const gender = this.userStore.gender
      if (!gender) return ''
      const map = { male: '男', female: '女', secret: '保密' }
      return map[gender] || gender
    },
    displayBirthday() {
      return this.userStore.birthday || ''
    },
    displaySignature() {
      return this.userStore.signature || ''
    },
    todayDateStr() {
      const d = new Date()
      const y = d.getFullYear()
      const m = String(d.getMonth() + 1).padStart(2, '0')
      const day = String(d.getDate()).padStart(2, '0')
      return `${y}-${m}-${day}`
    },
  },
  beforeUnmount() {
    this.clearBindCountdown()
  },
  onShow() {
    if (!ensureLogin()) return
    if (this.userStore.isLoggedIn) {
      this.userStore.fetchUserInfo().catch(() => {})
      this.loadNotificationPreferences()
      this.loadAccountSecuritySummary()
    }
  },
  methods: {
    goBack() {
      const pages = getCurrentPages()
      if (pages.length > 1) {
        uni.navigateBack()
      } else {
        uni.switchTab({ url: '/pages/profile/index' })
      }
    },
    showToast(title) {
      uni.showToast({ title, icon: 'none' })
    },
    showUnsupported(title) {
      this.showToast(title)
    },
    openAgreement(type) {
      uni.navigateTo({ url: `/pages-sub/agreement/index?type=${type}` })
    },
    chooseAvatarImage() {
      return new Promise((resolve, reject) => {
        uni.chooseImage({
          count: 1,
          sizeType: ['compressed'],
          sourceType: ['album', 'camera'],
          success: (res) => {
            const filePath = res.tempFilePaths?.[0] || res.tempFiles?.[0]?.path || ''
            resolve(filePath)
          },
          fail: (error) => {
            if (this.isChooseImageCancel(error)) {
              resolve('')
              return
            }
            reject(error)
          },
        })
      })
    },
    isChooseImageCancel(error) {
      const message = error?.errMsg || error?.message || ''
      return message.includes('cancel') || message.includes('取消')
    },
    async handleAvatarTap() {
      if (this.avatarUploading) return

      let filePath = ''
      try {
        filePath = await this.chooseAvatarImage()
      } catch {
        this.showToast('图片选择失败，请重试')
        return
      }
      if (!filePath) return

      this.avatarUploading = true
      let toastTitle = ''
      uni.showLoading({ title: '上传中', mask: true })
      try {
        const result = await uploadImage(filePath, 'avatar')
        try {
          await this.userStore.updateProfile({ avatar: result.url })
          await this.userStore.fetchUserInfo().catch(() => {})
          toastTitle = '头像已更新'
        } catch {
          toastTitle = '头像保存失败，请重试'
        }
      } catch {
        toastTitle = '头像上传失败，请重试'
      } finally {
        this.avatarUploading = false
        uni.hideLoading()
        if (toastTitle) {
          this.showToast(toastTitle)
        }
      }
    },
    async loadNotificationPreferences() {
      if (this.notificationPreferencesLoading) return
      this.notificationPreferencesLoading = true
      try {
        const preferences = await getNotificationPreferences()
        this.applyNotificationPreferences(preferences)
      } catch {
        this.showToast('通知设置加载失败')
      } finally {
        this.notificationPreferencesLoading = false
      }
    },
    async loadAccountSecuritySummary() {
      if (this.securityLoading) return
      this.securityLoading = true
      try {
        this.securitySummary = await getAccountSecuritySummary()
      } catch {
        this.securitySummary = {
          ...this.securitySummary,
          wechat_bound: !!this.userStore.phone,
          identity_status: 'unverified',
          deactivation_risks: [],
          deactivation_blocked: false,
        }
      } finally {
        this.securityLoading = false
      }
    },
    applyNotificationPreferences(preferences = {}) {
      this.notificationTypes.forEach((item) => {
        const field = getNotificationPreferenceField(item.key)
        if (typeof preferences[field] === 'boolean') {
          this.notifications[item.key] = preferences[field]
        }
      })
    },
    buildNotificationPreferencePayload() {
      return this.notificationTypes.reduce((payload, item) => {
        payload[getNotificationPreferenceField(item.key)] = !!this.notifications[item.key]
        return payload
      }, {})
    },
    async toggleNotify(key) {
      if (this.notificationPreferencesLoading || this.savingNotificationPreferenceKey) return
      const previousValue = this.notifications[key]
      this.notifications[key] = !previousValue
      this.savingNotificationPreferenceKey = key
      try {
        const savedPreferences = await updateNotificationPreferences(this.buildNotificationPreferencePayload())
        this.applyNotificationPreferences(savedPreferences)
      } catch {
        this.notifications[key] = previousValue
        this.showToast('通知设置保存失败')
      } finally {
        this.savingNotificationPreferenceKey = ''
      }
    },
    clearCache() {
      this.cacheSize = '0 MB'
      this.showToast('缓存已清除')
    },
    openPhoneBinding() {
      this.bindError = ''
      this.showSmsBinding = false
      this.resetBindForm()
      this.showPhoneBindSheet = true
    },
    openWechatBinding() {
      if (this.securitySummary.wechat_bound) {
        this.showToast('微信已绑定')
        return
      }
      this.bindError = ''
      this.showWechatBindSheet = true
    },
    closeWechatBinding() {
      if (this.bindingWechat) return
      this.showWechatBindSheet = false
      this.bindError = ''
    },
    submitWechatBind() {
      if (this.bindingWechat) return
      this.bindingWechat = true
      this.bindError = ''
      uni.login({
        provider: 'weixin',
        success: async (res) => {
          if (!res.code) {
            this.bindError = '未获取到微信授权凭证，请重试'
            this.bindingWechat = false
            return
          }
          try {
            await this.userStore.bindWechat(res.code)
            this.showWechatBindSheet = false
            this.showToast('微信绑定成功')
            this.loadAccountSecuritySummary()
          } catch (error) {
            this.bindError = error?.detail || error?.message || '微信绑定失败，请稍后重试'
          } finally {
            this.bindingWechat = false
          }
        },
        fail: () => {
          this.bindError = '当前环境不支持微信授权，请在微信中打开'
          this.bindingWechat = false
        },
      })
    },
    closePhoneBinding() {
      if (this.bindingWechatPhone || this.bindingBySms) return
      this.showPhoneBindSheet = false
      this.bindError = ''
      this.showSmsBinding = false
      this.resetBindForm()
    },
    async handleWechatPhoneAuth(event) {
      if (this.bindingWechatPhone || this.bindingBySms) return
      const detail = event?.detail || {}
      const fromWechatSheet = this.showWechatBindSheet
      if (!detail.code) {
        this.bindError = this.mapPhoneBindError(detail, 'wechat')
        if (!fromWechatSheet) this.showSmsBinding = true
        return
      }

      this.bindingWechatPhone = true
      this.bindError = ''
      try {
        await this.userStore.bindWechatPhone(detail.code)
        if (fromWechatSheet) {
          this.showWechatBindSheet = false
          this.bindError = ''
          this.showToast('微信绑定成功')
          this.loadAccountSecuritySummary()
        } else {
          this.onPhoneBindSuccess()
        }
      } catch (error) {
        this.bindError = this.mapPhoneBindError(error, 'wechat')
        if (!fromWechatSheet) this.showSmsBinding = true
      } finally {
        this.bindingWechatPhone = false
      }
    },
    async sendBindSmsCode() {
      if (this.sendingBindCode || this.bindCodeCountdown > 0) return
      const phoneError = this.validateBindPhone()
      if (phoneError) {
        this.bindError = phoneError
        return
      }

      this.sendingBindCode = true
      this.bindError = ''
      try {
        await this.userStore.sendCode(this.bindPhoneForm.phone, '')
        this.showToast('验证码已发送')
        this.startBindCountdown()
      } catch (error) {
        this.bindError = this.mapPhoneBindError(error, 'sms')
      } finally {
        this.sendingBindCode = false
      }
    },
    async submitSmsBinding() {
      if (this.bindingBySms) return
      const phoneError = this.validateBindPhone()
      if (phoneError) {
        this.bindError = phoneError
        return
      }
      if (!/^\d{6}$/.test(this.bindPhoneForm.smsCode)) {
        this.bindError = '请输入 6 位短信验证码'
        return
      }

      this.bindingBySms = true
      this.bindError = ''
      try {
        await this.userStore.bindPhoneBySms(this.bindPhoneForm.phone, this.bindPhoneForm.smsCode)
        this.onPhoneBindSuccess()
      } catch (error) {
        this.bindError = this.mapPhoneBindError(error, 'sms')
      } finally {
        this.bindingBySms = false
      }
    },
    onPhoneBindSuccess() {
      this.showPhoneBindSheet = false
      this.showSmsBinding = false
      this.bindError = ''
      this.resetBindForm()
      this.showToast('手机号绑定成功')
      this.loadAccountSecuritySummary()
    },
    resetBindForm() {
      this.bindPhoneForm.phone = ''
      this.bindPhoneForm.smsCode = ''
      this.bindCodeCountdown = 0
      this.clearBindCountdown()
    },
    validateBindPhone() {
      const phone = this.bindPhoneForm.phone
      if (!phone) return '请输入手机号'
      if (!/^1[3-9]\d{9}$/.test(phone)) return '手机号格式不正确'
      return ''
    },
    startBindCountdown() {
      this.clearBindCountdown()
      this.bindCodeCountdown = 60
      this.bindCountdownTimer = setInterval(() => {
        this.bindCodeCountdown -= 1
        if (this.bindCodeCountdown <= 0) {
          this.clearBindCountdown()
        }
      }, 1000)
    },
    clearBindCountdown() {
      if (this.bindCountdownTimer) {
        clearInterval(this.bindCountdownTimer)
        this.bindCountdownTimer = null
      }
      if (this.bindCodeCountdown < 0) {
        this.bindCodeCountdown = 0
      }
    },
    mapPhoneBindError(error, mode) {
      const detail = typeof error?.detail === 'string' ? error.detail : ''
      const message = error?.errMsg || error?.message || ''
      const text = detail || message

      if (text.includes('getPhoneNumber:fail') || text.includes('deny') || text.includes('cancel') || text.includes('拒绝')) {
        return '未获得微信手机号授权，可使用短信验证码绑定'
      }
      if (text.includes('过期') || text.includes('expired') || text.includes('invalid code') || text.includes('code')) {
        return mode === 'sms' ? '验证码无效或已过期，请重新获取' : '手机号授权已过期，请重试'
      }
      if (text.includes('验证码') || text.includes('sms')) {
        return '验证码无效或已过期，请重新获取'
      }
      if (text.includes('不同') || text.includes('其他微信') || text.includes('wechat_openid')) {
        return '该手机号已绑定其他微信，无法覆盖绑定'
      }
      if (text.includes('资产') || text.includes('余额') || text.includes('订单') || text.includes('优惠券') || text.includes('不能自动合并')) {
        return '当前账号已有资产，暂不能自动合并，请联系门店客服'
      }
      if (text.includes('已存在') || text.includes('已注册') || text.includes('冲突') || text.includes('409')) {
        return '该手机号已存在账号，暂不能直接绑定'
      }
      if (text.includes('登录已过期') || text.includes('401') || text.includes('Unauthorized')) {
        return '登录已过期，请重新登录后绑定'
      }
      return text || '手机号绑定失败，请稍后重试'
    },
    openEmailEditor() {
      this.emailDraft = this.userStore.email || ''
      this.emailError = ''
      this.showEmailSheet = true
    },
    closeEmailEditor() {
      if (this.savingEmail) return
      this.showEmailSheet = false
      this.emailError = ''
    },
    async saveEmail() {
      const email = this.emailDraft.trim()
      if (email && !EMAIL_PATTERN.test(email)) {
        this.emailError = '邮箱格式不正确'
        return
      }
      if (email === (this.userStore.email || '')) {
        this.showEmailSheet = false
        return
      }

      this.savingEmail = true
      this.emailError = ''
      try {
        await this.userStore.updateProfile({ email: email || null })
        this.showEmailSheet = false
        this.showToast('邮箱已更新')
      } catch (error) {
        this.emailError = typeof error?.detail === 'string' ? error.detail : '邮箱保存失败，请重试'
      } finally {
        this.savingEmail = false
      }
    },
    openUsernameEditor() {
      this.usernameDraft = this.userStore.username || ''
      this.usernameError = ''
      this.showUsernameSheet = true
    },
    closeUsernameEditor() {
      if (this.savingUsername) return
      this.showUsernameSheet = false
      this.usernameError = ''
    },
    async saveUsername() {
      const username = this.usernameDraft.trim()
      if (!USERNAME_PATTERN.test(username)) {
        this.usernameError = '仅支持 6-32 位字母、数字或下划线'
        return
      }
      if (username === this.userStore.username) {
        this.showUsernameSheet = false
        return
      }

      this.savingUsername = true
      this.usernameError = ''
      try {
        await this.userStore.updateProfile({ username })
        this.showUsernameSheet = false
        this.showToast('用户名已更新')
      } catch (error) {
        this.usernameError = this.mapUsernameError(error)
      } finally {
        this.savingUsername = false
      }
    },
    mapUsernameError(error) {
      if (error?.retry_after_seconds !== undefined) {
        return `用户名修改冷却中，请在 ${this.formatCooldown(error.retry_after_seconds)} 后再试`
      }
      const detail = typeof error?.detail === 'string' ? error.detail : ''
      if (detail.includes('已被占用') || detail.includes('已存在')) return '该用户名已被占用'
      return detail || '用户名保存失败，请重试'
    },
    async submitPhoneChange() {
      if (this.bindingBySms) return
      const phoneError = this.validateBindPhone()
      if (phoneError) {
        this.bindError = phoneError
        return
      }
      if (!/^\d{6}$/.test(this.bindPhoneForm.smsCode)) {
        this.bindError = '请输入 6 位短信验证码'
        return
      }

      this.bindingBySms = true
      this.bindError = ''
      try {
        await this.userStore.changePhone(this.bindPhoneForm.phone, this.bindPhoneForm.smsCode)
        this.showPhoneBindSheet = false
        this.resetBindForm()
        this.showToast('手机号已更新')
      } catch (error) {
        this.bindError = this.mapPhoneChangeError(error)
      } finally {
        this.bindingBySms = false
      }
    },
    mapPhoneChangeError(error) {
      if (error?.retry_after_seconds !== undefined) {
        return `手机号修改冷却中，请在 ${this.formatCooldown(error.retry_after_seconds)} 后再试`
      }
      const detail = typeof error?.detail === 'string' ? error.detail : ''
      if (detail.includes('验证码')) return '验证码无效或已过期，请重新获取'
      if (detail.includes('已被其他') || detail.includes('已存在')) return '该手机号已被其他账号使用'
      return detail || '手机号修改失败，请稍后重试'
    },
    formatCooldown(secondsValue) {
      const totalMinutes = Math.max(1, Math.ceil(Number(secondsValue || 0) / 60))
      const days = Math.floor(totalMinutes / 1440)
      const hours = Math.floor((totalMinutes % 1440) / 60)
      const minutes = totalMinutes % 60
      if (days > 0 && hours > 0) return `${days} 天 ${hours} 小时`
      if (days > 0) return `${days} 天`
      if (hours > 0 && minutes > 0) return `${hours} 小时 ${minutes} 分钟`
      if (hours > 0) return `${hours} 小时`
      return `${minutes} 分钟`
    },
    async confirmLogout() {
      this.logoutLoading = true
      try {
        await this.userStore.logout()
        this.showLogoutSheet = false
        uni.reLaunch({ url: '/pages-sub/login/login' })
      } finally {
        this.logoutLoading = false
      }
    },
    openPasswordSheet() {
      this.passwordError = ''
      this.passwordForm.oldPassword = ''
      this.passwordForm.newPassword = ''
      this.passwordForm.confirmPassword = ''
      this.showPasswordSheet = true
    },
    closePasswordSheet() {
      if (this.passwordSubmitting) return
      this.showPasswordSheet = false
      this.passwordError = ''
    },
    async submitPasswordChange() {
      if (this.passwordSubmitting) return
      if (!this.passwordForm.oldPassword || !this.passwordForm.newPassword) {
        this.passwordError = '请输入旧密码和新密码'
        return
      }
      if (this.passwordForm.newPassword !== this.passwordForm.confirmPassword) {
        this.passwordError = '两次输入的新密码不一致'
        return
      }
      this.passwordSubmitting = true
      this.passwordError = ''
      try {
        await changePassword({
          old_password: this.passwordForm.oldPassword,
          new_password: this.passwordForm.newPassword,
          confirm_password: this.passwordForm.confirmPassword,
        })
        this.showPasswordSheet = false
        this.showToast('密码已更新')
        this.loadAccountSecuritySummary()
      } catch (error) {
        this.passwordError = mapAccountSecurityError(error, 'password')
      } finally {
        this.passwordSubmitting = false
      }
    },
    openDeactivationSheet() {
      this.deactivationError = ''
      this.showDeactivationSheet = true
      this.loadAccountSecuritySummary()
    },
    closeDeactivationSheet() {
      if (this.deactivationSubmitting) return
      this.showDeactivationSheet = false
      this.deactivationError = ''
    },
    confirmDeactivation() {
      if (this.deactivationSubmitting) return
      if (this.deactivationRiskTexts.length) {
        this.deactivationError = '请先处理阻断事项后再注销'
        return
      }
      uni.showModal({
        title: '确认注销账号？',
        content: '注销后当前账号不可再次登录，是否继续？',
        confirmText: '确认注销',
        confirmColor: '#f87171',
        success: async (res) => {
          if (!res.confirm) return
          await this.submitDeactivation()
        },
      })
    },
    async submitDeactivation() {
      this.deactivationSubmitting = true
      this.deactivationError = ''
      try {
        await deactivateAccount()
        this.userStore.clearLocalSession()
        uni.reLaunch({ url: '/pages-sub/login/login' })
      } catch (error) {
        this.deactivationError = mapAccountSecurityError(error, 'deactivation')
        if (Array.isArray(error?.detail?.risks)) {
          this.securitySummary.deactivation_risks = error.detail.risks
        }
      } finally {
        this.deactivationSubmitting = false
      }
    },
    openNicknameEditor() {
      this.nicknameDraft = this.userStore.nickname || ''
      this.nicknameError = ''
      this.showNicknameSheet = true
    },
    closeNicknameEditor() {
      if (this.savingNickname) return
      this.showNicknameSheet = false
      this.nicknameError = ''
    },
    async saveNickname() {
      const nickname = this.nicknameDraft.trim()
      if (!nickname) {
        this.nicknameError = '昵称不能为空'
        return
      }
      if (nickname === this.userStore.nickname) {
        this.showNicknameSheet = false
        return
      }
      this.savingNickname = true
      this.nicknameError = ''
      try {
        await this.userStore.updateProfile({ nickname })
        this.showNicknameSheet = false
        this.showToast('昵称已更新')
      } catch (error) {
        this.nicknameError = typeof error?.detail === 'string' ? error.detail : '昵称保存失败，请重试'
      } finally {
        this.savingNickname = false
      }
    },
    openGenderEditor() {
      this.genderDraft = this.userStore.gender || ''
      this.showGenderSheet = true
    },
    closeGenderEditor() {
      if (this.savingGender) return
      this.showGenderSheet = false
    },
    async saveGender() {
      if (this.genderDraft === this.userStore.gender) {
        this.showGenderSheet = false
        return
      }
      this.savingGender = true
      try {
        await this.userStore.updateProfile({ gender: this.genderDraft || null })
        this.showGenderSheet = false
        this.showToast('性别已更新')
      } catch {
        this.showToast('性别保存失败，请重试')
      } finally {
        this.savingGender = false
      }
    },
    openBirthdayEditor() {
      this.birthdayDraft = this.userStore.birthday || ''
      this.showBirthdaySheet = true
    },
    closeBirthdayEditor() {
      if (this.savingBirthday) return
      this.showBirthdaySheet = false
    },
    onBirthdayPick(e) {
      this.birthdayDraft = e.detail.value
    },
    async saveBirthday() {
      if (this.birthdayDraft === this.userStore.birthday) {
        this.showBirthdaySheet = false
        return
      }
      this.savingBirthday = true
      try {
        await this.userStore.updateProfile({ birthday: this.birthdayDraft || null })
        this.showBirthdaySheet = false
        this.showToast('生日已更新')
      } catch {
        this.showToast('生日保存失败，请重试')
      } finally {
        this.savingBirthday = false
      }
    },
    openSignatureEditor() {
      this.signatureDraft = this.userStore.signature || ''
      this.signatureError = ''
      this.showSignatureSheet = true
    },
    closeSignatureEditor() {
      if (this.savingSignature) return
      this.showSignatureSheet = false
      this.signatureError = ''
    },
    async saveSignature() {
      const signature = this.signatureDraft.trim()
      if (signature === this.userStore.signature) {
        this.showSignatureSheet = false
        return
      }
      this.savingSignature = true
      this.signatureError = ''
      try {
        await this.userStore.updateProfile({ signature: signature || null })
        this.showSignatureSheet = false
        this.showToast('签名已更新')
      } catch {
        this.showToast('签名保存失败，请重试')
      } finally {
        this.savingSignature = false
      }
    },
  },
}
</script>

<style lang="scss" scoped>
.page {
  min-height: 100vh;
  background: $bg-color;
  color: $text-primary;
}

.nav-bar {
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  z-index: 20;
  height: 96rpx;
  padding: 28rpx 28rpx 0;
  display: flex;
  align-items: center;
  justify-content: space-between;
  background: $surface;
  border-bottom: 1rpx solid $border-color;
}

.nav-back,
.nav-spacer {
  width: 64rpx;
  height: 64rpx;
}

.nav-back {
  display: flex;
  align-items: center;
  justify-content: center;
}

.nav-back-text {
  font-size: 52rpx;
  line-height: 52rpx;
  color: $text-primary;
}

.nav-title {
  font-size: 30rpx;
  font-weight: 700;
  color: $text-primary;
}

.content {
  height: 100vh;
  box-sizing: border-box;
  padding: 120rpx 0 40rpx;
}

.profile-card,
.section-card {
  margin: 24rpx 32rpx 0;
  background: $surface;
  border-radius: 32rpx;
  box-shadow: $shadow-sm;
}

.profile-card {
  display: flex;
  align-items: center;
  padding: 32rpx;
  gap: 24rpx;
}

.avatar-wrap {
  position: relative;
  width: 120rpx;
  height: 120rpx;
  flex-shrink: 0;
}

.avatar-wrap.uploading {
  opacity: 0.72;
  pointer-events: none;
}

.avatar-img,
.avatar-fallback {
  width: 120rpx;
  height: 120rpx;
  border-radius: 60rpx;
}

.avatar-fallback {
  display: flex;
  align-items: center;
  justify-content: center;
  background: linear-gradient(135deg, $primary, $purple);
}

.avatar-text {
  color: $white;
  font-size: 42rpx;
  font-weight: 800;
}

.avatar-camera {
  position: absolute;
  right: -2rpx;
  bottom: -2rpx;
  width: 40rpx;
  height: 40rpx;
  border-radius: 20rpx;
  background: rgba(45, 52, 54, 0.78);
  display: flex;
  align-items: center;
  justify-content: center;
  border: 4rpx solid $surface;
}

.camera-text {
  font-size: 18rpx;
  color: $white;
}

.profile-main {
  flex: 1;
  min-width: 0;
}

.profile-name-row {
  display: flex;
  align-items: center;
  gap: 12rpx;
}

.profile-name {
  max-width: 280rpx;
  font-size: 32rpx;
  font-weight: 800;
  color: $text-primary;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.vip-badge {
  padding: 4rpx 12rpx;
  border-radius: 999rpx;
  background: #facc15;
}

.vip-text {
  font-size: 20rpx;
  font-weight: 700;
  color: #854d0e;
}

.profile-id {
  display: block;
  margin-top: 8rpx;
  font-size: 24rpx;
  color: $text-muted;
}

.edit-icon {
  width: 56rpx;
  height: 56rpx;
  display: flex;
  align-items: center;
  justify-content: center;
}

.edit-icon-text {
  color: $primary;
  font-size: 30rpx;
}

.section-card {
  overflow: hidden;
}

.section-title-wrap {
  padding: 24rpx 32rpx 6rpx;
}

.section-title {
  color: $text-muted;
  font-size: 24rpx;
  font-weight: 700;
}

.simple-row,
.icon-row,
.setting-row {
  min-height: 104rpx;
  padding: 0 32rpx;
  display: flex;
  align-items: center;
  gap: 20rpx;
}

.row-label {
  flex: 1;
  min-width: 0;
  font-size: 28rpx;
  color: $text-primary;
}

.row-value-wrap {
  display: flex;
  align-items: center;
  gap: 12rpx;
  min-width: 0;
}

.row-value {
  font-size: 26rpx;
  color: $text-secondary;
  max-width: 260rpx;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.value-limited {
  max-width: 340rpx;
}

.muted {
  color: $text-muted;
}

.chevron {
  flex-shrink: 0;
  color: $text-muted;
  font-size: 38rpx;
  line-height: 38rpx;
}

.row-icon {
  width: 64rpx;
  height: 64rpx;
  border-radius: 18rpx;
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
}

.row-icon-text {
  font-size: 24rpx;
  font-weight: 700;
}

.orange { background: rgba(249, 115, 22, 0.12); color: #f97316; }
.green { background: rgba(7, 193, 96, 0.1); color: $success; }
.blue { background: rgba(79, 110, 247, 0.1); color: $primary; }
.red { background: rgba(255, 107, 107, 0.12); color: $danger; }
.blue-soft { background: rgba(59, 130, 246, 0.12); color: #3b82f6; }
.purple-soft { background: rgba(139, 92, 246, 0.12); color: #8b5cf6; }
.green-soft { background: rgba(34, 197, 94, 0.12); color: $success; }
.yellow-soft { background: rgba(234, 179, 8, 0.12); color: #eab308; }
.indigo-soft { background: rgba(99, 102, 241, 0.12); color: #6366f1; }
.cyan-soft { background: rgba(6, 182, 212, 0.12); color: #06b6d4; }
.teal-soft { background: rgba(20, 184, 166, 0.12); color: #14b8a6; }
.gray-soft { background: $surface-muted; color: $text-secondary; }
.danger-text { color: $danger; }

.status-pill {
  padding: 4rpx 16rpx;
  border-radius: 999rpx;
}

.status-pill.success {
  background: rgba(34, 197, 94, 0.12);
}

.status-pill.primary {
  background: $primary-light;
}

.status-pill.warning {
  background: rgba(245, 158, 11, 0.14);
}

.status-pill-text {
  font-size: 22rpx;
}

.success-text { color: $success; }
.primary-text { color: $primary; }
.warning-text { color: #f59e0b; }

.setting-copy {
  flex: 1;
  min-width: 0;
  display: flex;
  flex-direction: column;
  gap: 4rpx;
}

.setting-copy .row-label {
  flex: none;
}

.row-desc {
  color: $text-muted;
  font-size: 20rpx;
}

.toggle {
  width: 88rpx;
  height: 52rpx;
  padding: 4rpx;
  border-radius: 26rpx;
  background: $text-muted;
  transition: background 0.2s ease;
  box-sizing: border-box;
}

.toggle.disabled {
  opacity: 0.58;
}

.toggle-dot {
  width: 44rpx;
  height: 44rpx;
  border-radius: 22rpx;
  background: $white;
  box-shadow: 0 2rpx 8rpx rgba(0, 0, 0, 0.16);
  transition: transform 0.2s ease;
}

.toggle.active {
  background: $primary;
}

.toggle.active .toggle-dot {
  transform: translateX(36rpx);
}

.preference-loading {
  display: block;
  padding: 0 32rpx 24rpx 116rpx;
  color: $text-muted;
  font-size: 22rpx;
}

.logout-btn {
  margin: 48rpx 32rpx 24rpx;
  height: 96rpx;
  line-height: 96rpx;
  border-radius: 28rpx;
  color: $danger;
  background: $surface;
  font-size: 28rpx;
  font-weight: 700;
  box-shadow: 0 8rpx 28rpx rgba(225, 112, 85, 0.16);
  border: none;

  &::after {
    border: none;
  }
}

.copyright {
  display: block;
  text-align: center;
  font-size: 20rpx;
  color: $text-muted;
  padding-bottom: 40rpx;
}

.sheet-mask {
  position: fixed;
  inset: 0;
  z-index: 50;
  display: flex;
  align-items: flex-end;
  justify-content: center;
  background: rgba(0, 0, 0, 0.42);
}

.sheet {
  width: 100%;
  padding: 20rpx 40rpx 56rpx;
  border-radius: 40rpx 40rpx 0 0;
  background: $surface;
  box-sizing: border-box;
}

.sheet-handle {
  width: 80rpx;
  height: 8rpx;
  border-radius: 999rpx;
  background: $border-color;
  margin: 0 auto 32rpx;
}

.sheet-title {
  display: block;
  text-align: center;
  font-size: 34rpx;
  line-height: 44rpx;
  font-weight: 800;
  color: $text-primary;
}

.sheet-desc {
  display: block;
  margin-top: 12rpx;
  text-align: center;
  font-size: 26rpx;
  color: $text-secondary;
}

.username-input {
  height: 96rpx;
  margin-top: 36rpx;
  padding: 0 28rpx;
  border-radius: 20rpx;
  background: $surface-muted;
  color: $text-primary;
  font-size: 30rpx;
  box-sizing: border-box;
}

.input-placeholder,
.input-hint {
  color: $text-muted;
}

.input-hint {
  display: block;
  margin-top: 14rpx;
  font-size: 24rpx;
}

.input-error {
  display: block;
  margin-top: 16rpx;
  font-size: 24rpx;
  color: $danger;
}

.wechat-bind-btn {
  height: 92rpx;
  line-height: 92rpx;
  margin-top: 36rpx;
  border-radius: 24rpx;
  background: $success;
  color: $white;
  font-size: 28rpx;
  font-weight: 800;
  border: none;

  &::after {
    border: none;
  }
}

.bind-error-box {
  margin-top: 24rpx;
  padding: 20rpx 24rpx;
  border-radius: 18rpx;
  background: rgba(255, 107, 107, 0.12);
}

.bind-error-text {
  font-size: 24rpx;
  line-height: 34rpx;
  color: $danger;
}

.sms-bind-form {
  margin-top: 28rpx;
}

.security-form {
  margin-top: 28rpx;
  display: flex;
  flex-direction: column;
  gap: 20rpx;
}

.security-input {
  height: 92rpx;
  padding: 0 24rpx;
  border-radius: 20rpx;
  background: $surface-muted;
  color: $text-primary;
  font-size: 28rpx;
  box-sizing: border-box;
}

.risk-list {
  margin-top: 28rpx;
  display: flex;
  flex-direction: column;
  gap: 16rpx;
}

.risk-item {
  display: flex;
  align-items: flex-start;
  gap: 14rpx;
  padding: 18rpx 20rpx;
  border-radius: 18rpx;
  background: rgba(255, 107, 107, 0.12);
}

.risk-dot {
  width: 32rpx;
  height: 32rpx;
  line-height: 32rpx;
  border-radius: 16rpx;
  text-align: center;
  background: $danger;
  color: $white;
  font-size: 22rpx;
  font-weight: 800;
  flex-shrink: 0;
}

.risk-text {
  flex: 1;
  min-width: 0;
  color: $danger;
  font-size: 24rpx;
  line-height: 34rpx;
}

.deactivation-ready {
  margin-top: 28rpx;
  padding: 20rpx 24rpx;
  border-radius: 18rpx;
  background: rgba(34, 197, 94, 0.12);
}

.deactivation-ready-text {
  color: $success;
  font-size: 24rpx;
  line-height: 34rpx;
}

.bind-input-row {
  display: flex;
  align-items: center;
  min-height: 92rpx;
  margin-top: 20rpx;
  padding: 0 24rpx;
  border-radius: 20rpx;
  background: $surface-muted;
  box-sizing: border-box;
}

.code-input-row {
  gap: 18rpx;
}

.bind-input {
  flex: 1;
  min-width: 0;
  height: 92rpx;
  color: $text-primary;
  font-size: 28rpx;
}

.bind-code-btn {
  width: 188rpx;
  height: 68rpx;
  line-height: 68rpx;
  margin: 0;
  padding: 0;
  border-radius: 18rpx;
  background: $primary-light;
  color: $primary;
  font-size: 24rpx;
  font-weight: 700;
  border: none;

  &::after {
    border: none;
  }
}

.sheet-actions {
  display: flex;
  gap: 24rpx;
  margin-top: 40rpx;
}

.sheet-cancel,
.sheet-confirm {
  flex: 1;
  height: 88rpx;
  line-height: 88rpx;
  border-radius: 22rpx;
  font-size: 28rpx;
  font-weight: 700;
  border: none;

  &::after {
    border: none;
  }
}

.sheet-cancel {
  background: $surface-muted;
  color: $text-secondary;
}

.sheet-confirm {
  background: $primary;
  color: $white;
}

.sheet-confirm.danger {
  background: $danger;
}

.press-effect:active {
  transform: scale(0.98);
}

.gender-options {
  display: flex;
  flex-direction: column;
  gap: 16rpx;
  margin-top: 24rpx;
}

.gender-option {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 24rpx 28rpx;
  border-radius: 16rpx;
  background: $surface-muted;
  border: 2rpx solid transparent;
  transition: all 0.2s ease;
}

.gender-option.active {
  background: rgba(79, 110, 247, 0.16);
  border-color: rgba(79, 110, 247, 0.3);
}

.gender-option-text {
  font-size: 28rpx;
  color: $text-primary;
  font-weight: 500;
}

.gender-check {
  width: 36rpx;
  height: 36rpx;
  border-radius: 50%;
  background: $primary;
  display: flex;
  align-items: center;
  justify-content: center;
}

.gender-check-text {
  font-size: 20rpx;
  color: $white;
  font-weight: 700;
}

.birthday-picker {
  margin-top: 24rpx;
  padding: 24rpx 28rpx;
  background: $surface-muted;
  border-radius: 16rpx;
  border: 2rpx solid $border-soft;
}

.birthday-picker-text {
  font-size: 28rpx;
  color: $text-primary;
  font-weight: 500;
}

.birthday-picker-text.muted {
  color: $text-muted;
}

.signature-textarea {
  width: 100%;
  min-height: 160rpx;
  margin-top: 24rpx;
  padding: 20rpx 24rpx;
  background: $surface-muted;
  border-radius: 16rpx;
  border: 2rpx solid $border-soft;
  font-size: 28rpx;
  color: $text-primary;
  line-height: 1.6;
  box-sizing: border-box;
  resize: none;
}
</style>
