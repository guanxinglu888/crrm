<template>
  <div class="team-workload-panel">
    <!-- 面板头部 -->
    <div class="twp-header">
      <div class="twp-title-row">
        <div class="twp-title-group">
          <span class="twp-icon">👥</span>
          <h3 class="twp-title">团队工作负载</h3>
        </div>
        <div class="twp-status-bar">
          <span v-for="s in statusSummary" :key="s.status" class="status-item">
            <span class="dot" :class="'dot-' + s.status"></span>
            {{ s.label }}: <strong>{{ s.count }}</strong>
          </span>
        </div>
      </div>
    </div>

    <!-- 成员卡片网格 -->
    <div class="twp-grid" v-loading="loading">
      <div
        v-for="member in displayMembers"
        :key="member.user_id"
        class="member-card"
        :class="['status-' + member.status, { 'overloaded': member.workload_score > 80 }]"
        @click="$emit('member-click', member)"
      >
        <!-- 头部：头像 + 姓名 + 部门 + 状态指示 -->
        <div class="mc-header">
          <div class="mc-avatar" :style="{ background: getAvatarColor(member.user_name) }">
            {{ member.user_name.charAt(0) }}
          </div>
          <div class="mc-info">
            <div class="mc-name">{{ member.user_name }}</div>
            <div class="mc-dept">{{ member.department }}</div>
          </div>
          <div class="mc-status-indicator" :class="'si-' + member.status"></div>
        </div>

        <!-- 负载进度条 -->
        <div class="mc-workload-bar-wrap">
          <div class="mc-workload-label">
            <span>负载</span>
            <span class="wl-score" :class="getWorkloadClass(member.workload_score)">
              {{ member.workload_score }}%
            </span>
          </div>
          <div class="mc-workload-bar">
            <div
              class="mc-workload-fill"
              :style="{ width: member.workload_score + '%', background: getWorkloadColor(member.workload_score) }"
            ></div>
          </div>
        </div>

        <!-- 指标网格 2x3 -->
        <div class="mc-metrics">
          <div class="metric-cell">
            <span class="metric-num" :class="{ 'text-danger': member.todos_urgent > 0 }">{{ member.todos_today }}</span>
            <span class="metric-label">待办</span>
          </div>
          <div class="metric-cell">
            <span class="metric-num urgent-num" v-if="member.todos_urgent > 0">{{ member.todos_urgent }}</span>
            <span class="metric-num" v-else>-</span>
            <span class="metric-label">紧急</span>
          </div>
          <div class="metric-cell">
            <span class="metric-num">{{ member.followups_due }}</span>
            <span class="metric-label">回访</span>
          </div>
          <div class="metric-cell">
            <span class="metric-num">{{ member.opportunities_active }}</span>
            <span class="metric-label">商机</span>
          </div>
          <div class="metric-cell">
            <span class="metric-num">{{ member.quotations_pending }}</span>
            <span class="metric-label">报价</span>
          </div>
          <div class="metric-cell">
            <span class="metric-num">{{ member.contracts_unsigned }}</span>
            <span class="metric-label">合同</span>
          </div>
        </div>

        <!-- 周趋势迷你热力条 -->
        <div v-if="showTrend && member.weekly_trend && member.weekly_trend.length === 7" class="mc-weekly-trend">
          <div
            v-for="(day, idx) in member.weekly_trend"
            :key="idx"
            class="trend-day"
            :title="['周一','周二','周三','周四','周五','周六','周日'][idx] + ': ' + day + '次'"
            :style="{ backgroundColor: getTrendDayColor(day) }"
          ></div>
        </div>

        <!-- 负载过高操作按钮 -->
        <div class="mc-actions" v-if="member.workload_score > 80">
          <el-button type="warning" size="small" text @click.stop="$emit('reassign', member.user_id)">
            ⚠️ 负载过高，建议调配
          </el-button>
        </div>
      </div>

      <!-- 空状态 -->
      <div v-if="!loading && displayMembers.length === 0" class="twp-empty">
        <span class="empty-icon">📋</span>
        <span>暂无团队成员数据</span>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { computed, onMounted } from 'vue'
import request from '@/api/request'

interface MemberWorkload {
  user_id: number
  user_name: string
  avatar?: string
  department: string
  status: 'online' | 'busy' | 'away' | 'offline'
  todos_today: number
  todos_urgent: number
  followups_due: number
  pending_approvals: number
  opportunities_active: number
  quotations_pending: number
  contracts_unsigned: number
  workload_score: number
  weekly_trend: number[]
}

