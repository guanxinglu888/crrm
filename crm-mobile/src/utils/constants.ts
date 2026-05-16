export const CUSTOMER_STATUS = {
  active: {
    label: '活跃',
    color: '#67c23a',
  },
  inactive: {
    label: '休眠',
    color: '#909399',
  },
  sea_pool: {
    label: '公海',
    color: '#e6a23c',
  },
} as const;

export const OPPORTUNITY_STAGES = {
  discovery: {
    label: '需求确认',
    color: '#409eff',
    weight: 0.25,
  },
  proposal: {
    label: '方案报价',
    color: '#67c23a',
    weight: 0.5,
  },
  negotiation: {
    label: '谈判审核',
    color: '#e6a23c',
    weight: 0.75,
  },
  won: {
    label: '已赢单',
    color: '#67c23a',
    weight: 1,
  },
  lost: {
    label: '已输单',
    color: '#f56c6c',
    weight: 0,
  },
} as const;

export const CUSTOMER_LEVELS = {
  A: {
    label: 'A级客户',
    color: '#f56c6c',
  },
  B: {
    label: 'B级客户',
    color: '#e6a23c',
  },
  C: {
    label: 'C级客户',
    color: '#409eff',
  },
  D: {
    label: 'D级客户',
    color: '#909399',
  },
} as const;

export const API_BASE_URL = 'http://10.0.2.2:8089/api';

export const DEFAULT_PAGE_SIZE = 20;
