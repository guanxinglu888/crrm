/**
 * ==================== 🗑️ CRM通用撤销与回收站系统 ====================
 * 
 * 功能清单：
 * 1. 软删除（Soft Delete）：status='deleted' + deleted_at timestamp
 * 2. 操作历史追踪（Operation History）：记录最近100次操作的old/new值
 * 3. Ctrl+Z 撤销支持（Undo）：回滚上一次操作
 * 4. 回收站视图（Recycle Bin）：查看/恢复/彻底删除
 * 
 * 使用方式：
 * import { useUndoRecycle } from '@/composables/useUndoRecycle'
 * const { softDelete, undoLastOp, operationHistory, recycleBin, restoreFromTrash } = useUndoRecycle('quotation')
 */

import { ref, reactive, computed } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import request from '@/api/request'

// 操作类型枚举
export const OpType = {
  CREATE: 'create',
  UPDATE: 'update',
  DELETE: 'delete',       // 软删除
  HARD_DELETE: 'hard_delete', // 彻底删除
  RESTORE: 'restore',     // 从回收站恢复
  BATCH_UPDATE: 'batch_update',
  STATUS_CHANGE: 'status_change'
}

// 单条操作记录接口
export interface OperationRecord {
  id: string
  module: string          // 模块名: quotation/contract/renewal等
  record_id: number | string
  op_type: typeof OpType[keyof typeof OpType]
  field?: string          // 操作的字段（UPDATE时）
  old_value: any          // 旧值
  new_value: any          // 新值
  operated_at: Date
  operated_by: number     // 操作人ID
  description: string     // 可读描述
}

// 回收站项接口
export interface RecycleItem {
  id: number | string
  module: string
  original_data: Record<string, any>
  deleted_at: Date
  deleted_by: number
  recoverable_until: Date  // 可恢复截止时间（默认30天）
}

/**
 * 核心Composable：撤销与回收站
 * @param moduleName 模块名称（对应后端API前缀）
 */
