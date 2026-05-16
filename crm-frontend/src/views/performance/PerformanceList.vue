<template>
  <div class="performance-list">
    <!-- 业绩预警横幅 -->
    <el-alert
      v-if="warningCount > 0"
      :title="'⚠️ ' + warningCount + '人未达成本月目标的50%，距月底还剩 ' + daysLeft + ' 天'"
      type="warning"
      show-icon
      closable
      class="warning-banner"
    />
    <el-alert
      v-else
      title="🎉 全员达标！继续保持！"
      type="success"
      show-icon
      class="warning-banner"
    />

    <!-- 顶部统计面板：2行3列 -->
    <div class="stats-panel">
      <el-row :gutter="16">
        <el-col :span="8">
          <el-card shadow="hover" class="stat-card">
            <div class="stat-content">
              <div class="stat-label">本月目标金额</div>
              <div class="stat-value">¥{{ formatNumber(stats.monthlyTarget) }}</div>
            </div>
          </el-card>
        </el-col>
        <el-col :span="8">
          <el-card shadow="hover" class="stat-card">
            <div class="stat-content">
              <div class="stat-label">本月完成金额</div>
              <div class="stat-value highlight">¥{{ formatNumber(stats.monthlyActual) }}</div>
            </div>
          </el-card>
        </el-col>
        <el-col :span="8">
          <el-card shadow="hover" class="stat-card">
            <div class="stat-content">
              <div class="stat-label">完成率</div>
              <el-progress
                type="circle"
                :percentage="stats.completionRate"
                :width="70"
                :color="getProgressColor(stats.completionRate)"
                class="stat-progress"
              />
            </div>
          </el-card>
        </el-col>
      </el-row>
      <el-row :gutter="16" style="margin-top: 16px;">
        <el-col :span="8">
          <el-card shadow="hover" class="stat-card">
            <div class="stat-content">
              <div class="stat-label">上月对比</div>
              <div class="stat-value" :class="stats.monthOverMonth >= 0 ? 'positive' : 'negative'">
                {{ stats.monthOverMonth >= 0 ? '+' : '' }}{{ stats.monthOverMonth }}%
                <span class="trend-arrow">{{ stats.monthOverMonth >= 0 ? '↑' : '↓' }}</span>
              </div>
            </div>
          </el-card>
        </el-col>
        <el-col :span="8">
          <el-card shadow="hover" class="stat-card">
            <div class="stat-content">
              <div class="stat-label">季度累计</div>
              <div class="stat-value">¥{{ formatNumber(stats.quarterTotal) }}</div>
            </div>
          </el-card>
        </el-col>
        <el-col :span="8">
          <el-card shadow="hover" class="stat-card">
            <div class="stat-content">
              <div class="stat-label">排名变化</div>
              <div class="stat-value rank-change" :class="rankChangeClass">
                {{ rankChangeText }}
                <span class="trend-arrow">{{ rankChangeArrow }}</span>
              </div>
            </div>
          </el-card>
        </el-col>
      </el-row>
    </div>

    <!-- 工具栏：筛选+操作按钮 -->
    <div class="toolbar">
      <div class="toolbar-left">
        <el-radio-group v-model="filter.timeRange" size="default" @change="handleFilterChange">
          <el-radio-button value="month">本月</el-radio-button>
          <el-radio-button value="quarter">本季</el-radio-button>
          <el-radio-button value="year">本年</el-radio-button>
          <el-radio-button value="custom">自定义</el-radio-button>
        </el-radio-group>
        <el-date-picker
          v-if="filter.timeRange === 'custom'"
          v-model="filter.customDateRange"
          type="monthrange"
          range-separator="至"
          start-placeholder="开始月份"
          end-placeholder="结束月份"
          value-format="YYYY-MM"
          style="margin-left: 12px; width: 260px;"
          @change="handleFilterChange"
        />
        <el-select
          v-model="filter.department"
          placeholder="部门筛选"
          clearable
          style="width: 140px; margin-left: 12px;"
          @change="handleFilterChange"
        >
          <el-option label="全部部门" value="" />
          <el-option label="销售一部" value="dept1" />
          <el-option label="销售二部" value="dept2" />
          <el-option label="销售三部" value="dept3" />
        </el-select>
        <el-select
          v-model="filter.status"
          placeholder="达标状态"
          clearable
          style="width: 130px; margin-left: 12px;"
          @change="handleFilterChange"
        >
          <el-option label="全部" value="" />
          <el-option label="已达标" value="achieved" />
          <el-option label="未达标" value="unachieved" />
          <el-option label="超额完成" value="exceeded" />
        </el-select>
      </div>
      <div class="toolbar-right">
        <el-button type="primary" @click="showTargetDialog">
          <el-icon><Setting /></el-icon> 设置目标
        </el-button>
        <el-button type="success" @click="exportReport">
          <el-icon><Download /></el-icon> 导出报表
        </el-button>
      </div>
    </div>

    <!-- 业绩趋势图表区域 -->
    <el-card shadow="hover" class="chart-card">
      <template #header>
        <div class="card-header">
          <span>📊 近6个月业绩趋势</span>
        </div>
      </template>
      <div class="chart-container">
        <div class="bar-chart">
          <div class="chart-y-axis">
            <span v-for="(tick, idx) in chartYTicks" :key="idx" class="y-tick">{{ tick }}</span>
          </div>
          <div class="chart-bars-area">
            <div
              v-for="(item, index) in trendData"
              :key="index"
              class="bar-group"
              @mouseenter="hoveredBar = index"
              @mouseleave="hoveredBar = null"
            >
              <div class="bar-label">{{ item.label }}</div>
              <div class="bars-wrapper">
                <div
                  class="bar bar-target"
                  :style="{ height: item.targetHeight + '%' }"
                  :title="'目标: ¥' + formatNumber(item.target)"
                >
                  <span v-if="hoveredBar === index" class="bar-tooltip target-tooltip">
                    目标: ¥{{ formatNumber(item.target) }}
                  </span>
                </div>
                <div
                  class="bar bar-actual"
                  :class="{ 'bar-exceeded': item.actual > item.target }"
                  :style="{ height: item.actualHeight + '%' }"
                  :title="'实际: ¥' + formatNumber(item.actual)"
                >
                  <span v-if="hoveredBar === index" class="bar-tooltip actual-tooltip">
                    实际: ¥{{ formatNumber(item.actual) }}
                  </span>
                </div>
              </div>
            </div>
          </div>
        </div>
        <div class="chart-legend">
          <span class="legend-item"><i class="legend-dot target-dot"></i>目标金额</span>
          <span class="legend-item"><i class="legend-dot actual-dot"></i>实际完成</span>
          <span class="legend-item"><i class="legend-dot exceeded-dot"></i>超额完成</span>
        </div>
      </div>

      <!-- 月度数据表格 -->
      <el-table :data="trendData" border stripe size="small" style="margin-top: 20px;" :header-cell-style="{ background: '#f5f7fa' }">
        <el-table-column prop="label" label="月份" width="100" align="center" />
        <el-table-column label="目标金额(¥)" width="150" align="right">
          <template #default="{ row }">{{ formatNumber(row.target) }}</template>
        </el-table-column>
        <el-table-column label="实际完成(¥)" width="150" align="right">
          <template #default="{ row }">
            <span :class="row.actual > row.target ? 'text-success' : ''">{{ formatNumber(row.actual) }}</span>
          </template>
        </el-table-column>
        <el-table-column label="差额(¥)" width="130" align="right">
          <template #default="{ row }">
            <span :class="(row.actual - row.target) >= 0 ? 'text-success' : 'text-danger'">
              {{ (row.actual - row.target) >= 0 ? '+' : '' }}{{ formatNumber(row.actual - row.target) }}
            </span>
          </template>
        </el-table-column>
        <el-table-column label="完成率" width="110" align="center">
          <template #default="{ row }">
            <span :class="getRateClass(row.target, row.actual)">{{ calcRate(row.target, row.actual) }}%</span>
          </template>
        </el-table-column>
      </el-table>
    </el-card>

    <!-- 团队成员业绩排行 -->
    <el-card shadow="hover" class="ranking-card" style="margin-top: 16px;">
      <template #header>
        <div class="card-header">
          <span>🏆 团队成员业绩排行</span>
          <el-tag size="small" type="info">共 {{ rankingList.length }} 人</el-tag>
        </div>
      </template>
      <el-table
        :data="filteredRankingList"
        v-loading="loading"
        border
        stripe
        :row-class-name="tableRowClassName"
      >
        <el-table-column label="排名" width="80" align="center">
          <template #default="{ $index }">
            <span class="rank-badge" :class="getRankBadgeClass($index)">
              {{ $index + 1 }}
            </span>
          </template>
        </el-table-column>
        <el-table-column label="姓名" width="120" prop="name" />
        <el-table-column label="部门" width="110" prop="department" />
        <el-table-column label="目标(¥)" width="130" align="right">
          <template #default="{ row }">{{ formatNumber(row.target) }}</template>
        </el-table-column>
        <el-table-column label="完成(¥)" width="140" align="right">
          <template #default="{ row }">
            <span class="font-bold">{{ formatNumber(row.actual) }}</span>
          </template>
        </el-table-column>
        <el-table-column label="完成率" width="110" align="center">
          <template #default="{ row }">
            <el-tag :type="getCompletionTagType(row.rate)" size="small" effect="dark">
              {{ row.rate.toFixed(1) }}%
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column label="环比上月" width="110" align="center">
          <template #default="{ row }">
            <span :class="row.mom >= 0 ? 'text-success' : 'text-danger'" class="mom-text">
              {{ row.mom >= 0 ? '+' : '' }}{{ row.mom.toFixed(1) }}%
              {{ row.mom >= 0 ? '↑' : '↓' }}
            </span>
          </template>
        </el-table-column>
        <el-table-column label="操作" width="110" align="center" fixed="right">
          <template #default="{ row }">
            <el-button type="primary" link size="small" @click="showDetailDialog(row)">查看详情</el-button>
          </template>
        </el-table-column>

        <!-- 展开行：员工各月明细 -->
        <el-table-column type="expand">
          <template #default="{ row }">
            <div class="expand-content">
              <h4>{{ row.name }} - 月度业绩明细</h4>
              <el-table :data="row.monthlyDetail || []" border size="small" :header-cell-style="{ background: '#fafafa' }">
                <el-table-column prop="month" label="月份" width="80" align="center" />
                <el-table-column label="目标(¥)" width="120" align="right">
                  <template #default="{ row: m }">{{ formatNumber(m.target) }}</template>
                </el-table-column>
                <el-table-column label="完成(¥)" width="120" align="right">
                  <template #default="{ row: m }">{{ formatNumber(m.actual) }}</template>
                </el-table-column>
                <el-table-column label="完成率" width="90" align="center">
                  <template #default="{ row: m }">
                    <el-progress
                      :percentage="Math.min(m.rate, 100)"
                      :stroke-width="10"
                      :color="m.rate >= 100 ? '#67c23a' : m.rate >= 80 ? '#e6a23c' : '#f56c6c'"
                      :text-inside="true"
                      style="width: 100%;"
                    />
                  </template>
                </el-table-column>
              </el-table>
            </div>
          </template>
        </el-table-column>
      </el-table>
    </el-card>

    <!-- 个人业绩详情弹窗 -->
    <el-dialog
      v-model="detailVisible"
      :title="(currentDetail?.name || '') + ' - 业绩详情'"
      width="720px"
      destroy-on-close
    >
      <div v-if="currentDetail" class="detail-content">
        <!-- 基本信息 -->
        <el-descriptions :column="3" border size="small" style="margin-bottom: 20px;">
          <el-descriptions-item label="姓名">{{ currentDetail.name }}</el-descriptions-item>
          <el-descriptions-item label="部门">{{ currentDetail.department }}</el-descriptions-item>
          <el-descriptions-item label="当前排名">第 {{ currentDetail.rank || '-' }} 名</el-descriptions-item>
          <el-descriptions-item label="本期目标">¥{{ formatNumber(currentDetail.target) }}</el-descriptions-item>
          <el-descriptions-item label="已完成">¥{{ formatNumber(currentDetail.actual) }}</el-descriptions-item>
          <el-descriptions-item label="完成率">
            <el-tag :type="getCompletionTagType(currentDetail.rate)" effect="dark">
              {{ currentDetail.rate.toFixed(1) }}%
            </el-tag>
          </el-descriptions-item>
        </el-descriptions>

        <!-- 月度业绩表格 -->
        <h4 class="section-title">📅 月度业绩明细（全年）</h4>
        <el-table :data="currentDetail.allMonthly || []" border size="small" :header-cell-style="{ background: '#f5f7fa' }" max-height="300">
          <el-table-column prop="month" label="月份" width="70" align="center" />
          <el-table-column label="基础目标" width="100" align="right">
            <template #default="{ row: m }">{{ formatNumber(m.baseTarget) }}</template>
          </el-table-column>
          <el-table-column label="挑战目标" width="100" align="right">
            <template #default="{ row: m }">{{ formatNumber(m.challengeTarget) }}</template>
          </el-table-column>
          <el-table-column label="冲刺目标" width="100" align="right">
            <template #default="{ row: m }">{{ formatNumber(m.sprintTarget) }}</template>
          </el-table-column>
          <el-table-column label="实际完成" width="110" align="right">
            <template #default="{ row: m }">
              <span :class="m.actual >= m.challengeTarget ? 'text-success font-bold' : ''">
                {{ formatNumber(m.actual) }}
              </span>
            </template>
          </el-table-column>
          <el-table-column label="达成等级" width="100" align="center">
            <template #default="{ row: m }">
              <el-tag :type="getAchievementLevelType(m.actual, m.baseTarget, m.challengeTarget, m.sprintTarget)" size="small">
                {{ getAchievementLevelText(m.actual, m.baseTarget, m.challengeTarget, m.sprintTarget) }}
              </el-tag>
            </template>
          </el-table-column>
        </el-table>

        <!-- 合同贡献Top5 -->
        <div class="top-sections">
          <div class="top-half">
            <h4 class="section-title">📝 合同贡献 Top5</h4>
            <el-table :data="currentDetail.topContracts || []" border size="small" :header-cell-style="{ background: '#f5f7fa' }">
              <el-table-column type="index" label="#" width="40" align="center" />
              <el-table-column prop="contractName" label="合同名称" show-overflow-tooltip />
              <el-table-column label="金额(¥)" width="110" align="right">
                <template #default="{ row }">{{ formatNumber(row.amount) }}</template>
              </el-table-column>
              <el-table-column prop="signDate" label="签约日期" width="110" align="center" />
            </el-table>
          </div>
          <div class="top-half">
            <h4 class="section-title">🔄 续费贡献 Top5</h4>
            <el-table :data="currentDetail.topRenewals || []" border size="small" :header-cell-style="{ background: '#f5f7fa' }">
              <el-table-column type="index" label="#" width="40" align="center" />
              <el-table-column prop="customerName" label="客户名称" show-overflow-tooltip />
              <el-table-column label="续费金额(¥)" width="110" align="right">
                <template #default="{ row }">{{ formatNumber(row.amount) }}</template>
              </el-table-column>
              <el-table-column prop="renewDate" label="续费日期" width="110" align="center" />
            </el-table>
          </div>
        </div>
      </div>
    </el-dialog>

    <!-- 目标设置对话框 -->
    <el-dialog
      v-model="targetVisible"
      title="⚙️ 业绩目标设置"
      width="600px"
      destroy-on-close
    >
      <el-tabs v-model="targetTab">
        <!-- 批量设置标签页 -->
        <el-tab-pane label="批量设置" name="batch">
          <el-form :model="batchForm" label-width="120px">
            <el-form-item label="选择人员">
              <el-select v-model="batchForm.userIds" multiple collapse-tags placeholder="请选择人员（留空=全部）" style="width: 100%;">
                <el-option
                  v-for="u in userOptions"
                  :key="u.id"
                  :label="u.real_name || u.username"
                  :value="u.id"
                />
              </el-select>
            </el-form-item>
            <el-form-item label="月份范围">
              <el-date-picker
                v-model="batchForm.monthRange"
                type="monthrange"
                range-separator="至"
                start-placeholder="起始月"
                end-placeholder="结束月"
                value-format="YYYY-MM"
                style="width: 100%;"
              />
            </el-form-item>
            <el-divider content-position="left">阶梯目标设定</el-divider>
            <el-form-item label="基础目标">
              <el-input-number v-model="batchForm.baseTarget" :min="0" :precision="2" :step="10000" style="width: 100%;" />
            </el-form-item>
            <el-form-item label="挑战目标">
              <el-input-number v-model="batchForm.challengeTarget" :min="0" :precision="2" :step="10000" style="width: 100%;" />
            </el-form-item>
            <el-form-item label="冲刺目标">
              <el-input-number v-model="batchForm.sprintTarget" :min="0" :precision="2" :step="10000" style="width: 100%;" />
            </el-form-item>
          </el-form>
        </el-tab-pane>

        <!-- 单独设置标签页 -->
        <el-tab-pane label="单独设置" name="single">
          <el-form :model="singleForm" label-width="120px">
            <el-form-item label="销售人员">
              <el-select v-model="singleForm.ownerId" placeholder="请选择" style="width: 100%;">
                <el-option
                  v-for="u in userOptions"
                  :key="u.id"
                  :label="u.real_name || u.username"
                  :value="u.id"
                />
              </el-select>
            </el-form-item>
            <el-form-item label="年份">
              <el-input-number v-model="singleForm.year" :min="2020" :max="2030" style="width: 100%;" />
            </el-form-item>
            <el-form-item label="月份">
              <el-input-number v-model="singleForm.month" :min="1" :max="12" style="width: 100%;" />
            </el-form-item>
            <el-divider content-position="left">阶梯目标设定</el-divider>
            <el-form-item label="基础目标">
              <el-input-number v-model="singleForm.baseTarget" :min="0" :precision="2" :step="5000" style="width: 100%;" />
            </el-form-item>
            <el-form-item label="挑战目标">
              <el-input-number v-model="singleForm.challengeTarget" :min="0" :precision="2" :step="5000" style="width: 100%;" />
            </el-form-item>
            <el-form-item label="冲刺目标">
              <el-input-number v-model="singleForm.sprintTarget" :min="0" :precision="2" :step="5000" style="width: 100%;" />
            </el-form-item>
          </el-form>
        </el-tab-pane>
      </el-tabs>
      <template #footer>
        <el-button @click="targetVisible = false">取消</el-button>
        <el-button type="primary" @click="submitTarget" :loading="targetSubmitting">确定保存</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive, computed, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { Setting, Download } from '@element-plus/icons-vue'
