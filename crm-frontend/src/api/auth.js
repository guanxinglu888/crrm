import request from '@/api/request'

export function getUsers() {
  return request.get('/user/list')
}

export function login(data) {
  return request.post('/auth/login', data)
}

export function register(data) {
  return request.post('/auth/register', data)
}
