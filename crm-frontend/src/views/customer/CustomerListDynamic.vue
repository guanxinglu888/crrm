<template>
  <div class="customer-list-dynamic">
    <el-card>
      <template #header>
        <div class="card-header">
          <span>客户管理（动态字段）</span>
          <div class="header-actions">
            <el-button type="primary" @click="showCreateDialog">
              <el-icon><Plus /></el-icon>新建客户
            </el-button>
            <el-button @click="refreshFields">
              <el-icon><Refresh /></el-icon>刷新字段
            </el-button>
          </div>
        </div>
      </template>

      <!-- 搜索区域 -->
      <div class="search-bar">
        <el-input
          v-model="searchParams.keyword"
          placeholder="搜索关键词"
          style="width: 300px"
          @keyup.enter="handleSearch"
          clearable
        >
          <template #prefix>
            <el-icon><Search /></el-icon>
          </template>
        </el-input>
        <el-button type="primary" @click="handleSearch">
          <el-icon><Search /></el-icon>搜索
        </el-button>
      </div>

      <!-- 字段配置提示 -->
      <el-alert
        v-if="fieldConfigs.length > 0"
        :title="'当前显示 ' + fieldConfigs.length + ' 个字段（可在字段配置页面自定义）'"
        type="info"
        :closable="false"
        show-icon
        style="margin: 10px 0"
      />

      <!-- 动态数据表格 -->
      <el-table
        :data="customerList"
        v-loading="loading"
        border
        stripe
        row-key="id"
        @selection-change="handleSelectionChange"
      >
        <!-- 动态列 -->
        <template v-for="column in displayColumns" :key="column.field_key">
          <!-- 选择列 -->
          <el-table-column
            v-if="column.field_key === '_selection'"
            type="selection"
            :width="55"
          />

          <!-- 操作列 -->
          <el-table-column
            v-else-if="column.field_key === '_actions'"
            label="操作"
            :width="200"
            fixed="right"
          >
            <template #default="{ row }">
              <el-button link type="primary" size="small" @click="handleView(row)">
                查看
              </el-button>
              <el-button link type="primary" size="small" @click="handleEdit(row)">
                编辑
              </el-button>
              <el-button link type="danger" size="small" @click="handleDelete(row)">
                删除
              </el-button>
            </template>
          </el-table-column>

          <!-- 普通数据列 -->
          <el-table-column
            v-else
            :prop="column.field_key"
            :label="column.field_name"
            :width="column.field_width"
            :sortable="column.is_sortable ? 'custom' : false"
            show-overflow-tooltip
          >
            <template #default="{ row }">
              {{ formatFieldValue(row[column.field_key], column) }}
            </template>
          </el-table-column>
        </template>
      </el-table>

      <!-- 分页 -->
      <div class="pagination-wrapper">
        <el-pagination
          v-model:current-page="pagination.page"
          v-model:page-size="pagination.page_size"
          :total="pagination.total"
          :page-sizes="[10, 20, 50, 100]"
          layout="total, sizes, prev, pager, next, jumper"
          @size-change="handleSizeChange"
          @current-change="handlePageChange"
        />
      </div>
    </el-card>

    <!-- 新建/编辑对话框 -->
    <el-dialog
      v-model="dialogVisible"
      :title="isEdit ? '编辑客户' : '新建客户'"
      width="700px"
      destroy-on-close
    >
      <el-form
        ref="formRef"
        :model="customerForm"
        :rules="formRules"
        label-width="100px"
      >
        <el-row :gutter="20">
          <el-col :span="12">
            <el-form-item label="客户姓名" prop="name">
              <el-input v-model="customerForm.name" placeholder="请输入客户姓名" maxlength="50" />
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="联系电话" prop="phone">
              <el-input v-model="customerForm.phone" placeholder="请输入联系电话" />
            </el-form-item>
          </el-col>
        </el-row>

        <el-row :gutter="20">
          <el-col :span="12">
            <el-form-item label="电子邮箱" prop="email">
              <el-input v-model="customerForm.email" placeholder="请输入邮箱" />
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="公司名称" prop="company">
              <el-input v-model="customerForm.company" placeholder="请输入公司名称" />
            </el-form-item>
          </el-col>
        </el-row>

        <el-row :gutter="20">
          <el-col :span="12">
            <el-form-item label="所属行业">
              <el-select v-model="customerForm.industry" placeholder="请选择行业" style="width: 100%">
                <el-option label="IT/互联网" value="IT/互联网" />
                <el-option label="金融" value="金融" />
                <el-option label="制造业" value="制造业" />
                <el-option label="零售" value="零售" />
                <el-option label="教育" value="教育" />
                <el-option label="医疗" value="医疗" />
                <el-option label="房地产" value="房地产" />
                <el-option label="其他" value="其他" />
              </el-select>
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="客户状态">
              <el-select v-model="customerForm.status" placeholder="请选择状态" style="width: 100%">
                <el-option label="潜在客户" value="potential" />
                <el-option label="正式客户" value="formal" />
                <el-option label="流失客户" value="lost" />
              </el-select>
            </el-form-item>
          </el-col>
        </el-row>
      </el-form>

      <template #footer>
        <el-button @click="dialogVisible = false">取消</el-button>
        <el-button type="primary" @click="handleSubmit" :loading="submitting">
          保存
        </el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive, onMounted, computed } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { Plus, Search, Refresh } from '@element-plus/icons-vue'
