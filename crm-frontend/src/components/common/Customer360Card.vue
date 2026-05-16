<template>
  <div class="customer-360-card" :class="{ 'compact-mode': compact, 'is-loading': loading }" v-loading="loading">

    <!-- 空状态 -->
    <div v-if="!customer" class="c360-empty">
      <el-icon :size="40" color="#d1d5db"><User /></el-icon>
      <p>暂无客户数据</p>
    </div>

    <template v-else>
      <!-- ===== 顶部：身份区 ===== -->
      <div class="c360-header">
        <div class="c360-avatar-section">
          <div class="c360-avatar" :class="'level-' + (customer.level || 'D').toLowerCase()">
            {{ avatarLetter }}
          </div>
          <div class="c360-identity">
            <div class="c360-name-row">
              <h3 class="c360-name" :title="customer.company_name || customer.name">{{ displayName }}</h3>
              <div class="c360-badges">
                <el-tag
                  v-if="customer.level"
                  :type="levelTagType"
                  size="small"
                  effect="dark"
                  class="level-badge"
                >{{ levelLabel }}</el-tag>
                <el-tag
                  v-if="customer.business_status === '存续'"
                  type="success"
                  size="small"
                  effect="plain"
                >经营中</el-tag>
                <el-tag
                  v-else-if="customer.business_status && customer.business_status !== '存续'"
                  type="info"
                  size="small"
                  effect="plain"
                >{{ customer.business_status }}</el-tag>
              </div>
            </div>
            <div class="c360-sub-info">
              <span v-if="customer.industry" class="sub-item">{{ customer.industry }}</span>
              <span v-if="customer.source" class="sub-divider">·</span>
              <span v-if="customer.source" class="sub-item source-text">{{ sourceLabel }}</span>
              <span v-if="customer.province || customer.city" class="sub-divider">·</span>
              <span v-if="customer.province || customer.city" class="sub-item location-text">{{ [customer.province, customer.city].filter(Boolean).join('') }}</span>
            </div>
          </div>
        </div>

        <!-- 快捷操作按钮组 -->
        <div v-if="showActions && !compact" class="c360-actions">
          <div class="action-primary-group">
            <el-tooltip content="立即跟进" placement="bottom">
              <button class="c360-btn c360-btn-primary" @click="$emit('follow')">
                <el-icon><Phone /></el-icon>
                <span>跟进</span>
              </button>
            </el-tooltip>
            <el-tooltip content="拨打电话" placement="bottom">
              <button class="c360-btn c360-btn-call" @click="$emit('call')" :disabled="!customer.phone">
                <el-icon><PhoneFilled /></el-icon>
              </button>
            </el-tooltip>
            <el-tooltip content="编辑信息" placement="bottom">
              <button class="c360-btn c360-btn-default" @click="$emit('edit')">
                <el-icon><Edit /></el-icon>
              </button>
            </el-tooltip>
          </div>
          <div class="action-secondary-group">
            <el-dropdown trigger="click" @command="handleDropdownCommand">
              <button class="c360-btn c360-btn-more">
                <el-icon><MoreFilled /></el-icon>
              </button>
              <template #dropdown>
                <el-dropdown-menu>
                  <el-dropdown-item command="quotation">
                    <el-icon><Tickets /></el-icon> 新建报价
                  </el-dropdown-item>
                  <el-dropdown-item command="contract">
                    <el-icon><Notebook /></el-icon> 新建合同
                  </el-dropdown-item>
                  <el-dropdown-item command="opportunity">
                    <el-icon><TrendCharts /></el-icon> 新建商机
                  </el-dropdown-item>
                  <el-dropdown-item divided command="followup">
                    <el-icon><ChatLineSquare /></el-icon> 回访记录
                  </el-dropdown-item>
                  <el-dropdown-item command="sea">
                    <el-icon><RefreshRight /></el-icon> 转入公海
                  </el-dropdown-item>
                  <el-dropdown-item divided command="merge">
                    <el-icon><Connection /></el-icon> 合并客户
                  </el-dropdown-item>
                </el-dropdown-menu>
              </template>
            </el-dropdown>
          </div>
        </div>

        <!-- 紧凑模式的迷你操作栏 -->
        <div v-if="showActions && compact" class="c360-actions-compact">
          <el-button type="primary" size="small" circle @click="$emit('follow')"><el-icon><Phone /></el-icon></el-button>
          <el-button size="small" circle @click="$emit('edit')"><el-icon><Edit /></el-icon></el-button>
          <el-button type="success" size="small" circle @click="$emit('call')"><el-icon><PhoneFilled /></el-icon></el-button>
          <el-dropdown trigger="click" @command="handleDropdownCommand">
            <el-button size="small" circle><el-icon><MoreFilled /></el-icon></el-button>
            <template #dropdown>
              <el-dropdown-menu>
                <el-dropdown-item command="quotation"><el-icon><Tickets /></el-icon> 报价</el-dropdown-item>
                <el-dropdown-item command="contract"><el-icon><Notebook /></el-icon> 合同</el-dropdown-item>
                <el-dropdown-item command="opportunity"><el-icon><TrendCharts /></el-icon> 商机</el-dropdown-item>
                <el-dropdown-item divided command="followup"><el-icon><ChatLineSquare /></el-icon> 回访</el-dropdown-item>
                <el-dropdown-item command="sea"><el-icon><RefreshRight /></el-icon> 公海</el-dropdown-item>
              </el-dropdown-menu>
            </template>
          </el-dropdown>
        </div>
      </div>

      <!-- ===== 核心数据指标行 ===== -->
      <div class="c360-metrics">
        <div class="metric-item" @click="$emit('to-opportunity')">
          <div class="metric-icon mi-opportunity"><el-icon><TrendCharts /></el-icon></div>
          <div class="metric-body">
            <span class="metric-value">{{ customer.opportunity_count ?? 0 }}</span>
            <span class="metric-label">商机</span>
          </div>
        </div>
        <div class="metric-divider"></div>
        <div class="metric-item" @click="$emit('to-contract')">
          <div class="metric-icon mi-contract"><el-icon><Notebook /></el-icon></div>
          <div class="metric-body">
            <span class="metric-value">{{ customer.contract_count ?? 0 }}</span>
            <span class="metric-label">合同</span>
          </div>
        </div>
        <div class="metric-divider"></div>
        <div class="metric-item">
          <div class="metric-icon mi-amount"><el-icon><Money /></el-icon></div>
          <div class="metric-body">
            <span class="metric-value">¥{{ formatCompactAmount(customer.contract_amount || 0) }}</span>
            <span class="metric-label">总金额</span>
          </div>
        </div>
        <div class="metric-divider"></div>
        <div class="metric-item">
          <div class="metric-icon mi-unpaid"><el-icon><Warning /></el-icon></div>
          <div class="metric-body">
            <span class="metric-value" :class="{ 'unpaid-warning': Number(customer.unpaid_amount || 0) > 0 }">¥{{ formatCompactAmount(customer.unpaid_amount || 0) }}</span>
            <span class="metric-label">未回款</span>
          </div>
        </div>
        <div class="metric-divider"></div>
        <div class="metric-item" @click="$emit('to-followup')">
          <div class="metric-icon mi-follow"><el-icon><ChatLineSquare /></el-icon></div>
          <div class="metric-body">
            <span class="metric-value">{{ customer.followup_count ?? 0 }}</span>
            <span class="metric-label">回访</span>
          </div>
        </div>
      </div>

      <!-- ===== 联系方式 + 归属 + 时间线 ===== -->
      <div class="c360-details-grid">
        <!-- 左列：联系方式 -->
        <div class="detail-col contact-col">
          <div class="detail-item" v-if="customer.contact_name">
            <el-icon><UserFilled /></el-icon>
            <span class="detail-label">联系人</span>
            <span class="detail-value">{{ customer.contact_name }}</span>
          </div>
          <div class="detail-item clickable" v-if="customer.phone" @click="$emit('call')">
            <el-icon><Phone /></el-icon>
            <span class="detail-label">电话</span>
            <span class="detail-value phone-value">{{ maskPhone(customer.phone!) }}</span>
            <el-icon class="copy-icon" @click.stop="copyToClipboard(customer.phone!, '电话')"><CopyDocument /></el-icon>
          </div>
          <div class="detail-item" v-if="customer.email">
            <el-icon><Message /></el-icon>
            <span class="detail-label">邮箱</span>
            <span class="detail-value email-value">{{ customer.email }}</span>
          </div>
          <div class="detail-item" v-if="customer.address">
            <el-icon><Location /></el-icon>
            <span class="detail-label">地址</span>
            <span class="detail-value addr-value">{{ customer.address }}</span>
          </div>
        </div>

        <!-- 右列：归属与时间 -->
        <div class="detail-col meta-col">
          <div class="detail-item" v-if="customer.owner_name">
            <el-icon><Avatar /></el-icon>
            <span class="detail-label">负责人</span>
            <span class="detail-value owner-value">{{ customer.owner_name }}</span>
          </div>
          <div class="detail-item">
            <el-icon><Calendar /></el-icon>
            <span class="detail-label">录入时间</span>
            <span class="detail-value">{{ formatDate(customer.created_at) }}</span>
          </div>
          <div class="detail-item">
            <el-icon><Timer /></el-icon>
            <span class="detail-label">最后更新</span>
            <span class="detail-value" :class="{ 'stale': isStale }">{{ relativeTime(customer.updated_at || customer.last_follow_time) }}</span>
          </div>
          <div class="detail-item" v-if="customer.registered_capital">
            <el-icon><Coin /></el-icon>
            <span class="detail-label">注册资本</span>
            <span class="detail-value">{{ customer.registered_capital }}</span>
          </div>
        </div>
      </div>

      <!-- ===== 跟进健康度指示条 ===== -->
      <div class="c360-health-bar">
        <div class="health-track">
          <div
            class="health-fill"
            :style="{ width: healthPercent + '%' }"
            :class="healthStatus"
          ></div>
        </div>
        <div class="health-labels">
          <span class="health-label active" :class="{ current: healthStatus === 'healthy' }">活跃</span>
          <span class="health-label" :class="{ current: healthStatus === 'warning' }">需关注</span>
          <span class="health-label danger" :class="{ current: healthStatus === 'stale' }">流失风险</span>
        </div>
        <span class="health-tip">{{ healthTip }}</span>
      </div>

      <!-- ===== 备注预览（可折叠） ===== -->
      <div v-if="customer.remark" class="c360-remark" :class="{ expanded: remarkExpanded }">
        <div class="remark-header" @click="remarkExpanded = !remarkExpanded">
          <el-icon><Document /></el-icon>
          <span>备注</span>
          <el-icon class="expand-icon" :class="{ rotated: remarkExpanded }"><ArrowDown /></el-icon>
        </div>
        <transition name="expand">
          <div v-show="remarkExpanded" class="remark-content">
            {{ customer.remark }}
          </div>
        </transition>
      </div>
    </template>
  </div>
