/**
 * ==================== 🧭 CRM新手引导系统 (Welcome Tour) ====================
 * 
 * 功能：
 * 1. 分步引导（Step-by-Step Tour）：高亮关键UI元素，引导新用户
 * 2. 首次访问检测：localStorage记录是否已看过引导
 * 3. 模块专属引导配置：每个模块可自定义引导步骤
 * 4. F1帮助面板集成
 * 
 * 使用方式：
 * import { useWelcomeTour } from '@/composables/useWelcomeTour'
 * const { startTour, showTourButton, tourConfig } = useWelcomeTour('quotation')
 */

import { ref, reactive, computed, onMounted, nextTick } from 'vue'
import { ElMessage } from 'element-plus'

// 引导步骤接口
export interface TourStep {
  target: string          // CSS选择器或ref名称
  title: string           // 步骤标题
  content: string         // 步骤描述（支持HTML）
  placement?: 'top' | 'bottom' | 'left' | 'right' | 'center'
  order: number           // 步骤顺序
  icon?: string           // 图标emoji
  highlightClass?: string // 高亮样式类名
  action?: () => void     // 步骤执行时的回调（如打开弹窗）
  actionLabel?: string    // 操作按钮文字（如"试试看"）
}

// 模块引导配置
const moduleTourConfigs: Record<string, {
  moduleName: string
  steps: TourStep[]
  quickActions?: { label: string; icon: string; description: string }[]
}> = {
  quotation: {
    moduleName: '报价管理',
    steps: [
      {
        target: '.quick-create-btn, [title*="快速报价"]',
        title: '⚡ 快速报价',
        content: '点击这里可以快速创建报价单，只需填写3个核心字段即可',
        placement: 'bottom',
        order: 0,
        icon: '⚡',
        actionLabel: '体验快速报价'
      },
      {
        target: '.el-input[placeholder*="搜索"]',
        title: '🔍 智能搜索',
        content: '支持按客户名、单号、金额等关键词模糊搜索<br/><small>快捷键：<kbd>F</kbd></small>',
        placement: 'bottom',
        order: 1,
        icon: '🔍'
      },
      {
        target: '.kpi-card',
        title: '📊 数据仪表盘',
        content: '顶部展示核心KPI指标和转化率图表，实时了解业务概况',
        placement: 'bottom',
        order: 2,
        icon: '📊'
      },
      {
        target: '.smart-mode-bar, .advanced-toggle',
        title: '🧠 认知负荷优化',
        content: '复杂模块采用智能折叠设计，核心信息始终可见，高级选项按需展开',
        placement: 'bottom',
        order: 3,
        icon: '🧠'
      },
      {
        target: '[class*="undo"], [title*="撤销"]',
        title: '↩️ 撤销功能',
        content: '误操作不用怕！随时按 <kbd>Ctrl+Z</kbd> 或点击撤销按钮恢复上一步操作',
        placement: 'left',
        order: 4,
        icon: '↩️'
      },
      {
        target: '.batch-toolbar',
        title: '✅ 批量操作',
        content: '勾选多条记录后，可批量分配负责人、修改状态或导出Excel',
        placement: 'top',
        order: 5,
        icon: '✅'
      }
    ],
    quickActions: [
      { label: '新建报价', icon: '⚡', description: '3个字段即可快速创建' },
      { label: '导入客户', icon: '📥', description: '从Excel批量导入' },
      { label: '查看统计', icon: '📊', description: '转化率漏斗分析' }
    ]
  },
  
  contract: {
    moduleName: '合同管理',
    steps: [
      { target: '.quick-create-btn', title: '⚡ 快速创建合同', content: '只需填写合同名称、客户、金额即可快速录入', placement: 'bottom', order: 0, icon: '⚡' },
      { target: '.overdue-alert-panel', title: '⚠️ 逾期预警', content: '红色醒目显示所有逾期回款项，一键催款', placement: 'bottom', order: 1, icon: '⚠️' },
      { target: '.advanced-filter', title: '🔍 高级筛选', content: '支持金额范围、日期区间、逾期等多维度筛选', placement: 'bottom', order: 2, icon: '🔍' },
      { target: '.signProgress', title: '🖊️ 电子签章追踪', content: '可视化展示电子签章的完整流程进度', placement: 'left', order: 3, icon: '🖊️' },
      { target: '.adv-nav-chip', title: '⚙️ 高级选项分组', content: '财务/法务/运营三大领域分组导航，减少认知负荷', placement: 'top', order: 4, icon: '⚙️' }
    ]
  },

  renewal: {
    moduleName: '续费管理',
    steps: [
      { target: '.notice-bar', title: '⏰ 到期提醒', content: '滚动条自动提醒即将到期的客户，点击可快速跳转', placement: 'bottom', order: 0, icon: '⏰' },
      { target: '.quick-create-btn', title: '⚡ 快速续费', content: '选择原合同后自动填充金额、期限等信息', placement: 'bottom', order: 1, icon: '⚡' },
      { target: '.funnelChartRef, .chart-card', title: '📉 流失分析', content: '可视化展示客户流失漏斗，识别高风险客户', placement: 'top', order: 2, icon: '📉' },
      { target: '.health-gauge', title: '❤️ 健康度仪表盘', color: '#67c23a', content: '基于8维度评估客户续费健康等级', placement: 'left', order: 3, icon: '❤️' },
      { target: '.renewal-chip', title: '💎 分组分析面板', content: '价值/风险/数据三组专业分析模块，按需查看', placement: 'top', order: 4, icon: '💎' }
    ]
  },

  lead: {
    moduleName: '线索管理',
    steps: [
      { target: '.quick-create-btn', title: '⚡ 新增线索', content: '快速录入潜在客户线索信息', placement: 'bottom', order: 0, icon: '⚡' },
      { target: '.convert-btn', title: '🔄 转化商机', content: '将高质量线索一键转化为正式商机', placement: 'left', order: 1, icon: '🔄' },
      { target: '.score-badge', title: '📊 线索评分', content: 'AI自动计算线索质量评分(0-100分)', placement: 'top', order: 2, icon: '📊' }
    ]
  },

  opportunity: {
    moduleName: '商机管理',
    steps: [
      { target: '.pipeline-steps', title: '📈 销售漏斗', content: '6阶段销售管道可视化，拖拽推进商机阶段', placement: 'bottom', order: 0, icon: '📈' },
      { target: '.win-probability', title: '🎯 赢单概率', content: '基于历史数据智能预测赢单概率', placement: 'left', order: 1, icon: '🎯' }
    ]
  },

  delivery: {
    moduleName: '交付管理',
    steps: [
      { target: '.phase-steps', title: '📋 项目阶段', content: '6阶段项目生命周期跟踪(启动→规划→执行→监控→验收→交付)', placement: 'bottom', order: 0, icon: '📋' },
      { target: '.risk-matrix', title: '⚠️ 风险矩阵', content: '识别并跟踪项目风险，提前预警', placement: 'left', order: 1, icon: '⚠️' }
    ]
  },

  followup: {
    moduleName: '回访跟进',
    steps: [
      { target: '.mood-selector', title: '😊 客户情绪', content: '用emoji快速记录每次回访的客户情绪状态', placement: 'bottom', order: 0, icon: '😊' },
      { target: '.nps-slider', title: '📊 NPS评分', content: '-100到+100的净推荐值评分系统', placement: 'top', order: 1, icon: '📊' },
      { target: '.churn-signals', title: '⚠️ 流失信号', content: '8大流失风险信号自动检测', placement: 'left', order: 2, icon: '⚠️' }
    ]
  },

  reminder: {
    moduleName: '日程提醒',
    steps: [
      { target: '.ultra-quick-mode', title: '⚡ 超快模式', content: '仅需3个字段(标题/时间/类别)即可创建提醒', placement: 'bottom', order: 0, icon: '⚡' },
      { target: '.recurrence-rules', title: '🔁 循环规则', content: '支持每日/每周/每月/每年等多种循环模式', placement: 'left', order: 1, icon: '🔁' }
    ]
  }
}

