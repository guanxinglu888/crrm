<template>
  <div class="team-weekly-report" :class="{ 'compact-mode': compact }">
    <!-- 周报头部 -->
    <div class="report-header">
      <div class="header-left">
        <span class="report-icon">📊</span>
        <h3 class="report-title">团队周报</h3>
      </div>
      <div class="header-controls">
        <el-date-picker
          v-model="weekRange"
          type="week"
          format="yyyy 第 ww 周"
          placeholder="选择周"
          :clearable="false"
          size="default"
          style="width: 200px"
          @change="handleWeekChange"
        />
        <el-select
          v-model="selectedDept"
          placeholder="全部部门"
          clearable
          size="default"
          style="width: 150px"
          @change="fetchReportData"
        >
          <el-option
            v-for="dept in departmentList"
            :key="dept.id"
            :label="dept.name"
            :value="dept.id"
          />
        </el-select>
        <el-button type="primary" :loading="loading" @click="fetchReportData">
          <el-icon><Refresh /></el-icon> 生成
        </el-button>
      </div>
    </div>

    <!-- 加载骨架屏 -->
    <div v-if="loading && !reportData" class="report-skeleton">
      <el-skeleton :rows="4" animated>
        <template #template>
          <div class="skeleton-cards">
            <el-skeleton-item v-for="i in 4" :key="i" variant="h3" style="height: 110px; border-radius: 12px;" />
          </div>
          <el-skeleton-item variant="h3" style="height: 300px; border-radius: 12px; margin-top: 16px;" />
        </template>
      </el-skeleton>
    </div>

    <!-- 报告主体 -->
    <template v-else-if="reportData">
      <!-- 数据概览区：4个统计卡片 -->
      <div class="overview-grid">
        <div class="overview-card" style="--accent: #6366f1">
          <div class="oc-icon-wrap"><el-icon :size="22"><Notebook /></el-icon></div>
          <div class="oc-body">
            <div class="oc-label">本周合同总额</div>
            <div class="oc-value">¥{{ formatNum(reportData.overview.contract_amount) }}</div>
            <div class="oc-trend" :class="getTrendClass(reportData.overview.contract_change)">
              <span>{{ reportData.overview.contract_change >= 0 ? '↑' : '↓' }}</span>
              环比 {{ Math.abs(reportData.overview.contract_change) }}%
            </div>
          </div>
        </div>
        <div class="overview-card" style="--accent: #10b981">
          <div class="oc-icon-wrap"><el-icon :size="22"><Money /></el-icon></div>
          <div class="oc-body">
            <div class="oc-label">本周回款额</div>
            <div class="oc-value">¥{{ formatNum(reportData.overview.payment_amount) }}</div>
            <div class="oc-trend" :class="getTrendClass(reportData.overview.payment_change)">
              <span>{{ reportData.overview.payment_change >= 0 ? '↑' : '↓' }}</span>
              环比 {{ Math.abs(reportData.overview.payment_change) }}%
            </div>
          </div>
        </div>
        <div class="overview-card" style="--accent: #f59e0b">
          <div class="oc-icon-wrap"><el-icon :size="22"><UserFilled /></el-icon></div>
          <div class="oc-body">
            <div class="oc-label">新增客户数</div>
            <div class="oc-value">{{ reportData.overview.new_customers }}<span class="oc-unit">家</span></div>
            <div class="oc-trend" :class="getTrendClass(reportData.overview.customer_change)">
              <span>{{ reportData.overview.customer_change >= 0 ? '↑' : '↓' }}</span>
              环比 {{ Math.abs(reportData.overview.customer_change) }}%
            </div>
          </div>
        </div>
        <div class="overview-card" style="--accent: #ef4444">
          <div class="oc-icon-wrap"><el-icon :size="22"><User /></el-icon></div>
          <div class="oc-body">
            <div class="oc-label">团队活跃率</div>
            <div class="oc-value">{{ reportData.overview.activity_rate }}<span class="oc-unit">%</span></div>
            <div class="oc-trend oc-trend-info">
              {{ reportData.overview.active_members }} / {{ reportData.overview.total_members }} 人有跟进记录
            </div>
          </div>
        </div>
      </div>

      <!-- 成员贡献排名表 -->
      <div class="section-card ranking-section">
        <div class="section-header">
          <span class="section-title">🏆 成员贡献排名</span>
          <el-tag size="small" effect="plain" type="info">共 {{ reportData.rankings.length }} 人</el-tag>
        </div>
        <el-table
          :data="reportData.rankings"
          stripe
          :header-cell-style="{ background: '#f8f9fc', color: '#374151', fontWeight: '600', fontSize: '13px' }"
          :row-style="{ cursor: 'pointer' }"
          @row-click="(row) => emit('member-click', row)"
          :size="compact ? 'small' : 'default'"
        >
          <el-table-column label="排名" width="70" align="center">
            <template #default="{ $index }">
              <div v-if="$index < 3" class="top3-rank" :class="'rank-' + ($index + 1)">{{ $index + 1 }}</div>
              <span v-else class="rank-normal">{{ $index + 1 }}</span>
            </template>
          </el-table-column>
          <el-table-column prop="name" label="姓名" min-width="80" />
          <el-table-column prop="department" label="部门" min-width="90" />
          <el-table-column label="合同额" min-width="100" align="right" sortable>
            <template #default="{ row }">¥{{ formatNum(row.contract_amount) }}</template>
          </el-table-column>
          <el-table-column label="回款额" min-width="100" align="right" sortable>
            <template #default="{ row }">¥{{ formatNum(row.payment_amount) }}</template>
          </el-table-column>
          <el-table-column prop="new_customers" label="新客户数" width="90" align="center" sortable />
          <el-table-column prop="followup_count" label="跟进次数" width="95" align="center" sortable />
          <el-table-column label="环比" width="85" align="center">
            <template #default="{ row }">
              <span :class="row.weekly_change >= 0 ? 'trend-up' : 'trend-down'">
                {{ row.weekly_change >= 0 ? '+' : '' }}{{ row.weekly_change }}%
              </span>
            </template>
          </el-table-column>
        </el-table>
      </div>

      <!-- 风险预警摘要 -->
      <div class="risk-section" v-if="hasRisks">
        <div class="section-card risk-card">
          <div class="section-header">
            <span class="section-title">⚠️ 风险预警摘要</span>
            <el-badge :value="totalRiskCount" type="danger" />
          </div>

          <!-- 超过7天未跟进的A类客户 -->
          <div v-if="reportData.risks.stale_a_customers?.length" class="risk-block">
            <div class="risk-block-title">
              <el-icon color="#ef4444"><Warning /></el-icon>
              超过7天未跟进的A类客户（{{ reportData.risks.stale_a_customers.length }}条）
            </div>
            <div class="risk-list-mini">
              <div v-for="item in reportData.risks.stale_a_customers.slice(0, compact ? 3 : 5)" :key="item.id" class="risk-mini-item">
                <span class="risk-company">{{ item.company_name }}</span>
                <el-tag size="small" type="danger" effect="plain">{{ item.no_follow_days }}天未跟进</el-tag>
                <span class="risk-owner">{{ item.owner_name }}</span>
              </div>
            </div>
          </div>

          <!-- 即将到期的合同 -->
          <div v-if="reportData.risks.expiring_contracts?.length" class="risk-block">
            <div class="risk-block-title">
              <el-icon color="#f59e0b"><Timer /></el-icon>
              即将到期合同（{{ reportData.risks.expiring_contracts.length }}条）
            </div>
            <div class="risk-list-mini">
              <div v-for="item in reportData.risks.expiring_contracts.slice(0, compact ? 2 : 5)" :key="item.id" class="risk-mini-item">
                <span class="risk-company">{{ item.contract_no || item.title }}</span>
                <el-tag size="small" type="warning" effect="plain">剩余{{ item.days_left }}天</el-tag>
                <span class="risk-amount">¥{{ formatNum(item.amount) }}</span>
              </div>
            </div>
          </div>

          <!-- 负载过高的成员 -->
          <div v-if="reportData.risks.overloaded_members?.length" class="risk-block">
            <div class="risk-block-title">
              <el-icon color="#f59e0b"><Warning /></el-icon>
              负载过高成员（>80%，共{{ reportData.risks.overloaded_members.length }}人）
            </div>
            <div class="risk-list-mini">
              <div v-for="item in reportData.risks.overloaded_members" :key="item.user_id" class="risk-mini-item">
                <span class="risk-company">{{ item.name }}</span>
                <el-progress
                  :percentage="item.workload_score"
                  :stroke-width="6"
                  :color="'#ef4444'"
                  style="width: 100px; margin: 0 10px;"
                  :show-text="false"
                />
                <span class="risk-wl-score">{{ item.workload_score }}%</span>
              </div>
            </div>
          </div>
        </div>
      </div>

      <!-- 下周建议 -->
      <div class="section-card suggestion-section" v-if="reportData.suggestions?.length">
        <div class="section-header">
          <span class="section-title">💡 下周建议</span>
        </div>
        <div class="suggestion-list">
          <div v-for="(sug, idx) in reportData.suggestions" :key="idx" class="suggestion-item">
            <div class="suggestion-dot" :class="sug.level || 'info'"></div>
            <div class="suggestion-content">
              <span class="suggestion-text">{{ sug.text }}</span>
              <el-tag v-if="sug.tag" size="small" :type="sug.tag_type || 'info'" effect="plain" class="suggestion-tag">{{ sug.tag }}</el-tag>
            </div>
          </div>
        </div>
      </div>

      <!-- 操作区 -->
      <div class="action-bar">
        <el-button type="primary" plain @click="handleExportWord">
          <el-icon><Document /></el-icon> 导出Word
        </el-button>
        <el-button @click="handlePrint">
          <el-icon><Printer /></el-icon> 打印
        </el-button>
        <el-button type="success" plain @click="handleSendReport" :loading="sending">
          <el-icon><Promotion /></el-icon> 发送给团队
        </el-button>
        <el-button type="info" plain @click="handleCopyText">
          <el-icon><CopyDocument /></el-icon> 复制文本
        </el-button>
      </div>
    </template>

    <!-- 无数据提示 -->
    <div v-else class="empty-state">
      <el-icon :size="48" color="#d1d5db"><DataLine /></el-icon>
      <p>暂无数据，请选择日期后点击生成</p>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import {
  Refresh, Notebook, Money, UserFilled, User,
  Warning, Timer, Document, Printer, Promotion,
  CopyDocument, DataLine
} from '@element-plus/icons-vue'
import request from '@/api/request'

