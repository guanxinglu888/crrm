<template>
  <div class="notification-bell-wrapper">
    <!-- 🔔 铃铛按钮 -->
    <el-badge :value="unreadCount" :hidden="unreadCount === 0" :max="99" class="bell-badge">
      <button type="button" class="bell-button" @click.stop="togglePanel" :class="{ 'has-unread': unreadCount > 0 }" aria-label="通知中心">
        <span class="bell-icon" aria-hidden="true">🔔</span>
        <!-- 脉冲动画（有未读时） -->
        <span v-if="unreadCount > 0 && !showPanel" class="pulse-ring" aria-hidden="true"></span>
      </button>
    </el-badge>

    <!-- 通知面板（点击展开） -->
    <transition name="notification-slide">
      <div v-if="showPanel" class="notification-panel" @click.stop>
        <!-- 面板头部 -->
        <div class="panel-header">
          <h4 class="panel-title">🔔 消息通知</h4>
          <div class="header-actions">
            <el-button text size="small" type="primary" @click="handleMarkAllRead" :disabled="unreadCount === 0">
              全部已读
            </el-button>
            <el-button text size="small" @click="togglePanel">✕</el-button>
          </div>
        </div>

        <!-- 类型筛选Tab -->
        <div class="type-tabs">
          <button
            v-for="(config, type) in NOTIFICATION_CONFIG"
            :key="type"
            class="type-tab"
            :class="{ active: activeTypeFilter === type }"
            @click="activeTypeFilter = type"
          >
            {{ config.icon }} {{ config.label }}
            <span class="type-count" v-if="getTypeUnreadCount(type) > 0">{{ getTypeUnreadCount(type) }}</span>
          </button>
        </div>

        <!-- 通知列表 -->
        <div class="notification-list" v-loading="loading">
          <template v-if="filteredNotifications.length > 0">
            <div
              v-for="item in filteredNotifications"
              :key="item.id"
              class="notification-item"
              :class="{ 'is-unread': !item.is_read, ['priority-' + item.priority]: true }"
              @click="handleItemClick(item)"
            >
              <!-- 图标 -->
              <div class="item-icon" :style="{ background: NOTIFICATION_CONFIG[item.type]?.color + '15' }">
                {{ NOTIFICATION_CONFIG[item.type]?.icon }}
              </div>

              <!-- 内容 -->
              <div class="item-content">
                <div class="item-header">
                  <span class="item-title">{{ item.title }}</span>
                  <span class="item-time">{{ formatTime(item.created_at) }}</span>
                </div>
                <p class="item-desc">{{ item.content }}</p>
                <div class="item-meta" v-if="item.source_user">
                  <span class="source-user">来自: {{ item.source_user }}</span>
                </div>

                <!-- 操作按钮 -->
                <div class="item-actions" v-if="item.action_url || item.action_text">
                  <el-button size="small" type="primary" link @click.stop="handleAction(item)">
                    {{ item.action_text || '查看详情' }} →
                  </el-button>
                </div>
              </div>

              <!-- 未读标记 -->
              <div class="unread-dot" v-if="!item.is_read"></div>
            </div>
          </template>

          <!-- 空状态 -->
          <div v-else class="empty-state">
            <span class="empty-icon">📭</span>
            <p>暂无{{ activeTypeFilter === 'all' ? '' : NOTIFICATION_CONFIG[activeTypeFilter]?.label }}通知</p>
          </div>
        </div>

        <!-- 面板底部 -->
        <div class="panel-footer">
          <el-button text size="small" @click="handleClearRead" :disabled="readCount === 0">
            清空已读 ({{ readCount }})
          </el-button>
          <span class="footer-hint">{{ notifications.length }} 条通知</span>
        </div>
      </div>
    </transition>

    <!-- 点击外部关闭 -->
    <div v-if="showPanel" class="notification-overlay" @click="togglePanel"></div>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted, onUnmounted } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { useNotification, type NotificationItem, NOTIFICATION_CONFIG } from '@/composables/useNotification'

const props = defineProps<{
  // 可选的外部通知系统实例（如果不传则内部创建）
  notificationSystem?: ReturnType<typeof useNotification>
}>()

const emit = defineEmits<{
  (e: 'action', item: NotificationItem): void
}>()

const router = useRouter()

