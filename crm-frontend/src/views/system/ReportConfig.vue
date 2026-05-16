<template>
  <div class="report-config-manager">
    <!-- 页面标题 -->
    <div class="page-header">
      <h2><el-icon><Setting /></el-icon> 报表自定义配置</h2>
      <p>自定义各模块的查询条件、表格字段和表单弹窗</p>
    </div>

    <!-- 工具栏 -->
    <div class="toolbar">
      <div class="toolbar-left">
        <el-select v-model="filterModule" placeholder="选择模块" clearable style="width: 160px" @change="loadData">
          <el-option label="线索管理" value="lead" />
          <el-option label="客户管理" value="customer" />
          <el-option label="商机管理" value="opportunity" />
          <el-option label="合同管理" value="contract" />
        </el-select>
        <el-button type="primary" @click="showCreateDialog">
          <el-icon><Plus /></el-icon> 新建配置
        </el-button>
        <el-button type="success" @click="handleInitDefaults">
          <el-icon><Refresh /></el-icon> 初始化默认配置
        </el-button>
      </div>
    </div>

    <!-- 配置列表 -->
    <el-table :data="configList" v-loading="loading" border stripe>
      <el-table-column prop="config_name" label="配置名称" min-width="180" />
      <el-table-column prop="config_code" label="配置编码" width="180" />
      <el-table-column prop="module_type" label="模块类型" width="120">
        <template #default="{ row }">
          <el-tag :type="getModuleType(row.module_type)">{{ getModuleLabel(row.module_type) }}</el-tag>
        </template>
      </el-table-column>
      <el-table-column prop="config_type" label="配置类型" width="100">
        <template #default="{ row }">
          <el-tag :type="row.config_type === 'system' ? 'danger' : 'primary'" size="small">
            {{ row.config_type === 'system' ? '系统' : '自定义' }}
          </el-tag>
        </template>
      </el-table-column>
      <el-table-column prop="is_default" label="是否默认" width="100" align="center">
        <template #default="{ row }">
          <el-tag :type="row.is_default ? 'success' : 'info'" size="small">
            {{ row.is_default ? '是' : '否' }}
          </el-tag>
        </template>
      </el-table-column>
      <el-table-column prop="is_active" label="状态" width="80" align="center">
        <template #default="{ row }">
          <el-switch
            v-model="row.is_active"
            :active-value="1"
            :inactive-value="0"
            @change="(val) => handleToggleActive(row, val)"
          />
        </template>
      </el-table-column>
      <el-table-column prop="description" label="描述" min-width="200" show-overflow-tooltip />
      <el-table-column prop="create_time" label="创建时间" width="170" />
      <el-table-column label="操作" width="280" fixed="right">
        <template #default="{ row }">
          <el-button type="primary" link @click="showEditDialog(row)">编辑</el-button>
          <el-button type="success" link @click="handleSetDefault(row)" v-if="!row.is_default">设为默认</el-button>
          <el-button type="warning" link @click="showPreviewDialog(row)">预览</el-button>
          <el-button type="danger" link @click="handleDelete(row)" v-if="row.config_type !== 'system' || !row.is_default">删除</el-button>
        </template>
      </el-table-column>
    </el-table>

    <el-pagination
      v-model:current-page="pagination.page"
      v-model:page-size="pagination.size"
      :total="pagination.total"
      :page-sizes="[10, 20, 50]"
      layout="total, sizes, prev, pager, next, jumper"
      @current-change="loadData"
      @size-change="loadData"
      style="margin-top: 20px; justify-content: flex-end"
    />

    <!-- 新建/编辑配置弹窗 -->
    <el-dialog
      v-model="dialogVisible"
      :title="isEdit ? '编辑报表配置' : '新建报表配置'"
      width="90%"
      top="5vh"
      destroy-on-close
    >
      <el-form :model="form" :rules="rules" ref="formRef" label-width="120px">
        <el-row :gutter="20">
          <el-col :span="8">
            <el-form-item label="配置名称" prop="config_name">
              <el-input v-model="form.config_name" placeholder="请输入配置名称" />
            </el-form-item>
          </el-col>
          <el-col :span="8">
            <el-form-item label="配置编码" prop="config_code">
              <el-input v-model="form.config_code" placeholder="请输入唯一编码" :disabled="isEdit" />
            </el-form-item>
          </el-col>
          <el-col :span="8">
            <el-form-item label="模块类型" prop="module_type">
              <el-select v-model="form.module_type" placeholder="选择模块" style="width: 100%" :disabled="isEdit">
                <el-option label="线索管理" value="lead" />
                <el-option label="客户管理" value="customer" />
                <el-option label="商机管理" value="opportunity" />
                <el-option label="合同管理" value="contract" />
              </el-select>
            </el-form-item>
          </el-col>
        </el-row>
        <el-row :gutter="20">
          <el-col :span="12">
            <el-form-item label="描述">
              <el-input v-model="form.description" type="textarea" :rows="2" placeholder="请输入配置描述" />
            </el-form-item>
          </el-col>
          <el-col :span="6">
            <el-form-item label="设为默认">
              <el-switch v-model="form.is_default" :active-value="1" :inactive-value="0" />
            </el-form-item>
          </el-col>
        </el-row>

        <!-- Tab页签：分别配置查询条件、表格列、表单字段 -->
        <el-tabs v-model="activeTab" type="border-card">
          <!-- 查询条件配置 -->
          <el-tab-pane label="查询条件配置" name="search">
            <div class="config-section-header">
              <span>配置报表页面的搜索查询条件</span>
              <el-button type="primary" size="small" @click="addSearchField">
                <el-icon><Plus /></el-icon> 添加查询条件
              </el-button>
            </div>
            <el-table :data="form.search_fields" border size="small" max-height="400">
              <el-table-column prop="field" label="字段名" width="150">
                <template #default="{ row, $index }">
                  <el-input v-model="row.field" size="small" placeholder="如: keyword" />
                </template>
              </el-table-column>
              <el-table-column prop="label" label="显示标签" width="120">
                <template #default="{ row }">
                  <el-input v-model="row.label" size="small" placeholder="如: 关键词" />
                </template>
              </el-table-column>
              <el-table-column prop="type" label="组件类型" width="130">
                <template #default="{ row }">
                  <el-select v-model="row.type" size="small" style="width: 100%">
                    <el-option label="输入框" value="input" />
                    <el-option label="下拉框" value="select" />
                    <el-option label="日期" value="date" />
                    <el-option label="日期范围" value="daterange" />
                    <el-option label="数字" value="number" />
                  </el-select>
                </template>
              </el-table-column>
              <el-table-column prop="placeholder" label="占位符" width="180">
                <template #default="{ row }">
                  <el-input v-model="row.placeholder" size="small" placeholder="占位提示文字" />
                </template>
              </el-table-column>
              <el-table-column prop="width" label="宽度" width="80">
                <template #default="{ row }">
                  <el-input-number v-model="row.width" size="small" :min="80" :max="500" />
                </template>
              </el-table-column>
              <el-table-column prop="visible" label="显示" width="70" align="center">
                <template #default="{ row }">
                  <el-switch v-model="row.visible" size="small" />
                </template>
              </el-table-column>
              <el-table-column label="操作" width="80" align="center">
                <template #default="{ $index }">
                  <el-button type="danger" link size="small" @click="removeSearchField($index)">
                    <el-icon><Delete /></el-icon>
                  </el-button>
                </template>
              </el-table-column>
            </el-table>
          </el-tab-pane>

          <!-- 表格列配置 -->
          <el-tab-pane label="表格列配置" name="table">
            <div class="config-section-header">
              <span>配置数据表格的显示列</span>
              <el-button type="primary" size="small" @click="addTableColumn">
                <el-icon><Plus /></el-icon> 添加列
              </el-button>
            </div>
            <el-table :data="form.table_columns" border size="small" max-height="400">
              <el-table-column prop="prop" label="属性名" width="150">
                <template #default="{ row }">
                  <el-input v-model="row.prop" size="small" placeholder="如: company_name" />
                </template>
              </el-table-column>
              <el-table-column prop="label" label="列标题" width="120">
                <template #default="{ row }">
                  <el-input v-model="row.label" size="small" placeholder="如: 企业名称" />
                </template>
              </el-table-column>
              <el-table-column prop="width" label="宽度" width="90">
                <template #default="{ row }">
                  <el-input-number v-model="row.width" size="small" :min="50" :max="500" />
                </template>
              </el-table-column>
              <el-table-column prop="min_width" label="最小宽度" width="100">
                <template #default="{ row }">
                  <el-input-number v-model="row.min_width" size="small" :min="80" :max="500" />
                </template>
              </el-table-column>
              <el-table-column prop="sortable" label="可排序" width="80" align="center">
                <template #default="{ row }">
                  <el-switch v-model="row.sortable" size="small" />
                </template>
              </el-table-column>
              <el-table-column prop="fixed" label="固定列" width="100">
                <template #default="{ row }">
                  <el-select v-model="row.fixed" size="small" clearable style="width: 100%">
                    <el-option label="左侧" value="left" />
                    <el-option label="右侧" value="right" />
                  </el-select>
                </template>
              </el-table-column>
              <el-table-column prop="visible" label="显示" width="70" align="center">
                <template #default="{ row }">
                  <el-switch v-model="row.visible" size="small" />
                </template>
              </el-table-column>
              <el-table-column label="操作" width="80" align="center">
                <template #default="{ $index }">
                  <el-button type="danger" link size="small" @click="removeTableColumn($index)">
                    <el-icon><Delete /></el-icon>
                  </el-button>
                </template>
              </el-table-column>
            </el-table>
          </el-tab-pane>

          <!-- 表单字段配置 -->
          <el-tab-pane label="表单弹窗配置" name="form">
            <div class="config-section-header">
              <span>配置新增/编辑弹窗的表单字段</span>
              <el-button type="primary" size="small" @click="addFormField">
                <el-icon><Plus /></el-icon> 添加字段
              </el-button>
            </div>
            <el-table :data="form.form_fields" border size="small" max-height="400">
              <el-table-column prop="field" label="字段名" width="150">
                <template #default="{ row }">
                  <el-input v-model="row.field" size="small" placeholder="如: company_name" />
                </template>
              </el-table-column>
              <el-table-column prop="label" label="标签" width="120">
                <template #default="{ row }">
                  <el-input v-model="row.label" size="small" placeholder="如: 企业名称" />
                </template>
              </el-table-column>
              <el-table-column prop="type" label="组件类型" width="120">
                <template #default="{ row }">
                  <el-select v-model="row.type" size="small" style="width: 100%">
                    <el-option label="输入框" value="input" />
                    <el-option label="下拉框" value="select" />
                    <el-option label="文本域" value="textarea" />
                    <el-option label="日期" value="date" />
                    <el-option label="数字" value="number" />
                    <el-option label="单选" value="radio" />
                    <el-option label="多选" value="checkbox" />
                  </el-select>
                </template>
              </el-table-column>
              <el-table-column prop="span" label="栅格" width="70">
                <template #default="{ row }">
                  <el-select v-model="row.span" size="small" style="width: 100%">
                    <el-option :label="12" :value="12" />
                    <el-option :label="24" :value="24" />
                  </el-select>
                </template>
              </el-table-column>
              <el-table-column prop="required" label="必填" width="70" align="center">
                <template #default="{ row }">
                  <el-switch v-model="row.required" size="small" />
                </template>
              </el-table-column>
              <el-table-column prop="visible" label="显示" width="70" align="center">
                <template #default="{ row }">
                  <el-switch v-model="row.visible" size="small" />
                </template>
              </el-table-column>
              <el-table-column label="操作" width="80" align="center">
                <template #default="{ $index }">
                  <el-button type="danger" link size="small" @click="removeFormField($index)">
                    <el-icon><Delete /></el-icon>
                  </el-button>
                </template>
              </el-table-column>
            </el-table>
          </el-tab-pane>
        </el-tabs>
      </el-form>
      <template #footer>
        <el-button @click="dialogVisible = false">取消</el-button>
        <el-button type="primary" @click="handleSubmit" :loading="submitLoading">保存配置</el-button>
      </template>
    </el-dialog>

    <!-- 预览弹窗 -->
    <el-dialog v-model="previewVisible" title="配置预览" width="80%" top="5vh">
      <el-descriptions :column="2" border>
        <el-descriptions-item label="配置名称">{{ previewData?.config_name }}</el-descriptions-item>
        <el-descriptions-item label="配置编码">{{ previewData?.config_code }}</el-descriptions-item>
        <el-descriptions-item label="模块类型">{{ getModuleLabel(previewData?.module_type) }}</el-descriptions-item>
        <el-descriptions-item label="配置类型">{{ previewData?.config_type === 'system' ? '系统' : '自定义' }}</el-descriptions-item>
        <el-descriptions-item label="查询条件数">{{ previewData?.search_fields?.length || 0 }} 个</el-descriptions-item>
        <el-descriptions-item label="表格列数">{{ previewData?.table_columns?.length || 0 }} 列</el-descriptions-item>
        <el-descriptions-item label="表单字段数">{{ previewData?.form_fields?.length || 0 }} 个</el-descriptions-item>
        <el-descriptions-item label="描述" :span="2">{{ previewData?.description || '-' }}</el-descriptions-item>
      </el-descriptions>
      
      <el-divider content-position="left">查询条件预览</el-divider>
      <div class="preview-search">
        <div v-for="field in (previewData?.search_fields || [])" :key="field.field" class="preview-field">
          <el-tag>{{ field.label }}</el-tag>
          <span class="field-type">{{ field.type }}</span>
        </div>
      </div>

      <el-divider content-position="left">表格列预览</el-divider>
      <div class="preview-table">
        <el-tag v-for="col in (previewData?.table_columns || [])" :key="col.prop" class="preview-col">
          {{ col.label }}
        </el-tag>
      </div>

      <el-divider content-position="left">表单字段预览</el-divider>
      <div class="preview-form">
        <el-tag v-for="field in (previewData?.form_fields || [])" :key="field.field" class="preview-field-item">
          {{ field.label }}<span v-if="field.required" class="required-mark">*</span>
        </el-tag>
      </div>
    </el-dialog>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { Setting, Plus, Refresh, Delete } from '@element-plus/icons-vue'
