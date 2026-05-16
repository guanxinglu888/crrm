import request from '@/api/request'

export function getDeliveryList(params) {
  return request.get('/delivery/list', { params })
}

export function getDeliveryDetail(id) {
  return request.get('/delivery/' + id)
}

export function createDelivery(data) {
  return request.post('/delivery/', data)
}

export function updateDelivery(id, data) {
  return request.put('/delivery/' + id, data)
}

export function deleteDelivery(id) {
  return request.delete('/delivery/' + id)
}

export function getDeliveryItems(deliveryId) {
  return request.get('/delivery/' + deliveryId + '/items')
}

export function createDeliveryItem(deliveryId, data) {
  return request.post('/delivery/' + deliveryId + '/item', data)
}

export function updateDeliveryItem(itemId, data) {
  return request.put('/delivery/item/' + itemId, data)
}

export function deleteDeliveryItem(itemId) {
  return request.delete('/delivery/item/' + itemId)
}

export function acceptDelivery(id, data) {
  return request.post('/delivery/' + id + '/accept', data)
}
