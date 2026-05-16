import * as XLSX from 'xlsx'

/**
 * 导出数据为Excel文件
 * @param {Array} data - 要导出的数据数组
 * @param {Array} columns - 列配置 [{key, label, formatter}]
 * @param {String} filename - 文件名
 */
export function exportToExcel(data, columns, filename) {
  if (!data || data.length === 0) {
    return false
  }

  const exportData = data.map(row => {
    const obj = {}
    columns.forEach(col => {
      let value = row[col.key]
      if (col.formatter) {
        value = col.formatter(value, row)
      }
      obj[col.label] = value !== null && value !== undefined ? value : ''
    })
    return obj
  })

  const ws = XLSX.utils.json_to_sheet(exportData)
  const wb = XLSX.utils.book_new()
  XLSX.utils.book_append_sheet(wb, ws, 'Sheet1')

  // 设置列宽
  const colWidths = columns.map(() => ({ wch: 18 }))
  ws['!cols'] = colWidths

  XLSX.writeFile(wb, filename + '_' + new Date().toISOString().slice(0, 10) + '.xlsx')
  return true
}

/**
 * 导出客户列表
 */
export function exportCustomers(data) {
  const columns = [
    { key: 'company_name', label: '企业名称' },
    { key: 'business_status', label: '经营状态' },
    { key: 'legal_person', label: '法人' },
    { key: 'phone', label: '电话' },
    { key: 'industry', label: '行业' },
    { key: 'province', label: '省份' },
    { key: 'city', label: '城市' },
    { key: 'level', label: '等级' },
    { key: 'source', label: '来源' },
    { key: 'email', label: '邮箱' },
    { key: 'address', label: '地址' },
    { key: 'business_scope', label: '经营范围' },
    { key: 'create_time', label: '创建时间' }
  ]
  return exportToExcel(data, columns, '客户列表')
}

/**
 * 导出合同列表
 */
export function exportContracts(data) {
  const columns = [
    { key: 'contract_no', label: '合同编号' },
    { key: 'contract_name', label: '合同名称' },
    { key: 'customer_name', label: '客户名称' },
    { key: 'total_amount', label: '合同金额', formatter: v => v ? '¥' + Number(v).toFixed(2) : '' },
    { key: 'paid_amount', label: '已付金额', formatter: v => v ? '¥' + Number(v).toFixed(2) : '' },
    { key: 'start_date', label: '开始日期' },
    { key: 'end_date', label: '结束日期' },
    { key: 'status', label: '状态', formatter: v => ({0:'草稿',1:'执行中',2:'已完成',3:'已取消'}[v] || '未知') },
    { key: 'create_time', label: '创建时间' }
  ]
  return exportToExcel(data, columns, '合同列表')
}

/**
 * 导出商机列表
 */
export function exportOpportunities(data) {
  const columns = [
    { key: 'name', label: '商机名称' },
    { key: 'customer_name', label: '客户名称' },
    { key: 'amount', label: '预计金额', formatter: v => v ? '¥' + Number(v).toFixed(2) : '' },
    { key: 'stage', label: '阶段' },
    { key: 'probability', label: '成功率', formatter: v => v ? v + '%' : '' },
    { key: 'expected_close_date', label: '预计成交日' },
    { key: 'status', label: '状态', formatter: v => ({0:'进行中',1:'已成交',2:'已关闭'}[v] || '未知') },
    { key: 'create_time', label: '创建时间' }
  ]
  return exportToExcel(data, columns, '商机列表')
}
