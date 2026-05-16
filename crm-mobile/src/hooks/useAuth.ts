import { useCallback, useEffect } from 'react';
import { useAuthStore } from '@/store/useAuthStore';
import { useAppStore } from '@/store/useAppStore';
import * as LocalAuthentication from 'expo-local-authentication';
import AsyncStorage from '@react-native-async-storage/async-storage';

export function useAuth() {
  const { login, logout, loadUserFromStorage } = useAuthStore();
  const { setLoading, setError } = useAppStore();

  const handleLogin = useCallback(
    async (username: string, password: string) => {
      try {
        setLoading(true);
        setError(null);
        await login(username, password);
      } catch (error: any) {
        const message = error?.response?.data?.message || '登录失败，请检查用户名和密码';
        setError(message);
        throw error;
      } finally {
        setLoading(false);
      }
    },
    [login, setLoading, setError]
  );

  const handleLogout = useCallback(async () => {
    try {
      await logout();
    } catch (error) {
      console.error('Logout failed:', error);
    }
  }, [logout]);

  const initializeAuth = useCallback(async () => {
    try {
      await loadUserFromStorage();
    } catch (error) {
      console.error('Failed to load auth from storage:', error);
    }
  }, [loadUserFromStorage]);

  return {
    handleLogin,
    handleLogout,
    initializeAuth,
  };
}

export function useBiometrics() {
  const { login } = useAuthStore();
  const { setLoading, setError } = useAppStore();

  const checkBiometrics = useCallback(async (): Promise<boolean> => {
    const hasHardware = await LocalAuthentication.hasHardwareAsync();
    const isEnrolled = await LocalAuthentication.isEnrolledAsync();
    return hasHardware && isEnrolled;
  }, []);

  const authenticateWithBiometrics = useCallback(async (): Promise<boolean> => {
    const result = await LocalAuthentication.authenticateAsync({
      promptMessage: '验证身份以登录',
      cancelLabel: '取消',
      fallbackLabel: '输入密码',
      disableDeviceFallback: true,
    });

    return result.success;
  }, []);

  const loginWithBiometrics = useCallback(async () => {
    const supported = await checkBiometrics();
    if (!supported) {
      throw new Error('设备不支持生物识别');
    }

    const authenticated = await authenticateWithBiometrics();
    if (!authenticated) {
      throw new Error('生物识别验证失败');
    }

    const username = await AsyncStorage.getItem('last_login_username');
    const savedToken = await AsyncStorage.getItem('biometric_token');

    if (!username || !savedToken) {
      throw new Error('未保存生物识别登录凭据');
    }

    setLoading(true);
    try {
      await login(username, savedToken);
    } catch (error) {
      setError('生物识别登录失败，请使用密码登录');
      throw error;
    } finally {
      setLoading(false);
    }

    return true;
  }, [checkBiometrics, authenticateWithBiometrics, login, setLoading, setError]);

  const enableBiometrics = useCallback(
    async (username: string, password: string) => {
      const supported = await checkBiometrics();
      if (!supported) {
        return false;
      }

      await AsyncStorage.setItem('last_login_username', username);
      await AsyncStorage.setItem('biometric_token', password);
      await AsyncStorage.setItem('biometrics_enabled', 'true');

      return true;
    },
    [checkBiometrics]
  );

  const disableBiometrics = useCallback(async () => {
    await AsyncStorage.multiRemove([
      'last_login_username',
      'biometric_token',
      'biometrics_enabled',
    ]);
  }, []);

  return {
    checkBiometrics,
    loginWithBiometrics,
    enableBiometrics,
    disableBiometrics,
  };
}
