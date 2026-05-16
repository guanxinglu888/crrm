<template>
  <div class="quick-actions">
    <!-- 悬浮快捷按钮 -->
    <el-badge :value="pendingCount" :hidden="pendingCount === 0" :max="99">
      <div class="fab" @click="fabExpanded = !fabExpanded">
        <el-icon v-if="!fabExpanded"><Plus /></el-icon>
        <el-icon v-else><Close /></el-icon>
      </div>
    </el-badge>

    <!-- 快捷菜单 -->
    <transition name="fab-menu">
      <div v-if="fabExpanded" class="fab-menu">
        <div class="fab-menu-item" @click="handleQuickAction('customer')">
          <div class="fab-icon" style="background: #667eea">
            <el-icon><User /></el-icon>
          </div>
          <span>新建客户</span>
        </div>
        <div class="fab-menu-item" @click="handleQuickAction('opportunity')">
          <div class="fab-icon" style="background: #10b981">
            <el-icon><TrendCharts /></el-icon>
          </div>
          <span>新建商机</span>
        </div>
        <div class="fab-menu-item" @click="handleQuickAction('contract')">
          <div class="fab-icon" style="background: #f59e0b">
            <el-icon><Document /></el-icon>
          </div>
          <span>新建合同</span>
        </div>
        <div class="fab-menu-item" @click="handleQuickAction('follow')">
          <div class="fab-icon" style="background: #ec4899">
            <el-icon><Phone /></el-icon>
          </div>
          <span>新建回访</span>
        </div>
        <div class="fab-menu-item" @click="handleQuickAction('reminder')">
          <div class="fab-icon" style="background: #6366f1">
            <el-icon><Bell /></el-icon>
          </div>
          <span>新建提醒</span>
        </div>
      </div>
    </transition>

    <!-- 遮罩层 -->
    <transition name="fade">
      <div v-if="fabExpanded" class="fab-overlay" @click="fabExpanded = false"></div>
    </transition>

    <!-- 快捷键提示 -->
    <div v-if="showShortcuts" class="shortcuts-hint">
      <div class="hint-title">快捷键</div>
      <div class="hint-list">
        <div class="hint-item"><kbd>N</kbd> 新建</div>
        <div class="hint-item"><kbd>S</kbd> 搜索</div>
        <div class="hint-item"><kbd>R</kbd> 刷新</div>
        <div class="hint-item"><kbd>Esc</kbd> 关闭</div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted, onUnmounted, computed } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { Plus, Close, User, TrendCharts, Document, Phone, Bell } from '@element-plus/icons-vue'
import request from '@/api/request'

const router = useRouter()
const fabExpanded = ref(false)
const showShortcuts = ref(false)
const pendingCount = ref(0)

const handleQuickAction = (type) => {
  fabExpanded.value = false
  const routes = {
    customer: { path: '/customer', query: { action: 'create' } },
    opportunity: { path: '/opportunity', query: { action: 'create' } },
    contract: { path: '/contract', query: { action: 'create' } },
    follow: { path: '/follow-up', query: { action: 'create' } },
    reminder: { path: '/schedule', query: { action: 'create' } }
  }
  router.push(routes[type])
}

const handleKeydown = (e) => {
  if (e.target.tagName === 'INPUT' || e.target.tagName === 'TEXTAREA') return

  if (e.key === 'n' || e.key === 'N') {
    fabExpanded.value = !fabExpanded.value
    if (fabExpanded.value) {
      e.preventDefault()
    }
  } else if (e.key === 's' || e.key === 'S') {
    const searchInput = document.querySelector('.search-bar input, .el-input__inner')
    if (searchInput) {
      searchInput.focus()
    }
  } else if (e.key === 'r' || e.key === 'R') {
    window.location.reload()
  } else if (e.key === 'Escape') {
    fabExpanded.value = false
  } else if (e.key === '?') {
    showShortcuts.value = !showShortcuts.value
  }
}

const loadPendingCount = async () => {
  try {
    const res = await request.get('/dashboard/quick-stats')
    if (res && res.data) {
      pendingCount.value = res.data.total_pending || 0
    }
  } catch (e) {
    console.error('加载待办数量失败', e)
  }
}

onMounted(() => {
  document.addEventListener('keydown', handleKeydown)
  loadPendingCount()
})

onUnmounted(() => {
  document.removeEventListener('keydown', handleKeydown)
})
</script>

<style scoped>
.quick-actions {
  position: fixed;
  right: 20px;
  bottom: 20px;
  z-index: 1000;
}

.fab {
  width: 56px;
  height: 56px;
  border-radius: 50%;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: #fff;
  display: flex;
  align-items: center;
  justify-content: center;
  cursor: pointer;
  box-shadow: 0 4px 12px rgba(102, 126, 234, 0.4);
  transition: all 0.3s;
}

.fab:hover {
  transform: scale(1.1);
  box-shadow: 0 6px 20px rgba(102, 126, 234, 0.6);
}

.fab:active {
  transform: scale(0.95);
}

.fab-menu {
  position: absolute;
  bottom: 70px;
  right: 0;
  display: flex;
  flex-direction: column;
  gap: 10px;
  min-width: 160px;
}

.fab-menu-item {
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 12px 16px;
  background: #fff;
  border-radius: 8px;
  cursor: pointer;
  box-shadow: 0 2px 12px rgba(0, 0, 0, 0.1);
  transition: all 0.2s;
}

.fab-menu-item:hover {
  background: #f5f7fa;
  transform: translateX(-5px);
}

.fab-icon {
  width: 32px;
  height: 32px;
  border-radius: 8px;
  display: flex;
  align-items: center;
  justify-content: center;
  color: #fff;
}

.fab-menu-item span {
  font-size: 14px;
  color: #303133;
}

.fab-overlay {
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background: rgba(0, 0, 0, 0.3);
  z-index: -1;
}

.shortcuts-hint {
  position: fixed;
  left: 20px;
  bottom: 20px;
  background: rgba(0, 0, 0, 0.8);
  color: #fff;
  padding: 16px;
  border-radius: 8px;
  font-size: 13px;
}

.hint-title {
  font-weight: bold;
  margin-bottom: 12px;
  color: #667eea;
}

.hint-list {
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.hint-item {
  display: flex;
  align-items: center;
  gap: 8px;
}

.hint-item kbd {
  background: #333;
  padding: 2px 8px;
  border-radius: 4px;
  font-family: monospace;
}

.fab-menu-enter-active,
.fab-menu-leave-active {
  transition: all 0.3s;
}

.fab-menu-enter-from,
.fab-menu-leave-to {
  opacity: 0;
  transform: translateY(20px);
}

.fade-enter-active,
.fade-leave-active {
  transition: opacity 0.3s;
}

.fade-enter-from,
.fade-leave-to {
  opacity: 0;
}
</style>
