import React, { useState } from 'react';
import {
  View,
  Text,
  StyleSheet,
  KeyboardAvoidingView,
  Platform,
  ScrollView,
  TouchableOpacity,
  Alert,
} from 'react-native';
import { useForm, Controller } from 'react-hook-form';
import { yupResolver } from '@hookform/resolvers/yup';
import { Theme } from '@/config/theme';
import { registerSchema } from '@/utils/validators';
import { Input, Button } from '@/components/common';
import client from '@/services/api/client';

type RegisterForm = {
  username: string;
  password: string;
  confirmPassword: string;
  name: string;
  phone: string;
};

export const RegisterScreen: React.FC = ({ navigation }) => {
  const [showPassword, setShowPassword] = useState(false);
  const [showConfirmPassword, setShowConfirmPassword] = useState(false);

  const {
    control,
    handleSubmit,
    formState: { errors, isSubmitting },
  } = useForm<RegisterForm>({
    resolver: yupResolver(registerSchema),
    defaultValues: {
      username: '',
      password: '',
      confirmPassword: '',
      name: '',
      phone: '',
    },
  });

  const onSubmit = async (data: RegisterForm) => {
    try {
      const response = await client.post('/mobile/auth/register', {
        username: data.username,
        password: data.password,
        name: data.name,
        phone: data.phone,
      });

      if (response.code === 200) {
        Alert.alert('注册成功', '请登录您的新账号', [
          { text: '确定', onPress: () => navigation.navigate('Login') },
        ]);
      }
    } catch (error: any) {
      const message = error?.response?.data?.message || error?.message || '注册失败，请重试';
      Alert.alert('注册失败', message);
    }
  };

  return (
    <KeyboardAvoidingView
      style={styles.container}
      behavior={Platform.OS === 'ios' ? 'padding' : 'height'}
    >
      <ScrollView contentContainerStyle={styles.scrollContent} keyboardShouldPersistTaps="handled">
        <View style={styles.header}>
          <TouchableOpacity onPress={() => navigation.goBack()} style={styles.backButton}>
            <Text style={styles.backButtonText}>← 返回</Text>
          </TouchableOpacity>
          <Text style={styles.title}>注册新账号</Text>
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
                placeholder="请输入用户名（字母、数字、下划线）"
                error={errors.username?.message}
              />
            )}
          />

          <Controller
            control={control}
            name="name"
            render={({ field: { onChange, value } }) => (
              <Input
                label="姓名"
                value={value}
                onChangeText={onChange}
                placeholder="请输入真实姓名"
                error={errors.name?.message}
              />
            )}
          />

          <Controller
            control={control}
            name="phone"
            render={({ field: { onChange, value } }) => (
              <Input
                label="手机号"
                value={value}
                onChangeText={onChange}
                placeholder="请输入手机号"
                keyboardType="phone-pad"
                error={errors.phone?.message}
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
                placeholder="密码需包含大小写字母和数字"
                secureTextEntry={!showPassword}
                error={errors.password?.message}
              />
            )}
          />

          <TouchableOpacity
            style={styles.showPasswordButton}
            onPress={() => setShowPassword(!showPassword)}
          >
            <Text style={styles.showPasswordText}>{showPassword ? '隐藏' : '显示'}</Text>
          </TouchableOpacity>

          <Controller
            control={control}
            name="confirmPassword"
            render={({ field: { onChange, value } }) => (
              <Input
                label="确认密码"
                value={value}
                onChangeText={onChange}
                placeholder="请再次输入密码"
                secureTextEntry={!showConfirmPassword}
                error={errors.confirmPassword?.message}
              />
            )}
          />

          <TouchableOpacity
            style={styles.showPasswordButton}
            onPress={() => setShowConfirmPassword(!showConfirmPassword)}
          >
            <Text style={styles.showPasswordText}>{showConfirmPassword ? '隐藏' : '显示'}</Text>
          </TouchableOpacity>

          <Button
            title={isSubmitting ? '注册中...' : '注 册'}
            onPress={handleSubmit(onSubmit)}
            variant="primary"
            size="large"
            fullWidth
            disabled={isSubmitting}
          />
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
    padding: Theme.spacing.lg,
  },
  header: {
    marginBottom: Theme.spacing.lg,
  },
  backButton: {
    marginBottom: Theme.spacing.md,
  },
  backButtonText: {
    fontSize: Theme.fontSize.base,
    color: Theme.colors.primary,
    fontWeight: '600',
  },
  title: {
    fontSize: Theme.fontSize.xxl,
    fontWeight: 'bold',
    color: Theme.colors.text,
  },
  formContainer: {
    backgroundColor: Theme.colors.surface,
    borderRadius: Theme.borderRadius.lg,
    padding: Theme.spacing.lg,
    ...Theme.shadows.md,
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
});

export default RegisterScreen;
