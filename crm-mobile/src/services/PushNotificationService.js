/**
 * FCM 推送通知服务
 * 处理推送通知的注册、接收、展示
 */

import {Platform, Alert, Linking, AppState, DeviceEventEmitter} from 'react-native';
import AsyncStorage from '@react-native-async-storage/async-storage';
import messaging from '@react-native-firebase/messaging';
import ApiClient from '../config/apiClient';
import AuthService from './AuthService';

const DEVICE_TOKEN_KEY = 'fcm_device_token';

class PushNotificationService {
  constructor() {
    this.isInitialized = false;
    this.messageHandler = null;
    this.backgroundHandler = null;
  }

  /**
   * 初始化 FCM 服务
   */
  async initialize() {
    if (this.isInitialized) {
      console.log('FCM 已初始化，跳过重复初始化');
      return true;
    }

    try {
      console.log('[FCM] 正在初始化推送通知服务...');

      // 请求通知权限（iOS 必需，Android 13+ 推荐）
      const authStatus = await messaging().requestPermission();
      const enabled =
        authStatus === messaging.AuthorizationStatus.AUTHORIZED ||
        authStatus === messaging.AuthorizationStatus.PROVISIONAL;

      if (!enabled) {
        console.warn('[FCM] 用户拒绝了通知权限');
        return false;
      }

      // 获取设备 Token
      const token = await this.getOrRegisterToken();
      if (!token) {
        console.error('[FCM] 获取设备 Token 失败');
        return false;
      }

      // 监听前台消息
      this.setupForegroundMessageHandler();

      // 监听后台/退出状态消息
      this.setupBackgroundMessageHandler();

      // 监听 Token 刷新
      this.setupTokenRefreshHandler();

      this.isInitialized = true;

      console.log('[FCM] 推送通知服务初始化成功');
      return true;
    } catch (error) {
      console.error('[FCM] 初始化失败:', error);
      return false;
    }
  }

  /**
   * 获取或注册设备 Token
   */
  async getOrRegisterToken() {
    try {
      // 检查本地缓存的 Token
      let token = await AsyncStorage.getItem(DEVICE_TOKEN_KEY);

      if (!token) {
        // 获取新的 Token
        token = await messaging().getToken();

        // 保存到本地
        await AsyncStorage.setItem(DEVICE_TOKEN_KEY, token);

        // 注册到服务器
        await this.registerTokenToServer(token);

        console.log('[FCM] 新设备 Token 获取成功:', token.substring(0, 20));
      } else {
        console.log('[FCM] 使用缓存的设备 Token:', token.substring(0, 20));
      }

      return token;
    } catch (error) {
      console.error('[FCM] 获取设备 Token 失败:', error);
      return null;
    }
  }

  /**
   * 将 Token 注册到后端服务器
   */
  async registerTokenToServer(token) {
    try {
      const authToken = await AuthService.getAuthToken();

      if (!authToken) {
        console.warn('[FCM] 未登录，暂不注册设备 Token');
        return;
      }

      await ApiClient.post('/api/push/register-device', {
        device_token: token,
        platform: Platform.OS,
        device_model: `${Platform.OS} ${Platform.Version}`,
      });

      console.log('[FCM] 设备 Token 注册到服务器成功');
    } catch (error) {
      console.warn('[FCM] 设备 Token 注册失败（非关键错误）:', error.message);
    }
  }

  /**
   * 设置前台消息处理程序
   */
  setupForegroundMessageHandler() {
    this.messageHandler = messaging().onMessage(async (remoteMessage) => {
      console.log('[FCM] 收到前台消息:', remoteMessage);

      // 显示本地通知（使用 react-native-push-notification 或 Alert）
      this.showForegroundNotification(remoteMessage);

      // 发送事件给 UI 层
      DeviceEventEmitter.emit('onNotificationReceived', remoteMessage);
    });
  }

  /**
   * 设置后台/退出状态消息处理程序
   */
  setupBackgroundMessageHandler() {
    // 当应用从后台被通知唤醒时触发
    messaging().onNotificationOpenedApp((remoteMessage) => {
      console.log('[FCM] 从后台点击通知打开应用:', remoteMessage);
      this.handleNotificationPress(remoteMessage);
    });

    // 当应用完全关闭时，通过通知打开
    messaging()
      .getInitialNotification()
      .then((remoteMessage) => {
        if (remoteMessage) {
          console.log('[FCM] 从关闭状态通过通知打开应用:', remoteMessage);
          this.handleNotificationPress(remoteMessage);
        }
      });
  }

  /**
   * 设置 Token 刷新处理程序
   */
  setupTokenRefreshHandler() {
    messaging().onTokenRefresh(async (newToken) => {
      console.log('[FCM] 设备 Token 已刷新:', newToken.substring(0, 20));

      // 更新本地缓存
      await AsyncStorage.setItem(DEVICE_TOKEN_KEY, newToken);

      // 重新注册到服务器
      await this.registerTokenToServer(newToken);
    });
  }

