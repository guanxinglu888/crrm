import React, { useEffect, useState } from 'react';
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
import * as yup from 'yup';
import { Theme } from '@/config/theme';
import { Input, Button, LoadingSpinner } from '@/components/common';
import { renewalApi } from '@/services/api/renewal.api';
import { useRenewalStore } from '@/store/useRenewalStore';
import { formatDate } from '@/utils/formatters';

const renewalSchema = yup.object().shape({
  contract_id: yup.number().required('请选择关联合同'),
  customer_id: yup.number().optional(),
  renewal_amount: yup.number().min(0, '金额必须大于0').required('请输入续费金额'),
  renewal_start_date: yup.string().optional(),
  renewal_end_date: yup.string().required('请选择续费到期日期'),
  remark: yup.string().optional(),
});

type RenewalFormType = {
  contract_id: number;
  customer_id?: number;
  renewal_amount: number;
  renewal_start_date?: string;
  renewal_end_date: string;
  remark?: string;
};

export const RenewalFormScreen: React.FC = () => {
  const route = useRoute<any>();
  const navigation = useNavigation<any>();
  const renewalId = route.params?.id;
  const mode = route.params?.mode || 'create';
  const isEdit = mode === 'edit';

  const [loading, setLoading] = useState(false);
  const [isSubmitting, setIsSubmitting] = useState(false);

  const {
    control,
    handleSubmit,
    formState: { errors },
    reset,
  } = useForm<RenewalFormType>({
    resolver: yupResolver(renewalSchema),
    defaultValues: {
      contract_id: 0,
      customer_id: undefined,
      renewal_amount: undefined,
      renewal_start_date: '',
      renewal_end_date: '',
      remark: '',
    },
  });

  useEffect(() => {
    if (isEdit && renewalId) {
      loadRenewalData();
    } else if (!isEdit) {
      const contractData = route.params;
      if (contractData?.contractId) {
        reset({
          contract_id: contractData.contractId || 0,
          customer_id: contractData.customerId,
          renewal_amount: contractData.amount || 0,
          renewal_start_date: '',
          renewal_end_date: contractData.expireDate || '',
          remark: `合同 ${contractData.contractName || ''} 续费申请`,
        });
      }
    }
  }, [isEdit, renewalId]);

  const loadRenewalData = async () => {
    try {
      setLoading(true);
      const response = await renewalApi.getDetail(renewalId);
      const data = response.data;
      reset({
        contract_id: data.contract_id || 0,
        customer_id: data.customer_id,
        renewal_amount: data.renewal_amount || 0,
        renewal_start_date: data.renewal_start_date || '',
        renewal_end_date: data.renewal_end_date || '',
        remark: data.remark || '',
      });
    } catch (error: any) {
      Alert.alert('加载失败', error.message);
    } finally {
      setLoading(false);
    }
  };

  const onSubmit = async (data: RenewalFormType) => {
    try {
      setIsSubmitting(true);
      if (isEdit) {
        await renewalApi.update(renewalId, {
          renewal_amount: data.renewal_amount,
          renewal_end_date: data.renewal_end_date,
          renewal_start_date: data.renewal_start_date,
          remark: data.remark,
        });
        Alert.alert('成功', '续费信息已更新', [
          { text: '确定', onPress: () => navigation.goBack() },
        ]);
      } else {
        await renewalApi.create(data);
        Alert.alert('成功', '续费记录已创建', [
          { text: '确定', onPress: () => navigation.goBack() },
        ]);
      }
    } catch (error: any) {
      const message = error?.response?.data?.message || error?.message || '操作失败';
      Alert.alert('失败', message);
    } finally {
      setIsSubmitting(false);
    }
  };

  const handleSelectContract = () => {
    Alert.alert('提示', '合同选择功能待实现，可输入合同ID');
  };

  const handleSelectDate = (field: 'renewal_start_date' | 'renewal_end_date') => {
    Alert.alert(
      '选择日期',
      '日期选择器待集成，可手动输入 (格式: YYYY-MM-DD)',
      [
        { text: '取消', style: 'cancel' },
        {
          text: '确定',
          onPress: () => {
            const date = new Date().toISOString().split('T')[0];
            reset({ ...control._formValues, [field]: date });
          },
        },
      ]
    );
  };

  if (loading) {
    return (
      <View style={styles.centerContainer}>
        <LoadingSpinner size="large" />
      </View>
    );
  }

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
          <Text style={styles.title}>{isEdit ? '编辑续费' : '新建续费'}</Text>
        </View>

        <View style={styles.formContainer}>
          <Controller
            control={control}
            name="contract_id"
            render={({ field: { onChange, value } }) => (
              <View style={styles.fieldGroup}>
                <Text style={styles.label}>关联合同 *</Text>
                <TouchableOpacity style={styles.selectButton} onPress={handleSelectContract}>
                  <Text style={value ? styles.selectButtonText : styles.selectButtonPlaceholder}>
                    {value ? `合同 ID: ${value}` : '请选择关联合同'}
                  </Text>
                </TouchableOpacity>
                {errors.contract_id && (
                  <Text style={styles.errorText}>{errors.contract_id.message}</Text>
                )}
              </View>
            )}
          />

          <Controller
            control={control}
            name="renewal_amount"
            render={({ field: { onChange, value } }) => (
              <Input
                label="续费金额 *"
                value={value ? String(value) : ''}
                onChangeText={(text) => onChange(text ? parseFloat(text) : 0)}
                placeholder="请输入续费金额"
                keyboardType="decimal-pad"
                error={errors.renewal_amount?.message}
              />
            )}
          />

          <View style={styles.fieldGroup}>
            <Text style={styles.label}>续费开始日期</Text>
            <TouchableOpacity
              style={styles.selectButton}
              onPress={() => handleSelectDate('renewal_start_date')}
            >
              <Controller
                control={control}
                name="renewal_start_date"
                render={({ field: { value } }) => (
                  <Text style={value ? styles.selectButtonText : styles.selectButtonPlaceholder}>
                    {value ? formatDate(value) : '请选择开始日期（可选）'}
                  </Text>
                )}
              />
            </TouchableOpacity>
          </View>

          <View style={styles.fieldGroup}>
            <Text style={styles.label}>续费到期日期 *</Text>
            <TouchableOpacity
              style={styles.selectButton}
              onPress={() => handleSelectDate('renewal_end_date')}
            >
              <Controller
                control={control}
                name="renewal_end_date"
                render={({ field: { value } }) => (
                  <Text style={value ? styles.selectButtonText : styles.selectButtonPlaceholder}>
                    {value ? formatDate(value) : '请选择到期日期'}
                  </Text>
                )}
              />
            </TouchableOpacity>
            {errors.renewal_end_date && (
              <Text style={styles.errorText}>{errors.renewal_end_date.message}</Text>
            )}
          </View>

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
            title={isSubmitting ? '保存中...' : isEdit ? '保存修改' : '创建续费'}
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
  centerContainer: {
    flex: 1,
    justifyContent: 'center',
    alignItems: 'center',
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
  fieldGroup: {
    marginBottom: Theme.spacing.md,
  },
  label: {
    fontSize: Theme.fontSize.sm,
    fontWeight: '500',
    color: Theme.colors.textPrimary,
    marginBottom: Theme.spacing.xs,
  },
  selectButton: {
    backgroundColor: '#f5f7fa',
    borderWidth: 1,
    borderColor: Theme.colors.divider,
    borderRadius: Theme.borderRadius.sm,
    padding: Theme.spacing.sm,
    minHeight: 40,
    justifyContent: 'center',
  },
  selectButtonText: {
    fontSize: Theme.fontSize.sm,
    color: Theme.colors.textPrimary,
  },
  selectButtonPlaceholder: {
    fontSize: Theme.fontSize.sm,
    color: Theme.colors.textTertiary,
  },
  errorText: {
    fontSize: Theme.fontSize.xs,
    color: Theme.colors.danger,
    marginTop: 4,
  },
});

export default RenewalFormScreen;
