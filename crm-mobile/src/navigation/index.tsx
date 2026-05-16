import React, { useEffect } from 'react';
import { NavigationContainer } from '@react-navigation/native';
import { AuthNavigator } from './AuthNavigator';
import { MainTabNavigator } from './MainTabNavigator';
import { useAuthStore } from '@/store/useAuthStore';
import { useAppStore } from '@/store/useAppStore';
import { LoadingSpinner } from '@/components/common';

export const AppNavigator: React.FC = () => {
  const { isAuthenticated, loadUserFromStorage } = useAuthStore();
  const { isAppLoading, initializeNetworkListener } = useAppStore();

  useEffect(() => {
    loadUserFromStorage();
    const unsubscribe = initializeNetworkListener();
    return () => unsubscribe && unsubscribe();
  }, []);

  if (isAppLoading) {
    return <LoadingSpinner fullscreen text="正在加载..." />;
  }

  return (
    <NavigationContainer>
      {isAuthenticated ? <MainTabNavigator /> : <AuthNavigator />}
    </NavigationContainer>
  );
};

export default AppNavigator;