</template>

<script setup lang="ts">
import { ref, computed } from 'vue'
import { ElMessage } from 'element-plus'
import {
  User, Phone, PhoneFilled, Edit, Tickets, Notebook,
  TrendCharts, ChatLineSquare, RefreshRight, Connection,
  MoreFilled, Money, Warning, UserFilled, Message,
  Location, Avatar, Calendar, Timer, Coin, Document,
  ArrowDown, CopyDocument
} from '@element-plus/icons-vue'

interface CustomerData {
  id: number
  company_name?: string
  name?: string
  contact_name?: string
  phone?: string
  email?: string
  level?: string
  industry?: string
  source?: string
  province?: string
  city?: string
  address?: string
  business_status?: string
  registered_capital?: string
  owner_name?: string
  created_at?: string
  updated_at?: string
  last_follow_time?: string
  remark?: string
  opportunity_count?: number
  contract_count?: number
  contract_amount?: number
  unpaid_amount?: number
  followup_count?: number
  renewal_count?: number
}

const props = withDefaults(defineProps<{
  customer: CustomerData | null
  loading?: boolean
  compact?: boolean
  showActions?: boolean
}>(), {
  loading: false,
  compact: false,
  showActions: true
})

const emit = defineEmits<{
  (e: 'follow'): void
  (e: 'call'): void
  (e: 'edit'): void
  (e: 'to-quotation'): void
  (e: 'to-contract'): void
  (e: 'to-opportunity'): void
  (e: 'to-followup'): void
  (e: 'to-sea'): void
  (e: 'merge'): void
}>()

