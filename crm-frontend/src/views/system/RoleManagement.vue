<template>
  <div class="page-container">
    <el-card>
      <template #header>
        <div class="card-header">
          <span>角色管理</span>
          <el-button type="primary" @click="handleAdd">
            <el-icon><Plus /></el-icon>新建角色
          </el-button>
        </div>
      </template>

      <!-- 搜索栏 -->
      <div class="search-bar">
        <el-input
          v-model="keyword"
          placeholder="搜索角色名称/编码"
          clearable
          style="width: 250px"
          @clear="loadData"
          @keyup.enter="loadData"
        >
          <template #prefix>
            <el-icon><Search /></el-icon>
          </template>
        </el-input>
        <el-select v-model="status" placeholder="状态" clearable style="width: 120px; margin-left: 10px" @change="loadData">
          <el-option label="启用" :value="1" />
          <el-option label="禁用" :value="0" />
        </el-select>
        <el-button type="primary" @click="loadData" style="margin-left: 10px">
          <el-icon><Search /></el-icon>搜索
        </el-button>
      </div>

      <!-- 角色列表 -->
      <el-table :data="roleList" v-loading="loading" border stripe>
        <el-table-column prop="id" label="ID" width="80" />
        <el-table-column prop="name" label="角色名称" min-width="120">
          <template #default="{ row }">
            <el-tag v-if="row.is_system" type="danger" size="small">系统</el-tag>
            {{ row.name }}
          </template>
        </el-table-column>
        <el-table-column prop="code" label="角色编码" width="150" />
        <el-table-column prop="description" label="描述" min-width="200" show-overflow-tooltip />
        <el-table-column prop="status" label="状态" width="100">
          <template #default="{ row }">
            <el-tag :type="row.status === 1 ? 'success' : 'danger'" size="small">
              {{ row.status === 1 ? '启用' : '禁用' }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column label="操作" width="280" fixed="right">
          <template #default="{ row }">
            <el-button link type="primary" size="small" @click="handleAssignPermission(row)">
              分配权限
            </el-button>
            <el-button link type="primary" size="small" @click="handleEdit(row)" :disabled="row.is_system">
              编辑
            </el-button>
            <el-popconfirm
              title="确定删除该角色？"
              @confirm="handleDelete(row)"
              :disabled="row.is_system"
            >
              <template #reference>
                <el-button link type="danger" size="small" :disabled="row.is_system">删除</el-button>
              </template>
            </el-popconfirm>
          </template>
        </el-table-column>
      </el-table>

      <!-- 新建/编辑弹窗 -->
      <el-dialog
        v-model="dialogVisible"
        :title="dialogTitle"
        width="500px"
        :close-on-click-modal="false"
      >
        <el-form ref="formRef" :model="form" :rules="rules" label-width="100px">
          <el-form-item label="角色名称" prop="name">
            <el-input v-model="form.name" placeholder="请输入角色名称" />
          </el-form-item>
          <el-form-item label="角色编码" prop="code">
            <el-input v-model="form.code" placeholder="请输入角色编码（英文）" :disabled="isEdit" />
          </el-form-item>
          <el-form-item label="描述" prop="description">
            <el-input v-model="form.description" type="textarea" :rows="3" placeholder="请输入角色描述" />
          </el-form-item>
          <el-form-item label="状态" prop="status">
            <el-radio-group v-model="form.status">
              <el-radio :value="1">启用</el-radio>
              <el-radio :value="0">禁用</el-radio>
            </el-radio-group>
          </el-form-item>
        </el-form>
        <template #footer>
          <el-button @click="dialogVisible = false">取消</el-button>
          <el-button type="primary" @click="handleSubmit" :loading="submitLoading">确定</el-button>
        </template>
      </el-dialog>

      <!-- 分配权限弹窗 -->
      <el-dialog
        v-model="permDialogVisible"
        title="分配权限"
        width="600px"
        :close-on-click-modal="false"
      >
        <div class="perm-assign-header">
          当前角色: <strong>{{ currentRole?.name }}</strong>
        </div>
        <el-tree
          ref="treeRef"
          :data="permissionTree"
          :props="{ label: 'name', children: 'children' }"
          show-checkbox
          node-key="id"
          :default-checked-keys="checkedPermissions"
          :default-expand-all="true"
        />
        <template #footer>
          <el-button @click="permDialogVisible = false">取消</el-button>
          <el-button type="primary" @click="handleAssignSubmit" :loading="assignLoading">保存</el-button>
        </template>
      </el-dialog>
    </el-card>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted, reactive } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { Plus, Search } from '@element-plus/icons-vue'
