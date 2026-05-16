import request from '@/api/request'

export function createFullBackup() {
  return request.post('/backup/full')
}

export function createQuickBackup() {
  return request.post('/backup/quick')
}

export function getBackupList() {
  return request.get('/backup/list')
}

export function restoreBackup(backupFile) {
  return request.post('/backup/restore', { backup_file: backupFile })
}

export function deleteBackup(filename) {
  return request.delete('/backup/delete/' + filename)
}

export function cleanupBackups(data) {
  return request.post('/backup/cleanup', data)
}
