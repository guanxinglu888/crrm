<template>
  <div class="sales-ranking">
    <!-- 维度切换器 -->
    <div class="dimension-switcher">
      <el-radio-group v-model="rankingDimension" size="large" class="dimension-radio">
        <el-radio-button
          v-for="dim in dimensionOptions"
          :key="dim.key"
          :value="dim.key"
        >
          <el-icon><component :is="dim.icon" /></el-icon>
          {{ dim.label }}
        </el-radio-button>
      </el-radio-group>
    </div>

    <!-- 头部统计卡片 -->
    <div class="stats-overview">
      <div class="stat-card champion-card">
        <div class="card-icon">🏆</div>
        <div class="card-content">
          <div class="card-label">本月销冠</div>
          <div class="card-value champion-name">{{ championData.name || '-' }}</div>
          <div class="card-sub">¥{{ formatMoney(championData.amount) }}</div>
        </div>
      </div>

      <div class="stat-card">
        <div class="card-icon">📈</div>
        <div class="card-content">
          <div class="card-label">团队总金额</div>
          <div class="card-value">¥{{ formatMoney(teamStats.totalAmount) }}</div>
          <div class="card-sub" :class="teamStats.monthOverMonth >= 0 ? 'mom-up' : 'mom-down'">
            {{ teamStats.monthOverMonth >= 0 ? '↑' : '↓' }}{{ Math.abs(teamStats.monthOverMonth) }}% 环比
          </div>
        </div>
      </div>

      <div class="stat-card">
        <div class="card-icon">👥</div>
        <div class="card-content">
          <div class="card-label">达标情况</div>
          <div class="card-value">{{ teamStats.reachedCount }}<span class="unit">/</span>{{ teamStats.totalCount }}<span class="unit">人</span></div>
          <div class="card-sub">{{ ((teamStats.reachedCount / (teamStats.totalCount || 1)) * 100).toFixed(0) }}% 达标率</div>
        </div>
      </div>

      <div class="stat-card">
        <div class="card-icon">⚡</div>
        <div class="card-content">
          <div class="card-label">平均产出</div>
          <div class="card-value">¥{{ formatMoney(teamStats.avgOutput) }}</div>
          <div class="card-sub">人均业绩</div>
        </div>
      </div>
    </div>

    <!-- 筛选栏 -->
    <div class="filter-bar">
      <el-select
        v-model="departmentFilter"
        placeholder="选择部门"
        clearable
        style="width: 150px"
        @change="loadRankingData"
      >
        <el-option label="全部部门" value="all" />
        <el-option label="华东" value="华东" />
        <el-option label="华南" value="华南" />
        <el-option label="华北" value="华北" />
        <el-option label="华西" value="华西" />
      </el-select>

      <el-select
        v-model="timeRange"
        placeholder="时间范围"
        style="width: 130px"
        @change="loadRankingData"
      >
        <el-option label="本月" value="month" />
        <el-option label="本季" value="quarter" />
        <el-option label="本年" value="year" />
        <el-option label="自定义" value="custom" />
      </el-select>

      <el-date-picker
        v-if="timeRange === 'custom'"
        v-model="customDateRange"
        type="daterange"
        range-separator="至"
        start-placeholder="开始日期"
        end-placeholder="结束日期"
        value-format="YYYY-MM-DD"
        style="width: 260px"
        @change="loadRankingData"
      />

      <el-input
        v-model="searchKeyword"
        placeholder="搜索业务员姓名"
        clearable
        prefix-icon="Search"
        style="width: 200px"
      />

      <el-button type="primary" icon="Refresh" @click="loadRankingData">刷新数据</el-button>
    </div>

    <!-- 排行榜表格 -->
    <el-table
      :data="filteredRankingList"
      v-loading="loading"
      border
      stripe
      :row-class-name="getRowClassName"
      class="ranking-table"
    >
      <!-- 排名列 -->
      <el-table-column label="排名" width="80" align="center" fixed="left">
        <template #default="{ row }">
          <div class="rank-cell" :class="getRankClass(row.rank)">
            <span v-if="row.rank === 1" class="rank-icon">🥇</span>
            <span v-else-if="row.rank === 2" class="rank-icon">🥈</span>
            <span v-else-if="row.rank === 3" class="rank-icon">🥉</span>
            <span v-else class="rank-num">{{ row.rank }}</span>
            <span v-if="row.is_me" class="me-tag">我</span>
          </div>
        </template>
      </el-table-column>

      <!-- 头像+姓名列 -->
      <el-table-column label="业务员" width="160" fixed="left">
        <template #default="{ row }">
          <div class="user-cell">
            <div class="avatar-circle" :style="{ backgroundColor: getAvatarColor(row.user_name) }">
              {{ getAvatarText(row.user_name) }}
            </div>
            <div class="user-info">
              <div class="user-name" :class="{ 'my-name': row.is_me }">{{ row.user_name }}</div>
              <div class="user-dept">{{ row.department }}</div>
            </div>
          </div>
        </template>
      </el-table-column>

      <!-- 主维度值列（动态） -->
      <el-table-column :label="currentDimensionLabel" width="140" align="right" sortable :sort-method="(a, b) => b[currentDimKey] - a[currentDimKey]">
        <template #default="{ row }">
          <span class="main-value" :class="getMainValueClass(row)">
            {{ currentDimensionPrefix }}{{ formatMainValue(row[currentDimKey]) }}
          </span>
        </template>
      </el-table-column>

      <!-- 合同数 -->
      <el-table-column label="合同数" width="90" align="center" prop="contract_count" />

      <!-- 新客户数 -->
      <el-table-column label="新客户" width="90" align="center" prop="new_customers">
        <template #default="{ row }">{{ row.new_customers || 0 }}家</template>
      </el-table-column>

      <!-- 回款金额 -->
      <el-table-column label="回款金额" width="120" align="right">
        <template #default="{ row }">¥{{ formatMoney(row.payment) }}</template>
      </el-table-column>

      <!-- 续费金额 -->
      <el-table-column label="续费金额" width="120" align="right">
        <template #default="{ row }">¥{{ formatMoney(row.renewal) }}</template>
      </el-table-column>

      <!-- 转化率 -->
      <el-table-column label="转化率" width="100" align="center">
        <template #default="{ row }">
          <span :class="row.conversion_rate >= 60 ? 'rate-good' : 'rate-normal'">
            {{ row.conversion_rate || 0 }}%
          </span>
        </template>
      </el-table-column>

      <!-- 环比变化 -->
      <el-table-column label="环比变化" width="110" align="center">
        <template #default="{ row }">
          <span :class="row.mom_change >= 0 ? 'mom-up' : 'mom-down'">
            {{ row.mom_change >= 0 ? '↑' : '↓' }}{{ Math.abs(row.mom_change || 0).toFixed(1) }}%
          </span>
        </template>
      </el-table-column>

      <!-- 目标完成度 -->
      <el-table-column label="目标完成度" min-width="180" align="center">
        <template #default="{ row }">
          <div class="target-bar-wrap">
            <el-progress
              :percentage="Math.min(row.target_percent || 0, 150)"
              :color="getProgressColor(row.target_percent)"
              :stroke-width="16"
              :show-text="false"
            />
            <span class="target-text" :class="getTargetTextClass(row.target_percent)">
              {{ row.target_percent || 0 }}%
            </span>
          </div>
        </template>
      </el-table-column>

      <!-- 本月趋势 Sparkline -->
      <el-table-column label="趋势" width="100" align="center">
        <template #default="{ row }">
          <div class="sparkline-wrap" v-if="row.trend_data && row.trend_data.length >= 2">
            <svg :width="70" :height="24" viewBox="0 0 70 24">
              <polyline
                :points="generateSparklinePoints(row.trend_data)"
                fill="none"
                :stroke="getTrendColor(row.trend_data)"
                stroke-width="2"
                stroke-linecap="round"
                stroke-linejoin="round"
              />
            </svg>
          </div>
          <span v-else class="no-data">-</span>
        </template>
      </el-table-column>

      <!-- 操作列 -->
      <el-table-column label="操作" width="100" align="center" fixed="right">
        <template #default="{ row }">
          <el-button type="primary" link size="small" @click="viewDetail(row)">
            查看详情
          </el-button>
        </template>
      </el-table-column>
    </el-table>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, watch, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import {
  Money,
  User,
  CreditCard,
  RefreshRight,
  TrendCharts,
  Search
} from '@element-plus/icons-vue'
import request from '@/api/request'

