import request from '@/api/request'

export function getRenewalList(params) {
  return request.get('/renewal/list', { params })
}

export function createRenewal(data) {
  return request.post('/renewal/', data)
}

export function updateRenewal(id, data) {
  return request.put('/renewal/' + id, data)
}

export function deleteRenewal(id) {
  return request.delete('/renewal/' + id)
}

export function renewalToContract(id, data) {
  return request.post('/renewal/' + id + '/to-contract', data)
}