const remarkExpanded = ref(false)

const avatarLetter = computed(() => {
  const name = props.customer?.company_name || props.customer?.name || '?'
  return name.charAt(0).toUpperCase()
})

const displayName = computed(() => {
  return props.customer?.company_name || props.customer?.name || '未命名客户'
})

const levelTagType = computed(() => {
  const map: Record<string, string> = { A: 'danger', B: 'warning', C: '', D: 'info' }
  return map[props.customer?.level || 'D'] || 'info'
})

const levelLabel = computed(() => {
  const map: Record<string, string> = { A: 'A类 VIP', B: 'B类 重点', C: 'C类 普通', D: 'D类 潜力' }
  return map[props.customer?.level || 'D'] || '未分级'
})

const sourceLabel = computed(() => {
  const map: Record<string, string> = {
    'web': '官网', 'referral': '转介绍', 'exhibition': '展会',
    'cold_call': '电销', 'partner': '合作伙伴', 'ad': '广告',
    'self_developed': '自开发', 'public_sea': '公海领取'
  }
  return map[props.customer?.source || ''] || props.customer?.source || ''
})

const daysSinceLastContact = computed(() => {
  if (!props.customer?.last_follow_time && !props.customer?.updated_at) return 999
  const timeStr = props.customer.last_follow_time || props.customer.updated_at || ''
  const diff = Date.now() - new Date(timeStr).getTime()
  return Math.floor(diff / (1000 * 60 * 60 * 24))
})

