<template>
  <view class="page" :class="themeClass">
    <view class="nav-bar">
      <view class="nav-back press-effect" @tap="goBack">
        <text class="nav-back-text">‹</text>
      </view>
      <text class="nav-title">{{ doc.title }}</text>
      <view class="nav-spacer" />
    </view>

    <scroll-view scroll-y class="content">
      <view class="doc-card">
        <text class="doc-title">{{ doc.title }}</text>
        <text class="doc-meta">更新日期：{{ doc.updatedAt }}　生效日期：{{ doc.effectiveAt }}</text>

        <view v-for="(section, sectionIndex) in doc.sections" :key="sectionIndex" class="section">
          <text class="section-title">{{ section.heading }}</text>
          <text v-for="(paragraph, paragraphIndex) in section.paragraphs || []" :key="paragraphIndex" class="paragraph">{{ paragraph }}</text>
          <view v-if="section.items && section.items.length" class="item-list">
            <view v-for="(item, itemIndex) in section.items" :key="itemIndex" class="item">
              <text class="item-dot">•</text>
              <text class="item-text">{{ item }}</text>
            </view>
          </view>
        </view>

        <view class="doc-footer">
          <text class="footer-text">去静界运营团队</text>
          <text class="footer-text">如对本{{ doc.type === 'privacy' ? '政策' : '协议' }}有任何疑问，可通过「我的消息」联系在线客服与我们沟通。</text>
        </view>
      </view>
    </scroll-view>
  </view>
</template>

<script>
const UPDATED_AT = '2026年12月11日'

