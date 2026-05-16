import request from '@/api/request'

export function createApprovalRequest(data) {
  return request.post('/approval/', data)
}

export function getMyRequests(params) {
  return request.get('/approval/list', { params })
}

export function getPendingApprovals(params) {
  return request.get('/approval/pending', { params })
}

export function approvalAction(requestId, data) {
  return request.post('/approval/' + requestId + '/action', data)
}

export function withdrawApprovalRequest(requestId) {
  return request.post('/approval/' + requestId + '/withdraw')
}

export function getApprovalDetail(id) {
  return request.get('/approval/' + id)
}