const props = withDefaults(defineProps<{
  compact?: boolean
}>(), {
  compact: false
})

const emit = defineEmits<{
  (e: 'export', data: any): void
  (e: 'send', data: any): void
  (e: 'member-click', member: any): void
}>()

interface WeeklyOverview {
  contract_amount: number
  contract_change: number
  payment_amount: number
  payment_change: number
  new_customers: number
  customer_change: number
  activity_rate: number
  active_members: number
  total_members: number
}

interface RankingMember {
  rank?: number
  name: string
  department: string
  contract_amount: number
  payment_amount: number
  new_customers: number
  followup_count: number
  weekly_change: number
  user_id?: number
}

interface StaleCustomer {
  id: number
  company_name: string
  no_follow_days: number
  owner_name: string
}

interface ExpiringContract {
  id: number
  contract_no?: string
  title?: string
  days_left: number
  amount: number
}

interface OverloadedMember {
  user_id: number
  name: string
  workload_score: number
}

interface RiskData {
  stale_a_customers: StaleCustomer[]
  expiring_contracts: ExpiringContract[]
  overloaded_members: OverloadedMember[]
}

interface SuggestionItem {
  text: string
  level?: 'high' | 'medium' | 'low' | 'info'
  tag?: string
  tag_type?: '' | 'success' | 'warning' | 'danger' | 'info'
}