const SERVICE_AGREEMENT = {
  type: 'service',
  title: '用户服务协议',
  updatedAt: UPDATED_AT,
  effectiveAt: UPDATED_AT,
  sections: [
    {
      heading: '一、协议的订立与适用范围',
      paragraphs: [
        '本《用户服务协议》（以下简称“本协议”）由您与去静界（以下简称“我们”或“本平台”）共同订立，适用于您通过微信小程序、H5 页面等我们提供的客户端使用本平台各项服务的全部行为。',
        '在注册、登录或使用本平台服务前，请您仔细阅读并充分理解本协议全部内容，特别是加粗提示的免除或限制责任的条款。您勾选同意、完成注册或实际使用本平台服务，即视为您已阅读并同意受本协议约束。',
        '如您未满十八周岁，请在法定监护人陪同下阅读本协议，并在取得监护人同意后使用本平台服务。',
      ],
    },
    {
      heading: '二、服务内容',
      paragraphs: [
        '本平台是面向学习空间与学习服务的在线预约平台，具体服务包括但不限于：',
      ],
      items: [
        '学习室与自习座位的查询、预约、核销与到店打卡；',
        '固定班课、1 对 1 定制课程等培训课程的浏览、预约与订单管理；',
        '课程视频、学习记录、学习时长与签到积分等学习服务；',
        '钱包充值、卡券、会员权益、优惠活动与订单支付；',
        '学习评价、关注、闲置教材/资料发布等社区功能；',
        '在线客服与站内消息等沟通服务。',
      ],
    },
    {
      heading: '三、账号注册、登录与安全',
      paragraphs: [
        '您可以使用手机号及短信验证码注册和登录本平台，也可以通过微信授权登录，或在已登录状态下绑定微信账号。您应保证注册时提供的信息真实、准确、完整，并及时更新。',
        '您的账号仅限本人使用，不得出借、转让、出租或售卖。您应妥善保管账号、密码及验证码，因您保管不善导致的损失由您自行承担。',
        '如发现账号被他人非法使用或存在安全漏洞，请立即通过在线客服通知我们，我们将在合理时间内采取必要措施。',
      ],
    },
    {
      heading: '四、用户信息与个人信息保护',
      paragraphs: [
        '我们重视您的个人信息保护，并将按照《去静界隐私政策》收集、使用、存储和保护您的个人信息。请您在使用服务前仔细阅读该政策。',
        '为完成实名认证、学习资质认证等服务，您可能需要提供真实姓名、身份证件号码、学历或在职资质材料等信息。此类信息属于敏感个人信息，我们会在取得您的单独同意后处理，并采取加密等保护措施。',
      ],
    },
    {
      heading: '五、预约、支付、退款与卡券规则',
      paragraphs: [
        '您应按照页面展示的时间、地点、人数及使用规则进行预约。预约成功后请按时到店，并通过学习码或核销流程完成使用。',
        '课程及服务价格以订单确认页展示为准。您可以选择钱包余额或微信支付完成付款。支付成功后订单生效，具体退款条件以对应课程或服务页面的说明为准。',
        '卡券、积分与会员权益可能存在有效期、适用范围、使用门槛及不可叠加等限制，具体以卡券及活动规则为准。',
        '对于恶意占座、频繁取消、虚假预约等行为，我们有权视情节采取限制预约、冻结账号等措施。',
      ],
    },
    {
      heading: '六、用户行为规范',
      paragraphs: ['您在使用本平台服务时，应遵守法律法规及公序良俗，不得实施下列行为：'],
      items: [
        '发布、传播违法违规、淫秽色情、暴力恐怖、赌博诈骗、侵犯他人权益或违背公序良俗的信息；',
        '冒用他人身份、伪造认证材料，或以不正当方式获取积分、卡券、优惠及其他权益；',
        '干扰、破坏本平台正常运行，或利用技术手段批量注册、恶意刷单、爬取数据；',
        '侵害他人知识产权、隐私权、名誉权等合法权益；',
        '其他违反法律法规或本协议约定的行为。',
      ],
    },
    {
      heading: '七、用户内容与知识产权',
      paragraphs: [
        '您在本平台发布的评价、图片、文字等内容应保证合法合规且不侵犯他人权利。您授予我们在提供服务和宣传推广所必需的范围内免费使用上述内容的权利。',
        '本平台的软件、页面设计、商标、标识、文字、图片等内容的知识产权归我们或相关权利人所有。未经书面许可，任何单位和个人不得复制、修改、传播或用于商业用途。',
      ],
    },
    {
      heading: '八、第三方服务',
      paragraphs: [
        '本平台的部分功能由第三方提供，包括微信登录与微信支付、腾讯云即时通信、短信验证、定位与地图导航等服务。您在使用相关功能时，还应遵守对应第三方的服务协议与隐私规则。',
      ],
    },
    {
      heading: '九、服务的变更、中断与终止',
      paragraphs: [
        '我们可能根据业务发展调整服务内容、功能或收费方式，并通过页面公告、站内消息等合理方式通知您。',
        '因系统维护、升级或不可抗力等原因导致服务中断的，我们将尽力缩短中断时间。对于非因我们故意或重大过失造成的损失，我们不承担责任。',
        '您可以按照平台指引申请注销账号。账号注销后，除法律法规另有规定外，我们将删除或匿名化处理您的个人信息，相关权益将无法恢复。',
      ],
    },
    {
      heading: '十、免责声明与责任限制',
      paragraphs: [
        '本平台主要提供信息展示与预约撮合服务。课程、场地及线下服务的实际提供方可能为合作门店或授课教师，我们会尽合理努力审核合作方资质，但不对其独立行为承担超出法律规定范围的责任。',
        '在法律允许的最大范围内，我们对因网络故障、设备故障、第三方服务异常或不可抗力导致的间接损失不承担责任。本条不排除依法应由我们承担的责任。',
      ],
    },
    {
      heading: '十一、未成年人保护',
      paragraphs: [
        '我们高度重视未成年人保护。未成年人使用本平台服务应取得监护人同意，涉及付费、认证等服务应由监护人协助完成。',
        '如监护人发现未成年人未经同意使用本平台或提供了个人信息，可通过在线客服联系我们，我们将依法协助处理。',
      ],
    },
    {
      heading: '十二、通知与送达',
      paragraphs: [
        '我们可通过页面公告、站内消息、短信或微信服务通知等方式向您发送服务相关通知。该等通知自发送之日视为送达。',
      ],
    },
    {
      heading: '十三、法律适用与争议解决',
      paragraphs: [
        '本协议的订立、履行与解释适用中华人民共和国法律。因本协议产生的争议，双方应友好协商解决；协商不成的，任何一方可向本平台运营方所在地有管辖权的人民法院提起诉讼。',
      ],
    },
    {
      heading: '十四、其他',
      paragraphs: [
        '本协议部分条款无效或不可执行的，不影响其他条款的效力。我们未行使或延迟行使本协议项下任何权利，不构成对该权利的放弃。',
        '我们可能根据法律法规或业务变化更新本协议，更新后的协议将在本页面公布。若您继续使用本平台服务，即视为同意更新后的协议。',
      ],
    },
  ],
}

