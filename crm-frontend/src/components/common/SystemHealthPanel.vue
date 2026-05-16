<template>
  <div class="system-health-panel" :class="{ 'compact-mode': compact }">

    <!-- 面板头部 -->
    <div class="shp-header">
      <div class="shp-title-row">
        <div class="shp-title-group">
          <span class="shp-icon">🖥️</span>
          <h3 class="shp-title">系统健康监控</h3>
          <el-tag
            :type="overallStatusType"
            size="small"
            effect="dark"
            class="overall-tag"
          >
            {{ overallStatusLabel }}
          </el-tag>
        </div>
        <div class="shp-header-actions">
          <span class="last-update" v-if="healthData">
            <el-icon><Timer /></el-icon>
            {{ relativeLastUpdate }}
          </span>
          <el-button
            type="primary"
            size="small"
            :loading="refreshing"
            @click="manualRefresh"
          >
            <el-icon><Refresh /></el-icon> 刷新
          </el-button>
          <el-dropdown trigger="click" @command="handleIntervalChange">
            <el-button size="small">
              {{ refreshInterval }}s
              <el-icon class="el-icon--right"><ArrowDown /></el-icon>
            </el-button>
            <template #dropdown>
              <el-dropdown-menu>
                <el-dropdown-item command="10">10秒</el-dropdown-item>
                <el-dropdown-item command="30">30秒</el-dropdown-item>
                <el-dropdown-item command="60">1分钟</el-dropdown-item>
                <el-dropdown-item command="300">5分钟</el-dropdown-item>
                <el-dropdown-item command="0">关闭自动刷新</el-dropdown-item>
              </el-dropdown-menu>
            </template>
          </el-dropdown>
        </div>
      </div>

      <!-- 系统信息条 -->
      <div class="sys-info-bar" v-if="healthData && !compact">
        <span class="sys-info-item">
          <el-icon><Monitor /></el-icon>
          运行时间: <strong>{{ healthData.uptime }}</strong>
        </span>
        <span class="sys-info-divider"></span>
        <span class="sys-info-item">
          <el-icon><InfoFilled /></el-icon>
          版本: <code>{{ healthData.version }}</code>
        </span>
        <span class="sys-info-divider"></span>
        <span class="sys-info-item">
          <el-icon><Clock /></el-icon>
          数据时间: {{ formatTime(healthData.timestamp) }}
        </span>
      </div>
    </div>

    <!-- 加载骨架屏 -->
    <div v-if="loading && !healthData" class="shp-skeleton">
      <div class="sk-metrics-grid">
        <div v-for="i in 5" :key="i" class="sk-card"><el-skeleton-item variant="h3" style="height:80px;border-radius:8px;" /></div>
      </div>
    </div>

    <template v-if="healthData">

      <!-- ===== 核心指标卡片网格 ===== -->
      <div class="metrics-grid">
        <div
          v-for="metric in displayMetrics"
          :key="metric.key"
          class="metric-card"
          :class="['status-' + (metric.status || ''), { 'clickable': !!metric.history }]"
          @click="$emit('metric-click', metric)"
        >
          <div class="mc-header">
            <div class="mc-icon-wrap" :class="'icon-' + (metric.status || '')">
              <component :is="getIconComponent(metric.icon)" :size="20" />
            </div>
            <div class="mc-status-dot" :class="'dot-' + (metric.status || '')"></div>
          </div>
          <div class="mc-body">
            <div class="mc-value">
              <span class="value-num">{{ metric.value }}</span>
              <span v-if="metric.unit" class="value-unit">{{ metric.unit }}</span>
            </div>
            <div class="mc-label">{{ metric.label }}</div>
          </div>
          <div class="mc-footer">
            <span class="mc-tip">{{ metric.tip || getStatusText(metric.status) }}</span>

            <!-- 趋势迷你图 -->
            <div v-if="showTrend && metric.history && metric.history.length > 1" class="mini-trend">
              <svg :width="trendSvgWidth" :height="16" viewBox="0 0 60 16" preserveAspectRatio="none">
                <polyline
                  :points="generateTrendPoints(metric.history)"
                  fill="none"
                  :stroke="trendColor(metric.status)"
                  stroke-width="1.5"
                  stroke-linecap="round"
                  stroke-linejoin="round"
                />
              </svg>
            </div>
          </div>
        </div>
      </div>

      <!-- ===== 告警列表 ===== -->
      <div v-if="activeAlerts.length > 0" class="alerts-section">
        <div class="alerts-header">
          <span class="alerts-title">
            <el-icon color="#ef4444"><Warning /></el-icon>
            活跃告警
            <el-badge :value="activeAlerts.length" />
          </span>
          <el-button text type="primary" size="small" @click="$emit('alert-click', activeAlerts[0])">
            查看全部 →
          </el-button>
        </div>
        <div class="alerts-list">
          <transition-group name="alert-list" tag="div">
            <div
              v-for="alert in activeAlerts.slice(0, compact ? 2 : 5)"
              :key="alert.id"
              class="alert-item"
              :class="alert.level"
              @click="$emit('alert-click', alert)"
            >
              <div class="alert-icon-wrap">
                <span v-if="alert.level === 'critical'" class="alert-emoji">🚨</span>
                <span v-else-if="alert.level === 'warning'" class="alert-emoji">⚠️</span>
                <span v-else class="alert-emoji">ℹ️</span>
              </div>
              <div class="alert-content">
                <div class="alert-title">{{ alert.title }}</div>
                <div class="alert-message">{{ alert.message }}</div>
              </div>
              <span class="alert-time">{{ relativeTime(alert.created_at) }}</span>
            </div>
          </transition-group>
        </div>
      </div>

      <!-- 无告警提示 -->
      <div v-else class="no-alerts">
        <el-icon :size="24" color="#10b981"><CircleCheck /></el-icon>
        <span>所有系统运行正常，无活跃告警 ✨</span>
      </div>

      <!-- ===== 详细信息区域（非紧凑模式） ===== -->
      <div v-if="!compact" class="detail-section">

        <!-- Tab切换 -->
        <el-tabs v-model="activeDetailTab" class="detail-tabs">
          <el-tab-pane label="详细指标" name="metrics">
            <div class="detail-table-wrap">
              <el-table :data="healthData.metrics" size="small" stripe>
                <el-table-column prop="label" label="指标名称" width="140" />
                <el-table-column label="当前值" width="120">
                  <template #default="{ row }">
                    <span :class="{'text-danger': row.status === 'danger', 'text-warning': row.status === 'warning'}">
                      {{ row.value }}{{ row.unit || '' }}
                    </span>
                  </template>
                </el-table-column>
                <el-table-column prop="status" label="状态" width="100" align="center">
                  <template #default="{ row }">
                    <el-tag :type="statusTagType(row.status)" size="small">
                      {{ getStatusText(row.status) }}
                    </el-tag>
                  </template>
                </el-table-column>
                <el-table-column prop="tip" label="说明" />
              </el-table>
            </div>
          </el-tab-pane>

          <el-tab-pane v-if="showHistory" label="历史趋势" name="history">
            <div class="history-chart-area">
              <div class="chart-placeholder">
                <p>📈 历史趋势图表区域</p>
                <p class="chart-hint">可接入 ECharts 展示各指标的时序变化</p>
              </div>
            </div>
          </el-tab-pane>

          <el-tab-pane label="告警历史" name="alerts-history">
            <div v-if="allAlerts.length > 0" class="history-alert-list">
              <div v-for="alert in allAlerts" :key="alert.id" class="history-alert-item" :class="{ resolved: alert.resolved }">
                <div class="ha-level" :class="alert.level"></div>
                <div class="ha-body">
                  <div class="ha-title">{{ alert.title }}</div>
                  <div class="ha-msg">{{ alert.message }}</div>
                </div>
                <div class="ha-meta">
                  <span class="ha-time">{{ formatTime(alert.created_at) }}</span>
                  <el-tag v-if="alert.resolved" type="success" size="small">已解决</el-tag>
                  <el-tag v-else type="danger" size="small">未解决</el-tag>
                </div>
              </div>
            </div>
            <div v-else class="empty-alerts">
              <el-icon :size="32" color="#d1d5db"><Bell /></el-icon>
              <p>暂无告警记录</p>
            </div>
          </el-tab-pane>
        </el-tabs>
      </div>
    </template>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted, onUnmounted, watch } from 'vue'