import {
  getReportConfigList,
  createReportConfig,
  updateReportConfig,
  deleteReportConfig,
  setAsDefaultConfig,
  initDefaultConfigs
} from '@/api/reportConfig'

const loading = ref(false)
const submitLoading = ref(false)
const dialogVisible = ref(false)
const isEdit = ref(false)
const formRef = ref()
const configList = ref([])
const filterModule = ref('')
const activeTab = ref('search')
const previewVisible = ref(false)
const previewData = ref(null)

const pagination = reactive({ page: 1, size: 20, total: 0 })

const form = reactive({
  id: null,
  config_name: '',
  config_code: '',
  module_type: '',
  description: '',
  is_default: 0,
  search_fields: [],
  table_columns: [],
  form_fields: []
})

const rules = {
  config_name: [{ required: true, message: '请输入配置名称', trigger: 'blur' }],
  config_code: [{ required: true, message: '请输入配置编码', trigger: 'blur' }],
  module_type: [{ required: true, message: '请选择模块类型', trigger: 'change' }]
}

const getModuleType = (type) => {
  const map = { lead: '', customer: 'success', opportunity: 'warning', contract: 'danger' }
  return map[type] || 'info'
}

const getModuleLabel = (type) => {
  const map = { lead: '线索管理', customer: '客户管理', opportunity: '商机管理', contract: '合同管理' }
  return map[type] || type
}

