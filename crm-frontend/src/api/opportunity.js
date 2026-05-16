import request from '@/api/request'

export function getOpportunityList(params) {
  return request.get('/opportunity/list', { params })
}

export function getOpportunityStats() {
  return request.get('/opportunity/stats')
}

export function createOpportunity(data) {
  return request.post('/opportunity/', data)
}

export function updateOpportunity(id, data) {
  return request.put('/opportunity/' + id, data)
}

export function deleteOpportunity(id) {
  return request.delete('/opportunity/' + id)
}