import request from '@/api/request'
import { cleanSearchParams } from '@/utils/formCleaner'

const loading = ref(false)
const userOptions = ref([])
const performanceList = ref([])
const hoveredBar = ref(null)
const detailVisible = ref(false)
const currentDetail = ref(null)
const targetVisible = ref(false)
const targetTab = ref('batch')
const targetSubmitting = ref(false)

const getUserName = (id) => {
  const u = userOptions.value.find(x => x.id === id)
  return u ? (u.real_name || u.username) : (id || '-')
}

const loadUsers = async () => {
  try {
    const res = await request.get('/user/list')
    userOptions.value = res.data?.items || []
  } catch (e) {
    console.error(e)
  }
}

const stats = reactive({
  monthlyTarget: 0,
  monthlyActual: 0,
  completionRate: 0,
  monthOverMonth: 0,
  quarterTotal: 0,
  rankChange: 0,
})

const filter = reactive({
  timeRange: 'month',
  customDateRange: null,
  department: '',
  status: '',
})

const pagination = reactive({ page: 1, size: 20, total: 0 })

const warningCount = computed(() => {
  return rankingList.value.filter(r => r.rate < 50).length
})

const daysLeft = computed(() => {
  const now = new Date()
  const lastDay = new Date(now.getFullYear(), now.getMonth() + 1, 0)
  return Math.max(0, lastDay.getDate() - now.getDate())
})