const loadData = async () => {
  loading.value = true
  try {
    const params = { page: pagination.page, size: pagination.size }
    if (filterModule.value) params.module_type = filterModule.value
    const res = await getReportConfigList(params)
    configList.value = res.data.items
    pagination.total = res.data.total
  } catch (e) {
    ElMessage.error('加载失败')
  } finally {
    loading.value = false
  }
}

const showCreateDialog = () => {
  isEdit.value = false
  Object.assign(form, {
    id: null,
    config_name: '',
    config_code: '',
    module_type: '',
    description: '',
    is_default: 0,
    search_fields: [],
    table_columns: [],
    form_fields: []
  })
  activeTab.value = 'search'
  dialogVisible.value = true
}

const showEditDialog = (row) => {
  isEdit.value = true
  Object.assign(form, {
    id: row.id,
    config_name: row.config_name,
    config_code: row.config_code,
    module_type: row.module_type,
    description: row.description || '',
    is_default: row.is_default,
    search_fields: JSON.parse(JSON.stringify(row.search_fields || [])),
    table_columns: JSON.parse(JSON.stringify(row.table_columns || [])),
    form_fields: JSON.parse(JSON.stringify(row.form_fields || []))
  })
  activeTab.value = 'search'
  dialogVisible.value = true
}