interface WeeklyReportData {
  week_start: string
  week_end: string
  overview: WeeklyOverview
  rankings: RankingMember[]
  risks: RiskData
  suggestions: SuggestionItem[]
}

const loading = ref(false)
const sending = ref(false)
const weekRange = ref(getCurrentWeek())
const selectedDept = ref<number | undefined>(undefined)
const reportData = ref<WeeklyReportData | null>(null)
const departmentList = ref<{ id: number; name: string }[]>([
  { id: 1, name: '销售一部' },
  { id: 2, name: '销售二部' },
  { id: 3, name: '销售三部' },
  { id: 4, name: '大客户部' }
])

function getCurrentWeek(): Date {
  const now = new Date()
  const dayOfWeek = now.getDay()
  const diffToMonday = dayOfWeek === 0 ? -6 : 1 - dayOfWeek
  const monday = new Date(now)
  monday.setDate(now.getDate() + diffToMonday)
  monday.setHours(0, 0, 0, 0)
  return monday
}

function getWeekStartStr(date: Date): string {
  const d = new Date(date)
  const y = d.getFullYear()
  const m = String(d.getMonth() + 1).padStart(2, '0')
  const day = String(d.getDate()).padStart(2, '0')
  return y + '-' + m + '-' + day
}

const hasRisks = computed(() => {
  if (!reportData.value) return false
  const r = reportData.value.risks
  return (r.stale_a_customers?.length > 0) ||
         (r.expiring_contracts?.length > 0) ||
         (r.overloaded_members?.length > 0)
})