const healthPercent = computed(() => {
  const days = daysSinceLastContact.value
  if (days <= 7) return 100
  if (days <= 14) return 70
  if (days <= 30) return 40
  return 10
})

const healthStatus = computed(() => {
  const days = daysSinceLastContact.value
  if (days <= 7) return 'healthy' as const
  if (days <= 30) return 'warning' as const
  return 'stale' as const
})

const healthTip = computed(() => {
  const days = daysSinceLastContact.value
  if (days <= 1) return '🟢 最近联系过，状态良好'
  if (days <= 7) return '🟢 近一周有互动'
  if (days <= 14) return '🟡 已超过一周未联系，建议跟进'
  if (days <= 30) return '🟠 已超过两周未联系，需关注'
  return '🔴 已超过一个月未联系，存在流失风险'
})

const isStale = computed(() => daysSinceLastContact.value > 14)

function formatCompactAmount(amount: number): string {
  if (!amount) return '0'
  if (amount >= 10000) return (amount / 10000).toFixed(1) + '万'
  return amount.toLocaleString('zh-CN')
}

function maskPhone(phone: string): string {
  if (phone.length >= 7) {
    return phone.substring(0, 3) + '****' + phone.substring(phone.length - 4)
  }
  return phone
}

function formatDate(dateStr?: string): string {
  if (!dateStr) return '-'
  const d = new Date(dateStr)
  return d.getFullYear() + '-' + String(d.getMonth() + 1).padStart(2, '0') + '-' + String(d.getDate()).padStart(2, '0')
}

function relativeTime(dateStr?: string): string {
  if (!dateStr) return '未知'
  const diff = Date.now() - new Date(dateStr).getTime()
  const minutes = Math.floor(diff / 60000)
  if (minutes < 1) return '刚刚'
  if (minutes < 60) return minutes + '分钟前'
  const hours = Math.floor(minutes / 60)
  if (hours < 24) return hours + '小时前'
  const days = Math.floor(hours / 24)
  if (days < 30) return days + '天前'
  const months = Math.floor(days / 30)
  if (months < 12) return months + '个月前'
  return Math.floor(months / 12) + '年前'
}

