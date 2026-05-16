import 'react-native-gesture-handler';
import React from 'react';
import { StatusBar } from 'react-native';
import { NavigationContainer } from '@react-navigation/native';
import { createStackNavigator } from '@react-navigation/stack';
import { PaperProvider } from 'react-native-paper';

// TypeScript 架构的完整导航系统
import { AppNavigator } from './src/navigation';

const Stack = createStackNavigator();

const App = () => {
  return (
    <PaperProvider>
      <StatusBar barStyle="light-content" backgroundColor="#409eff" />
      <AppNavigator />
    </PaperProvider>
  );
};

export default App;
