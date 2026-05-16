<template>
  <div class="code-rule-container">
    <el-card class="header-card">
      <div class="header-actions">
        <div class="title-section">
          <h2>📝 编码规则配置</h2>
          <p class="subtitle">自定义各类业务编码的生成规则，支持前缀、日期格式、流水号等</p>
        </div>
        <div class="action-buttons">
          <el-button type="primary" @click="initDefaults" :loading="initLoading">
            <el-icon><Refresh /></el-icon> 初始化默认规则
          </el-button>
        </div>
      </div>
    </el-card>

    <el-card class="main-card">
      <el-table :data="ruleList" v-loading="loading" border stripe>
        <el-table-column prop="business_type" label="业务类型" width="120">
          <template #default="{ row }">
            <el-tag>{{ getTypeLabel(row.business_type) }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="rule_name" label="规则名称" width="150" />
        <el-table-column label="编码示例" min-width="200">
          <template #default="{ row }">
            <span class="code-preview">{{ row.preview || '未生成' }}</span>
          </template>
        </el-table-column>
        <el-table-column prop="prefix" label="前缀" width="80" />
        <el-table-column prop="date_format" label="日期格式" width="120">
          <template #default="{ row }">
            {{ getDateFormatLabel(row.date_format) }}
          </template>
        </el-table-column>
        <el-table-column prop="sequence_length" label="流水号长度" width="100" align="center">
          <template #default="{ row }">
            {{ row.sequence_length }}位
          </template>
        </el-table-column>
        <el-table-column prop="reset_type" label="重置周期" width="100">
          <template #default="{ row }">
            {{ getResetTypeLabel(row.reset_type) }}
          </template>
        </el-table-column>
        <el-table-column label="状态" width="80" align="center">
          <template #default="{ row }">
            <el-tag v-if="row.is_enabled" type="success">启用</el-tag>
            <el-tag v-else type="info">禁用</el-tag>
          </template>
        </el-table-column>
        <el-table-column label="操作" width="180" fixed="right">
          <template #default="{ row }">
            <el-button link type="primary" @click="showEditDialog(row)">编辑</el-button>
            <el-button link type="warning" @click="handleResetSequence(row)">重置序号</el-button>
          </template>
        </el-table-column>
      </el-table>
    </el-card>

    <el-dialog v-model="editDialogVisible" :title="isEdit ? '编辑编码规则' : '新建编码规则'" width="600px" destroy-on-close>
      <el-form :model="form" :rules="formRules" ref="formRef" label-width="120px">
        <el-form-item label="业务类型" prop="business_type">
          <el-select v-model="form.business_type" :disabled="isEdit" style="width: 100%">
            <el-option
              v-for="type in businessTypes"
              :key="type.value"
              :label="type.label"
              :value="type.value"
            />
          </el-select>
        </el-form-item>
        <el-form-item label="规则名称" prop="rule_name">
          <el-input v-model="form.rule_name" placeholder="如：客户编码规则" />
        </el-form-item>
        <el-divider content-position="left">编码格式</el-divider>
        <el-row :gutter="20">
          <el-col :span="8">
            <el-form-item label="前缀">
              <el-input v-model="form.prefix" placeholder="如：C" />
            </el-form-item>
          </el-col>
          <el-col :span="16">
            <el-form-item label="分隔符">
              <el-select v-model="form.separator" style="width: 100%">
                <el-option label="无分隔符" value="" />
                <el-option label="短横线 (-)" value="-" />
                <el-option label="下划线 (_)" value="_" />
                <el-option label="斜杠 (/)" value="/" />
                <el-option label="点 (.)" value="." />
              </el-select>
            </el-form-item>
          </el-col>
        </el-row>
        <el-form-item label="日期格式">
          <el-select v-model="form.date_format" style="width: 100%">
            <el-option label="YYYYMMDD (20260509)" value="YYYYMMDD" />
            <el-option label="YYYYMM (202605)" value="YYYYMM" />
            <el-option label="YYYY (2026)" value="YYYY" />
            <el-option label="YYMM (2605)" value="YYMM" />
            <el-option label="无日期" value="" />
          </el-select>
        </el-form-item>
        <el-form-item label="流水号长度">
          <el-input-number v-model="form.sequence_length" :min="1" :max="10" />
          <span class="form-tip">位数不足时自动补零，如：0001</span>
        </el-form-item>
        <el-form-item label="重置周期">
          <el-select v-model="form.reset_type" style="width: 100%">
            <el-option label="按年重置" value="yearly" />
            <el-option label="按季度重置" value="quarterly" />
            <el-option label="按月重置" value="monthly" />
            <el-option label="按日重置" value="daily" />
            <el-option label="永不重置" value="never" />
          </el-select>
        </el-form-item>
        <el-form-item label="规则说明">
          <el-input v-model="form.description" type="textarea" rows="2" placeholder="可选，描述此规则的具体格式" />
        </el-form-item>
        <el-divider content-position="left">格式预览</el-divider>
        <div class="format-preview">
          <span class="preview-label">生成示例：</span>
          <span class="preview-code">{{ previewCode }}</span>
        </div>
        <div class="format-help">
          <span class="help-title">可用变量：</span>
          <el-tag size="small" style="margin-right: 4px;">{YYYY} 年份</el-tag>
          <el-tag size="small" style="margin-right: 4px;">{YY} 年份(2位)</el-tag>
          <el-tag size="small" style="margin-right: 4px;">{MM} 月份</el-tag>
          <el-tag size="small" style="margin-right: 4px;">{DD} 日期</el-tag>
          <el-tag size="small">{SEQ} 流水号</el-tag>
        </div>
      </el-form>
      <template #footer>
        <el-button @click="editDialogVisible = false">取消</el-button>
        <el-button type="primary" @click="handleSubmit" :loading="submitLoading">保存</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive, computed, onMounted, watch } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { Refresh } from '@element-plus/icons-vue'
