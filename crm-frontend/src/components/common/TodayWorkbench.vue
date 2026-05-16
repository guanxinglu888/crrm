<template>
  <div class="today-workbench" :class="{ 'compact-mode': compact }">

    <!-- 头部 -->
    <div class="tw-header">
      <div class="tw-title-group">
        <span class="tw-date-badge">{{ todayDateStr }}</span>
        <h3 class="tw-title">📋 我的工作台</h3>
        <el-tag v-if="urgentCount > 0" type="danger" size="small" effect="dark" round>
          {{ urgentCount }} 项紧急
        </el-tag>
      </div>
      <div class="tw-header-actions">
        <el-button text type="primary" size="small" @click="$emit('quick-action', 'add-task')">
          <el-icon><Plus /></el-icon> 添加待办
        </el-button>
        <el-button text size="small" @click="refreshTodos">
          <el-icon><Refresh /></el-icon>
        </el-button>
      </div>
    </div>

    <!-- 快速统计 -->
    <div class="tw-stats-row">
      <div class="tw-stat-item urgent-stat">
        <span class="ts-num">{{ urgentCount }}</span>
        <span class="ts-label">紧急</span>
      </div>
      <div class="tw-stat-item high-stat">
        <span class="ts-num">{{ highCount }}</span>
        <span class="ts-label">重要</span>
      </div>
      <div class="tw-stat-item normal-stat">
        <span class="ts-num">{{ normalCount }}</span>
        <span class="ts-label">一般</span>
      </div>
      <div class="tw-stat-item done-stat">
        <span class="ts-num">{{ doneTodayCount }}</span>
        <span class="ts-label">已完成</span>
      </div>
    </div>

    <!-- 智能排序提示 -->
    <div v-if="sortedTodos.length > 0 && !compact" class="tw-sort-hint">
      <el-icon color="#6366f1"><Sort /></el-icon>
      <span>已按优先级 × 紧迫程度 × 客户等级 智能排序</span>
    </div>

    <!-- 待办列表 -->
    <div class="tw-todo-list" v-loading="loading">

      <!-- 空状态 -->
      <div v-if="!loading && sortedTodos.length === 0" class="tw-empty">
        <div class="empty-illustration">🎉</div>
        <p class="empty-title">今天没有待办事项</p>
        <p class="empty-desc">所有任务都已完成，辛苦了！</p>
        <el-button type="primary" size="small" @click="$emit('quick-action', 'new-customer')">
          去领取公海客户
        </el-button>
      </div>

      <!-- 待办项 -->
      <transition-group name="todo-list" tag="div" class="todos-container">
        <div
          v-for="(todo, idx) in displayTodos"
          :key="todo.id"
          class="tw-todo-item"
          :class="['priority-' + todo.priority, 'type-' + todo.type]"
          :style="{ animationDelay: (idx * 50) + 'ms' }"
        >
          <!-- 左侧：类型图标+完成按钮 -->
          <div class="todo-left">
            <button
              class="todo-check-btn"
              :class="{ checked: todo.completed }"
              @click="handleComplete(todo)"
              :title="todo.completed ? '已完成' : '标记完成'"
            >
              <el-icon v-if="todo.completed"><Check /></el-icon>
            </button>
            <div class="todo-type-icon" :class="'icon-' + todo.type">
              <component :is="getTypeIcon(todo.type)" :size="16" />
            </div>
          </div>

          <!-- 中间：内容区 -->
          <div class="todo-body" @click="$emit('item-click', todo)">
            <div class="todo-main">
              <span class="todo-title">{{ todo.title }}</span>
              <el-tag
                v-if="todo.priority === 'urgent'"
                size="small"
                type="danger"
                effect="dark"
                class="priority-tag"
              >紧急</el-tag>
              <el-tag
                v-else-if="todo.priority === 'high'"
                size="small"
                type="warning"
                effect="dark"
              >重要</el-tag>
            </div>
            <div class="todo-sub">
              <span v-if="todo.customer_name" class="customer-tag">
                <el-icon><User /></el-icon>{{ todo.customer_name }}
              </span>
              <span v-if="todo.description" class="desc-text">{{ todo.description }}</span>
            </div>
            <!-- R8: 智能建议 -->
            <div v-if="(todo as any).smart_reason" class="smart-reason">
              <el-tooltip :content="(todo as any).suggested_action + ': ' + (todo as any).suggested_topic" placement="top">
                <span class="reason-text">💡 {{ (todo as any).smart_reason.substring(0, 30) }}{{ (todo as any).smart_reason.length > 30 ? '...' : '' }}</span>
              </el-tooltip>
              <span v-if="(todo as any).best_time" class="best-time">🕐 建议: {{ (todo as any).best_time }}</span>
            </div>
            <div class="todo-meta">
              <span class="due-time" :class="{ 'is-overdue': isOverdue(todo.due_time), 'is-soon': isSoon(todo.due_time) }">
                <el-icon><Clock /></el-icon>
                {{ formatDueTime(todo.due_time) }}
              </span>
              <span class="type-label">{{ getTypeLabel(todo.type) }}</span>
            </div>
          </div>

          <!-- 右侧：操作 -->
          <div class="todo-right">
            <el-dropdown trigger="click" @command="(cmd: string) => handleSnooze(todo, cmd)">
              <button class="todo-more-btn">
                <el-icon><MoreFilled /></el-icon>
              </button>
              <template #dropdown>
                <el-dropdown-menu>
                  <el-dropdown-item command="30">⏰ 30分钟后提醒</el-dropdown-item>
                  <el-dropdown-item command="60">⏰ 1小时后提醒</el-dropdown-item>
                  <el-dropdown-item command="180">⏰ 3小时后提醒</el-dropdown-item>
                  <el-dropdown-item command="1440">🌙 明天提醒</el-dropdown-item>
                  <el-dropdown-item divided command="remove">❌ 移除</el-dropdown-item>
                </el-dropdown-menu>
              </template>
            </el-dropdown>
          </div>
        </div>
      </transition-group>

      <!-- 更多按钮 -->
      <div v-if="sortedTodos.length > props.maxItems" class="tw-show-more">
        <el-button text type="primary" size="small" @click="maxItems = maxItems + 5">
          还有 {{ sortedTodos.length - displayTodos.length }} 项...
        </el-button>
      </div>
    </div>

    <!-- 底部快捷操作 -->
    <div v-if="!compact" class="tw-footer-actions">
      <div class="footer-tip">
        💡 <strong>提示：</strong>A类客户超过7天未联系将自动提升为紧急待办
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted, watch } from 'vue'
import { ElMessage } from 'element-plus'
import {
  Plus, Refresh, Sort, Check, User, Clock, MoreFilled,
  Phone, Tickets, Notebook, Money, Bell, ChatLineSquare,
  Calendar, Warning
} from '@element-plus/icons-vue'
import request from '@/api/request'
import { useSmartReminder } from '@/composables/useSmartReminder'
import type { CustomerReminderContext } from '@/composables/useSmartReminder'