const addSearchField = () => {
  form.search_fields.push({
    field: '',
    label: '',
    type: 'input',
    placeholder: '',
    width: 150,
    visible: true
  })
}

const removeSearchField = (index) => {
  form.search_fields.splice(index, 1)
}

const addTableColumn = () => {
  form.table_columns.push({
    prop: '',
    label: '',
    width: null,
    min_width: null,
    sortable: false,
    fixed: null,
    visible: true,
    show_overflow_tooltip: false
  })
}

const removeTableColumn = (index) => {
  form.table_columns.splice(index, 1)
}

const addFormField = () => {
  form.form_fields.push({
    field: '',
    label: '',
    type: 'input',
    span: 12,
    required: false,
    visible: true
  })
}

const removeFormField = (index) => {
  form.form_fields.splice(index, 1)
}

const handleSubmit = async () => {
  if (!formRef.value) return
  await formRef.value.validate(async (valid) => {
    if (!valid) return
    
    // 校验必填项
    if (form.search_fields.length === 0 && form.table_columns.length === 0 && form.form_fields.length === 0) {
      ElMessage.warning('至少需要配置一项内容')
      return
    }

    submitLoading.value = true
    try {
      const data = {
        ...form,
        search_fields: form.search_fields,
        table_columns: form.table_columns,
        form_fields: form.form_fields
      }
      
      if (isEdit.value) {
        await updateReportConfig(form.id, data)
        ElMessage.success('更新成功')
      } else {
        await createReportConfig(data)
        ElMessage.success('创建成功')
      }
      dialogVisible.value = false
      loadData()
    } catch (e) {
      ElMessage.error(isEdit.value ? '更新失败' : '创建失败')
    } finally {
      submitLoading.value = false
    }
  })
}

