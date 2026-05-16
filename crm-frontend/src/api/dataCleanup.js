/**
 * 数据清理与备份 API 接口
 * 用于前端调用后端的数据清理和备份相关接口
 */

import request from './request'

export const dataCleanupApi = {
  // ==================== 备份相关 ====================

  /**
   * 创建完整数据库备份
   * @param {string} backupName - 可选的备份名称
   */
  createFullBackup(backupName) {
    return request.post('/data-cleanup/backup/full', {
      backup_name: backupName
    })
  },

  /**
   * 备份指定的表
   * @param {Array<string>} tables - 要备份的表名列表
   * @param {string} backupName - 可选的备份名称
   */
  createTableBackup(tables, backupName) {
    return request.post('/data-cleanup/backup/tables', {
      tables,
      backup_name: backupName
    })
  },

  /**
   * 获取备份文件列表
   */
  getBackupList() {
    return request.get('/data-cleanup/backup/list')
  },

  /**
   * 删除备份文件
   * @param {string} filename - 备份文件名
   */
  deleteBackup(filename) {
    return request.delete('/data-cleanup/backup/' + filename)
  },

  /**
   * 从备份恢复数据库
   * @param {string} backupFile - 备份文件路径
   */
  restoreDatabase(backupFile) {
    return request.post('/data-cleanup/backup/restore', {
      backup_file: backupFile
    })
  },

  /**
   * 自动清理旧备份文件
   * @param {number} keepCount - 保留的备份数量
   */
  autoCleanupBackups(keepCount = 10) {
    return request.post('/data-cleanup/backup/auto-cleanup', {
      keep_count: keepCount
    })
  },

  /**
   * 获取备份状态信息
   */
  getBackupStatus() {
    return request.get('/data-cleanup/backup/status')
  },

  // ==================== 数据清理核心接口 ====================

  /**
   * 获取所有可清理的业务表列表
   * 返回表名、行数、列数等信息，按业务模块分组
   */
  getCleanableTables() {
    return request.get('/data-cleanup/tables')
  },

  /**
   * 预览将要清理的数据量
   * @param {Object} params
   * @param {Array<string>} params.tables - 要清理的表列表
   * @param {number} [params.days] - 清理N天前的数据（不传表示全部）
   */
  previewCleanup(params) {
    return request.post('/data-cleanup/preview', params)
  },

  /**
   * 执行数据清理操作
   * ⚠️ 危险操作：会永久删除数据！
   *
   * @param {Object} params
   * @param {Array<string>} params.tables - 要清理的表列表
   * @param {number} [params.days] - 清理N天前的数据
   * @param {boolean} params.auto_backup - 是否在清理前自动备份（强烈建议开启）
   */
  executeCleanup(params) {
    return request.post('/data-cleanup/execute', params)
  },

  /**
   * 获取数据清理操作历史
   * @param {number} limit - 返回记录数量限制，默认20条
   */
  getCleanupHistory(limit = 20) {
    return request.get('/data-cleanup/history', {
      params: { limit }
    })
  }
}

export default dataCleanupApi