function copyToClipboard(text: string, label: string): void {
  navigator.clipboard.writeText(text).then(() => {
    ElMessage.success(label + '已复制')
  }).catch(() => {
    const textarea = document.createElement('textarea')
    textarea.value = text
    document.body.appendChild(textarea)
    textarea.select()
    document.execCommand('copy')
    document.body.removeChild(textarea)
    ElMessage.success(label + '已复制')
  })
}

function handleDropdownCommand(command: string): void {
  switch (command) {
    case 'quotation': emit('to-quotation'); break
    case 'contract': emit('to-contract'); break
    case 'opportunity': emit('to-opportunity'); break
    case 'followup': emit('to-followup'); break
    case 'sea': emit('to-sea'); break
    case 'merge': emit('merge'); break
  }
}
</script>

<style scoped>
.customer-360-card {
  background: #fff;
  border-radius: 16px;
  border: 1px solid #f0f0f5;
  overflow: hidden;
  transition: all 0.3s ease;
  box-shadow: 0 2px 12px rgba(0, 0, 0, 0.04);
}
.customer-360-card:hover {
  box-shadow: 0 8px 32px rgba(0, 0, 0, 0.08);
  transform: translateY(-1px);
}
.customer-360-card.compact-mode {
  border-radius: 12px;
}
.customer-360-card.is-loading {
  min-height: 200px;
}

/* 空状态 */
.c360-empty {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  padding: 48px 20px;
  color: #c0c4cc;
}
.c360-empty p {
  margin-top: 12px;
  font-size: 14px;
}

/* ===== 顶部身份区 ===== */
.c360-header {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  padding: 12px 16px 8px !important;
  gap: 10px !important;
}
.compact-mode .c360-header {
  padding: 10px 12px 8px !important;
}

.c360-avatar-section {
  display: flex;
  align-items: center;
  gap: 12px;
  flex: 1;
  min-width: 0;
}