const props = withDefaults(defineProps<{
  members?: MemberWorkload[]
  loading?: boolean
  showTrend?: boolean
}>(), {
  loading: false,
  showTrend: true
})

const emit = defineEmits<{
  (e: 'member-click', member: MemberWorkload): void
  (e: 'reassign', memberId: number): void
}>()

const displayMembers = computed(() => props.members || [])

const statusSummary = computed(() => {
  const m = displayMembers.value
  return [
    { status: 'online', label: '在线', count: m.filter(x => x.status === 'online').length },
    { status: 'busy', label: '忙碌', count: m.filter(x => x.status === 'busy').length },
    { status: 'away', label: '离开', count: m.filter(x => x.status === 'away').length },
    { status: 'offline', label: '离线', count: m.filter(x => x.status === 'offline').length }
  ]
})

function getAvatarColor(name: string): string {
  const colors = ['#6366f1','#ec4899','#10b981','#f59e0b','#ef4444','#8b5cf6','#06b6d4','#84cc16']
  let hash = 0
  for (let i = 0; i < name.length; i++) hash = name.charCodeAt(i) + ((hash << 5) - hash)
  return colors[Math.abs(hash) % colors.length]
}

function getWorkloadClass(score: number): string {
  if (score <= 40) return 'wl-low'
  if (score <= 70) return 'wl-medium'
  return 'wl-high'
}

function getWorkloadColor(score: number): string {
  if (score <= 40) return '#10b981'
  if (score <= 70) return '#f59e0b'
  return '#ef4444'
}

function getTrendDayColor(value: number): string {
  if (value === 0) return '#f3f4f6'
  if (value <= 3) return '#bfdbfe'
  if (value <= 6) return '#93c5fd'
  if (value <= 10) return '#60a5fa'
  return '#3b82f6'
}

async function fetchTeamWorkload() {
  try {
    const res = await request.get('/dashboard/team-workload')
    if (res.code === 200) {
      // 使用API数据，由父组件通过props传入
    }
  } catch (e) {
    /* 团队负载数据加载失败 */
  }
}

onMounted(() => {
  fetchTeamWorkload()
})
</script>

<style scoped>
.team-workload-panel {
  background: #fff;
  border-radius: 14px;
  border: 1px solid #f0f0f5;
  overflow: hidden;
}

/* ====== 头部 ====== */
.twp-header {
  padding: 20px 24px 0;
  border-bottom: 1px solid #f5f5fa;
}
.twp-title-row {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 14px;
  flex-wrap: wrap;
  gap: 8px;
}
.twp-title-group {
  display: flex;
  align-items: center;
  gap: 10px;
}
.twp-icon { font-size: 20px; }
.twp-title {
  margin: 0;
  font-size: 17px;
  font-weight: 700;
  color: #1a1a2e;
}