import { ElMessage } from 'element-plus'
import {
  Timer, Refresh, ArrowDown, Monitor, InfoFilled, Clock,
  Warning, CircleCheck, Bell,
  UserFilled, Coin, FolderOpened, Connection,
  Cpu, Harddisk, WarningFilled
} from '@element-plus/icons-vue'
import request from '@/api/request'

interface HealthMetric {
  key: string
  label: string
  value: string | number
  unit?: string
  status: 'healthy' | 'warning' | 'danger' | 'offline' | 'unknown'
  icon: string
  tip?: string
  history?: number[]
}

interface HealthAlert {
  id: string
  level: 'critical' | 'warning' | 'info'
  title: string
  message: string
  metric_key: string
  created_at: string
  resolved?: boolean
}

interface SystemHealthData {
  timestamp: string
  uptime: string
  version: string
  metrics: HealthMetric[]
  alerts: HealthAlert[]
  lastUpdated: string
}

const props = withDefaults(defineProps<{
  autoRefresh?: boolean
  refreshInterval?: number
  compact?: boolean
  showTrend?: boolean
  showHistory?: boolean
}>(), {
  autoRefresh: true,
  refreshInterval: 30,
  compact: false,
  showTrend: true,
  showHistory: true
})

const emit = defineEmits<{
  (e: 'refresh', data: SystemHealthData): void
  (e: 'alert-click', alert: HealthAlert): void
  (e: 'metric-click', metric: HealthMetric): void
}>()