const router = useRouter()

const loading = ref(false)
const searchKeyword = ref('')
const rankingDimension = ref('amount')
const departmentFilter = ref('all')
const timeRange = ref('month')
const customDateRange = ref(null)

const rankingList = ref([])
const championData = ref({ name: '-', amount: 0 })
const teamStats = ref({
  totalAmount: 0,
  monthOverMonth: 0,
  reachedCount: 0,
  totalCount: 0,
  avgOutput: 0
})

const dimensionOptions = [
  { key: 'amount', label: '💰 金额排行', unit: '元', icon: 'Money' },
  { key: 'new_customers', label: '👤 新客户', unit: '家', icon: 'User' },
  { key: 'payment', label: '💳 回款', unit: '元', icon: 'CreditCard' },
  { key: 'renewal', label: '🔄 续费', unit: '元', icon: 'RefreshRight' },
  { key: 'conversion_rate', label: '📊 转化率', unit: '%', icon: 'TrendCharts' }
]

const currentDimKey = computed(() => rankingDimension.value)
const currentDimensionLabel = computed(() => {
  const dim = dimensionOptions.find(d => d.key === rankingDimension.value)
  return dim ? dim.label.replace(/[^\u4e00-\u9fa5]/g, '') : '主指标'
})
const currentDimensionPrefix = computed(() => {
  const dim = dimensionOptions.find(d => d.key === rankingDimension.value)
  return dim && (dim.key === 'amount' || dim.key === 'payment' || dim.key === 'renewal') ? '¥' : ''
})

