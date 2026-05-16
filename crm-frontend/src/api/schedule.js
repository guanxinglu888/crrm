import request from '@/api/request'

export function getScheduleList(params) {
  return request.get('/schedule/list', { params })
}

export function getCalendarData(params) {
  return request.get('/schedule/calendar', { params })
}

export function getTodaySchedule() {
  return request.get('/schedule/today')
}

export function getScheduleStats() {
  return request.get('/schedule/stats')
}

export function updateScheduleStatus(id, sourceType, status) {
  return request.put('/schedule/reminder/' + id + '/status', null, {
    params: { source_type: sourceType, status }
  })
}