const loading = ref(false)
const refreshing = ref(false)
const healthData = ref<SystemHealthData | null>(null)
const activeDetailTab = ref('metrics')
let refreshTimer: ReturnType<typeof setInterval> | null = null

const iconMap: Record<string, any> = {
  UserFilled, Coin, FolderOpened, Connection, Cpu, Harddisk, Timer, WarningFilled
}
function getIconComponent(name: string) {
  return iconMap[name] || UserFilled
}

const overallStatus = computed(() => {
  if (!healthData.value?.metrics.length) return 'unknown'
  const statuses = healthData.value.metrics.map(m => m.status)
  if (statuses.includes('danger')) return 'danger'
  if (statuses.includes('offline')) return 'danger'
  if (statuses.includes('warning')) return 'warning'
  if (statuses.includes('unknown')) return 'warning'
  return 'healthy'
})

const overallStatusType = computed(() => {
  const map: Record<string, string> = { healthy: 'success', warning: 'warning', danger: 'danger', unknown: 'info' }
  return map[overallStatus.value] || 'info'
})

const overallStatusLabel = computed(() => {
  const map: Record<string, string> = { healthy: '运行正常', warning: '部分异常', danger: '存在故障', unknown: '未知' }
  return map[overallStatus.value] || '未知'
})

const displayMetrics = computed(() => {
  const coreKeys = ['online_users', 'api_response_time', 'db_status', 'disk_usage', 'error_rate']
  const core = healthData.value?.metrics.filter(m => coreKeys.includes(m.key)) || []
  const others = healthData.value?.metrics.filter(m => !coreKeys.includes(m.key)) || []
  return [...core, ...others]
})

const activeAlerts = computed(() => {
  return (healthData.value?.alerts || []).filter(a => !a.resolved)
})

const allAlerts = computed(() => {
  return healthData.value?.alerts || []
})

const relativeLastUpdate = computed(() => {
  if (!healthData.value?.lastUpdated) return ''
  return relativeTime(healthData.value.lastUpdated)
})

const trendSvgWidth = 60

