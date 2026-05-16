import request from '@/api/request'

export function getSystemLogList(params) {
  return request.get('/system-log/list', { params })
}

export function getSystemLogStats() {
  return request.get('/system-log/stats')
}

export function cleanSystemLog(days) {
  return request.delete('/system-log/clean', { params: { days } })
}
