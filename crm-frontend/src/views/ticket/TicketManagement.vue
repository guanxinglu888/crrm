<template>
  <div class="page-container">
    <el-card>
      <template #header>
        <div class="card-header">
          <span>工单管理</span>
          <el-button type="primary" @click="handleAdd">
            <el-icon><Plus /></el-icon>新建工单
          </el-button>
        </div>
      </template>

      <!-- 统计卡片 -->
      <div class="stats-row">
        <div class="stat-card stat-new" @click="filterByStatus('new')">
          <div class="stat-num">{{ stats.new || 0 }}</div>
          <div class="stat-label">新建</div>
        </div>
        <div class="stat-card stat-progress" @click="filterByStatus('in_progress')">
          <div class="stat-num">{{ stats.in_progress || 0 }}</div>
          <div class="stat-label">处理中</div>
        </div>
        <div class="stat-card stat-waiting" @click="filterByStatus('waiting_customer')">
          <div class="stat-num">{{ stats.waiting_customer || 0 }}</div>
          <div class="stat-label">待客户确认</div>
        </div>
        <div class="stat-card stat-resolved" @click="filterByStatus('resolved')">
          <div class="stat-num">{{ stats.resolved || 0 }}</div>
          <div class="stat-label">已解决</div>
        </div>
        <div class="stat-card stat-closed" @click="filterByStatus('closed')">
          <div class="stat-num">{{ stats.closed || 0 }}</div>
          <div class="stat-label">已关闭</div>
        </div>
      </div>

      <!-- 搜索栏 -->
      <div class="search-bar">
        <el-input
          v-model="keyword"
          placeholder="搜索工单标题/客户/联系人"
          clearable
          style="width: 250px"
          @clear="loadData"
          @keyup.enter="loadData"
        >
          <template #prefix>
            <el-icon><Search /></el-icon>
          </template>
        </el-input>
        <el-select v-model="statusFilter" placeholder="状态" clearable style="width: 130px; margin-left: 10px" @change="loadData">
          <el-option label="新建" value="new" />
          <el-option label="处理中" value="in_progress" />
          <el-option label="待客户确认" value="waiting_customer" />
          <el-option label="已解决" value="resolved" />
          <el-option label="已关闭" value="closed" />
        </el-select>
        <el-select v-model="priorityFilter" placeholder="优先级" clearable style="width: 110px; margin-left: 10px" @change="loadData">
          <el-option label="低" value="low" />
          <el-option label="普通" value="normal" />
          <el-option label="高" value="high" />
          <el-option label="紧急" value="urgent" />
        </el-select>
        <el-select v-model="typeFilter" placeholder="类型" clearable style="width: 120px; margin-left: 10px" @change="loadData">
          <el-option label="咨询" value="question" />
          <el-option label="故障" value="bug" />
          <el-option label="功能需求" value="feature" />
          <el-option label="服务请求" value="request" />
          <el-option label="投诉" value="complaint" />
        </el-select>
        <el-button type="primary" @click="loadData" style="margin-left: 10px">
          <el-icon><Search /></el-icon>搜索
        </el-button>
        <el-button @click="resetFilters">重置</el-button>
      </div>

      <!-- 工单列表 -->
      <el-table :data="ticketList" v-loading="loading" border stripe>
        <el-table-column prop="id" label="ID" width="70" />
        <el-table-column prop="title" label="标题" min-width="200" show-overflow-tooltip>
          <template #default="{ row }">
            <el-link type="primary" @click="handleView(row)">{{ row.title }}</el-link>
          </template>
        </el-table-column>
        <el-table-column prop="customer_name" label="客户" width="140" show-overflow-tooltip />
        <el-table-column prop="contact_name" label="联系人" width="100" />
        <el-table-column prop="ticket_type" label="类型" width="90">
          <template #default="{ row }">
            <el-tag :type="getTypeTag(row.ticket_type)" size="small">{{ getTypeLabel(row.ticket_type) }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="priority" label="优先级" width="80">
          <template #default="{ row }">
            <el-tag :type="getPriorityTag(row.priority)" size="small" effect="dark">
              {{ getPriorityLabel(row.priority) }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="status" label="状态" width="100">
          <template #default="{ row }">
            <el-tag :type="getStatusTag(row.status)" size="small">{{ getStatusLabel(row.status) }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="assignee_id" label="处理人" width="90">
          <template #default="{ row }">
            {{ row.assignee_id ? '已分配' : '未分配' }}
          </template>
        </el-table-column>
        <el-table-column prop="create_time" label="创建时间" width="160" />
        <el-table-column label="操作" width="220" fixed="right">
          <template #default="{ row }">
            <el-button link type="primary" size="small" @click="handleView(row)">查看</el-button>
            <el-button link type="primary" size="small" @click="handleEdit(row)" v-if="row.status !== 'closed'">编辑</el-button>
            <el-dropdown v-if="row.status !== 'closed'" trigger="click" @command="(cmd: string) => handleStatusChange(cmd, row)">
              <el-button link type="primary" size="small">
                状态<el-icon class="el-icon--right"><ArrowDown /></el-icon>
              </el-button>
              <template #dropdown>
                <el-dropdown-menu>
                  <el-dropdown-item command="in_progress" v-if="row.status === 'new'">开始处理</el-dropdown-item>
                  <el-dropdown-item command="waiting_customer" v-if="row.status === 'in_progress'">等待客户</el-dropdown-item>
                  <el-dropdown-item command="resolved" v-if="row.status === 'in_progress'">标记解决</el-dropdown-item>
                  <el-dropdown-item command="closed" v-if="row.status === 'resolved'">关闭工单</el-dropdown-item>
                </el-dropdown-menu>
              </template>
            </el-dropdown>
          </template>
        </el-table-column>
      </el-table>

      <!-- 分页 -->
      <div class="pagination-wrapper">
        <el-pagination
          v-model:current-page="page"
          v-model:page-size="size"
          :total="total"
          :page-sizes="[10, 20, 50]"
          layout="total, sizes, prev, pager, next, jumper"
          @size-change="loadData"
          @current-change="loadData"
        />
      </div>

      <!-- 新建/编辑弹窗 -->
      <el-dialog
        v-model="dialogVisible"
        :title="dialogTitle"
        width="650px"
        :close-on-click-modal="false"
      >
        <el-form ref="formRef" :model="form" :rules="rules" label-width="100px">
          <el-form-item label="工单标题" prop="title">
            <el-input v-model="form.title" placeholder="请输入工单标题" maxlength="200" show-word-limit />
          </el-form-item>
          <el-form-item label="工单类型" prop="ticket_type">
            <el-radio-group v-model="form.ticket_type">
              <el-radio value="question">咨询</el-radio>
              <el-radio value="bug">故障</el-radio>
              <el-radio value="feature">功能需求</el-radio>
              <el-radio value="request">服务请求</el-radio>
              <el-radio value="complaint">投诉</el-radio>
            </el-radio-group>
          </el-form-item>
          <el-form-item label="优先级" prop="priority">
            <el-select v-model="form.priority" style="width: 100%">
              <el-option label="低" value="low" />
              <el-option label="普通" value="normal" />
              <el-option label="高" value="high" />
              <el-option label="紧急" value="urgent" />
            </el-select>
          </el-form-item>
          <el-row :gutter="20">
            <el-col :span="12">
              <el-form-item label="客户名称" prop="customer_name">
                <el-input v-model="form.customer_name" placeholder="关联的客户名称" />
              </el-form-item>
            </el-col>
            <el-col :span="12">
              <el-form-item label="联系人" prop="contact_name">
                <el-input v-model="form.contact_name" placeholder="联系人姓名" />
              </el-form-item>
            </el-col>
          </el-row>
          <el-row :gutter="20">
            <el-col :span="12">
              <el-form-item label="联系电话" prop="contact_phone">
                <el-input v-model="form.contact_phone" placeholder="联系电话" />
              </el-form-item>
            </el-col>
            <el-col :span="12">
              <el-form-item label="联系邮箱" prop="contact_email">
                <el-input v-model="form.contact_email" placeholder="联系邮箱" />
              </el-form-item>
            </el-col>
          </el-row>
          <el-form-item label="问题描述" prop="description">
            <el-input v-model="form.description" type="textarea" :rows="5" placeholder="请详细描述问题或需求" />
          </el-form-item>
        </el-form>
        <template #footer>
          <el-button @click="dialogVisible = false">取消</el-button>
          <el-button type="primary" @click="handleSubmit" :loading="submitLoading">提交</el-button>
        </template>
      </el-dialog>

      <!-- 查看详情弹窗 -->
      <el-dialog
        v-model="detailVisible"
        title="工单详情"
        width="750px"
        :close-on-click-modal="false"
      >
        <div v-if="detailData" class="detail-content">
          <el-descriptions :column="2" border size="small">
            <el-descriptions-item label="工单ID">#{{ detailData.id }}</el-descriptions-item>
            <el-descriptions-item label="状态">
              <el-tag :type="getStatusTag(detailData.status)" size="small">{{ getStatusLabel(detailData.status) }}</el-tag>
            </el-descriptions-item>
            <el-descriptions-item label="标题" :span="2">{{ detailData.title }}</el-descriptions-item>
            <el-descriptions-item label="类型">
              <el-tag :type="getTypeTag(detailData.ticket_type)" size="small">{{ getTypeLabel(detailData.ticket_type) }}</el-tag>
            </el-descriptions-item>
            <el-descriptions-item label="优先级">
              <el-tag :type="getPriorityTag(detailData.priority)" size="small" effect="dark">{{ getPriorityLabel(detailData.priority) }}</el-tag>
            </el-descriptions-item>
            <el-descriptions-item label="客户">{{ detailData.customer_name || '-' }}</el-descriptions-item>
            <el-descriptions-item label="联系人">{{ detailData.contact_name || '-' }} ({{ detailData.contact_phone || '-' }})</el-descriptions-item>
            <el-descriptions-item label="创建时间">{{ detailData.create_time }}</el-descriptions-item>
            <el-descriptions-item label="SLA响应截止">{{ detailData.sla_response_deadline || '-' }}</el-descriptions-item>
            <el-descriptions-item label="SLA解决截止">{{ detailData.sla_resolve_deadline || '-' }}</el-descriptions-item>
          </el-descriptions>

          <el-divider content-position="left">问题描述</el-divider>
          <div class="description-text">{{ detailData.description || '无' }}</div>

          <el-divider content-position="left">解决方案</el-divider>
          <div class="description-text">{{ detailData.resolution || '暂无解决方案' }}</div>

          <el-divider content-position="left">满意度评价</el-divider>
          <div v-if="detailData.satisfaction > 0">
            <el-rate v-model="detailData.satisfaction" disabled />
            <span v-if="detailData.satisfaction_comment" style="margin-left: 10px; color: #666;">{{ detailData.satisfaction_comment }}</span>
          </div>
          <div v-else style="color: #999;">暂未评价</div>
        </div>
        <template #footer>
          <el-button @click="detailVisible = false">关闭</el-button>
          <el-button type="primary" v-if="detailData && detailData.status !== 'closed'" @click="handleEditFromDetail">编辑</el-button>
        </template>
      </el-dialog>
    </el-card>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted, reactive } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { Plus, Search, ArrowDown } from '@element-plus/icons-vue'
import request from '@/api/request'

const loading = ref(false)
const ticketList = ref<any[]>([])
const total = ref(0)
const page = ref(1)
const size = ref(20)

const keyword = ref('')
const statusFilter = ref('')
const priorityFilter = ref('')
const typeFilter = ref('')

const stats = ref<any>({})

const dialogVisible = ref(false)
const dialogTitle = ref('新建工单')
const submitLoading = ref(false)
const formRef = ref()
const form = reactive({
  id: null as number | null,
  title: '',
  description: '',
  ticket_type: 'question',
  priority: 'normal',
  customer_name: '',
  contact_name: '',
  contact_phone: '',
  contact_email: ''
})

const rules = {
  title: [{ required: true, message: '请输入工单标题', trigger: 'blur' }],
  ticket_type: [{ required: true, message: '请选择工单类型', trigger: 'change' }]
}

const detailVisible = ref(false)
const detailData = ref<any>(null)

function getTypeLabel(type: string) {
  const map: Record<string, string> = {
    question: '咨询', bug: '故障', feature: '功能需求',
    request: '服务请求', complaint: '投诉'
  }
  return map[type] || type
}

function getTypeTag(type: string) {
  const map: Record<string, any> = {
    question: '', bug: 'danger', feature: 'warning',
    request: '', complaint: 'danger'
  }
  return map[type] || ''
}

function getPriorityLabel(priority: string) {
  const map: Record<string, string> = { low: '低', normal: '普通', high: '高', urgent: '紧急' }
  return map[priority] || priority
}

function getPriorityTag(priority: string) {
  const map: Record<string, any> = { low: 'info', normal: '', high: 'warning', urgent: 'danger' }
  return map[priority] as any || ''
}

function getStatusLabel(status: string) {
  const map: Record<string, string> = {
    new: '新建', in_progress: '处理中',
    waiting_customer: '待客户确认', resolved: '已解决', closed: '已关闭'
  }
  return map[status] || status
}

function getStatusTag(status: string) {
  const map: Record<string, any> = {
    new: 'info', in_progress: 'warning',
    waiting_customer: '', resolved: 'success', closed: 'info'
  }
  return map[status] as any || ''
}

async function loadStats() {
  try {
    const res = await request.get('/ticket/stats/overview')
    if (res.data?.code === 200) {
      stats.value = res.data.data || {}
    }
  } catch (error) {
    console.error('加载统计数据失败:', error)
  }
}

async function loadData() {
  loading.value = true
  try {
    const params: any = {
      page: page.value,
      size: size.value
    }
    if (keyword.value) params.keyword = keyword.value
    if (statusFilter.value) params.status = statusFilter.value
    if (priorityFilter.value) params.priority = priorityFilter.value
    if (typeFilter.value) params.ticket_type = typeFilter.value
    
    const res = await request.get('/ticket/list', { params })
    if (res.data?.code === 200) {
      ticketList.value = res.data.data?.items || []
      total.value = res.data.data?.total || 0
    }
  } finally {
    loading.value = false
  }
}

function filterByStatus(status: string) {
  statusFilter.value = status
  loadData()
}

function resetFilters() {
  keyword.value = ''
  statusFilter.value = ''
  priorityFilter.value = ''
  typeFilter.value = ''
  loadData()
}

function handleAdd() {
  Object.assign(form, {
    id: null, title: '', description: '', ticket_type: 'question',
    priority: 'normal', customer_name: '', contact_name: '', contact_phone: '', contact_email: ''
  })
  dialogTitle.value = '新建工单'
  dialogVisible.value = true
}

function handleEdit(row: any) {
  Object.assign(form, {
    id: row.id, title: row.title, description: row.description,
    ticket_type: row.ticket_type, priority: row.priority,
    customer_name: row.customer_name || '', contact_name: row.contact_name || '',
    contact_phone: row.contact_phone || '', contact_email: row.contact_email || ''
  })
  dialogTitle.value = '编辑工单'
  dialogVisible.value = true
}

async function handleSubmit() {
  if (!formRef.value) return
  await formRef.value.validate()
  
  submitLoading.value = true
  try {
    let url, method
    if (form.id) {
      url = '/api/ticket/' + form.id
      method = 'put'
    } else {
      url = '/api/ticket/create'
      method = 'post'
    }
    
    const res = await request({ url, method, data: form })
    if (res.data?.code === 200) {
      ElMessage.success(form.id ? '更新成功' : '工单创建成功')
      dialogVisible.value = false
      loadData()
      loadStats()
    }
  } finally {
    submitLoading.value = false
  }
}

async function handleView(row: any) {
  try {
    const res = await request.get('/ticket/' + row.id)
    if (res.data?.code === 200) {
      detailData.value = res.data.data
      detailVisible.value = true
    }
  } catch (error) {
    console.error('加载工单详情失败:', error)
  }
}

function handleEditFromDetail() {
  detailVisible.value = false
  if (detailData.value) {
    handleEdit(detailData.value)
  }
}

async function handleStatusChange(command: string, row: any) {
  const statusLabels: Record<string, string> = {
    in_progress: '开始处理',
    waiting_customer: '标记为等待客户确认',
    resolved: '标记为已解决',
    closed: '关闭工单'
  }
  
  try {
    const res = await request.put('/ticket/' + row.id, { status: command })
    if (res.data?.code === 200) {
      ElMessage.success(statusLabels[command] + '成功')
      loadData()
      loadStats()
    }
  } catch (error: any) {
    ElMessage.error(error.response?.data?.detail || '操作失败')
  }
}

onMounted(() => {
  loadData()
  loadStats()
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

.stats-row {
  display: flex;
  gap: 12px;
  margin-bottom: 12px;
}

.stat-card {
  flex: 1;
  padding: 12px;
  border-radius: 8px;
  text-align: center;
  cursor: pointer;
  transition: all 0.3s;
}

.stat-card:hover {
  transform: translateY(-2px);
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.1);
}

.stat-num {
  font-size: 22px;
  font-weight: bold;
  color: #fff;
}

.stat-label {
  font-size: 12px;
  color: rgba(255, 255, 255, 0.9);
  margin-top: 2px;
}

.stat-new { background: linear-gradient(135deg, #409EFF, #66b1ff); }
.stat-progress { background: linear-gradient(135deg, #E6A23C, #ebb563); }
.stat-waiting { background: linear-gradient(135deg, #F56C6C, #f89898); }
.stat-resolved { background: linear-gradient(135deg, #67C23A, #85ce61); }
.stat-closed { background: linear-gradient(135deg, #909399, #a6a9ad); }

.search-bar {
  margin-bottom: 12px;
  display: flex;
  align-items: center;
  flex-wrap: wrap;
  gap: 8px;
}

.pagination-wrapper {
  margin-top: 12px;
  display: flex;
  justify-content: flex-end;
}

.detail-content {
  max-height: 60vh;
  overflow-y: auto;
}

.description-text {
  padding: 10px;
  background: #f5f7fa;
  border-radius: 4px;
  line-height: 1.6;
  white-space: pre-wrap;
}
</style>
