import request from '@/api/request'

export function getSeaCustomerList(params) {
  return request.get('/sea-customer/list', { params })
}

export function claimSeaCustomer(id) {
  return request.post('/sea-customer/' + id + '/claim')
}