import request from '@/api/request'

const loading = ref(false)
const roleList = ref<any[]>([])
const keyword = ref('')
const status = ref<number | undefined>(undefined)

const dialogVisible = ref(false)
const dialogTitle = ref('新建角色')
const isEdit = ref(false)
const submitLoading = ref(false)
const formRef = ref()
const form = reactive({
  id: null as number | null,
  name: '',
  code: '',
  description: '',
  status: 1
})

const rules = {
  name: [{ required: true, message: '请输入角色名称', trigger: 'blur' }],
  code: [{ required: true, message: '请输入角色编码', trigger: 'blur' }]
}

const permDialogVisible = ref(false)
const assignLoading = ref(false)
const currentRole = ref<any>(null)
const permissionTree = ref<any[]>([])
const checkedPermissions = ref<number[]>([])
const treeRef = ref()

async function loadData() {
  loading.value = true
  try {
    const params: any = {}
    if (keyword.value) params.keyword = keyword.value
    if (status.value !== undefined && status.value !== null) params.status = status.value
    
    const res = await request.get('/permission/roles', { params })
    if (res.data?.code === 200) {
      roleList.value = res.data.data || []
    }
  } finally {
    loading.value = false
  }
}

function handleAdd() {
  isEdit.value = false
  dialogTitle.value = '新建角色'
  Object.assign(form, { id: null, name: '', code: '', description: '', status: 1 })
  dialogVisible.value = true
}

function handleEdit(row: any) {
  isEdit.value = true
  dialogTitle.value = '编辑角色'
  Object.assign(form, { id: row.id, name: row.name, code: row.code, description: row.description, status: row.status })
  dialogVisible.value = true
}

async function handleSubmit() {
  if (!formRef.value) return
  await formRef.value.validate()
  
  submitLoading.value = true
  try {
    const url = isEdit.value ? '/api/permission/roles/' + form.id : '/api/permission/roles'
    const method = isEdit.value ? 'put' : 'post'
    
    const res = await request({ url, method, data: form })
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
  const res = await request.delete('/permission/roles/' + row.id)
  if (res.data?.code === 200) {
    ElMessage.success('删除成功')
    loadData()
  }
}

async function handleAssignPermission(row: any) {
  currentRole.value = row
  permDialogVisible.value = true
  
  try {
    const [permRes, rolePermRes] = await Promise.all([
      request.get('/permission/permissions'),
      request.get('/permission/roles/' + row.id + '/permissions')
    ])
    
    if (permRes.data?.code === 200) {
      permissionTree.value = permRes.data.data || []
    }
    if (rolePermRes.data?.code === 200) {
      checkedPermissions.value = rolePermRes.data.data || []
    }
  } catch (error) {
    console.error('加载权限数据失败:', error)
  }
}

async function handleAssignSubmit() {
  if (!treeRef.value || !currentRole.value) return
  
  const checkedKeys = treeRef.value.getCheckedKeys(false) as number[]
  const halfCheckedKeys = treeRef.value.getHalfCheckedKeys() as number[]
  const allChecked = [...checkedKeys, ...halfCheckedKeys]
  
  assignLoading.value = true
  try {
    const res = await request.post('/permission/roles/' + currentRole.value.id + '/permissions', {
      permission_ids: allChecked
    })
    if (res.data?.code === 200) {
      ElMessage.success(res.data.message)
      permDialogVisible.value = false
    }
  } finally {
    assignLoading.value = false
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

.search-bar {
  margin-bottom: 12px;
  display: flex;
  align-items: center;
}

.perm-assign-header {
  margin-bottom: 12px;
  font-size: 13px;
  color: #606266;
}
</style>