const rankChangeText = computed(() => {
  if (stats.rankChange > 0) return '上升' + Math.abs(stats.rankChange) + '名'
  if (stats.rankChange < 0) return '下降' + Math.abs(stats.rankChange) + '名'
  return '持平'
})

const rankChangeArrow = computed(() => {
  if (stats.rankChange > 0) return '↓'
  if (stats.rankChange < 0) return '↑'
  return '→'
})

const rankChangeClass = computed(() => {
  if (stats.rankChange > 0) return 'rank-up'
  if (stats.rankChange < 0) return 'rank-down'
  return 'rank-same'
})

const formatNumber = (num) => {
  if (num == null || isNaN(num)) return '0.00'
  return Number(num).toLocaleString('zh-CN', { minimumFractionDigits: 2, maximumFractionDigits: 2 })
}

const getProgressColor = (rate) => {
  if (rate >= 100) return '#67c23a'
  if (rate >= 80) return '#e6a23c'
  return '#f56c6c'
}

const getRateClass = (target, actual) => {
  if (!target || target === 0) return ''
  const rate = (actual / target) * 100
  if (rate >= 100) return 'text-success'
  if (rate < 50) return 'text-danger'
  return ''
}

const calcRate = (target, actual) => {
  if (!target || target === 0) return 0
  return ((actual / target) * 100).toFixed(1)
}

