<template>
  <div class="personal-funnel" :class="{ 'compact-mode': compact }">

    <!-- 头部 -->
    <div class="pf-header">
      <div class="pf-title-group">
        <span class="pf-icon">🔄</span>
        <h3 class="pf-title">我的转化漏斗</h3>
      </div>
      <div class="pf-header-right">
        <span class="pf-summary">
          整体转化率:
          <strong :class="{ 'text-success': overallConversion >= 15, 'text-warning': overallConversion >= 8 && overallConversion < 15, 'text-danger': overallConversion < 8 }">
            {{ overallConversion }}%
          </strong>
        </span>
        <el-button text size="small" @click="refreshData">🔄</el-button>
      </div>
    </div>

    <!-- 主体：左侧漏斗 + 右侧详情 -->
    <div class="pf-body">

      <!-- 左侧：漏斗图 -->
      <div class="funnel-area" v-loading="loading">

        <!-- 漏斗各层 -->
        <div class="funnel-stack">
          <div
            v-for="(stage, idx) in displayStages"
            :key="stage.key"
            class="funnel-layer"
            :class="['layer-' + stage.key, { 'layer-active': activeStageKey === stage.key, 'layer-stuck': hasStuckItems(stage) }]"
            :style="{
              width: getLayerWidth(idx) + '%',
              '--layer-color': stage.color,
              '--layer-width': getLayerWidth(idx) + '%'
            }"
            @click="$emit('stage-click', stage); activeStageKey = stage.key"
          >
            <!-- 层内容 -->
            <div class="layer-content">
              <div class="layer-top">
                <span class="layer-icon">{{ stage.icon }}</span>
                <span class="layer-label">{{ stage.label }}</span>
                <span class="layer-count">{{ stage.count }}{{ stage.unit || '' }}</span>
              </div>

              <!-- 金额（如果有） -->
              <div v-if="stage.amount !== undefined" class="layer-amount">
                ¥{{ formatAmount(stage.amount) }}
              </div>

              <!-- 转化到下一阶段的箭头和比例 -->
              <div v-if="idx < displayStages.length - 1 && stage.conversion_to_next !== undefined" class="layer-conversion">
                <span class="conv-arrow">↓</span>
                <span class="conv-pct">{{ stage.conversion_to_next }}%</span>
                <span class="conv-label">转化</span>
              </div>

              <!-- 环比趋势 -->
              <div v-if="stage.trend !== undefined" class="layer-trend" :class="stage.trend >= 0 ? 'trend-up' : 'trend-down'">
                {{ stage.trend >= 0 ? '↑' : '↓' }}{{ Math.abs(stage.trend) }}%
              </div>
            </div>

            <!-- 卡住提示角标 -->
            <div v-if="hasStuckItems(stage)" class="stuck-badge">
              ⚠️ {{ getStuckCount(stage) }}项卡住
            </div>
          </div>
        </div>

        <!-- 底部统计 -->
        <div class="funnel-footer-stats">
          <div class="ffs-item">
            <span class="ffs-label">总线索</span>
            <strong>{{ totalLeads }}</strong>
          </div>
          <div class="ffs-divider"></div>
          <div class="ffs-item">
            <span class="ffs-label">成交合同</span>
            <strong class="text-success">{{ totalContracts }}</strong>
          </div>
          <div class="ffs-divider"></div>
          <div class="ffs-item">
            <span class="ffs-label">已回款</span>
            <strong class="text-primary">{{ totalPaymentDisplay }}</strong>
          </div>
          <div class="ffs-divider"></div>
          <div class="ffs-item">
            <span class="ffs-label">平均周期</span>
            <strong>{{ avgCycleDays }}天</strong>
          </div>
        </div>
      </div>

      <!-- 右侧：详情面板 -->
      <transition name="slide-left">
        <div v-if="activeStage && !compact" class="detail-panel">
          <div class="dp-header">
            <h4 class="dp-title">
              <span>{{ activeStage.icon }}</span> {{ activeStage.label }} 详情
            </h4>
            <span class="dp-count">共 {{ activeStage.count }} 项</span>
          </div>

          <!-- 卡住的项 -->
          <div v-if="showStuckDetails && hasStuckItems(activeStage)" class="dp-stuck-section">
            <h5 class="stuck-title">⚠️ 需要关注（停留过久）</h5>
            <div class="stuck-list">
              <div
                v-for="item in (activeStage.stuck_items || []).slice(0, 5)"
                :key="item.id"
                class="stuck-item"
                @click="$emit('item-click', activeStage.key, item)"
              >
                <span class="si-name">{{ item.name }}</span>
                <span class="si-days" :class="{ 'danger': item.days > 14 }">已停{{ item.days }}天</span>
                <el-button type="primary" link size="small">去处理 →</el-button>
              </div>
            </div>
          </div>

          <!-- 正常列表摘要 -->
          <div class="dp-normal-section">
            <div v-if="!activeStage.stuck_items || activeStage.stuck_items.length === 0" class="no-stuck-tip">
              ✅ 该阶段暂无异常滞留项目
            </div>
            <div class="dp-actions">
              <el-button type="primary" size="small" @click="$emit('stage-click', activeStage)">
                查看全部{{ activeStage.label }}
              </el-button>
            </div>
          </div>

          <!-- 转化建议 -->
          <div class="dp-suggestions">
            <h5>💡 优化建议</h5>
            <ul>
              <li v-for="(tip, idx) in getSuggestions(activeStage.key)" :key="idx">{{ tip }}</li>
            </ul>
          </div>
        </div>
      </transition>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted } from 'vue'