const handleSetDefault = async (row) => {
  try {
    await ElMessageBox.confirm('确定将"' + row.config_name + '"设置为' + getModuleLabel(row.module_type) + '的默认配置吗?', '提示', { type: 'info' })
    await setAsDefaultConfig(row.id)
    ElMessage.success('已设置为默认配置')
    loadData()
  } catch (e) {
    if (e !== 'cancel') ElMessage.error('设置失败')
  }
}

const handleDelete = async (row) => {
  try {
    await ElMessageBox.confirm('确定删除配置"' + row.config_name + '"吗？此操作不可恢复', '警告', { type: 'warning' })
    await deleteReportConfig(row.id)
    ElMessage.success('删除成功')
    loadData()
  } catch (e) {
    if (e !== 'cancel') ElMessage.error('删除失败')
  }
}

const handleToggleActive = async (row, val) => {
  try {
    await updateReportConfig(row.id, { is_active: val })
    ElMessage.success(val ? '已启用' : '已禁用')
  } catch (e) {
    row.is_active = val ? 0 : 1
    ElMessage.error('操作失败')
  }
}

const handleInitDefaults = async () => {
  try {
    await ElMessageBox.confirm('确定要初始化默认配置吗？这将为每个模块创建默认的报表配置', '提示', { type: 'info' })
    await initDefaultConfigs()
    ElMessage.success('初始化成功')
    loadData()
  } catch (e) {
    if (e !== 'cancel') ElMessage.error('初始化失败')
  }
}

const showPreviewDialog = (row) => {
  previewData.value = row
  previewVisible.value = true
}

onMounted(() => {
  loadData()
})
</script>

<style scoped>
.report-config-manager { padding: 12px; }

.page-header {
  margin-bottom: 16px;
  padding-bottom: 12px;
  border-bottom: 2px solid #409eff;
}
.page-header h2 {
  display: flex;
  align-items: center;
  gap: 8px;
  margin: 0 0 6px 0;
  font-size: 20px;
  color: #303133;
}
.page-header p { margin: 0; font-size: 13px; color: #909399; }

.toolbar {
  margin-bottom: 12px;
  display: flex;
  justify-content: space-between;
  align-items: center;
}
.toolbar-left { display: flex; gap: 8px; }

.config-section-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 12px;
  font-weight: 600;
  color: #303133;
}

.preview-search,
.preview-table,
.preview-form {
  display: flex;
  flex-wrap: wrap;
  gap: 10px;
  padding: 12px;
  background: #f5f7fa;
  border-radius: 4px;
}

.preview-field,
.preview-field-item,
.preview-col {
  display: inline-flex;
  align-items: center;
  gap: 6px;
}

.field-type {
  font-size: 12px;
  color: #909399;
}

.required-mark {
  color: #f56c6c;
  margin-left: 2px;
}
</style>
