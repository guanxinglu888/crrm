<template>
  <div class="customer-field-config">
    <el-card>
      <template #header>
        <div class="card-header">
          <span>客户列表字段配置</span>
          <div class="header-actions">
            <el-button type="primary" @click="handleAdd">
              <el-icon><Plus /></el-icon>添加字段
            </el-button>
            <el-button @click="handleImport">
              <el-icon><Upload /></el-icon>导入配置
            </el-button>
            <el-button @click="handleExport">
              <el-icon><Download /></el-icon>导出配置
            </el-button>
            <el-button type="danger" @click="handleReset" :disabled="loading">
              <el-icon><RefreshLeft /></el-icon>重置默认
            </el-button>
          </div>
        </div>
      </template>

      <!-- 字段列表 -->
      <el-table
        :data="fieldList"
        v-loading="loading"
        row-key="id"
        border
        stripe
      >
        <el-table-column type="index" width="50" label="序号" />
        
        <el-table-column prop="field_key" label="字段标识" width="120" />
        
        <el-table-column prop="field_name" label="字段名称" width="150">
          <template #default="{ row }">
            <el-input
              v-if="row.editing"
              v-model="row.field_name"
              size="small"
              maxlength="100"
            />
            <span v-else>{{ row.field_name }}</span>
          </template>
        </el-table-column>
        
        <el-table-column prop="field_type" label="数据类型" width="120">
          <template #default="{ row }">
            <el-select v-if="row.editing" v-model="row.field_type" size="small">
              <el-option label="文本" value="string" />
              <el-option label="长文本" value="text" />
              <el-option label="数字" value="number" />
              <el-option label="下拉选择" value="select" />
              <el-option label="日期" value="date" />
              <el-option label="布尔值" value="boolean" />
            </el-select>
            <el-tag v-else :type="getFieldTypeTag(row.field_type)">
              {{ getFieldTypeLabel(row.field_type) }}
            </el-tag>
          </template>
        </el-table-column>
        
        <el-table-column prop="field_width" label="列宽" width="100">
          <template #default="{ row }">
            <el-input-number
              v-if="row.editing"
              v-model="row.field_width"
              size="small"
              :min="50"
              :max="500"
              :step="10"
            />
            <span v-else>{{ row.field_width }}px</span>
          </template>
        </el-table-column>
        
        <el-table-column prop="is_visible" label="显示" width="80" align="center">
          <template #default="{ row }">
            <el-switch
              v-model="row.is_visible"
              :disabled="row.is_system"
              @change="(val) => handleVisibleChange(row, val)"
            />
          </template>
        </el-table-column>
        
        <el-table-column prop="is_required" label="必填" width="80" align="center">
          <template #default="{ row }">
            <el-switch
              v-model="row.is_required"
              :disabled="!row.editing"
            />
          </template>
        </el-table-column>
        
        <el-table-column prop="is_searchable" label="可搜索" width="80" align="center">
          <template #default="{ row }">
            <el-switch
              v-model="row.is_searchable"
              :disabled="!row.editing"
            />
          </template>
        </el-table-column>
        
        <el-table-column prop="is_sortable" label="可排序" width="80" align="center">
          <template #default="{ row }">
            <el-switch
              v-model="row.is_sortable"
              :disabled="!row.editing"
            />
          </template>
        </el-table-column>
        
        <el-table-column prop="field_order" label="顺序" width="100">
          <template #default="{ row }">
            <el-input-number
              v-if="row.editing"
              v-model="row.field_order"
              size="small"
              :min="0"
              :max="999"
            />
            <span v-else>{{ row.field_order }}</span>
          </template>
        </el-table-column>
        
        <el-table-column label="操作" width="200" fixed="right">
          <template #default="{ row }">
            <template v-if="row.editing">
              <el-button link type="primary" size="small" @click="handleSave(row)">
                保存
              </el-button>
              <el-button link size="small" @click="handleCancel(row)">
                取消
              </el-button>
            </template>
            <template v-else>
              <el-button link type="primary" size="small" @click="handleEdit(row)">
                编辑
              </el-button>
              <el-button link type="primary" size="small" @click="handleConfigDetail(row)">
                详细配置
              </el-button>
              <el-button 
                link 
                type="danger" 
                size="small" 
                @click="handleDelete(row)"
                :disabled="row.is_system"
              >
                删除
              </el-button>
            </template>
          </template>
        </el-table-column>
      </el-table>
    </el-card>

    <!-- 添加/编辑字段对话框 -->
    <el-dialog
      v-model="dialogVisible"
      :title="isEdit ? '编辑字段' : '添加字段'"
      width="600px"
      destroy-on-close
    >
      <el-form
        ref="formRef"
        :model="form"
        :rules="rules"
        label-width="100px"
      >
        <el-form-item label="字段标识" prop="field_key">
          <el-input 
            v-model="form.field_key" 
            placeholder="英文字母和下划线，如：custom_field"
            :disabled="isEdit"
          />
        </el-form-item>
        
        <el-form-item label="字段名称" prop="field_name">
          <el-input 
            v-model="form.field_name" 
            placeholder="中文显示名称，如：自定义字段"
            maxlength="100"
            show-word-limit
          />
        </el-form-item>
        
        <el-form-item label="数据类型" prop="field_type">
          <el-select v-model="form.field_type" placeholder="选择数据类型">
            <el-option label="文本（单行）" value="string" />
            <el-option label="长文本（多行）" value="text" />
            <el-option label="数字" value="number" />
            <el-option label="下拉选择" value="select" />
            <el-option label="日期" value="date" />
            <el-option label="布尔值" value="boolean" />
          </el-select>
        </el-form-item>
        
        <el-form-item label="列宽" prop="field_width">
          <el-slider v-model="form.field_width" :min="50" :max="500" :step="10" show-stops />
          <span class="slider-value">{{ form.field_width }}px</span>
        </el-form-item>
        
        <el-form-item label="显示顺序" prop="field_order">
          <el-input-number v-model="form.field_order" :min="0" :max="999" />
        </el-form-item>
        
        <el-form-item label="字段选项">
          <el-row :gutter="10">
            <el-col :span="8">
              <el-checkbox v-model="form.is_visible">显示</el-checkbox>
            </el-col>
            <el-col :span="8">
              <el-checkbox v-model="form.is_required">必填</el-checkbox>
            </el-col>
            <el-col :span="8">
              <el-checkbox v-model="form.is_searchable">可搜索</el-checkbox>
            </el-col>
          </el-row>
          <el-row :gutter="10" style="margin-top: 10px;">
            <el-col :span="8">
              <el-checkbox v-model="form.is_sortable">可排序</el-checkbox>
            </el-col>
          </el-row>
        </el-form-item>
        
        <el-form-item label="默认值" prop="default_value">
          <el-input v-model="form.default_value" placeholder="字段默认值" />
        </el-form-item>
        
        <el-form-item label="占位提示" prop="placeholder">
          <el-input v-model="form.placeholder" placeholder="输入框提示文字" />
        </el-form-item>
        
        <el-form-item label="下拉选项" prop="options" v-if="form.field_type === 'select'">
          <el-input
            v-model="optionsText"
            type="textarea"
            :rows="3"
            placeholder="每行一个选项"
          />
        </el-form-item>
        
        <el-form-item label="验证规则" prop="validation_rule">
          <el-input v-model="form.validation_rule" placeholder="正则表达式或其他验证规则" />
        </el-form-item>
        
        <el-form-item label="字段说明" prop="help_text">
          <el-input 
            v-model="form.help_text" 
            type="textarea" 
            :rows="2"
            placeholder="字段的说明文字"
          />
        </el-form-item>
      </el-form>
      
      <template #footer>
        <el-button @click="dialogVisible = false">取消</el-button>
        <el-button type="primary" @click="handleSubmit" :loading="submitting">
          保存
        </el-button>
      </template>
    </el-dialog>

    <!-- 导入对话框 -->
    <el-dialog v-model="importVisible" title="导入字段配置" width="500px">
      <el-upload
        drag
        action="/api/customer-field-config/import/json"
        :headers="uploadHeaders"
        :on-success="handleImportSuccess"
        :on-error="handleImportError"
        accept=".json"
      >
        <el-icon class="el-icon--upload"><upload-filled /></el-icon>
        <div class="el-upload__text">
          拖拽文件到此处或 <em>点击上传</em>
        </div>
        <template #tip>
          <div class="el-upload__tip">
            支持 .json 格式的字段配置文件
          </div>
        </template>
      </el-upload>
    </el-dialog>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive, onMounted, computed } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { Plus, Upload, Download, RefreshLeft, UploadFilled } from '@element-plus/icons-vue'