const totalRiskCount = computed(() => {
  if (!reportData.value) return 0
  const r = reportData.value.risks
  return (r.stale_a_customers?.length || 0) +
         (r.expiring_contracts?.length || 0) +
         (r.overloaded_members?.length || 0)
})

function getTrendClass(change: number): string {
  if (change > 0) return 'trend-up'
  if (change < 0) return 'trend-down'
  return ''
}

function formatNum(n: number | string): string {
  if (!n) return '0'
  return Number(n).toLocaleString('zh-CN', { minimumFractionDigits: 0, maximumFractionDigits: 2 })
}

function handleWeekChange(val: Date | null) {
  if (val) fetchReportData()
}

async function fetchReportData() {
  loading.value = true
  try {
    const params: Record<string, any> = {
      week_start: getWeekStartStr(weekRange.value)
    }
    if (selectedDept.value) params.department_id = selectedDept.value

    const res = await request.get('/report/weekly', { params })
    if (res.code === 200 && res.data) {
      reportData.value = res.data
    }
  } catch (e: any) {
    /* API加载失败，使用模拟数据 */
    reportData.value = getMockData()
  } finally {
    loading.value = false
  }
}

function getMockData(): WeeklyReportData {
  return {
    week_start: getWeekStartStr(weekRange.value),
    week_end: '',
    overview: {
      contract_amount: 1285600,
      contract_change: 12.5,
      payment_amount: 856000,
      payment_change: -3.2,
      new_customers: 18,
      customer_change: 8.6,
      activity_rate: 87.5,
      active_members: 14,
      total_members: 16
    },
    rankings: [
      { rank: 1, name: '张三', department: '大客户部', contract_amount: 458000, payment_amount: 320000, new_customers: 6, followup_count: 28, weekly_change: 15.2, user_id: 101 },
      { rank: 2, name: '李四', department: '销售一部', contract_amount: 386000, payment_amount: 280000, new_customers: 5, followup_count: 24, weekly_change: 8.3, user_id: 102 },
      { rank: 3, name: '王五', department: '销售二部', contract_amount: 268000, payment_amount: 156000, new_customers: 4, followup_count: 20, weekly_change: -2.1, user_id: 103 },
      { rank: 4, name: '赵六', department: '销售一部', contract_amount: 125600, payment_amount: 80000, new_customers: 2, followup_count: 16, weekly_change: 5.6, user_id: 104 },
      { rank: 5, name: '钱七', department: '销售三部', contract_amount: 48000, payment_amount: 20000, new_customers: 1, followup_count: 12, weekly_change: -8.9, user_id: 105 },
      { rank: 6, name: '孙八', department: '大客户部', contract_amount: 0, payment_amount: 0, new_customers: 0, followup_count: 6, weekly_change: -15.3, user_id: 106 },
      { rank: 7, name: '周九', department: '销售二部', contract_amount: 0, payment_amount: 0, new_customers: 0, followup_count: 4, weekly_change: -5.0, user_id: 107 },
      { rank: 8, name: '吴十', department: '销售三部', contract_amount: 0, payment_amount: 0, new_customers: 0, followup_count: 2, weekly_change: -12.0, user_id: 108 }
    ],
    risks: {
      stale_a_customers: [
        { id: 201, company_name: '华为技术有限公司', no_follow_days: 12, owner_name: '张三' },
        { id: 202, company_name: '腾讯科技（深圳）有限公司', no_follow_days: 9, owner_name: '李四' },
        { id: 203, company_name: '阿里巴巴集团控股有限公司', no_follow_days: 8, owner_name: '王五' }
      ],
      expiring_contracts: [
        { id: 301, contract_no: 'HT20260101', days_left: 3, amount: 280000 },
        { id: 302, contract_no: 'HT20251215', days_left: 5, amount: 156000 },
        { id: 303, contract_no: 'HT20251120', days_left: 6, amount: 98000 }
      ],
      overloaded_members: [
        { user_id: 101, name: '张三', workload_score: 92 },
        { user_id: 102, name: '李四', workload_score: 86 }
      ]
    },
    suggestions: [
      { text: '张三负载过高（92%），建议将部分A类客户调配给孙八或吴十', level: 'high', tag: '负载均衡', tag_type: 'danger' },
      { text: '李四本周业绩优秀（+8.3%），可考虑让其分享经验给团队成员', level: 'medium', tag: '经验分享', tag_type: 'success' },
      { text: '有3份合同将在一周内到期，请相关成员提前做好续约准备', level: 'high', tag: '续约预警', tag_type: 'warning' },
      { text: '华为技术已12天未跟进，属于高价值A类客户，需立即安排回访', level: 'high', tag: '客户流失风险', tag_type: 'danger' },
      { text: '王五环比下降2.1%，建议关注其近期商机推进情况并给予支持', level: 'low', tag: '绩效关注', tag_type: 'warning' },
      { text: '团队整体活跃率87.5%表现良好，继续保持当前节奏', level: 'info', tag: '团队状态', tag_type: 'info' }
    ]
  }
}