import request from '@/api/request'

// ============ 响应式数据 ============
const loading = ref(false)
const submitting = ref(false)
const dialogVisible = ref(false)
const isEdit = ref(false)
const fieldConfigs = ref<any[]>([])
const customerList = ref<any[]>([])
const selectedRows = ref<any[]>([])
const formRef = ref(null)

const searchParams = reactive({
  keyword: '',
  industry: '',
  status: ''
})

const pagination = reactive({
  page: 1,
  page_size: 20,
  total: 0
})

const customerForm = reactive({
  id: null as number | null,
  name: '',
  phone: '',
  email: '',
  company: '',
  industry: '',
  status: ''
})

const formRules = {
  name: [
    { required: true, message: '请输入客户姓名', trigger: 'blur' }
  ]
}

// ============ 计算属性 ============
const displayColumns = computed(() => {
  // 如果有字段配置，按配置显示
  if (fieldConfigs.value.length > 0) {
    const visibleFields = fieldConfigs.value
      .filter(f => f.is_visible)
      .sort((a, b) => a.field_order - b.field_order)
    
    // 添加选择列和操作列
    return [
      { field_key: '_selection', field_name: '', field_width: 55 },
      ...visibleFields.map(f => ({
        field_key: f.field_key,
        field_name: f.field_name,
        field_width: f.field_width,
        field_type: f.field_type,
        is_sortable: f.is_sortable,
        options: f.options
      })),
      { field_key: '_actions', field_name: '操作', field_width: 200 }
    ]
  }
  
  // 默认显示列
  return [
    { field_key: '_selection', field_name: '', field_width: 55 },
    { field_key: 'name', field_name: '客户姓名', field_width: 120, is_sortable: true },
    { field_key: 'phone', field_name: '联系电话', field_width: 130, is_sortable: false },
    { field_key: 'email', field_name: '电子邮箱', field_width: 180, is_sortable: false },
    { field_key: 'company', field_name: '公司名称', field_width: 180, is_sortable: true },
    { field_key: 'industry', field_name: '所属行业', field_width: 100, is_sortable: true },
    { field_key: 'status', field_name: '客户状态', field_width: 100, is_sortable: true },
    { field_key: 'created_at', field_name: '创建时间', field_width: 160, is_sortable: true },
    { field_key: '_actions', field_name: '操作', field_width: 200 }
  ]
})

// ============ 方法 ============

// 获取字段配置
async function fetchFieldConfigs() {
  try {
    const res = await request.get('/customer-field-config/list')
    if (res.code === 200) {
      fieldConfigs.value = res.data.list
    }
  } catch (error) {
    console.error('获取字段配置失败:', error)
  }
}