// 使用传入的通知系统或创建新的
const notifySystem = props.notificationSystem || useNotification()
const {
  notifications,
  unreadCount,
  notify,
  markAsRead,
  markAllRead,
  removeNotification,
  clearAllRead
} = notifySystem

// 内部状态
const showPanel = ref(false)
const loading = ref(false)
const activeTypeFilter = ref<string>('all')

// 计算属性
const filteredNotifications = computed(() => {
  if (activeTypeFilter.value === 'all') return notifications.value
  return notifications.value.filter(n => n.type === activeTypeFilter.value)
})

const readCount = computed(() => notifications.value.filter(n => n.is_read).length)

// 方法
function togglePanel() {
  showPanel.value = !showPanel.value
}

function getTypeUnreadCount(type: string): number {
  return notifications.value.filter(n => !n.is_read && n.type === type).length
}

function handleItemClick(item: NotificationItem) {
  if (!item.is_read) markAsRead(item.id)
}

async function handleAction(item: NotificationItem) {
  if (!item.is_read) markAsRead(item.id)
  
  if (item.action_url) {
    showPanel.value = false
    await router.push(item.action_url)
  }
  
  emit('action', item)
}

async function handleMarkAllRead() {
  await markAllRead()
  ElMessage.success('已全部标记为已读')
}

function handleClearRead() {
  clearAllRead()
  ElMessage.info('已清空已读通知')
}

function formatTime(date: Date): string {
  const now = new Date()
  const diff = now.getTime() - date.getTime()
  
  if (diff < 60000) return '刚刚'
  if (diff < 3600000) return Math.floor(diff / 60000) + '分钟前'
  if (diff < 86400000) return Math.floor(diff / 3600000) + '小时前'
  if (diff < 604800000) return Math.floor(diff / 86400000) + '天前'
  
  return date.toLocaleDateString('zh-CN', { month: 'short', day: 'numeric' })
}

// 点击外部关闭
function handleClickOutside(e: MouseEvent) {
  const target = e.target as HTMLElement
  if (!target.closest('.notification-bell-wrapper')) {
    showPanel.value = false
  }
}

onMounted(() => {
  document.addEventListener('click', handleClickOutside)
  if (!props.notificationSystem) {
    notifySystem.init()
  }
})

onUnmounted(() => {
  document.removeEventListener('click', handleClickOutside)
  if (!props.notificationSystem) {
    notifySystem.destroy()
  }
})

defineExpose({ notify })
</script>

<style scoped>
.notification-bell-wrapper {
  position: relative;
  display: inline-flex;
  align-items: center;
}

.bell-badge {
  cursor: pointer;
}

.bell-button {
  width: 40px;
  height: 40px;
  border-radius: 10px;
  display: flex;
  align-items: center;
  justify-content: center;
  cursor: pointer;
  transition: background-color 0.2s ease, transform 0.2s ease;
  position: relative;
  background: #f5f7fa;
  border: none;
  padding: 0;
  font: inherit;
  color: inherit;
}
.bell-button:hover {
  background: #ecf5ff;
  transform: scale(1.05);
}
.bell-button.has-unread {
  animation: bellShake 0.5s ease-in-out infinite;
}
@keyframes bellShake {
  0%, 100% { transform: rotate(0); }
  25% { transform: rotate(8deg); }
  75% { transform: rotate(-8deg); }
}

.bell-icon {
  font-size: 20px;
  line-height: 1;
}

.pulse-ring {
  position: absolute;
  top: -2px;
  right: -2px;
  width: 12px;
  height: 12px;
  background: #f56c6c;
  border-radius: 50%;
  animation: pulseRing 1.5s ease-out infinite;
}
@keyframes pulseRing {
  0% { transform: scale(1); opacity: 1; box-shadow: 0 0 0 0 rgba(245, 108, 108, 0.4); }
  100% { transform: scale(2); opacity: 0; box-shadow: 0 0 0 10px rgba(245, 108, 108, 0); }
}

/* 通知面板 */
.notification-panel {
  position: absolute;
  top: 50px;
  right: 0;
  width: 400px;
  max-height: 520px;
  background: white;
  border-radius: 14px;
  box-shadow: 0 8px 32px rgba(0, 0, 0, 0.15);
  z-index: 9999;
  display: flex;
  flex-direction: column;
  overflow: hidden;
  animation: panelSlideIn 0.25s cubic-bezier(0.34, 1.56, 0.64, 1);
}
@keyframes panelSlideIn {
  from { opacity: 0; transform: translateY(-10px) scale(0.95); }
  to { opacity: 1; transform: translateY(0) scale(1); }
}