const PRIVACY_POLICY = {
  type: 'privacy',
  title: '隐私政策',
  updatedAt: UPDATED_AT,
  effectiveAt: UPDATED_AT,
  sections: [
    {
      heading: '引言',
      paragraphs: [
        '去静界（以下简称“我们”）深知个人信息对您的重要性，并会尽全力保护您的个人信息安全可靠。本《隐私政策》说明我们在您使用去静界小程序及相关服务时，如何收集、使用、存储、共享和保护您的个人信息，以及您所享有的权利。',
        '请您在使用本平台服务前仔细阅读本政策。您勾选同意或实际使用相关服务，即表示您已理解并同意本政策。本政策与微信小程序后台公示的《用户隐私保护指引》保持一致。',
      ],
    },
    {
      heading: '一、我们收集的信息',
      paragraphs: ['为实现具体业务功能，我们仅收集实现该功能所必需的信息：'],
      items: [
        '账号信息：手机号、短信验证码、密码（加密存储）、用户名、昵称、头像、性别、生日、邮箱、个性签名；',
        '第三方账号信息：微信登录凭证及用于识别账号唯一性的标识（如 OpenID、UnionID）、微信绑定状态；',
        '实名与资质信息：真实姓名、身份证件号码、学历信息、教师资格证号及认证材料图片；',
        '位置信息：经您授权后的经纬度坐标（用于计算与学习室的距离、排序和导航）；',
        '媒体信息：您主动选择或拍摄的头像、认证材料、评价图片、闲置发布图片及聊天中的图片/视频；',
        '语音信息：您在在线客服或站内聊天中主动录制的语音消息；',
        '交易信息：订单、预约记录、充值记录、卡券、积分、支付状态与支付流水号；',
        '服务使用信息：学习记录、学习时长、签到、关注、评价、浏览与操作日志；',
        '设备与日志信息：设备型号、操作系统版本、网络类型、IP 地址、访问时间及异常日志，用于保障服务安全与稳定。',
      ],
    },
    {
      heading: '二、系统权限调用说明',
      paragraphs: ['在您使用特定功能时，我们会在您授权后调用以下系统权限。您可以在微信或手机系统设置中随时关闭授权，关闭后对应功能将无法使用，但不影响其他功能：'],
      items: [
        '位置权限（scope.userLocation）：用于展示附近学习室、计算距离及在地图中导航，仅在您使用相关功能时申请；',
        '相机/相册权限：用于拍摄或选择头像、认证材料、评价图片、闲置图片及聊天图片/视频，仅在您主动上传时调用；',
        '麦克风权限（scope.record）：用于录制在线客服或聊天语音消息，仅在您主动录音时调用；',
        '剪贴板权限：用于在您主动点击复制时写入订单号、学习码或分享信息，我们不会读取剪贴板中的其他内容；',
        '微信登录与支付能力：用于账号登录、微信绑定及微信支付，不会获取您的好友列表或通讯录。',
      ],
    },
    {
      heading: '三、我们如何使用信息',
      paragraphs: ['我们将出于以下目的使用您的个人信息：'],
      items: [
        '完成账号注册、登录、微信绑定、手机号绑定与密码找回；',
        '提供学习室与课程预约、座位选择、核销、签到、学习记录与视频服务；',
        '完成订单创建、支付、退款、钱包充值、卡券与会员权益发放；',
        '提供实名认证、学历认证与教师认证审核；',
        '展示附近学习室距离、提供地图导航与到店打卡提醒；',
        '处理评价、关注、闲置发布与在线客服沟通；',
        '进行安全风控、异常排查、反作弊与服务质量改进；',
        '在取得您同意或法律法规允许的范围内向您发送服务通知与活动信息。',
      ],
    },
    {
      heading: '四、信息的共享、转让与公开披露',
      paragraphs: [
        '我们不会向第三方出售您的个人信息。在下列情形下，我们可能共享必要信息：',
      ],
      items: [
        '支付服务：向微信支付提供完成交易所必需的订单与支付信息；',
        '通信服务：使用腾讯云即时通信能力传输您的聊天消息，使用短信服务商发送验证码与通知；',
        '定位与地图服务：在您授权后向定位及地图服务提供位置信息以完成距离计算与导航；',
        '认证审核：为完成实名、学历或教师认证，向审核服务方提供您提交的认证材料；',
        '合作门店：为完成预约与核销，向您所选门店提供必要的订单与预约信息；',
        '法律法规要求：根据法律法规、司法或行政机关的强制性要求进行提供。',
      ],
    },
    {
      heading: '五、第三方 SDK 与外部服务',
      paragraphs: [
        '本平台使用了微信小程序基础能力、微信支付、腾讯云即时通信（TUIKit）、地图与定位等第三方服务。上述服务可能依据其各自的隐私政策处理必要信息，我们建议您同时阅读相关第三方的隐私条款。',
      ],
    },
    {
      heading: '六、信息的存储与保护',
      paragraphs: [
        '您的个人信息存储于中华人民共和国境内的服务器。我们仅在实现本政策所述目的所必需的期限和法律法规要求的期限内保留您的信息，超出期限后将删除或匿名化处理。',
        '我们采取加密传输、访问控制、权限最小化、日志审计等安全措施保护您的信息。互联网环境并非绝对安全，如发生个人信息安全事件，我们将按照法律法规要求及时告知您并向主管部门报告。',
      ],
    },
    {
      heading: '七、您的权利',
      paragraphs: ['在法律法规允许的范围内，您对个人信息享有以下权利：'],
      items: [
        '查阅与复制：您可在「设置」中查看和修改个人资料；',
        '更正与补充：如信息有误，您可在「设置-个人资料」中自行更正；',
        '删除：您可申请删除特定信息，或注销账号以删除相关个人信息；',
        '撤回授权：您可在微信或手机系统设置中关闭位置、相机、麦克风等授权；',
        '注销账号：您可在「设置-账号与安全-注销账号」中申请注销，法律法规另有规定的除外。',
      ],
    },
    {
      heading: '八、未成年人保护',
      paragraphs: [
        '我们非常重视未成年人个人信息保护。若您是未满十四周岁的儿童，请在监护人陪同下阅读本政策，并在取得监护人同意后使用本平台服务。如我们发现在未取得监护人同意的情况下收集了儿童个人信息，将依法尽快删除。',
      ],
    },
    {
      heading: '九、本政策的更新',
      paragraphs: [
        '我们可能根据法律法规变化或业务调整更新本政策。更新后的政策将在本页面公布并标注更新日期。对于重大变更，我们会通过页面提示、站内消息等显著方式通知您。',
      ],
    },
    {
      heading: '十、如何联系我们',
      paragraphs: [
        '如您对本政策或个人信息处理有任何疑问、意见或投诉，可通过「我的消息」联系在线客服，我们将在十五个工作日内予以答复。',
        '如您认为我们的个人信息处理行为损害了您的合法权益，您也可以向网信、市场监管等主管部门投诉或举报。',
      ],
    },
  ],
}

