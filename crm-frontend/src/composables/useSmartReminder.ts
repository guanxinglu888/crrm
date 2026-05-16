/**
 * ==================== 🧠 智能回访提醒策略引擎 ====================
 *
 * 功能：
 * 1. 基于三维规则矩阵（客户等级/商机阶段/上次联系时间）自动评估回访紧迫度
 * 2. 紧迫度评分算法（0-100分，加权计算）
 * 3. 智能建议生成（建议动作/话题/渠道/最佳时间/原因说明）
 * 4. 批量分析 + 优先级排序
 * 5. 可运行时调整的规则配置
 *
 * 三维权重分配：
 * - 客户等级 (30%): A/B/C/D → 回访间隔基准天数不同
 * - 商机阶段 (35%): 初步接洽/资格确认/方案报价/谈判/赢单 → 紧迫度递增
 * - 时间因子 (35%): 上次联系距今天数 → 超期惩罚指数
 *
 * 使用方式：
 * import { useSmartReminder } from '@/composables/useSmartReminder'
 * const { analyzeCustomer, batchAnalyze, getUrgencyLabel } = useSmartReminder()
 */

import { ref, reactive, computed } from 'vue'

// ==================== 接口定义 ====================

export interface CustomerReminderContext {
  customer_id: number
  company_name: string
  level: 'A' | 'B' | 'C' | 'D'
  last_contact_time?: string
  last_contact_topic?: string
  opportunity_stage?: string
  opportunity_amount?: number
  expected_close_date?: string
  contact_frequency_avg?: number
  preference_time?: string
  tags?: string[]
}

export interface ReminderSuggestion {
  customer_id: number
  urgency_level: 'critical' | 'high' | 'medium' | 'low' | 'none'
  urgency_score: number
  suggested_action: string
  suggested_topic: string
  suggested_channel: string
  best_time_range: string
  reason: string
  overdue_days: number
  priority_rank: number
}

export interface RuleConfig {
  levelIntervals: Record<string, number>
  stageMultipliers: Record<string, number>
  weights: { time: number; level: number; stage: number }
  criticalThreshold: number
  highThreshold: number
  mediumThreshold: number
}

// ==================== 默认规则配置 ====================

const DEFAULT_CONFIG: RuleConfig = {
  levelIntervals: { A: 5, B: 10, C: 20, D: 30 },
  stageMultipliers: {
    initial: 0.6,
    qualified: 0.8,
    proposal: 1.2,
    negotiation: 1.8,
    won: 0.3,
    lost: 0.1
  },
  weights: { time: 0.35, level: 0.30, stage: 0.35 },
  criticalThreshold: 80,
  highThreshold: 55,
  mediumThreshold: 30
}

// ==================== 辅助常量 ====================

const LEVEL_BASE_INTERVAL: Record<string, number> = {
  A: 5,
  B: 10,
  C: 20,
  D: 30
}

const STAGE_URGENCY_MULTIPLIER: Record<string, number> = {
  initial: 0.6,
  qualified: 0.8,
  proposal: 1.2,
  negotiation: 1.8,
  won: 0.3,
  lost: 0.1
}

const LEVEL_WEIGHT_MAP: Record<string, number> = {
  A: 30,
  B: 22,
  C: 14,
  D: 6
}

const URGENCY_COLOR_MAP: Record<string, string> = {
  critical: '#ef4444',
  high: '#f59e0b',
  medium: '#6366f1',
  low: '#94a3b8',
  none: '#d1d5db'
}

const URGENCY_LABEL_MAP: Record<string, string> = {
  critical: '🔴 立即联系',
  high: '🟠 今日必做',
  medium: '🟡 本周内',
  low: '🟢 有空再排',
  none: '⚪ 无需行动'
}

// ==================== 核心Composable ====================

