<template>
  <div class="main-layout" :class="{ 'sidebar-overlay': mobileSidebarOpen }">
    <el-container>
      <el-aside :width="isCollapse ? '64px' : '220px'" class="aside" :class="{ 'mobile-open': mobileSidebarOpen }">
        <button class="logo-area" @click="isCollapse = !isCollapse" aria-label="切换侧边栏">
          <div class="logo-icon">
            <svg viewBox="0 0 24 24" width="28" height="28" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true">
              <path d="M17 21v-2a4 4 0 0 0-4-4H5a4 4 0 0 0-4 4v2"/>
              <circle cx="9" cy="7" r="4"/>
              <path d="M23 21v-2a4 4 0 0 0-3-3.87"/>
              <path d="M16 3.13a4 4 0 0 1 0 7.75"/>
            </svg>
          </div>
          <transition name="fade">
            <span v-show="!isCollapse" class="logo-text">CRM Pro</span>
          </transition>
        </button>
        <el-menu
          :default-active="activeMenuIndex"
          :collapse="isCollapse"
          background-color="transparent"
          text-color="rgba(255,255,255,0.7)"
          active-text-color="#fff"
          class="side-menu"
          @select="handleMenuSelect"
        >
          <el-menu-item index="/dashboard">
            <el-icon><HomeFilled /></el-icon>
            <template #title>工作台</template>
          </el-menu-item>

          <el-sub-menu index="customer">
            <template #title><el-icon><User /></el-icon><span>客户</span></template>
            <el-menu-item index="/customer">我的客户</el-menu-item>
            <el-menu-item index="/sea">公海客户</el-menu-item>
            <el-menu-item index="/map">客户地图</el-menu-item>
            <el-menu-item index="/customer-lifecycle">客户生命周期</el-menu-item>
            <el-menu-item index="/customer-report">客户统计</el-menu-item>
          </el-sub-menu>

          <el-sub-menu index="sales">
            <template #title><el-icon><TrendCharts /></el-icon><span>销售</span></template>
            <el-menu-item index="/lead">线索管理</el-menu-item>
            <el-menu-item index="/opportunity">商机管理</el-menu-item>
            <el-menu-item index="/opportunity-kanban">商机看板</el-menu-item>
            <el-menu-item index="/quotation">报价管理</el-menu-item>
            <el-menu-item index="/competitor">竞争对手</el-menu-item>
          </el-sub-menu>

          <el-sub-menu index="contract-group">
            <template #title><el-icon><Notebook /></el-icon><span>合同</span></template>
            <el-menu-item index="/contract">合同管理</el-menu-item>
            <el-menu-item index="/delivery">交付管理</el-menu-item>
          </el-sub-menu>

          <el-sub-menu index="service">
            <template #title><el-icon><Phone /></el-icon><span>售后</span></template>
            <el-menu-item index="/follow-up">客户回访</el-menu-item>
            <el-menu-item index="/renewal">续费管理</el-menu-item>
            <el-menu-item index="/ticket">工单管理</el-menu-item>
            <el-menu-item index="/renewal-alert">续费预警</el-menu-item>
            <el-menu-item index="/task">任务管理</el-menu-item>
            <el-menu-item index="/schedule">日程中心</el-menu-item>
          </el-sub-menu>

          <el-sub-menu index="product-group">
            <template #title><el-icon><Box /></el-icon><span>产品</span></template>
            <el-menu-item index="/product">产品信息</el-menu-item>
            <el-menu-item index="/product-category">分类管理</el-menu-item>
            <el-menu-item index="/inventory">库存管理</el-menu-item>
          </el-sub-menu>
          <el-menu-item index="/knowledge"><el-icon><Reading /></el-icon><span>知识库</span></el-menu-item>
          <el-sub-menu index="approval">
            <template #title><el-icon><Stamp /></el-icon><span>审批</span></template>
            <el-menu-item index="/approval">审批列表</el-menu-item>
            <el-menu-item index="/approval-workflow-config">流程设计</el-menu-item>
          </el-sub-menu>

          <el-sub-menu index="stats">
            <template #title><el-icon><DataAnalysis /></el-icon><span>统计</span></template>
            <el-menu-item index="/performance">业绩统计</el-menu-item>
            <el-menu-item index="/sales-ranking">业绩排行</el-menu-item>
            <el-menu-item index="/commission-rule">提成规则</el-menu-item>
            <el-menu-item index="/cost-profit">成本利润</el-menu-item>
            <el-menu-item index="/analytics">报表分析</el-menu-item>
          </el-sub-menu>

          <el-sub-menu v-if="userStore.userInfo.role === 'admin' || userStore.userInfo.role === 'sales_manager'" index="system">
            <template #title><el-icon><Setting /></el-icon><span>系统</span></template>
            <el-menu-item index="/excel">导入导出</el-menu-item>
            <el-menu-item index="/backup">备份恢复</el-menu-item>
            <el-menu-item index="/workflow-config">智能配置</el-menu-item>
            <el-menu-item index="/workflow-rules-config">流程规则配置</el-menu-item>
            <el-menu-item index="/system-config">系统配置</el-menu-item>
            <el-menu-item index="/code-rule">编码规则</el-menu-item>
            <el-menu-item index="/user-management">用户管理</el-menu-item>
            <el-menu-item index="/system/roles">角色管理</el-menu-item>
            <el-menu-item index="/system/permissions">权限管理</el-menu-item>
            <el-menu-item index="/system/targets">目标管理</el-menu-item>
            <el-menu-item index="/system-log">系统日志</el-menu-item>
          </el-sub-menu>

          <el-sub-menu index="integration">
            <template #title><el-icon><Connection /></el-icon><span>集成</span></template>
            <el-menu-item index="/wechat">企业微信</el-menu-item>
            <el-menu-item index="/integration">消息通知</el-menu-item>
          </el-sub-menu>
        </el-menu>
      </el-aside>
      <el-container>
        <el-header class="header">
          <div class="header-left">
            <button class="hamburger-btn" @click="mobileSidebarOpen = !mobileSidebarOpen" aria-label="菜单">
              <el-icon :size="20"><Menu /></el-icon>
            </button>
            <el-breadcrumb separator="/">
              <el-breadcrumb-item :to="{ path: '/dashboard' }">首页</el-breadcrumb-item>
              <el-breadcrumb-item v-if="currentTab">{{ currentTab.title }}</el-breadcrumb-item>
            </el-breadcrumb>
          </div>
          <div class="header-center">
            <el-input
              v-model="searchKeyword"
              placeholder="搜索客户、商机、合同..."
              clearable
              class="global-search-input"
              @input="handleSearchInput"
              @focus="searchFocused = true"
              @blur="handleSearchBlur"
              @keyup.enter="handleSearchEnter"
            >
              <template #prefix><el-icon><Search /></el-icon></template>
            </el-input>
            <div v-show="searchFocused && searchResults.length > 0" class="search-dropdown">
              <button
                v-for="item in searchResults"
                :key="item.id + item.type"
                type="button"
                class="search-item"
                @mousedown="handleSearchClick(item)"
              >
                <el-tag size="small" :type="getSearchTagType(item.type)" class="search-tag">{{ item.type_label }}</el-tag>
                <div class="search-item-content">
                  <div class="search-item-title">{{ item.title }}</div>
                  <div class="search-item-subtitle">{{ item.subtitle }}</div>
                </div>
              </button>
            </div>
            <div v-show="searchFocused && searchKeyword && searchResults.length === 0 && !searchLoading" class="search-dropdown">
              <div class="search-empty">未找到相关结果</div>
            </div>
          </div>
          <div class="header-right">
            <!-- R8: 全局通知中心 -->