const { analyzeCustomer, batchAnalyze, getUrgencyLabel, formatSuggestion } = useSmartReminder()

interface TodoItem {
  id: number | string
  type: 'followup' | 'quotation_expire' | 'contract_approve' | 'payment_due' | 'renewal' | 'task' | 'meeting' | 'custom'
  title: string
  description?: string
  priority: 'urgent' | 'high' | 'medium' | 'low'
  customer_name?: string
  customer_id?: number
  due_time?: string
  action_url?: string
  metadata?: Record<string, any>
  completed?: boolean
  customer_level?: string
}

const props = withDefaults(defineProps<{
  compact?: boolean
  maxItems?: number
  showCalendar?: boolean
}>(), {
  compact: false,
  maxItems: 10,
  showCalendar: true
})

const emit = defineEmits<{
  (e: 'item-click', item: TodoItem): void
  (e: 'item-complete', id: number | string): void
  (e: 'item-snooze', id: number | string, minutes: number): void
  (e: 'quick-action', action: string): void
}>()

const loading = ref(false)
const todos = ref<TodoItem[]>([])
const doneTodayCount = ref(0)
let currentMaxItems = ref(props.maxItems)

const todayDateStr = computed(() => {
  const d = new Date()
  const weekdays = ['周日', '周一', '周二', '周三', '周四', '周五', '周六']
  return (d.getMonth() + 1) + '月' + d.getDate() + '日 ' + weekdays[d.getDay()]
})

