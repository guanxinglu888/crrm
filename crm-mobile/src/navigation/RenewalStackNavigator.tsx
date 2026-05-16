import React from 'react';
import { createStackNavigator } from '@react-navigation/stack';
import { NavigationConfig } from '@/config/navigation.config';
import {
  RenewalListScreen,
  RenewalDetailScreen,
  RenewalFormScreen,
} from '@/screens/renewal';

const Stack = createStackNavigator();

export const RenewalStackNavigator: React.FC = () => {
  return (
    <Stack.Navigator
      screenOptions={{
        headerStyle: {
          backgroundColor: '#fff',
          elevation: 0,
          shadowOpacity: 0,
        },
        headerTintColor: '#303133',
        headerTitleStyle: {
          fontWeight: '600',
          fontSize: 16,
        },
      }}
      initialRouteName={NavigationConfig.ROUTES.RENEWAL_LIST}
    >
      <Stack.Screen
        name={NavigationConfig.ROUTES.RENEWAL_LIST}
        component={RenewalListScreen}
        options={{
          title: '续费管理',
        }}
      />
      <Stack.Screen
        name={NavigationConfig.ROUTES.RENEWAL_DETAIL}
        component={RenewalDetailScreen}
        options={{
          title: '续费详情',
        }}
      />
      <Stack.Screen
        name={NavigationConfig.ROUTES.RENEWAL_FORM}
        component={RenewalFormScreen}
        options={({ route }) => ({
          title: route.params?.mode === 'edit' ? '编辑续费' : '新建续费',
        })}
      />
    </Stack.Navigator>
  );
};

export default RenewalStackNavigator;
