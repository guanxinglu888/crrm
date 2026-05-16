import request from '@/api/request'

export function getFollowUpList(params) {
  return request.get('/follow-up/list', { params })
}

export function createFollowUp(data) {
  return request.post('/follow-up/', data)
}

export function updateFollowUp(id, data) {
  return request.put('/follow-up/' + id, data)
}

export function deleteFollowUp(id) {
  return request.delete('/follow-up/' + id)
}
