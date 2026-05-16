import React, { useState, useEffect } from 'react';
import {
  View,
  Text,
  StyleSheet,
  KeyboardAvoidingView,
  Platform,
  ScrollView,
  TouchableOpacity,
  Alert,
  Image,
} from 'react-native';
import { useForm, Controller } from 'react-hook-form';
import { yupResolver } from '@hookform/resolvers/yup';
import { Theme } from '@/config/theme';
import { loginSchema } from '@/utils/validators';
import { Input, Button, LoadingSpinner } from '@/components/common';
import { useAuth, useBiometrics } from '@/hooks/useAuth';
import * as LocalAuthentication from 'expo-local-authentication';

type LoginForm = {
  username: string;
  password: string;
};

export const LoginScreen: React.FC = () => {
  const { handleLogin, initializeAuth } = useAuth();
  const { checkBiometrics, loginWithBiometrics, enableBiometrics } = useBiometrics();
  const [showPassword, setShowPassword] = useState(false);
  const [biometricsSupported, setBiometricsSupported] = useState(false);
  const [rememberPassword, setRememberPassword] = useState(false);

  const {
    control,
    handleSubmit,
    formState: { errors },
    reset,
  } = useForm<LoginForm>({
    resolver: yupResolver(loginSchema),
    defaultValues: {
      username: '',
      password: '',
    },
  });

  useEffect(() => {
    initializeAuth();
    checkBiometricsSupport();
  }, []);

  const checkBiometricsSupport = async () => {
    const supported = await checkBiometrics();
    setBiometricsSupported(supported);
  };

  const onSubmit = async (data: LoginForm) => {
    try {
      await handleLogin(data.username, data.password);

      if (rememberPassword) {
        await enableBiometrics(data.username, data.password);
      }
    } catch (error: any) {
      const message = error?.response?.data?.message || error?.message || '登录失败，请重试';
      Alert.alert('登录失败', message);
    }
  };

  const handleBiometricLogin = async () => {
    try {
      await loginWithBiometrics();
    } catch (error: any) {
      Alert.alert('生物识别失败', error.message);
    }
  };

  return (
    <KeyboardAvoidingView
      style={styles.container}
      behavior={Platform.OS === 'ios' ? 'padding' : 'height'}
    >
      <ScrollView contentContainerStyle={styles.scrollContent} keyboardShouldPersistTaps="handled">
        <View style={styles.logoContainer}>
          <View style={styles.logoCircle}>
            <Text style={styles.logoText}>CRM</Text>
          </View>
          <Text style={styles.appName}>客户关系管理系统</Text>
          <Text style={styles.appVersion}>v1.0.0</Text>
        </View>

        <View style={styles.formContainer}>
          <Controller
            control={control}
            name="username"
            render={({ field: { onChange, value } }) => (
              <Input
                label="用户名"
                value={value}
                onChangeText={onChange}
                placeholder="请输入用户名或手机号"
                error={errors.username?.message}
                icon={<Text style={styles.inputIcon}>👤</Text>}
              />
            )}
          />

          <Controller
            control={control}
            name="password"
            render={({ field: { onChange, value } }) => (
              <Input
                label="密码"
                value={value}
                onChangeText={onChange}
                placeholder="请输入密码"
                secureTextEntry={!showPassword}
                error={errors.password?.message}
                icon={<Text style={styles.inputIcon}>🔒</Text>}
              />
            )}
          />

          <TouchableOpacity
            style={styles.showPasswordButton}
            onPress={() => setShowPassword(!showPassword)}
          >
            <Text style={styles.showPasswordText}>{showPassword ? '隐藏' : '显示'}</Text>
          </TouchableOpacity>

          <View style={styles.rememberContainer}>
            <TouchableOpacity
              style={styles.checkbox}
              onPress={() => setRememberPassword(!rememberPassword)}
            >
              <View style={[styles.checkboxInner, rememberPassword && styles.checkboxChecked]} />
              <Text style={styles.rememberText}>记住密码</Text>
            </TouchableOpacity>

            <TouchableOpacity style={styles.forgotPasswordButton}>
              <Text style={styles.forgotPasswordText}>忘记密码？</Text>
            </TouchableOpacity>
          </View>

          <Button
            title="登 录"
            onPress={handleSubmit(onSubmit)}
            variant="primary"
            size="large"
            fullWidth
          />

          {biometricsSupported && (
            <Button
              title="指纹/Face ID 登录"
              onPress={handleBiometricLogin}
              variant="outline"
              size="medium"
              fullWidth
            />
          )}
        </View>

        <View style={styles.footer}>
          <Text style={styles.footerText}>还没有账号？</Text>
          <TouchableOpacity>
            <Text style={styles.registerLink}>立即注册</Text>
          </TouchableOpacity>
        </View>
      </ScrollView>
    </KeyboardAvoidingView>
  );
};