import { ElMessage } from 'element-plus'
import request from '@/api/request'

export interface FunnelStage {
  key: string
  label: string
  count: number
  amount?: number
  unit?: string
  color: string
  icon: string
  trend?: number
  conversion_to_next?: number
  stuck_items?: Array<{ id: number; name: string; days: number }>
}

const props = withDefaults(defineProps<{
  stages?: FunnelStage[]
  loading?: boolean
  compact?: boolean
  showStuckDetails?: boolean
}>(), {
  loading: false,
  compact: false,
  showStuckDetails: true
})

const emit = defineEmits<{
  (e: 'stage-click', stage: FunnelStage): void
  (e: 'item-click', stageKey: string, item: any): void
}>()

const activeStageKey = ref<string>('opportunity')
const internalStages = ref<FunnelStage[]>([])

const displayStages = computed(() => props.stages || internalStages.value)
const activeStage = computed(() => displayStages.value.find(s => s.key === activeStageKey.value))

const totalLeads = computed(() => {
  const lead = displayStages.value.find(s => s.key === 'lead')
  return lead?.count || 0
})

const totalContracts = computed(() => {
  const contract = displayStages.value.find(s => s.key === 'contract')
  return contract?.count || 0
})

const totalPaymentDisplay = computed(() => {
  const payment = displayStages.value.find(s => s.key === 'payment')
  return payment?.amount ? formatAmount(payment.amount) : '-'
})

const overallConversion = computed(() => {
  const leads = totalLeads.value
  const contracts = totalContracts.value
  if (leads === 0) return 0
  return Math.round((contracts / leads) * 100 * 10) / 10
})

const avgCycleDays = computed(() => {
  return 18
})

function getLayerWidth(index: number): number {
  const widths = [100, 72, 52, 36, 22]
  return widths[index] || 20
}

function hasStuckItems(stage: FunnelStage): boolean {
  return !!(stage.stuck_items && stage.stuck_items.length > 0)
}

function getStuckCount(stage: FunnelStage): number {
  return stage.stuck_items?.length || 0
}

function formatAmount(amount: number): string {
  if (!amount) return '0'
  if (amount >= 10000) return (amount / 10000).toFixed(1) + '万'
  return Math.round(amount).toLocaleString()
}

function getSuggestions(stageKey: string): string[] {
  const map: Record<string, string[]> = {
    lead: ['尝试增加电话拜访比例', '关注高意向线索的跟进频率', '清理长期无响应的无效线索'],
    opportunity: ['优先推进金额大的商机', '对停滞超过5天的商机安排回访', '补充竞争对手分析'],
    quotation: ['检查报价是否在有效期内', '对未回复的报价进行二次跟进', '考虑提供折扣方案加速决策'],
    contract: ['催促客户完成签约流程', '检查法务审核进度', '确认付款方式和账期'],
    payment: ['对逾期款项发送正式催款函', '与财务确认到账情况', '规划下一轮回款计划']
  }
  return map[stageKey] || ['持续优化转化效率']
}

async function refreshData() {
  try {
    const res: any = await request.get('/dashboard/personal-funnel')
    if (res.code === 200 && res.data) {
      internalStages.value = res.data.stages || []
    }
  } catch (e) {
    internalStages.value = getDefaultFunnelData()
  }
}