import request from '@/api/request'

// ============ 响应式数据 ============
const loading = ref(false)
const submitting = ref(false)
const dialogVisible = ref(false)
const importVisible = ref(false)
const isEdit = ref(false)
const fieldList = ref([])
const formRef = ref(null)
const optionsText = ref('')

const form = reactive({
  id: null,
  field_key: '',
  field_name: '',
  field_type: 'string',
  field_width: 120,
  field_order: 0,
  is_visible: true,
  is_required: false,
  is_searchable: false,
  is_sortable: true,
  default_value: '',
  placeholder: '',
  options: [],
  validation_rule: '',
  help_text: '',
  width_class: 'medium'
})

const rules = {
  field_key: [
    { required: true, message: '请输入字段标识', trigger: 'blur' },
    { pattern: /^[a-zA-Z_][a-zA-Z0-9_]*$/, message: '字段标识只能包含英文字母、数字和下划线', trigger: 'blur' }
  ],
  field_name: [
    { required: true, message: '请输入字段名称', trigger: 'blur' },
    { max: 100, message: '最多100个字符', trigger: 'blur' }
  ],
  field_type: [
    { required: true, message: '请选择数据类型', trigger: 'change' }
  ]
}

const uploadHeaders = computed(() => {
  const token = localStorage.getItem('token')
  return {
    'Authorization': 'Bearer ' + token
  }
})

