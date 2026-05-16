import request from '@/api/request'

export function sendSms(data) {
  return request.post('/integration/sms/send', data)
}

export function sendEmail(data) {
  return request.post('/integration/email/send', data)
}

export function sendWechat(data) {
  return request.post('/integration/wechat/send', data)
}

export function getNotificationLogs(params) {
  return request.get('/integration/notification-logs', { params })
}
