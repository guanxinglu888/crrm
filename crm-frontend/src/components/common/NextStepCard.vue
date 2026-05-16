<template>
  <div class="next-step-card" :class="'priority-' + (suggestion?.priority || 'medium')">
    <div class="card-header">
      <span class="card-icon">📋</span>
      <span class="card-title">下一步行动</span>
      <el-tooltip content="根据当前业务状态智能推荐下一步操作" placement="top">
        <el-icon class="help-icon"><QuestionFilled /></el-icon>
      </el-tooltip>
    </div>

    <div v-if="loading" class="card-loading">
      <el-icon class="is-loading"><Loading /></el-icon>
      <span>分析中...</span>
    </div>

    <div v-else-if="error" class="card-error">
      <el-icon><WarningFilled /></el-icon>
      <span>{{ error }}</span>
      <el-button size="small" link @click="fetchSuggestion">重试</el-button>
    </div>

    <div v-else-if="suggestion" class="card-content">
      <div class="current-status">
        <div class="status-label">当前状态</div>
        <div class="status-value">
          <el-tag :type="getStatusTagType(suggestion.current_status)" size="small">
            {{ suggestion.current_status }}
          </el-tag>
          <span v-if="suggestion.context?.last_follow_days" class="follow-days">
            <span v-if="suggestion.context.last_follow_days > 7" class="warning">⚠️ {{ suggestion.context.last_follow_days }}天未跟进</span>
            <span v-else-if="suggestion.context.last_follow_days > 30" class="danger">🚨 {{ suggestion.context.last_follow_days }}天未跟进</span>
            <span v-else>{{ suggestion.context.last_follow_days }}天前跟进</span>
          </span>
        </div>
      </div>

      <div class="divider">
        <span class="arrow">↓</span>
      </div>

      <div class="next-action">
        <div class="action-label">建议操作</div>
        <div class="action-main" @click="handleMainAction">
          <span class="action-icon">{{ suggestion.action_icon || '➡️' }}</span>
          <span class="action-text">{{ suggestion.action_label || suggestion.next_action }}</span>
        </div>
        <div class="action-desc">{{ suggestion.description }}</div>
        <el-button
          type="primary"
          size="default"
          class="action-btn"
          @click="handleMainAction"
        >
          {{ suggestion.action_icon }} {{ suggestion.action_label || suggestion.next_action }}
        </el-button>
      </div>

      <div v-if="suggestion.tips && suggestion.tips.length > 0" class="tips-section">
        <div v-for="(tip, index) in suggestion.tips" :key="index" class="tip-item">
          {{ tip }}
        </div>
      </div>

      <div class="quick-actions">
        <div class="quick-label">快捷操作</div>
        <div class="quick-buttons">
          <el-button
            v-if="showQuickAction('follow')"
            size="small"
            @click="handleQuickAction('follow')"
          >
            📝 跟进
          </el-button>
          <el-button
            v-if="showQuickAction('call')"
            size="small"
            @click="handleQuickAction('call')"
          >
            📞 拨号
          </el-button>
          <el-button
            v-if="showQuickAction('create_opportunity') && suggestion.action_type !== 'create_opportunity'"
            size="small"
            @click="handleQuickAction('create_opportunity')"
          >
            🏆 商机
          </el-button>
        </div>
      </div>

      <div class="context-info" v-if="hasContext">
        <template v-if="suggestion.context?.opportunity_count > 0">
          <span class="context-tag">🗂 {{ suggestion.context.opportunity_count }}个商机</span>
        </template>
        <template v-if="suggestion.context?.contract_count > 0">
          <span class="context-tag">📄 {{ suggestion.context.contract_count }}份合同</span>
        </template>
      </div>
    </div>

    <div v-else class="card-empty">
      <span>暂无建议</span>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted, watch } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { QuestionFilled, WarningFilled, Loading } from '@element-plus/icons-vue'
import request from '@/api/request'

const props = defineProps<{
  entityType: string
  entityId: number | string
  status?: any
}>()

const emit = defineEmits<{
  (e: 'action', action: string, data?: any): void
  (e: 'suggestion-loaded', suggestion: any): void
}>()

const router = useRouter()
const loading = ref(false)
const error = ref<string | null>(null)
const suggestion = ref<any>(null)

const hasContext = computed(() => {
  if (!suggestion.value?.context) return false
  const ctx = suggestion.value.context
  return ctx.opportunity_count > 0 || ctx.contract_count > 0
})

function getStatusTagType(status: string): string {
  if (!status) return 'info'
  if (status.includes('公海')) return 'warning'
  if (status.includes('私有') || status.includes('跟进')) return 'primary'
  if (status.includes('成交') || status.includes('赢单')) return 'success'
  if (status.includes('流失')) return 'danger'
  return 'info'
}

function showQuickAction(action: string): boolean {
  if (!suggestion.value?.quick_actions) return false
  return suggestion.value.quick_actions.includes(action)
}

async function fetchSuggestion() {
  if (!props.entityType || !props.entityId) return

  loading.value = true
  error.value = null

  try {
    const params: Record<string, any> = {
      entity_type: props.entityType,
      entity_id: props.entityId
    }
    if (props.status !== undefined) {
      params.status = props.status
    }

    const res = await request.get('/workflow/suggest-next', { params })

    if (res.code === 200 && res.data) {
      suggestion.value = res.data
      emit('suggestion-loaded', suggestion.value)
    } else {
      error.value = res.message || '获取建议失败'
    }
  } catch (e: any) {
    console.error('获取建议失败:', e)
    error.value = e.message || '网络错误，请重试'
  } finally {
    loading.value = false
  }
}