.panel-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 16px 18px;
  border-bottom: 1px solid #f0f2f5;
  background: linear-gradient(135deg, #fafbfc 0%, #f5f7fa 100%);
}
.panel-title {
  margin: 0;
  font-size: 16px;
  font-weight: 700;
  color: #303133;
}
.header-actions {
  display: flex;
  gap: 4px;
}

/* 类型Tab */
.type-tabs {
  display: flex;
  padding: 8px 12px;
  gap: 6px;
  border-bottom: 1px solid #f0f2f5;
  overflow-x: auto;
}
.type-tab {
  flex-shrink: 0;
  padding: 5px 12px;
  border-radius: 16px;
  font-size: 12px;
  color: #606266;
  background: #f5f7fa;
  border: none;
  cursor: pointer;
  transition: background-color 0.2s, color 0.2s;
  display: flex;
  align-items: center;
  gap: 3px;
}
.type-tab:hover { background: #ecf5ff; color: #409eff; }
.type-tab.active {
  background: #409eff;
  color: white;
}
.type-count {
  background: rgba(255,255,255,0.9);
  color: #409eff;
  font-size: 10px;
  padding: 1px 5px;
  border-radius: 8px;
  font-weight: 600;
}
.type-tab.active .type-count {
  background: rgba(255,255,255,0.3);
  color: white;
}

/* 通知列表 */
.notification-list {
  flex: 1;
  overflow-y: auto;
  padding: 8px 0;
}
.notification-item {
  display: flex;
  align-items: flex-start;
  gap: 12px;
  padding: 14px 18px;
  cursor: pointer;
  transition: background 0.15s;
  position: relative;
}
.notification-item:hover { background: #f5f7fa; }
.notification-item.is-unread { background: #ecf5ff; }
.notification-item.priority-high { border-left: 3px solid #f56c6c; }
.notification-item.priority-urgent {
  border-left: 3px solid #f56c6c;
  animation: urgentPulse 1.5s ease-in-out infinite;
}
@keyframes urgentPulse {
  0%, 100% { background-color: #fef0f0; }
  50% { background-color: #fde2e2; }
}

.item-icon {
  width: 38px;
  height: 38px;
  border-radius: 10px;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 18px;
  flex-shrink: 0;
}

.item-content { flex: 1; min-width: 0; }
.item-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 4px;
}
.item-title {
  font-size: 13px;
  font-weight: 600;
  color: #303133;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}
.item-time {
  font-size: 11px;
  color: #b0b0b0;
  flex-shrink: 0;
  margin-left: 8px;
}
.item-desc {
  font-size: 12px;
  color: #606266;
  line-height: 1.5;
  margin: 0 0 4px;
  display: -webkit-box;
  -webkit-line-clamp: 2;
  -webkit-box-orient: vertical;
  overflow: hidden;
}
.item-meta { font-size: 11px; color: #909399; }
.source-user { color: #409eff; }

.item-actions { margin-top: 6px; }

.unread-dot {
  position: absolute;
  top: 16px;
  right: 14px;
  width: 8px;
  height: 8px;
  background: #409eff;
  border-radius: 50%;
  flex-shrink: 0;
}

/* 空状态 */
.empty-state {
  text-align: center;
  padding: 48px 20px;
  color: #b0b0b0;
}
.empty-icon { font-size: 40px; display: block; margin-bottom: 8px; }

/* 底部 */
.panel-footer {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 10px 18px;
  border-top: 1px solid #f0f2f5;
  background: #fafbfc;
  font-size: 11px;
  color: #b0b0b0;
}

/* 遮罩层 */
.notification-overlay {
  position: fixed;
  inset: 0;
  z-index: 9998;
}

/* 过渡动画 */
.notification-slide-enter-active,
.notification-slide-leave-active {
  transition: opacity 0.25s ease, transform 0.25s ease;
}
.notification-slide-enter-from,
.notification-slide-leave-to {
  opacity: 0;
  transform: translateY(-10px) scale(0.95);
}
</style>