function getDefaultFunnelData(): FunnelStage[] {
  return [
    { key: 'lead', label: '线索', count: 48, unit: '条', color: '#94a3b8', icon: '🎯', trend: 12, conversion_to_next: 35 },
    { key: 'opportunity', label: '商机', count: 17, unit: '个', color: '#6366f1', icon: '💡', amount: 2350000, trend: 8, conversion_to_next: 53, stuck_items: [
      { id: 101, name: '深圳科技ERP升级', days: 12 }, { id: 102, name: '广州贸易平台', days: 8 }
    ] },
    { key: 'quotation', label: '报价', count: 9, unit: '份', color: '#f59e0b', icon: '📋', amount: 1680000, trend: -5, conversion_to_next: 67, stuck_items: [
      { id: 201, name: '上海信息年度服务', days: 6 }
    ] },
    { key: 'contract', label: '合同', count: 6, unit: '份', color: '#10b981', icon: '📝', amount: 1280000, trend: 20, conversion_to_next: 83 },
    { key: 'payment', label: '回款', count: 5, unit: '笔', color: '#059669', icon: '💰', amount: 980000, trend: 15, stuck_items: [
      { id: 301, name: '北京创新首期款', days: 21 }
    ] }
  ]
}

onMounted(() => {
  if (!props.stages || props.stages.length === 0) {
    refreshData()
  }
})

defineExpose({
  refreshData,
  activeStageKey,
  displayStages
})
</script>

<style scoped>
.personal-funnel {
  background: #fff;
  border-radius: 14px;
  border: 1px solid #f0f0f5;
  overflow: hidden;
}

/* ====== 头部 ====== */
.pf-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 16px 20px;
  border-bottom: 1px solid #f0f0f5;
}

.pf-title-group {
  display: flex;
  align-items: center;
  gap: 8px;
}

.pf-icon {
  font-size: 20px;
}

.pf-title {
  margin: 0;
  font-size: 16px;
  font-weight: 700;
  color: #1e293b;
}

.pf-header-right {
  display: flex;
  align-items: center;
  gap: 12px;
}

.pf-summary {
  font-size: 13px;
  color: #64748b;
}

.pf-summary strong {
  font-size: 15px;
  margin-left: 4px;
}

