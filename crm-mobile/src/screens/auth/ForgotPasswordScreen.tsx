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
import { Theme } from '@/config/theme';
import { Input, Button } from '@/components/common';

export const ForgotPasswordScreen: React.FC = ({ navigation }) => {
  const [phone, setPhone] = useState('');
  const [code, setCode] = useState('');
  const [newPassword, setNewPassword] = useState('');
  const [confirmPassword, setConfirmPassword] = useState('');
  const [countdown, setCountdown] = useState(0);
  const [step, setStep] = useState(1);

  const validatePhone = (phoneNumber: string): boolean => {
    return /^1[3-9]\d{9}$/.test(phoneNumber);
  };

  const validatePassword = (password: string): boolean => {
    return password.length >= 6;
  };

  const sendVerificationCode = async () => {
    if (!validatePhone(phone)) {
      Alert.alert('提示', '请输入有效的手机号');
      return;
    }

    try {
      // TODO: 调用发送验证码API
      Alert.alert('提示', '验证码已发送（开发环境：123456）');

      setCountdown(60);
      const timer = setInterval(() => {
        setCountdown((prev) => {
          if (prev <= 1) {
            clearInterval(timer);
            return 0;
          }
          return prev - 1;
        });
      }, 1000);
    } catch (error: any) {
      Alert.alert('发送失败', error.message);
    }
  };

  const handleVerifyCode = () => {
    if (code !== '123456') {
      Alert.alert('提示', '验证码错误');
      return;
    }
    setStep(2);
  };

  const handleResetPassword = () => {
    if (!validatePassword(newPassword)) {
      Alert.alert('提示', '密码至少6个字符');
      return;
    }

    if (newPassword !== confirmPassword) {
      Alert.alert('提示', '两次密码不一致');
      return;
    }

    try {
      // TODO: 调用重置密码API
      Alert.alert('重置成功', '请使用新密码登录', [
        { text: '确定', onPress: () => navigation.navigate('Login') },
      ]);
    } catch (error: any) {
      Alert.alert('重置失败', error.message);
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
          <Text style={styles.title}>忘记密码</Text>
          <Text style={styles.subtitle}>通过手机号重置密码</Text>
        </View>

        <View style={styles.formContainer}>
          {step === 1 ? (
            <>
              <Input
                label="手机号"
                value={phone}
                onChangeText={setPhone}
                placeholder="请输入注册时的手机号"
                keyboardType="phone-pad"
              />

              <View style={styles.codeContainer}>
                <View style={styles.codeInput}>
                  <Input
                    value={code}
                    onChangeText={setCode}
                    placeholder="请输入验证码"
                  />
                </View>
                <Button
                  title={countdown > 0 ? countdown + 's' : '获取验证码'}
                  onPress={sendVerificationCode}
                  variant="outline"
                  size="medium"
                  disabled={countdown > 0}
                />
              </View>

              <Button
                title="验证并继续"
                onPress={handleVerifyCode}
                variant="primary"
                size="large"
                fullWidth
              />
            </>
          ) : (
            <>
              <Input
                label="新密码"
                value={newPassword}
                onChangeText={setNewPassword}
                placeholder="请输入新密码（至少6位）"
                secureTextEntry
              />

              <Input
                label="确认新密码"
                value={confirmPassword}
                onChangeText={setConfirmPassword}
                placeholder="请再次输入新密码"
                secureTextEntry
              />

              <Button
                title="重置密码"
                onPress={handleResetPassword}
                variant="primary"
                size="large"
                fullWidth
              />
            </>
          )}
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
  subtitle: {
    fontSize: Theme.fontSize.sm,
    color: Theme.colors.textTertiary,
    marginTop: Theme.spacing.xs,
  },
  formContainer: {
    backgroundColor: Theme.colors.surface,
    borderRadius: Theme.borderRadius.lg,
    padding: Theme.spacing.lg,
    ...Theme.shadows.md,
  },
  codeContainer: {
    flexDirection: 'row',
    alignItems: 'center',
    marginBottom: Theme.spacing.lg,
  },
  codeInput: {
    flex: 1,
    marginRight: Theme.spacing.md,
  },
});

export default ForgotPasswordScreen;