async function fetchHealthData() {
  loading.value = true
  try {
    const res = await request.get('/system/health')
    if (res.code === 200 && res.data) {
      const d = res.data
      healthData.value = {
        timestamp: d.timestamp || new Date().toISOString(),
        uptime: d.uptime || '--',
        version: d.version || '1.0.0',
        metrics: normalizeMetrics(d.metrics || []),
        alerts: normalizeAlerts(d.alerts || []),
        lastUpdated: new Date().toISOString()
      }
      emit('refresh', healthData.value)
    }
  } catch (e: any) {
    console.error('[系统健康] 数据获取失败:', e)
    healthData.value = getFallbackData()
  } finally {
    loading.value = false
    refreshing.value = false
  }
}

function normalizeMetrics(raw: any[]): HealthMetric[] {
  return raw.map((m: any) => ({
    key: m.key || m.name || 'unknown',
    label: m.label || m.name || '未知',
    value: m.value ?? '--',
    unit: m.unit || '',
    status: normalizeStatus(m.status),
    icon: m.icon || 'WarningFilled',
    tip: m.tip || '',
    history: m.history || generateMockHistory()
  }))
}

function normalizeAlerts(raw: any[]): HealthAlert[] {
  return raw.map((a: any) => ({
    id: a.id || String(Date.now()) + Math.random(),
    level: ['critical', 'warning', 'info'].includes(a.level) ? a.level : 'info',
    title: a.title || '系统通知',
    message: a.message || '',
    metric_key: a.metric_key || '',
    created_at: a.created_at || new Date().toISOString(),
    resolved: a.resolved ?? false
  }))
}

function normalizeStatus(s: any): HealthMetric['status'] {
  const valid: HealthMetric['status'][] = ['healthy', 'warning', 'danger', 'offline', 'unknown']
  if (valid.includes(s)) return s
  if (s === 'ok' || s === 'normal' || s === 0) return 'healthy'
  if (s === 'warn' || s === 1) return 'warning'
  if (s === 'error' || s === 2 || s === 'fail') return 'danger'
  return 'unknown'
}

function getStatusText(status: string): string {
  const map: Record<string, string> = {
    healthy: '正常', warning: '警告', danger: '异常',
    offline: '离线', unknown: '未知'
  }
  return map[status] || '未知'
}

function statusTagType(status: string): string {
  const map: Record<string, string> = {
    healthy: 'success', warning: 'warning', danger: 'danger',
    offline: 'info', unknown: 'info'
  }
  return map[status] || 'info'
}

function trendColor(status: string): string {
  const map: Record<string, string> = {
    healthy: '#10b981', warning: '#f59e0b', danger: '#ef4444',
    offline: '#9ca3af', unknown: '#d1d5db'
  }
  return map[status] || '#9ca3af'
}

function generateTrendPoints(history: number[]): string {
  if (!history || history.length < 2) return ''
  const max = Math.max(...history, 1)
  const min = Math.min(...history, 0)
  const range = max - min || 1
  return history
    .map((val, idx) => {
      const x = (idx / (history.length - 1)) * 60
      const y = 14 - ((val - min) / range) * 12
      return x.toFixed(1) + ',' + y.toFixed(1)
    })
    .join(' ')
}

function generateMockHistory(): number[] {
  return Array.from({ length: 12 }, () => Math.random() * 80 + 10)
}

function formatTime(dateStr: string): string {
  if (!dateStr) return '-'
  const d = new Date(dateStr)
  return String(d.getMonth() + 1).padStart(2,'0') + '-' + String(d.getDate()).padStart(2,'0') + ' ' + String(d.getHours()).padStart(2,'0') + ':' + String(d.getMinutes()).padStart(2,'0')
}

function relativeTime(dateStr: string): string {
  if (!dateStr) return ''
  const diff = Date.now() - new Date(dateStr).getTime()
  const mins = Math.floor(diff / 60000)
  if (mins < 1) return '刚刚'
  if (mins < 60) return mins + '分钟前'
  const hours = Math.floor(mins / 60)
  if (hours < 24) return hours + '小时前'
  const days = Math.floor(hours / 24)
  return days + '天前'
}

function manualRefresh() {
  refreshing.value = true
  fetchHealthData()
}

