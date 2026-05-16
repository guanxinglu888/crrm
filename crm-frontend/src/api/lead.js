import request from '@/api/request'

export function getLeadList(params) {
  return request.get('/lead/list', { params })
}

export function createLead(data) {
  return request.post('/lead/', data)
}

export function updateLead(id, data) {
  return request.put('/lead/' + id, data)
}

export function deleteLead(id) {
  return request.delete('/lead/' + id)
}

export function convertLead(id) {
  return request.post('/lead/' + id + '/convert')
}