<NotificationCenter />
            <el-dropdown trigger="click">
              <div class="user-area">
                <div class="user-avatar">{{ (userStore.userInfo.real_name || '用')[0] }}</div>
                <span class="user-name">{{ userStore.userInfo.real_name || '用户' }}</span>
              </div>
              <template #dropdown>
                <el-dropdown-menu>
                  <el-dropdown-item disabled>
                    <el-icon><User /></el-icon>
                    {{ userStore.userInfo.role === 'admin' ? '管理员' : userStore.userInfo.role === 'sales_manager' ? '销售经理' : '销售' }}
                  </el-dropdown-item>
                  <el-dropdown-item divided @click="handleLogout">
                    <el-icon><SwitchButton /></el-icon>退出登录
                  </el-dropdown-item>
                </el-dropdown-menu>
              </template>
            </el-dropdown>
          </div>
        </el-header>

        <!-- 标签页 -->
        <div class="tabs-container">
          <div class="tabs-bar">
            <div class="tabs-scroll">
              <button
                v-for="tab in tabs"
                :key="tab.path"
                type="button"
                class="tab-item"
                :class="{ active: tab.path === activeTabPath }"
                :aria-label="'切换到 ' + tab.title"
                @click="switchTab(tab)"
              >
                <span class="tab-title">{{ tab.title }}</span>
                <el-icon
                  v-if="tab.path !== '/dashboard'"
                  class="tab-close"
                  aria-label="关闭标签"
                  @click.stop="closeTab(tab)"
                ><Close /></el-icon>
              </button>
            </div>
            <div class="tabs-actions">
              <el-dropdown trigger="click" @command="handleTabsCommand">
                <el-button text size="small" class="tabs-more-btn">
                  <el-icon><MoreFilled /></el-icon>
                </el-button>
                <template #dropdown>
                  <el-dropdown-menu>
                    <el-dropdown-item command="closeOthers">关闭其他</el-dropdown-item>
                    <el-dropdown-item command="closeAll">关闭全部</el-dropdown-item>
                    <el-dropdown-item command="refresh">刷新当前</el-dropdown-item>
                  </el-dropdown-menu>
                </template>
              </el-dropdown>
            </div>
          </div>
        </div>

        <el-main class="main" @click="mobileSidebarOpen = false">
          <router-view v-slot="{ Component, route: currentRoute }">
            <keep-alive :include="keepAliveComponents">
              <component
                :is="Component"
                :key="currentRoute.fullPath"
                v-if="isComponentReady(currentRoute)"
              />
            </keep-alive>
          </router-view>
        </el-main>
      </el-container>
    </el-container>

    <QuickActions />
  </div>
