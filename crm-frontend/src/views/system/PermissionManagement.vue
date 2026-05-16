<template>
  <div class="page-container">
    <el-card>
      <template #header>
        <div class="card-header">
          <span>权限管理</span>
          <el-button type="primary" @click="handleAdd">
            <el-icon><Plus /></el-icon>新建权限
          </el-button>
        </div>
      </template>

      <!-- 筛选栏 -->
      <div class="filter-bar">
        <el-select v-model="module" placeholder="所属模块" clearable style="width: 150px" @change="loadData">
          <el-option label="客户管理" value="customer" />
          <el-option label="线索管理" value="lead" />
          <el-option label="商机管理" value="opportunity" />
          <el-option label="合同管理" value="contract" />
          <el-option label="系统管理" value="system" />
          <el-option label="工单管理" value="ticket" />
        </el-select>
        <el-select v-model="type" placeholder="类型" clearable style="width: 120px; margin-left: 10px" @change="loadData">
          <el-option label="菜单" value="menu" />
          <el-option label="按钮" value="button" />
          <el-option label="API" value="api" />
        </el-select>
        <el-button type="primary" @click="initDefaultData" style="margin-left: auto">
          初始化默认数据
        </el-button>
      </div>

      <!-- 权限树形表格 -->
      <el-table
        :data="permissionList"
        v-loading="loading"
        border
        row-key="id"
        :tree-props="{ children: 'children' }"
        default-expand-all
      >
        <el-table-column prop="name" label="权限名称" min-width="180" />
        <el-table-column prop="code" label="权限编码" width="200" />
        <el-table-column prop="module" label="模块" width="120">
          <template #default="{ row }">
            <el-tag size="small">{{ getModuleLabel(row.module) }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="type" label="类型" width="100">
          <template #default="{ row }">
            <el-tag :type="getTypeTag(row.type)" size="small">{{ getTypeLabel(row.type) }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="path" label="路由路径" width="180" show-overflow-tooltip />
        <el-table-column prop="description" label="描述" min-width="200" show-overflow-tooltip />
        <el-table-column label="操作" width="200" fixed="right">
          <template #default="{ row }">
            <el-button link type="primary" size="small" @click="handleAddChild(row)" v-if="row.type === 'menu'">
              添加子权限
            </el-button>
            <el-button link type="primary" size="small" @click="handleEdit(row)">编辑</el-button>
            <el-popconfirm title="确定删除该权限？" @confirm="handleDelete(row)">
              <template #reference>
                <el-button link type="danger" size="small">删除</el-button>
              </template>
            </el-popconfirm>
          </template>
        </el-table-column>
      </el-table>

      <!-- 新建/编辑弹窗 -->
      <el-dialog
        v-model="dialogVisible"
        :title="dialogTitle"
        width="550px"
        :close-on-click-modal="false"
      >
        <el-form ref="formRef" :model="form" :rules="rules" label-width="100px">
          <el-form-item label="权限名称" prop="name">
            <el-input v-model="form.name" placeholder="请输入权限名称" />
          </el-form-item>
          <el-form-item label="权限编码" prop="code">
            <el-input v-model="form.code" placeholder="如：customer:view" :disabled="isEdit" />
          </el-form-item>
          <el-form-item label="所属模块" prop="module">
            <el-select v-model="form.module" placeholder="请选择模块" style="width: 100%">
              <el-option label="客户管理" value="customer" />
              <el-option label="线索管理" value="lead" />
              <el-option label="商机管理" value="opportunity" />
              <el-option label="合同管理" value="contract" />
              <el-option label="报价管理" value="quotation" />
              <el-option label="交付管理" value="delivery" />
              <el-option label="任务管理" value="task" />
              <el-option label="回访管理" value="followup" />
              <el-option label="续费管理" value="renewal" />
              <el-option label="工单管理" value="ticket" />
              <el-option label="系统管理" value="system" />
            </el-select>
          </el-form-item>
          <el-form-item label="类型" prop="type">
            <el-radio-group v-model="form.type">
              <el-radio value="menu">菜单</el-radio>
              <el-radio value="button">按钮</el-radio>
              <el-radio value="api">API</el-radio>
            </el-radio-group>
          </el-form-item>
          <el-form-item label="父级权限" v-if="form.parent_id > 0 || parentName">
            <el-input v-model="parentName" disabled />
          </el-form-item>
          <el-form-item label="路由路径" v-if="form.type === 'menu'">
            <el-input v-model="form.path" placeholder="如：/customer" />
          </el-form-item>
          <el-form-item label="图标" v-if="form.type === 'menu'">
            <el-input v-model="form.icon" placeholder="Element Plus图标名称" />
          </el-form-item>
          <el-form-item label="描述">
            <el-input v-model="form.description" type="textarea" :rows="2" placeholder="权限描述" />
          </el-form-item>
        </el-form>
        <template #footer>
          <el-button @click="dialogVisible = false">取消</el-button>
          <el-button type="primary" @click="handleSubmit" :loading="submitLoading">确定</el-button>
        </template>
      </el-dialog>
    </el-card>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted, reactive } from 'vue'
import { ElMessage } from 'element-plus'
import { Plus } from '@element-plus/icons-vue'
import request from '@/api/request'

const loading = ref(false)
const permissionList = ref<any[]>([])
const module = ref('')
const type = ref('')

const dialogVisible = ref(false)
const dialogTitle = ref('新建权限')
const isEdit = ref(false)
const submitLoading = ref(false)
const formRef = ref()
const parentName = ref('')
const form = reactive({
  id: null as number | null,
  name: '',
  code: '',
  module: '',
  type: 'menu',
  parent_id: 0,
  path: '',
  icon: '',
  component: '',
  description: ''
})

const rules = {
  name: [{ required: true, message: '请输入权限名称', trigger: 'blur' }],
  code: [{ required: true, message: '请输入权限编码', trigger: 'blur' }],
  module: [{ required: true, message: '请选择所属模块', trigger: 'change' }]
}

function getModuleLabel(module: string) {
  const map: Record<string, string> = {
    customer: '客户管理', lead: '线索管理', opportunity: '商机管理',
    contract: '合同管理', quotation: '报价管理', delivery: '交付管理',
    task: '任务管理', followup: '回访管理', renewal: '续费管理',
    ticket: '工单管理', system: '系统管理'
  }
  return map[module] || module
}

function getTypeLabel(type: string) {
  const map: Record<string, string> = { menu: '菜单', button: '按钮', api: 'API' }
  return map[type] || type
}

function getTypeTag(type: string) {
  const map: Record<string, string> = { menu: '', button: 'warning', api: 'info' }
  return map[type] as any || ''
}

async function loadData() {
  loading.value = true
  try {
    const params: any = {}
    if (module.value) params.module = module.value
    if (type.value) params.type = type.value
    
    const res = await request.get('/permission/permissions', { params })
    if (res.data?.code === 200) {
      permissionList.value = res.data.data || []
    }
  } finally {
    loading.value = false
  }
}

function handleAdd() {
  isEdit.value = false
  dialogTitle.value = '新建权限'
  Object.assign(form, {
    id: null, name: '', code: '', module: '', type: 'menu',
    parent_id: 0, path: '', icon: '', component: '', description: ''
  })
  parentName.value = ''
  dialogVisible.value = true
}

function handleAddChild(row: any) {
  isEdit.value = false
  dialogTitle.value = '添加子权限'
  Object.assign(form, {
    id: null, name: '', code: '', module: row.module, type: 'button',
    parent_id: row.id, path: '', icon: '', component: '', description: ''
  })
  parentName.value = row.name
  dialogVisible.value = true
}

function handleEdit(row: any) {
  isEdit.value = true
  dialogTitle.value = '编辑权限'
  Object.assign(form, {
    id: row.id,
    name: row.name,
    code: row.code,
    module: row.module,
    type: row.type,
    parent_id: row.parent_id || 0,
    path: row.path || '',
    icon: row.icon || '',
    component: row.component || '',
    description: row.description || ''
  })
  
  if (row.parent_id > 0) {
    const findParent = (list: any[], pid: number): string => {
      for (const item of list) {
        if (item.id === pid) return item.name
        if (item.children) {
          const found = findParent(item.children, pid)
          if (found) return found
        }
      }
      return ''
    }
    parentName.value = findParent(permissionList.value, row.parent_id)
  } else {
    parentName.value = ''
  }
  
  dialogVisible.value = true
}

async function handleSubmit() {
  if (!formRef.value) return
  await formRef.value.validate()
  
  submitLoading.value = true
  try {
    const res = await request.post('/permission/permissions', form)
    if (res.data?.code === 200) {
      ElMessage.success(isEdit.value ? '更新成功' : '创建成功')
      dialogVisible.value = false
      loadData()
    }
  } finally {
    submitLoading.value = false
  }
}

async function handleDelete(row: any) {
  const res = await request.delete('/permission/permissions/' + row.id)
  if (res.data?.code === 200) {
    ElMessage.success('删除成功')
    loadData()
  }
}

async function initDefaultData() {
  try {
    const res = await request.post('/permission/init-default-data')
    if (res.data?.code === 200) {
      ElMessage.success(res.data.message)
      loadData()
    }
  } catch (error: any) {
    ElMessage.error(error.response?.data?.detail || '初始化失败')
  }
}

onMounted(() => {
  loadData()
})
</script>

<style scoped>
.page-container {
  padding: 12px;
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.filter-bar {
  margin-bottom: 12px;
  display: flex;
  align-items: center;
}
</style>