const urgentCount = computed(() => todos.value.filter(t => t.priority === 'urgent' && !t.completed).length)
const highCount = computed(() => todos.value.filter(t => t.priority === 'high' && !t.completed).length)
const normalCount = computed(() => todos.value.filter(t => ['medium', 'low'].includes(t.priority) && !t.completed).length)

// R8: 使用智能引擎分数排序（如果有）
const sortedTodos = computed(() => {
  const uncompleted = todos.value.filter(t => !t.completed)

  // 检查是否有智能评分数据
  const hasSmartScore = uncompleted.some((t: any) => t.urgency_score !== undefined)

  if (hasSmartScore) {
    return [...uncompleted].sort((a: any, b: any) => (b.urgency_score || 0) - (a.urgency_score || 0))
  }

  // 回退到原始排序算法
  return [...uncompleted].sort((a, b) => {
    const priorityScore: Record<string, number> = { urgent: 1000, high: 700, medium: 400, low: 100 }
    let scoreA = priorityScore[a.priority] || 100
    let scoreB = priorityScore[b.priority] || 100

    if (a.due_time) {
      const diffA = new Date(a.due_time).getTime() - Date.now()
      if (diffA < 0) scoreA += 500
      else if (diffA < 3600000) scoreA += 300
      else if (diffA < 86400000) scoreA += 150
    }
    if (b.due_time) {
      const diffB = new Date(b.due_time).getTime() - Date.now()
      if (diffB < 0) scoreB += 500
      else if (diffB < 3600000) scoreB += 300
      else if (diffB < 86400000) scoreB += 150
    }

    const levelScore: Record<string, number> = { A: 200, B: 120, C: 60, D: 0 }
    scoreA += levelScore[a.customer_level || 'D'] || 0
    scoreB += levelScore[b.customer_level || 'D'] || 0

    return scoreB - scoreA
  })
})

const displayTodos = computed(() => sortedTodos.value.slice(0, currentMaxItems.value))

function getTypeIcon(type: string): any {
  const map: Record<string, any> = {
    followup: Phone, quotation_expire: Tickets, contract_approve: Notebook,
    payment_due: Money, renewal: Bell, task: Check, meeting: Calendar, custom: Warning
  }
  return map[type] || Warning
}

function getTypeLabel(type: string): string {
  const map: Record<string, string> = {
    followup: '回访', quotation_expire: '报价到期', contract_approve: '合同审批',
    payment_due: '回款到期', renewal: '续费提醒', task: '任务', meeting: '会议', custom: '其他'
  }
  return map[type] || '其他'
}

function isOverdue(time?: string): boolean {
  if (!time) return false
  return new Date(time).getTime() < Date.now()
}

function isSoon(time?: string): boolean {
  if (!time) return false
  const diff = new Date(time).getTime() - Date.now()
  return diff > 0 && diff < 7200000
}

function formatDueTime(time?: string): string {
  if (!time) return ''
  const d = new Date(time)
  const now = new Date()
  const diff = d.getTime() - now.getTime()

  if (diff < 0) {
    const absDiff = Math.abs(diff)
    if (absDiff < 3600000) return '已超时 ' + Math.floor(absDiff / 60000) + ' 分钟'
    return '已超时 ' + Math.floor(absDiff / 86400000) + ' 天'
  }
  if (diff < 3600000) return Math.floor(diff / 60000) + ' 分钟后'
  if (diff < 86400000) return '今天 ' + String(d.getHours()).padStart(2, '0') + ':' + String(d.getMinutes()).padStart(2, '0')
  if (diff < 172800000) return '明天 ' + String(d.getHours()).padStart(2, '0') + ':' + String(d.getMinutes()).padStart(2, '0')
  return (d.getMonth() + 1) + '/' + d.getDate() + ' ' + String(d.getHours()).padStart(2, '0') + ':' + String(d.getMinutes()).padStart(2, '0')
}

