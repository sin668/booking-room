// 微信基础库 2.20.1 起 getSystemInfoSync 拆分为细分接口，新接口不可用时回退旧接口
export function getWindowInfo() {
  return typeof uni.getWindowInfo === 'function' ? uni.getWindowInfo() : uni.getSystemInfoSync()
}

export function getDeviceInfo() {
  return typeof uni.getDeviceInfo === 'function' ? uni.getDeviceInfo() : uni.getSystemInfoSync()
}

// 自定义导航栏需避开小程序右上角胶囊，避免分享等入口被遮挡
export function getNavBarMetrics() {
  const info = getWindowInfo()
  const statusBarHeight = info.statusBarHeight || 0
  // #ifdef MP-WEIXIN
  const rect = uni.getMenuButtonBoundingClientRect()
  if (rect && rect.left && rect.top) {
    return {
      statusBarHeight,
      paddingRight: Math.max(12, info.windowWidth - rect.left + 8),
      barHeight: (rect.top - statusBarHeight) * 2 + rect.height,
    }
  }
  // #endif
  // H5 无胶囊，仍预留与胶囊相当的空间，保持与小程序一致的视觉位置
  return {
    statusBarHeight,
    paddingRight: Math.min(100, Math.round(info.windowWidth * 0.26)),
    barHeight: 0,
  }
}