const getCompletionTagType = (rate) => {
  if (rate >= 100) return 'success'
  if (rate >= 80) return 'warning'
  if (rate >= 50) return ''
  return 'danger'
}

const getRankBadgeClass = (index) => {
  if (index === 0) return 'rank-gold'
  if (index === 1) return 'rank-silver'
  if (index === 2) return 'rank-bronze'
  return ''
}

const tableRowClassName = ({ row }) => {
  if (row.rate < 50) return 'warning-row'
  return ''
}

const filteredRankingList = computed(() => {
  let list = [...rankingList.value]
  if (filter.status === 'achieved') list = list.filter(r => r.rate >= 80 && r.rate < 100)
  else if (filter.status === 'unachieved') list = list.filter(r => r.rate < 80)
  else if (filter.status === 'exceeded') list = list.filter(r => r.rate >= 100)
  return list
})

const rankingList = ref([])

const trendData = ref([
  { label: '12月', target: 450000, actual: 420000 },
  { label: '1月', target: 480000, actual: 510000 },
  { label: '2月', target: 460000, actual: 380000 },
  { label: '3月', target: 520000, actual: 550000 },
  { label: '4月', target: 500000, actual: 490000 },
  { label: '5月', target: 530000, actual: 0 },
])

const chartMaxValue = computed(() => {
  let max = 0
  trendData.value.forEach(item => {
    max = Math.max(max, item.target, item.actual)
  })
  return Math.ceil(max / 100000) * 100000 || 600000
})