// ============ 方法 ============

// 获取字段列表
async function fetchFieldList() {
  loading.value = true
  try {
    const res = await request.get('/customer-field-config/list')
    if (res.code === 200) {
      fieldList.value = res.data.list.map(item => ({
        ...item,
        editing: false,
        originalData: { ...item }
      }))
    } else {
      ElMessage.error(res.message || '获取字段列表失败')
    }
  } catch (error) {
    console.error('获取字段列表失败:', error)
    ElMessage.error('获取字段列表失败')
  } finally {
    loading.value = false
  }
}

// 添加字段
function handleAdd() {
  isEdit.value = false
  resetForm()
  dialogVisible.value = true
}

// 编辑字段
function handleEdit(row) {
  isEdit.value = true
  Object.assign(form, row)
  if (row.options && Array.isArray(row.options)) {
    optionsText.value = row.options.join('\n')
  }
  dialogVisible.value = true
}

// 保存编辑（行内编辑）
async function handleSave(row) {
  try {
    const res = await request.put('/customer-field-config/' + row.id, {
      field_name: row.field_name,
      field_type: row.field_type,
      field_width: row.field_width,
      field_order: row.field_order,
      is_visible: row.is_visible,
      is_required: row.is_required,
      is_searchable: row.is_searchable,
      is_sortable: row.is_sortable
    })
    
    if (res.code === 200) {
      row.editing = false
      row.originalData = { ...row }
      ElMessage.success('保存成功')
    } else {
      ElMessage.error(res.message || '保存失败')
    }
  } catch (error) {
    /* 保存失败 */
    ElMessage.error('保存失败')
  }
}

// 取消编辑
function handleCancel(row) {
  Object.assign(row, row.originalData)
  row.editing = false
}

// 删除字段
async function handleDelete(row) {
  try {
    await ElMessageBox.confirm(
      '确定删除字段 "' + row.field_name + '" 吗？',
      '确认删除',
      { type: 'warning' }
    )
    
    const res = await request.delete('/customer-field-config/' + row.id)
    if (res.code === 200) {
      ElMessage.success('删除成功')
      fetchFieldList()
    } else {
      ElMessage.error(res.message || '删除失败')
    }
  } catch (error) {
    if (error !== 'cancel') {
      /* 删除失败 */
      ElMessage.error('删除失败')
    }
  }
}

// 可见性切换
async function handleVisibleChange(row, val) {
  try {
    const res = await request.put('/customer-field-config/' + row.id, {
      is_visible: val
    })
    if (res.code !== 200) {
      row.is_visible = !val
      ElMessage.error(res.message || '更新失败')
    }
  } catch (error) {
    row.is_visible = !val
    ElMessage.error('更新失败')
  }
}