/* ====== 状态栏 ====== */
.twp-status-bar {
  display: flex;
  align-items: center;
  gap: 16px;
  flex-wrap: wrap;
  padding-bottom: 12px;
}
.status-item {
  display: flex;
  align-items: center;
  gap: 5px;
  font-size: 13px;
  color: #6b7280;
}
.status-item strong {
  color: #374151;
  font-weight: 600;
}
.dot {
  width: 8px;
  height: 8px;
  border-radius: 50%;
  display: inline-block;
  flex-shrink: 0;
}
.dot-online { background: #10b981; box-shadow: 0 0 4px rgba(16,185,129,0.45); }
.dot-busy { background: #3b82f6; box-shadow: 0 0 4px rgba(59,130,246,0.45); }
.dot-away { background: #f59e0b; box-shadow: 0 0 4px rgba(245,158,11,0.45); }
.dot-offline { background: #d1d5db; }

/* ====== 卡片网格 ====== */
.twp-grid {
  display: grid;
  grid-template-columns: repeat(2, 1fr);
  gap: 16px;
  padding: 20px 24px;
  min-height: 120px;
}

/* ====== 成员卡片 ====== */
.member-card {
  position: relative;
  background: #fafbfc;
  border-radius: 12px;
  padding: 18px;
  border: 2px solid transparent;
  cursor: pointer;
  transition: all 0.28s ease;
  overflow: hidden;
}
.member-card:hover {
  box-shadow: 0 6px 24px rgba(0,0,0,0.08);
  transform: translateY(-3px);
  background: #fff;
}

/* 状态边框色 */
.member-card.status-online { border-left-color: #10b981; border-left-width: 3px; }
.member-card.status-busy { border-left-color: #3b82f6; border-left-width: 3px; }
.member-card.status-away { border-left-color: #f59e0b; border-left-width: 3px; }
.member-card.status-offline { border-left-color: #d1d5db; border-left-width: 3px; }

/* 负载过高闪烁动画 */
.member-card.overloaded {
  animation: overload-pulse 2s ease-in-out infinite;
  border-color: rgba(239,68,68,0.35);
}
@keyframes overload-pulse {
  0%, 100% { border-color: rgba(239,68,68,0.15); box-shadow: 0 0 0 0 rgba(239,68,68,0); }
  50% { border-color: rgba(239,68,68,0.55); box-shadow: 0 0 12px 2px rgba(239,68,68,0.18); }
}

/* ====== 卡片头部 ====== */
.mc-header {
  display: flex;
  align-items: center;
  gap: 12px;
  margin-bottom: 14px;
}
.mc-avatar {
  width: 42px;
  height: 42px;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  color: #fff;
  font-size: 17px;
  font-weight: 700;
  flex-shrink: 0;
  letter-spacing: -0.5px;
}
.mc-info { flex: 1; min-width: 0; }
.mc-name {
  font-size: 15px;
  font-weight: 600;
  color: #1a1a2e;
  line-height: 1.3;
}
.mc-dept {
  font-size: 12px;
  color: #9ca3af;
  margin-top: 2px;
}
.mc-status-indicator {
  width: 10px;
  height: 10px;
  border-radius: 50%;
  flex-shrink: 0;
}
.si-online { background: #10b981; box-shadow: 0 0 6px rgba(16,185,129,0.5); }
.si-busy { background: #3b82f6; box-shadow: 0 0 6px rgba(59,130,246,0.5); }
.si-away { background: #f59e0b; box-shadow: 0 0 6px rgba(245,158,11,0.5); }
.si-offline { background: #d1d5db; }

/* ====== 负载条 ====== */
.mc-workload-bar-wrap { margin-bottom: 14px; }
.mc-workload-label {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 6px;
  font-size: 12px;
  color: #6b7280;
}
.wl-score {
  font-weight: 700;
  font-size: 13px;
}
.wl-low { color: #10b981; }
.wl-medium { color: #f59e0b; }
.wl-high { color: #ef4444; }

.mc-workload-bar {
  width: 100%;
  height: 8px;
  background: #f3f4f6;
  border-radius: 4px;
  overflow: hidden;
}
.mc-workload-fill {
  height: 100%;
  border-radius: 4px;
  transition: width 0.5s ease;
}

/* ====== 指标网格 ====== */
.mc-metrics {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 8px;
  margin-bottom: 14px;
}
.metric-cell {
  display: flex;
  flex-direction: column;
  align-items: center;
  padding: 8px 4px;
  background: #fff;
  border-radius: 8px;
  border: 1px solid #f0f0f5;
  transition: background 0.2s;
}
.metric-cell:hover { background: #f9fafb; }

.metric-num {
  font-size: 18px;
  font-weight: 700;
  color: #1a1a2e;
  line-height: 1.2;
}
.metric-num.text-danger { color: #ef4444; }
.urgent-num { animation: urgent-blink 1.5s ease-in-out infinite; }
@keyframes urgent-blink {
  0%, 100% { opacity: 1; }
  50% { opacity: 0.5; }
}
.metric-label {
  font-size: 11px;
  color: #9ca3af;
  margin-top: 3px;
}

/* ====== 周趋势热力条 ====== */
.mc-weekly-trend {
  display: flex;
  align-items: center;
  gap: 4px;
  margin-bottom: 10px;
}
.trend-day {
  width: 100%;
  aspect-ratio: 1;
  border-radius: 4px;
  transition: transform 0.2s, box-shadow 0.2s;
  cursor: default;
  flex: 1;
  max-width: 36px;
}
.trend-day:hover {
  transform: scale(1.2);
  box-shadow: 0 2px 6px rgba(0,0,0,0.12);
  z-index: 1;
}

/* ====== 操作按钮区 ====== */
.mc-actions {
  text-align: center;
  padding-top: 4px;
}

/* ====== 空状态 ====== */
.twp-empty {
  grid-column: 1 / -1;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  gap: 10px;
  padding: 48px 0;
  color: #9ca3af;
  font-size: 14px;
}
.empty-icon { font-size: 36px; }

/* ====== 响应式 ====== */
@media (max-width: 900px) {
  .twp-grid { grid-template-columns: 1fr; }
  .twp-title-row { flex-direction: column; align-items: flex-start; }
  .twp-status-bar { padding-bottom: 8px; }
}
</style>
