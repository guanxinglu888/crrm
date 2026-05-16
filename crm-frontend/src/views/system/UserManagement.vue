<template>
  <div class="user-management-container">
    <el-card class="header-card">
      <div class="header-actions">
        <div class="title-section">
          <h2>👥 用户管理</h2>
          <p class="subtitle">管理系统用户、角色和权限</p>
        </div>
        <div class="action-buttons">
          <el-button type="primary" @click="showCreateDialog">
            <el-icon><Plus /></el-icon> 新建用户
          </el-button>
        </div>
      </div>
    </el-card>

    <el-card class="filter-card">
      <div class="filter-row">
        <el-input v-model="searchForm.keyword" placeholder="搜索用户名/姓名/手机号" style="width: 220px" clearable @keyup.enter="handleSearch">
          <template #prefix><el-icon><Search /></el-icon></template>
        </el-input>
        <el-select v-model="searchForm.role" placeholder="角色" clearable style="width: 140px">
          <el-option v-for="role in roles" :key="role.value" :label="role.label" :value="role.value" />
        </el-select>
        <el-select v-model="searchForm.department" placeholder="部门" clearable filterable style="width: 140px">
          <el-option v-for="dept in departments" :key="dept" :label="dept" :value="dept" />
        </el-select>
        <el-select v-model="searchForm.status" placeholder="状态" clearable style="width: 100px">
          <el-option label="启用" :value="1" />
          <el-option label="禁用" :value="0" />
        </el-select>
        <el-button type="primary" @click="handleSearch">
          <el-icon><Search /></el-icon>搜索
        </el-button>
        <el-button @click="resetSearch">
          <el-icon><Refresh /></el-icon>重置
        </el-button>
      </div>
    </el-card>

    <el-card class="table-card">
      <!-- R7: 批量操作栏 -->
      <div v-if="selectedRows.length > 0" class="batch-action-bar">
        <div class="batch-left">
          <span class="batch-info">已选 <strong>{{ selectedRows.length }}</strong> 位用户</span>
          <el-divider direction="vertical" />
          <span class="batch-detail">
            启用: {{ selectedRows.filter(r => r.status === 0).length }} 人
            禁用: {{ selectedRows.filter(r => r.status === 1).length }} 人
          </span>
        </div>
        <div class="batch-right">
          <el-dropdown trigger="click" @command="handleBatchEnable">
            <el-button type="success" size="small">
              <el-icon><CircleCheck /></el-icon> 批量启用
              <el-icon class="el-icon--right"><ArrowDown /></el-icon>
            </el-button>
            <template #dropdown>
              <el-dropdown-menu>
                <el-dropdown-item command="enable-all">全部启用</el-dropdown-item>
                <el-dropdown-item command="enable-selected">仅启用已禁用的 ({{ selectedRows.filter(r => r.status === 1).length }}人)</el-dropdown-item>
              </el-dropdown-menu>
            </template>
          </el-dropdown>

          <el-dropdown trigger="click" @command="handleBatchDisable">
            <el-button type="warning" size="small">
              <el-icon><CircleClose /></el-icon> 批量禁用
              <el-icon class="el-icon--right"><ArrowDown /></el-icon>
            </el-button>
            <template #dropdown>
              <el-dropdown-menu>
                <el-dropdown-item command="disable-all">全部禁用</el-dropdown-item>
                <el-dropdown-item command="disable-selected">仅禁用已启用的 ({{ selectedRows.filter(r => r.status === 0).length }}人)</el-dropdown-item>
              </el-dropdown-menu>
            </template>
          </el-dropdown>

          <el-dropdown trigger="click" @command="handleBatchRole">
            <el-button type="primary" size="small">
              <el-icon><UserFilled /></el-icon> 分配角色
              <el-icon class="el-icon--right"><ArrowDown /></el-icon>
            </el-button>
            <template #dropdown>
              <el-dropdown-menu>
                <el-dropdown-item v-for="role in roleOptions" :key="role.value" :command="'role-' + role.value">
                  设为{{ role.label }}
                </el-dropdown-item>
              </el-dropdown-menu>
            </template>
          </el-dropdown>

          <el-dropdown trigger="click" @command="handleBatchDept">
            <el-button size="small">
              <el-icon><OfficeBuilding /></el-icon> 调整部门
              <el-icon class="el-icon--right"><ArrowDown /></el-icon>
            </el-button>
            <template #dropdown>
              <el-dropdown-menu>
                <el-dropdown-item v-for="dept in departmentOptions" :key="dept.value" :command="'dept-' + dept.value">
                  移至{{ dept.label }}
                </el-dropdown-item>
              </el-dropdown-menu>
            </template>
          </el-dropdown>

          <el-button size="small" @click="selectedRows = []">取消</el-button>
        </div>
      </div>

      <el-table :data="userList" v-loading="loading" border stripe @selection-change="handleSelectionChange">
        <el-table-column type="selection" width="45" :check-selectable="(row: any) => row.status !== -1" />
        <el-table-column type="index" label="序号" width="60" align="center" />
        <el-table-column prop="username" label="用户名" width="120" />
        <el-table-column prop="real_name" label="姓名" width="100" />
        <el-table-column prop="role" label="角色" width="120">
          <template #default="{ row }">
            <el-tag :type="getRoleTagType(row.role)" size="small">{{ getRoleLabel(row.role) }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="department" label="部门" width="120" />
        <el-table-column prop="position" label="职位" width="100" />
        <el-table-column prop="phone" label="手机号" width="130" />
        <el-table-column prop="email" label="邮箱" min-width="160" show-overflow-tooltip />
        <el-table-column prop="status" label="状态" width="80" align="center">
          <template #default="{ row }">
            <el-tag v-if="row.status === 1" type="success" size="small" effect="dark">启用</el-tag>
            <el-tag v-else type="danger" size="small" effect="dark">禁用</el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="create_time" label="创建时间" width="160">
          <template #default="{ row }">
            {{ formatDate(row.create_time) }}
          </template>
        </el-table-column>
        <!-- R7: 最后登录时间 -->
        <el-table-column label="最后登录" width="150" sortable>
          <template #default="{ row }">
            <span v-if="row.last_login_time" :class="{ 'text-danger': isLoginStale(row.last_login_time) }">
              {{ formatRelativeTime(row.last_login_time) }}
            </span>
            <span v-else class="text-muted">从未登录</span>
          </template>
        </el-table-column>
        <!-- R10: 合并为单一状态列（移除R7重复列） -->
        <el-table-column label="操作" width="200" fixed="right" align="center">
          <template #default="{ row }">
            <el-button type="primary" link size="small" @click="showEditDialog(row)">编辑</el-button>
            <el-button type="warning" link size="small" @click="showPasswordDialog(row)">改密</el-button>
            <el-button
              v-if="row.status === 1"
              type="danger"
              link
              size="small"
              @click="toggleStatus(row, 0)"
            >禁用</el-button>
            <el-button
              v-else
              type="success"
              link
              size="small"
              @click="toggleStatus(row, 1)"
            >启用</el-button>
          </template>
        </el-table-column>
      </el-table>

      <el-pagination
        v-model:current-page="pagination.page"
        v-model:page-size="pagination.size"
        :total="pagination.total"
        :page-sizes="[20, 50, 100]"
        layout="total, sizes, prev, pager, next, jumper"
        @current-change="loadData"
        @size-change="loadData"
        style="margin-top: 20px; justify-content: flex-end"
      />
    </el-card>

    <el-dialog v-model="dialogVisible" :title="isEdit ? '编辑用户' : '新建用户'" width="600px" destroy-on-close>
      <el-form :model="form" :rules="rules" ref="formRef" label-width="100px">
        <el-form-item label="用户名" prop="username">
          <el-input v-model="form.username" :disabled="isEdit" placeholder="登录用户名" />
        </el-form-item>
        <el-form-item v-if="!isEdit" label="密码" prop="password">
          <el-input v-model="form.password" type="password" show-password placeholder="请输入密码" />
        </el-form-item>
        <el-form-item label="姓名" prop="real_name">
          <el-input v-model="form.real_name" placeholder="真实姓名" />
        </el-form-item>
        <el-row :gutter="20">
          <el-col :span="12">
            <el-form-item label="手机号">
              <el-input v-model="form.phone" placeholder="手机号码" />
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="邮箱">
              <el-input v-model="form.email" placeholder="电子邮箱" />
            </el-form-item>
          </el-col>
        </el-row>
        <el-row :gutter="20">
          <el-col :span="12">
            <el-form-item label="角色" prop="role">
              <el-select v-model="form.role" style="width: 100%">
                <el-option v-for="role in roles" :key="role.value" :label="role.label" :value="role.value" />
              </el-select>
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="部门">
              <el-select v-model="form.department" allow-create filterable placeholder="选择或输入" style="width: 100%">
                <el-option v-for="dept in departments" :key="dept" :label="dept" :value="dept" />
              </el-select>
            </el-form-item>
          </el-col>
        </el-row>
        <el-form-item label="职位">
          <el-input v-model="form.position" placeholder="职位名称" />
        </el-form-item>
        <el-divider content-position="left">角色说明</el-divider>
        <div class="role-desc">
          <div class="role-item">
            <el-tag type="danger">管理员</el-tag>
            <span>拥有所有权限，可管理整个系统</span>
          </div>
          <div class="role-item">
            <el-tag type="warning">销售主管</el-tag>
            <span>可查看团队数据，进行系统配置</span>
          </div>
          <div class="role-item">
            <el-tag>销售人员</el-tag>
            <span>只能查看和管理自己的客户数据</span>
          </div>
          <div class="role-item">
            <el-tag type="info">客服</el-tag>
            <span>负责客户回访和售后工作</span>
          </div>
        </div>
      </el-form>
      <template #footer>
        <el-button @click="dialogVisible = false">取消</el-button>
        <el-button type="primary" @click="handleSubmit" :loading="submitLoading">确定</el-button>
      </template>
    </el-dialog>

    <el-dialog v-model="passwordDialogVisible" title="修改密码" width="450px" destroy-on-close>
      <el-form :model="passwordForm" :rules="passwordRules" ref="passwordFormRef" label-width="100px">
        <el-form-item label="用户名">
          <el-input :value="editingUser?.username" disabled />
        </el-form-item>
        <el-form-item label="新密码" prop="new_password">
          <el-input v-model="passwordForm.new_password" type="password" show-password placeholder="请输入新密码" />
        </el-form-item>
        <el-form-item label="确认密码" prop="confirm_password">
          <el-input v-model="passwordForm.confirm_password" type="password" show-password placeholder="请确认新密码" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="passwordDialogVisible = false">取消</el-button>
        <el-button type="primary" @click="handlePasswordChange" :loading="passwordLoading">确定</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { Plus, Search, Refresh, CircleCheck, CircleClose, OfficeBuilding, UserFilled, ArrowDown } from '@element-plus/icons-vue'
import { getUserList, createUser, updateUser, toggleUserStatus, changePassword, getAllRoles, getAllDepartments } from '@/api/user'

const loading = ref(false)
const submitLoading = ref(false)
const passwordLoading = ref(false)
const dialogVisible = ref(false)
const passwordDialogVisible = ref(false)
const isEdit = ref(false)
const formRef = ref()
const passwordFormRef = ref()
const userList = ref([])
const roles = ref([])
const departments = ref([])
const editingUser = ref(null)

/* ==================== R7: 批量操作 ==================== */
import request from '@/api/request'

const selectedRows = ref<any[]>([])

const roleOptions = [
  { value: 'admin', label: '管理员' },
  { value: 'sales_manager', label: '销售经理' },
  { value: 'salesperson', label: '业务员' },
  { value: 'finance', label: '财务' }
]

const departmentOptions = [
  { value: 'east', label: '华东区' },
  { value: 'south', label: '华南区' },
  { value: 'north', label: '华北区' },
  { value: 'west', label: '华西区' }
]

function handleSelectionChange(rows: any[]) {
  selectedRows.value = rows
}

async function handleBatchEnable(command: string) {
  let targets = selectedRows.value
  if (command === 'enable-selected') {
    targets = targets.filter(r => r.status === 1)
  }
  if (targets.length === 0) { ElMessage.warning('没有可操作的用户'); return }

  try {
    await ElMessageBox.confirm('确定要启用 ' + targets.length + ' 位用户吗？', '批量启用', { type: 'info' })
  } catch { return }

  const ids = targets.map(r => r.id)
  try {
    await request.post('/user/batch-enable', { user_ids: ids })
    ElMessage.success('已成功启用 ' + targets.length + ' 位用户')
    selectedRows.value = []
    loadData()
  } catch (e: any) {
    ElMessage.error(e.message || '操作失败')
  }
}

async function handleBatchDisable(command: string) {
  let targets = selectedRows.value
  if (command === 'disable-selected') {
    targets = targets.filter(r => r.status === 0)
  }
  if (targets.length === 0) { ElMessage.warning('没有可操作的用户'); return }

  try {
    await ElMessageBox.confirm('确定要禁用 ' + targets.length + ' 位用户吗？禁用后他们将无法登录系统。', '批量禁用', { type: 'warning' })
  } catch { return }

  const ids = targets.map(r => r.id)
  try {
    await request.post('/user/batch-disable', { user_ids: ids })
    ElMessage.success('已成功禁用 ' + targets.length + ' 位用户')
    selectedRows.value = []
    loadData()
  } catch (e: any) {
    ElMessage.error(e.message || '操作失败')
  }
}

async function handleBatchRole(command: string) {
  if (!command.startsWith('role-')) return
  const role = command.replace('role-', '')
  const roleLabel = roleOptions.find(r => r.value === role)?.label || role

  try {
    await ElMessageBox.confirm(
      '确定要将 ' + selectedRows.value.length + ' 位用户的角色设为「' + roleLabel + '」吗？',
      '分配角色',
      { type: 'info' }
    )
  } catch { return }

  const ids = selectedRows.value.map(r => r.id)
  try {
    await request.post('/user/batch-role', { user_ids: ids, role })
    ElMessage.success('已将 ' + selectedRows.value.length + ' 位用户设为' + roleLabel)
    selectedRows.value = []
    loadData()
  } catch (e: any) {
    ElMessage.error(e.message || '操作失败')
  }
}

async function handleBatchDept(command: string) {
  if (!command.startsWith('dept-')) return
  const dept = command.replace('dept-', '')
  const deptLabel = departmentOptions.find(d => d.value === dept)?.label || dept

  try {
    await ElMessageBox.confirm(
      '确定要将 ' + selectedRows.value.length + ' 位用户移至「' + deptLabel + '」吗？',
      '调整部门',
      { type: 'info' }
    )
  } catch { return }

  const ids = selectedRows.value.map(r => r.id)
  try {
    await request.post('/user/batch-department', { user_ids: ids, department: dept })
    ElMessage.success('已将 ' + selectedRows.value.length + ' 位用户移至' + deptLabel)
    selectedRows.value = []
    loadData()
  } catch (e: any) {
    ElMessage.error(e.message || '操作失败')
  }
}

function isLoginStale(timeStr: string): boolean {
  if (!timeStr) return true
  const days = Math.floor((Date.now() - new Date(timeStr).getTime()) / 86400000)
  return days > 30
}

function formatRelativeTime(timeStr: string): string {
  if (!timeStr) return '-'
  const diff = Date.now() - new Date(timeStr).getTime()
  const mins = Math.floor(diff / 60000)
  if (mins < 60) return mins + '分钟前'
  const hours = Math.floor(mins / 60)
  if (hours < 24) return hours + '小时前'
  const days = Math.floor(hours / 24)
  if (days < 30) return days + '天前'
  return Math.floor(days / 30) + '个月前'
}
/* ==================== R7: 批量操作结束 ==================== */

const searchForm = reactive({
  keyword: '',
  role: '',
  department: '',
  status: null
})

const pagination = reactive({ page: 1, size: 20, total: 0 })

const form = reactive({
  username: '',
  password: '',
  real_name: '',
  phone: '',
  email: '',
  role: 'sales',
  department: '',
  position: ''
})

const passwordForm = reactive({
  new_password: '',
  confirm_password: ''
})

const rules = {
  username: [{ required: true, message: '请输入用户名', trigger: 'blur' }],
  password: [
    { required: true, message: '请输入密码', trigger: 'blur' },
    { min: 6, message: '密码长度不能少于6位', trigger: 'blur' }
  ],
  real_name: [{ required: true, message: '请输入姓名', trigger: 'blur' }],
  role: [{ required: true, message: '请选择角色', trigger: 'change' }]
}

const passwordRules = {
  new_password: [
    { required: true, message: '请输入新密码', trigger: 'blur' },
    { min: 6, message: '密码长度不能少于6位', trigger: 'blur' }
  ],
  confirm_password: [
    { required: true, message: '请确认密码', trigger: 'blur' },
    {
      validator: (rule, value, callback) => {
        if (value !== passwordForm.new_password) {
          callback(new Error('两次输入密码不一致'))
        } else {
          callback()
        }
      },
      trigger: 'blur'
    }
  ]
}

const roleTagTypes = { admin: 'danger', sales_manager: 'warning', sales: '', customer_service: 'info' }
const getRoleTagType = (role) => roleTagTypes[role] || ''
const getRoleLabel = (role) => {
  const roleObj = roles.value.find(r => r.value === role)
  return roleObj ? roleObj.label : role
}

const formatDate = (dateStr) => {
  if (!dateStr) return '-'
  const date = new Date(dateStr)
  return date.toLocaleString('zh-CN')
}

const loadData = async () => {
  loading.value = true
  try {
    const params = {
      page: pagination.page,
      size: pagination.size
    }
    if (searchForm.keyword) params.keyword = searchForm.keyword
    if (searchForm.role) params.role = searchForm.role
    if (searchForm.department) params.department = searchForm.department
    if (searchForm.status !== null && searchForm.status !== '') params.status = searchForm.status

    const res = await getUserList(params)
    userList.value = res.data?.items || []
    pagination.total = res.data?.total || 0
  } catch (e) {
    ElMessage.error('获取用户列表失败')
  } finally {
    loading.value = false
  }
}

const loadRoles = async () => {
  try {
    const res = await getAllRoles()
    roles.value = res.data || []
  } catch (e) {
    console.error('获取角色列表失败', e)
  }
}

const loadDepartments = async () => {
  try {
    const res = await getAllDepartments()
    departments.value = res.data || []
  } catch (e) {
    console.error('获取部门列表失败', e)
  }
}

const handleSearch = () => {
  pagination.page = 1
  loadData()
}

const resetSearch = () => {
  Object.assign(searchForm, { keyword: '', role: '', department: '', status: null })
  handleSearch()
}

const showCreateDialog = () => {
  isEdit.value = false
  Object.assign(form, {
    username: '',
    password: '',
    real_name: '',
    phone: '',
    email: '',
    role: 'sales',
    department: '',
    position: ''
  })
  dialogVisible.value = true
}

const showEditDialog = (row) => {
  isEdit.value = true
  Object.assign(form, {
    username: row.username,
    password: '',
    real_name: row.real_name || '',
    phone: row.phone || '',
    email: row.email || '',
    role: row.role,
    department: row.department || '',
    position: row.position || ''
  })
  dialogVisible.value = true
}

const handleSubmit = async () => {
  if (!formRef.value) return
  await formRef.value.validate(async (valid) => {
    if (!valid) return
    submitLoading.value = true
    try {
      if (isEdit.value) {
        const userId = userList.value.find(u => u.username === form.username)?.id
        await updateUser(userId, form)
      } else {
        await createUser(form)
      }
      ElMessage.success('保存成功')
      dialogVisible.value = false
      loadData()
    } catch (e) {
      ElMessage.error(e.message || '保存失败')
    } finally {
      submitLoading.value = false
    }
  })
}

const showPasswordDialog = (row) => {
  editingUser.value = row
  Object.assign(passwordForm, { new_password: '', confirm_password: '' })
  passwordDialogVisible.value = true
}

const handlePasswordChange = async () => {
  if (!passwordFormRef.value) return
  await passwordFormRef.value.validate(async (valid) => {
    if (!valid) return
    passwordLoading.value = true
    try {
      await changePassword(editingUser.value.id, {
        old_password: '',
        new_password: passwordForm.new_password
      })
      ElMessage.success('密码修改成功')
      passwordDialogVisible.value = false
    } catch (e) {
      ElMessage.error(e.message || '修改失败')
    } finally {
      passwordLoading.value = false
    }
  })
}

const toggleStatus = async (row, status) => {
  try {
    await ElMessageBox.confirm(
      '确定要' + (status === 1 ? '启用' : '禁用') + '用户「' + row.username + '」吗？',
      '确认操作',
      { type: 'warning' }
    )
    await toggleUserStatus(row.id, status)
    ElMessage.success((status === 1 ? '启用' : '禁用') + '成功')
    loadData()
  } catch (e) {
    if (e !== 'cancel') {
      ElMessage.error('操作失败')
    }
  }
}

onMounted(() => {
  loadData()
  loadRoles()
  loadDepartments()
})
</script>

<style scoped>
.user-management-container {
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

.filter-card {
  margin-bottom: 12px;
}

.filter-row {
  display: flex;
  gap: 8px;
  flex-wrap: wrap;
}

.table-card {
  margin-bottom: 12px;
}

.role-desc {
  padding: 12px;
  background: #f5f7fa;
  border-radius: 8px;
}

.role-item {
  display: flex;
  align-items: center;
  gap: 12px;
  margin-bottom: 12px;
  font-size: 13px;
  color: #606266;
}

.role-item:last-child {
  margin-bottom: 0;
}

/* ===== R7: 批量操作 ===== */
.batch-action-bar {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 12px 16px;
  background: linear-gradient(135deg, #ecfdf5, #d1fae5);
  border: 1px solid #a7f3d0;
  border-radius: 10px;
  margin-bottom: 12px;
  animation: slideDown 0.25s ease;
}
@keyframes slideDown {
  from { opacity: 0; transform: translateY(-8px); }
  to { opacity: 1; transform: translateY(0); }
}
.batch-left {
  display: flex;
  align-items: center;
  gap: 10px;
}
.batch-info { font-size: 14px; color: #374151; }
.batch-info strong { color: #059669; font-size: 16px; }
.batch-detail { font-size: 12px; color: #6b7280; }
.batch-right {
  display: flex;
  gap: 6px;
  flex-wrap: wrap;
}
.text-muted { color: #d1d5db; }
.text-danger { color: #f56c6c; }

@media (max-width: 768px) {
  .user-management-container { padding: 12px; }
  .batch-action-bar { flex-direction: column; gap: 10px; }
  .batch-right { justify-content: stretch; }
  .batch-right .el-button { flex: 1; min-width: 0; }
  .filter-row { flex-direction: column; }
  .filter-row > * { width: 100% !important; margin-bottom: 8px; }
  .header-actions { flex-direction: column; gap: 8px; align-items: flex-start; }
  .title-section h2 { font-size: 18px; }
}
</style>