export function useUndoRecycle(moduleName: string) {
  // ==================== 状态定义 ====================
  
  // 操作历史栈（最多保留100条）
  const operationHistory = ref<OperationRecord[]>([])
  const maxHistorySize = 100
  
  // 回收站列表
  const recycleBin = ref<RecycleItem[]>([])
  
  // 当前是否正在撤销中（防止重复触发）
  const isUndoing = ref(false)
  
  // 模块配置映射
  const moduleConfig: Record<string, { apiBase: string; label: string; idField: string }> = {
    quotation:   { apiBase: '/quotation', label: '报价单', idField: 'id' },
    contract:    { apiBase: '/contract', label: '合同', idField: 'id' },
    renewal:     { apiBase: '/renewal', label: '续费记录', idField: 'id' },
    lead:        { apiBase: '/lead', label: '线索', idField: 'id' },
    opportunity: { apiBase: '/opportunity', label: '商机', idField: 'id' },
    delivery:    { apiBase: '/delivery', label: '交付项目', idField: 'id' },
    followup:    { apiBase: '/followup', label: '回访跟进', idField: 'id' },
    reminder:    { apiBase: '/reminder', label: '日程提醒', idField: 'id' }
  }
  
  const config = computed(() => moduleConfig[moduleName] || { apiBase: '/' + moduleName, label: moduleName, idField: 'id' })

  // ==================== 核心方法 ====================
  
  /**
   * 记录操作到历史栈
   */
  function pushOperation(record: Omit<OperationRecord, 'id' | 'operated_at'>) {
    const newRecord: OperationRecord = {
      ...record,
      id: 'op_' + Date.now() + '_' + Math.random().toString(36).substr(2, 9),
      operated_at: new Date(),
      operated_by: record.operated_by || parseInt(localStorage.getItem('user_id') || '0')
    }
    
    operationHistory.value.unshift(newRecord)
    
    // 限制历史栈大小
    if (operationHistory.value.length > maxHistorySize) {
      operationHistory.value = operationHistory.value.slice(0, maxHistorySize)
    }
    
    // 同步到localStorage（跨会话持久化）
    try {
      localStorage.setItem('crm_op_history_' + moduleName, JSON.stringify(operationHistory.value.slice(0, 50)))
    } catch (e) {
      /* 操作历史保存失败 */
    }
    
    return newRecord.id
  }

  /**
   * 软删除记录
   * @param recordId 要删除的记录ID
   * @param originalData 原始数据（用于恢复）
   */
  async function softDelete(recordId: number | string, originalData?: Record<string, any>) {
    try {
      const now = new Date()
      
      // 1. 调用后端API执行软删除
      await request.patch(config.value.apiBase + '/' + recordId, {
        status: 'deleted',
        deleted_at: now.toISOString(),
        deleted_by: parseInt(localStorage.getItem('user_id') || '0')
      })
      
      // 2. 记录操作历史
      pushOperation({
        module: moduleName,
        record_id: recordId,
        op_type: OpType.DELETE,
        old_value: JSON.stringify(originalData || {}),
        new_value: null,
        description: '删除了' + config.value.label + ' #' + recordId
      })
      
      // 3. 加入回收站
      recycleBin.value.unshift({
        id: recordId,
        module: moduleName,
        original_data: originalData || {},
        deleted_at: now,
        deleted_by: parseInt(localStorage.getItem('user_id') || '0'),
        recoverable_until: new Date(now.getTime() + 30 * 24 * 60 * 60 * 1000) // 30天后不可恢复
      })
      
      ElMessage.success(config.value.label + '已移至回收站（可在30天内恢复）')
      return true
    } catch (e: any) {
      ElMessage.error('删除失败: ' + (e.message || '未知错误'))
      return false
    }
  }

  /**
   * 批量软删除
   */
  async function batchSoftDelete(recordIds: (number | string)[]) {
    let successCount = 0
    for (const id of recordIds) {
      const ok = await softDelete(id)
      if (ok) successCount++
    }
    ElMessage.success('已将' + successCount + '条' + config.value.label + '移至回收站')
    return successCount
  }

  /**
   * 从回收站恢复记录
   */
  async function restoreFromTrash(recycleItemId: number | string) {
    try {
      const item = recycleBin.value.find(r => r.id === recycleItemId)
      if (!item) {
        ElMessage.error('未找到回收站记录')
        return false
      }
      
      // 1. 调用后端API恢复（将status改回原值）
      await request.patch(config.value.apiBase + '/' + recycleItemId, {
        status: item.original_data?.status || 'active',
        deleted_at: null,
        deleted_by: null,
        restored_at: new Date().toISOString()
      })
      
      // 2. 记录操作
      pushOperation({
        module: moduleName,
        record_id: recycleItemId,
        op_type: OpType.RESTORE,
        old_value: null,
        new_value: JSON.stringify(item.original_data),
        description: '恢复了' + config.value.label + ' #' + recycleItemId
      })
      
      // 3. 从回收站移除
      recycleBin.value = recycleBin.value.filter(r => r.id !== recycleItemId)
      
      ElMessage.success(config.value.label + '已成功恢复')
      return true
    } catch (e: any) {
      ElMessage.error('恢复失败: ' + (e.message || '未知错误'))
      return false
    }
  }

  /**
   * 彻底删除（不可恢复）
   */
  async function permanentDelete(recycleItemId: number | string) {
    try {
      await ElMessageBox.confirm(
        '此操作将永久删除该记录，无法恢复！确定要继续吗？',
        '⚠️ 彻底删除确认',
        { confirmButtonText: '永久删除', cancelButtonText: '取消', type: 'error', confirmButtonClass: 'el-button--danger' }
      )
      
      await request.delete(config.value.apiBase + '/' + recycleItemId + '?permanent=true')
      
      // 记录操作
      pushOperation({
        module: moduleName,
        record_id: recycleItemId,
        op_type: OpType.HARD_DELETE,
        old_value: JSON.stringify(recycleBin.value.find(r => r.id === recycleItemId)?.original_data || {}),
        new_value: null,
        description: '彻底删除了' + config.value.label + ' #' + recycleItemId
      })
      
      // 从回收站移除
      recycleBin.value = recycleBin.value.filter(r => r.id !== recycleItemId)
      
      ElMessage.success('记录已被永久删除')
      return true
    } catch (e: any) {
      if (e !== 'cancel') {
        ElMessage.error('删除失败: ' + (e.message || '未知错误'))
      }
      return false
    }
  }

  /**
   * 撤销最后一次操作（Ctrl+Z）
   */
  async function undoLastOperation(): Promise<boolean> {
    if (isUndoing.value) {
      ElMessage.warning('正在撤销中，请稍候...')
      return false
    }
    
    const lastOp = operationHistory.value[0]
    if (!lastOp || lastOp.module !== moduleName) {
      ElMessage.info('没有可撤销的操作')
      return false
    }
    
    isUndoing.value = true
    
    try {
      switch (lastOp.op_type) {
        case OpType.DELETE:
          // 撤销删除 = 恢复记录
          await restoreFromTrash(lastOp.record_id)
          break
          
        case OpType.UPDATE:
          // 撤销更新 = 将字段恢复为旧值
          await request.patch(config.value.apiBase + '/' + lastOp.record_id, {
            [lastOp.field || '']: lastOp.old_value
          })
          ElMessage.success('已撤销修改：' + lastOp.description)
          break
          
        case OpType.STATUS_CHANGE:
          // 撤销状态变更
          await request.patch(config.value.apiBase + '/' + lastOp.record_id, {
            status: lastOp.old_value
          })
          ElMessage.success(`已撤销状态变更`)
          break
          
        default:
          ElMessage.warning('暂不支持撤销该类型的操作: ' + lastOp.op_type)
          isUndoing.value = false
          return false
      }
      
      // 从历史栈移除已撤销的操作
      operationHistory.value.shift()
      
      return true
    } catch (e: any) {
      ElMessage.error('撤销失败: ' + (e.message || '未知错误'))
      return false
    } finally {
      setTimeout(() => { isUndoing.value = false }, 500)
    }
  }

  /**
   * 加载回收站数据
   */
  async function loadRecycleBin() {
    try {
      const res = await request.get(config.value.apiBase + '/recycle-bin?limit=100')
      recycleBin.value = (res.data?.items || []).map((item: any) => ({
        ...item,
        deleted_at: new Date(item.deleted_at),
        recoverable_until: new Date(new Date(item.deleted_at).getTime() + 30 * 24 * 60 * 60 * 1000)
      }))
    } catch (e) {
      /* 加载回收站数据失败 */
    }
  }

  /**
   * 清空过期回收站项（超过30天）
   */
  function clearExpiredItems() {
    const now = new Date()
    const beforeCount = recycleBin.value.length
    recycleBin.value = recycleBin.value.filter(item => item.recoverable_until > now)
    const cleared = beforeCount - recycleBin.value.length
    if (cleared > 0) {
      ElMessage.info('已清理' + cleared + '条过期记录')
    }
  }

  /**
   * 初始化键盘快捷键监听（Ctrl+Z / Cmd+Z）
   */
  function initKeyboardShortcut() {
    const handler = (e: KeyboardEvent) => {
      if ((e.ctrlKey || e.metaKey) && e.key === 'z' && !e.shiftKey) {
        // 防止浏览器默认撤销行为
        e.preventDefault()
        undoLastOperation()
      }
    }
    window.addEventListener('keydown', handler)
    
    // 返回清理函数
    return () => window.removeEventListener('keydown', handler)
  }

  // ==================== 计算属性 ====================
  
  // 可撤销的操作数
  const canUndoCount = computed(() => 
    operationHistory.value.filter(op => op.module === moduleName).length
  )
  
  // 回收站中的项目数
  const recycleCount = computed(() => recycleBin.value.length)
  
  // 即将过期的项目（7天内）
  const expiringSoonItems = computed(() => {
    const weekLater = new Date(Date.now() + 7 * 24 * 60 * 60 * 1000)
    return recycleBin.value.filter(item => item.recoverable_until <= weekLater)
  })

  // ==================== 生命周期 ====================
  
  // 初始化时加载持久化的操作历史
  function initFromStorage() {
    try {
      const saved = localStorage.getItem('crm_op_history_' + moduleName)
      if (saved) {
        const parsed = JSON.parse(saved)
        operationHistory.value = parsed.map((op: any) => ({
          ...op,
          operated_at: new Date(op.operated_at)
        }))
      }
    } catch (e) {
      /* 加载操作历史失败 */
    }
  }

  // 自动初始化
  initFromStorage()

  // ==================== 返回公共API ====================
  
  return {
    // 状态
    operationHistory,
    recycleBin,
    isUndoing,
    canUndoCount,
    recycleCount,
    expiringSoonItems,
    
    // 方法
    softDelete,
    batchSoftDelete,
    restoreFromTrash,
    permanentDelete,
    undoLastOperation: undoLastOperation,
    loadRecycleBin,
    clearExpiredItems,
    pushOperation,
    initKeyboardShortcut,
    
    // 配置
    config,
    OpType
  }
}

/**
 * 全局回收站管理器（跨模块汇总）
 */
export function useGlobalRecycleBin() {
  const allModules = ['quotation', 'contract', 'renewal', 'lead', 'opportunity', 'delivery', 'followup', 'reminder']
  const allBins = reactive<Record<string, RecycleItem[]>>({})
  
  async function loadAllBins() {
    for (const mod of allModules) {
      try {
        const { loadRecycleBin, recycleBin } = useUndoRecycle(mod)
        await loadRecycleBin()
        allBins[mod] = recycleBin.value
      } catch (e) {
        allBins[mod] = []
      }
    }
  }
  
  const totalCount = computed(() => 
    Object.values(allBins).reduce((sum, items) => sum + items.length, 0)
  )
  
  return { allBins, totalCount, loadAllBins }
}

export default useUndoRecycle