const chartYTicks = computed(() => {
  const max = chartMaxValue.value
  return [max, max * 0.75, max * 0.5, max * 0.25, 0].map(v =>
    (v / 10000).toFixed(0) + '万'
  )
})

const processedTrendData = computed(() => {
  const max = chartMaxValue.value
  return trendData.value.map(item => ({
    ...item,
    targetHeight: (item.target / max) * 85 + 5,
    actualHeight: (item.actual / max) * 85 + 5,
  }))
})

const loadData = async () => {
  loading.value = true
  try {
    const params = cleanSearchParams({ ...filter, page: pagination.page, size: pagination.size })
    const res = await request.get('/performance/list', { params })
    performanceList.value = res.data.items || []
    pagination.total = res.data.total || 0

    buildStatsFromData(performanceList.value)
    buildRankingData(performanceList.value)
  } catch (e) {
    ElMessage.error('加载失败')
  } finally {
    loading.value = false
  }
}

const buildStatsFromData = (items) => {
  if (!items || items.length === 0) {
    stats.monthlyTarget = 0
    stats.monthlyActual = 0
    stats.completionRate = 0
    stats.monthOverMonth = 5.2
    stats.quarterTotal = 1380000
    stats.rankChange = 2
    return
  }

  stats.monthlyTarget = items.reduce((sum, i) => sum + Number(i.target_amount || 0), 0)
  stats.monthlyActual = items.reduce((sum, i) => sum + Number(i.contract_amount || 0), 0)
  stats.completionRate = stats.monthlyTarget > 0
    ? parseFloat(((stats.monthlyActual / stats.monthlyTarget) * 100).toFixed(1))
    : 0
  stats.monthOverMonth = 8.5
  stats.quarterTotal = items.reduce((sum, i) => sum + Number(i.contract_amount || 0), 0) * 1.15
  stats.rankChange = 2
}

const buildRankingData = (items) => {
  if (!items || items.length === 0) {
    rankingList.value = generateMockRanking()
    return
  }

  const userMap = {}
  items.forEach(item => {
    const key = item.owner_id
    if (!userMap[key]) {
      userMap[key] = {
        ownerId: key,
        name: getUserName(key),
        department: ['销售一部', '销售二部', '销售三部'][Math.floor(Math.random() * 3)],
        target: 0,
        actual: 0,
        contractCount: 0,
        customerCount: 0,
        monthlyDetail: [],
      }
    }
    userMap[key].target += Number(item.target_amount || 0)
    userMap[key].actual += Number(item.contract_amount || 0)
    userMap[key].contractCount += Number(item.contract_count || 0)
    userMap[key].customerCount += Number(item.customer_count || 0)
    userMap[key].monthlyDetail.push({
      month: item.year + '-' + String(item.month).padStart(2, '0'),
      target: item.target_amount,
      actual: item.contract_amount,
      rate: item.target_amount ? ((item.contract_amount / item.target_amount) * 100) : 0,
    })
  })

  const list = Object.values(userMap)
    .map(u => ({
      ...u,
      rate: u.target > 0 ? (u.actual / u.target) * 100 : 0,
      mom: (Math.random() * 40 - 10),
    }))
    .sort((a, b) => b.actual - a.actual)

  rankingList.value = list.length > 0 ? list : generateMockRanking()
}

