import React, {useState, useEffect} from 'react';
import {
  View,
  Text,
  StyleSheet,
  KeyboardAvoidingView,
  Platform,
  TouchableOpacity,
  ScrollView,
  Dimensions,
  Animated,
  StatusBar,
  Alert,
} from 'react-native';
import Icon from 'react-native-vector-icons/MaterialIcons';
import AsyncStorage from '@react-native-async-storage/async-storage';
import axios from 'axios';
import API_URL from '../config/api';
import {Colors, FontSize, Spacing, BorderRadius, Guidelines} from '../theme';
import {Button, Input, LoadingSpinner} from '../components';

const {width} = Dimensions.get('window');

const LoginScreen = ({navigation}) => {
  const [username, setUsername] = useState('');
  const [password, setPassword] = useState('');
  const [loading, setLoading] = useState(false);
  const [showPassword, setShowPassword] = useState(false);
  const [errors, setErrors] = useState({});
  const [rememberMe, setRememberMe] = useState(false);

  const fadeAnim = useState(new Animated.Value(0))[0];
  const slideAnim = useState(new Animated.Value(50))[0];
  const scaleAnim = useState(new Animated.Value(0.8))[0];

  useEffect(() => {
    checkSavedCredentials();
    
    Animated.parallel([
      Animated.timing(fadeAnim, {
        toValue: 1,
        duration: 800,
        useNativeDriver: true,
      }),
      Animated.spring(slideAnim, {
        toValue: 0,
        tension: 50,
        friction: 7,
        useNativeDriver: true,
      }),
      Animated.spring(scaleAnim, {
        toValue: 1,
        tension: 40,
        friction: 7,
        useNativeDriver: true,
      }),
    ]).start();
  }, []);

  const checkSavedCredentials = async () => {
    try {
      const saved = await AsyncStorage.getItem('saved_credentials');
      if (saved) {
        const {user, remember} = JSON.parse(saved);
        if (remember && user) {
          setUsername(user);
          setRememberMe(true);
        }
      }
    } catch (error) {
      console.error('读取保存的凭据失败:', error);
    }
  };

  const validateForm = () => {
    const newErrors = {};

    if (!username.trim()) {
      newErrors.username = '请输入用户名';
    } else if (username.length < 2) {
      newErrors.username = '用户名至少2个字符';
    }

    if (!password) {
      newErrors.password = '请输入密码';
    } else if (password.length < 6) {
      newErrors.password = '密码至少6个字符';
    }

    setErrors(newErrors);
    return Object.keys(newErrors).length === 0;
  };

  const handleLogin = async () => {
    if (!validateForm()) return;

    setLoading(true);

    try {
      const credentialsToSave = {
        user: username.trim(),
        remember: rememberMe,
      };

      if (rememberMe) {
        await AsyncStorage.setItem('saved_credentials', JSON.stringify(credentialsToSave));
      } else {
        await AsyncStorage.removeItem('saved_credentials');
      }

      await performLogin(username.trim(), password);
    } catch (error) {
      console.error('登录错误:', error);
      handleLoginError(error);
    } finally {
      setLoading(false);
    }
  };

  const performLogin = async (user, pass) => {
    try {
      const response = await axios.post(`${API_URL}/api/auth/login`, {
        username: user,
        password: pass,
      });

      const data = response.data;
      const isSuccess = data.code === 200 || data.success;

      if (isSuccess && data.data) {
        const token = data.data.access_token || data.data.token;

        if (token) {
          await AsyncStorage.setItem('token', token);
          await AsyncStorage.setItem('userInfo', JSON.stringify(data.data));
          await AsyncStorage.setItem('login_time', new Date().toISOString());

          Alert.alert('登录成功', '欢迎回来！');
          
          navigation.reset({
            index: 0,
            routes: [{name: 'Home'}],
          });
        } else {
          throw new Error('未获取到访问令牌');
        }
      } else {
        throw new Error(data.message || '登录失败');
      }
    } catch (error) {
      throw error;
    }
  };

  const handleLoginError = (error) => {
    if (error.response) {
      switch (error.response.status) {
        case 401:
          setErrors({password: '用户名或密码错误'});
          break;
        case 403:
          Alert.alert('账号异常', error.response.data?.detail || '账号已被禁用');
          break;
        case 429:
          Alert.alert('操作频繁', `请稍后重试`);
          break;
        case 500:
          Alert.alert('服务器错误', '服务器暂时不可用，请稍后重试');
          break;
        default:
          Alert.alert('登录失败', error.response.data?.message || '未知错误');
      }
    } else if (error.request) {
      Alert.alert('网络错误', '无法连接服务器，请检查网络连接\n\n注意：Android模拟器请使用 10.0.2.2 访问主机');
    } else {
      if (error.message && error.message.includes('令牌')) {
        setErrors({password: error.message});
      } else {
        Alert.alert('登录失败', error.message || '未知错误');
      }
    }
  };

  const handleGuestLogin = () => {
    Alert.alert(
      '游客模式',
      '游客模式下功能受限，部分数据无法保存。\n是否继续？',
      [
        {text: '取消', style: 'cancel'},
        {
          text: '继续',
          onPress: () => {
            AsyncStorage.setItem('guest_mode', 'true');
            navigation.replace('Home');
          },
        },
      ]
    );
  };

  return (
    <KeyboardAvoidingView
      style={styles.container}
      behavior={Platform.OS === 'ios' ? 'padding' : 'height'}>
      <StatusBar barStyle="light-content" backgroundColor={Colors.primary} />

      <ScrollView
        style={styles.scrollView}
        contentContainerStyle={styles.scrollContent}
        showsVerticalScrollIndicator={false}
        keyboardShouldPersistTaps="handled">
        
        {/* 背景装饰 */}
        <View style={styles.bgDecoration}>
          <View style={[styles.circle, styles.circle1]} />
          <View style={[styles.circle, styles.circle2]} />
          <View style={[styles.circle, styles.circle3]} />
        </View>

        {/* Logo区域 - 带动画 */}
        <Animated.View
          style={[
            styles.logoSection,
            {
              opacity: fadeAnim,
              transform: [{translateY: slideAnim}, {scale: scaleAnim}],
            },
          ]}>
          <View style={styles.logoContainer}>
            <Icon name="business-center" size={64} color="#fff" />
          </View>
          <Text style={styles.appName}>CRM系统</Text>
          <Text style={styles.appSubtitle}>企业级移动管理平台</Text>
          
          {/* 环境标识 */}
          {__DEV__ && (
            <View style={styles.envBadge}>
              <Text style={styles.envBadgeText}>DEV</Text>
            </View>
          )}
        </Animated.View>

        {/* 登录表单卡片 */}
        <Animated.View
          style={[
            styles.formCard,
            {
              opacity: fadeAnim,
              transform: [{translateY: slideAnim}],
            },
          ]}>
          <Text style={styles.formTitle}>欢迎回来</Text>
          <Text style={styles.formSubtitle}>请登录您的账户以继续</Text>

          {/* 用户名输入框 */}
          <Input
            label="用户名"
            value={username}
            onChangeText={(text) => {
              setUsername(text);
              if (errors.username) setErrors({...errors, username: ''});
            }}
            placeholder="请输入用户名/手机号/邮箱"
            icon="person-outline"
            error={errors.username}
            autoCapitalize="none"
            autoCorrect={false}
            keyboardType="default"
            returnKeyType="next"
          />

          {/* 密码输入框 */}
          <Input
            label="密码"
            value={password}
            onChangeText={(text) => {
              setPassword(text);
              if (errors.password) setErrors({...errors, password: ''});
            }}
            placeholder="请输入登录密码"
            icon="lock-outline"
            secureTextEntry={!showPassword}
            error={errors.password}
            rightIcon={
              <Icon
                name={showPassword ? 'visibility-off' : 'visibility'}
                size={20}
                color={Colors.textSecondary}
              />
            }
            onIconPress={() => setShowPassword(!showPassword)}
            returnKeyType="done"
            onSubmitEditing={handleLogin}
          />

          {/* 功能选项行 */}
          <View style={styles.optionsRow}>
            <TouchableOpacity
              style={styles.rememberMe}
              onPress={() => setRememberMe(!rememberMe)}>
              <View
                style={[styles.checkbox, rememberMe && styles.checkboxChecked]}>
                {rememberMe && (
                  <Icon name="check" size={14} color="#fff" />
                )}
              </View>
              <Text style={styles.rememberMeText}>记住账号</Text>
            </TouchableOpacity>
          </View>

          {/* 登录按钮 */}
          <Button
            title={loading ? '正在登录...' : '登 录'}
            onPress={handleLogin}
            variant="primary"
            size="lg"
            fullWidth
            loading={loading}
            disabled={loading}
            style={styles.loginBtn}
          />

          {/* 分隔线 */}
          <View style={styles.divider}>
            <View style={styles.dividerLine} />
            <Text style={styles.dividerText}>或</Text>
            <View style={styles.dividerLine} />
          </View>

          {/* 游客模式 */}
          <TouchableOpacity style={styles.guestBtn} onPress={handleGuestLogin}>
            <Text style={styles.guestText}>游客模式浏览 →</Text>
          </TouchableOpacity>
        </Animated.View>

        {/* 底部信息 */}
        <View style={styles.footer}>
          <Text style={styles.footerText}>
            © 2026 CRM System. All rights reserved.
          </Text>
        </View>

        <View style={{height: Guidelines.isIOS ? 40 : 20}} />
      </ScrollView>

      {/* 全屏加载遮罩 */}
      {loading && (
        <View style={styles.loadingOverlay}>
          <View style={styles.loadingContent}>
            <LoadingSpinner size="large" color="#fff" />
            <Text style={styles.loadingTextWhite}>正在登录...</Text>
          </View>
        </View>
      )}
    </KeyboardAvoidingView>
  );
};

