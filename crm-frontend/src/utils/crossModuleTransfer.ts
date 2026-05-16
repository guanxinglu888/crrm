/**
 * ==================== 🔗 CRM跨模块智能数据传递系统 ====================
 * 
 * 解决问题：
 * - 线索→商机→报价→合同→交付→续费 的业务流程中，
 *   用户需重复录入客户名、金额、产品等信息
 * 
 * 功能：
 * 1. 带参数跳转（router.push with query）
 * 2. 目标页面自动接收并填充表单
 * 3. 来源追踪（知道是从哪个记录转过来的）
 * 4. 数据校验和清洗
 * 
 * 使用方式：
 * import { navigateWithSource, receiveSourceData } from '@/utils/crossModuleTransfer'
 */

/**
 * 跨模块跳转（从源模块带数据到目标模块）
 * @param router Vue Router实例
 * @param targetPath 目标路由路径（如 '/quotation/enhanced'）
 * @param sourceConfig 源数据配置
 */
export function navigateWithSource(
  router: any,
  targetPath: string,
  sourceConfig: {
    sourceType: 'lead' | 'opportunity' | 'quotation' | 'contract' | 'delivery'
    sourceId: number | string
    data: Record<string, any>
  }
) {
  const { sourceType, sourceId, data } = sourceConfig
  
  // 构建查询参数（只传递必要字段，避免URL过长）
  const query: Record<string, string> = {
    _source_type: sourceType,
    _source_id: String(sourceId),
    _ts: Date.now().toString() // 时间戳用于防止缓存
  }

  // 核心业务字段映射（根据源类型选择要传递的字段）
  const fieldMap: Record<string, string[]> = {
    lead: ['company_name', 'contact_name', 'phone', 'email', 'source', 'industry'],
    opportunity: ['customer_id', 'customer_name', 'expected_amount', 'products', 'stage'],
    quotation: ['customer_id', 'customer_name', 'total_amount', 'items', 'opportunity_id'],
    contract: ['customer_id', 'customer_name', 'total_amount', 'quotation_id', 'payment_terms'],
    delivery: ['customer_id', 'customer_name', 'contract_id', 'project_name']
  }

  // 只传递映射中存在的字段
  const allowedFields = fieldMap[sourceType] || []
  allowedFields.forEach(field => {
    if (data[field] !== undefined && data[field] !== null && data[field] !== '') {
      // 对象/数组类型转为JSON字符串
      if (typeof data[field] === 'object') {
        query['_data_' + field] = JSON.stringify(data[field])
      } else {
        query['_data_' + field] = String(data[field])
      }
    }
  })

  router.push({ path: targetPath, query })
}

/**
 * 在目标页面接收跨模块传递的数据
 * @param route Vue Router route对象
 * @returns 解析后的源数据或null（如果没有来源数据）
 */
export function receiveSourceData(route: any): {
  sourceType: string
  sourceId: string
  data: Record<string, any>
  timestamp: number
} | null {
  const query = route.query
  
  // 检查是否有来源标记
  if (!query._source_type || !query._source_id) {
    return null
  }

  const result: Record<string, any> = {
    sourceType: query._source_type as string,
    sourceId: query._source_id as string,
    data: {},
    timestamp: Number(query._ts) || Date.now()
  }

  // 提取所有_data_前缀的字段
  Object.keys(query).forEach(key => {
    if (key.startsWith('_data_')) {
      const fieldName = key.replace('_data_', '')
      let value = query[key]
      
      // 尝试解析JSON（数组和对象）
      if (typeof value === 'string' && (value.startsWith('[') || value.startsWith('{'))) {
        try {
          value = JSON.parse(value)
        } catch (e) {
          /* JSON解析失败，保持原值 */
        }
      }
      
      result.data[fieldName] = value
    }
  })

  return result
}

/**
 * 生成来源提示消息
 */
export function getSourceTip(sourceData: NonNullable<ReturnType<typeof receiveSourceData>>): string {
  const typeNames: Record<string, string> = {
    lead: '线索',
    opportunity: '商机',
    quotation: '报价单',
    contract: '合同',
    delivery: '交付项目'
  }
  
  return '已从' + (typeNames[sourceData.sourceType] || sourceData.sourceType) + ' #' + sourceData.sourceId + ' 自动带入以下数据'
}

/**
 * 清除URL中的来源参数（避免刷新时重复填充）
 */
export function clearSourceParams(router: any) {
  const currentQuery = { ...router.currentRoute.value.query }
  const keysToRemove = Object.keys(currentQuery).filter(k => k.startsWith('_'))
  
  if (keysToRemove.length > 0) {
    keysToRemove.forEach(k => delete currentQuery[k])
    router.replace({ query: currentQuery })
  }
}