.c360-avatar {
  width: 40px !important;
  height: 40px !important;
  border-radius: 10px;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 17px !important;
  font-weight: 700;
  color: #fff;
  flex-shrink: 0;
  letter-spacing: -1px;
}
.compact-mode .c360-avatar {
  width: 36px !important;
  height: 36px !important;
  border-radius: 10px;
  font-size: 14px !important;
}
.c360-avatar.level-a { background: linear-gradient(135deg, #ef4444, #dc2626); }
.c360-avatar.level-b { background: linear-gradient(135deg, #f59e0b, #d97706); }
.c360-avatar.level-c { background: linear-gradient(135deg, #6366f1, #4f46e5); }
.c360-avatar.level-d { background: linear-gradient(135deg, #94a3b8, #64748b); }

.c360-identity { flex: 1; min-width: 0; }

.c360-name-row {
  display: flex;
  align-items: center;
  gap: 8px;
  flex-wrap: wrap;
  margin-bottom: 4px;
}
.c360-name {
  margin: 0;
  font-size: 15px !important;
  font-weight: 700;
  color: #1a1a2e;
  line-height: 1.3;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}
.compact-mode .c360-name { font-size: 13px !important; }

.c360-badges {
  display: flex;
  align-items: center;
  gap: 6px;
  flex-shrink: 0;
}
.level-badge { font-weight: 600; letter-spacing: 0.5px; }

.c360-sub-info {
  display: flex;
  align-items: center;
  gap: 4px;
  font-size: 12px;
  color: #8c8ca1;
  flex-wrap: wrap;
}
.sub-item { white-space: nowrap; }
.sub-divider { color: #d1d5db; margin: 0 2px; }
.source-text { color: #6366f1; font-weight: 500; }
.location-text { color: #059669; }

/* 快捷操作按钮 */
.c360-actions {
  display: flex;
  flex-direction: column;
  gap: 6px;
  flex-shrink: 0;
}
.action-primary-group {
  display: flex;
  gap: 5px;
}
.action-secondary-group {
  display: flex;
  justify-content: flex-end;
}

.c360-btn {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  gap: 4px;
  border: none;
  border-radius: 6px;
  cursor: pointer;
  font-size: 12px;
  font-weight: 500;
  transition: all 0.2s ease;
  white-space: nowrap;
  padding: 6px 12px;
  font-family: inherit;
}
.c360-btn:hover { transform: translateY(-1px); }
.c360-btn:active { transform: translateY(0); }
.c360-btn:disabled { opacity: 0.4; cursor: not-allowed; }

.c360-btn-primary {
  background: linear-gradient(135deg, #6366f1, #4f46e5);
  color: #fff;
  box-shadow: 0 2px 8px rgba(99, 102, 241, 0.3);
}
.c360-btn-primary:hover { box-shadow: 0 4px 14px rgba(99, 102, 241, 0.4); }

.c360-btn-call {
  width: 36px;
  height: 36px;
  padding: 0;
  background: linear-gradient(135deg, #10b981, #059669);
  color: #fff;
  border-radius: 50%;
  box-shadow: 0 2px 8px rgba(16, 185, 129, 0.3);
}
.c360-btn-call:hover { box-shadow: 0 4px 14px rgba(16, 185, 129, 0.4); }

.c360-btn-default {
  width: 36px;
  height: 36px;
  padding: 0;
  background: #f3f4f6;
  color: #606266;
  border-radius: 8px;
}
.c360-btn-default:hover { background: #e5e7eb; color: #303133; }

.c360-btn-more {
  width: 32px;
  height: 32px;
  padding: 0;
  background: transparent;
  color: #909399;
  border-radius: 6px;
}
.c360-btn-more:hover { background: #f3f4f6; color: #606266; }

/* 紧凑模式操作栏 */
.c360-actions-compact {
  display: flex;
  gap: 6px;
  flex-shrink: 0;
}
.c360-actions-compact .el-button { margin-left: 0 !important; }

/* ===== 核心数据指标行 ===== */
.c360-metrics {
  display: flex;
  align-items: stretch;
  padding: 0 16px !important;
  border-top: 1px solid #f5f5fa;
  border-bottom: 1px solid #f5f5fa;
  background: #fafbff;
}
.compact-mode .c360-metrics { padding: 0 12px !important; }

.metric-item {
  flex: 1;
  display: flex;
  align-items: center;
  gap: 6px !important;
  padding: 8px 4px !important;
  cursor: pointer;
  transition: background 0.2s;
  min-width: 0;
}
.metric-item:hover { background: #f0f0f5; }

.metric-icon {
  width: 28px;
  height: 28px;
  border-radius: 6px;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 13px;
  flex-shrink: 0;
}
.mi-opportunity { background: #eef2ff; color: #6366f1; }
.mi-contract { background: #ecfdf5; color: #10b981; }
.mi-amount { background: #fef3c7; color: #d97706; }
.mi-unpaid { background: #fef2f2; color: #ef4444; }
.mi-follow { background: #f0fdf4; color: #059669; }

.metric-body {
  display: flex;
  flex-direction: column;
  min-width: 0;
}
.metric-value {
  font-size: 14px;
  font-weight: 700;
  color: #1a1a2e;
  line-height: 1.2;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}
.metric-value.unpaid-warning { color: #ef4444; }
.metric-label {
  font-size: 11px;
  color: #9ca3af;
  margin-top: 1px;
}

.metric-divider {
  width: 1px;
  background: #e5e7eb;
  align-self: stretch;
  margin: auto 0;
}

/* ===== 详情网格 ===== */
.c360-details-grid {
  display: grid;
  grid-template-columns: 1fr 1fr;
  padding: 10px 16px !important;
  gap: 8px !important;
}
.compact-mode .c360-details-grid {
  grid-template-columns: 1fr;
  padding: 8px 12px !important;
  gap: 6px !important;
}

.detail-col {
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.detail-item {
  display: flex;
  align-items: center;
  gap: 8px;
  font-size: 13px;
  padding: 4px 0;
}
.detail-item .el-icon {
  color: #9ca3af;
  font-size: 14px;
  flex-shrink: 0;
  width: 18px;
  text-align: center;
}
.detail-label {
  color: #9ca3af;
  min-width: 48px;
  flex-shrink: 0;
  font-size: 12px;
}
.detail-value {
  color: #374151;
  font-weight: 500;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}
.detail-item.clickable { cursor: pointer; border-radius: 4px; padding: 4px 6px; margin: -4px -6px; transition: background 0.15s; }
.detail-item.clickable:hover { background: #f9fafb; }

.phone-value { color: #6366f1; font-family: 'Courier New', monospace; font-weight: 600; }
.email-value { color: #059669; }
.addr-value { color: #6b7280; font-size: 12px; }
.owner-value { color: #6366f1; font-weight: 600; }
.stale { color: #ef4444 !important; }

.copy-icon {
  color: #d1d5db !important;
  cursor: pointer;
  font-size: 13px !important;
  margin-left: auto;
  transition: color 0.15s;
}
.copy-icon:hover { color: #6366f1 !important; }

/* ===== 健康度指示条 ===== */
.c360-health-bar {
  display: flex;
  align-items: center;
  gap: 8px !important;
  padding: 6px 16px !important;
  border-top: 1px solid #f5f5fa;
  background: #fafbff;
}
.compact-mode .c360-health-bar { padding: 4px 12px !important; }

.health-track {
  flex: 1;
  height: 6px;
  background: #e5e7eb;
  border-radius: 3px;
  overflow: hidden;
  max-width: 300px;
}
.health-fill {
  height: 100%;
  border-radius: 3px;
  transition: width 0.6s ease, background 0.3s ease;
}
.health-fill.healthy { background: linear-gradient(90deg, #10b981, #34d399); }
.health-fill.warning { background: linear-gradient(90deg, #f59e0b, #fbbf24); }
.health-fill.stale { background: linear-gradient(90deg, #ef4444, #f87171); }

.health-labels {
  display: flex;
  gap: 4px;
  flex-shrink: 0;
}
.health-label {
  font-size: 11px;
  color: #d1d5db;
  padding: 2px 6px;
  border-radius: 3px;
  transition: all 0.2s;
}
.health-label.active.current { background: #ecfdf5; color: #059669; font-weight: 600; }
.health-label.danger.current { background: #fef2f2; color: #dc2626; font-weight: 600; }

.health-tip {
  font-size: 12px;
  color: #8c8ca1;
  flex-shrink: 0;
  max-width: 180px;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

/* ===== 备注区域 ===== */
.c360-remark {
  border-top: 1px solid #f5f5fa;
}
.remark-header {
  display: flex;
  align-items: center;
  gap: 6px;
  padding: 8px 20px;
  cursor: pointer;
  font-size: 12px;
  color: #8c8ca1;
  user-select: none;
  transition: background 0.15s;
}
.remark-header:hover { background: #fafbff; }
.compact-mode .remark-header { padding: 6px 14px; }
.expand-icon {
  margin-left: auto;
  font-size: 12px;
  transition: transform 0.25s ease;
}
.expand-icon.rotated { transform: rotate(180deg); }

.remark-content {
  padding: 0 16px 8px !important;
  font-size: 12px !important;
  color: #606266;
  line-height: 1.5;
  white-space: pre-wrap;
  word-break: break-word;
}
.compact-mode .remark-content { padding: 0 12px 6px !important; }

.expand-enter-active,
.expand-leave-active {
  transition: all 0.25s ease;
  overflow: hidden;
}
.expand-enter-from,
.expand-leave-to {
  opacity: 0;
  max-height: 0;
  padding-top: 0;
  padding-bottom: 0;
}

/* ===== 响应式适配 ===== */
@media (max-width: 768px) {
  .c360-header {
    flex-direction: column;
  }
  .c360-actions {
    flex-direction: row;
    justify-content: space-between;
    width: 100%;
  }
  .action-primary-group { flex: 1; }
  .c360-details-grid {
    grid-template-columns: 1fr;
  }
  .c360-metrics {
    flex-wrap: wrap;
  }
  .metric-item {
    flex: 1 1 33%;
    min-width: 100px;
  }
  .metric-divider { display: none; }
  .health-track { max-width: 150px; }
  .health-tip { display: none; }
}
</style>
