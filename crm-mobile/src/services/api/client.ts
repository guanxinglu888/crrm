import axios from 'axios';
import AsyncStorage from '@react-native-async-storage/async-storage';
import { AppConfig } from '@/config/app.config';

const client = axios.create({
  baseURL: AppConfig.API_BASE_URL,
  timeout: AppConfig.TIMEOUT,
  headers: {
    'Content-Type': 'application/json',
    Accept: 'application/json',
  },
});

client.interceptors.request.use(
  async (config) => {
    const token = await AsyncStorage.getItem('access_token');
    if (token) {
      config.headers.Authorization = 'Bearer ' + token;
    }
    return config;
  },
  (error) => Promise.reject(error)
);

client.interceptors.response.use(
  (response) => response.data,
  async (error) => {
    const originalRequest = error.config;
    
    if (error.response?.status === 401 && !originalRequest._retry) {
      originalRequest._retry = true;
      
      try {
        const refreshToken = await AsyncStorage.getItem('refresh_token');
        if (!refreshToken) {
          throw new Error('No refresh token');
        }
        
        const response = await axios.post(AppConfig.API_BASE_URL + '/mobile/auth/refresh-token', {
          refresh_token: refreshToken,
          device_id: await AsyncStorage.getItem('device_id'),
        });
        
        const { token, refresh_token: newRefreshToken } = response.data.data;
        
        await AsyncStorage.setItem('access_token', token);
        await AsyncStorage.setItem('refresh_token', newRefreshToken);
        
        originalRequest.headers.Authorization = 'Bearer ' + token;
        return client(originalRequest);
      } catch (refreshError) {
        await AsyncStorage.multiRemove(['access_token', 'refresh_token', 'user_info']);
        throw refreshError;
      }
    }
    
    return Promise.reject(error);
  }
);

export default client;