  /**
   * 显示前台通知（使用 Alert 作为降级方案）
   */
  showForegroundNotification(remoteMessage) {
    const {
      notification: {title, body},
      data,
    } = remoteMessage;

    Alert.alert(
      title || '新消息',
      body || '您收到了一条新消息',
      [
        {text: '稍后查看', style: 'cancel'},
        {
          text: '立即查看',
          onPress: () => this.handleNotificationPress(remoteMessage),
        },
      ]
    );
  }

  /**
   * 处理通知点击事件
   */
  handleNotificationPress(remoteMessage) {
    const {data} = remoteMessage;

    if (!data) {
      console.log('[FCM] 通知无附加数据，不进行页面跳转');
      this.logNotificationEvent('press_no_data', remoteMessage);
      return;
    }

    // 根据通知类型跳转到对应页面
    const routeMap = {
      approval: 'ApprovalList',
      task: 'TaskList',
      renewal: 'RenewalList',
      customer: 'CustomerDetail',
      opportunity: 'OpportunityList',
      contract: 'ContractList',
    };

    const targetRoute = routeMap[data.related_type];
    
    // 详细日志记录（用于调试和验证）
    console.log('\n[FCM NOTIFICATION CLICK] ==================================');
    console.log(`[FCM] 📱 通知点击事件触发`);
    console.log(`[FCM] ──────────────────────────────────────');
    console.log(`[FCM] 通知类型: ${data.related_type || '未知'}`);
    console.log(`[FCM] 目标路由: ${targetRoute || '无匹配'}`);
    console.log(`[FCM] 关联ID:   ${data.related_id || 'N/A'}`);
    console.log(`[FCM] 操作类型: ${data.action || 'N/A'}`);
    console.log(`[FCM] 测试场景: ${data.test_scenario || 'N/A'}`);
    console.log(`[FCM] 时间戳:   ${new Date().toISOString()}`);
    console.log(`[FCM] 完整数据:', JSON.stringify(data, null, 2));
    console.log('[FCM] ==================================================\n');

    // 记录到本地存储（用于测试报告）
    this.saveNotificationLog({
      event: 'notification_click',
      timestamp: new Date().toISOString(),
      data: data,
      targetRoute: targetRoute,
    });

    if (targetRoute) {
      // 使用 NavigationService 跳转（需要配合 React Navigation）
      console.log(`[FCM] ✅ 准备跳转到 ${targetRoute}, ID: ${data.related_id}`);
      
      // 发送全局事件
      DeviceEventEmitter.emit('onNavigateFromNotification', {
        route: targetRoute,
        params: { id: data.related_id, ...data },
        timestamp: Date.now(),
      });

      this.logNotificationEvent('navigation_triggered', {targetRoute, data});
    } else {
      console.log(`[FCM] ⚠️ 未知的通知类型: ${data.related_type}，无法确定跳转目标`);
      this.logNotificationEvent('unknown_type', {type: data.related_type, data});
    }
  }

  /**
   * 记录通知事件日志（用于测试验证）
   */
  async logNotificationEvent(eventType, eventData) {
    try {
      const logEntry = {
        event: eventType,
        timestamp: new Date().toISOString(),
        data: eventData,
        deviceInfo: {
          platform: Platform.OS,
          version: Platform.Version,
        }
      };

      // 获取现有日志
      const existingLogs = await AsyncStorage.getItem('fcm_notification_logs');
      let logs = existingLogs ? JSON.parse(existingLogs) : [];
      
      // 添加新日志（保留最近 100 条）
      logs.unshift(logEntry);
      if (logs.length > 100) {
        logs = logs.slice(0, 100);
      }

      // 保存日志
      await AsyncStorage.setItem('fcm_notification_logs', JSON.stringify(logs));
      
      console.log(`[FCM] 📝 事件已记录: ${eventType}`);
    } catch (error) {
      console.error('[FCM] 日志记录失败:', error);
    }
  }

  /**
   * 保存通知详情（用于测试报告）
   */
  async saveNotificationLog(logData) {
    try {
      const notificationHistory = await AsyncStorage.getItem('fcm_notification_history');
      let history = notificationHistory ? JSON.parse(notificationHistory) : [];
      
      history.unshift(logData);
      if (history.length > 50) {
        history = history.slice(0, 50);
      }

      await AsyncStorage.setItem('fcm_notification_history', JSON.stringify(history));
    } catch (error) {
      console.error('[FCM] 保存通知历史失败:', error);
    }
  }

  /**
   * 获取通知日志（用于导出测试报告）
   */
  async getNotificationLogs() {
    try {
      const logs = await AsyncStorage.getItem('fcm_notification_logs');
      return logs ? JSON.parse(logs) : [];
    } catch (error) {
      console.error('[FCM] 获取通知日志失败:', error);
      return [];
    }
  }

  /**
   * 导出通知日志为可读格式
   */
  async exportNotificationReport() {
    const logs = await this.getNotificationLogs();
    const history = await AsyncStorage.getItem('fcm_notification_history');
    const historyData = history ? JSON.parse(history) : [];

    const report = {
      exportTime: new Date().toISOString(),
      totalEvents: logs.length,
      totalNotifications: historyData.length,
      events: logs,
      notifications: historyData,
      summary: this.generateSummary(logs, historyData),
    };

    // 保存报告文件
    const reportKey = `fcm_report_${Date.now()}`;
    await AsyncStorage.setItem(reportKey, JSON.stringify(report));

    console.log('\n[FCM REPORT] ==================================================');
    console.log('[FCM REPORT] 📊 FCM 推送通知测试报告');
    console.log('[FCM REPORT] ==================================================');
    console.log(`[FCM REPORT] 导出时间: ${report.exportTime}`);
    console.log(`[FCM REPORT] 总事件数: ${report.totalEvents}`);
    console.log(`[FCM REPORT] 通知总数: ${report.totalNotifications}`);
    console.log('[FCM REPORT] -------------------------------------------------');
    console.log('[FCM REPORT] 统计摘要:');
    
    Object.entries(report.summary).forEach(([key, value]) => {
      console.log(`[FCM REPORT]   • ${key}: ${value}`);
    });

    console.log('[FCM REPORT] ==================================================\n');

    return report;
  }

  /**
   * 生成统计摘要
   */
  generateSummary(logs, notifications) {
    const summary = {
      '前台接收': logs.filter(l => l.event === 'foreground_message').length,
      '后台接收': logs.filter(l => l.event === 'background_message').length,
      '通知点击': logs.filter(l => l.event === 'notification_click').length,
      '导航触发': logs.filter(l => l.event === 'navigation_triggered').length,
      '未知类型': logs.filter(l => l.event === 'unknown_type').length,
    };

    // 按通知类型统计
    const typeStats = {};
    notifications.forEach(n => {
      const type = n.data?.related_type || 'unknown';
      typeStats[type] = (typeStats[type] || 0) + 1;
    });
    
    Object.entries(typeStats).forEach(([type, count]) => {
      summary[`"${type}" 类型通知`] = count;
    });

    return summary;
  }

  /**
   * 订阅通知事件（供 UI 组件使用）
   */
  subscribeToNotifications(callback) {
    const subscription = DeviceEventEmitter.addListener(
      'onNotificationReceived',
      callback
    );
    return subscription;
  }

  /**
   * 订阅导航事件（供 UI 组件使用）
   */
  subscribeToNavigation(callback) {
    const subscription = DeviceEventEmitter.addListener(
      'onNavigateFromNotification',
      callback
    );
    return subscription;
  }

  /**
   * 注销设备 Token（登出时调用）
   */
  async unregisterDevice() {
    try {
      const token = await AsyncStorage.getItem(DEVICE_TOKEN_KEY);

      if (token) {
        await ApiClient.delete(`/api/push/unregister-device/${token}`);
        await AsyncStorage.removeItem(DEVICE_TOKEN_KEY);

        console.log('[FCM] 设备已注销');
      }
    } catch (error) {
      console.error('[FCM] 注销设备失败:', error);
    }
  }

  /**
   * 清理所有监听器
   */
  cleanup() {
    if (this.messageHandler) {
      this.messageHandler();
      this.messageHandler = null;
    }

    if (this.backgroundHandler) {
      this.backgroundHandler();
      this.backgroundHandler = null;
    }

    this.isInitialized = false;
    console.log('[FCM] 推送通知服务已清理');
  }

  /**
   * 检查通知权限状态
   */
  async checkPermission() {
    const authStatus = await messaging().hasPermission();
    const enabled =
      authStatus === messaging.AuthorizationStatus.AUTHORIZED ||
      authStatus === messaging.AuthorizationStatus.PROVISIONAL;

    return {
      enabled,
      status: authStatus,
      statusName: this.getAuthorizationStatusName(authStatus),
    };
  }

  /**
   * 打开系统设置（当用户拒绝权限时引导前往开启）
   */
  async openSettings() {
    if (Platform.OS === 'ios') {
      Linking.openURL('app-settings:');
    } else {
      Linking.openSettings();
    }
  }

  /**
   * 获取权限状态名称
   */
  getAuthorizationStatusName(status) {
    const statusMap = {
      [messaging.AuthorizationStatus.NOT_DETERMINED]: '未确定',
      [messaging.AuthorizationStatus.DENIED]: '已拒绝',
      [messaging.AuthorizationStatus.AUTHORIZED]: '已授权',
      [messaging.AuthorizationStatus.PROVISIONAL]: '临时授权',
    };
    return statusMap[status] || '未知';
  }
}

// 导出单例实例
const pushNotificationService = new PushNotificationService();

export default pushNotificationService;
export {PushNotificationService};