async function handleExportWord() {
  if (!reportData.value) return
  const htmlContent = buildReportHTML()
  const blob = new Blob([htmlContent], { type: 'application/msword;charset=utf-8' })
  const url = URL.createObjectURL(blob)
  const link = document.createElement('a')
  link.href = url
  link.download = '团队周报_' + getWeekStartStr(weekRange.value) + '.doc'
  document.body.appendChild(link)
  link.click()
  document.body.removeChild(link)
  URL.revokeObjectURL(url)
  emit('export', reportData.value)
  ElMessage.success('周报已导出为Word文档')
}

function handlePrint() {
  window.print()
}

async function handleSendReport() {
  if (!reportData.value) return
  sending.value = true
  try {
    await request.post('/report/weekly/send', {
      week_start: getWeekStartStr(weekRange.value),
      department_id: selectedDept.value || null
    })
    ElMessage.success('周报已发送至全体团队成员邮箱')
    emit('send', reportData.value)
  } catch (e: any) {
    ElMessage.info('模拟发送：周报通知已推送到团队成员')
    emit('send', reportData.value)
  } finally {
    sending.value = false
  }
}

function handleCopyText() {
  if (!reportData.value) return
  const text = buildPlainText()
  navigator.clipboard.writeText(text).then(() => {
    ElMessage.success('周报内容已复制到剪贴板')
  }).catch(() => {
    const textarea = document.createElement('textarea')
    textarea.value = text
    document.body.appendChild(textarea)
    textarea.select()
    document.execCommand('copy')
    document.body.removeChild(textarea)
    ElMessage.success('周报内容已复制到剪贴板')
  })
}