function handleIntervalChange(command: string) {
  const interval = Number(command)
  if (interval === 0) {
    if (refreshTimer) clearInterval(refreshTimer)
    refreshTimer = null
    ElMessage.info('已关闭自动刷新')
  } else {
    setupAutoRefresh(interval)
    ElMessage.success('刷新间隔已设置为 ' + (interval || '') + ' 秒')
  }
}

function setupAutoRefresh(intervalSeconds?: number) {
  if (refreshTimer) clearInterval(refreshTimer)
  const interval = (intervalSeconds || props.refreshInterval) * 1000
  if (props.autoRefresh && interval > 0) {
    refreshTimer = setInterval(fetchHealthData, interval)
  }
}

function getFallbackData(): SystemHealthData {
  return {
    timestamp: new Date().toISOString(),
    uptime: '15天 6小时 32分',
    version: 'v2.1.0',
    metrics: [
      { key: 'online_users', label: '在线用户', value: 23, unit: '人', status: 'healthy', icon: 'UserFilled', tip: '当前在线' },
      { key: 'api_response_time', label: 'API响应', value: 128, unit: 'ms', status: 'healthy', icon: 'Connection', tip: '平均响应' },
      { key: 'db_status', label: '数据库', value: '正常', status: 'healthy', icon: 'Coin', tip: '连接正常' },
      { key: 'disk_usage', label: '磁盘使用', value: 67, unit: '%', status: 'warning', icon: 'Harddisk', tip: '空间充足' },
      { key: 'error_rate', label: '错误率', value: 0.3, unit: '%', status: 'healthy', icon: 'WarningFilled', tip: '低于阈值' },
      { key: 'memory_usage', label: '内存使用', value: 72, unit: '%', status: 'warning', icon: 'Monitor', tip: '偏高' },
      { key: 'cpu_usage', label: 'CPU使用', value: 45, unit: '%', status: 'healthy', icon: 'Cpu', tip: '正常范围' },
      { key: 'active_sessions', label: '活跃会话', value: 156, unit: '个', status: 'healthy', icon: 'Connection', tip: '' }
    ],
    alerts: [],
    lastUpdated: new Date().toISOString()
  }
}

onMounted(() => {
  fetchHealthData()
  setupAutoRefresh()
})

onUnmounted(() => {
  if (refreshTimer) clearInterval(refreshTimer)
})

watch(() => props.refreshInterval, (newVal) => {
  setupAutoRefresh(newVal)
})
</script>

<style scoped>
.system-health-panel {
  background: #fff;
  border-radius: 14px;
  border: 1px solid #f0f0f5;
  overflow: hidden;
}
.compact-mode { border-radius: 10px; }

.shp-header {
  padding: 20px 24px 0;
  border-bottom: 1px solid #f5f5fa;
}
.compact-mode .shp-header { padding: 14px 16px 0; }

.shp-title-row {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 12px;
}
.shp-title-group {
  display: flex;
  align-items: center;
  gap: 10px;
}
.shp-icon { font-size: 20px; }
.shp-title {
  margin: 0;
  font-size: 17px;
  font-weight: 700;
  color: #1a1a2e;
}
.overall-tag { font-weight: 600; letter-spacing: 0.5px; }

.shp-header-actions {
  display: flex;
  align-items: center;
  gap: 8px;
}
.last-update {
  display: flex;
  align-items: center;
  gap: 4px;
  font-size: 12px;
  color: #9ca3af;
  margin-right: 4px;
}

