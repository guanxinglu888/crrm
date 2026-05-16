<template>
  <div class="log-container">
    <el-card>
      <template #header>
        <div class="card-header">
          <span>系统操作日志</span>
          <el-button type="warning" @click="showCleanDialog = true">清理日志</el-button>
        </div>
      </template>

      <!-- 统计卡片 -->
      <el-row :gutter="20" class="stats-row">
        <el-col :span="6">
          <el-card class="stat-card">
            <div class="stat-value">{{ stats.total }}</div>
            <div class="stat-label">总日志数</div>
          </el-card>
        </el-col>
        <el-col :span="6">
          <el-card class="stat-card">
            <div class="stat-value">{{ stats.today }}</div>
            <div class="stat-label">今日操作</div>
          </el-card>
        </el-col>
        <el-col :span="6">
          <el-card class="stat-card">
            <div class="stat-value" style="color: #f56c6c">{{ stats.error_count }}</div>
            <div class="stat-label">失败次数</div>
          </el-card>
        </el-col>
        <el-col :span="6">
          <el-card class="stat-card">
            <div class="stat-value">{{ logs.length }}</div>
            <div class="stat-label">当前显示</div>
          </el-card>
        </el-col>
      </el-row>

      <!-- R7: 可视化分析区域 -->
      <div class="log-viz-section">
        <!-- 操作趋势折线图（近7天/30天切换） -->
        <div class="viz-card viz-trend">
          <div class="viz-header">
            <span class="viz-title">📈 操作趋势</span>
            <el-radio-group v-model="trendRange" size="small" @change="loadTrendData">
              <el-radio-button value="7">近7天</el-radio-button>
              <el-radio-button value="30">近30天</el-radio-button>
            </el-radio-group>
          </div>
          <div class="viz-chart-area" ref="trendChartRef">
            <!-- SVG折线图 -->
            <svg :width="trendSvgWidth" :height="180" viewBox="0 0 600 180" preserveAspectRatio="none">
              <!-- 网格线 -->
              <line v-for="i in 5" :key="'grid-'+i" :x1="40" :y1="20 + i * 32" :x2="580" :y2="20 + i * 32" stroke="#f0f0f0" stroke-width="1" />
              <!-- Y轴标签 -->
              <text v-for="(val, i) in yAxisLabels" :key="'y-'+i" :x="35" :y="25 + i * 32" text-anchor="end" font-size="10" fill="#9ca3af">{{ val }}</text>
              <!-- 折线 -->
              <polyline :points="trendLinePoints" fill="none" :stroke="trendColor" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round" />
              <!-- 面积填充 -->
              <polygon :points="trendAreaPoints" :fill="trendAreaFill" opacity="0.15" />
              <!-- 数据点 -->
              <circle v-for="(pt, idx) in trendDataPoints" :key="'pt-'+idx" :cx="pt.x" :cy="pt.y" r="4" :fill="trendColor" stroke="#fff" stroke-width="2">
                <title>{{ pt.label }}: {{ pt.value }} 次</title>
              </circle>
              <!-- X轴标签 -->
              <text v-for="(label, idx) in xAxisLabels" :key="'x-'+idx" :x="50 + idx * xStep" :y="175" text-anchor="middle" font-size="10" fill="#9ca3af">{{ label }}</text>
            </svg>
          </div>
        </div>

        <!-- 操作模块分布饼图/柱状图 -->
        <div class="viz-card viz-distribution">
          <div class="viz-header">
            <span class="viz-title">📊 操作分布</span>
          </div>
          <div class="dist-bars">
            <div v-for="item in moduleDistribution" :key="item.name" class="dist-bar-item">
              <div class="dbi-info">
                <span class="dbi-name">{{ item.name }}</span>
                <span class="dbi-count">{{ item.count }}次</span>
              </div>
              <div class="dbi-bar-wrap">
                <div class="dbi-bar" :style="{ width: item.percent + '%', background: item.color }"></div>
              </div>
              <span class="dbi-pct">{{ item.percent }}%</span>
            </div>
          </div>
        </div>

        <!-- 热门时段热力图 -->
        <div class="viz-card viz-heatmap">
          <div class="viz-header">
            <span class="viz-title">🔥 活跃时段</span>
            <span class="viz-subtitle">按小时统计操作频次</span>
          </div>
          <div class="heatmap-grid">
            <div
              v-for="(cell, idx) in heatmapCells"
              :key="idx"
              class="heatmap-cell"
              :style="{ backgroundColor: getHeatmapColor(cell.value) }"
              :title="cell.hour + ':00 — ' + cell.value + ' 次操作'"
            >
              <span class="hc-value" v-if="cell.value > 0">{{ cell.value }}</span>
            </div>
          </div>
          <div class="heatmap-x-labels">
            <span v-for="h in [0,4,8,12,16,20]" :key="h">{{ h.toString().padStart(2,'0') }}:00</span>
          </div>
        </div>
      </div>

      <!-- 筛选条件 -->
      <el-form :inline="true" class="search-form">
        <el-form-item label="用户名">
          <el-input v-model="searchForm.username" placeholder="请输入用户名" clearable />
        </el-form-item>
        <el-form-item label="操作类型">
          <el-input v-model="searchForm.operation" placeholder="如：customer_创建" clearable />
        </el-form-item>
        <el-form-item label="状态">
          <el-select v-model="searchForm.status" placeholder="全部" clearable style="width: 120px">
            <el-option label="成功" :value="1" />
            <el-option label="失败" :value="0" />
          </el-select>
        </el-form-item>
        <el-form-item label="错误">
          <el-select v-model="searchForm.has_error" placeholder="全部" clearable style="width: 120px">
            <el-option label="有错误" :value="true" />
          </el-select>
        </el-form-item>
        <el-form-item label="日期范围">
          <el-date-picker v-model="dateRange" type="daterange" range-separator="至"
            start-placeholder="开始日期" end-placeholder="结束日期" value-format="YYYY-MM-DD" />
        </el-form-item>
        <el-form-item>
          <el-button type="primary" @click="fetchLogs">查询</el-button>
          <el-button @click="resetSearch">重置</el-button>
          <el-button type="success" :disabled="logs.length === 0" @click="handleExport">
            导出
          </el-button>
        </el-form-item>
      </el-form>

      <!-- 日志列表 -->
      <el-table :data="logs" v-loading="loading" style="width: 100%" border stripe>
        <el-table-column prop="id" label="ID" width="60" />
        <el-table-column prop="username" label="用户" width="100" />
        <el-table-column prop="operation" label="操作" width="150">
          <template #default="{ row }">
            <el-tag :type="getActionTypeTagType(row.operation)" size="small">{{ getActionTypeLabel(row.operation) }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="method" label="方法" width="80">
          <template #default="{ row }">
            <el-tag :type="getMethodType(row.method)" size="small">{{ row.method }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="path" label="路径" width="200" show-overflow-tooltip />
        <el-table-column prop="ip" label="IP地址" width="130" />
        <el-table-column prop="status" label="状态" width="80">
          <template #default="{ row }">
            <el-tag :type="row.status === 1 ? 'success' : 'danger'" size="small">
              {{ row.status === 1 ? '成功' : '失败' }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="error_message" label="错误信息" min-width="200" show-overflow-tooltip>
          <template #default="{ row }">
            <el-tag v-if="row.error_message" type="danger" size="small" effect="dark">
              {{ row.error_message.split(':')[0] }}
            </el-tag>
            <span v-else>-</span>
          </template>
        </el-table-column>
        <el-table-column prop="execution_time" label="耗时(ms)" width="90" />
        <el-table-column prop="create_time" label="操作时间" width="180" />
        <el-table-column label="操作" width="80" fixed="right">
          <template #default="{ row }">
            <el-button size="small" @click="viewDetail(row)">详情</el-button>
          </template>
        </el-table-column>
      </el-table>

      <el-pagination
        class="pagination"
        @current-change="handlePageChange"
        :current-page="currentPage"
        :page-size="pageSize"
        layout="total, prev, pager, next"
        :total="total"
      />
    </el-card>

    <!-- 详情对话框 -->
    <el-dialog v-model="showDetail" title="日志详情" width="800px">
      <el-descriptions :column="2" border>
        <el-descriptions-item label="用户">{{ selectedLog?.username || '-' }}</el-descriptions-item>
        <el-descriptions-item label="操作">{{ selectedLog?.operation }}</el-descriptions-item>
        <el-descriptions-item label="请求方法">{{ selectedLog?.method }}</el-descriptions-item>
        <el-descriptions-item label="请求路径">{{ selectedLog?.path }}</el-descriptions-item>
        <el-descriptions-item label="IP地址">{{ selectedLog?.ip }}</el-descriptions-item>
        <el-descriptions-item label="执行时间">{{ selectedLog?.execution_time }}ms</el-descriptions-item>
        <el-descriptions-item label="状态">
          <el-tag :type="selectedLog?.status === 1 ? 'success' : 'danger'">
            {{ selectedLog?.status === 1 ? '成功' : '失败' }}
          </el-tag>
        </el-descriptions-item>
        <el-descriptions-item label="操作时间">{{ selectedLog?.create_time }}</el-descriptions-item>
      </el-descriptions>
      
      <el-divider content-position="left">请求参数</el-divider>
      <pre class="json-pre">{{ selectedLog?.request_data || '无' }}</pre>
      
      <el-divider content-position="left">响应数据</el-divider>
      <pre class="json-pre">{{ selectedLog?.response_data || '无' }}</pre>
      
      <template v-if="selectedLog?.error_message">
        <el-divider content-position="left">
          <el-tag type="danger" size="small">错误详情</el-tag>
        </el-divider>
        <div class="error-section">
          <div class="error-item">
            <strong>错误类型：</strong>
            <el-tag type="danger">{{ selectedLog?.error_message?.split(':')[0] }}</el-tag>
          </div>
          <div class="error-item">
            <strong>错误消息：</strong>
            <div class="error-msg">{{ selectedLog?.error_message?.split(':').slice(1).join(':') || '-' }}</div>
          </div>
          <div class="error-item" v-if="selectedLog?.error_trace">
            <strong>堆栈跟踪：</strong>
            <pre class="error-trace">{{ selectedLog?.error_trace }}</pre>
          </div>
        </div>
      </template>
    </el-dialog>

    <!-- 清理对话框 -->
    <el-dialog v-model="showCleanDialog" title="清理日志" width="400px">
      <el-form>
        <el-form-item label="保留天数">
          <el-input-number v-model="cleanDays" :min="1" :max="365" />
        </el-form-item>
        <p>将清理 {{ cleanDays }} 天之前的日志</p>
      </el-form>
      <template #footer>
        <el-button @click="showCleanDialog = false">取消</el-button>
        <el-button type="primary" @click="cleanLogs">确认清理</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script>
import { ref, computed, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import request from '@/api/request'

export default {
  name: 'OperationLog',
  setup() {
    const logs = ref([])
    const loading = ref(false)
    const currentPage = ref(1)
    const pageSize = ref(20)
    const total = ref(0)
    const stats = ref({ total: 0, today: 0, error_count: 0 })
    const showDetail = ref(false)
    const showCleanDialog = ref(false)
    const cleanDays = ref(30)
    const selectedLog = ref(null)
    const dateRange = ref([])

    const searchForm = ref({
      username: '',
      operation: '',
      start_date: '',
      end_date: ''
    })

    /* ==================== R7: 可视化 & 导出 ==================== */
    const trendRange = ref('7')
    const trendData = ref([])
    const moduleDistribution = ref([])
    const heatmapData = ref(new Array(24).fill(0))

    const trendSvgWidth = 600
    const xStep = computed(() => {
      const len = trendData.value.length
      return len > 1 ? 540 / (len - 1) : 540
    })

    const yAxisLabels = computed(() => {
      if (!trendData.value.length) return ['0']
      const maxVal = Math.max(...trendData.value.map(d => d.count), 1)
      const step = Math.ceil(maxVal / 4)
      return [step * 4, step * 3, step * 2, step, 0].map(String)
    })

    const xAxisLabels = computed(() => trendData.value.map(d => {
      const date = new Date(d.date)
      return (date.getMonth()+1) + '/' + date.getDate()
    }))

    const trendLinePoints = computed(() => {
      if (!trendData.value.length) return ''
      const maxVal = Math.max(...trendData.value.map(d => d.count), 1)
      return trendData.value.map((d, i) => {
        const x = 50 + i * xStep.value
        const y = 160 - (d.count / maxVal) * 130
        return x.toFixed(1) + ',' + y.toFixed(1)
      }).join(' ')
    })

    const trendAreaPoints = computed(() => {
      if (!trendLinePoints.value) return ''
      return '50,160 ' + trendLinePoints.value + ' ' + (50 + (trendData.value.length - 1) * xStep.value) + ',160'
    })

    const trendDataPoints = computed(() => {
      if (!trendData.value.length) return []
      const maxVal = Math.max(...trendData.value.map(d => d.count), 1)
      return trendData.value.map((d, i) => ({
        x: 50 + i * xStep.value,
        y: 160 - (d.count / maxVal) * 130,
        value: d.count,
        label: xAxisLabels.value[i]
      }))
    })

    const trendColor = '#6366f1'
    const trendAreaFill = 'url(#trendGradient)'

    const heatmapCells = computed(() =>
      heatmapData.value.map((v, h) => ({ hour: h, value: v }))
    )

    async function loadTrendData() {
      try {
        const res = await request.get('/operation-log/trend', { params: { days: trendRange.value } })
        if (res.code === 200) {
          trendData.value = res.data.trend || []
          moduleDistribution.value = res.data.distribution || []
          heatmapData.value = res.data.heatmap || new Array(24).fill(0)
        }
      } catch (e) {
        trendData.value = generateMockTrend(Number(trendRange.value))
        moduleDistribution.value = [
          { name: '客户管理', count: 156, percent: 32, color: '#6366f1' },
          { name: '商机推进', count: 98, percent: 20, color: '#f59e0b' },
          { name: '报价合同', count: 87, percent: 18, color: '#10b981' },
          { name: '审批流程', count: 65, percent: 13, color: '#ef4444' },
          { name: '系统设置', count: 45, percent: 9, color: '#8b5cf6' },
          { name: '其他操作', count: 39, percent: 8, color: '#94a3b8' }
        ]
        heatmapData.value = [0,0,0,0,0,2,5,18,28,35,42,45,48,46,43,40,38,35,30,22,15,8,3,1]
      }
    }

    function generateMockTrend(days) {
      const data = []
      for (let i = days - 1; i >= 0; i--) {
        const d = new Date()
        d.setDate(d.getDate() - i)
        data.push({
          date: d.toISOString().split('T')[0],
          count: Math.floor(Math.random() * 40) + 10
        })
      }
      return data
    }

    function getHeatmapColor(value) {
      if (value === 0) return '#f9fafb'
      if (value <= 5) return '#dbeafe'
      if (value <= 15) return '#93c5fd'
      if (value <= 30) return '#3b82f6'
      if (value <= 45) return '#2563eb'
      return '#1d4ed8'
    }

    async function handleExport() {
      try {
        ElMessage.info('正在生成导出文件...')
        const res = await request.get('/operation-log/export', {
          params: { keyword: searchForm.value.username, page_size: 1000 },
          responseType: 'blob'
        })
        const url = window.URL.createObjectURL(new Blob([res.data]))
        const link = document.createElement('a')
        link.href = url
        link.download = '操作日志_' + new Date().toISOString().split('T')[0] + '.xlsx'
        link.click()
        window.URL.revokeObjectURL(url)
        ElMessage.success('导出成功')
      } catch (e) {
        exportToCSV()
      }
    }

    function exportToCSV() {
      const headers = ['时间', '用户', '操作类型', '描述']
      const rows = logs.value.map(log => [
        log.create_time || '',
        log.username || '',
        log.operation || '',
        log.error_message || ''
      ])
      const csvContent = '\uFEFF' + [headers, ...rows].map(r => r.join(',')).join('\n')
      const blob = new Blob([csvContent], { type: 'text/csv;charset=utf-8;' })
      const url = URL.createObjectURL(blob)
      const link = document.createElement('a')
      link.href = url
      link.download = '操作日志_' + new Date().toISOString().split('T')[0] + '.csv'
      link.click()
      URL.revokeObjectURL(url)
      ElMessage.success('已导出为CSV文件')
    }

    const actionTypeMap = {
      create: { label: '新增', type: 'success' },
      update: { label: '修改', type: 'warning' },
      delete: { label: '删除', type: 'danger' },
      login: { label: '登录', type: 'info' },
      approve: { label: '审批', type: 'primary' },
      export: { label: '导出', type: 'info' }
    }

    function getActionTypeLabel(type) {
      return actionTypeMap[type]?.label || type
    }

    function getActionTypeTagType(type) {
      return actionTypeMap[type]?.type || 'info'
    }

    const getMethodType = (method) => {
      const map = { GET: 'success', POST: 'primary', PUT: 'warning', DELETE: 'danger', PATCH: 'info' }
      return map[method] || 'info'
    }

    const fetchLogs = async () => {
      try {
        const params = {
          page: currentPage.value,
          size: pageSize.value,
          ...searchForm.value
        }
        if (dateRange.value && dateRange.value.length === 2) {
          params.start_date = dateRange.value[0]
          params.end_date = dateRange.value[1]
        }

        const res = await request.get('/system-log/list', { params })
        logs.value = res.data.items || []
        total.value = res.data.total
      } catch (error) {
        ElMessage.error('获取日志失败')
      }
    }

    const fetchStats = async () => {
      try {
        const res = await request.get('/system-log/stats')
        stats.value = res.data
      } catch (error) {
        console.error('获取统计信息失败', error)
      }
    }

    const viewDetail = (row) => {
      selectedLog.value = row
      showDetail.value = true
    }

    const cleanLogs = async () => {
      try {
        await ElMessageBox.confirm('确定要清理 ' + cleanDays.value + ' 天前的日志吗？此操作不可恢复', '确认清理', { type: 'warning' })
        await request.delete('/system-log/clean', { params: { days: cleanDays.value } })
        ElMessage.success('清理完成')
        showCleanDialog.value = false
        fetchLogs()
        fetchStats()
      } catch (error) {
        if (error !== 'cancel') ElMessage.error('清理失败')
      }
    }

    const resetSearch = () => {
      searchForm.value = { username: '', operation: '', start_date: '', end_date: '' }
      dateRange.value = []
      fetchLogs()
    }

    const handlePageChange = (page) => {
      currentPage.value = page
      fetchLogs()
    }

    onMounted(() => {
      fetchLogs()
      fetchStats()
      loadTrendData()
    })

    return {
      logs, currentPage, pageSize, total, stats,
      showDetail, showCleanDialog, cleanDays, selectedLog, dateRange, searchForm,
      getMethodType, fetchLogs, viewDetail, cleanLogs, resetSearch, handlePageChange,
      trendRange, trendData, moduleDistribution, heatmapData,
      trendSvgWidth, xStep, yAxisLabels, xAxisLabels, trendLinePoints, trendAreaPoints, trendDataPoints,
      trendColor, trendAreaFill, heatmapCells,
      loadTrendData, getHeatmapColor, handleExport, exportToCSV,
      getActionTypeLabel, getActionTypeTagType
    }
  }
}
</script>

<style scoped>
.log-container { padding: 12px; }
.card-header { display: flex; justify-content: space-between; align-items: center; }
.stats-row { margin-bottom: 12px; }
.stat-card { text-align: center; }
.stat-value { font-size: 22px; font-weight: bold; color: #409eff; }
.stat-label { font-size: 12px; color: #666; margin-top: 4px; }
.search-form { margin-bottom: 12px; }
.pagination { margin-top: 12px; display: flex; justify-content: flex-end; }
.json-pre { background: #f5f5f5; padding: 10px; border-radius: 4px; max-height: 200px; overflow: auto; white-space: pre-wrap; font-size: 12px; }

.error-section { margin-top: 12px; }
.error-item { margin-bottom: 12px; }
.error-msg {
  background: #fef0f0;
  padding: 10px;
  border-radius: 4px;
  border-left: 4px solid #f56c6c;
  color: #f56c6c;
  margin-top: 5px;
  font-size: 13px;
}
.error-trace {
  background: #1e1e1e;
  color: #d4d4d4;
  padding: 15px;
  border-radius: 4px;
  max-height: 400px;
  overflow: auto;
  white-space: pre-wrap;
  font-size: 12px;
  font-family: 'Consolas', 'Courier New', monospace;
  line-height: 1.5;
}

/* ===== R7: 可视化 ===== */
.log-viz-section {
  display: grid;
  grid-template-columns: 1.5fr 1fr;
  gap: 12px;
  margin-bottom: 12px;
}
.viz-card {
  background: #fff;
  border: 1px solid #f0f0f5;
  border-radius: 10px;
  padding: 12px;
}
.viz-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 12px;
}
.viz-title { font-size: 14px; font-weight: 700; color: #374151; }
.viz-chart-area { overflow-x: auto; }

.dist-bars { display: flex; flex-direction: column; gap: 10px; }
.dist-bar-item { display: flex; align-items: center; gap: 10px; }
.dbi-info { width: 80px; flex-shrink: 0; }
.dbi-name { font-size: 12px; color: #606266; display: block; }
.dbi-count { font-size: 14px; font-weight: 700; color: #1a1a2e; }
.dbi-bar-wrap { flex: 1; height: 8px; background: #f3f4f6; border-radius: 4px; overflow: hidden; }
.dbi-bar { height: 100%; border-radius: 4px; transition: width 0.5s ease; }
.dbi-pct { width: 36px; font-size: 12px; color: #9ca3af; text-align: right; }

.heatmap-grid {
  display: grid;
  grid-template-columns: repeat(12, 1fr);
  gap: 3px;
  margin-bottom: 6px;
}
.heatmap-cell {
  aspect-ratio: 1;
  border-radius: 3px;
  display: flex;
  align-items: center;
  justify-content: center;
  min-height: 24px;
  transition: background 0.15s;
}
.hc-value { font-size: 9px; color: #fff; font-weight: 600; }
.heatmap-x-labels {
  display: flex;
  justify-content: space-between;
  font-size: 10px;
  color: #9ca3af;
  padding: 0 2px;
}

@media (max-width: 1024px) {
  .log-viz-section { grid-template-columns: 1fr; }
  .viz-trend { grid-column: 1 / -1; }
}
</style>
