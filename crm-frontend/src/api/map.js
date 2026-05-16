import request from '@/api/request'

export function getCustomerLocations(params) {
  return request.get('/map/customer-locations', { params })
}

export function getNearbyCustomers(params) {
  return request.get('/map/nearby-customers', { params })
}

export function getVisitRoute(customerIds) {
  return request.get('/map/visit-route', { params: { customer_ids: customerIds } })
}
