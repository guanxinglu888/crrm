/**
 * ==================== 🔔 CRM实时通知系统 (WebSocket) ====================
 * 
 * 功能：
 * 1. WebSocket连接管理（自动重连、心跳检测）
 * 2. 多类型通知支持（审批/分配/任务/系统告警）
 * 3. 未读计数 + 铃铛图标红点
 * 4. 通知中心弹窗（分类型展示、已读/未读、批量操作）
 * 5. 离线消息队列（断网时暂存，联网后补发）
 * 
 * 通知类型枚举：
 * - approval: 审批通知（经理收到审批请求 / 业务员收到审批结果）
 * - assignment: 分配通知（业务员收到新客户分配）
 * - task: 任务提醒（回访/续费/日程到期）
 * - system: 系统通知（维护公告/新功能上线）
 * - mention: @提及（同事在评论中@你）
 */

export type NotificationType = 'approval' | 'assignment' | 'task' | 'system' | 'mention'

import { ref, computed } from 'vue'

export interface NotificationItem {
  id: string
  type: NotificationType
  title: string
  content: string
  source_user?: string      // 触发者姓名
  source_user_id?: number
  target_user_id: number    // 接收者ID
  action_url?: string       // 点击后跳转的路径
  action_text?: string      // 按钮文字（如"去审批"、"查看详情"）
  is_read: boolean
  created_at: Date
  metadata?: Record<string, any> // 扩展数据（如合同ID、金额等）
  priority: 'low' | 'normal' | 'high' | 'urgent'
}

// 通知配置
export const NOTIFICATION_CONFIG: Record<NotificationType, { icon: string; color: string; label: string }> = {
  approval: { icon: '📋', color: '#409eff', label: '审批' },
  assignment: { icon: '👤', color: '#67c23a', label: '分配' },
  task: { icon: '⏰', color: '#e6a23c', label: '任务' },
  system: { icon: '🔔', color: '#909399', label: '系统' },
  mention: { icon: '@', color: '#f56c6c', label: '@提及' }
}

/**
 * 通知系统 Composable
 */
