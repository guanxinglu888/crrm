import { createRouter, createWebHistory } from 'vue-router'
import NProgress from 'nprogress'
import 'nprogress/nprogress.css'

NProgress.configure({ showSpinner: false })

const routes = [
  {
    path: '/login',
    name: 'Login',
    component: () => import('@/views/Login.vue'),
    meta: { requiresAuth: false, title: '登录' }
  },
  {
    path: '/',
    component: () => import('@/layout/MainLayout.vue'),
    redirect: '/dashboard',
    meta: { requiresAuth: true },
    children: [
      { path: 'dashboard', name: 'Dashboard', component: () => import('@/views/Dashboard.vue'), meta: { title: '首页' } },
      { path: 'customer', name: 'Customer', component: () => import('@/views/customer/CustomerList.vue'), meta: { title: '客户管理' } },
      { path: 'customer/:id', name: 'CustomerDetail', component: () => import('@/views/customer/CustomerDetail.vue'), meta: { title: '客户详情' } },
      // 字段配置功能已集成到客户列表页面中，通过"字段配置"按钮访问
      { path: 'sea', name: 'SeaCustomer', component: () => import('@/views/customer/SeaCustomerList.vue'), meta: { title: '公海客户' } },
      { path: 'lead', name: 'Lead', component: () => import('@/views/lead/LeadList.vue'), meta: { title: '线索管理' } },
      { path: 'opportunity', name: 'Opportunity', component: () => import('@/views/opportunity/OpportunityList.vue'), meta: { title: '商机管理' } },
      { path: 'opportunity-kanban', name: 'OpportunityKanban', component: () => import('@/views/opportunity/OpportunityKanban.vue'), meta: { title: '商机看板' } },
      { path: 'quotation', name: 'Quotation', component: () => import('@/views/quotation/QuotationList.vue'), meta: { title: '报价管理' } },
      { path: 'product', name: 'Product', component: () => import('@/views/product/ProductList.vue'), meta: { title: '产品信息' } },
      { path: 'product-category', name: 'ProductCategory', component: () => import('@/views/product/ProductCategory.vue'), meta: { title: '分类管理' } },
      { path: 'inventory', name: 'InventoryManagement', component: () => import('@/views/product/InventoryManagement.vue'), meta: { title: '库存管理' } },
      { path: 'contract', name: 'Contract', component: () => import('@/views/contract/ContractList.vue'), meta: { title: '合同管理' } },
      { path: 'delivery', name: 'Delivery', component: () => import('@/views/delivery/DeliveryList.vue'), meta: { title: '交付管理' } },
      { path: 'follow-up', name: 'FollowUp', component: () => import('@/views/followup/FollowUpList.vue'), meta: { title: '客户回访' } },
      { path: 'renewal', name: 'Renewal', component: () => import('@/views/renewal/RenewalList.vue'), meta: { title: '续费管理' } },
      { path: 'performance', name: 'Performance', component: () => import('@/views/performance/PerformanceList.vue'), meta: { title: '业绩统计' } },
      { path: 'sales-ranking', name: 'SalesRanking', component: () => import('@/views/performance/SalesRanking.vue'), meta: { title: '业绩排行' } },
      { path: 'commission-rule', name: 'CommissionRule', component: () => import('@/views/performance/CommissionRule.vue'), meta: { title: '提成规则' } },
      { path: 'cost-profit', name: 'CostProfit', component: () => import('@/views/costprofit/CostProfitList.vue'), meta: { title: '成本利润' } },
      { path: 'reminder', name: 'Reminder', component: () => import('@/views/reminder/ReminderList.vue'), meta: { title: '日程提醒' } },
      { path: 'schedule', name: 'Schedule', component: () => import('@/views/reminder/ScheduleCenter.vue'), meta: { title: '日程中心' } },
      { path: 'task', name: 'Task', component: () => import('@/views/task/TaskList.vue'), meta: { title: '任务管理' } },
      { path: 'knowledge', name: 'Knowledge', component: () => import('@/views/knowledge/KnowledgeBase.vue'), meta: { title: '知识库' } },
      { path: 'approval', name: 'Approval', component: () => import('@/views/approval/ApprovalList.vue'), meta: { title: '审批列表' } },
      { path: 'approval-workflow-config', name: 'ApprovalWorkflowConfig', component: () => import('@/views/approval/ApprovalWorkflowConfig.vue'), meta: { title: '流程设计' } },
      { path: 'analytics', name: 'Analytics', component: () => import('@/views/analytics/AnalyticsDashboard.vue'), meta: { title: '报表分析' } },
      { path: 'customer-report', name: 'CustomerReport', component: () => import('@/views/analytics/CustomerReport.vue'), meta: { title: '客户统计' } },
      { path: 'integration', name: 'Integration', component: () => import('@/views/integration/NotificationLog.vue'), meta: { title: '系统集成' } },
      { path: 'wechat', name: 'Wechat', component: () => import('@/views/integration/WechatIntegration.vue'), meta: { title: '企业微信' } },
      { path: 'excel', name: 'Excel', component: () => import('@/views/excel/ExcelImport.vue'), meta: { title: 'Excel导入导出' } },
      { path: 'backup', name: 'Backup', component: () => import('@/views/system/BackupManager.vue'), meta: { title: '数据备份' } },
      { path: 'workflow-config', name: 'WorkflowConfig', component: () => import('@/views/system/WorkflowConfig.vue'), meta: { title: '智能配置' } },
      { path: 'workflow-rules-config', name: 'WorkflowRulesConfig', component: () => import('@/views/system/WorkflowRulesConfig.vue'), meta: { title: '流程规则配置' } },
      { path: 'code-rule', name: 'CodeRule', component: () => import('@/views/system/CodeRuleConfig.vue'), meta: { title: '编码规则' } },
      { path: 'user-management', name: 'UserManagement', component: () => import('@/views/system/UserManagement.vue'), meta: { title: '用户管理' } },
      { path: 'system/roles', name: 'RoleManagement', component: () => import('@/views/system/RoleManagement.vue'), meta: { title: '角色管理' } },
      { path: 'system/permissions', name: 'PermissionManagement', component: () => import('@/views/system/PermissionManagement.vue'), meta: { title: '权限管理' } },
      { path: 'system/targets', name: 'SalesTarget', component: () => import('@/views/system/SalesTarget.vue'), meta: { title: '目标管理' } },
      { path: 'system-config', name: 'SystemConfig', component: () => import('@/views/system/SystemConfig.vue'), meta: { title: '系统配置' } },
      { path: 'system-log', name: 'SystemLog', component: () => import('@/views/system/OperationLog.vue'), meta: { title: '系统日志' } },
      { path: 'report-config', name: 'ReportConfig', component: () => import('@/views/system/ReportConfig.vue'), meta: { title: '报表配置' } },
      { path: 'map', name: 'Map', component: () => import('@/views/map/CustomerMap.vue'), meta: { title: '客户地图' } },
      { path: 'ticket', name: 'TicketManagement', component: () => import('@/views/ticket/TicketManagement.vue'), meta: { title: '工单管理' } },
      { path: 'customer-lifecycle', name: 'CustomerLifecycle', component: () => import('@/views/customer/CustomerLifecycle.vue'), meta: { title: '客户生命周期' } },
      { path: 'renewal-alert', name: 'RenewalAlert', component: () => import('@/views/renewal/RenewalAlert.vue'), meta: { title: '续费预警' } },
      { path: 'competitor', name: 'Competitor', component: () => import('@/views/competitor/CompetitorList.vue'), meta: { title: '竞争对手' } },
      { path: 'contract/:id', name: 'ContractDetail', component: () => import('@/views/contract/ContractList.vue'), meta: { title: '合同详情' } }
    ]
  },
  {
    path: '/:pathMatch(.*)*',
    name: 'NotFound',
    component: () => import('@/views/NotFound.vue')
  }
]

const router = createRouter({
  history: createWebHistory(),
  routes
})

router.beforeEach((to, from, next) => {
  NProgress.start()
  const token = localStorage.getItem('token')
  if (to.meta.requiresAuth !== false && !token) {
    next('/login')
  } else if (to.path === '/login' && token) {
    next('/dashboard')
  } else {
    if (to.meta.title) {
      document.title = to.meta.title + ' - CRM客户关系管理系统'
    }
    next()
  }
})

router.afterEach(() => {
  NProgress.done()
})

export default router