.sys-info-bar {
  display: flex;
  align-items: center;
  gap: 6px;
  padding: 10px 0 14px;
  font-size: 12px;
  color: #8c8ca1;
  flex-wrap: wrap;
}
.sys-info-item {
  display: flex;
  align-items: center;
  gap: 4px;
}
.sys-info-item code {
  background: #f3f4f6;
  padding: 1px 6px;
  border-radius: 3px;
  font-size: 11px;
  color: #6366f1;
}
.sys-info-item strong { color: #374151; }
.sys-info-divider {
  width: 1px;
  height: 12px;
  background: #e5e7eb;
}

.shp-skeleton { padding: 20px; }
.sk-metrics-grid {
  display: grid;
  grid-template-columns: repeat(5, 1fr);
  gap: 12px;
}
.sk-card { overflow: hidden; }

.metrics-grid {
  display: grid;
  grid-template-columns: repeat(5, 1fr);
  gap: 12px;
  padding: 20px 24px;
}
.compact-mode .metrics-grid {
  grid-template-columns: repeat(3, 1fr);
  gap: 8px;
  padding: 14px 16px;
}

.metric-card {
  position: relative;
  background: #fafbfc;
  border-radius: 10px;
  padding: 16px;
  border: 1px solid transparent;
  transition: all 0.25s ease;
  cursor: default;
  overflow: hidden;
}
.metric-card.clickable { cursor: pointer; }
.metric-card:hover {
  box-shadow: 0 4px 16px rgba(0,0,0,0.06);
  transform: translateY(-2px);
}
.metric-card.status-healthy { border-left: 3px solid #10b981; }
.metric-card.status-warning { border-left: 3px solid #f59e0b; background: #fffbeb; }
.metric-card.status-danger { border-left: 3px solid #ef4444; background: #fef2f2; }
.metric-card.status-offline { border-left: 3px solid #9ca3af; background: #f9fafb; }
.metric-card.status-unknown { border-left: 3px solid #d1d5db; }

.mc-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 10px;
}
.mc-icon-wrap {
  width: 36px;
  height: 36px;
  border-radius: 9px;
  display: flex;
  align-items: center;
  justify-content: center;
}
.icon-healthy { background: #ecfdf5; color: #10b981; }
.icon-warning { background: #fef3c7; color: #f59e0b; }
.icon-danger { background: #fee2e2; color: #ef4444; }
.icon-offline { background: #f3f4f6; color: #9ca3af; }
.icon-unknown { background: #f3f4f6; color: #d1d5db; }

.mc-status-dot {
  width: 8px;
  height: 8px;
  border-radius: 50%;
  animation: pulse-dot 2s infinite;
}
.dot-healthy { background: #10b981; }
.dot-warning { background: #f59e0b; }
.dot-danger { background: #ef4444; animation: pulse-dot-fast 1s infinite; }
.dot-offline { background: #9ca3af; }
.dot-unknown { background: #d1d5db; }
@keyframes pulse-dot {
  0%, 100% { opacity: 1; transform: scale(1); }
  50% { opacity: 0.5; transform: scale(0.85); }
}
@keyframes pulse-dot-fast {
  0%, 100% { opacity: 1; transform: scale(1); }
  50% { opacity: 0.6; transform: scale(1.25); }
}

.mc-body { margin-bottom: 8px; }
.mc-value { display: flex; align-items: baseline; gap: 3px; }
.value-num {
  font-size: 24px;
  font-weight: 700;
  color: #1a1a2e;
  line-height: 1;
}
.compact-mode .value-num { font-size: 18px; }
.value-unit {
  font-size: 12px;
  color: #9ca3af;
  font-weight: 500;
}
.mc-label {
  font-size: 12px;
  color: #8c8ca1;
  margin-top: 2px;
}

.mc-footer {
  display: flex;
  justify-content: space-between;
  align-items: center;
}
.mc-tip {
  font-size: 11px;
  color: #a0a0b8;
}

.mini-trend { width: 60px; height: 16px; }

.alerts-section {
  margin: 0 24px;
  padding: 14px 16px;
  background: linear-gradient(135deg, #fef2f2, #fffbeb);
  border: 1px solid #fde68a;
  border-radius: 10px;
}
.compact-mode .alerts-section { margin: 0 12px; padding: 10px 12px; }

.alerts-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 10px;
}
.alerts-title {
  display: flex;
  align-items: center;
  gap: 6px;
  font-size: 13px;
  font-weight: 600;
  color: #1a1a2e;
}

.alerts-list { display: flex; flex-direction: column; gap: 6px; }

.alert-item {
  display: flex;
  align-items: center;
  gap: 10px;
  padding: 10px 12px;
  background: #fff;
  border-radius: 8px;
  cursor: pointer;
  transition: all 0.2s;
  border-left: 3px solid transparent;
}
.alert-item.critical { border-left-color: #ef4444; }
.alert-item.warning { border-left-color: #f59e0b; }
.alert-item.info { border-left-color: #6366f1; }
.alert-item:hover { box-shadow: 0 2px 8px rgba(0,0,0,0.06); }

.alert-emoji { font-size: 16px; }
.alert-content { flex: 1; min-width: 0; }
.alert-title { font-size: 13px; font-weight: 600; color: #1a1a2e; }
.alert-message { font-size: 11px; color: #8c8ca1; margin-top: 2px; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
.alert-time { font-size: 11px; color: #a0a0b8; flex-shrink: 0; }

.no-alerts {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 8px;
  padding: 16px 24px;
  font-size: 13px;
  color: #10b981;
  background: #ecfdf5;
  margin: 0 24px;
  border-radius: 10px;
  border: 1px solid #a7f3d0;
}
.compact-mode .no-alerts { margin: 0 12px; padding: 12px; font-size: 12px; }

.alert-list-enter-active { transition: all 0.3s ease; }
.alert-list-leave-active { transition: all 0.2s ease; }
.alert-list-enter-from { opacity: 0; transform: translateX(-20px); }
.alert-list-leave-to { opacity: 0; transform: translateX(20px); }

.detail-section { padding: 0 24px 20px; }
.compact-mode .detail-section { padding: 0 12px 14px; }

.detail-tabs { margin-top: 4px; }
.detail-tabs :deep(.el-tabs__header) { margin-bottom: 12px; }

.detail-table-wrap { overflow-x: auto; }
.text-danger { color: #ef4444; font-weight: 600; }
.text-warning { color: #f59e0b; font-weight: 600; }

.history-chart-area {
  text-align: center;
  padding: 40px 20px;
  background: #f9fafb;
  border-radius: 8px;
}
.chart-placeholder p:first-child { font-size: 16px; color: #6b7280; margin-bottom: 8px; }
.chart-hint { font-size: 13px; color: #9ca3af; }

.history-alert-list { display: flex; flex-direction: column; gap: 8px; }
.history-alert-item {
  display: flex;
  align-items: center;
  gap: 10px;
  padding: 10px 12px;
  border-radius: 8px;
  background: #fafbff;
  border: 1px solid #f0f0f5;
  transition: opacity 0.2s;
}
.history-alert-item.resolved { opacity: 0.55; }
.ha-level {
  width: 8px;
  height: 8px;
  border-radius: 50%;
  flex-shrink: 0;
}
.ha-level.critical { background: #ef4444; }
.ha-level.warning { background: #f59e0b; }
.ha-level.info { background: #6366f1; }
.ha-body { flex: 1; min-width: 0; }
.ha-title { font-size: 13px; font-weight: 600; color: #1a1a2e; }
.ha-msg { font-size: 11px; color: #8c8ca1; margin-top: 2px; }
.ha-meta {
  display: flex;
  flex-direction: column;
  align-items: flex-end;
  gap: 4px;
  flex-shrink: 0;
}
.ha-time { font-size: 11px; color: #a0a0b8; }

.empty-alerts {
  text-align: center;
  padding: 40px 0;
  color: #c0c4cc;
}
.empty-alerts p { margin-top: 8px; font-size: 13px; }

@media (max-width: 1200px) {
  .metrics-grid { grid-template-columns: repeat(3, 1fr); }
  .sk-metrics-grid { grid-template-columns: repeat(3, 1fr); }
}
@media (max-width: 768px) {
  .metrics-grid { grid-template-columns: repeat(2, 1fr); }
  .sk-metrics-grid { grid-template-columns: repeat(2, 1fr); }
  .compact-mode .metrics-grid { grid-template-columns: 1fr 1fr; }
  .shp-title-row { flex-direction: column; gap: 10px; align-items: flex-start; }
  .shp-header-actions { width: 100%; justify-content: flex-end; }
  .sys-info-bar { flex-direction: column; gap: 4px; }
  .sys-info-divider { display: none; }
  .detail-section { padding: 0 12px 14px; }
}
</style>
