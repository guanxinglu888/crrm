export const INDUSTRY_OPTIONS = [
  '餐饮业', '零售业', '制造业', '信息技术', '金融业', '教育', '医疗健康',
  '房地产', '建筑业', '交通运输', '物流仓储', '文化体育', '娱乐业',
  '农林业', '采矿业', '电力能源', '水利环境', '批发业', '租赁商务',
  '科学研究', '居民服务', '公共管理', '其他'
]

export const CUSTOMER_LEVEL_OPTIONS = [
  { value: 'A', label: 'A级-重要客户', type: 'danger' },
  { value: 'B', label: 'B级-主要客户', type: 'warning' },
  { value: 'C', label: 'C级-普通客户', type: 'primary' },
  { value: 'D', label: 'D级-潜在客户', type: 'info' }
]

export const LEAD_SOURCE_OPTIONS = [
  '网络推广', '电话咨询', '客户推荐', '展会活动', '合作伙伴',
  '社交媒体', '广告投放', '邮件营销', '公海领取', '手动录入', '其他'
]

export const CONTRACT_STATUS_MAP = {
  0: { label: '草稿', type: 'info' },
  1: { label: '执行中', type: 'primary' },
  2: { label: '已完成', type: 'success' },
  3: { label: '已终止', type: 'danger' }
}

export const QUOTATION_STATUS_MAP = {
  0: { label: '草稿', type: 'info' },
  1: { label: '已发送', type: 'primary' },
  2: { label: '已接受', type: 'success' },
  3: { label: '已拒绝', type: 'danger' },
  4: { label: '已过期', type: 'warning' }
}

export const DELIVERY_STATUS_MAP = {
  0: { label: '待交付', type: 'info' },
  1: { label: '交付中', type: 'primary' },
  2: { label: '已交付', type: 'warning' },
  3: { label: '已验收', type: 'success' }
}

export const LEAD_STATUS_MAP = {
  0: { label: '新建', type: 'info' },
  1: { label: '已联系', type: 'primary' },
  2: { label: '已转化', type: 'success' },
  3: { label: '无效', type: 'danger' }
}

export const OPPORTUNITY_STAGE_MAP = {
  '需求确认': { type: 'primary' },
  '方案报价': { type: 'warning' },
  '谈判审核': { type: 'danger' },
  '赢单': { type: 'success' },
  '输单': { type: 'info' }
}

export const APPROVAL_STATUS_MAP = {
  0: { label: '待审批', type: 'warning' },
  1: { label: '已通过', type: 'success' },
  2: { label: '已拒绝', type: 'danger' },
  3: { label: '已撤回', type: 'info' }
}

export const FOLLOW_UP_STATUS_MAP = {
  0: { label: '待回访', type: 'warning' },
  1: { label: '已回访', type: 'success' },
  2: { label: '已解决', type: 'info' }
}

export const RENEWAL_STATUS_MAP = {
  0: { label: '待续费', type: 'info' },
  1: { label: '续费中', type: 'warning' },
  2: { label: '已完成', type: 'success' },
  3: { label: '已流失', type: 'danger' }
}

export const REMINDER_STATUS_MAP = {
  0: { label: '待提醒', type: 'warning' },
  1: { label: '已提醒', type: 'success' },
  2: { label: '已完成', type: 'info' },
  3: { label: '已忽略', type: 'danger' }
}

export const CUSTOMER_STATUS_MAP = {
  0: { label: '公海', type: 'info' },
  1: { label: '私有', type: 'primary' },
  2: { label: '已成交', type: 'success' },
  3: { label: '已流失', type: 'danger' }
}

export const FOLLOW_UP_TYPE_OPTIONS = ['电话', '上门', '邮件', '微信', '其他']
export const PAYMENT_METHOD_OPTIONS = ['银行转账', '现金', '支票', '其他']
export const CONTRACT_TYPE_OPTIONS = ['销售合同', '采购合同', '服务合同', '其他']
export const DELIVERY_TYPE_OPTIONS = ['软件交付', '硬件发货', '服务交付']

export const DEFAULT_PAGE_SIZE = 20
export const LARGE_PAGE_SIZE = 500
