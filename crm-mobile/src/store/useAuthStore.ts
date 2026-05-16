import { create } from 'zustand';
import { User, LoginResponse } from '@/types';
import AsyncStorage from '@react-native-async-storage/async-storage';
import client from '@/services/api/client';

interface AuthState {
  user: User | null;
  token: string | null;
  isAuthenticated: boolean;
  isLoading: boolean;
  
  login: (username: string, password: string) => Promise<LoginResponse>;
  logout: () => Promise<void>;
  loadUserFromStorage: () => Promise<void>;
  updateUser: (user: Partial<User>) => void;
}

export const useAuthStore = create<AuthState>((set, get) => ({
  user: null,
  token: null,
  isAuthenticated: false,
  isLoading: false,

  login: async (username: string, password: string) => {
    set({ isLoading: true });
    try {
      const response = await client.post('/mobile/auth/login', {
        username,
        password,
        device_id: await AsyncStorage.getItem('device_id'),
      });
      
      const data: LoginResponse = response.data;
      
      await AsyncStorage.setItem('access_token', data.token);
      await AsyncStorage.setItem('refresh_token', data.refresh_token);
      await AsyncStorage.setItem('user_info', JSON.stringify(data.user));
      
      set({
        user: data.user,
        token: data.token,
        isAuthenticated: true,
        isLoading: false,
      });
      
      return data;
    } catch (error) {
      set({ isLoading: false });
      throw error;
    }
  },

  logout: async () => {
    try {
      await client.post('/mobile/auth/logout', {
        device_id: await AsyncStorage.getItem('device_id'),
      });
    } catch (error) {
      console.error('Logout error:', error);
    } finally {
      await AsyncStorage.multiRemove([
        'access_token',
        'refresh_token',
        'user_info',
      ]);
      set({
        user: null,
        token: null,
        isAuthenticated: false,
      });
    }
  },

  loadUserFromStorage: async () => {
    const userInfo = await AsyncStorage.getItem('user_info');
    const token = await AsyncStorage.getItem('access_token');
    
    if (userInfo && token) {
      set({
        user: JSON.parse(userInfo),
        token,
        isAuthenticated: true,
      });
    }
  },

  updateUser: (userData: Partial<User>) => {
    const currentUser = get().user;
    if (currentUser) {
      set({ user: { ...currentUser, ...userData } });
    }
  },
}));

export default useAuthStore;
