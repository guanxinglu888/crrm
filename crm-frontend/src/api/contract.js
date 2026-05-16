import request from '@/api/request'

export function getContractList(params) {
  return request.get('/contract/list', { params })
}

export function getContractStats() {
  return request.get('/contract/stats')
}

export function getContractDetail(id) {
  return request.get('/contract/' + id)
}

export function createContract(data) {
  return request.post('/contract/', data)
}

export function updateContract(id, data) {
  return request.put('/contract/' + id, data)
}

export function updateContractStatus(id, data) {
  return request.put('/contract/' + id + '/status', data)
}

export function deleteContract(id) {
  return request.delete('/contract/' + id)
}

export function getContractPayments(contractId) {
  return request.get('/contract/' + contractId + '/payments')
}

export function createContractPayment(contractId, data) {
  return request.post('/contract/' + contractId + '/payment', data)
}

export function updateContractPayment(paymentId, data) {
  return request.put('/contract/payment/' + paymentId, data)
}

export function deleteContractPayment(paymentId) {
  return request.delete('/contract/payment/' + paymentId)
}
