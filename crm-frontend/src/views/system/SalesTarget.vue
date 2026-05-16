<template>
  <div class="page-container">
    <el-card>
      <template #header>
        <div class="card-header">
          <span>销售目标管理</span>
          <el-button type="primary" @click="handleAdd">
            <el-icon><Plus /></el-icon>设定目标
          </el-button>
        </div>
      </template>

      <!-- 年份选择 -->
      <div class="year-selector">
        <span style="margin-right: 12px; font-weight: bold;">选择年份:</span>
        <el-radio-group v-model="selectedYear" size="large" @change="loadData">
          <el-radio-button :value="2024">2024</el-radio-button>
          <el-radio-button :value="2025">2025</el-radio-button>
          <el-radio-button :value="2026">2026</el-radio-button>
        </el-radio-group>
      </div>

      <!-- 统计概览卡片 -->
      <div class="overview-cards" v-if="stats.total_target > 0">
        <el-card class="overview-card" shadow="hover">
          <div class="ov-title">年度目标总额</div>
          <div class="ov-value">¥{{ formatMoney(stats.total_target) }}</div>
        </el-card>
        <el-card class="overview-card" shadow="hover">
          <div class="ov-title">已完成金额</div>
          <div class="ov-value success">¥{{ formatMoney(stats.total_achieved) }}</div>
        </el-card>
        <el-card class="overview-card" shadow="hover">
          <div class="ov-title">完成率</div>
          <div class="ov-value" :class="getCompletionClass(stats.completion_rate)">
            {{ stats.completion_rate }}%
          </div>
          <el-progress
            :percentage="stats.completion_rate"
            :color="getProgressColor(stats.completion_rate)"
            :stroke-width="10"
            style="margin-top: 8px;"
          />
        </el-card>
        <el-card class="overview-card" shadow="hover">
          <div class="ov-title">目标数量</div>
          <div class="ov-value">{{ targetList.length }} 个</div>
        </el-card>
      </div>

      <!-- 目标列表 -->
      <el-table :data="targetList" v-loading="loading" border stripe style="margin-top: 20px;">
        <el-table-column prop="id" label="ID" width="70" />
        <el-table-column prop="year" label="年份" width="80" />
        <el-table-column prop="month" label="月份" width="80">
          <template #default="{ row }">
            {{ row.month ? row.month + '月' : '全年' }}
          </template>
        </el-table-column>
        <el-table-column prop="target_type" label="目标类型" width="100">
          <template #default="{ row }">
            <el-tag size="small">{{ row.target_type === 'sales' ? '销售额' : '签约数' }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="target_amount" label="目标金额(万)" width="130">
          <template #default="{ row }">
            <span style="font-weight: bold; color: #409EFF;">¥{{ (row.target_amount / 10000).toFixed(1) }}</span>
          </template>
        </el-table-column>
        <el-table-column prop="target_count" label="目标数量" width="90" />
        <el-table-column prop="achieved_amount" label="已完成(万)" width="120">
          <template #default="{ row }">
            <span style="color: #67C23A;">¥{{ ((row.achieved_amount || 0) / 10000).toFixed(1) }}</span>
          </template>
        </el-table-column>
        <el-table-column label="完成率" width="120">
          <template #default="{ row }">
            <el-progress
              :percentage="calcRate(row.target_amount, row.achieved_amount)"
              :stroke-width="8"
              style="width: 100%;"
            />
          </template>
        </el-table-column>
        <el-table-column prop="department" label="部门" width="120" />
        <el-table-column label="操作" width="180" fixed="right">
          <template #default="{ row }">
            <el-button link type="primary" size="small" @click="handleEdit(row)">编辑</el-button>
            <el-popconfirm title="确定删除该目标？" @confirm="handleDelete(row)">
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
        width="500px"
        :close-on-click-modal="false"
      >
        <el-form ref="formRef" :model="form" :rules="rules" label-width="110px">
          <el-form-item label="目标年份" prop="year">
            <el-input-number v-model="form.year" :min="2020" :max="2030" style="width: 100%;" />
          </el-form-item>
          <el-form-item label="目标月份" prop="month">
            <el-select v-model="form.month" placeholder="选择月份（不选则为全年目标）" clearable style="width: 100%;">
              <el-option v-for="m in 12" :key="m" :label="m + '月'" :value="m" />
            </el-select>
          </el-form-item>
          <el-form-item label="目标类型" prop="target_type">
            <el-radio-group v-model="form.target_type">
              <el-radio value="sales">销售额</el-radio>
              <el-radio value="count">签约数</el-radio>
            </el-radio-group>
          </el-form-item>
          <el-form-item label="目标金额(元)" prop="target_amount" v-if="form.target_type === 'sales'">
            <el-input-number
              v-model="form.target_amount"
              :min="0"
              :step="10000"
              style="width: 100%;"
              :precision="2"
            />
          </el-form-item>
          <el-form-item label="目标数量" prop="target_count" v-else>
            <el-input-number v-model="form.target_count" :min="1" style="width: 100%;" />
          </el-form-item>
          <el-form-item label="所属部门" prop="department">
            <el-input v-model="form.department" placeholder="如：销售一部、华南大区等（可选）" />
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
const targetList = ref<any[]>([])
const selectedYear = ref(new Date().getFullYear())
const stats = ref<any>({})

const dialogVisible = ref(false)
const dialogTitle = ref('设定销售目标')
const submitLoading = ref(false)
const formRef = ref()
const form = reactive({
  id: null as number | null,
  year: new Date().getFullYear(),
  month: null as number | null,
  target_type: 'sales',
  target_amount: 0,
  target_count: 0,
  department: ''
})

const rules = {
  year: [{ required: true, message: '请选择年份', trigger: 'change' }],
  target_type: [{ required: true, message: '请选择目标类型', trigger: 'change' }]
}

function formatMoney(value: number): string {
  if (!value) return '0.00'
  return Number(value).toLocaleString('zh-CN', { minimumFractionDigits: 2, maximumFractionDigits: 2 })
}

function calcRate(target: number, achieved: number): number {
  if (!target || target === 0) return 0
  const rate = ((achieved || 0) / target) * 100
  return Math.min(Math.round(rate * 10) / 10, 100)
}

function getCompletionClass(rate: number): string {
  if (rate >= 100) return 'success'
  if (rate >= 70) return 'warning'
  return 'danger'
}

function getProgressColor(rate: number): string {
  if (rate >= 100) return '#67C23A'
  if (rate >= 70) return '#E6A23C'
  return '#F56C6C'
}

async function loadStats() {
  try {
    const res = await request.get('/sales-target/stats', { params: { year: selectedYear.value } })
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
    const params: any = { year: selectedYear.value }
    
    const res = await request.get('/sales-target/list', { params })
    if (res.data?.code === 200) {
      targetList.value = res.data.data || []
    }
    
    await loadStats()
  } finally {
    loading.value = false
  }
}

function handleAdd() {
  Object.assign(form, {
    id: null,
    year: selectedYear.value,
    month: null,
    target_type: 'sales',
    target_amount: 0,
    target_count: 0,
    department: ''
  })
  dialogTitle.value = '设定销售目标'
  dialogVisible.value = true
}

function handleEdit(row: any) {
  Object.assign(form, {
    id: row.id,
    year: row.year,
    month: row.month,
    target_type: row.target_type,
    target_amount: row.target_amount,
    target_count: row.target_count,
    department: row.department || ''
  })
  dialogTitle.value = '编辑销售目标'
  dialogVisible.value = true
}

async function handleSubmit() {
  if (!formRef.value) return
  await formRef.value.validate()
  
  submitLoading.value = true
  try {
    const data = {
      year: form.year,
      month: form.month,
      target_type: form.target_type,
      target_amount: form.target_type === 'sales' ? form.target_amount : 0,
      target_count: form.target_type === 'count' ? form.target_count : 0,
      department: form.department
    }
    
    const url = form.id ? '/api/sales-target/' + form.id : '/api/sales-target/create'
    const method = form.id ? 'put' : 'post'
    
    const res = await request({ url, method, data })
    if (res.data?.code === 200) {
      ElMessage.success(form.id ? '更新成功' : '目标设定成功')
      dialogVisible.value = false
      loadData()
    }
  } finally {
    submitLoading.value = false
  }
}

async function handleDelete(row: any) {
  const res = await request.delete('/sales-target/' + row.id)
  if (res.data?.code === 200) {
    ElMessage.success('删除成功')
    loadData()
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

.year-selector {
  margin-bottom: 16px;
  padding: 12px;
  background: #f5f7fa;
  border-radius: 8px;
  display: flex;
  align-items: center;
}

.overview-cards {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 12px;
  margin-bottom: 16px;
}

.overview-card {
  text-align: center;
}

.ov-title {
  font-size: 12px;
  color: #909399;
  margin-bottom: 6px;
}

.ov-value {
  font-size: 22px;
  font-weight: bold;
  color: #303133;
}

.ov-value.success {
  color: #67C23A;
}

.ov-value.warning {
  color: #E6A23C;
}

.ov-value.danger {
  color: #F56C6C;
}
</style>