/**
 * Welcome Tour Composable
 */
export function useWelcomeTour(moduleName: string) {
  // 状态
  const isTourActive = ref(false)
  const currentStepIndex = ref(0)
  const hasSeenTour = ref(false) // 是否已看过引导
  const showTourButton = ref(true)
  const skipTour = ref(false)

  // 配置
  const config = computed(() => moduleTourConfigs[moduleName] || { moduleName, steps: [] })
  const steps = computed(() => config.value.steps || [])
  const totalSteps = computed(() => steps.value.length)

  // 当前步骤
  const currentStep = computed(() => steps.value[currentStepIndex.value])
  const isLastStep = computed(() => currentStepIndex.value >= totalSteps.value - 1)
  const isFirstStep = computed(() => currentStepIndex.value === 0)

  // 进度百分比
  const progressPercent = computed(() =>
    totalSteps.value > 0 ? Math.round(((currentStepIndex.value + 1) / totalSteps.value) * 100) : 0
  )

  /**
   * 开始引导
   */
  async function startTour(fromBeginning = true) {
    if (fromBeginning) {
      currentStepIndex.value = 0
    }
    
    isTourActive.value = true
    skipTour.value = false
    
    await nextTick()
    
    // 执行当前步骤的高亮和定位
    highlightCurrentStep()
    
    ElMessage.info('🧭 欢迎' + (fromBeginning ? '' : '继续') + '使用' + config.value.moduleName + '引导模式')
  }

  /**
   * 结束引导
   */
  function endTour() {
    isTourActive.value = false
    hasSeenTour.value = true
    
    // 标记为已看过
    localStorage.setItem('crm_tour_seen_' + moduleName, JSON.stringify({
      seenAt: new Date().toISOString(),
      completed: !skipTour.value
    }))
    
    if (!skipTour.value) {
      ElMessage.success('🎉 恭喜完成' + config.value.moduleName + '引导！')
    }
    
    removeHighlight()
  }

  /**
   * 下一步
   */
  function nextStep() {
    if (isLastStep.value) {
      endTour()
      return
    }

    // 执行当前步骤的action回调
    if (currentStep.value?.action) {
      try {
        currentStep.value.action()
      } catch (e) {
        /* Tour step action failed */
      }
    }

    removeHighlight()
    currentStepIndex.value++
    
    nextTick(() => {
      highlightCurrentStep()
    })
  }

  /**
   * 上一步
   */
  function prevStep() {
    if (isFirstStep.value) return

    removeHighlight()
    currentStepIndex.value--
    
    nextTick(() => {
      highlightCurrentStep()
    })
  }

  /**
   * 跳过引导
   */
  function skipTheTour() {
    skipTour.value = true
    endTour()
  }

  /**
   * 高亮当前步骤的目标元素
   */
  function highlightCurrentStep() {
    if (!currentStep.value) return

    const target = document.querySelector(currentStep.value.target)
    if (!target) {
      /* Tour target not found */
      // 自动跳过找不到的步骤
      if (!isLastStep.value) {
        setTimeout(() => nextStep(), 500)
      }
      return
    }

    // 移除之前的高亮
    removeHighlight()

    // 添加高亮样式
    target.classList.add('tour-highlight')
    
    // 滚动到可见区域
    target.scrollIntoView({ behavior: 'smooth', block: 'center', inline: 'nearest' })

    // 添加脉冲动画
    target.style.animation = 'tourPulse 1.5s ease-in-out infinite'
  }

  /**
   * 移除高亮
   */
  function removeHighlight() {
    document.querySelectorAll('.tour-highlight').forEach(el => {
      el.classList.remove('tour-highlight')
      el.style.animation = ''
    })
  }

  /**
   * 重置引导状态（用于测试）
   */
  function resetTour() {
    localStorage.removeItem('crm_tour_seen_' + moduleName)
    hasSeenTour.value = false
    currentStepIndex.value = 0
  }

  /**
   * 检查是否应该自动显示引导（首次访问）
   */
  function checkFirstVisit(): boolean {
    try {
      const saved = localStorage.getItem('crm_tour_seen_' + moduleName)
      if (!saved) return true // 从未看过
      
      const data = JSON.parse(saved)
      // 如果超过30天未访问，重新显示引导
      const lastSeen = new Date(data.seenAt)
      const daysSince = (Date.now() - lastSeen.getTime()) / (1000 * 60 * 60 * 24)
      return daysSince > 30
    } catch (e) {
      return true
    }
  }

  // 初始化时检查
  onMounted(() => {
    try {
      const saved = localStorage.getItem('crm_tour_seen_' + moduleName)
      hasSeenTour.value = !!saved
    } catch (e) {
      hasSeenTour.value = false
    }
  })

  return {
    // 状态
    isTourActive,
    currentStepIndex,
    hasSeenTour,
    showTourButton,
    skipTour,
    
    // 计算属性
    config,
    steps,
    totalSteps,
    currentStep,
    isLastStep,
    isFirstStep,
    progressPercent,

    // 方法
    startTour,
    endTour,
    nextStep,
    prevStep,
    skipTheTour,
    resetTour,
    checkFirstVisit
  }
}

