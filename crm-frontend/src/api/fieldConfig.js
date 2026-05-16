import request from './request'

/**
 * 获取字段配置列表
 * @param {string} moduleType - 模块类型
 */
export function getFieldConfigList(moduleType = 'customer') {
  return request.get('/customer-field-config/list?module_type=' + moduleType)
}

/**
 * 更新字段配置
 * @param {number} id - 字段ID
 * @param {object} data - 更新数据
 */
export function updateFieldConfig(id, data) {
  return request.put('/customer-field-config/' + id, data)
}

/**
 * 批量更新字段顺序
 * @param {array} orderList - 顺序列表
 */
export function batchUpdateFieldOrder(orderList) {
  return request.post('/customer-field-config/batch-update-order', orderList)
}

/**
 * 批量更新字段可见性
 * @param {array} visibleList - 可见性列表
 */
export function batchUpdateFieldVisible(visibleList) {
  return request.post('/customer-field-config/batch-update-visible', visibleList)
}

/**
 * 重置字段配置
 * @param {string} moduleType - 模块类型
 */
export function resetFieldConfig(moduleType = 'customer') {
  return request.post('/customer-field-config/reset?module_type=' + moduleType)
}

/**
 * 初始化默认字段
 * @param {string} moduleType - 模块类型
 */
export function initDefaultFields(moduleType = 'customer') {
  return request.post('/customer-field-config/init-default?module_type=' + moduleType)
}

/**
 * 导出字段配置
 */
export function exportFieldConfig() {
  return request.get('/customer-field-config/export/json')
}

/**
 * 导入字段配置
 * @param {object} data - 导入数据
 */
export function importFieldConfig(data) {
  return request.post('/customer-field-config/import/json', data)
}