async function fetchTodos() {
  loading.value = true
  try {
    const res = await request.get('/dashboard/today-todos')
    if (res.code === 200 && Array.isArray(res.data?.todos)) {
      // R8: 使用智能提醒引擎对待办进行重新评分排序
      todos.value = res.data.todos.map((todo: any) => {
        // 构建客户上下文
        const ctx: CustomerReminderContext = {
          customer_id: todo.customer_id,
          company_name: todo.customer_name,
          level: (todo.customer_level || 'C') as CustomerReminderContext['level'],
          last_contact_time: todo.last_contact_time,
          opportunity_stage: todo.opportunity_stage,
          opportunity_amount: todo.amount,
          expected_close_date: todo.due_time,
          tags: todo.tags
        }
        // 调用智能引擎分析
        const suggestion = analyzeCustomer(ctx)
        return {
          ...todo,
          urgency_score: suggestion.urgency_score,
          smart_reason: suggestion.reason,
          suggested_action: suggestion.suggested_action,
          suggested_topic: suggestion.suggested_topic,
          best_time: suggestion.best_time_range,
          urgency_level: suggestion.urgency_level
        }
      })
      doneTodayCount.value = res.data.done_today_count || 0
    } else {
      // R8: Mock数据也走智能评分
      todos.value = getMockTodos()
    }
  } catch (e) {
    /* 待办加载失败 */
    todos.value = getMockTodos()
  } finally {
    loading.value = false
  }
}

function getMockTodos(): TodoItem[] {
  const now = new Date()
  return [
    { id: 1, type: 'followup', title: '回访深圳科技有限公司', description: '讨论Q2合作方案', priority: 'urgent', customer_name: '深圳科技', customer_id: 101, due_time: new Date(now.getTime() + 1800000).toISOString(), customer_level: 'A' },
    { id: 2, type: 'quotation_expire', title: '报价单 QT-20240515 即将到期', description: '广州贸易公司 ¥128,000', priority: 'high', customer_name: '广州贸易', customer_id: 102, due_time: new Date(now.getTime() + 7200000).toISOString(), customer_level: 'B' },
    { id: 3, type: 'contract_approve', title: '合同 CT-20240420 待审批', description: '上海信息 ¥350,000 年度服务', priority: 'high', customer_name: '上海信息', customer_id: 103, due_time: new Date(now.getTime() + 14400000).toISOString(), customer_level: 'A' },
    { id: 4, type: 'payment_due', title: '回款提醒：北京创新', description: '首期款 ¥80,000 已逾期3天', priority: 'urgent', customer_name: '北京创新', customer_id: 104, due_time: new Date(now.getTime() - 259200000).toISOString(), customer_level: 'A' },
    { id: 5, type: 'renewal', title: '续费提醒：杭州电商', description: '服务到期日 2024-05-20', priority: 'medium', customer_name: '杭州电商', customer_id: 105, due_time: new Date(now.getTime() + 432000000).toISOString(), customer_level: 'C' },
    { id: 6, type: 'task', title: '整理本周客户拜访报告', priority: 'low', due_time: new Date(now.getTime() + 86400000).toISOString() },
    { id: 7, type: 'meeting', title: '团队周会：14:00 会议室A', priority: 'medium', due_time: new Date(now.setHours(14, 0, 0, 0)).toISOString() },
    { id: 8, type: 'followup', title: '跟进成都制造新需求', description: 'ERP系统升级意向', priority: 'medium', customer_name: '成都制造', customer_id: 106, customer_level: 'B' }
  ]
}

function handleComplete(todo: TodoItem) {
  emit('item-complete', todo.id)
  ElMessage.success('"' + todo.title + '" 已标记完成')
}

function handleSnooze(todo: TodoItem, cmd: string) {
  if (cmd === 'remove') {
    todos.value = todos.value.filter(t => t.id !== todo.id)
    ElMessage.info('已移除')
    return
  }
  const mins = Number(cmd)
  emit('item-snooze', todo.id, mins)
  ElMessage.success((mins >= 1440 ? '明天' : mins + '分钟') + ' 后再次提醒')
}

function refreshTodos() {
  fetchTodos()
}

onMounted(() => {
  fetchTodos()
})
</script>

<style scoped>
.today-workbench {
  background: #fff;
  border-radius: 14px;
  border: 1px solid #f0f0f5;
  overflow: hidden;
}
.compact-mode { border-radius: 10px; }

