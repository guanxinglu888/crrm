import React from 'react';
import { createStackNavigator } from '@react-navigation/stack';
import { NavigationConfig } from '@/config/navigation.config';
import {
  CustomerListScreen,
  CustomerDetailScreen,
  CustomerFormScreen,
  CameraScanScreen,
} from '@/screens/customer';

const Stack = createStackNavigator();

export const CustomerStackNavigator: React.FC = () => {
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
      initialRouteName={NavigationConfig.ROUTES.CUSTOMER_LIST}
    >
      <Stack.Screen
        name={NavigationConfig.ROUTES.CUSTOMER_LIST}
        component={CustomerListScreen}
        options={{
          title: '客户管理',
          headerRight: () => null,
        }}
      />
      <Stack.Screen
        name={NavigationConfig.ROUTES.CUSTOMER_DETAIL}
        component={CustomerDetailScreen}
        options={{
          title: '客户详情',
        }}
      />
      <Stack.Screen
        name={NavigationConfig.ROUTES.CUSTOMER_FORM}
        component={CustomerFormScreen}
        options={({ route }) => ({
          title: route.params?.customerId ? '编辑客户' : '新建客户',
        })}
      />
      <Stack.Screen
        name="CameraScan"
        component={CameraScanScreen}
        options={{
          title: '扫描名片',
        }}
      />
    </Stack.Navigator>
  );
};

export default CustomerStackNavigator;
