import request from '@/api/request'

export function importCustomers(formData) {
  return request.post('/excel/import/customers', formData, {
    headers: { 'Content-Type': 'multipart/form-data' }
  })
}

export function importSeaCustomers(formData) {
  return request.post('/excel/import/sea-customers', formData, {
    headers: { 'Content-Type': 'multipart/form-data' }
  })
}

export function exportCustomers(params) {
  return request.get('/excel/export/customers', { params, responseType: 'blob' })
}

export function downloadTemplate(type) {
  return request.get('/excel/template/' + type, { responseType: 'blob' })
}
