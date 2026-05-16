import apiClient from '../config/apiClient';
import AsyncStorage from '@react-native-async-storage/async-storage';

const CACHE_PREFIX = 'cache_';
const DEFAULT_CACHE_TIME = 5 * 60 * 1000;

const CacheService = {
  async get(key) {
    try {
      const data = await AsyncStorage.getItem(`${CACHE_PREFIX}${key}`);
      if (!data) return null;

      const {timestamp, value, expiry} = JSON.parse(data);
      const isExpired = Date.now() - timestamp > (expiry || DEFAULT_CACHE_TIME);

      if (isExpired) {
        await this.remove(key);
        return null;
      }

      return value;
    } catch (error) {
      console.error('读取缓存失败:', error);
      return null;
    }
  },

  async set(key, value, expiry = DEFAULT_CACHE_TIME) {
    try {
      const data = {
        timestamp: Date.now(),
        value,
        expiry,
      };
      await AsyncStorage.setItem(`${CACHE_PREFIX}${key}`, JSON.stringify(data));
    } catch (error) {
      console.error('写入缓存失败:', error);
    }
  },

  async remove(key) {
    try {
      await AsyncStorage.removeItem(`${CACHE_PREFIX}${key}`);
    } catch (error) {
      console.error('删除缓存失败:', error);
    }
  },

  async clear() {
    try {
      const keys = await AsyncStorage.getAllKeys();
      const cacheKeys = keys.filter((key) => key.startsWith(CACHE_PREFIX));
      await AsyncStorage.multiRemove(cacheKeys);
    } catch (error) {
      console.error('清空缓存失败:', error);
    }
  },
};

const ApiService = {
  async get(url, config = {}, useCache = false, cacheTime = DEFAULT_CACHE_TIME) {
    if (useCache) {
      const cacheKey = `${url}_${JSON.stringify(config.params || {})}`;
      const cachedData = await CacheService.get(cacheKey);
      if (cachedData) {
        return {data: cachedData, cached: true};
      }
    }

    try {
      const response = await apiClient.get(url, config);

      if (useCache && response.data) {
        const cacheKey = `${url}_${JSON.stringify(config.params || {})}`;
        await CacheService.set(cacheKey, response.data, cacheTime);
      }

      return {...response.data, cached: false};
    } catch (error) {
      console.error(`GET ${url} 失败:`, error.message);
      throw error;
    }
  },

  async post(url, data = {}, config = {}) {
    try {
      const response = await apiClient.post(url, data, config);
      return response.data;
    } catch (error) {
      console.error(`POST ${url} 失败:`, error.message);
      throw error;
    }
  },

  async put(url, data = {}, config = {}) {
    try {
      const response = await apiClient.put(url, data, config);
      return response.data;
    } catch (error) {
      console.error(`PUT ${url} 失败:`, error.message);
      throw error;
    }
  },

  async delete(url, config = {}) {
    try {
      const response = await apiClient.delete(url, config);
      return response.data;
    } catch (error) {
      console.error(`DELETE ${url} 失败:`, error.message);
      throw error;
    }
  },
};

export {ApiService, CacheService};
export default ApiService;