import { getCodeRules, updateCodeRule, initCodeRules, resetSequence, getBusinessTypes } from '@/api/codeRule'

const loading = ref(false)
const initLoading = ref(false)
const submitLoading = ref(false)
const editDialogVisible = ref(false)
const isEdit = ref(false)
const formRef = ref()

const ruleList = ref([])
const businessTypes = ref([])

const form = reactive({
  business_type: '',
  rule_name: '',
  prefix: '',
  date_format: 'YYYYMMDD',
  sequence_length: 4,
  suffix: '',
  separator: '',
  reset_type: 'yearly',
  description: ''
})

const formRules = {
  business_type: [{ required: true, message: '请选择业务类型', trigger: 'change' }],
  rule_name: [{ required: true, message: '请输入规则名称', trigger: 'blur' }]
}

const typeLabels = {
  customer: '客户',
  opportunity: '商机',
  quotation: '报价单',
  contract: '合同',
  delivery: '交付',
  follow_up: '回访',
  renewal: '续费',
  reminder: '日程',
  invoice: '发票',
  payment: '回款'
}

const dateFormatLabels = {
  'YYYYMMDD': '年月日 (20260509)',
  'YYYYMM': '年月 (202605)',
  'YYYY': '年 (2026)',
  'YYMM': '年月2位 (2605)',
  '': '无日期'
}

const resetTypeLabels = {
  yearly: '按年',
  quarterly: '按季度',
  monthly: '按月',
  daily: '按日',
  never: '永不'
}

const getTypeLabel = (type) => typeLabels[type] || type
const getDateFormatLabel = (format) => dateFormatLabels[format] || format
const getResetTypeLabel = (type) => resetTypeLabels[type] || type

const previewCode = computed(() => {
  if (!form.business_type) return '请选择业务类型'

  let code = ''
  if (form.prefix) code += form.prefix + form.separator

  const now = new Date()
  const year = now.getFullYear()
  const month = String(now.getMonth() + 1).padStart(2, '0')
  const day = String(now.getDate()).padStart(2, '0')

  if (form.date_format === 'YYYYMMDD') code += year + month + day
  else if (form.date_format === 'YYYYMM') code += year + month
  else if (form.date_format === 'YYYY') code += year
  else if (form.date_format === 'YYMM') code += String(year).slice(-2) + month

  if (code && form.separator && form.date_format) code += form.separator

  code += '0001'.slice(-form.sequence_length)

  return code
})

watch(() => form.business_type, (newVal) => {
  if (newVal && !isEdit.value) {
    const existing = ruleList.value.find(r => r.business_type === newVal)
    if (existing) {
      Object.assign(form, {
        rule_name: existing.rule_name,
        prefix: existing.prefix,
        date_format: existing.date_format,
        sequence_length: existing.sequence_length,
        separator: existing.separator,
        reset_type: existing.reset_type
      })
    }
  }
})

const fetchRules = async () => {
  loading.value = true
  try {
    const res = await getCodeRules()
    if (res.code === 200 || res.success) {
      // 兼容两种响应格式：data为数组 或 data.items为数组
      const dataList = res.data?.items || res.data || []
      ruleList.value = Array.isArray(dataList) ? dataList : []
    } else {
      console.error('获取编码规则失败:', res.message)
    }
  } catch (e) {
    ElMessage.error('获取编码规则失败')
  } finally {
    loading.value = false
  }
}

