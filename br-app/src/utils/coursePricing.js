import { formatMoney } from '@/utils/formatters'

export function money(value) {
  return formatMoney(value)
}

export function isVideoBooking(bookingType) {
  return bookingType === 'video'
}

export function getUnitPrice(courseInfo = {}, bookingType = 'fixed') {
  return bookingType === 'custom' ? courseInfo.custom_price : courseInfo.price
}

export function getFullPackagePrice(courseInfo = {}, bookingType = 'fixed') {
  return bookingType === 'fixed'
    ? courseInfo.full_package_price
    : courseInfo.full_custom_price
}

export function getSelectedLessons(lessons = [], selectedIds = []) {
  return lessons.filter(lesson => selectedIds.includes(lesson.id))
}

/**
 * 计算券前金额与实付金额，口径与 br-server course_booking_service 保持一致：
 * - 线上视频：按所选课时 price 累加，试听课时不计费，不参与全套优惠
 * - 固定班课/1V1：按课时单价或全套价计算，试听课时不计费
 * 优惠券与积分在券前金额之后依次扣减。
 */
export function computePriceSummary({
  courseInfo = {},
  lessons = [],
  selectedIds = [],
  bookingType = 'fixed',
  isFullPackage = false,
  couponDiscount = 0,
  pointsDiscount = 0,
}) {
  const selectedNonFree = getSelectedLessons(lessons, selectedIds).filter(
    lesson => !lesson.is_free_preview
  )

  let originalPrice
  let discountAmount = '0.00'
  let payableBeforePoints

  if (isVideoBooking(bookingType)) {
    const sum = selectedNonFree.reduce(
      (total, lesson) => total + (Number(lesson.price) || 0),
      0
    )
    originalPrice = money(sum)
    payableBeforePoints = Math.max(0, sum - (Number(couponDiscount) || 0))
  } else {
    const unitPrice = Number(getUnitPrice(courseInfo, bookingType)) || 0
    const fullPackagePrice = Number(getFullPackagePrice(courseInfo, bookingType)) || 0
    const standardTotal = selectedNonFree.length * unitPrice
    originalPrice = money(standardTotal)

    if (isFullPackage && fullPackagePrice) {
      discountAmount = money(Math.max(0, standardTotal - fullPackagePrice))
      payableBeforePoints = Math.max(0, fullPackagePrice - (Number(couponDiscount) || 0))
    } else {
      payableBeforePoints = Math.max(0, standardTotal - (Number(couponDiscount) || 0))
    }
  }

  return {
    originalPrice,
    discountAmount,
    couponDiscount,
    totalPrice: money(Math.max(0, payableBeforePoints - (Number(pointsDiscount) || 0))),
  }
}

export function computePriceLabel({
  lessons = [],
  selectedIds = [],
  bookingType = 'fixed',
  isFullPackage = false,
  courseInfo = {},
}) {
  const selectedNonFree = getSelectedLessons(lessons, selectedIds).filter(
    lesson => !lesson.is_free_preview
  )

  if (isVideoBooking(bookingType)) {
    return `课时费用（${selectedNonFree.length}节）`
  }

  const unitPrice = getUnitPrice(courseInfo, bookingType)
  if (isFullPackage && getFullPackagePrice(courseInfo, bookingType)) {
    return `全套课时（${lessons.length}课时，${selectedNonFree.length}节计费）`
  }

  const freeCount = selectedIds.length - selectedNonFree.length
  let label = `课程费（${selectedNonFree.length}课时 × ¥${unitPrice}）`
  if (freeCount > 0) {
    label = `课程费（${selectedNonFree.length}课时 × ¥${unitPrice}，${freeCount}节试听免费）`
  }
  return label
}

export function computeFullPackageSaveAmount({ courseInfo = {}, lessons = [], bookingType = 'fixed' }) {
  const fullPackagePrice = Number(getFullPackagePrice(courseInfo, bookingType)) || 0
  if (!fullPackagePrice) return '0.00'
  const unitPrice = Number(getUnitPrice(courseInfo, bookingType)) || 0
  const save = lessons.length * unitPrice - fullPackagePrice
  return money(save > 0 ? save : 0)
}
