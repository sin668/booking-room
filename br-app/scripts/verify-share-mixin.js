const fs = require('fs')
const path = require('path')
const { transformSync } = require('esbuild')

function loadShareMixin() {
  const source = fs.readFileSync(path.join(__dirname, '../src/utils/share.js'), 'utf8')
  const { code } = transformSync(source, { loader: 'js', format: 'cjs', target: 'node18' })
  const module = { exports: {} }
  new Function('module', 'exports', 'getCurrentPages', code)(module, module.exports, () => [state.page])
  return module.exports.default
}

const state = { page: null, hooks: null }
const shareMixin = loadShareMixin()

function createPage({ own, shareConfig }) {
  const hooks = { onShareAppMessage: [], onShareTimeline: [] }
  const vm = {
    $options: {},
    $callHook(name, arg) {
      let result
      for (const fn of hooks[name]) result = fn.call(vm, arg)
      return result
    },
  }
  const page = {
    route: 'pages/booking/detail',
    data: { _shareConfig: shareConfig || {} },
    // uni-app 注入的页面钩子包装器：再次进入 Vue 钩子链
    onShareAppMessage: () => vm.$callHook('onShareAppMessage'),
    onShareTimeline: () => vm.$callHook('onShareTimeline'),
  }
  hooks.onShareAppMessage.push(shareMixin.onShareAppMessage)
  hooks.onShareTimeline.push(shareMixin.onShareTimeline)
  if (own) {
    vm.$options.onShareAppMessage = own.onShareAppMessage
    vm.$options.onShareTimeline = own.onShareTimeline
    hooks.onShareAppMessage.push(own.onShareAppMessage)
    hooks.onShareTimeline.push(own.onShareTimeline)
  } else {
    // 无页面钩子时，Vue 合并结果就是混入函数本身
    vm.$options.onShareAppMessage = shareMixin.onShareAppMessage
    vm.$options.onShareTimeline = shareMixin.onShareTimeline
  }
  state.page = page
  state.hooks = hooks
  return page
}

function assert(condition, message) {
  if (!condition) {
    console.error(`FAIL: ${message}`)
    process.exit(1)
  }
}

// 1. 页面自定义钩子：应返回页面配置，且不能栈溢出
const pageWithOwn = createPage({
  shareConfig: { title: '不应使用的配置' },
  own: {
    onShareAppMessage() {
      return { title: '门店名｜去静界', path: '/pages/booking/detail?room_id=1' }
    },
    onShareTimeline() {
      return { title: '门店名｜去静界', query: 'room_id=1' }
    },
  },
})
const friendResult = pageWithOwn.onShareAppMessage()
assert(friendResult.title === '门店名｜去静界', '页面 onShareAppMessage 应优先生效')
assert(friendResult.path === '/pages/booking/detail?room_id=1', '页面分享路径应保留 room_id')
const timelineResult = pageWithOwn.onShareTimeline()
assert(timelineResult.query === 'room_id=1', '页面 onShareTimeline 应优先生效')

// 2. 页面无自定义钩子：使用 _shareConfig，且混入不会调用自身
const pageWithoutOwn = createPage({
  shareConfig: { title: '_shareConfig 标题', path: '/pages/training/course-detail?course_id=2' },
})
const defaultResult = pageWithoutOwn.onShareAppMessage()
assert(defaultResult.title === '_shareConfig 标题', '无页面钩子时应使用 _shareConfig')
assert(defaultResult.path === '/pages/training/course-detail?course_id=2', '_shareConfig 路径应生效')
const defaultTimeline = pageWithoutOwn.onShareTimeline()
assert(defaultTimeline.query === 'from=timeline', '朋友圈默认 query 应保留')

console.log('share mixin 验证通过：页面钩子优先、_shareConfig 兜底，未出现递归')
