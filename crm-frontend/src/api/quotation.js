import request from '@/api/request'

export function getQuotationList(params) {
  return request.get('/quotation/list', { params })
}

export function getQuotationDetail(id) {
  return request.get('/quotation/' + id)
}

export function createQuotation(data) {
  return request.post('/quotation', data)
}

export function updateQuotation(id, data) {
  return request.put('/quotation/' + id, data)
}

export function deleteQuotation(id) {
  return request.delete('/quotation/' + id)
}

export function sendQuotation(id) {
  return request.post('/quotation/' + id + '/send')
}

export function acceptQuotation(id) {
  return request.post('/quotation/' + id + '/accept')
}

export function rejectQuotation(id) {
  return request.post('/quotation/' + id + '/reject')
}

export function getQuotationStats() {
  return request.get('/quotation/stats')
}
