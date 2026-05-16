import request from './request'

// 获取报表配置列表
export function getReportConfigList(params) {
  return request.get('/report-config/list', { params })
}

// 获取单个配置详情
export function getReportConfigDetail(id) {
  return request.get('/report-config/' + id)
}

// 根据编码获取配置
export function getReportConfigByCode(code) {
  return request.get('/report-config/code/' + code)
}

// 获取模块默认配置
export function getModuleDefaultConfig(moduleType) {
  return request.get('/report-config/module/' + moduleType + '/default')
}

// 创建报表配置
export function createReportConfig(data) {
  return request.post('/report-config', data)
}

// 更新报表配置
export function updateReportConfig(id, data) {
  return request.put('/report-config/' + id, data)
}

// 删除报表配置
export function deleteReportConfig(id) {
  return request.delete('/report-config/' + id)
}

// 设置为默认配置
export function setAsDefaultConfig(id) {
  return request.put('/report-config/' + id + '/set-default')
}

// 初始化默认配置
export function initDefaultConfigs() {
  return request.post('/report-config/init-defaults')
}