</template>

<script setup>
import { ref, computed, watch, onMounted, provide } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { useUserStore } from '@/store/user'
import { Close, MoreFilled, Search, HomeFilled, User, TrendCharts, Notebook, Phone, Box, Stamp, DataAnalysis, Setting, Connection, Bell, Menu, Reading } from '@element-plus/icons-vue'
import request from '@/api/request'
import QuickActions from '@/components/quick/QuickActions.vue'
import NotificationCenter from '@/components/common/NotificationCenter.vue'

const route = useRoute()
const router = useRouter()
const userStore = useUserStore()
const isCollapse = ref(false)
const mobileSidebarOpen = ref(false)
const todoCount = ref(0)

// 搜索
const searchKeyword = ref('')
const searchResults = ref([])
const searchFocused = ref(false)
const searchLoading = ref(false)
let searchTimer = null

// 标签页
const tabs = ref([
  { path: '/dashboard', title: '工作台', name: 'Dashboard' }
])
const activeTabPath = ref('/dashboard')
const refreshedComponents = ref(new Set())

const keepAliveComponents = computed(() => {
  return tabs.value.map(t => t.name)
})

const currentTab = computed(() => {
  return tabs.value.find(t => t.path === activeTabPath.value)
})

const activeMenuIndex = computed(() => {
  if (activeTabPath.value.startsWith('/customer/')) return '/customer'
  return activeTabPath.value
})

const isComponentReady = (currentRoute) => {
  return !refreshedComponents.value.has(currentRoute.name)
}