export function useSmartReminder() {
  // ==================== 响应式状态 ====================

  const ruleConfig = reactive<RuleConfig>({ ...DEFAULT_CONFIG })
  const analysisHistory = ref<ReminderSuggestion[]>([])

  // ==================== 时间工具函数 ====================

  function getDaysSince(timeStr?: string): number {
    if (!timeStr) return 999
    return Math.floor((Date.now() - new Date(timeStr).getTime()) / 86400000)
  }

  function getDaysUntil(timeStr?: string): number {
    if (!timeStr) return 999
    return Math.floor((new Date(timeStr).getTime() - Date.now()) / 86400000)
  }

  // ==================== 核心评分算法 ====================

  /**
   * 计算紧迫度分数 (0-100)
   * 三维加权：时间因子35% + 等级因子30% + 阶段因子35%
   */
  function calculateUrgencyScore(ctx: CustomerReminderContext): number {
    const config = ruleConfig
    const daysSinceContact = getDaysSince(ctx.last_contact_time)
    const baseInterval = config.levelIntervals[ctx.level] || LEVEL_BASE_INTERVAL[ctx.level] || 20

    let timeScore = 0
    if (daysSinceContact > baseInterval * 2) {
      timeScore = 35
    } else if (daysSinceContact > baseInterval) {
      timeScore = 25 + ((daysSinceContact - baseInterval) / baseInterval) * 10
    } else if (daysSinceContact > baseInterval * 0.7) {
      timeScore = 10 + (daysSinceContact / baseInterval) * 15
    } else {
      timeScore = (daysSinceContact / baseInterval) * 10
    }

    const levelWeightMap: Record<string, number> = {
      A: 30, B: 22, C: 14, D: 6
    }
    const levelScore = levelWeightMap[ctx.level] || 6

    const stageMultiplier = config.stageMultipliers[ctx.opportunity_stage || ''] || STAGE_URGENCY_MULTIPLIER[ctx.opportunity_stage || ''] || 0.5
    const stageScore = 35 * stageMultiplier

    const rawScore =
      timeScore * config.weights.time +
      levelScore * config.weights.level +
      stageScore * config.weights.stage

    let finalScore = rawScore

    if (ctx.expected_close_date) {
      const daysToClose = getDaysUntil(ctx.expected_close_date)
      if (daysToClose <= 7 && daysToClose > 0) {
        finalScore += 15
      }
      if (daysToClose <= 0) {
        finalScore += 20
      }
    }

    if (ctx.opportunity_amount && ctx.opportunity_amount > 100000) {
      finalScore += 5
    }

    return Math.min(100, Math.round(finalScore))
  }

  // ==================== 分数→等级映射 ====================

  function scoreToLevel(score: number): ReminderSuggestion['urgency_level'] {
    const config = ruleConfig
    if (score >= config.criticalThreshold) return 'critical'
    if (score >= config.highThreshold) return 'high'
    if (score >= config.mediumThreshold) return 'medium'
    if (score >= 10) return 'low'
    return 'none'
  }

  // ==================== 智能建议生成 ====================

  function generateSuggestion(
    ctx: CustomerReminderContext,
    score: number
  ): Pick<ReminderSuggestion, 'suggested_action' | 'suggested_topic' | 'suggested_channel' | 'best_time_range' | 'reason'> {
    const daysSince = getDaysSince(ctx.last_contact_time)
    const stage = ctx.opportunity_stage || 'unknown'
    const level = ctx.level
    const baseInterval = ruleConfig.levelIntervals[level] || LEVEL_BASE_INTERVAL[level] || 30

    let action = '电话回访'
    let topic = '常规跟进'
    let channel = '电话'
    let bestTime = '09:30-11:30'
    let reason = ''

    if (level === 'A' && daysSince > 7) {
      action = '优先电话回访'
      topic = ctx.last_contact_topic ? '跟进' + ctx.last_contact_topic + '进展' : '了解最新需求变化'
      reason = (ctx.company_name || '') + ' 是A级客户，已' + daysSince + '天未联系，存在流失风险'
      bestTime = ctx.preference_time || '09:00-10:30'
    } else if (stage === 'negotiation' && daysSince > 3) {
      action = '紧急电话+微信'
      topic = '推进谈判进度，确认签约障碍'
      channel = '电话+微信'
      reason = '该客户处于谈判阶段，' + daysSince + '天未跟进可能被竞对抢走'
      bestTime = '10:00-11:00'
    } else if (stage === 'proposal' && daysSince > 5) {
      action = '电话回访'
      topic = '询问报价反馈，解答疑问'
      reason = '报价发出已' + daysSince + '天，需要主动跟进获取反馈'
    } else if (ctx.expected_close_date && getDaysUntil(ctx.expected_close_date) <= 7 && getDaysUntil(ctx.expected_close_date) > 0) {
      action = '上门拜访/视频会议'
      topic = '推动最终签约'
      channel = '上门'
      reason = '预计成交日仅剩' + getDaysUntil(ctx.expected_close_date) + '天，需全力冲刺'
    } else if (ctx.expected_close_date && getDaysUntil(ctx.expected_close_date) <= 0) {
      action = '紧急电话+上门'
      topic = '确认延期原因，重新排期'
      channel = '电话+上门'
      reason = '预计成交日期已过期' + Math.abs(getDaysUntil(ctx.expected_close_date)) + '天，需紧急处理'
    } else if (daysSince > baseInterval * 1.5) {
      action = '电话回访'
      topic = '保持联系，了解近况'
      reason = '已超过建议回访间隔的1.5倍（基准' + baseInterval + '天，已过' + daysSince + '天）'
    } else if (score >= ruleConfig.criticalThreshold) {
      action = '立即电话联系'
      topic = '高优跟进'
      reason = '综合紧迫度已达' + score + '分，属于最高优先级'
    } else if (score >= ruleConfig.highThreshold) {
      action = '今日内安排回访'
      topic = '重点跟进'
      reason = '综合紧迫度为' + score + '分，建议今日处理'
    } else {
      action = '可稍后安排'
      topic = '常规关怀'
      reason = '暂不紧急，可在空闲时安排'
    }

    return {
      suggested_action: action,
      suggested_topic: topic,
      suggested_channel: channel,
      best_time_range: bestTime,
      reason
    }
  }

  // ==================== 单个客户分析 ====================

  function analyzeCustomer(ctx: CustomerReminderContext): ReminderSuggestion {
    const score = calculateUrgencyScore(ctx)
    const level = scoreToLevel(score)
    const suggestion = generateSuggestion(ctx, score)
    const daysSince = getDaysSince(ctx.last_contact_time)
    const baseInterval = ruleConfig.levelIntervals[ctx.level] || LEVEL_BASE_INTERVAL[ctx.level] || 20

    const result: ReminderSuggestion = {
      customer_id: ctx.customer_id,
      urgency_level: level,
      urgency_score: score,
      ...suggestion,
      overdue_days: daysSince - baseInterval,
      priority_rank: 0
    }

    analysisHistory.value.unshift(result)
    if (analysisHistory.value.length > 200) {
      analysisHistory.value = analysisHistory.value.slice(0, 200)
    }

    return result
  }

  // ==================== 批量分析 + 排序 ====================

  function batchAnalyze(customers: CustomerReminderContext[]): ReminderSuggestion[] {
    const results = customers.map(c => {
      const score = calculateUrgencyScore(c)
      const level = scoreToLevel(score)
      const suggestion = generateSuggestion(c, score)
      const daysSince = getDaysSince(c.last_contact_time)
      const baseInterval = ruleConfig.levelIntervals[c.level] || LEVEL_BASE_INTERVAL[c.level] || 20

      return {
        customer_id: c.customer_id,
        urgency_level: level,
        urgency_score: score,
        ...suggestion,
        overdue_days: daysSince - baseInterval,
        priority_rank: 0
      }
    })

    results.sort((a, b) => b.urgency_score - a.urgency_score)
    results.forEach((r, idx) => { r.priority_rank = idx + 1 })

    analysisHistory.value = [...results.slice(0, 200), ...analysisHistory.value].slice(0, 200)

    return results
  }

  // ==================== 规则配置管理 ====================

  function updateRuleConfig(config: Partial<RuleConfig>): void {
    Object.assign(ruleConfig, config)
  }

  function getRuleConfig(): RuleConfig {
    return { ...ruleConfig }
  }

  function resetRuleConfig(): void {
    Object.assign(ruleConfig, { ...DEFAULT_CONFIG })
  }

  // ==================== 工具函数 ====================

  function getUrgencyColor(level: string): string {
    return URGENCY_COLOR_MAP[level] || '#d1d5db'
  }

  function getUrgencyLabel(level: string): string {
    return URGENCY_LABEL_MAP[level] || '未知'
  }

  function formatSuggestion(suggestion: ReminderSuggestion): string {
    const label = getUrgencyLabel(suggestion.urgency_level)
    const overdueText = suggestion.overdue_days > 0
      ? '已超期' + suggestion.overdue_days + '天'
      : suggestion.overdue_days < 0
        ? '未超期（还差' + Math.abs(suggestion.overdue_days) + '天到期）'
        : '刚好到期'

    return [
      '[' + (label || '') + '] 优先级 #' + (suggestion.priority_rank || ''),
      '客户#' + (suggestion.customer_id || '') + ' | 紧迫度: ' + (suggestion.urgency_score || '') + '/100',
      '建议: ' + (suggestion.suggested_action || ''),
      '话题: ' + (suggestion.suggested_topic || ''),
      '渠道: ' + (suggestion.suggested_channel || '') + ' | 最佳时间: ' + (suggestion.best_time_range || ''),
      '' + (overdueText || ''),
      '原因: ' + (suggestion.reason || '')
    ].join('\n')
  }

  // ==================== 统计信息 ====================

  const stats = computed(() => {
    const all = analysisHistory.value
    return {
      total: all.length,
      critical: all.filter(r => r.urgency_level === 'critical').length,
      high: all.filter(r => r.urgency_level === 'high').length,
      medium: all.filter(r => r.urgency_level === 'medium').length,
      low: all.filter(r => r.urgency_level === 'low').length,
      avgScore: all.length > 0
        ? Math.round(all.reduce((sum, r) => sum + r.urgency_score, 0) / all.length)
        : 0
    }
  })

  // ==================== 返回公共API ====================

  return {
    // 核心
    analyzeCustomer,
    batchAnalyze,

    // 配置
    updateRuleConfig,
    getRuleConfig,
    resetRuleConfig,

    // 工具
    getUrgencyColor,
    getUrgencyLabel,
    formatSuggestion,

    // 状态
    analysisHistory,
    stats,

    // 常量（供外部引用）
    DEFAULT_CONFIG,
    LEVEL_BASE_INTERVAL,
    STAGE_URGENCY_MULTIPLIER
  }
}

export default useSmartReminder