const styles = StyleSheet.create({
  container: {
    flex: 1,
    backgroundColor: Theme.colors.background,
  },
  scrollContent: {
    flexGrow: 1,
    justifyContent: 'center',
    padding: Theme.spacing.lg,
  },
  logoContainer: {
    alignItems: 'center',
    marginBottom: Theme.spacing.xxl,
  },
  logoCircle: {
    width: 80,
    height: 80,
    borderRadius: 40,
    backgroundColor: Theme.colors.primary,
    justifyContent: 'center',
    alignItems: 'center',
    marginBottom: Theme.spacing.md,
  },
  logoText: {
    fontSize: Theme.fontSize.xxxl,
    fontWeight: 'bold',
    color: '#fff',
  },
  appName: {
    fontSize: Theme.fontSize.lg,
    fontWeight: '600',
    color: Theme.colors.text,
  },
  appVersion: {
    fontSize: Theme.fontSize.xs,
    color: Theme.colors.textTertiary,
    marginTop: Theme.spacing.xs,
  },
  formContainer: {
    backgroundColor: Theme.colors.surface,
    borderRadius: Theme.borderRadius.lg,
    padding: Theme.spacing.lg,
    marginBottom: Theme.spacing.lg,
    ...Theme.shadows.md,
  },
  inputIcon: {
    fontSize: Theme.fontSize.lg,
    marginRight: Theme.spacing.sm,
  },
  showPasswordButton: {
    alignSelf: 'flex-end',
    marginTop: -Theme.spacing.md,
    marginBottom: Theme.spacing.md,
  },
  showPasswordText: {
    fontSize: Theme.fontSize.xs,
    color: Theme.colors.primary,
  },
  rememberContainer: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'center',
    marginBottom: Theme.spacing.lg,
  },
  checkbox: {
    flexDirection: 'row',
    alignItems: 'center',
  },
  checkboxInner: {
    width: 16,
    height: 16,
    borderRadius: 3,
    borderWidth: 1,
    borderColor: Theme.colors.border,
    marginRight: Theme.spacing.xs,
  },
  checkboxChecked: {
    backgroundColor: Theme.colors.primary,
    borderColor: Theme.colors.primary,
  },
  rememberText: {
    fontSize: Theme.fontSize.sm,
    color: Theme.colors.textSecondary,
  },
  forgotPasswordButton: {
    padding: Theme.spacing.xs,
  },
  forgotPasswordText: {
    fontSize: Theme.fontSize.sm,
    color: Theme.colors.primary,
  },
  footer: {
    flexDirection: 'row',
    justifyContent: 'center',
    alignItems: 'center',
    marginTop: Theme.spacing.lg,
  },
  footerText: {
    fontSize: Theme.fontSize.sm,
    color: Theme.colors.textSecondary,
  },
  registerLink: {
    fontSize: Theme.fontSize.sm,
    color: Theme.colors.primary,
    fontWeight: '600',
    marginLeft: Theme.spacing.xs,
  },
});

export default LoginScreen;
