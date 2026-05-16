import request from '@/api/request'

export function getUserList(params) {
  return request.get('/user/list', { params })
}

export function getUser(userId) {
  return request.get('/user/' + userId)
}

export function createUser(data) {
  return request.post('/user', data)
}

export function updateUser(userId, data) {
  return request.put('/user/' + userId, data)
}

export function deleteUser(userId) {
  return request.delete('/user/' + userId)
}

export function changePassword(userId, data) {
  return request.put('/user/' + userId + '/password', data)
}

export function toggleUserStatus(userId, status) {
  return request.put('/user/' + userId + '/status', null, { params: { status } })
}

export function getAllRoles() {
  return request.get('/user/roles/all')
}

export function getAllDepartments() {
  return request.get('/user/departments/all')
}

export function getProfile() {
  return request.get('/user/profile')
}

export function updateProfile(data) {
  return request.put('/user/profile', data)
}