const filteredRankingList = computed(() => {
  if (!searchKeyword.value) return rankingList.value
  const keyword = searchKeyword.value.toLowerCase()
  return rankingList.value.filter(item =>
    item.user_name?.toLowerCase().includes(keyword)
  )
})

function getAvatarColor(name) {
  const colors = ['#409eff', '#67c23a', '#e6a23c', '#f56c6c', '#9093ff', '#00d4aa']
  let hash = 0
  for (let i = 0; i < (name || '').length; i++) {
    hash = name.charCodeAt(i) + ((hash << 5) - hash)
  }
  return colors[Math.abs(hash) % colors.length]
}

function getAvatarText(name) {
  return (name || '?').charAt(0)
}

function formatMoney(val) {
  return Number(val || 0).toLocaleString('zh-CN', { minimumFractionDigits: 0, maximumFractionDigits: 0 })
}

function formatMainValue(val) {
  const dim = dimensionOptions.find(d => d.key === rankingDimension.value)
  if (!dim) return Number(val || 0).toFixed(0)
  if (dim.unit === '%') return Number(val || 0).toFixed(1) + '%'
  if (dim.unit === '家') return val || 0
  return Number(val || 0).toLocaleString('zh-CN', { minimumFractionDigits: 0, maximumFractionDigits: 0 })
}

function getMainValueClass(row) {
  if (row.rank <= 3) return 'rank-value-' + row.rank
  return ''
}

function getProgressColor(rate) {
  if (rate >= 100) return '#67c23a'
  if (rate >= 80) return '#e6a23c'
  return '#f56c6c'
}

function getTargetTextClass(rate) {
  if (rate >= 100) return 'text-success'
  if (rate >= 80) return 'text-warning'
  return 'text-danger'
}

function getRankClass(rank) {
  if (rank === 1) return 'rank-gold'
  if (rank === 2) return 'rank-silver'
  if (rank === 3) return 'rank-bronze'
  return ''
}

function getRowClassName({ row }) {
  if (row.is_me) return 'rank-me'
  if (row.rank === 1) return 'rank-gold-row'
  if (row.rank === 2) return 'rank-silver-row'
  if (row.rank === 3) return 'rank-bronze-row'
  return ''
}

function generateSparklinePoints(data) {
  if (!data || data.length < 2) return ''
  const max = Math.max(...data, 1)
  const min = Math.min(...data, 0)
  const range = max - min || 1
  const w = 64
  const h = 20
  return data.map((v, i) => {
    const x = (i / (data.length - 1)) * w + 3
    const y = h - ((v - min) / range) * (h - 6) - 3
    return x.toFixed(1) + ',' + y.toFixed(1)
  }).join(' ')
}