const fetchBusinessTypes = async () => {
  try {
    const res = await getBusinessTypes()
    if (res.code === 200 || res.success) {
      businessTypes.value = res.data || []
    } else {
      console.error('获取业务类型失败:', res.message)
    }
  } catch (e) {
    console.error('获取业务类型失败', e)
  }
}

const showEditDialog = (row) => {
  isEdit.value = true
  Object.assign(form, {
    business_type: row.business_type,
    rule_name: row.rule_name,
    prefix: row.prefix || '',
    date_format: row.date_format || 'YYYYMMDD',
    sequence_length: row.sequence_length || 4,
    suffix: row.suffix || '',
    separator: row.separator || '',
    reset_type: row.reset_type || 'yearly',
    description: row.description || ''
  })
  editDialogVisible.value = true
}

const handleSubmit = async () => {
  if (!formRef.value) return
  await formRef.value.validate(async (valid) => {
    if (!valid) return
    submitLoading.value = true
    try {
      const res = await updateCodeRule(form.business_type, form)
      if (res.code === 200 || res.success) {
        ElMessage.success('保存成功')
        editDialogVisible.value = false
        fetchRules()
      } else {
        ElMessage.error(res.message || '保存失败')
      }
    } catch (e) {
      ElMessage.error('保存失败')
    } finally {
      submitLoading.value = false
    }
  })
}

const initDefaults = async () => {
  try {
    await ElMessageBox.confirm(
      '确定要初始化默认编码规则吗？这将添加所有默认规则。',
      '初始化确认',
      { confirmButtonText: '确定', cancelButtonText: '取消', type: 'info' }
    )
    initLoading.value = true
    const res = await initCodeRules()
    if (res.code === 200 || res.success) {
      ElMessage.success('默认规则初始化成功')
      await fetchRules()
    } else {
      ElMessage.error(res.message || '初始化失败')
    }
  } catch (e) {
    if (e !== 'cancel') {
      ElMessage.error('初始化失败')
    }
  } finally {
    initLoading.value = false
  }
}

const handleResetSequence = async (row) => {
  try {
    await ElMessageBox.confirm(
      '确定要重置「' + row.rule_name + '」的序号吗？序号将从1重新开始。',
      '重置确认',
      { confirmButtonText: '确定', cancelButtonText: '取消', type: 'warning' }
    )
    await resetSequence(row.business_type)
    ElMessage.success('序号已重置')
    fetchRules()
  } catch (e) {
    if (e !== 'cancel') {
      ElMessage.error('重置失败')
    }
  }
}

const handleDelete = (row) => {
  ElMessageBox.confirm('确定要删除"' + row.rule_name + '"规则吗？', '提示', {
    confirmButtonText: '确定',
    cancelButtonText: '取消',
    type: 'warning'
  }).then(async () => {
    try {
      const res = await deleteCodeRule(row.id)
      if (res.code === 200 || res.success) {
        ElMessage.success('删除成功')
        fetchRules()
      } else {
        ElMessage.error(res.message || '删除失败')
      }
    } catch (e) {
      ElMessage.error('删除失败')
    }
  }).catch(() => {})
}

onMounted(() => {
  fetchRules()
  fetchBusinessTypes()
})
</script>

<style scoped>
.code-rule-container {
  padding: 12px;
}

.header-card {
  margin-bottom: 12px;
}

.header-actions {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.title-section h2 {
  margin: 0 0 6px 0;
  font-size: 18px;
  color: #303133;
}

.subtitle {
  margin: 0;
  color: #909399;
  font-size: 13px;
}

.action-buttons {
  display: flex;
  gap: 8px;
}

.code-preview {
  font-family: 'Monaco', 'Menlo', monospace;
  font-weight: 600;
  color: #409EFF;
  font-size: 14px;
}

.form-tip {
  margin-left: 12px;
  color: #909399;
  font-size: 12px;
}

.format-preview {
  background: #f5f7fa;
  padding: 12px;
  border-radius: 8px;
  margin-bottom: 12px;
}

.preview-label {
  color: #606266;
  margin-right: 8px;
}

.preview-code {
  font-family: 'Monaco', 'Menlo', monospace;
  font-size: 18px;
  font-weight: 700;
  color: #409EFF;
}

.format-help {
  padding: 12px;
  background: #ecf5ff;
  border-radius: 4px;
}

.help-title {
  color: #409EFF;
  font-size: 13px;
  margin-right: 8px;
}
</style>
