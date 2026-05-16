<template>
  <el-dialog v-model="visible" title="🗑️ 回收站" width="900px" destroy-on-close top="8vh">
    <!-- 统计栏 -->
    <div class="recycle-stats">
      <el-row :gutter="16">
        <el-col :span="6">
          <el-statistic title="总回收项" :value="totalCount">
            <template #prefix><el-icon><Delete /></el-icon></template>
          </el-statistic>
        </el-col>
        <el-col :span="6">
          <el-statistic title="即将过期(7天内)" :value="expiringSoonCount">
            <template #prefix><el-icon style="color:#e6a23c"><Warning /></el-icon></template>
          </el-statistic>
        </el-col>
        <el-col :span="6">
          <el-statistic title="可恢复" :value="recoverableCount">
            <template #prefix><el-icon style="color:#67c23a"><RefreshRight /></el-icon></template>
          </el-statistic>
        </el-col>
        <el-col :span="6">
          <el-button type="danger" plain size="small" @click="handleClearExpired" :disabled="expiringSoonCount === 0">
            清理过期项
          </el-button>
        </el-col>
      </el-row>
    </div>

    <!-- 模块筛选 -->
    <div class="recycle-filter">
      <el-radio-group v-model="activeModule" size="small" @change="onModuleChange">
        <el-radio-button value="all">全部模块</el-radio-button>
        <el-radio-button v-for="mod in moduleOptions" :key="mod.value" :value="mod.value">{{ mod.label }}</el-radio-button>
      </el-radio-group>
    </div>

    <!-- 回收站列表 -->
    <el-table :data="displayItems" border stripe size="small" max-height="400"
      @selection-change="onSelectionChange" v-loading="loading">
      <el-table-column type="selection" width="45" />
      <el-table-column label="模块" width="90" align="center">
        <template #default="{ row }">
          <el-tag size="small" :type="moduleTagType(row.module)">{{ moduleLabel(row.module) }}</el-tag>
        </template>
      </el-table-column>
      <el-table-column label="记录信息" min-width="200">
        <template #default="{ row }">
          <div class="item-info">
            <strong>ID: {{ row.id }}</strong>
            <p class="item-desc">{{ getRecordTitle(row) }}</p>
          </div>
        </template>
      </el-table-column>
      <el-table-column label="删除时间" width="160" align="center">
        <template #default="{ row }">{{ formatTime(row.deleted_at) }}</template>
      </el-table-column>
      <el-table-column label="可恢复至" width="160" align="center">
        <template #default="{ row }">
          <span :class="{ 'expire-soon': isExpiringSoon(row.recoverable_until) }">
            {{ formatTime(row.recoverable_until) }}
          </span>
        </template>
      </el-table-column>
      <el-table-column label="剩余天数" width="90" align="center">
        <template #default="{ row }">
          <el-tag :type="daysLeftType(row)" size="small" effect="plain">
            {{ daysLeft(row) }}天
          </el-tag>
        </template>
      </el-table-column>
      <el-table-column label="操作" width="200" fixed="right">
        <template #default="{ row }">
          <el-button type="success" link size="small" @click="handleRestore(row)" :disabled="!isRecoverable(row)">
            恢复
          </el-button>
          <el-popconfirm title="确定要永久删除此记录吗？此操作不可恢复！" @confirm="handlePermanentDelete(row)">
            <template #reference>
              <el-button type="danger" link size="small">彻底删除</el-button>
            </template>
          </el-popconfirm>
        </template>
      </el-table-column>
    </el-table>

    <!-- 批量操作栏 -->
    <div class="batch-actions" v-if="selectedItems.length > 0">
      <span class="selected-info">已选 {{ selectedItems.length }} 项</span>
      <el-button type="success" size="small" @click="handleBatchRestore">批量恢复</el-button>
      <el-popconfirm title="确定要永久删除所选记录吗？" @confirm="handleBatchPermanentDelete">
        <template #reference>
          <el-button type="danger" size="small">批量彻底删除</el-button>
        </template>
      </el-popconfirm>
    </div>

    <template #footer>
      <el-button @click="visible = false">关闭</el-button>
      <el-button type="warning" @click="handleEmptyAll" :disabled="totalCount === 0">
        🗑️ 清空回收站
      </el-button>
    </template>
  </el-dialog>
</template>

<script setup lang="ts">
import { ref, computed, onMounted, watch } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { Delete, Warning, RefreshRight } from '@element-plus/icons-vue'
import { useUndoRecycle, type RecycleItem } from '@/composables/useUndoRecycle'

const props = defineProps<{
  modelValue: boolean
}>()

const emit = defineEmits<{
  (e: 'update:modelValue', val: boolean): void
  (e: 'restored', moduleId: any): void
}>()

const visible = computed({
  get: () => props.modelValue,
  set: (val) => emit('update:modelValue', val)
})

// 模块选项
const moduleOptions = [
  { value: 'quotation', label: '报价' },
  { value: 'contract', label: '合同' },
  { value: 'renewal', label: '续费' },
  { value: 'lead', label: '线索' },
  { value: 'opportunity', label: '商机' },
  { value: 'delivery', label: '交付' },
  { value: 'followup', label: '回访' },
  { value: 'reminder', label: '提醒' }
]

// 状态
const activeModule = ref('all')
const loading = ref(false)
const selectedItems = ref<RecycleItem[]>([])

// 各模块的回收站数据
const binData = reactive<Record<string, RecycleItem[]>>({})

// 计算属性
const allItems = computed(() => {
  if (activeModule.value === 'all') {
    return Object.values(binData).flat()
  }
  return binData[activeModule.value] || []
})