const findRouteConfig = (path) => {
  const pathWithoutSlash = path.replace(/^\//, '')
  for (const child of router.getRoutes()[0]?.children || []) {
    if (child.path === pathWithoutSlash || path.startsWith('/' + child.path.split('/')[0])) {
      return child
    }
  }
  return null
}

const openTab = (path, title) => {
  if (!path) return
  const existing = tabs.value.find(t => t.path === path)
  if (existing) {
    activeTabPath.value = path
    router.push(path)
    return
  }

  const routeConfig = findRouteConfig(path)
  const tabTitle = title || routeConfig?.meta?.title || path
  const tabName = routeConfig?.name || path.replace(/\//g, '_')

  tabs.value.push({
    path,
    title: tabTitle,
    name: tabName
  })
  activeTabPath.value = path
  router.push(path)
}

const switchTab = (tab) => {
  activeTabPath.value = tab.path
  router.push(tab.path)
}

const closeTab = (tab) => {
  const index = tabs.value.findIndex(t => t.path === tab.path)
  tabs.value.splice(index, 1)

  if (activeTabPath.value === tab.path) {
    const newActive = tabs.value[Math.max(0, index - 1)]
    activeTabPath.value = newActive.path
    router.push(newActive.path)
  }
}

const handleTabsCommand = (command) => {
  if (command === 'closeOthers') {
    const dashboard = tabs.value.find(t => t.path === '/dashboard')
    tabs.value = [dashboard]
    activeTabPath.value = '/dashboard'
    router.push('/dashboard')
  } else if (command === 'closeAll') {
    tabs.value = [{ path: '/dashboard', title: '工作台', name: 'Dashboard' }]
    activeTabPath.value = '/dashboard'
    router.push('/dashboard')
  } else if (command === 'refresh') {
    const currentName = currentTab.value?.name
    if (currentName) {
      refreshedComponents.value.add(currentName)
      setTimeout(() => {
        refreshedComponents.value.delete(currentName)
      }, 100)
    }
  }
}

const handleMenuSelect = (index) => {
  openTab(index, getMenuTitle(index))
  mobileSidebarOpen.value = false
}

const getMenuTitle = (path) => {
  const titles = {
    '/dashboard': '工作台',
    '/customer': '我的客户',
    '/sea': '公海客户',
    '/map': '客户地图',
    '/lead': '线索管理',
    '/opportunity': '商机管理',
    '/opportunity-kanban': '商机看板',
    '/quotation': '报价管理',
    '/competitor': '竞争对手',
    '/contract': '合同管理',
    '/delivery': '交付管理',
    '/follow-up': '客户回访',
    '/renewal': '续费管理',
    '/renewal-alert': '续费预警',
    '/schedule': '日程中心',
    '/task': '任务管理',
    '/product': '产品',
    '/product-category': '分类管理',
    '/inventory': '库存管理',
    '/approval': '审批列表',
    '/approval-workflow-config': '流程设计',
    '/performance': '业绩统计',
    '/sales-ranking': '业绩排行',
    '/commission-rule': '提成规则',
    '/cost-profit': '成本利润',
    '/analytics': '报表分析',
    '/customer-report': '客户统计',
    '/excel': '导入导出',
    '/backup': '备份恢复',
    '/workflow-config': '智能配置',
    '/workflow-rules-config': '流程规则配置',
    '/code-rule': '编码规则',
    '/user-management': '用户管理',
    '/system-config': '系统配置',
    '/system-log': '系统日志',
    '/report-config': '报表配置',
    '/wechat': '企业微信',
    '/integration': '消息通知',
    '/knowledge': '知识库',
    '/reminder': '日程提醒',
    '/ticket': '工单管理',
    '/customer-lifecycle': '客户生命周期'
  }
  return titles[path] || path
}

provide('openTab', openTab)

watch(() => route.path, (newPath) => {
  activeTabPath.value = newPath
  mobileSidebarOpen.value = false
  const existing = tabs.value.find(t => t.path === newPath)
  if (!existing) {
    const title = getMenuTitle(newPath)
    const routeConfig = findRouteConfig(newPath)
    const tabName = routeConfig?.name || newPath.replace(/\//g, '_')
    tabs.value.push({
      path: newPath,
      title: title,
      name: tabName
    })
  }
}, { immediate: true })

const handleLogout = () => {
  userStore.logout()
  router.push('/login')
}

const getSearchTagType = (type) => {
  const map = { customer: 'primary', opportunity: 'success', contract: 'warning' }
  return map[type] || 'info'
}

const handleSearchInput = () => {
  if (searchTimer) clearTimeout(searchTimer)
  if (!searchKeyword.value.trim()) {
    searchResults.value = []
    return
  }
  searchTimer = setTimeout(() => {
    doSearch()
  }, 300)
}

const doSearch = async () => {
  if (!searchKeyword.value.trim()) return
  searchLoading.value = true
  try {
    const res = await request.get('/search/', { params: { keyword: searchKeyword.value.trim(), limit: 8 } })
    if (res.code === 200) {
      searchResults.value = res.data || []
    }
  } catch (e) { console.error(e) }
  finally { searchLoading.value = false }
}

const handleSearchBlur = () => {
  setTimeout(() => {
    searchFocused.value = false
  }, 200)
}

const handleSearchClick = (item) => {
  searchFocused.value = false
  searchKeyword.value = ''
  searchResults.value = []
  if (item.url) {
    openTab(item.url, item.title)
  }
}

const handleSearchEnter = () => {
  if (searchResults.value.length > 0) {
    handleSearchClick(searchResults.value[0])
  }
}

onMounted(async () => {
  try {
    const res = await request.get('/reminder/list', { params: { page: 1, size: 1, status: 0 } })
    todoCount.value = res.data?.total || 0
  } catch (e) { todoCount.value = 0 }
})
</script>

<style scoped>
.main-layout { 
  height: 100vh; 
  overflow: hidden; 
}

.main-layout :deep(.el-container) {
  height: 100%;
}

.main-layout :deep(.el-aside) {
  height: 100%;
  overflow: hidden;
}

.aside {
  background: linear-gradient(180deg, #1a1f36 0%, #161b2e 100%);
  transition: width 0.3s cubic-bezier(0.4, 0, 0.2, 1);
  overflow-x: hidden;
  overflow-y: auto;
  border-right: none;
  height: 100vh;
  display: flex;
  flex-direction: column;
}
.aside::-webkit-scrollbar { width: 6px; }
.aside::-webkit-scrollbar-thumb {
  background: rgba(255,255,255,0.2);
  border-radius: 3px;
}
.aside::-webkit-scrollbar-track {
  background: transparent;
}

.logo-area {
  height: 60px;
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 10px;
  padding: 0 16px;
  cursor: pointer;
  border: none;
  background: transparent;
  font: inherit;
  color: inherit;
  text-align: left;
  border-bottom: 1px solid rgba(255,255,255,0.06);
  user-select: none;
}
.logo-icon { color: #6366f1; flex-shrink: 0; }
.logo-text {
  font-size: 18px;
  font-weight: 700;
  color: #fff;
  letter-spacing: 0.5px;
  white-space: nowrap;
}
.fade-enter-active, .fade-leave-active { transition: opacity 0.2s; }
.fade-enter-from, .fade-leave-to { opacity: 0; }

.side-menu { 
  border-right: none; 
  flex: 1;
  overflow-y: auto;
  padding: 8px 0;
}
.side-menu :deep(.el-menu-item) {
  height: 36px;
  line-height: 36px;
  margin: 1px 8px;
  border-radius: 8px;
  transition: background-color 0.2s, color 0.2s;
  font-size: 13px;
}
.side-menu :deep(.el-menu-item:hover) {
  background: rgba(99, 102, 241, 0.15) !important;
}
.side-menu :deep(.el-menu-item.is-active) {
  background: linear-gradient(135deg, #6366f1, #818cf8) !important;
  color: #fff !important;
  box-shadow: 0 2px 8px rgba(99, 102, 241, 0.4);
}
.side-menu :deep(.el-sub-menu__title) {
  height: 36px;
  line-height: 36px;
  margin: 1px 8px;
  border-radius: 8px;
  font-size: 13px;
}
.side-menu :deep(.el-sub-menu__title:hover) {
  background: rgba(99, 102, 241, 0.1) !important;
}
.side-menu :deep(.el-menu) {
  background-color: transparent !important;
}
.side-menu :deep(.el-sub-menu) {
  background-color: transparent !important;
}
.side-menu :deep(.el-sub-menu .el-menu-item) {
  height: 32px;
  line-height: 32px;
  font-size: 12px;
  padding-left: 48px !important;
}

.header {
  height: 56px;
  background: #fff;
  border-bottom: 1px solid #f0f0f5;
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 0 24px;
  box-shadow: 0 1px 4px rgba(0,0,0,0.04);
}
.header-left { display: flex; align-items: center; gap: 8px; }
.hamburger-btn {
  display: none;
  width: 36px;
  height: 36px;
  border: none;
  border-radius: 8px;
  background: transparent;
  color: #606266;
  cursor: pointer;
  align-items: center;
  justify-content: center;
  transition: background-color 0.2s, color 0.2s;
  font: inherit;
}
.hamburger-btn:hover { background: #f5f5fa; color: #6366f1; }
.header-center { position: relative; flex: 1; max-width: 420px; margin: 0 20px; }
.global-search-input :deep(.el-input__wrapper) {
  border-radius: 20px;
  background: #f5f5fa;
  box-shadow: none !important;
}
.global-search-input :deep(.el-input__inner) {
  font-size: 13px;
}
.search-dropdown {
  position: absolute;
  top: calc(100% + 4px);
  left: 0;
  right: 0;
  background: #fff;
  border-radius: 12px;
  box-shadow: 0 8px 32px rgba(0,0,0,0.12);
  border: 1px solid #f0f0f5;
  z-index: 100;
  padding: 8px 0;
  max-height: 360px;
  overflow-y: auto;
}
.search-item {
  display: flex;
  align-items: center;
  gap: 10px;
  padding: 10px 16px;
  cursor: pointer;
  transition: background-color 0.15s;
  border: none;
  background: transparent;
  width: 100%;
  font: inherit;
  color: inherit;
  text-align: left;
}
.search-item:hover { background: #f8f9fc; }
.search-tag { flex-shrink: 0; }
.search-item-content { min-width: 0; }
.search-item-title { font-size: 14px; font-weight: 500; color: #1a1a2e; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
.search-item-subtitle { font-size: 12px; color: #8c8ca1; margin-top: 2px; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
.search-empty { padding: 20px; text-align: center; color: #c0c4cc; font-size: 13px; }
.header-right { display: flex; align-items: center; gap: 20px; }

.header-icon-btn {
  cursor: pointer;
  color: #606266;
  transition: color 0.2s;
}
.header-icon-btn:hover { color: #6366f1; }

.user-area {
  display: flex;
  align-items: center;
  gap: 8px;
  cursor: pointer;
  padding: 4px 8px;
  border-radius: 8px;
  transition: background 0.2s;
}
.user-area:hover { background: #f5f5fa; }
.user-avatar {
  width: 32px;
  height: 32px;
  border-radius: 50%;
  background: linear-gradient(135deg, #6366f1, #818cf8);
  color: #fff;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 14px;
  font-weight: 600;
}
.user-name { font-size: 14px; color: #303133; font-weight: 500; }

/* 标签页 */
.tabs-container {
  background: #fff;
  border-bottom: 1px solid #f0f0f5;
  padding: 0 24px;
}
.tabs-bar {
  display: flex;
  align-items: center;
  height: 40px;
}
.tabs-scroll {
  display: flex;
  flex: 1;
  overflow-x: auto;
  gap: 4px;
}
.tabs-scroll::-webkit-scrollbar { height: 0; }
.tab-item {
  display: flex;
  align-items: center;
  gap: 6px;
  padding: 6px 14px;
  border-radius: 6px 6px 0 0;
  cursor: pointer;
  font-size: 13px;
  color: #606266;
  background: #f5f6fa;
  white-space: nowrap;
  transition: background-color 0.2s, color 0.2s;
  border: 1px solid transparent;
  border-bottom: none;
}
.tab-item:hover {
  background: #eef2ff;
  color: #6366f1;
}
.tab-item.active {
  background: #fff;
  color: #6366f1;
  font-weight: 500;
  border-color: #f0f0f5;
  border-bottom-color: #fff;
  margin-bottom: -1px;
}
.tab-title { max-width: 120px; overflow: hidden; text-overflow: ellipsis; }
.tab-close {
  font-size: 12px;
  color: #c0c4cc;
  transition: color 0.2s;
}
.tab-close:hover { color: #f56c6c; }
.tabs-actions {
  margin-left: 8px;
  padding-left: 8px;
  border-left: 1px solid #f0f0f5;
}
.tabs-more-btn { color: #606266; }

.main {
  background: #f5f6fa;
  padding: 12px;
  overflow-y: auto;
  height: calc(100vh - 96px);
}

/* ==================== 移动端适配 ==================== */
@media (max-width: 768px) {
  /* 侧边栏变为覆盖层模式 */
  .aside {
    position: fixed;
    left: 0;
    top: 0;
    bottom: 0;
    z-index: 1000;
    transform: translateX(-100%);
    transition: transform 0.3s cubic-bezier(0.4, 0, 0.2, 1);
    box-shadow: none;
  }
  .aside.mobile-open {
    transform: translateX(0);
    box-shadow: 4px 0 24px rgba(0,0,0,0.15);
  }

  /* 移动端侧边栏打开时的遮罩层 */
  .main-layout::after {
    content: '';
    position: fixed;
    inset: 0;
    background: rgba(0,0,0,0.35);
    z-index: 999;
    opacity: 0;
    pointer-events: none;
    transition: opacity 0.3s;
  }
  .main-layout.sidebar-overlay::after {
    opacity: 1;
    pointer-events: auto;
  }

  /* 头部适配 */
  .header { padding: 0 12px; height: 50px; }
  .hamburger-btn { display: flex; }
  .header-left .el-breadcrumb { display: none; }

  /* 搜索框收缩 */
  .header-center { margin: 0 8px; max-width: none; flex: 1; }
  .global-search-input :deep(.el-input__inner) { font-size: 12px; }

  /* 用户区域精简 */
  .user-name { display: none; }
  .header-right { gap: 10px; }

  /* 标签页适配 */
  .tabs-container { padding: 0 8px; }
  .tab-item { padding: 5px 10px; font-size: 12px; }
  .tab-title { max-width: 80px; }

  /* 主内容区适配 */
  .main { padding: 12px; height: calc(100vh - 90px); }
}
</style>
