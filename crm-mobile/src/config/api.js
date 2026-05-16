// API 配置文件
// Android 模拟器使用 10.0.2.2 访问主机
// 真实设备请使用电脑的实际 IP 地址
const API_BASE_URL = __DEV__
  ? 'http://10.0.2.2:8089'
  : 'http://your-production-server.com:8089';

export default API_BASE_URL;

// 统一API路径配置
export const API_PATHS = {
  // 线索管理
  LEAD_LIST: '/lead/list',
  LEAD_CREATE: '/lead/create',
  LEAD_DETAIL: '/lead/detail',
  LEAD_UPDATE: '/lead/update',

  // 商机管理
  OPPORTUNITY_LIST: '/opportunity/list',
  OPPORTUNITY_CREATE: '/opportunity/create',
  OPPORTUNITY_DETAIL: '/opportunity/detail',

  // 客户管理
  CUSTOMER_LIST: '/customer/list',
  CUSTOMER_DETAIL: '/customer/detail',
  CUSTOMER_CREATE: '/customer/create',

  // 合同管理
  CONTRACT_LIST: '/contract/list',
  CONTRACT_CREATE: '/contract/create',
  CONTRACT_DETAIL: '/contract/detail',

  // 交付管理
  DELIVERY_LIST: '/delivery/list',
  DELIVERY_CREATE: '/delivery/create',

  // 回访管理
  FOLLOWUP_LIST: '/follow-up/list',
  FOLLOWUP_CREATE: '/followup',

  // 续费管理
  RENEWAL_LIST: '/renewal/list',
  RENEWAL_CREATE: '/renewal/create',

  // 报价管理
  QUOTATION_LIST: '/quotation/list',
  QUOTATION_CREATE: '/quotation/create',
  QUOTATION_DETAIL: '/quotation/detail',

  // 仪表盘
  DASHBOARD_STATS: '/dashboard/stats',
  DASHBOARD_ACTIVITIES: '/dashboard/activities',

  // 用户认证
  LOGIN: '/auth/login',
  LOGOUT: '/auth/logout',
  PROFILE: '/user/profile',
};
