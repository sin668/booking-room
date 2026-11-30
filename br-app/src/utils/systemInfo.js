// 微信基础库 2.20.1 起 getSystemInfoSync 拆分为细分接口，新接口不可用时回退旧接口
export function getWindowInfo() {
  return typeof uni.getWindowInfo === 'function' ? uni.getWindowInfo() : uni.getSystemInfoSync()
}

export function getDeviceInfo() {
  return typeof uni.getDeviceInfo === 'function' ? uni.getDeviceInfo() : uni.getSystemInfoSync()
}