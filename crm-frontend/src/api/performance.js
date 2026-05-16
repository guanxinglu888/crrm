import request from '@/api/request'

export function getPerformanceList(params) {
  return request.get('/performance/list', { params })
}

export function getCostProfitList(params) {
  return request.get('/cost-profit/list', { params })
}

export function createCostProfit(data) {
  return request.post('/cost-profit/', data)
}

export function updateCostProfit(id, data) {
  return request.put('/cost-profit/' + id, data)
}

export function deleteCostProfit(id) {
  return request.delete('/cost-profit/' + id)
}
