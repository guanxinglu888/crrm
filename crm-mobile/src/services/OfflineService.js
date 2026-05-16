import {NetInfo} from '@react-native-community/netinfo';
import AsyncStorage from '@react-native-async-storage/async-storage';

const OFFLINE_QUEUE_KEY = 'offline_queue';
const PENDING_SYNC_KEY = 'pending_sync';

class OfflineService {
  constructor() {
    this.isOnline = true;
    this.listeners = [];
    this.syncInProgress = false;
  }

  initialize() {
    NetInfo.addEventListener((state) => {
      const wasOffline = !this.isOnline;
      this.isOnline = state.isConnected && state.isInternetReachable;

      if (wasOffline && this.isOnline) {
        this.syncPendingOperations();
      }

      this.notifyListeners();
    });
  }

  addListener(callback) {
    this.listeners.push(callback);
    return () => {
      this.listeners = this.listeners.filter((l) => l !== callback);
    };
  }

  notifyListeners() {
    this.listeners.forEach((callback) => callback(this.isOnline));
  }

  async queueOperation(operation) {
    if (this.isOnline) {
      try {
        return await this.executeOperation(operation);
      } catch (error) {
        console.error('操作失败，添加到离线队列:', error);
      }
    }

    const queue = await this.getQueue();
    queue.push({
      ...operation,
      timestamp: Date.now(),
      id: `${Date.now()}_${Math.random().toString(36).substr(2, 9)}`,
    });

    await this.saveQueue(queue);
    await this.markPendingSync();

    throw new Error('操作已保存到离线队列，将在联网后自动同步');
  }

  async getQueue() {
    try {
      const data = await AsyncStorage.getItem(OFFLINE_QUEUE_KEY);
      return data ? JSON.parse(data) : [];
    } catch (error) {
      console.error('读取离线队列失败:', error);
      return [];
    }
  }

  async saveQueue(queue) {
    try {
      await AsyncStorage.setItem(OFFLINE_QUEUE_KEY, JSON.stringify(queue));
    } catch (error) {
      console.error('保存离线队列失败:', error);
    }
  }

  async markPendingSync() {
    try {
      await AsyncStorage.setItem(PENDING_SYNC_KEY, 'true');
    } catch (error) {
      console.error('标记待同步失败:', error);
    }
  }

  async clearPendingSync() {
    try {
      await AsyncStorage.removeItem(PENDING_SYNC_KEY);
    } catch (error) {
      console.error('清除待同步标记失败:', error);
    }
  }

  hasPendingSync() {
    return AsyncStorage.getItem(PENDING_SYNC_KEY).then((data) => data === 'true');
  }

  async syncPendingOperations() {
    if (this.syncInProgress || !this.isOnline) return;

    this.syncInProgress = true;

    try {
      const queue = await this.getQueue();
      if (queue.length === 0) {
        await this.clearPendingSync();
        return;
      }

      console.log(`开始同步 ${queue.length} 个离线操作...`);

      const successful = [];
      const failed = [];

      for (const operation of queue) {
        try {
          await this.executeOperation(operation);
          successful.push(operation.id);
        } catch (error) {
          console.error('同步操作失败:', operation.id, error);
          failed.push(operation);
        }
      }

      const remainingQueue = queue.filter((op) => !successful.includes(op.id));
      await this.saveQueue(remainingQueue);

      if (remainingQueue.length === 0) {
        await this.clearPendingSync();
      }

      console.log(
        `同步完成: 成功 ${successful.length} 个，失败 ${failed.length} 个`
      );

      return {
        success: true,
        synced: successful.length,
        failed: failed.length,
      };
    } catch (error) {
      console.error('同步过程出错:', error);
      return {success: false, error: error.message};
    } finally {
      this.syncInProgress = false;
    }
  }

  async executeOperation(operation) {
    const apiClient = require('../config/apiClient').default;

    switch (operation.method.toUpperCase()) {
      case 'GET':
        return apiClient.get(operation.url, operation.config || {});
      case 'POST':
        return apiClient.post(operation.url, operation.data || {}, operation.config || {});
      case 'PUT':
        return apiClient.put(operation.url, operation.data || {}, operation.config || {});
      case 'DELETE':
        return apiClient.delete(operation.url, operation.config || {});
      default:
        throw new Error(`不支持的HTTP方法: ${operation.method}`);
    }
  }

  async getPendingCount() {
    const queue = await this.getQueue();
    return queue.length;
  }

  async clearQueue() {
    await this.saveQueue([]);
    await this.clearPendingSync();
  }
}

export default new OfflineService();