function buildReportHTML(): string {
  const d = reportData.value!
  const weekStr = getWeekStartStr(weekRange.value)
  const rows = d.rankings.map((r, i) => {
    const change = r.weekly_change >= 0 ? '+' : '' + r.weekly_change
    return '<tr><td>' + (i + 1) + '</td><td>' + r.name + '</td><td>' + r.department + '</td><td>¥' + formatNum(r.contract_amount) + '</td><td>¥' + formatNum(r.payment_amount) + '</td><td>' + r.new_customers + '</td><td>' + r.followup_count + '</td><td>' + change + '%</td></tr>'
  }).join('\n')
  const suggestions = d.suggestions.map(s => '<li>' + s.text + '</li>').join('\n')
  return "<html xmlns:o='urn:schemas-microsoft-com:office:office' xmlns:w='urn:schemas-microsoft-com:office:word'>"
    + "<head><meta charset='utf-8'><title>团队周报</title></head>"
    + "<body>"
    + "<h2 style='text-align:center;color:#6366f1'>📊 团队周报 (" + weekStr + ")</h2>"
    + "<h3>一、数据概览</h3>"
    + "<table border='1' cellpadding='8' cellspacing='0'>"
    + "<tr><td><b>指标</b></td><td><b>数值</b></td><td><b>环比</b></td></tr>"
    + "<tr><td>本周合同总额</td><td>¥" + formatNum(d.overview.contract_amount) + "</td><td>" + (d.overview.contract_change >= 0 ? '+' : '') + d.overview.contract_change + "%</td></tr>"
    + "<tr><td>本周回款额</td><td>¥" + formatNum(d.overview.payment_amount) + "</td><td>" + (d.overview.payment_change >= 0 ? '+' : '') + d.overview.payment_change + "%</td></tr>"
    + "<tr><td>新增客户数</td><td>" + d.overview.new_customers + "家</td><td>" + (d.overview.customer_change >= 0 ? '+' : '') + d.overview.customer_change + "%</td></tr>"
    + "<tr><td>团队活跃率</td><td>" + d.overview.activity_rate + "%</td><td>" + d.overview.active_members + "/" + d.overview.total_members + "人</td></tr>"
    + "</table>"
    + "<h3>二、成员贡献排名</h3>"
    + "<table border='1' cellpadding='6' cellspacing='0'>"
    + "<tr><th>排名</th><th>姓名</th><th>部门</th><th>合同额</th><th>回款额</th><th>新客户</th><th>跟进次数</th><th>环比</th></tr>"
    + rows
    + "</table>"
    + "<h3>三、下周建议</h3>"
    + "<ol>" + suggestions + "</ol>"
    + "</body></html>"
}

function buildPlainText(): string {
  const d = reportData.value!
  const weekStr = getWeekStartStr(weekRange.value)
  let lines = [
    '📊 团队周报 (' + weekStr + ')',
    '=' .repeat(40),
    '',
    '【数据概览】',
    '  本周合同总额: ¥' + formatNum(d.overview.contract_amount) + ' (环比 ' + (d.overview.contract_change >= 0 ? '+' : '') + d.overview.contract_change + '%)',
    '  本周回款额:   ¥' + formatNum(d.overview.payment_amount) + ' (环比 ' + (d.overview.payment_change >= 0 ? '+' : '') + d.overview.payment_change + '%)',
    '  新增客户数:   ' + d.overview.new_customers + '家 (环比 ' + (d.overview.customer_change >= 0 ? '+' : '') + d.overview.customer_change + '%)',
    '  团队活跃率:   ' + d.overview.activity_rate + '% (' + d.overview.active_members + '/' + d.overview.total_members + '人)',
    '',
    '【成员贡献排名】',
    ...d.rankings.map((r, i) =>
      '  ' + (i + 1) + '. ' + r.name + '(' + r.department + ') 合同¥' + formatNum(r.contract_amount) + ' 回款¥' + formatNum(r.payment_amount) + ' 新客' + r.new_customers + ' 跟进' + r.followup_count + '次 环比' + (r.weekly_change >= 0 ? '+' : '') + r.weekly_change + '%'
    ),
    '',
    '【下周建议】',
    ...d.suggestions.map(s => '  • ' + s.text)
  ]
  if (hasRisks.value) {
    lines.push('', '【风险预警】')
    if (d.risks.stale_a_customers?.length) {
      lines.push('  ⚠️ ' + d.risks.stale_a_customers.length + '个A类客户超7天未跟进')
    }
    if (d.risks.expiring_contracts?.length) {
      lines.push('  ⚠️ ' + d.risks.expiring_contracts.length + '份合同即将到期')
    }
    if (d.risks.overloaded_members?.length) {
      lines.push('  ⚠️ ' + d.risks.overloaded_members.map(m => m.name).join(',') + '负载超过80%')
    }
  }
  return lines.join('\n')
}