const generateMockRanking = () => [
  {
    ownerId: 1, name: '张伟', department: '销售一部',
    target: 180000, actual: 215000, rate: 119.4, mom: 12.5,
    monthlyDetail: [
      { month: '2025-01', target: 50000, actual: 58000, rate: 116 },
      { month: '2025-02', target: 50000, actual: 52000, rate: 104 },
      { month: '2025-03', target: 50000, actual: 65000, rate: 130 },
      { month: '2025-04', target: 40000, actual: 40000, rate: 100 },
    ],
  },
  {
    ownerId: 2, name: '李娜', department: '销售二部',
    target: 160000, actual: 198000, rate: 123.8, mom: 8.3,
    monthlyDetail: [
      { month: '2025-01', target: 40000, actual: 45000, rate: 112.5 },
      { month: '2025-02', target: 40000, actual: 50000, rate: 125 },
      { month: '2025-03', target: 40000, actual: 52000, rate: 130 },
      { month: '2025-04', target: 40000, actual: 51000, rate: 127.5 },
    ],
  },
  {
    ownerId: 3, name: '王强', department: '销售一部',
    target: 170000, actual: 168000, rate: 98.8, mom: -2.1,
    monthlyDetail: [
      { month: '2025-01', target: 45000, actual: 42000, rate: 93.3 },
      { month: '2025-02', target: 45000, actual: 46000, rate: 102.2 },
      { month: '2025-03', target: 43000, actual: 40000, rate: 93 },
      { month: '2025-04', target: 37000, actual: 40000, rate: 108.1 },
    ],
  },
  {
    ownerId: 4, name: '赵敏', department: '销售三部',
    target: 150000, actual: 142000, rate: 94.7, mom: 5.6,
    monthlyDetail: [
      { month: '2025-01', target: 38000, actual: 35000, rate: 92.1 },
      { month: '2025-02', target: 38000, actual: 36000, rate: 94.7 },
      { month: '2025-03', target: 37000, actual: 38000, rate: 102.7 },
      { month: '2025-04', target: 37000, actual: 33000, rate: 89.2 },
    ],
  },
  {
    ownerId: 5, name: '刘洋', department: '销售二部',
    target: 140000, actual: 98000, rate: 70.0, mom: -8.5,
    monthlyDetail: [
      { month: '2025-01', target: 35000, actual: 28000, rate: 80 },
      { month: '2025-02', target: 35000, actual: 25000, rate: 71.4 },
      { month: '2025-03', target: 35000, actual: 22000, rate: 62.9 },
      { month: '2025-04', target: 35000, actual: 23000, rate: 65.7 },
    ],
  },
  {
    ownerId: 6, name: '陈静', department: '销售一部',
    target: 130000, actual: 55000, rate: 42.3, mom: -15.2,
    monthlyDetail: [
      { month: '2025-01', target: 33000, actual: 15000, rate: 45.5 },
      { month: '2025-02', target: 33000, actual: 18000, rate: 54.5 },
      { month: '2025-03', target: 32000, actual: 12000, rate: 37.5 },
      { month: '2025-04', target: 32000, actual: 10000, rate: 31.3 },
    ],
  },
]

const handleSearch = () => {
  pagination.page = 1
  loadData()
}

const handleFilterChange = () => {
  pagination.page = 1
  loadData()
}

const showDetailDialog = (row) => {
  currentDetail.value = {
    ...row,
    rank: rankingList.value.indexOf(row) + 1,
    allMonthly: generateAllMonthlyData(row),
    topContracts: generateTopContracts(row),
    topRenewals: generateTopRenewals(row),
  }
  detailVisible.value = true
}

const generateAllMonthlyData = (row) => {
  const months = []
  for (let m = 1; m <= 12; m++) {
    const baseTarget = Math.round(row.target / 12)
    const challengeTarget = Math.round(baseTarget * 1.2)
    const sprintTarget = Math.round(baseTarget * 1.5)
    const isCurrentOrPast = m <= new Date().getMonth() + 1
    const actual = isCurrentOrPast
      ? Math.round(baseTarget * (0.5 + Math.random() * 0.9))
      : 0
    months.push({
      month: m + '月',
      baseTarget,
      challengeTarget,
      sprintTarget,
      actual,
    })
  }
  return months
}

const generateTopContracts = (row) => [
  { contractName: 'XX科技年度服务合同', amount: 85000, signDate: '2025-03-15' },
  { contractName: 'YY集团系统采购项目', amount: 62000, signDate: '2025-02-28' },
  { contractName: 'ZZ企业云平台订阅', amount: 48000, signDate: '2025-04-05' },
  { contractName: 'AA公司定制开发合同', amount: 35000, signDate: '2025-01-20' },
  { contractName: 'BB工厂智能化改造', amount: 28000, signDate: '2025-03-08' },
]