/**
 * 全局F1帮助面板Composable
 */
export function useHelpPanel(moduleName: string) {
  const isVisible = ref(false)

  const shortcuts = computed(() => ({
    general: [
      { key: 'N', desc: '快速创建' },
      { key: 'F', desc: '聚焦搜索框' },
      { key: 'Ctrl+Z', desc: '撤销操作' },
      { key: 'Esc', desc: '关闭弹窗/对话框' },
      { key: 'F1', desc: '打开此帮助面板' }
    ],
    module: getModuleShortcuts(moduleName)
  }))

  function toggle() {
    isVisible.value = !isVisible.value
  }

  function initF1Shortcut() {
    const handler = (e: KeyboardEvent) => {
      if (e.key === 'F1') {
        e.preventDefault()
        toggle()
      }
    }
    window.addEventListener('keydown', handler)
    return () => window.removeEventListener('keydown', handler)
  }

  return { isVisible, shortcuts, toggle, initF1Shortcut }
}

function getModuleShortcuts(mod: string): { key: string; desc: string }[] {
  const map: Record<string, { key: string; desc: string }[]> = {
    quotation: [{ key: 'W', desc: '打开分步向导' }, { key: 'E', desc: '导出PDF' }],
    contract: [{ key: 'P', desc: '添加回款记录' }],
    renewal: [{ key: 'R', desc: '发送续费提醒' }],
    lead: [{ key: 'C', desc: '转化为商机' }]
  }
  return map[mod] || []
}

// 注入全局CSS动画样式（在组件中使用前调用一次）
export function injectTourStyles() {
  if (document.getElementById('crm-tour-styles')) return
  
  const style = document.createElement('style')
  style.id = 'crm-tour-styles'
  style.textContent = `
    @keyframes tourPulse {
      0%, 100% { box-shadow: 0 0 0 0 rgba(64, 158, 255, 0.4); }
      50% { box-shadow: 0 0 0 12px rgba(64, 158, 255, 0); }
    }
    .tour-highlight {
      position: relative;
      z-index: 9999 !important;
      border-radius: 6px;
      border: 2px solid #409eff;
      background-color: rgba(64, 158, 255, 0.06);
    }
    .tour-highlight::after {
      content: '';
      position: absolute;
      inset: -4px;
      border: 2px dashed #409eff;
      border-radius: 10px;
      pointer-events: none;
      animation: tourBorderDash 1s linear infinite;
    }
    @keyframes tourBorderDash {
      to { stroke-dashoffset: -20; }
    }
  `
  document.head.appendChild(style)
}

export default useWelcomeTour