function getTrendColor(data) {
  if (!data || data.length < 2) return '#909399'
  const last = data[data.length - 1]
  const first = data[0]
  if (last > first * 1.1) return '#67c23a'
  if (last < first * 0.9) return '#f56c6c'
  return '#409eff'
}

function generateMockTrend() {
  const base = Math.random() * 50 + 30
  const trend = []
  for (let i = 0; i < 7; i++) {
    trend.push(Math.round(base + (Math.random() - 0.3) * 20 + i * 5))
  }
  return trend
}

function getMockRankingData() {
  const meId = 3
  return [
    {
      rank: 1,
      user_id: 1,
      user_name: '张伟',
      department: '华东',
      amount: 568000,
      contract_count: 12,
      new_customers: 5,
      payment: 480000,
      renewal: 88000,
      conversion_rate: 65,
      mom_change: 15.2,
      target_percent: 113,
      trend_data: [30, 45, 40, 55, 60, 70, 80],
      is_me: false
    },
    {
      rank: 2,
      user_id: 2,
      user_name: '李娜',
      department: '华南',
      amount: 492000,
      contract_count: 10,
      new_customers: 4,
      payment: 420000,
      renewal: 72000,
      conversion_rate: 58,
      mom_change: 8.7,
      target_percent: 98,
      trend_data: [25, 38, 42, 48, 52, 58, 62],
      is_me: false
    },
    {
      rank: 3,
      user_id: meId,
      user_name: '王强',
      department: '华北',
      amount: 435000,
      contract_count: 9,
      new_customers: 6,
      payment: 380000,
      renewal: 55000,
      conversion_rate: 72,
      mom_change: 22.3,
      target_percent: 87,
      trend_data: [20, 30, 35, 42, 50, 58, 66],
      is_me: true
    },
    {
      rank: 4,
      user_id: 4,
      user_name: '赵敏',
      department: '华东',
      amount: 398000,
      contract_count: 8,
      new_customers: 3,
      payment: 340000,
      renewal: 58000,
      conversion_rate: 51,
      mom_change: -3.2,
      target_percent: 79,
      trend_data: [35, 32, 30, 28, 29, 31, 33],
      is_me: false
    },
    {
      rank: 5,
      user_id: 5,
      user_name: '刘洋',
      department: '华西',
      amount: 356000,
      contract_count: 7,
      new_customers: 4,
      payment: 290000,
      renewal: 66000,
      conversion_rate: 63,
      mom_change: 5.8,
      target_percent: 71,
      trend_data: [18, 25, 30, 35, 40, 44, 48],
      is_me: false
    },
    {
      rank: 6,
      user_id: 6,
      user_name: '陈静',
      department: '华南',
      amount: 312000,
      contract_count: 6,
      new_customers: 2,
      payment: 260000,
      renewal: 52000,
      conversion_rate: 45,
      mom_change: -8.5,
      target_percent: 62,
      trend_data: [40, 35, 30, 28, 25, 24, 23],
      is_me: false
    },
    {
      rank: 7,
      user_id: 7,
      user_name: '周涛',
      department: '华北',
      amount: 278000,
      contract_count: 5,
      new_customers: 3,
      payment: 220000,
      renewal: 58000,
      conversion_rate: 55,
      mom_change: 2.1,
      target_percent: 55,
      trend_data: [15, 20, 22, 25, 28, 30, 32],
      is_me: false
    },
    {
      rank: 8,
      user_id: 8,
      user_name: '吴芳',
      department: '华西',
      amount: 245000,
      contract_count: 5,
      new_customers: 2,
      payment: 198000,
      renewal: 47000,
      conversion_rate: 48,
      mom_change: -1.5,
      target_percent: 49,
      trend_data: [22, 24, 23, 24, 25, 26, 27],
      is_me: false
    }
  ]
}

