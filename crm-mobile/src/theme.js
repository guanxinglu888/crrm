import {Dimensions, Platform, StatusBar} from 'react-native';

const {width, height} = Dimensions.get('window');

const Guidelines = {
  designWidth: 375,
  designHeight: 812,

  isIOS: Platform.OS === 'ios',
  isAndroid: Platform.OS === 'android',

  screenWidth: width,
  screenHeight: height,

  statusBarHeight: StatusBar.currentHeight || (Platform.OS === 'ios' ? 44 : 0),

  horizontalScale: (size) => (width / Guidelines.designWidth) * size,
  verticalScale: (size) => (height / Guidelines.designHeight) * size,
  moderateScale: (size, factor = 0.5) =>
    size + (Guidelines.horizontalScale(size) - size) * factor,

  widthPercentage: (percentage) => (percentage / 100) * width,
  heightPercentage: (percentage) => (percentage / 100) * height,
};

const Colors = {
  primary: '#409eff',
  primaryDark: '#337ecc',
  primaryLight: '#ecf5ff',
  secondary: '#67c23a',
  warning: '#e6a23c',
  danger: '#f56c6c',
  info: '#909399',
  success: '#67c23a',

  textPrimary: '#303133',
  textRegular: '#606266',
  textSecondary: '#909399',
  textPlaceholder: '#c0c4cc',

  bgPrimary: '#ffffff',
  bgSecondary: '#f5f7fa',
  bgTertiary: '#f0f2f5',

  border: '#dcdfe6',
  borderLight: '#ebeef5',

  shadow: 'rgba(0, 0, 0, 0.1)',
};

const Spacing = {
  xs: 4,
  sm: 8,
  md: 12,
  lg: 16,
  xl: 20,
  xxl: 24,
  xxxl: 32,
};

const FontSize = {
  xs: 10,
  sm: 12,
  md: 14,
  lg: 16,
  xl: 18,
  xxl: 20,
  xxxl: 24,
  title: 28,
};

const BorderRadius = {
  sm: 4,
  md: 8,
  lg: 12,
  xl: 16,
  full: 9999,
};

export {Guidelines, Colors, Spacing, FontSize, BorderRadius};