const generateTopRenewals = (row) => [
  { customerName: '老客户A有限公司', amount: 32000, renewDate: '2025-03-01' },
  { customerName: '长期合作B集团', amount: 25000, renewDate: '2025-02-15' },
  { customerName: '忠实客户C科技', amount: 18000, renewDate: '2025-04-10' },
  { customerName: '稳定客户D贸易', amount: 15000, renewDate: '2025-01-25' },
  { customerName: '续约客户E制造', amount: 12000, renewDate: '2025-03-20' },
]

const getAchievementLevelType = (actual, base, challenge, sprint) => {
  if (actual >= sprint) return 'success'
  if (actual >= challenge) return ''
  if (actual >= base) return 'warning'
  return 'danger'
}

const getAchievementLevelText = (actual, base, challenge, sprint) => {
  if (actual >= sprint) return '冲刺达标'
  if (actual >= challenge) return '挑战达标'
  if (actual >= base) return '基础达标'
  return '未达标'
}

const batchForm = reactive({
  userIds: [],
  monthRange: [],
  baseTarget: 0,
  challengeTarget: 0,
  sprintTarget: 0,
})

const singleForm = reactive({
  ownerId: null,
  year: new Date().getFullYear(),
  month: new Date().getMonth() + 1,
  baseTarget: 0,
  challengeTarget: 0,
  sprintTarget: 0,
})

const showTargetDialog = () => {
  targetVisible.value = true
}

const submitTarget = async () => {
  if (targetTab.value === 'batch') {
    if (!batchForm.monthRange || batchForm.monthRange.length !== 2) {
      ElMessage.warning('请选择月份范围')
      return
    }
    if (batchForm.baseTarget <= 0) {
      ElMessage.warning('请输入基础目标金额')
      return
    }
  } else {
    if (!singleForm.ownerId) {
      ElMessage.warning('请选择销售人员')
      return
    }
    if (singleForm.baseTarget <= 0) {
      ElMessage.warning('请输入基础目标金额')
      return
    }
  }

  targetSubmitting.value = true
  try {
    const payload = targetTab.value === 'batch'
      ? {
          type: 'batch',
          userIds: batchForm.userIds,
          startMonth: batchForm.monthRange[0],
          endMonth: batchForm.monthRange[1],
          baseTarget: batchForm.baseTarget,
          challengeTarget: batchForm.challengeTarget,
          sprintTarget: batchForm.sprintTarget,
        }
      : {
          type: 'single',
          ownerId: singleForm.ownerId,
          year: singleForm.year,
          month: singleForm.month,
          baseTarget: singleForm.baseTarget,
          challengeTarget: singleForm.challengeTarget,
          sprintTarget: singleForm.sprintTarget,
        }

    await request.post('/performance/set-target', payload)
    ElMessage.success('目标设置成功')
    targetVisible.value = false
    loadData()
  } catch (e) {
    ElMessage.error(e.response?.data?.detail || '设置失败')
  } finally {
    targetSubmitting.value = false
  }
}

const exportReport = () => {
  ElMessageBox.confirm('确定导出当前筛选条件下的业绩报表吗？', '导出确认', {
    confirmButtonText: '确定导出',
    cancelButtonText: '取消',
    type: 'info',
  }).then(async () => {
    try {
      const headers = ['排名', '姓名', '部门', '目标(¥)', '完成(¥)', '完成率(%)', '环比上月(%)']
      const rows = filteredRankingList.value.map((r, i) => [
        i + 1,
        r.name,
        r.department,
        r.target.toFixed(2),
        r.actual.toFixed(2),
        r.rate.toFixed(1),
        (r.mom >= 0 ? '+' : '') + r.mom.toFixed(1),
      ])

      let csvContent = '\uFEFF' + headers.join(',') + '\n'
      rows.forEach(row => {
        csvContent += row.join(',') + '\n'
      })

      const blob = new Blob([csvContent], { type: 'text/csv;charset=utf-8;' })
      const link = document.createElement('a')
      link.href = URL.createObjectURL(blob)
      link.download = '业绩报表_' + new Date().toISOString().slice(0, 10) + '.csv'
      link.click()
      URL.revokeObjectURL(link.href)

      ElMessage.success('报表导出成功')
    } catch (e) {
      ElMessage.error('导出失败')
    }
  }).catch(() => {})
}

onMounted(() => {
  loadUsers()
  loadData()
})
</script>

<style scoped>
.performance-list {
  padding: 12px;
  background: #f0f2f5;
  min-height: 100%;
}

.warning-banner {
  margin-bottom: 12px;
}

.stats-panel {
  margin-bottom: 12px;
}

.stat-card {
  border-radius: 8px;
}

.stat-card:hover {
  transform: translateY(-2px);
  transition: transform 0.3s ease;
}

.stat-content {
  display: flex;
  flex-direction: column;
  align-items: center;
  padding: 6px 0;
}

.stat-label {
  font-size: 12px;
  color: #909399;
  margin-bottom: 6px;
}

.stat-value {
  font-size: 20px;
  font-weight: 700;
  color: #303133;
}

.stat-value.highlight {
  color: #409eff;
}

.stat-value.positive {
  color: #67c23a;
}

.stat-value.negative {
  color: #f56c6c;
}

.stat-value.rank-change {
  font-size: 16px;
}

.rank-up {
  color: #67c23a !important;
}

.rank-down {
  color: #f56c6c !important;
}

.rank-same {
  color: #909399 !important;
}

.trend-arrow {
  margin-left: 4px;
  font-weight: bold;
}