const styles = StyleSheet.create({
  container: {
    flex: 1,
    backgroundColor: Colors.primary,
  },
  scrollView: {
    flex: 1,
  },
  scrollContent: {
    flexGrow: 1,
  },
  bgDecoration: {
    position: 'absolute',
    top: 0,
    left: 0,
    right: 0,
    bottom: 0,
  },
  circle: {
    position: 'absolute',
    borderRadius: 9999,
    backgroundColor: 'rgba(255,255,255,0.08)',
  },
  circle1: {
    width: 300,
    height: 300,
    top: -100,
    right: -80,
  },
  circle2: {
    width: 200,
    height: 200,
    top: 200,
    left: -60,
  },
  circle3: {
    width: 150,
    height: 150,
    bottom: 100,
    right: 30,
  },
  logoSection: {
    alignItems: 'center',
    paddingTop: Guidelines.statusBarHeight + 60,
    paddingBottom: 35,
  },
  logoContainer: {
    width: 120,
    height: 120,
    borderRadius: 60,
    backgroundColor: 'rgba(255,255,255,0.15)',
    justifyContent: 'center',
    alignItems: 'center',
    marginBottom: 18,
    borderWidth: 3,
    borderColor: 'rgba(255,255,255,0.25)',
    elevation: 8,
    shadowColor: '#000',
    shadowOffset: {width: 0, height: 8},
    shadowOpacity: 0.15,
    shadowRadius: 16,
  },
  appName: {
    fontSize: 34,
    fontWeight: '900',
    color: '#fff',
    marginBottom: 8,
    letterSpacing: 2,
  },
  appSubtitle: {
    fontSize: FontSize.md,
    color: 'rgba(255,255,255,0.85)',
    marginBottom: 4,
    letterSpacing: 1,
  },
  envBadge: {
    marginTop: 12,
    backgroundColor: 'rgba(245,108,108,0.3)',
    paddingHorizontal: 12,
    paddingVertical: 4,
    borderRadius: BorderRadius.full,
    borderWidth: 1,
    borderColor: 'rgba(245,108,108,0.5)',
  },
  envBadgeText: {
    fontSize: FontSize.sm - 1,
    color: '#fef0f0',
    fontWeight: '700',
    letterSpacing: 2,
  },
  formCard: {
    backgroundColor: '#fff',
    marginHorizontal: 24,
    padding: 28,
    borderRadius: 24,
    elevation: 8,
    shadowColor: '#000',
    shadowOffset: {width: 0, height: 8},
    shadowOpacity: 0.12,
    shadowRadius: 24,
  },
  formTitle: {
    fontSize: 26,
    fontWeight: '800',
    color: Colors.textPrimary,
    marginBottom: 6,
  },
  formSubtitle: {
    fontSize: FontSize.md,
    color: Colors.textSecondary,
    marginBottom: 26,
  },
  optionsRow: {
    flexDirection: 'row',
    alignItems: 'center',
    justifyContent: 'space-between',
    marginTop: 6,
    marginBottom: 18,
    flexWrap: 'wrap',
  },
  rememberMe: {
    flexDirection: 'row',
    alignItems: 'center',
  },
  checkbox: {
    width: 20,
    height: 20,
    borderRadius: 6,
    borderWidth: 2,
    borderColor: Colors.border,
    marginRight: 8,
    justifyContent: 'center',
    alignItems: 'center',
  },
  checkboxChecked: {
    backgroundColor: Colors.primary,
    borderColor: Colors.primary,
  },
  rememberMeText: {
    fontSize: FontSize.md,
    color: Colors.textRegular,
  },
  loginBtn: {
    marginTop: 8,
    borderRadius: 14,
  },
  divider: {
    flexDirection: 'row',
    alignItems: 'center',
    marginVertical: 22,
  },
  dividerLine: {
    flex: 1,
    height: 1,
    backgroundColor: Colors.borderLight,
  },
  dividerText: {
    paddingHorizontal: 16,
    fontSize: FontSize.sm,
    color: Colors.textPlaceholder,
  },
  guestBtn: {
    alignItems: 'center',
    paddingVertical: 14,
    marginTop: 8,
  },
  guestText: {
    fontSize: FontSize.md,
    color: Colors.textSecondary,
    fontWeight: '500',
  },
  footer: {
    alignItems: 'center',
    paddingTop: 20,
    paddingBottom: 10,
  },
  footerText: {
    fontSize: FontSize.sm,
    color: 'rgba(255,255,255,0.6)',
    textAlign: 'center',
    lineHeight: 19,
  },
  loadingOverlay: {
    ...StyleSheet.absoluteFillObject,
    backgroundColor: 'rgba(64,158,255,0.95)',
    justifyContent: 'center',
    alignItems: 'center',
    zIndex: 999,
  },
  loadingContent: {
    alignItems: 'center',
  },
  loadingTextWhite: {
    marginTop: 18,
    fontSize: FontSize.lg,
    color: '#fff',
    fontWeight: '600',
  },
});

export default LoginScreen;
