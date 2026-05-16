import AsyncStorage from '@react-native-async-storage/async-storage';
import apiClient from '../config/apiClient';

const TOKEN_KEY = 'token';
const USER_INFO_KEY = 'userInfo';
const TOKEN_EXPIRY_KEY = 'token_expiry';
const REFRESH_TOKEN_KEY = 'refresh_token';

const AuthService = {
  async saveAuthData(token, user, expiresIn = 86400) {
    try {
      const now = Date.now();
      const expiryTime = now + expiresIn * 1000;

      await AsyncStorage.multiSet([
        [TOKEN_KEY, token],
        [USER_INFO_KEY, JSON.stringify(user)],
        [TOKEN_EXPIRY_KEY, expiryTime.toString()],
      ]);

      return true;
    } catch (error) {
      console.error('保存认证数据失败:', error);
      return false;
    }
  },

  async getAuthToken() {
    try {
      return await AsyncStorage.getItem(TOKEN_KEY);
    } catch (error) {
      console.error('获取 Token 失败:', error);
      return null;
    }
  },

  async getUserInfo() {
    try {
      const info = await AsyncStorage.getItem(USER_INFO_KEY);
      return info ? JSON.parse(info) : null;
    } catch (error) {
      console.error('获取用户信息失败:', error);
      return null;
    }
  },

  async isTokenExpired() {
    try {
      const expiryTime = await AsyncStorage.getItem(TOKEN_EXPIRY_KEY);
      if (!expiryTime) return true;

      const now = Date.now();
      const expiry = parseInt(expiryTime, 10);

      return now >= expiry;
    } catch (error) {
      console.error('检查 Token 过期失败:', error);
      return true;
    }
  },

  async shouldRefreshToken() {
    try {
      const expiryTime = await AsyncStorage.getItem(TOKEN_EXPIRY_KEY);
      if (!expiryTime) return false;

      const now = Date.now();
      const expiry = parseInt(expiryTime, 10);
      const timeUntilExpiry = expiry - now;

      const refreshThreshold = 30 * 60 * 1000;

      return timeUntilExpiry > 0 && timeUntilExpiry < refreshThreshold;
    } catch (error) {
      console.error('检查是否需要刷新 Token 失败:', error);
      return false;
    }
  },

  async refreshToken() {
    try {
      const currentToken = await this.getAuthToken();
      if (!currentToken) return false;

      const response = await apiClient.post('/api/auth/refresh', {
        token: currentToken,
      });

      if (response.data && response.data.code === 200) {
        const newToken = response.data.data.access_token;
        const userInfo = response.data.data.user || (await this.getUserInfo());

        await this.saveAuthData(newToken, userInfo);

        apiClient.defaults.headers.common[
          'Authorization'
        ] = `Bearer ${newToken}`;

        return newToken;
      }

      return false;
    } catch (error) {
      console.error('刷新 Token 失败:', error);
      return false;
    }
  },

  async clearAuthData() {
    try {
      const keysToRemove = [
        TOKEN_KEY,
        USER_INFO_KEY,
        TOKEN_EXPIRY_KEY,
        REFRESH_TOKEN_KEY,
        'saved_credentials',
        'saved_password',
        'guest_mode',
        'biometry_type',
      ];

      await AsyncStorage.multiRemove(keysToRemove);

      delete apiClient.defaults.headers.common['Authorization'];

      return true;
    } catch (error) {
      console.error('清除认证数据失败:', error);
      return false;
    }
  },

  async isAuthenticated() {
    try {
      const token = await this.getAuthToken();
      if (!token) return false;

      const expired = await this.isTokenExpired();
      if (expired) {
        const refreshed = await this.refreshToken();
        return !!refreshed;
      }

      return true;
    } catch (error) {
      console.error('检查认证状态失败:', error);
      return false;
    }
  },
};

export default AuthService;
