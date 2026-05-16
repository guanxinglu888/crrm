import React, { useEffect } from 'react';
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
import { useRoute, useNavigation } from '@react-navigation/native';
import { useForm, Controller } from 'react-hook-form';
import { yupResolver } from '@hookform/resolvers/yup';
import { Theme } from '@/config/theme';
import { customerSchema } from '@/utils/validators';
import { Input, Button, LoadingSpinner } from '@/components/common';
import { customerApi } from '@/services/api/customer.api';

type CustomerFormType = {
  name: string;
  company: string;
  phone: string;
  email?: string;
  address?: string;
  source?: string;
  level?: 'A' | 'B' | 'C' | 'D';
  remark?: string;
};

export const CustomerFormScreen: React.FC = () => {
  const route = useRoute();
  const navigation = useNavigation();
  const customerId = (route.params as any)?.customerId;
  const isEdit = !!customerId;

  const {
    control,
    handleSubmit,
    formState: { errors, isSubmitting },
    reset,
  } = useForm<CustomerFormType>({
    resolver: yupResolver(customerSchema),
    defaultValues: {
      name: '',
      company: '',
      phone: '',
      email: '',
      address: '',
      source: '',
      level: 'C',
      remark: '',
    },
  });

  useEffect(() => {
    if (isEdit) {
      loadCustomerData();
    }
  }, [customerId]);

  const loadCustomerData = async () => {
    try {
      const response = await customerApi.getDetail(customerId);
      const data = response.data;
      reset({
        name: data.name || '',
        company: data.company || '',
        phone: data.phone || '',
        email: data.email || '',
        address: data.address || '',
        source: data.source || '',
        level: data.level || 'C',
        remark: data.remark || '',
      });
    } catch (error: any) {
      Alert.alert('加载失败', error.message);
    }
  };

  const onSubmit = async (data: CustomerFormType) => {
    try {
      if (isEdit) {
        await customerApi.update(customerId, data);
        Alert.alert('成功', '客户信息已更新', [
          { text: '确定', onPress: () => navigation.goBack() },
        ]);
      } else {
        await customerApi.create(data);
        Alert.alert('成功', '客户已创建', [
          { text: '确定', onPress: () => navigation.goBack() },
        ]);
      }
    } catch (error: any) {
      const message = error?.response?.data?.message || error?.message || '操作失败';
      Alert.alert('失败', message);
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
          <Text style={styles.title}>{isEdit ? '编辑客户' : '新建客户'}</Text>
        </View>

        <View style={styles.formContainer}>
          <Controller
            control={control}
            name="name"
            render={({ field: { onChange, value } }) => (
              <Input
                label="客户名称 *"
                value={value}
                onChangeText={onChange}
                placeholder="请输入客户姓名"
                error={errors.name?.message}
              />
            )}
          />

          <Controller
            control={control}
            name="company"
            render={({ field: { onChange, value } }) => (
              <Input
                label="公司名称 *"
                value={value}
                onChangeText={onChange}
                placeholder="请输入公司全称"
                error={errors.company?.message}
              />
            )}
          />

          <Controller
            control={control}
            name="phone"
            render={({ field: { onChange, value } }) => (
              <Input
                label="手机号 *"
                value={value}
                onChangeText={onChange}
                placeholder="请输入11位手机号"
                keyboardType="phone-pad"
                error={errors.phone?.message}
              />
            )}
          />

          <Controller
            control={control}
            name="email"
            render={({ field: { onChange, value } }) => (
              <Input
                label="邮箱"
                value={value}
                onChangeText={onChange}
                placeholder="请输入邮箱地址（可选）"
                keyboardType="email-address"
                error={errors.email?.message}
              />
            )}
          />

          <Controller
            control={control}
            name="address"
            render={({ field: { onChange, value } }) => (
              <Input
                label="地址"
                value={value}
                onChangeText={onChange}
                placeholder="请输入详细地址（可选）"
                multiline
                numberOfLines={2}
              />
            )}
          />

          <Controller
            control={control}
            name="remark"
            render={({ field: { onChange, value } }) => (
              <Input
                label="备注"
                value={value}
                onChangeText={onChange}
                placeholder="请输入备注信息（可选）"
                multiline
                numberOfLines={3}
              />
            )}
          />

          <Button
            title={isSubmitting ? '保存中...' : isEdit ? '保存修改' : '创建客户'}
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
});

export default CustomerFormScreen;