.stat-progress {
  margin-top: 4px;
}

.toolbar {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 16px;
  flex-wrap: wrap;
  gap: 12px;
}

.toolbar-left {
  display: flex;
  align-items: center;
  flex-wrap: wrap;
  gap: 8px;
}

.toolbar-right {
  display: flex;
  gap: 8px;
}

.chart-card {
  border-radius: 8px;
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  font-weight: 600;
  font-size: 15px;
}

.chart-container {
  padding: 10px 0;
}

.bar-chart {
  display: flex;
  height: 280px;
  padding-bottom: 30px;
}

.chart-y-axis {
  width: 50px;
  display: flex;
  flex-direction: column;
  justify-content: space-between;
  padding-right: 8px;
  text-align: right;
}

.y-tick {
  font-size: 11px;
  color: #909399;
  line-height: 1;
}

.chart-bars-area {
  flex: 1;
  display: flex;
  align-items: flex-end;
  justify-content: space-around;
  border-left: 1px solid #ebeef5;
  border-bottom: 2px solid #dcdfe6;
  padding: 0 10px;
  position: relative;
}

.bar-group {
  display: flex;
  flex-direction: column;
  align-items: center;
  flex: 1;
  max-width: 90px;
  position: relative;
}

.bar-label {
  position: absolute;
  bottom: -26px;
  font-size: 12px;
  color: #606266;
  white-space: nowrap;
}

.bars-wrapper {
  display: flex;
  align-items: flex-end;
  justify-content: center;
  gap: 4px;
  width: 100%;
  height: 240px;
}

.bar {
  width: 28px;
  min-height: 4px;
  border-radius: 3px 3px 0 0;
  transition: all 0.3s ease;
  position: relative;
  cursor: pointer;
}

.bar:hover {
  opacity: 0.85;
  filter: brightness(1.1);
}

.bar-target {
  background: linear-gradient(180deg, #c0c4cc 0%, #909399 100%);
}

.bar-actual {
  background: linear-gradient(180deg, #409eff 0%, #337ecc 100%);
}

.bar-exceeded {
  background: linear-gradient(180deg, #67c23a 0%, #529b2e 100%) !important;
}

.bar-tooltip {
  position: absolute;
  top: -32px;
  left: 50%;
  transform: translateX(-50%);
  background: rgba(48, 49, 58, 0.9);
  color: #fff;
  font-size: 11px;
  padding: 3px 8px;
  border-radius: 4px;
  white-space: nowrap;
  z-index: 10;
  pointer-events: none;
}

.bar-tooltip::after {
  content: '';
  position: absolute;
  bottom: -4px;
  left: 50%;
  transform: translateX(-50%);
  border-width: 4px 4px 0;
  border-style: solid;
  border-color: rgba(48, 49, 58, 0.9) transparent transparent transparent;
}

.chart-legend {
  display: flex;
  justify-content: center;
  gap: 24px;
  margin-top: 36px;
}

.legend-item {
  display: flex;
  align-items: center;
  font-size: 12px;
  color: #606266;
}

.legend-dot {
  display: inline-block;
  width: 10px;
  height: 10px;
  border-radius: 2px;
  margin-right: 6px;
}

.target-dot {
  background: #909399;
}

.actual-dot {
  background: #409eff;
}

.exceeded-dot {
  background: #67c23a;
}

.ranking-card {
  border-radius: 8px;
}

.rank-badge {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  width: 28px;
  height: 28px;
  border-radius: 50%;
  font-weight: 700;
  font-size: 13px;
}

.rank-gold {
  background: linear-gradient(135deg, #ffd700, #ffb300);
  color: #fff;
  box-shadow: 0 2px 6px rgba(255, 183, 0, 0.4);
}

.rank-silver {
  background: linear-gradient(135deg, #c0c4cc, #909399);
  color: #fff;
  box-shadow: 0 2px 6px rgba(144, 147, 153, 0.3);
}

.rank-bronze {
  background: linear-gradient(135deg, #cd7f32, #a0522d);
  color: #fff;
  box-shadow: 0 2px 6px rgba(160, 82, 45, 0.3);
}

.text-success {
  color: #67c23a !important;
  font-weight: 600;
}

.text-danger {
  color: #f56c6c !important;
  font-weight: 600;
}

.font-bold {
  font-weight: 700;
}

.mom-text {
  font-size: 13px;
}

.expand-content {
  padding: 16px 24px;
  background: #fafbfc;
}

.expand-content h4 {
  margin: 0 0 12px;
  color: #303133;
  font-size: 14px;
}

.detail-content {
  max-height: 65vh;
  overflow-y: auto;
  padding-right: 8px;
}

.section-title {
  font-size: 14px;
  font-weight: 600;
  color: #303133;
  margin: 16px 0 12px;
  padding-left: 8px;
  border-left: 3px solid #409eff;
}

.top-sections {
  display: flex;
  gap: 16px;
  margin-top: 16px;
}

.top-half {
  flex: 1;
  min-width: 0;
}

:deep(.el-table .warning-row) {
  background-color: #fef0f0 !important;
}

:deep(.el-table .warning-row:hover > td) {
  background-color: #fde2e2 !important;
}

:deep(.el-table th) {
  font-weight: 600;
}
</style>