export function useNotification() {
  // ==================== 状态 ====================
  const notifications = ref<NotificationItem[]>([])
  const unreadCount = computed(() => notifications.value.filter(n => !n.is_read).length)
  const isConnected = ref(false)
  const wsInstance = ref<WebSocket | null>(null)
  
  // 离线消息队列（WebSocket断开时暂存）
  const offlineQueue = ref<NotificationItem[]>([])
  
  // 重连相关
  let reconnectTimer: ReturnType<typeof setTimeout> | null = null
  let heartbeatTimer: ReturnType<typeof setInterval> | null = null
  const reconnectAttempts = ref(0)
  const MAX_RECONNECT_ATTEMPTS = 10

  // ==================== WebSocket连接管理 ====================
  
  /**
   * 建立WebSocket连接
   */
  function connect(token?: string) {
    if (wsInstance.value?.readyState === WebSocket.OPEN) return
    
    const protocol = window.location.protocol === 'https:' ? 'wss:' : 'ws:'
    const host = window.location.host
    const authToken = token || localStorage.getItem('token') || ''
    
    try {
      wsInstance.value = new WebSocket(protocol + '//' + host + '/ws/notifications?token=' + authToken)
      
      wsInstance.value.onopen = () => {
        isConnected.value = true
        reconnectAttempts.value = 0
        
        // 启动心跳
        startHeartbeat()
        
        // 发送离线队列中的消息
        flushOfflineQueue()
      }
      
      wsInstance.value.onmessage = (event) => {
        handleMessage(JSON.parse(event.data))
      }
      
      wsInstance.value.onerror = (error) => {
        console.error('[🔔 通知] WebSocket错误:', error)
      }
      
      wsInstance.value.onclose = (event) => {
        isConnected.value = false
        stopHeartbeat()
        scheduleReconnect()
      }
    } catch (e) {
      console.error('[🔔 通知] 创建连接失败:', e)
    }
  }

  /**
   * 断开连接
   */
  function disconnect() {
    if (reconnectTimer) clearTimeout(reconnectTimer)
    stopHeartbeat()
    if (wsInstance.value) {
      wsInstance.value.close(1000, '用户主动断开')
      wsInstance.value = null
    }
    isConnected.value = false
  }

  /**
   * 自动重连（指数退避策略）
   */
  function scheduleReconnect() {
    if (reconnectAttempts.value >= MAX_RECONNECT_ATTEMPTS) {
      /* 达到最大重连次数，停止重连 */
      return
    }
    
    const delay = Math.min(1000 * Math.pow(2, reconnectAttempts.value), 30000)
    reconnectAttempts.value++

    reconnectTimer = setTimeout(() => connect(), delay)
  }

  /**
   * 心跳检测（每30秒发送ping）
   */
  function startHeartbeat() {
    stopHeartbeat()
    heartbeatTimer = setInterval(() => {
      if (wsInstance.value?.readyState === WebSocket.OPEN) {
        wsInstance.value.send(JSON.stringify({ type: 'ping' }))
      }
    }, 30000)
  }

  function stopHeartbeat() {
    if (heartbeatTimer) {
      clearInterval(heartbeatTimer)
      heartbeatTimer = null
    }
  }

  // ==================== 消息处理 ====================
  
  function handleMessage(data: any) {
    switch (data.type) {
      case 'pong':
        // 心跳响应，忽略
        break
        
      case 'notification':
        const notification: NotificationItem = {
          id: data.id || ('n_' + Date.now()),
          type: data.notification_type || 'system',
          title: data.title || '新通知',
          content: data.content || '',
          source_user: data.source_user,
          source_user_id: data.source_user_id,
          target_user_id: data.target_user_id,
          action_url: data.action_url,
          action_text: data.action_text,
          is_read: false,
          created_at: new Date(data.created_at || Date.now()),
          metadata: data.metadata || {},
          priority: data.priority || 'normal'
        }
        
        addNotification(notification)
        break
        
      case 'notification_list':
        // 服务端推送的历史通知列表
        if (Array.isArray(data.notifications)) {
          data.notifications.forEach((n: any) => addNotification({
            ...n,
            created_at: new Date(n.created_at)
          }))
        }
        break
        
      default:
        /* 未知消息类型 */
    }
  }

  /**
   * 添加新通知（带浏览器通知API）
   */
  function addNotification(notification: NotificationItem) {
    // 避免重复
    const exists = notifications.value.find(n => n.id === notification.id)
    if (exists) return
    
    notifications.value.unshift(notification)
    
    // 最多保留200条
    if (notifications.value.length > 200) {
      notifications.value = notifications.value.slice(0, 200)
    }
    
    // 浏览器原生通知（仅用户活跃标签页未聚焦时）
    if (document.hidden && 'Notification' in window && Notification.permission === 'granted') {
      new Notification(notification.title, {
        body: notification.content,
        icon: '/favicon.ico',
        tag: notification.id
      })
    }
    
    // 持久化到localStorage（跨会话保留）
    saveToStorage()
  }

  // ==================== 通知操作 ====================
  
  /** 标记为已读 */
  async function markAsRead(notificationId: string) {
    const item = notifications.value.find(n => n.id === notificationId)
    if (item) {
      item.is_read = true
      saveToStorage()
      
      // 通知服务端（如果在线）
      if (isConnected.value && wsInstance.value?.readyState === WebSocket.OPEN) {
        wsInstance.value.send(JSON.stringify({ type: 'mark_read', ids: [notificationId] }))
      }
    }
  }

  /** 全部标记已读 */
  async function markAllRead() {
    const unreadIds = notifications.value.filter(n => !n.is_read).map(n => n.id)
    notifications.value.forEach(n => n.is_read = true)
    saveToStorage()
    
    if (isConnected.value && wsInstance.value?.readyState === WebSocket.OPEN) {
      wsInstance.value.send(JSON.stringify({ type: 'mark_read', ids: unreadIds }))
    }
  }

  /** 删除通知 */
  function removeNotification(id: string) {
    notifications.value = notifications.value.filter(n => n.id !== id)
    saveToStorage()
  }

  /** 清空所有已读 */
  function clearAllRead() {
    notifications.value = notifications.value.filter(n => !n.is_read)
    saveToStorage()
  }

  // ==================== 便捷方法 ====================
  
  /** 
   * 发送通知（供组件调用）
   * 支持本地添加 + WebSocket广播（如果在线）
   */
  function notify(options: {
    title: string
    message?: string
    content?: string
    type?: NotificationType
    priority?: 'low' | 'normal' | 'high' | 'urgent'
    to_user_id?: number
    action_url?: string
    action_text?: string
    metadata?: Record<string, any>
  }) {
    const notification: NotificationItem = {
      id: 'n_' + Date.now() + '_' + Math.random().toString(36).substr(2, 9),
      type: options.type || 'system',
      title: options.title,
      content: options.message || options.content || '',
      target_user_id: options.to_user_id || 0,
      action_url: options.action_url,
      action_text: options.action_text,
      is_read: false,
      created_at: new Date(),
      priority: options.priority || 'normal',
      metadata: options.metadata || {}
    }
    
    addNotification(notification)
    
    if (isConnected.value && wsInstance.value?.readyState === WebSocket.OPEN) {
      wsInstance.value.send(JSON.stringify({
        type: 'notify',
        notification: {
          ...notification,
          created_at: notification.created_at.toISOString()
        }
      }))
    }
    
    return notification
  }

  /** 按类型筛选 */
  const getNotificationsByType = (type: NotificationType) =>
    computed(() => notifications.value.filter(n => n.type === type))

  /** 获取最近N条未读 */
  const recentUnread = (count: number = 5) =>
    computed(() => notifications.value.filter(n => !n.is_read).slice(0, count))

  // ==================== 持久化 ====================
  
  function saveToStorage() {
    try {
      const data = notifications.value.map(n => ({
        ...n,
        created_at: n.created_at.toISOString()
      }))
      localStorage.setItem('crm_notifications', JSON.stringify(data))
    } catch (e) {
      /* 通知保存失败 */
    }
  }

  function loadFromStorage() {
    try {
      const saved = localStorage.getItem('crm_notifications')
      if (saved) {
        const parsed = JSON.parse(saved)
        notifications.value = parsed.map((n: any) => ({
          ...n,
          created_at: new Date(n.created_at)
        }))
      }
    } catch (e) {
    /* 通知加载失败 */
  }
  }

  /** 发送离线队列中的消息 */
  function flushOfflineQueue() {
    if (offlineQueue.value.length > 0 && isConnected.value) {
      offlineQueue.value.forEach(n => addNotification(n))
      offlineQueue.value = []
    }
  }

  // ==================== 生命周期 ====================
  
  /** 请求浏览器通知权限 */
  async function requestBrowserPermission() {
    if ('Notification' in window && Notification.permission === 'default') {
      await Notification.requestPermission()
    }
  }

  /** 初始化 */
  function init() {
    loadFromStorage()
    requestBrowserPermission()
    connect()
  }

  /** 销毁 */
  function destroy() {
    disconnect()
    notifications.value = []
  }

  return {
    // 状态
    notifications,
    unreadCount,
    isConnected,
    
    // 方法
    notify,
    connect,
    disconnect,
    markAsRead,
    markAllRead,
    removeNotification,
    clearAllRead,
    init,
    destroy,
    requestBrowserPermission,
    
    // 计算属性
    getNotificationsByType,
    recentUnread,
    
    // 配置
    NOTIFICATION_CONFIG
  }
}