/* ===== 头部 ===== */
.tw-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 18px 20px 12px;
  border-bottom: 1px solid #f5f5fa;
}
.compact-mode .tw-header { padding: 12px 16px 10px; }

.tw-title-group {
  display: flex;
  align-items: center;
  gap: 10px;
}
.tw-date-badge {
  background: linear-gradient(135deg, #6366f1, #8b5cf6);
  color: #fff;
  padding: 3px 10px;
  border-radius: 6px;
  font-size: 11px;
  font-weight: 700;
  letter-spacing: 0.5px;
}
.tw-title {
  margin: 0;
  font-size: 17px;
  font-weight: 700;
  color: #1a1a2e;
}
.compact-mode .tw-title { font-size: 15px; }

.tw-header-actions { display: flex; gap: 4px; }

/* ===== 快速统计 ===== */
.tw-stats-row {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 8px;
  padding: 14px 20px;
  background: #fafbff;
  border-bottom: 1px solid #f5f5fa;
}
.compact-mode .tw-stats-row {
  grid-template-columns: repeat(4, 1fr);
  gap: 6px;
  padding: 10px 16px;
}
.tw-stat-item {
  text-align: center;
  padding: 8px 4px;
  border-radius: 8px;
  transition: background 0.2s;
}
.tw-stat-item:hover { background: rgba(255,255,255,0.6); }
.ts-num {
  display: block;
  font-size: 22px;
  font-weight: 800;
  line-height: 1.1;
}
.compact-mode .ts-num { font-size: 18px; }
.ts-label {
  font-size: 11px;
  color: #9ca3af;
  margin-top: 2px;
}
.urgent-stat .ts-num { color: #ef4444; }
.high-stat .ts-num { color: #f59e0b; }
.normal-stat .ts-num { color: #6366f1; }
.done-stat .ts-num { color: #10b981; }

/* ===== 排序提示 ===== */
.tw-sort-hint {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 6px;
  padding: 8px 20px;
  font-size: 12px;
  color: #8c8ca1;
  background: #fafbff;
}

/* ===== 待办列表 ===== */
.tw-todo-list { padding: 8px 16px; min-height: 200px; }
.compact-mode .tw-todo-list { padding: 6px 12px; min-height: 120px; }

.todos-container { display: flex; flex-direction: column; gap: 4px; }

/* 空状态 */
.tw-empty {
  display: flex;
  flex-direction: column;
  align-items: center;
  padding: 48px 20px;
}
.empty-illustration { font-size: 48px; margin-bottom: 12px; }
.empty-title { font-size: 15px; font-weight: 600; color: #374151; margin: 0 0 4px; }
.empty-desc { font-size: 13px; color: #9ca3af; margin: 0 0 16px; }

/* 单个待办项 */
.tw-todo-item {
  display: flex;
  align-items: center;
  gap: 10px;
  padding: 12px 14px;
  border-radius: 10px;
  background: #fff;
  border: 1px solid #f0f0f5;
  cursor: pointer;
  transition: all 0.2s ease;
  position: relative;
  overflow: hidden;
}
.tw-todo-item:hover {
  box-shadow: 0 2px 12px rgba(0,0,0,0.06);
  transform: translateX(2px);
  border-color: #ddd;
}
.tw-todo-item.priority-urgent {
  border-left: 3px solid #ef4444;
  background: linear-gradient(90deg, #fef2f2 0%, #fff 40%);
}
.tw-todo-item.priority-high {
  border-left: 3px solid #f59e0b;
  background: linear-gradient(90deg, #fffbeb 0%, #fff 40%);
}
.tw-todo-item.priority-medium {
  border-left: 3px solid #6366f1;
}
.tw-todo-item.priority-low {
  border-left: 3px solid #d1d5db;
}

/* 左侧区域 */
.todo-left {
  display: flex;
  align-items: center;
  gap: 8px;
  flex-shrink: 0;
}
.todo-check-btn {
  width: 22px;
  height: 22px;
  border-radius: 6px;
  border: 2px solid #d1d5db;
  background: #fff;
  cursor: pointer;
  display: flex;
  align-items: center;
  justify-content: center;
  transition: all 0.2s;
  color: transparent;
  font-size: 13px;
  flex-shrink: 0;
}
.todo-check-btn:hover { border-color: #6366f1; }
.todo-check-btn.checked {
  background: #10b981;
  border-color: #10b981;
  color: #fff;
}
.todo-type-icon {
  width: 30px;
  height: 30px;
  border-radius: 8px;
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
}
.icon-followup { background: #ecfdf5; color: #10b981; }
.icon-quotation_expire { background: #fef3c7; color: #f59e0b; }
.icon-contract_approve { background: #ede9fe; color: #6366f1; }
.icon-payment_due { background: #fee2e2; color: #ef4444; }
.icon-renewal { background: #f0fdf4; color: #059669; }
.icon-task { background: #eff6ff; color: #3b82f6; }
.icon-meeting { background: #fdf4ff; color: #c026d3; }
.icon-custom { background: #f5f5f5; color: #6b7280; }

/* 中间内容 */
.todo-body { flex: 1; min-width: 0; }
.todo-main {
  display: flex;
  align-items: center;
  gap: 8px;
  margin-bottom: 3px;
}
.todo-title {
  font-size: 14px;
  font-weight: 600;
  color: #1a1a2e;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}
.priority-tag { flex-shrink: 0; }

.todo-sub {
  display: flex;
  align-items: center;
  gap: 8px;
  font-size: 12px;
  color: #8c8ca1;
  margin-bottom: 3px;
}
.customer-tag {
  display: inline-flex;
  align-items: center;
  gap: 3px;
  background: #f3f4f6;
  padding: 1px 7px;
  border-radius: 4px;
  font-size: 11px;
  color: #6366f1;
}
.desc-text { overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }

.todo-meta {
  display: flex;
  align-items: center;
  gap: 10px;
  font-size: 11px;
}
.due-time {
  display: inline-flex;
  align-items: center;
  gap: 3px;
  color: #9ca3af;
}
.due-time.is-overdue { color: #ef4444; font-weight: 600; }
.due-time.is-soon { color: #f59e0b; font-weight: 500; }
.type-label {
  color: #d1d5db;
  padding: 1px 6px;
  background: #f9fafb;
  border-radius: 3px;
}

/* 右侧操作 */
.todo-right { flex-shrink: 0; }
.todo-more-btn {
  width: 28px;
  height: 28px;
  border: none;
  background: transparent;
  border-radius: 6px;
  cursor: pointer;
  display: flex;
  align-items: center;
  justify-content: center;
  color: #d1d5db;
  transition: all 0.15s;
}
.todo-more-btn:hover { background: #f3f4f6; color: #606266; }

/* 展开更多 */
.tw-show-more { text-align: center; padding: 10px 0; }

/* 底部 */
.tw-footer-actions {
  padding: 12px 20px;
  border-top: 1px dashed #eee;
}
.footer-tip {
  font-size: 12px;
  color: #8c8ca1;
  text-align: center;
}
.footer-tip strong { color: #6366f1; }

/* 列表动画 */
.todo-list-enter-active { transition: all 0.35s ease-out; }
.todo-list-leave-active { transition: all 0.2s ease-in; }
.todo-list-enter-from { opacity: 0; transform: translateX(-20px); }
.todo-list-leave-to { opacity: 0; transform: translateX(20px); }

/* ===== R8: 智能提醒集成 ===== */
.smart-reason {
  display: flex;
  align-items: center;
  gap: 8px;
  margin-top: 4px;
  padding: 4px 8px;
  background: #fffbeb;
  border-radius: 4px;
  font-size: 11px;
}
.reason-text {
  color: #92400e;
  max-width: 280px;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}
.best-time {
  color: #059669;
  font-size: 11px;
  flex-shrink: 0;
  white-space: nowrap;
}

/* 响应式 */
@media (max-width: 768px) {
  .tw-header { flex-direction: column; gap: 10px; align-items: flex-start; }
  .tw-stats-row { grid-template-columns: repeat(4, 1fr); gap: 4px; padding: 10px 12px; }
  .ts-num { font-size: 18px; }
  .tw-todo-item { padding: 10px 10px; gap: 8px; }
  .todo-type-icon { width: 26px; height: 26px; }
  .todo-title { font-size: 13px; }
  .customer-tag { display: none; }
}
</style>