// 提交表单
async function handleSubmit() {
  if (!formRef.value) return
  
  await formRef.value.validate(async (valid) => {
    if (!valid) return
    
    submitting.value = true
    try {
      // 处理下拉选项
      if (form.field_type === 'select' && optionsText.value) {
        form.options = optionsText.value.split('\n').filter(item => item.trim())
      }
      
      const url = isEdit.value 
        ? '/api/customer-field-config/' + form.id
        : '/api/customer-field-config/'
      const method = isEdit.value ? 'put' : 'post'
      
      const res = await request[method](url, form)
      
      if (res.code === 200) {
        ElMessage.success(isEdit.value ? '更新成功' : '创建成功')
        dialogVisible.value = false
        fetchFieldList()
      } else {
        ElMessage.error(res.message || '操作失败')
      }
    } catch (error) {
      /* 提交失败 */
      ElMessage.error('提交失败')
    } finally {
      submitting.value = false
    }
  })
}

// 导出配置
async function handleExport() {
  try {
    const res = await request.get('/customer-field-config/export/json')
    if (res.code === 200) {
      const blob = new Blob([JSON.stringify(res.data, null, 2)], { type: 'application/json' })
      const link = document.createElement('a')
      link.href = URL.createObjectURL(blob)
      link.download = 'customer_field_config_' + new Date().toISOString().slice(0, 10) + '.json'
      link.click()
      ElMessage.success('导出成功')
    } else {
      ElMessage.error(res.message || '导出失败')
    }
  } catch (error) {
    console.error('导出失败:', error)
    ElMessage.error('导出失败')
  }
}

// 导入配置
function handleImport() {
  importVisible.value = true
}

function handleImportSuccess(response) {
  if (response.code === 200) {
    ElMessage.success('导入成功: ' + response.data.imported + '个字段')
    importVisible.value = false
    fetchFieldList()
  } else {
    ElMessage.error(response.message || '导入失败')
  }
}

function handleImportError(error) {
  ElMessage.error('导入失败: ' + (error.message || '未知错误'))
}

// 重置默认
async function handleReset() {
  try {
    await ElMessageBox.confirm(
      '确定重置为默认字段配置吗？自定义字段将被删除！',
      '确认重置',
      { type: 'warning' }
    )
    
    const res = await request.post('/customer-field-config/reset')
    if (res.code === 200) {
      ElMessage.success('重置成功')
      fetchFieldList()
    } else {
      ElMessage.error(res.message || '重置失败')
    }
  } catch (error) {
    if (error !== 'cancel') {
      /* 重置失败 */
      ElMessage.error('重置失败')
    }
  }
}

// 详细配置
function handleConfigDetail(row) {
  handleEdit(row)
}

// 重置表单
function resetForm() {
  form.id = null
  form.field_key = ''
  form.field_name = ''
  form.field_type = 'string'
  form.field_width = 120
  form.field_order = fieldList.value.length
  form.is_visible = true
  form.is_required = false
  form.is_searchable = false
  form.is_sortable = true
  form.default_value = ''
  form.placeholder = ''
  form.options = []
  form.validation_rule = ''
  form.help_text = ''
  form.width_class = 'medium'
  optionsText.value = ''
}

// 获取字段类型标签
function getFieldTypeTag(type) {
  const tagMap = {
    'string': '',
    'text': 'info',
    'number': 'success',
    'select': 'warning',
    'date': 'danger',
    'boolean': 'info'
  }
  return tagMap[type] || ''
}

// 获取字段类型标签文字
function getFieldTypeLabel(type) {
  const labelMap = {
    'string': '文本',
    'text': '长文本',
    'number': '数字',
    'select': '下拉选择',
    'date': '日期',
    'boolean': '布尔值'
  }
  return labelMap[type] || type
}

// ============ 生命周期 ============
onMounted(() => {
  fetchFieldList()
})
</script>

<style scoped>
.customer-field-config {
  padding: 20px;
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.header-actions {
  display: flex;
  gap: 10px;
}

.slider-value {
  margin-left: 10px;
  color: #606266;
}
</style>
