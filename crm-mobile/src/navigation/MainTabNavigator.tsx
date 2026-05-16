import React from 'react';
import { Text as RNText } from 'react-native';
import { createBottomTabNavigator } from '@react-navigation/bottom-tabs';
import { Theme } from '@/config/theme';
import { NavigationConfig } from '@/config/navigation.config';

// 导入所有 Tab 页面
import { HomeScreen } from '@/screens/home';
import { CustomerListScreen } from '@/screens/customer';
import { OpportunityListScreen } from '@/screens/opportunity';
import { NotificationScreen } from '@/screens/notification';
import { ProfileScreen } from '@/screens/profile';

const Tab = createBottomTabNavigator();

const TabIcon: React.FC<{ focused: boolean; icon: string }> = ({ focused, icon }) => (
  <RNText style={{ fontSize: 24, opacity: focused ? 1 : 0.6 }}>{icon}</RNText>
);

export const MainTabNavigator: React.FC = () => {
  return (
    <Tab.Navigator
      screenOptions={{
        headerStyle: {
          backgroundColor: Theme.colors.primary,
          elevation: 0,
          shadowOpacity: 0,
        },
        headerTintColor: '#fff',
        headerTitleStyle: {
          fontWeight: '600',
          fontSize: Theme.fontSize.base,
        },
        tabBarStyle: {
          backgroundColor: '#fff',
          borderTopColor: Theme.colors.divider,
          paddingTop: Theme.spacing.xs,
          paddingBottom: Theme.spacing.sm,
          height: 60,
        },
        tabBarActiveTintColor: Theme.colors.primary,
        tabBarInactiveTintColor: Theme.colors.textTertiary,
        tabBarLabelStyle: {
          fontSize: Theme.fontSize.xs,
          marginTop: -Theme.spacing.xs,
        },
      }}
    >
      {/* Tab 1: 首页 */}
      <Tab.Screen
        name={NavigationConfig.ROUTES.HOME}
        component={HomeScreen}
        options={{
          title: '首页',
          tabBarIcon: ({ focused }) => <TabIcon focused={focused} icon="🏠" />,
        }}
      />

      {/* Tab 2: 客户 */}
      <Tab.Screen
        name={NavigationConfig.ROUTES.CUSTOMER_LIST}
        component={CustomerListScreen}
        options={{
          title: '客户',
          tabBarIcon: ({ focused }) => <TabIcon focused={focused} icon="👥" />,
        }}
      />

      {/* Tab 3: 商机 */}
      <Tab.Screen
        name={NavigationConfig.ROUTES.OPPORTUNITY_LIST}
        component={OpportunityListScreen}
        options={{
          title: '商机',
          tabBarIcon: ({ focused }) => <TabIcon focused={focused} icon="💼" />,
        }}
      />

      {/* Tab 4: 消息 */}
      <Tab.Screen
        name={NavigationConfig.ROUTES.NOTIFICATION}
        component={NotificationScreen}
        options={{
          title: '消息',
          tabBarIcon: ({ focused }) => <TabIcon focused={focused} icon="🔔" />,
        }}
      />

      {/* Tab 5: 我的 */}
      <Tab.Screen
        name={NavigationConfig.ROUTES.PROFILE}
        component={ProfileScreen}
        options={{
          title: '我的',
          tabBarIcon: ({ focused }) => <TabIcon focused={focused} icon="👤" />,
        }}
      />
    </Tab.Navigator>
  );
};

export default MainTabNavigator;