function handleMainAction() {
  if (!suggestion.value) return

  const actionType = suggestion.value.action_type
  const actionUrl = suggestion.value.action_url

  emit('action', actionType, suggestion.value)

  if (actionUrl) {
    router.push(actionUrl)
  }
}

async function handleQuickAction(actionType: string) {
  if (!suggestion.value) return

  try {
    const res = await request.post('/workflow/quick-action', {
      action_type: actionType,
      entity_type: props.entityType,
      entity_id: props.entityId
    })

    if (res.code === 200 && res.data) {
      const data = res.data

      if (data.redirect_url) {
        router.push(data.redirect_url)
      } else if (data.action === 'call' && data.phone) {
        window.location.href = 'tel:' + data.phone
        ElMessage.success('正在拨打: ' + data.phone)
      }

      emit('action', actionType, data)
    }
  } catch (e: any) {
    ElMessage.error(e.message || '操作失败')
  }
}

watch(() => [props.entityType, props.entityId, props.status], () => {
  fetchSuggestion()
}, { immediate: true })

onMounted(() => {
  fetchSuggestion()
})

defineExpose({
  refresh: fetchSuggestion
})
</script>

<style scoped>
.next-step-card {
  background: #fff;
  border-radius: 12px;
  box-shadow: 0 2px 12px rgba(0, 0, 0, 0.08);
  overflow: hidden;
  border: 1px solid #ebeef5;
}

.card-header {
  display: flex;
  align-items: center;
  padding: 14px 16px;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: #fff;
  gap: 8px;
}

.card-icon {
  font-size: 18px;
}

.card-title {
  font-weight: 600;
  font-size: 15px;
  flex: 1;
}

.help-icon {
  cursor: help;
  opacity: 0.7;
}

.help-icon:hover {
  opacity: 1;
}

.card-loading {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 8px;
  padding: 40px 16px;
  color: #909399;
}

.card-error {
  display: flex;
  align-items: center;
  justify-content: center;
  flex-direction: column;
  gap: 8px;
  padding: 30px 16px;
  color: #f56c6c;
}

.card-empty {
  display: flex;
  align-items: center;
  justify-content: center;
  padding: 40px 16px;
  color: #909399;
}

.card-content {
  padding: 16px;
}

.current-status {
  margin-bottom: 12px;
}

.status-label {
  font-size: 12px;
  color: #909399;
  margin-bottom: 6px;
}

.status-value {
  display: flex;
  align-items: center;
  flex-wrap: wrap;
  gap: 8px;
}

.follow-days {
  font-size: 12px;
  color: #909399;
}

.follow-days .warning {
  color: #e6a23c;
}

.follow-days .danger {
  color: #f56c6c;
}

.divider {
  display: flex;
  align-items: center;
  justify-content: center;
  margin: 12px 0;
}

.arrow {
  font-size: 20px;
  color: #409eff;
}

.next-action {
  text-align: center;
  margin-bottom: 16px;
}

.action-label {
  font-size: 12px;
  color: #909399;
  margin-bottom: 8px;
}

.action-main {
  display: inline-flex;
  align-items: center;
  gap: 8px;
  padding: 12px 20px;
  background: linear-gradient(135deg, #f0f9ff 0%, #e0f2fe 100%);
  border-radius: 10px;
  cursor: pointer;
  transition: all 0.2s;
  margin-bottom: 10px;
}

.action-main:hover {
  transform: translateY(-2px);
  box-shadow: 0 4px 12px rgba(64, 158, 255, 0.2);
}

.action-icon {
  font-size: 24px;
}

.action-text {
  font-size: 16px;
  font-weight: 600;
  color: #303133;
}

.action-desc {
  font-size: 13px;
  color: #606266;
  margin-bottom: 12px;
  line-height: 1.5;
}

.action-btn {
  width: 100%;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  border: none;
  color: #fff;
  font-weight: 500;
  padding: 10px 20px;
  border-radius: 8px;
}

.action-btn:hover {
  opacity: 0.9;
  transform: translateY(-1px);
}

.tips-section {
  background: #fffbe6;
  border-radius: 8px;
  padding: 10px 12px;
  margin-bottom: 14px;
}

.tip-item {
  font-size: 12px;
  color: #7c6a1a;
  line-height: 1.6;
  padding: 2px 0;
}

.quick-actions {
  border-top: 1px dashed #ebeef5;
  padding-top: 12px;
  margin-top: 12px;
}

.quick-label {
  font-size: 12px;
  color: #909399;
  margin-bottom: 8px;
}

.quick-buttons {
  display: flex;
  gap: 8px;
  flex-wrap: wrap;
}

.quick-buttons .el-button {
  flex: 1;
  min-width: 70px;
}

.context-info {
  display: flex;
  gap: 8px;
  flex-wrap: wrap;
  margin-top: 12px;
  padding-top: 12px;
  border-top: 1px dashed #ebeef5;
}

.context-tag {
  font-size: 11px;
  padding: 2px 8px;
  background: #f4f4f5;
  border-radius: 4px;
  color: #606266;
}

.next-step-card.priority-critical .card-header {
  background: linear-gradient(135deg, #f56c6c 0%, #e64a4a 100%);
}

.next-step-card.priority-high .card-header {
  background: linear-gradient(135deg, #e6a23c 0%, #d8922a 100%);
}

.next-step-card.priority-medium .card-header {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
}

.next-step-card.priority-low .card-header {
  background: linear-gradient(135deg, #909399 0%, #787878 100%);
}
</style>
