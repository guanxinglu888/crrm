/**
 * ==================== ⚡ R4: 防抖 + 批量操作工具 ====================
 */

/**
 * 防抖函数（用于搜索框等高频触发场景）
 * @param fn 要防抖的函数
 * @param delay 延迟时间（毫秒），默认800ms
 * @returns 防抖后的函数
 */
export function debounce<T extends (...args: any[]) => any>(
  fn: T,
  delay: number = 800
): (...args: Parameters<T>) => void {
  let timer: ReturnType<typeof setTimeout> | null = null
  
  return function(this: any, ...args: Parameters<T>) {
    if (timer) clearTimeout(timer)
    timer = setTimeout(() => {
      fn.apply(this, args)
    }, delay)
  }
}

/**
 * 批量操作进度管理器
 */
export class BatchProgressManager {
  private total: number = 0
  private completed: number = 0
  private failed: number = 0
  private startTime: number = 0
  private onProgress?: (progress: BatchProgress) => void
  
  constructor(options?: { onProgress?: (progress: BatchProgress) => void }) {
    this.onProgress = options?.onProgress
  }

  /**
   * 初始化批量任务
   */
  init(total: number) {
    this.total = total
    this.completed = 0
    this.failed = 0
    this.startTime = Date.now()
    this.emit()
  }

  /**
   * 标记一个任务完成
   */
  complete() {
    this.completed++
    this.emit()
  }

  /**
   * 标记一个任务失败
   */
  fail() {
    this.failed++
    this.emit()
  }

  /**
   * 获取当前进度
   */
  getProgress(): BatchProgress {
    const percent = this.total > 0 ? Math.round((this.completed + this.failed) / this.total * 100) : 0
    const elapsed = Date.now() - this.startTime
    const remaining = percent > 0 ? Math.round(elapsed / percent * (100 - percent)) : 0
    
    return {
      total: this.total,
      completed: this.completed,
      failed: this.failed,
      percent,
      elapsed,
      remaining: remaining > 0 ? remaining : 0,
      isComplete: this.completed + this.failed >= this.total,
      statusText: this.getStatusText(percent)
    }
  }

  private getStatusText(percent: number): string {
    if (percent === 0) return '准备中...'
    if (percent < 30) return '正在处理中 (' + percent + '%)...'
    if (percent < 70) return '处理过半 (' + percent + '%)...'
    if (percent < 100) return '即将完成 (' + percent + '%)...'
    return '✅ 处理完成'
  }

  private emit() {
    this.onProgress?.(this.getProgress())
  }
}

/**
 * 批量进度接口
 */
export interface BatchProgress {
  total: number
  completed: number
  failed: number
  percent: number
  elapsed: number       // 已用时间（ms）
  remaining: number     // 预计剩余时间（ms）
  isComplete: boolean
  statusText: string
}

/**
 * 格式化耗时显示
 */
export function formatDuration(ms: number): string {
  if (ms < 1000) return ms + 'ms'
  if (ms < 60000) return (ms / 1000).toFixed(1) + 's'
  const min = Math.floor(ms / 60000)
  const sec = Math.floor((ms % 60000) / 1000)
  return min + 'm ' + sec + 's'
}