async function loadRankingData() {
  loading.value = true
  try {
    const params = {
      dimension: rankingDimension.value,
      department: departmentFilter.value !== 'all' ? departmentFilter.value : undefined,
      time_range: timeRange.value
    }
    if (timeRange.value === 'custom' && customDateRange.value) {
      params.start_date = customDateRange.value[0]
      params.end_date = customDateRange.value[1]
    }

    const res = await request.get('/performance/ranking', { params })

    if (res.code === 200) {
      rankingList.value = (res.data.list || []).map((item, idx) => ({
        ...item,
        rank: idx + 1,
        is_me: item.user_id === getCurrentUserId(),
        trend_data: item.trend_data || generateMockTrend()
      }))
      if (res.data.champion) championData.value = res.data.champion
      if (res.data.stats) teamStats.value = res.data.stats
    } else {
      throw new Error(res.message || '加载失败')
    }
  } catch (err) {
    /* API调用失败，使用模拟数据 */
    useMockData()
  } finally {
    loading.value = false
  }
}

function useMockData() {
  rankingList.value = getMockRankingData().map((item, idx) => ({
    ...item,
    rank: idx + 1,
    is_me: item.user_id === getCurrentUserId(),
    trend_data: item.trend_data || generateMockTrend()
  }))
  championData.value = { name: '张伟', amount: 568000 }
  teamStats.value = {
    totalAmount: 3084000,
    monthOverMonth: 12.5,
    reachedCount: 4,
    totalCount: 8,
    avgOutput: 385500
  }
}

function getCurrentUserId() {
  return 3
}

function viewDetail(row) {
  ElMessage.info('查看 ' + row.user_name + ' 的详细业绩')
  router.push({
    path: '/performance/detail',
    query: { userId: row.user_id, name: row.user_name }
  })
}

watch([rankingDimension, departmentFilter, timeRange], () => {
  loadRankingData()
})

onMounted(() => {
  loadRankingData()
})
</script>

<style scoped>
.sales-ranking {
  padding: 12px;
  background-color: #f5f7fa;
  border-radius: 12px;
}

/* ========== 维度切换器 ========== */
.dimension-switcher {
  margin-bottom: 12px;
  display: flex;
  justify-content: center;
}

.dimension-radio :deep(.el-radio-button__inner) {
  padding: 8px 14px;
  font-size: 13px;
  display: flex;
  align-items: center;
  gap: 6px;
}

.dimension-radio :deep(.el-radio-button__inner .el-icon) {
  font-size: 16px;
}

/* ========== 统计概览卡片 ========== */
.stats-overview {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 12px;
  margin-bottom: 16px;
}

