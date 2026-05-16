<template>
  <Teleport to="body">
    <transition name="tour-fade">
      <div v-if="isActive" class="tour-overlay" @click.self="onOverlayClick">
        <!-- 步骤内容卡片 -->
        <div class="tour-card" :class="['tour-pos-' + (currentStep?.placement || 'bottom'), { 'tour-card-center': currentStep?.placement === 'center' }]">
          <!-- 进度条 -->
          <div class="tour-progress">
            <el-progress :percentage="progressPercent" :show-text="false" :stroke-width="4" color="#409eff" />
            <span class="step-count">{{ currentStepIdx + 1 }} / {{ totalSteps }}</span>
          </div>

          <!-- 内容区 -->
          <div class="tour-body">
            <div class="tour-icon">{{ currentStep?.icon || '💡' }}</div>
            <h4 class="tour-title">{{ currentStep?.title }}</h4>
            <div class="tour-content">{{ currentStep?.content }}</div>
          </div>

          <!-- 操作按钮 -->
          <div class="tour-actions">
            <el-button size="small" @click="onSkip" text type="info">跳过引导</el-button>
            <div class="tour-nav-btns">
              <el-button size="small" @click="onPrev" :disabled="isFirst">← 上一步</el-button>
              <el-button size="small" type="primary" @click="onNext">
                {{ isLast ? '完成引导 ✅' : '下一步 →' }}
              </el-button>
            </div>
          </div>

          <!-- 操作提示按钮（如果有actionLabel） -->
          <div class="tour-action-hint" v-if="currentStep?.actionLabel">
            <el-button type="success" size="small" round @click="onExecuteAction">
              {{ currentStep.actionLabel }}
            </el-button>
          </div>
        </div>

        <!-- 右下角：关闭按钮 -->
        <button class="tour-close-btn" @click="onClose" title="退出引导">✕</button>
      </div>
    </transition>
  </Teleport>
</template>

<script setup lang="ts">
import { computed } from 'vue'
import type { TourStep } from '@/composables/useWelcomeTour'

const props = defineProps<{
  isActive: boolean
  currentStep: TourStep | undefined
  currentStepIdx: number
  totalSteps: number
  progressPercent: number
}>()

const emit = defineEmits<{
  (e: 'next'): void
  (e: 'prev'): void
  (e: 'close'): void
  (e: 'skip'): void
  (e: 'executeAction'): void
  (e: 'overlayClick'): void
}>()

const isFirst = computed(() => props.currentStepIdx === 0)
const isLast = computed(() => props.currentStepIdx >= props.totalSteps - 1)

function onNext() { emit('next') }
function onPrev() { emit('prev') }
function onClose() { emit('close') }
function onSkip() { emit('skip') }
function onExecuteAction() { emit('executeAction') }
function onOverlayClick() { emit('overlayClick') }
</script>

<style scoped>
.tour-overlay {
  position: fixed;
  inset: 0;
  background: rgba(0, 0, 0, 0.5);
  z-index: 10000;
  display: flex;
  align-items: center;
  justify-content: center;
}

.tour-card {
  background: white;
  border-radius: 14px;
  box-shadow: 0 20px 60px rgba(0, 0, 0, 0.25);
  width: 400px;
  max-width: 90vw;
  overflow: hidden;
  animation: tourCardIn 0.35s cubic-bezier(0.34, 1.56, 0.64, 1);
}
@keyframes tourCardIn {
  from { opacity: 0; transform: scale(0.85) translateY(20px); }
  to { opacity: 1; transform: scale(1) translateY(0); }
}

.tour-card-center {
  margin: auto;
}

.tour-progress {
  padding: 12px 18px 8px;
  position: relative;
}
.step-count {
  position: absolute;
  right: 18px;
  top: 10px;
  font-size: 12px;
  color: #909399;
  font-weight: 500;
}

.tour-body {
  padding: 4px 24px 16px;
  text-align: center;
}
.tour-icon {
  font-size: 42px;
  margin-bottom: 10px;
  line-height: 1;
}
.tour-title {
  font-size: 17px;
  font-weight: 700;
  color: #303133;
  margin: 0 0 10px;
}
.tour-content {
  font-size: 14px;
  color: #606266;
  line-height: 1.7;
}
.tour-content :deep(kbd) {
  padding: 2px 6px;
  background: #f5f7fa;
  border: 1px solid #dcdfe6;
  border-radius: 4px;
  font-family: Consolas, monospace;
  font-size: 12px;
}

.tour-actions {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 14px 20px;
  border-top: 1px solid #f0f2f5;
  background: #fafbfc;
}
.tour-nav-btns {
  display: flex;
  gap: 8px;
}

.tour-action-hint {
  text-align: center;
  padding: 10px 20px 18px;
  border-top: 1px dashed #e4e7ed;
}

.tour-close-btn {
  position: absolute;
  top: 16px;
  right: 16px;
  width: 28px;
  height: 28px;
  border: none;
  background: rgba(255,255,255,0.9);
  border-radius: 50%;
  cursor: pointer;
  font-size: 14px;
  display: flex;
  align-items: center;
  justify-content: center;
  transition: all 0.2s;
  z-index: 10;
}
.tour-close-btn:hover {
  background: #f56c6c;
  color: white;
  transform: rotate(90deg);
}

/* 过渡动画 */
.tour-fade-enter-active,
.tour-fade-leave-active {
  transition: opacity 0.25s ease;
}
.tour-fade-enter-from,
.tour-fade-leave-to {
  opacity: 0;
}
</style>
