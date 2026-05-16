import request from '@/api/request'

export function getProductList(params) {
  return request.get('/product/list', { params })
}

export function createProduct(data) {
  return request.post('/product', data)
}

export function updateProduct(id, data) {
  return request.put('/product/' + id, data)
}

export function deleteProduct(id) {
  return request.delete('/product/' + id)
}
