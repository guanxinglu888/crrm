import request from '@/api/request'

export function getDashboard() {
  return request.get('/analytics/dashboard')
}

export function getSalesFunnel() {
  return request.get('/analytics/sales-funnel')
}

export function getCustomerSource() {
  return request.get('/analytics/customer-source')
}

export function getProductSales() {
  return request.get('/analytics/product-sales')
}

export function getMonthlyTrend(params) {
  return request.get('/analytics/monthly-trend', { params })
}
