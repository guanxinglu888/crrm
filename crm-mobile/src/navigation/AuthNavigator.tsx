import React from 'react';
import { createStackNavigator } from '@react-navigation/stack';
import { NavigationConfig } from '@/config/navigation.config';
import { LoginScreen } from '@/screens/auth/LoginScreen';
import { RegisterScreen } from '@/screens/auth/RegisterScreen';
import { ForgotPasswordScreen } from '@/screens/auth/ForgotPasswordScreen';

const Stack = createStackNavigator();

export const AuthNavigator: React.FC = () => {
  return (
    <Stack.Navigator
      screenOptions={{
        headerShown: false,
        cardStyle: { backgroundColor: '#f5f7fa' },
      }}
      initialRouteName={NavigationConfig.ROUTES.LOGIN}
    >
      <Stack.Screen
        name={NavigationConfig.ROUTES.LOGIN}
        component={LoginScreen}
      />
      <Stack.Screen
        name={NavigationConfig.ROUTES.REGISTER}
        component={RegisterScreen}
        options={{ headerShown: false }}
      />
      <Stack.Screen
        name={NavigationConfig.ROUTES.FORGOT_PASSWORD}
        component={ForgotPasswordScreen}
        options={{ headerShown: false }}
      />
    </Stack.Navigator>
  );
};

export default AuthNavigator;
