import axios from 'axios';
import AsyncStorage from '@react-native-async-storage/async-storage';
import API_BASE_URL from './api';

const apiClient = axios.create({
  baseURL: API_BASE_URL,
  timeout: 30000,
  headers: {
    'Content-Type': 'application/json',
  },
});

let isRefreshing = false;
let failedQueue = [];

const processQueue = (error, token = null) => {
  failedQueue.forEach((prom) => {
    if (error) {
      prom.reject(error);
    } else {
      prom.resolve(token);
    }
  });
  failedQueue = [];
};

apiClient.interceptors.request.use(
  async (config) => {
    const token = await AsyncStorage.getItem('token');
    if (token) {
      config.headers.Authorization = `Bearer ${token}`;
    }

    if (__DEV__) {
      console.log(`[API Request] ${config.method?.toUpperCase()} ${config.url}`);
    }

    return config;
  },
  (error) => {
    return Promise.reject(error);
  }
);

apiClient.interceptors.response.use(
  (response) => {
    if (__DEV__) {
      console.log(
        `[API Response] ${response.config.url}:`,
        response.status
      );
    }
    return response;
  },
  async (error) => {
    const originalRequest = error.config;

    if (error.response) {
      const {status} = error.response;

      switch (status) {
        case 401:
          if (!originalRequest._retry) {
            if (isRefreshing) {
              return new Promise(function (resolve, reject) {
                failedQueue.push({resolve, reject});
              })
                .then((token) => {
                  originalRequest.headers.Authorization = `Bearer ${token}`;
                  return apiClient(originalRequest);
                })
                .catch((err) => Promise.reject(err));
            }

            originalRequest._retry = true;
            isRefreshing = true;

            try {
              const newToken = await refreshAuthToken();
              processQueue(null, newToken);

              originalRequest.headers.Authorization = `Bearer ${newToken}`;
              return apiClient(originalRequest);
            } catch (refreshError) {
              processQueue(refreshError, null);

              console.warn('Token 刷新失败，需要重新登录');

              await AsyncStorage.multiRemove([
                'token',
                'userInfo',
                'token_expiry',
              ]);

              return Promise.reject(refreshError);
            } finally {
              isRefreshing = false;
            }
          } else {
            console.warn('Token 无效或已过期');

            await AsyncStorage.multiRemove(['token', 'userInfo', 'token_expiry']);
          }
          break;

        case 403:
          console.error('没有权限访问该资源:', error.config.url);
          break;

        case 404:
          console.error('请求的资源不存在:', error.config.url);
          break;

        case 429:
          console.error('请求过于频繁，请稍后重试');
          break;

        case 500:
          console.error('服务器内部错误:', error.config.url);
          break;

        default:
          console.error(
            `请求错误 [${status}]:`,
            error.response.data?.message || '未知错误'
          );
      }
    } else if (error.request) {
      console.error('网络错误：无法连接服务器，请检查网络连接');
    } else {
      console.error('请求配置错误:', error.message);
    }

    return Promise.reject(error);
  }
);

async function refreshAuthToken() {
  try {
    const response = await axios.post(`${API_BASE_URL}/api/auth/refresh`, {
      token: await AsyncStorage.getItem('token'),
    });

    if (response.data && response.data.code === 200) {
      const newToken = response.data.data.access_token;

      await AsyncStorage.setItem('token', newToken);

      const userInfo = response.data.data.user;
      if (userInfo) {
        await AsyncStorage.setItem('userInfo', JSON.stringify(userInfo));
      }

      if (response.data.data.expires_in) {
        const expiryTime =
          Date.now() + response.data.data.expires_in * 1000;
        await AsyncStorage.setItem(
          'token_expiry',
          expiryTime.toString()
        );
      }

      console.log('Token 刷新成功');

      return newToken;
    }

    throw new Error('刷新 Token 失败：无效响应');
  } catch (error) {
    console.error('刷新 Token 异常:', error.message);
    throw error;
  }
}

export default apiClient;