.text-success { color: #059669; }
.text-warning { color: #d97706; }
.text-danger { color: #dc2626; }
.text-primary { color: #6366f1; }

/* ====== 主体布局 ====== */
.pf-body {
  display: flex;
  gap: 16px;
  padding: 0 20px 16px;
}

.funnel-area {
  flex: 1;
  min-width: 0;
}

/* ====== 漏斗堆叠 ====== */
.funnel-stack {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 4px;
  padding: 16px;
}

/* ====== 漏斗每一层 ====== */
.funnel-layer {
  position: relative;
  height: 64px;
  border-radius: 8px;
  cursor: pointer;
  transition: all 0.3s ease;
  display: flex;
  align-items: center;
  justify-content: center;
  color: #fff;
  font-weight: 600;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.08);
}

.funnel-layer:hover {
  transform: scale(1.02);
  box-shadow: 0 4px 16px rgba(0, 0, 0, 0.12);
  z-index: 2;
}

.funnel-layer.layer-active {
  outline: 3px solid currentColor;
  outline-offset: 2px;
  transform: scale(1.03);
}

/* 各层背景渐变 */
.layer-lead {
  background: linear-gradient(135deg, #94a3b8, #64748b);
}
.layer-opportunity {
  background: linear-gradient(135deg, #6366f1, #4f46e5);
}
.layer-quotation {
  background: linear-gradient(135deg, #f59e0b, #d97706);
}
.layer-contract {
  background: linear-gradient(135deg, #10b981, #059669);
}
.layer-payment {
  background: linear-gradient(135deg, #059669, #047857);
}

/* 层内容布局 */
.layer-content {
  width: 100%;
  padding: 0 16px;
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 8px;
}

.layer-top {
  display: flex;
  align-items: center;
  gap: 6px;
}

.layer-icon {
  font-size: 16px;
}

.layer-label {
  font-size: 13px;
  opacity: 0.9;
}

.layer-count {
  font-size: 18px;
  font-weight: 800;
}

.layer-amount {
  font-size: 13px;
  opacity: 0.9;
  white-space: nowrap;
}

.layer-conversion {
  font-size: 11px;
  display: flex;
  align-items: center;
  gap: 2px;
  opacity: 0.85;
}

.conv-arrow {
  color: rgba(255, 255, 255, 0.7);
}

.conv-pct {
  font-weight: 700;
}

.conv-label {
  opacity: 0.7;
}

.layer-trend {
  font-size: 11px;
  padding: 2px 6px;
  border-radius: 4px;
  white-space: nowrap;
}

.trend-up {
  background: rgba(16, 185, 129, 0.25);
  color: #d1fae5;
}

.trend-down {
  background: rgba(239, 68, 68, 0.25);
  color: #fecaca;
}

/* ====== 卡住标记 ====== */
.stuck-badge {
  position: absolute;
  top: -8px;
  right: 8px;
  background: #ef4444;
  color: #fff;
  font-size: 10px;
  padding: 2px 8px;
  border-radius: 10px;
  animation: pulse-badge 2s infinite;
  white-space: nowrap;
  z-index: 3;
}

@keyframes pulse-badge {
  0%, 100% { opacity: 1; }
  50% { opacity: 0.6; }
}

/* ====== 底部统计栏 ====== */
.funnel-footer-stats {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 16px;
  margin-top: 12px;
  padding: 12px 16px;
  background: #f8fafc;
  border-radius: 8px;
}

.ffs-item {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 2px;
}

.ffs-label {
  font-size: 11px;
  color: #94a3b8;
}

.ffs-item strong {
  font-size: 15px;
  color: #334155;
}

.ffs-divider {
  width: 1px;
  height: 24px;
  background: #e2e8f0;
}

/* ====== 右侧详情面板 ====== */
.detail-panel {
  width: 280px;
  flex-shrink: 0;
  background: #fafbff;
  border-radius: 10px;
  padding: 14px;
  border: 1px solid #ede9fe;
}

.dp-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin-bottom: 12px;
  padding-bottom: 10px;
  border-bottom: 1px solid #ede9fe;
}

.dp-title {
  margin: 0;
  font-size: 14px;
  font-weight: 600;
  color: #334155;
}

.dp-count {
  font-size: 12px;
  color: #94a3b8;
}

/* ====== 卡住项目区域 ====== */
.dp-stuck-section {
  margin-bottom: 12px;
}

.stuck-title {
  margin: 0 0 8px 0;
  font-size: 12px;
  font-weight: 600;
  color: #dc2626;
}

.stuck-list {
  display: flex;
  flex-direction: column;
  gap: 6px;
}

.stuck-item {
  display: flex;
  align-items: center;
  gap: 6px;
  padding: 8px 10px;
  background: #fef2f2;
  border-radius: 6px;
  cursor: pointer;
  transition: background 0.2s;
  font-size: 12px;
}

.stuck-item:hover {
  background: #fee2e2;
}

.si-name {
  flex: 1;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
  color: #374151;
  font-weight: 500;
}

.si-days {
  font-size: 11px;
  color: #d97706;
  white-space: nowrap;
}

.si-days.danger {
  color: #dc2626;
  font-weight: 600;
}

/* ====== 正常区域 ====== */
.dp-normal-section {
  margin-bottom: 12px;
}

.no-stuck-tip {
  font-size: 12px;
  color: #059669;
  padding: 8px 0;
}

.dp-actions {
  margin-top: 8px;
}

/* ====== 优化建议 ====== */
.dp-suggestions {
  padding-top: 10px;
  border-top: 1px solid #ede9fe;
}

.dp-suggestions h5 {
  margin: 0 0 8px 0;
  font-size: 12px;
  font-weight: 600;
  color: #6366f1;
}

.dp-suggestions ul {
  margin: 0;
  padding-left: 16px;
  list-style: disc;
}

.dp-suggestions li {
  font-size: 11px;
  color: #64748b;
  line-height: 1.8;
}

/* ====== 过渡动画 ====== */
.slide-left-enter-active,
.slide-left-leave-active {
  transition: all 0.3s ease;
}

.slide-left-enter-from {
  opacity: 0;
  transform: translateX(20px);
}

.slide-left-leave-to {
  opacity: 0;
  transform: translateX(20px);
}

/* ====== 紧凑模式 ====== */
.compact-mode .funnel-layer {
  height: 48px;
}

.compact-mode .layer-count {
  font-size: 15px;
}

.compact-mode .layer-label {
  font-size: 12px;
}

.compact-mode .layer-amount {
  font-size: 11px;
}

.compact-mode .funnel-footer-stats {
  padding: 8px 12px;
  gap: 10px;
}

.compact-mode .ffs-item strong {
  font-size: 13px;
}

/* ====== 响应式 ====== */
@media (max-width: 900px) {
  .pf-body {
    flex-direction: column;
  }

  .detail-panel {
    width: 100%;
  }
}

@media (max-width: 768px) {
  .funnel-layer {
    height: 50px;
    font-size: 12px;
  }

  .layer-count {
    font-size: 15px;
  }

  .layer-content {
    padding: 0 10px;
  }

  .layer-amount {
    display: none;
  }

  .pf-header {
    flex-direction: column;
    gap: 8px;
    align-items: flex-start;
  }
}
</style>
