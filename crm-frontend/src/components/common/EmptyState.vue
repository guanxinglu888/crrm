<template>
  <div class="enhanced-empty" :class="{ 'is-mini': size === 'small', 'is-large': size === 'large' }">
    <!-- 自定义插图区域 -->
    <div class="empty-illustration">
      <img v-if="illustrationUrl" :src="illustrationUrl" :alt="title" class="empty-img" />
      <div v-else class="empty-icon-wrapper" :style="{ background: iconBg }">
        <span class="empty-emoji">{{ emoji }}</span>
      </div>
    </div>

    <!-- 标题与描述 -->
    <div class="empty-content">
      <h3 class="empty-title">{{ title }}</h3>
      <p class="empty-description" v-if="description">{{ description }}</p>

      <!-- 操作按钮组 -->
      <div class="empty-actions" v-if="showActions">
        <!-- 主要操作 -->
        <el-button v-if="primaryAction" :type="primaryAction.type || 'primary'" :size="size === 'small' ? 'small' : 'default'"
          @click="primaryAction.onClick" :icon="primaryAction.icon">
          {{ primaryAction.label }}
        </el-button>

        <!-- 次要操作组 -->
        <template v-if="secondaryActions?.length">
          <el-button v-for="(action, idx) in secondaryActions" :key="idx"
            :type="action.type || 'default'" :plain="action.plain !== false" :size="size === 'small' ? 'small' : 'default'"
            link @click="action.onClick">
            {{ action.label }}
          </el-button>
        </template>

        <!-- Excel导入按钮 -->
        <el-button v-if="showImport" type="success" plain @click="$emit('import')">
          📥 导入Excel
        </el-button>

        <!-- 帮助链接 -->
        <el-button v-if="showHelp" link type="info" @click="$emit('help')">
          ❓ 查看使用指南
        </el-button>
      </div>

      <!-- 提示信息卡片 -->
      <div class="empty-tips-card" v-if="tips?.length">
        <div class="tips-header">💡 小贴士</div>
        <ul class="tips-list">
          <li v-for="(tip, idx) in tips" :key="idx">{{ tip }}</li>
        </ul>
      </div>

      <!-- 快捷键提示 -->
      <div class="shortcut-hint" v-if="showShortcutHint">
        <span>快捷键：</span>
        <kbd>N</kbd> 新建 &nbsp;
        <kbd>F</kbd> 搜索 &nbsp;
        <kbd>Ctrl+Z</kbd> 撤销 &nbsp;
        <kbd>F1</kbd> 帮助
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
interface ActionConfig {
  label: string
  type?: 'primary' | 'success' | 'warning' | 'danger' | 'info' | 'default'
  icon?: any
  onClick: () => void
  plain?: boolean
}

withDefaults(defineProps<{
  title?: string
  description?: string
  emoji?: string          // 默认emoji图标
  illustrationUrl?: string // 自定义插图URL（优先级高于emoji）
  iconBg?: string         // 图标背景色
  size?: 'small' | 'default' | 'large'
  showActions?: boolean
  primaryAction?: ActionConfig
  secondaryActions?: ActionConfig[]
  showImport?: boolean
  showHelp?: boolean
  tips?: string[]         // 提示列表
  showShortcutHint?: boolean
}>(), {
  title: '暂无数据',
  description: '',
  emoji: '📭',
  iconBg: 'linear-gradient(135deg, #f0f9ff 0%, #e0f2fe 100%)',
  size: 'default',
  showActions: true,
  showImport: true,
  showHelp: true,
  showShortcutHint: true,
  tips: () => [],
  secondaryActions: () => []
})

defineEmits<{
  (e: 'import'): void
  (e: 'help'): void
}>()
</script>

<style scoped>
.enhanced-empty {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  padding: 48px 24px;
  text-align: center;
}
.enhanced-empty.is-mini { padding: 24px 16px; }
.enhanced-empty.is-large { padding: 80px 40px; }

.empty-illustration { margin-bottom: 20px; }
.empty-img {
  width: 160px;
  height: auto;
  opacity: 0.85;
  border-radius: 12px;
}
.is-mini .empty-img { width: 100px; }
.is-large .empty-img { width: 220px; }

.empty-icon-wrapper {
  width: 88px;
  height: 88px;
  border-radius: 22px;
  display: flex;
  align-items: center;
  justify-content: center;
  box-shadow: 0 4px 16px rgba(0,0,0,0.08);
}
.is-mini .empty-icon-wrapper { width: 56px; height: 56px; border-radius: 14px; }
.is-large .empty-icon-wrapper { width: 120px; height: 120px; border-radius: 30px; }
.empty-emoji { font-size: 36px; line-height: 1; }
.is-mini .empty-emoji { font-size: 24px; }
.is-large .empty-emoji { font-size: 52px; }

.empty-content { max-width: 420px; }
.empty-title {
  font-size: 16px;
  font-weight: 600;
  color: #303133;
  margin: 0 0 8px;
}
.is-mini .empty-title { font-size: 14px; }
.is-large .empty-title { font-size: 20px; }

.empty-description {
  font-size: 13px;
  color: #909399;
  line-height: 1.6;
  margin: 0 0 20px;
}

.empty-actions {
  display: flex;
  gap: 10px;
  justify-content: center;
  flex-wrap: wrap;
  margin-bottom: 20px;
}

.empty-tips-card {
  background: #fafbfc;
  border: 1px solid #e4e7ed;
  border-radius: 8px;
  padding: 14px 18px;
  text-align: left;
  margin-bottom: 16px;
  max-width: 360px;
}
.tips-header {
  font-size: 13px;
  font-weight: 600;
  color: #606266;
  margin-bottom: 8px;
}
.tips-list {
  margin: 0;
  padding-left: 18px;
  font-size: 12px;
  color: #909399;
  line-height: 1.8;
}

.shortcut-hint {
  font-size: 12px;
  color: #b0b0b0;
}
.shortcut-hint kbd {
  display: inline-block;
  padding: 2px 6px;
  font-family: 'Consolas', monospace;
  font-size: 11px;
  background: #f5f7fa;
  border: 1px solid #dcdfe6;
  border-radius: 4px;
  box-shadow: 0 1px 2px rgba(0,0,0,0.06);
  margin: 0 2px;
}
</style>