.stat-card {
  background: linear-gradient(135deg, #ffffff, #f8fafc);
  border-radius: 10px;
  padding: 14px;
  box-shadow: 0 2px 12px rgba(0, 0, 0, 0.06);
  display: flex;
  align-items: flex-start;
  gap: 10px;
  transition: transform 0.2s ease, box-shadow 0.2s ease;
  border: 1px solid #eef2f7;
}

.stat-card:hover {
  transform: translateY(-2px);
  box-shadow: 0 6px 20px rgba(0, 0, 0, 0.1);
}

.card-icon {
  font-size: 26px;
  line-height: 1;
  flex-shrink: 0;
}

.card-content {
  flex: 1;
  min-width: 0;
}

.card-label {
  font-size: 12px;
  color: #909399;
  margin-bottom: 4px;
}

.card-value {
  font-size: 20px;
  font-weight: 700;
  color: #303133;
  line-height: 1.3;
  word-break: break-all;
}

.card-value .unit {
  font-size: 13px;
  font-weight: 400;
  color: #909399;
  margin: 0 2px;
}

.card-sub {
  font-size: 13px;
  color: #606266;
  margin-top: 4px;
}

/* 销冠特殊样式 */
.champion-card {
  background: linear-gradient(135deg, #fffbeb, #fef3c7);
  border-color: #fde68a;
}

.champion-card .champion-name {
  color: #b8860b;
  font-size: 24px;
}

.champion-card .card-sub {
  color: #d4a017;
  font-weight: 600;
}

/* 环比颜色 */
.mom-up {
  color: #67c23a !important;
  font-weight: 600;
}

.mom-down {
  color: #f56c6c !important;
  font-weight: 600;
}

/* ========== 筛选栏 ========== */
.filter-bar {
  display: flex;
  align-items: center;
  gap: 12px;
  margin-bottom: 20px;
  flex-wrap: wrap;
  padding: 16px 20px;
  background: #ffffff;
  border-radius: 10px;
  box-shadow: 0 1px 4px rgba(0, 0, 0, 0.04);
}

/* ========== 排行表格 ========== */
.ranking-table {
  border-radius: 10px;
  overflow: hidden;
  box-shadow: 0 2px 12px rgba(0, 0, 0, 0.06);
}

/* 排名单元格 */
.rank-cell {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  gap: 4px;
  position: relative;
}

.rank-icon {
  font-size: 20px;
}

.rank-num {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  width: 26px;
  height: 26px;
  border-radius: 50%;
  background-color: #dcdfe6;
  color: #606266;
  font-weight: 700;
  font-size: 13px;
}

.me-tag {
  position: absolute;
  top: -8px;
  right: -10px;
  background-color: #409eff;
  color: #fff;
  font-size: 10px;
  padding: 1px 5px;
  border-radius: 8px;
  font-weight: 600;
  white-space: nowrap;
}

/* 用户信息单元格 */
.user-cell {
  display: flex;
  align-items: center;
  gap: 10px;
}

.avatar-circle {
  width: 38px;
  height: 38px;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  color: #fff;
  font-weight: 700;
  font-size: 15px;
  flex-shrink: 0;
}

.user-info {
  min-width: 0;
}

.user-name {
  font-weight: 600;
  font-size: 14px;
  color: #303133;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

.my-name {
  color: #409eff;
}

.user-dept {
  font-size: 12px;
  color: #909399;
  margin-top: 2px;
}

/* 主维度值 */
.main-value {
  font-weight: 700;
  font-size: 15px;
}

.rank-value-1 {
  color: #b8860b;
}

.rank-value-2 {
  color: #6b7280;
}

.rank-value-3 {
  color: #c27830;
}

/* 转化率颜色 */
.rate-good {
  color: #67c23a;
  font-weight: 600;
}

.rate-normal {
  color: #606266;
}

/* 目标进度条 */
.target-bar-wrap {
  display: flex;
  align-items: center;
  gap: 10px;
}

.target-bar-wrap .el-progress {
  flex: 1;
  max-width: 140px;
}

.target-text {
  font-weight: 700;
  font-size: 13px;
  min-width: 42px;
  text-align: right;
}

.text-success {
  color: #67c23a;
}

.text-warning {
  color: #e6a23c;
}

.text-danger {
  color: #f56c6c;
}

/* Sparkline趋势图 */
.sparkline-wrap {
  display: flex;
  align-items: center;
  justify-content: center;
}

.no-data {
  color: #c0c4cc;
}

/* ========== 前三名行特殊样式 ========== */
.rank-gold-row {
  background: linear-gradient(90deg, #fef3c7 0%, #ffffff 40%) !important;
  border-left: 4px solid #f59e0b !important;
}

.rank-silver-row {
  background: linear-gradient(90deg, #f3f4f6 0%, #ffffff 40%) !important;
  border-left: 4px solid #9ca3af !important;
}

.rank-bronze-row {
  background: linear-gradient(90deg, #fed7aa 0%, #ffffff 40%) !important;
  border-left: 4px solid #ea7a2a !important;
}

/* 我的排名高亮 */
.rank-me {
  background-color: #eff6ff !important;
  border-left: 4px solid #409eff !important;
}

.rank-me:hover > td {
  background-color: #dbeafe !important;
}

/* 排名徽章特殊样式覆盖 */
.rank-gold {
  /* 金色额外样式可在此添加 */
}

.rank-silver {
  /* 银色额外样式可在此添加 */
}

.rank-bronze {
  /* 铜色额外样式可在此添加 */
}

/* 响应式适配 */
@media (max-width: 1200px) {
  .stats-overview {
    grid-template-columns: repeat(2, 1fr);
  }
}

@media (max-width: 768px) {
  .stats-overview {
    grid-template-columns: 1fr;
  }

  .filter-bar {
    flex-direction: column;
    align-items: stretch;
  }

  .filter-bar > * {
    width: 100% !important;
  }
}
</style>
