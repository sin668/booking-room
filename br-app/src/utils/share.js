// utils/share.js - 增强版

/**
 * 在页面中动态设置分享内容的方式：
 *
 * 方式一：在页面 onLoad 中设置
 * this._shareConfig = {
 *     title: '动态标题',
 *     path: '/pages/index/index',
 *     imageUrl: '/static/share.png'
 * }
 *
 * 方式二：通过页面 data 返回
 * data() {
 *     return {
 *         _shareConfig: {
 *             title: '标题',
 *             path: '/pages/index/index'
 *         }
 *     }
 * }
 */

function defaultShareAppMessage() {
    const pages = getCurrentPages()
    const currentPage = pages[pages.length - 1]

    // 从页面数据中获取自定义配置
    const shareConfig = currentPage?.data?._shareConfig || {}
    const route = currentPage?.route || 'pages/index/index'

    return {
        title: shareConfig.title || '默认分享标题',
        path: shareConfig.path || `/${route}`,
        imageUrl: shareConfig.imageUrl || '/static/share.png',
        // 自定义参数
        ...(shareConfig.extra || {})
    }
}

function defaultShareTimeline() {
    const pages = getCurrentPages()
    const currentPage = pages[pages.length - 1]
    const shareConfig = currentPage?.data?._shareConfig || {}

    return {
        title: shareConfig.title || '默认分享标题',
        query: shareConfig.query || 'from=timeline',
        imageUrl: shareConfig.imageUrl || '/static/share.png'
    }
}

// 小程序页面实例上的分享钩子是 uni-app 注入的 $callHook 包装器，
// 直接调用会重新进入钩子链造成无限递归；只有 $options 中的原始实现才可安全委托。
function ownPageHook(vm, name) {
    const hook = vm.$options && vm.$options[name]
    return typeof hook === 'function' && !hook.__shareMixin ? hook : null
}

const shareMixin = {
    // 发送给朋友：页面直接定义 > 页面 _shareConfig > 全局默认
    onShareAppMessage() {
        const own = ownPageHook(this, 'onShareAppMessage')
        return own ? own.call(this) : defaultShareAppMessage.call(this)
    },

    // 分享到朋友圈：页面直接定义 > 页面 _shareConfig > 全局默认
    onShareTimeline() {
        const own = ownPageHook(this, 'onShareTimeline')
        return own ? own.call(this) : defaultShareTimeline.call(this)
    }
}

shareMixin.onShareAppMessage.__shareMixin = true
shareMixin.onShareTimeline.__shareMixin = true

export default shareMixin