const displayItems = computed(() => {
  return [...allItems.value].sort((a, b) => 
    new Date(b.deleted_at).getTime() - new Date(a.deleted_at).getTime()
  )
})

const totalCount = computed(() => allItems.value.length)

const expiringSoonCount = computed(() =>
  allItems.value.filter(item => isExpiringSoon(item.recoverable_until)).length
)

const recoverableCount = computed(() =>
  allItems.value.filter(item => item.recoverable_until > new Date()).length
)

// 方法
function moduleLabel(mod: string): string {
  return moduleOptions.find(m => m.value === mod)?.label || mod
}

function moduleTagType(mod: string): '' | 'success' | 'warning' | 'danger' | 'info' {
  const types: Record<string, '' | 'success' | 'warning' | 'danger' | 'info'> = {
    quotation: '', contract: 'warning', renewal: 'success',
    lead: 'info', opportunity: '', delivery: 'warning',
    followup: 'success', reminder: 'info'
  }
  return types[mod] || 'info'
}

function formatTime(date: Date): string {
  return new Date(date).toLocaleString('zh-CN')
}

function isExpiringSoon(until: Date): boolean {
  const days = (new Date(until).getTime() - Date.now()) / (1000 * 60 * 60 * 24)
  return days <= 7 && days > 0
}

function isRecoverable(item: RecycleItem): boolean {
  return new Date(item.recoverable_until) > new Date()
}

function daysLeft(item: RecycleItem): number {
  const diff = (new Date(item.recoverable_until).getTime() - Date.now()) / (1000 * 60 * 60 * 24)
  return Math.max(0, Math.floor(diff))
}

function daysLeftType(item: RecycleItem): 'success' | 'warning' | 'danger' | 'info' {
  const d = daysLeft(item)
  if (d > 20) return 'success'
  if (d > 7) return 'warning'
  if (d > 0) return 'danger'
  return 'info'
}

function getRecordTitle(item: RecycleItem): string {
  const data = item.original_data
  if (data?.quotation_no || data?.contract_no) return data.quotation_no || data.contract_no
  if (data?.name || data?.title) return data.name || data.title
  if (data?.customer_name) return '客户: ' + data.customer_name
  return '无标题信息'
}

async function loadBinForModule(mod: string) {
  const { loadRecycleBin, recycleBin } = useUndoRecycle(mod)
  await loadRecycleBin()
  binData[mod] = recycleBin.value
}

async function onModuleChange() {
  loading.value = true
  try {
    if (activeModule.value === 'all') {
      for (const mod of moduleOptions.map(m => m.value)) {
        await loadBinForModule(mod)
      }
    } else {
      await loadBinForModule(activeModule.value)
    }
  } finally {
    loading.value = false
  }
}

function onSelectionChange(items: RecycleItem[]) {
  selectedItems.value = items
}

async function handleRestore(item: RecycleItem) {
  const { restoreFromTrash } = useUndoRecycle(item.module)
  const ok = await restoreFromTrash(item.id)
  if (ok) {
    emit('restored', item.id)
    await onModuleChange() // 刷新列表
  }
}

async function handlePermanentDelete(item: RecycleItem) {
  const { permanentDelete } = useUndoRecycle(item.module)
  await permanentDelete(item.id)
  await onModuleChange()
}

async function handleBatchRestore() {
  let count = 0
  for (const item of selectedItems.value) {
    const { restoreFromTrash } = useUndoRecycle(item.module)
    const ok = await restoreFromTrash(item.id)
    if (ok) count++
  }
  ElMessage.success('成功恢复 ' + count + ' 条记录')
  selectedItems.value = []
  await onModuleChange()
}

async function handleBatchPermanentDelete() {
  for (const item of selectedItems.value) {
    const { permanentDelete } = useUndoRecycle(item.module)
    await permanentDelete(item.id)
  }
  ElMessage.success('已永久删除所选记录')
  selectedItems.value = []
  await onModuleChange()
}

async function handleClearExpired() {
  for (const mod of Object.keys(binData)) {
    const { clearExpiredItems } = useUndoRecycle(mod)
    clearExpiredItems()
  }
  await onModuleChange()
}

async function handleEmptyAll() {
  try {
    await ElMessageBox.confirm(
      '确定要清空所有模块的回收站吗？所有记录将被永久删除且无法恢复！',
      '⚠️ 清空回收站确认',
      { confirmButtonText: '确定清空', cancelButtonText: '取消', type: 'error', confirmButtonClass: 'el-button--danger' }
    )
    
    // 这里需要后端支持批量永久删除API
    ElMessage.warning('清空回收站功能需要后端API支持，请联系管理员执行数据库清理')
  } catch (e) {
    // 用户取消
  }
}

// 监听弹窗打开，自动加载数据
watch(visible, async (val) => {
  if (val) {
    await onModuleChange()
  }
})
</script>

<style scoped>
.recycle-stats {
  margin-bottom: 16px;
  padding: 14px;
  background: linear-gradient(135deg, #fef2f2 0%, #fee2e2 100%);
  border-radius: 8px;
  border: 1px solid #fecaca;
}
.recycle-filter {
  margin-bottom: 12px;
}
.item-info strong { font-size: 13px; color: #303133; }
.item-desc { margin: 2px 0 0; font-size: 12px; color: #909399; }
.expire-soon { color: #f56c6c; font-weight: 600; }
.batch-actions {
  display: flex;
  align-items: center;
  gap: 10px;
  margin-top: 12px;
  padding: 10px 14px;
  background: #f5f7fa;
  border-radius: 6px;
}
.selected-info { font-weight: 600; color: #409eff; font-size: 13px; }
</style>
