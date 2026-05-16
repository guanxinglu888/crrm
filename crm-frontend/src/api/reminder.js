import request from '@/api/request'

export function getReminderList(params) {
  return request.get('/reminder/list', { params })
}

export function createReminder(data) {
  return request.post('/reminder/', data)
}

export function updateReminder(id, data) {
  return request.put('/reminder/' + id, data)
}

export function deleteReminder(id) {
  return request.delete('/reminder/' + id)
}