// 获取客户列表
async function fetchCustomerList() {
  loading.value = true
  try {
    const res = await getCustomerList({
      page: pagination.page,
      page_size: pagination.page_size,
      keyword: searchParams.keyword,
      industry: searchParams.industry,
      status: searchParams.status
    })
    
    if (res.code === 200) {
      customerList.value = res.data.list || []
      pagination.total = res.data.total || 0
    } else {
      ElMessage.error(res.message || '获取客户列表失败')
    }
  } catch (error) {
    console.error('获取客户列表失败:', error)
    ElMessage.error('获取客户列表失败')
  } finally {
    loading.value = false
  }
}

// 格式化字段值
function formatFieldValue(value: any, column: any): string {
  if (value === null || value === undefined || value === '') {
    return '-'
  }
  
  switch (column.field_type) {
    case 'date':
    case 'datetime':
      return value ? new Date(value).toLocaleString('zh-CN') : '-'
    case 'boolean':
      return value ? '是' : '否'
    case 'select':
      // 如果有选项配置，显示选项文本
      if (column.options && Array.isArray(column.options)) {
        return column.options[value] || value
      }
      return value
    default:
      return String(value)
  }
}

// 刷新字段配置
function refreshFields() {
  fetchFieldConfigs()
  ElMessage.success('字段配置已刷新')
}

// 搜索
function handleSearch() {
  pagination.page = 1
  fetchCustomerList()
}

// 分页
function handleSizeChange() {
  pagination.page = 1
  fetchCustomerList()
}

function handlePageChange() {
  fetchCustomerList()
}

// 选择
function handleSelectionChange(selection: any[]) {
  selectedRows.value = selection
}

// 新建
function showCreateDialog() {
  isEdit.value = false
  Object.assign(customerForm, {
    id: null,
    name: '',
    phone: '',
    email: '',
    company: '',
    industry: '',
    status: 'potential'
  })
  dialogVisible.value = true
}

// 查看
function handleView(row: any) {
  ElMessage.info('查看客户: ' + row.name)
}

// 编辑
function handleEdit(row: any) {
  isEdit.value = true
  Object.assign(customerForm, row)
  dialogVisible.value = true
}

// 删除
async function handleDelete(row: any) {
  try {
    await ElMessageBox.confirm(
      '确定删除客户"' + row.name + '"吗？',
      '确认删除',
      { type: 'warning' }
    )
    
    const res = await request.delete('/customer/' + row.id)
    if (res.code === 200) {
      ElMessage.success('删除成功')
      fetchCustomerList()
    } else {
      ElMessage.error(res.message || '删除失败')
    }
  } catch (error) {
    if (error !== 'cancel') {
      ElMessage.error('删除失败')
    }
  }
}

// 提交表单
async function handleSubmit() {
  if (!formRef.value) return
  
  await formRef.value.validate(async (valid) => {
    if (!valid) return
    
    submitting.value = true
    try {
      const url = isEdit.value ? '/api/customer/' + customerForm.id : '/api/customer/'
      const method = isEdit.value ? 'put' : 'post'
      
      const res = await request[method](url, customerForm)
      
      if (res.code === 200) {
        ElMessage.success(isEdit.value ? '更新成功' : '创建成功')
        dialogVisible.value = false
        fetchCustomerList()
      } else {
        ElMessage.error(res.message || '操作失败')
      }
    } catch (error) {
      console.error('提交失败:', error)
      ElMessage.error('提交失败')
    } finally {
      submitting.value = false
    }
  })
}

// ============ 生命周期 ============
onMounted(() => {
  fetchFieldConfigs()
  fetchCustomerList()
})
</script>

<style scoped>
.customer-list-dynamic {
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

.search-bar {
  display: flex;
  gap: 10px;
  margin: 10px 0;
}

.pagination-wrapper {
  margin-top: 20px;
  display: flex;
  justify-content: flex-end;
}
</style>