export default {
  data() {
    return {
      docType: 'service',
    }
  },
  computed: {
    doc() {
      return this.docType === 'privacy' ? PRIVACY_POLICY : SERVICE_AGREEMENT
    },
  },
  onLoad(options) {
    this.docType = options?.type === 'privacy' ? 'privacy' : 'service'
    uni.setNavigationBarTitle({ title: this.doc.title })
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
  },
}
</script>

<style lang="scss" scoped>
.page {
  min-height: 100vh;
  background: $bg-color;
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
  padding: 140rpx 24rpx 48rpx;
}

.doc-card {
  padding: 36rpx 32rpx 40rpx;
  background: $surface;
  border-radius: 28rpx;
  box-shadow: $shadow-sm;
}

.doc-title {
  display: block;
  font-size: 40rpx;
  font-weight: 700;
  color: $text-primary;
}

.doc-meta {
  display: block;
  margin-top: 12rpx;
  font-size: 24rpx;
  color: $text-muted;
}

.section {
  margin-top: 36rpx;
}

.section-title {
  display: block;
  font-size: 30rpx;
  font-weight: 600;
  color: $text-primary;
  line-height: 1.5;
}

.paragraph {
  display: block;
  margin-top: 14rpx;
  font-size: 27rpx;
  line-height: 1.8;
  color: $text-secondary;
  word-break: break-all;
}

.item-list {
  margin-top: 8rpx;
}

.item {
  display: flex;
  align-items: flex-start;
  margin-top: 10rpx;
}

.item-dot {
  flex-shrink: 0;
  margin-right: 10rpx;
  font-size: 27rpx;
  line-height: 1.8;
  color: $text-secondary;
}

.item-text {
  flex: 1;
  font-size: 27rpx;
  line-height: 1.8;
  color: $text-secondary;
  word-break: break-all;
}

.doc-footer {
  margin-top: 48rpx;
  padding-top: 24rpx;
  border-top: 1rpx solid $border-color;
}

.footer-text {
  display: block;
  margin-top: 8rpx;
  font-size: 24rpx;
  line-height: 1.7;
  color: $text-muted;
}

.press-effect:active {
  opacity: 0.7;
}
</style>
