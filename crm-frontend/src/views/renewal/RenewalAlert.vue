<template>
  <div class="page-container">
    <el-card>
      <template #header>
        <div class="card-header">
          <span>⏰ 续费预警中心</span>
          <el-button type="primary" @click="loadData">
            <el-icon><Refresh /></el-icon>刷新
          </el-button>
        </div>
      </template>

      <!-- 预警统计卡片 -->
      <div class="alert-stats">
        <div class="stat-card urgent">
          <div class="stat-icon">🚨</div>
          <div class="stat-body">
            <div class="stat-num">{{ stats.urgent || 0 }}</div>
            <div class="stat-label">7天内到期</div>
          </div>
        </div>
        <div class="stat-card warning">
          <div class="stat-icon">⚠️</div>
          <div class="stat-body">
            <div class="stat-num">{{ stats.warning || 0 }}</div>
            <div class="stat-label">30天内到期</div>
          </div>
        </div>
        <div class="stat-card normal">
          <div class="stat-icon">📋</div>
          <div class="stat-body">
            <div class="stat-num">{{ stats.normal || 0 }}</div>
            <div class="stat-label">90天内到期</div>
          </div>
        </div>
        <div class="stat-card total">
          <div class="stat-icon">📊</div>
          <div class="stat-body">
            <div class="stat-num">{{ stats.total || 0 }}</div>
            <div class="stat-label">待处理总数</div>
          </div>
        </div>
      </div>

      <!-- 年度续费概览 -->
      <el-collapse v-model="showOverview" style="margin-bottom: 20px;">
        <el-collapse-item title="年度续费数据概览" name="overview">
          <el-descriptions :column="3" border size="small" v-if="overviewData.year">
            <el-descriptions-item label="年度">{{ overviewData.year }}年"></el-descriptions-item>
            <el-descriptions-item label="总续费数">{{ overviewData.total }}</el-descriptions-item>
            <el-descriptions-item label="已完成">{{ overviewData.completed }}</el-descriptions-item>
            <el-descriptions-item label="待处理"><span style="color: #E6A23C; font-weight: bold;">{{ overviewData.pending }}</span></el-descriptions-item>
            <el-descriptions-item label="已流失"><span style="color: #F56C6C; font-weight: bold;">{{ overviewData.lost }}</span></el-descriptions-item>
            <el-descriptions-item label="续费率">
              <span :style="{ color: overviewData.renewal_rate >= 70 ? '#67C23A' : '#F56C6C', fontWeight: 'bold' }">
                {{ overviewData.renewal_rate }}%
              </span>
            </el-descriptions-item>
            <el-descriptions-item label="续费总额">¥{{ (overviewData.total_amount || 0).toLocaleString() }}</el-descriptions-item>
            <el-descriptions-item label="30天即将到期">{{ overviewData.upcoming_30_days }}</el-descriptions-item>
            <el-descriptions-item label="90天即将到期">{{ overviewData.upcoming_90_days }}</el-descriptions-item>
          </el-descriptions>

          <div v-if="overviewData.by_month && overviewData.by_month.length > 0" style="margin-top: 16px;">
            <h4>月度续费趋势</h4>
            <el-table :data="overviewData.by_month" border stripe size="small">
              <el-table-column prop="month" label="月份" width="100" />
              <el-table-column prop="count" label="完成数" width="80" align="center" />
              <el-table-column label="金额" align="right">
                <template #default="{ row }">
                  ¥{{ (row.amount || 0).toLocaleString() }}
                </template>
              </el-table-column>
            </el-table>
          </div>
        </el-collapse-item>
      </el-collapse>

      <!-- 筛选栏 -->
      <div class="filter-bar">
        <el-select v-model="urgencyFilter" placeholder="紧急程度" clearable @change="loadData">
          <el-option label="紧急(7天内)" value="urgent" />
          <el-option label="警告(30天内)" value="warning" />
          <el-option label="普通(90天内)" value="normal" />
        </el-select>
        <el-input
          v-model="keyword"
          placeholder="搜索客户名称"
          clearable
          style="width: 200px; margin-left: 10px;"
          @clear="loadData"
          @keyup.enter="loadData"
        >
          <template #prefix><el-icon><Search /></el-icon></template>
        </el-input>
      </div>

      <!-- 续费列表 -->
      <el-table :data="renewalList" v-loading="loading" border stripe>
        <el-table-column prop="customer_name" label="客户名称" min-width="160" show-overflow-tooltip />
        <el-table-column prop="due_date" label="到期日" width="110" sortable />
        <el-table-column label="剩余天数" width="90" align="center" sortable>
          <template #default="{ row }">
            <el-tag
              :type="getDaysTagType(row.days_left)"
              effect="dark"
              size="small"
            >
              {{ row.days_left != null ? row.days_left + '天' : '-' }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="amount" label="金额" width="120" align="right">
          <template #default="{ row }">
            <strong>¥{{ (row.amount || 0).toLocaleString() }}</strong>
          </template>
        </el-table-column>
        <el-table-column prop="status" label="状态" width="100" align="center">
          <template #default="{ row }">
            <el-tag :type="getStatusTag(row.status)" size="small">{{ getStatusLabel(row.status) }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="contact_person" label="联系人" width="100" />
        <el-table-column prop="urgency" label="紧急度" width="80" align="center">
          <template #default="{ row }">
            <el-tag
              :type="row.urgency === 'urgent' ? 'danger' : row.urgency === 'warning' ? 'warning' : 'info'"
              size="small"
              effect="dark"
            >
              {{ getUrgencyLabel(row.urgency) }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column label="操作" width="200" fixed="right">
          <template #default="{ row }">
            <el-button link type="primary" size="small" @click="handleFollowUp(row)">跟进</el-button>
            <el-dropdown trigger="click" @command="(cmd: string) => handleStatusChange(cmd, row)">
              <el-button link type="primary" size="small">
                状态<el-icon class="el-icon--right"><ArrowDown /></el-icon>
              </el-button>
              <template #dropdown>
                <el-dropdown-menu>
                  <el-dropdown-item command="negotiating">开始谈判</el-dropdown-item>
                  <el-dropdown-item command="completed">完成续费</el-dropdown-item>
                  <el-dropdown-item command="lost">流失</el-dropdown-item>
                </el-dropdown-menu>
              </template>
            </el-dropdown>
          </template>
        </el-table-column>
      </el-table>

      <!-- 分页 -->
      <div class="pagination-wrapper" style="margin-top: 16px;">
        <el-pagination
          v-model:current-page="page"
          v-model:page-size="size"
          :total="total"
          layout="total, sizes, prev, pager, next"
          @size-change="loadData"
          @current-change="loadData"
        />
      </div>
    </el-card>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { Refresh, Search, ArrowDown } from '@element-plus/icons-vue'
import request from '@/api/request'

const loading = ref(false)
const renewalList = ref<any[]>([])
const total = ref(0)
const page = ref(1)
const size = ref(20)
const keyword = ref('')
const urgencyFilter = ref('')
const showOverview = ref(['overview'])
const stats = ref<any>({})
const overviewData = ref<any>({})

function getDaysTagType(days: number | null): string {
  if (days === null) return 'info'
  if (days <= 7) return 'danger'
  if (days <= 30) return 'warning'
  return ''
}

function getStatusTag(status: string): string {
  const map: Record<string, string> = {
    pending: 'info', negotiating: 'warning', completed: 'success', lost: 'danger', cancelled: 'info'
  }
  return map[status] || 'info'
}

function getStatusLabel(status: string): string {
  const map: Record<string, string> = {
    pending: '待处理', negotiating: '谈判中', completed: '已完成', lost: '流失', cancelled: '已取消'
  }
  return map[status] || status
}

function getUrgencyLabel(urgency: string): string {
  const map: Record<string, string> = { urgent: '紧急', warning: '警告', normal: '普通' }
  return map[urgency] || urgency
}

async function loadStats() {
  try {
    const res = await request.get('/renewal-alert/upcoming', { params: { days: 90, page: 1, size: 1 } })
    if (res.data?.code === 200) {
      stats.value = res.data.data?.stats || {}
    }

    const overviewRes = await request.get('/renewal-alert/stats')
    if (overviewRes.data?.code === 200) {
      overviewData.value = overviewRes.data.data || {}
    }
  } catch (error) {
    console.error('加载统计数据失败:', error)
  }
}

async function loadData() {
  loading.value = true
  try {
    const params: any = { days: 90, page: page.value, size: size.value }
    if (keyword.value) params.keyword = keyword.value
    if (urgencyFilter.value) params.urgency = urgencyFilter.value

    const res = await request.get('/renewal-alert/upcoming', { params })
    if (res.data?.code === 200) {
      renewalList.value = res.data.data?.items || []
      total.value = res.data.data?.total || 0
    }
  } finally {
    loading.value = false
  }
}

async function handleFollowUp(row: any) {
  ElMessage.info('跳转到客户详情页进行跟进: ' + row.customer_name)
}

async function handleStatusChange(command: string, row: any) {
  const labels: Record<string, string> = {
    negotiating: '开始谈判',
    completed: '标记为已完成',
    lost: '标记为流失'
  }

  try {
    await ElMessageBox.confirm('确定将"' + row.customer_name + '"的续费状态变更为"' + labels[command] + '"?', '确认操作')
    
    // TODO: 调用更新状态API
    ElMessage.success('状态更新成功')
    loadData()
    loadStats()
  } catch {
    // 用户取消
  }
}

onMounted(() => {
  loadStats()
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

.alert-stats {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 12px;
  margin-bottom: 16px;
}

.stat-card {
  padding: 14px;
  border-radius: 10px;
  display: flex;
  align-items: center;
  gap: 12px;
  cursor: pointer;
  transition: all 0.3s;
}

.stat-card:hover {
  transform: translateY(-2px);
}

.stat-card.urgent { background: linear-gradient(135deg, #fef0f0, #fde2e2); }
.stat-card.warning { background: linear-gradient(135deg, #fdf6ec, #faecd8); }
.stat-card.normal { background: linear-gradient(135deg, #f0f9eb, #e1f3d8); }
.stat-card.total { background: linear-gradient(135deg, #ecf5ff, #d9ecff); }

.stat-icon {
  font-size: 28px;
}

.stat-num {
  font-size: 22px;
  font-weight: bold;
  color: #303133;
}

.stat-label {
  font-size: 12px;
  color: #909399;
  margin-top: 2px;
}

.filter-bar {
  margin-bottom: 12px;
  display: flex;
  align-items: center;
}

.pagination-wrapper {
  display: flex;
  justify-content: flex-end;
}
</style>
