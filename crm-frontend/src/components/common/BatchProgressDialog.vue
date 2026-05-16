<template>
  <div class="batch-progress-overlay" v-if="visible">
    <div class="progress-card">
      <!-- 标题栏 -->
      <div class="progress-header">
        <span class="progress-title">📦 批量操作进行中</span>
        <el-button v-if="!progress.isComplete" type="danger" text size="small" @click="$emit('cancel')">
          取消
        </el-button>
      </div>

      <!-- 进度条 -->
      <el-progress 
        :percentage="progress.percent" 
        :status="progress.failed > 0 ? 'exception' : (progress.isComplete ? 'success' : '')"
        :stroke-width="12"
        style="margin: 16px 0;"
      />

      <!-- 统计信息 -->
      <div class="progress-stats">
        <div class="stat-item">
          <span class="stat-label">总数</span>
          <span class="stat-value">{{ progress.total }}</span>
        </div>
        <div class="stat-item success">
          <span class="stat-label">成功</span>
          <span class="stat-value">{{ progress.completed }}</span>
        </div>
        <div class="stat-item danger">
          <span class="stat-label">失败</span>
          <span class="stat-value">{{ progress.failed }}</span>
        </div>
        <div class="stat-item info">
          <span class="stat-label">耗时</span>
          <span class="stat-value">{{ formatDuration(progress.elapsed) }}</span>
        </div>
      </div>

      <!-- 状态文字 -->
      <div class="progress-status-text">{{ progress.statusText }}</div>

      <!-- 预计剩余时间 -->
      <div class="progress-remaining" v-if="!progress.isComplete && progress.remaining > 0">
        ⏱️ 预计剩余：{{ formatDuration(progress.remaining) }}
      </div>

      <!-- 完成后的操作按钮 -->
      <div class="progress-actions" v-if="progress.isComplete">
        <el-button type="primary" @click="$emit('close')">确定</el-button>
        <el-button v-if="progress.completed > 0 && progress.total > 0" @click="$emit('viewResult')">
          查看结果
        </el-button>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { computed } from 'vue'
import type { BatchProgress } from '@/utils/batchProgress'

const props = defineProps<{
  visible: boolean
  progress: BatchProgress
}>()

defineEmits<{
  (e: 'cancel'): void
  (e: 'close'): void
  (e: 'viewResult'): void
}>()

function formatDuration(ms: number): string {
  if (ms < 1000) return ms + 'ms'
  if (ms < 60000) return (ms / 1000).toFixed(1) + 's'
  const min = Math.floor(ms / 60000)
  const sec = Math.floor((ms % 60000) / 1000)
  return min + 'm ' + sec + 's'
}
</script>

<style scoped>
.batch-progress-overlay {
  position: fixed;
  inset: 0;
  background: rgba(0, 0, 0, 0.5);
  z-index: 9999;
  display: flex;
  align-items: center;
  justify-content: center;
  animation: fadeIn 0.2s ease;
}
@keyframes fadeIn {
  from { opacity: 0; }
  to { opacity: 1; }
}

.progress-card {
  background: white;
  border-radius: 14px;
  padding: 24px;
  width: 420px;
  max-width: 90vw;
  box-shadow: 0 20px 60px rgba(0, 0, 0, 0.25);
  animation: slideUp 0.3s cubic-bezier(0.34, 1.56, 0.64, 1);
}
@keyframes slideUp {
  from { opacity: 0; transform: translateY(30px) scale(0.95); }
  to { opacity: 1; transform: translateY(0) scale(1); }
}

.progress-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 8px;
}
.progress-title {
  font-size: 16px;
  font-weight: 700;
  color: #303133;
}

.progress-stats {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 12px;
  margin-top: 8px;
}
.stat-item {
  text-align: center;
  padding: 10px 6px;
  background: #f5f7fa;
  border-radius: 8px;
}
.stat-item.success { background: #f0f9eb; }
.stat-item.danger { background: #fef0f0; }
.stat-item.info { background: #ecf5ff; }

.stat-label {
  font-size: 11px;
  color: #909399;
  display: block;
  margin-bottom: 4px;
}
.stat-value {
  font-size: 18px;
  font-weight: 700;
  color: #303133;
}
.stat-item.success .stat-value { color: #67c23a; }
.stat-item.danger .stat-value { color: #f56c6c; }
.stat-item.info .stat-value { color: #409eff; }

.progress-status-text {
  text-align: center;
  font-size: 13px;
  color: #606266;
  margin-top: 12px;
}
.progress-remaining {
  text-align: center;
  font-size: 12px;
  color: #b0b0b0;
  margin-top: 4px;
}

.progress-actions {
  display: flex;
  justify-content: center;
  gap: 10px;
  margin-top: 18px;
  padding-top: 16px;
  border-top: 1px solid #ebeef5;
}
</style>
