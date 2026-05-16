import request from '@/api/request'

export function getCustomerList(params) {
  return request.get('/customer/list', { params })
}

export function getCustomerDetail(id) {
  return request.get('/customer/' + id)
}

export function createCustomer(data) {
  return request.post('/customer', data)
}

export function updateCustomer(id, data) {
  return request.put('/customer/' + id, data)
}

export function deleteCustomer(id) {
  return request.delete('/customer/' + id)
}

export function releaseCustomer(id) {
  return request.post('/customer/' + id + '/release')
}

export function importCustomer(file) {
  const formData = new FormData()
  formData.append('file', file)
  return request.post('/excel/import/customers', formData, {
    headers: { 'Content-Type': 'multipart/form-data' }
  })
}

export function exportCustomer(params) {
  return request.get('/excel/export/customers', { params, responseType: 'blob' })
}