onMounted(() => {
  fetchReportData()
})
</script>

<style scoped>
.team-weekly-report {
  max-width: 1200px;
}

/* ====== 头部 ====== */
.report-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 20px;
  flex-wrap: wrap;
  gap: 12px;
}
.header-left {
  display: flex;
  align-items: center;
  gap: 10px;
}
.report-icon { font-size: 24px; }
.report-title {
  font-size: 20px;
  font-weight: 700;
  color: #1a1a2e;
  margin: 0;
}
.header-controls {
  display: flex;
  align-items: center;
  gap: 10px;
  flex-wrap: wrap;
}

/* ====== 骨架屏 ====== */
.report-skeleton { padding: 10px 0; }
.skeleton-cards {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 16px;
}

/* ====== 概览卡片 ====== */
.overview-grid {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 16px;
  margin-bottom: 20px;
}
.overview-card {
  background: #fff;
  border-radius: 12px;
  padding: 18px;
  display: flex;
  align-items: flex-start;
  gap: 14px;
  transition: transform 0.2s, box-shadow 0.2s;
  border: 1px solid #f0f0f5;
}
.overview-card:hover {
  transform: translateY(-2px);
  box-shadow: 0 8px 24px rgba(0,0,0,0.06);
}
.oc-icon-wrap {
  width: 44px;
  height: 44px;
  border-radius: 11px;
  background: color-mix(in srgb, var(--accent) 10%, transparent);
  color: var(--accent);
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
}
.oc-body { flex: 1; }
.oc-label { font-size: 13px; color: #8c8ca1; margin-bottom: 4px; }
.oc-value {
  font-size: 24px;
  font-weight: 700;
  color: #1a1a2e;
  line-height: 1.2;
}
.oc-unit {
  font-size: 13px;
  font-weight: 500;
  color: #8c8ca1;
  margin-left: 2px;
}
.oc-trend {
  font-size: 12px;
  margin-top: 4px;
  display: flex;
  align-items: center;
  gap: 2px;
}
.trend-up { color: #10b981; font-weight: 600; }
.trend-down { color: #ef4444; font-weight: 600; }
.oc-trend-info { color: #a0a0b8; font-size: 11px; }

/* ====== 通用区块 ====== */
.section-card {
  background: #fff;
  border-radius: 12px;
  padding: 20px;
  border: 1px solid #f0f0f5;
  margin-bottom: 16px;
}
.section-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 16px;
}
.section-title {
  font-size: 15px;
  font-weight: 600;
  color: #1a1a2e;
  display: flex;
  align-items: center;
  gap: 6px;
}

/* ====== 排名表格 ====== */
.ranking-section { overflow: hidden; }
.top3-rank {
  width: 28px;
  height: 28px;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 13px;
  font-weight: 800;
  color: #fff;
  flex-shrink: 0;
}
.rank-1 { background: linear-gradient(135deg, #f59e0b, #d97706); }
.rank-2 { background: linear-gradient(135deg, #9ca3af, #6b7280); }
.rank-3 { background: linear-gradient(135deg, #cd9248, #a16207); }
.rank-normal {
  font-size: 13px;
  font-weight: 600;
  color: #9ca3af;
}
.trend-up { color: #10b981; font-weight: 600; }
.trend-down { color: #ef4444; font-weight: 600; }

/* ====== 风险预警 ====== */
.risk-section { margin-bottom: 16px; }
.risk-card { border-left: 3px solid #ef4444; }
.risk-block { margin-bottom: 14px; }
.risk-block:last-child { margin-bottom: 0; }
.risk-block-title {
  font-size: 13px;
  font-weight: 600;
  color: #374151;
  margin-bottom: 8px;
  display: flex;
  align-items: center;
  gap: 6px;
}
.risk-list-mini {
  display: flex;
  flex-direction: column;
  gap: 6px;
}
.risk-mini-item {
  display: flex;
  align-items: center;
  gap: 10px;
  padding: 8px 12px;
  background: #fafbfc;
  border-radius: 8px;
  font-size: 13px;
}
.risk-company {
  font-weight: 500;
  color: #1a1a2e;
  flex: 1;
  min-width: 0;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}
.risk-owner { color: #8c8ca1; font-size: 12px; flex-shrink: 0; }
.risk-amount { color: #f59e0b; font-weight: 600; font-size: 12px; flex-shrink: 0; }
.risk-wl-score { color: #ef4444; font-weight: 700; font-size: 12px; flex-shrink: 0; min-width: 32px; text-align: right; }

/* ====== 建议 ====== */
.suggestion-section { border-left: 3px solid #6366f1; }
.suggestion-list { display: flex; flex-direction: column; gap: 10px; }
.suggestion-item {
  display: flex;
  align-items: flex-start;
  gap: 10px;
  padding: 10px 12px;
  border-radius: 8px;
  background: #fafbff;
  transition: background 0.2s;
}
.suggestion-item:hover { background: #f0f0f5; }
.suggestion-dot {
  width: 8px;
  height: 8px;
  border-radius: 50%;
  margin-top: 6px;
  flex-shrink: 0;
}
.suggestion-dot.high { background: #ef4444; }
.suggestion-dot.medium { background: #f59e0b; }
.suggestion-dot.low { background: #10b981; }
.suggestion-dot.info { background: #6366f1; }
.suggestion-content { flex: 1; display: flex; align-items: center; gap: 8px; flex-wrap: wrap; }
.suggestion-text { font-size: 13px; color: #374151; line-height: 1.5; }
.suggestion-tag { flex-shrink: 0; }

/* ====== 操作栏 ====== */
.action-bar {
  display: flex;
  justify-content: center;
  gap: 12px;
  padding: 20px 0 10px;
  flex-wrap: wrap;
}

/* ====== 空状态 ====== */
.empty-state {
  text-align: center;
  padding: 60px 0;
  color: #c0c4cc;
}
.empty-state p { margin: 12px 0 0; font-size: 14px; }

/* ====== 紧凑模式 ====== */
.compact-mode .overview-grid { grid-template-columns: repeat(2, 1fr); }
.compact-mode .overview-card { padding: 14px; }
.compact-mode .oc-value { font-size: 20px; }
.compact-mode .section-card { padding: 14px; }
.compact-mode .action-bar { padding: 12px 0 6px; }
.compact-mode .action-bar .el-button { padding: 6px 12px; font-size: 12px; }
.compact-mode .report-header { margin-bottom: 14px; }
.compact-mode .report-title { font-size: 17px; }

/* ====== 响应式 ====== */
@media (max-width: 1024px) {
  .overview-grid { grid-template-columns: repeat(2, 1fr); }
  .header-controls { width: 100%; justify-content: flex-start; }
}
@media (max-width: 768px) {
  .overview-grid { grid-template-columns: 1fr; }
  .report-header { flex-direction: column; align-items: flex-start; }
  .header-controls { width: 100%; }
  .header-controls .el-date-picker,
  .header-controls .el-select { width: 100% !important; max-width: 200px; }
  .action-bar { flex-direction: column; }
  .action-bar .el-button { width: 100%; }
}
</style>
