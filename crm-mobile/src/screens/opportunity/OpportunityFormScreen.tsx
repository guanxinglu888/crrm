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
  Modal,
  FlatList,
} from 'react-native';
import { useRoute, useNavigation } from '@react-navigation/native';
import { useForm, Controller } from 'react-hook-form';
import { yupResolver } from '@hookform/resolvers/yup';
import { Theme } from '@/config/theme';
import { opportunitySchema } from '@/utils/validators';
import { Input, Button, LoadingSpinner, EmptyState } from '@/components/common';
import { opportunityApi } from '@/services/api/opportunity.api';
import { customerApi } from '@/services/api/customer.api';
import { OPPORTUNITY_STAGES } from '@/utils/constants';
import { CustomerListItem } from '@/types';

type OpportunityFormType = {
  name: string;
  customer_id: number;
  amount: string;
  stage: string;
  expected_close_date: string;
  source: string;
  description: string;
};

const STAGE_OPTIONS = Object.entries(OPPORTUNITY_STAGES)
  .filter(([key]) => key !== 'closed_lost')
  .map(([key, value]) => ({ key, ...value }));

const SOURCE_OPTIONS = ['电话营销', '网络推广', '客户介绍', '展会活动', '自主开发', '其他'];

export const OpportunityFormScreen: React.FC = () => {
  const route = useRoute();
  const navigation = useNavigation();
  const opportunityId = (route.params as any)?.opportunityId;
  const isEdit = !!opportunityId;

  const [showCustomerPicker, setShowCustomerPicker] = useState(false);
  const [showSourcePicker, setShowSourcePicker] = useState(false);
  const [customers, setCustomers] = useState<CustomerListItem[]>([]);
  const [selectedCustomerName, setSelectedCustomerName] = useState('');
  const [customerSearch, setCustomerSearch] = useState('');
  const [customerLoading, setCustomerLoading] = useState(false);
  const [loading, setLoading] = useState(false);

  const {
    control,
    handleSubmit,
    formState: { errors, isSubmitting },
    reset,
    setValue,
    watch,
  } = useForm<OpportunityFormType>({
    resolver: yupResolver(opportunitySchema),
    defaultValues: {
      name: '',
      customer_id: 0,
      amount: '',
      stage: 'initial',
      expected_close_date: '',
      source: '',
      description: '',
    },
  });

  const customerId = watch('customer_id');

  useEffect(() => {
    if (isEdit) {
      loadOpportunityData();
    }
  }, [opportunityId]);

  useEffect(() => {
    if (showCustomerPicker) {
      loadCustomers();
    }
  }, [showCustomerPicker, customerSearch]);

  const loadOpportunityData = async () => {
    try {
      setLoading(true);
      const response = await opportunityApi.getDetail(opportunityId);
      const data = response.data;
      reset({
        name: data.name || '',
        customer_id: data.customer_id || 0,
        amount: data.amount?.toString() || '',
        stage: data.stage || 'initial',
        expected_close_date: data.expected_close_date || '',
        source: data.source || '',
        description: data.description || '',
      });
      setSelectedCustomerName(data.customer_name || '');
    } catch (error: any) {
      Alert.alert('加载失败', error.message);
    } finally {
      setLoading(false);
    }
  };

  const loadCustomers = async () => {
    try {
      setCustomerLoading(true);
      const response = await customerApi.getList({
        page: 1,
        size: 50,
        keyword: customerSearch || undefined,
      });
      setCustomers(response.data.items || []);
    } catch (error: any) {
      console.error('加载客户列表失败:', error);
    } finally {
      setCustomerLoading(false);
    }
  };

  const handleSelectCustomer = (customer: CustomerListItem) => {
    setValue('customer_id', customer.id, { shouldValidate: true });
    setSelectedCustomerName(customer.name);
    setShowCustomerPicker(false);
  };

  const handleSelectSource = (source: string) => {
    setValue('source', source, { shouldValidate: true });
    setShowSourcePicker(false);
  };

  const onSubmit = async (data: OpportunityFormType) => {
    try {
      const submitData = {
        ...data,
        amount: parseFloat(data.amount),
      };

      if (isEdit) {
        await opportunityApi.update(opportunityId, submitData);
        Alert.alert('成功', '商机信息已更新', [
          { text: '确定', onPress: () => navigation.goBack() },
        ]);
      } else {
        await opportunityApi.create(submitData);
        Alert.alert('成功', '商机已创建', [
          { text: '确定', onPress: () => navigation.goBack() },
        ]);
      }
    } catch (error: any) {
      const message = error?.response?.data?.message || error?.message || '操作失败';
      Alert.alert('失败', message);
    }
  };

  if (loading) {
    return <LoadingSpinner fullscreen text="加载中..." />;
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
          <Text style={styles.title}>{isEdit ? '编辑商机' : '新建商机'}</Text>
        </View>

        <View style={styles.formContainer}>
          <Controller
            control={control}
            name="name"
            render={({ field: { onChange, value } }) => (
              <Input
                label="商机名称 *"
                value={value}
                onChangeText={onChange}
                placeholder="请输入商机名称"
                error={errors.name?.message}
              />
            )}
          />

          <View style={styles.fieldContainer}>
            <Text style={styles.label}>关联客户 *</Text>
            <TouchableOpacity
              style={[styles.pickerButton, errors.customer_id && styles.pickerError]}
              onPress={() => setShowCustomerPicker(true)}
            >
              <Text style={[styles.pickerText, selectedCustomerName && styles.pickerValue]}>
                {selectedCustomerName || '请选择客户'}
              </Text>
              <Text style={styles.pickerArrow}>▼</Text>
            </TouchableOpacity>
            {errors.customer_id && (
              <Text style={styles.errorText}>{errors.customer_id.message}</Text>
            )}
          </View>

          <Controller
            control={control}
            name="amount"
            render={({ field: { onChange, value } }) => (
              <Input
                label="预计金额 *"
                value={value}
                onChangeText={onChange}
                placeholder="请输入预计金额"
                keyboardType="numeric"
                error={errors.amount?.message}
              />
            )}
          />

          <View style={styles.fieldContainer}>
            <Text style={styles.label}>商机阶段 *</Text>
            <View style={styles.stageGrid}>
              {STAGE_OPTIONS.map((stage) => (
                <TouchableOpacity
                  key={stage.key}
                  style={[
                    styles.stageChip,
                    watch('stage') === stage.key && {
                      backgroundColor: stage.color,
                      borderColor: stage.color,
                    },
                  ]}
                  onPress={() => setValue('stage', stage.key, { shouldValidate: true })}
                >
                  <Text
                    style={[
                      styles.stageChipText,
                      watch('stage') === stage.key && styles.stageChipTextActive,
                    ]}
                  >
                    {stage.label}
                  </Text>
                </TouchableOpacity>
              ))}
            </View>
            {errors.stage && <Text style={styles.errorText}>{errors.stage.message}</Text>}
          </View>

          <Controller
            control={control}
            name="expected_close_date"
            render={({ field: { onChange, value } }) => (
              <Input
                label="预计成交时间 *"
                value={value}
                onChangeText={onChange}
                placeholder="格式: YYYY-MM-DD"
                error={errors.expected_close_date?.message}
              />
            )}
          />

          <View style={styles.fieldContainer}>
            <Text style={styles.label}>商机来源</Text>
            <TouchableOpacity
              style={[styles.pickerButton, errors.source && styles.pickerError]}
              onPress={() => setShowSourcePicker(true)}
            >
              <Text style={[styles.pickerText, watch('source') && styles.pickerValue]}>
                {watch('source') || '请选择来源（可选）'}
              </Text>
              <Text style={styles.pickerArrow}>▼</Text>
            </TouchableOpacity>
            {errors.source && <Text style={styles.errorText}>{errors.source.message}</Text>}
          </View>

          <Controller
            control={control}
            name="description"
            render={({ field: { onChange, value } }) => (
              <Input
                label="商机描述"
                value={value}
                onChangeText={onChange}
                placeholder="请输入商机描述（可选）"
                multiline
                numberOfLines={3}
              />
            )}
          />

          <Button
            title={isSubmitting ? '保存中...' : isEdit ? '保存修改' : '创建商机'}
            onPress={handleSubmit(onSubmit)}
            variant="primary"
            size="large"
            fullWidth
            disabled={isSubmitting}
          />
        </View>
      </ScrollView>

      <Modal
        visible={showCustomerPicker}
        transparent
        animationType="slide"
        onRequestClose={() => setShowCustomerPicker(false)}
      >
        <View style={styles.modalOverlay}>
          <View style={styles.modalContent}>
            <View style={styles.modalHeader}>
              <Text style={styles.modalTitle}>选择客户</Text>
              <TouchableOpacity onPress={() => setShowCustomerPicker(false)}>
                <Text style={styles.modalClose}>✕</Text>
              </TouchableOpacity>
            </View>

            <Input
              value={customerSearch}
              onChangeText={setCustomerSearch}
              placeholder="搜索客户名称"
            />

            {customerLoading ? (
              <LoadingSpinner text="加载客户..." />
            ) : customers.length === 0 ? (
              <EmptyState icon="" title="暂无客户" description="请先创建客户" />
            ) : (
              <FlatList
                data={customers}
                keyExtractor={(item) => String(item.id)}
                renderItem={({ item }) => (
                  <TouchableOpacity
                    style={[
                      styles.customerItem,
                      customerId === item.id && styles.customerItemSelected,
                    ]}
                    onPress={() => handleSelectCustomer(item)}
                  >
                    <View style={styles.customerItemInfo}>
                      <Text style={styles.customerItemName}>{item.name}</Text>
                      <Text style={styles.customerItemCompany}>{item.company}</Text>
                    </View>
                    {customerId === item.id && (
                      <Text style={styles.customerItemCheck}>✓</Text>
                    )}
                  </TouchableOpacity>
                )}
              />
            )}
          </View>
        </View>
      </Modal>

      <Modal
        visible={showSourcePicker}
        transparent
        animationType="slide"
        onRequestClose={() => setShowSourcePicker(false)}
      >
        <View style={styles.modalOverlay}>
          <View style={styles.modalContent}>
            <View style={styles.modalHeader}>
              <Text style={styles.modalTitle}>选择来源</Text>
              <TouchableOpacity onPress={() => setShowSourcePicker(false)}>
                <Text style={styles.modalClose}>✕</Text>
              </TouchableOpacity>
            </View>

            {SOURCE_OPTIONS.map((source) => (
              <TouchableOpacity
                key={source}
                style={[
                  styles.sourceItem,
                  watch('source') === source && styles.sourceItemSelected,
                ]}
                onPress={() => handleSelectSource(source)}
              >
                <Text
                  style={[
                    styles.sourceItemText,
                    watch('source') === source && styles.sourceItemTextSelected,
                  ]}
                >
                  {source}
                </Text>
                {watch('source') === source && (
                  <Text style={styles.sourceItemCheck}>✓</Text>
                )}
              </TouchableOpacity>
            ))}
          </View>
        </View>
      </Modal>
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
  fieldContainer: {
    marginBottom: Theme.spacing.md,
  },
  label: {
    fontSize: Theme.fontSize.sm,
    fontWeight: '600',
    color: Theme.colors.text,
    marginBottom: Theme.spacing.xs,
  },
  pickerButton: {
    flexDirection: 'row',
    alignItems: 'center',
    justifyContent: 'space-between',
    borderWidth: 1,
    borderColor: Theme.colors.border,
    borderRadius: Theme.borderRadius.md,
    backgroundColor: Theme.colors.surface,
    paddingHorizontal: Theme.spacing.md,
    paddingVertical: Theme.spacing.md,
  },
  pickerError: {
    borderColor: Theme.colors.danger,
  },
  pickerText: {
    fontSize: Theme.fontSize.base,
    color: Theme.colors.textTertiary,
  },
  pickerValue: {
    color: Theme.colors.text,
  },
  pickerArrow: {
    fontSize: Theme.fontSize.xs,
    color: Theme.colors.textTertiary,
  },
  stageGrid: {
    flexDirection: 'row',
    flexWrap: 'wrap',
    gap: Theme.spacing.sm,
    marginBottom: Theme.spacing.xs,
  },
  stageChip: {
    paddingHorizontal: Theme.spacing.md,
    paddingVertical: Theme.spacing.xs,
    borderRadius: Theme.borderRadius.full,
    backgroundColor: Theme.colors.background,
    borderWidth: 1,
    borderColor: Theme.colors.border,
  },
  stageChipText: {
    fontSize: Theme.fontSize.xs,
    color: Theme.colors.textSecondary,
  },
  stageChipTextActive: {
    color: '#fff',
    fontWeight: '600',
  },
  errorText: {
    fontSize: Theme.fontSize.xs,
    color: Theme.colors.danger,
    marginTop: Theme.spacing.xs,
  },
  modalOverlay: {
    flex: 1,
    backgroundColor: 'rgba(0, 0, 0, 0.5)',
    justifyContent: 'flex-end',
  },
  modalContent: {
    backgroundColor: Theme.colors.surface,
    borderTopLeftRadius: Theme.borderRadius.lg,
    borderTopRightRadius: Theme.borderRadius.lg,
    maxHeight: '70%',
    padding: Theme.spacing.lg,
  },
  modalHeader: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'center',
    marginBottom: Theme.spacing.md,
  },
  modalTitle: {
    fontSize: Theme.fontSize.lg,
    fontWeight: '600',
    color: Theme.colors.text,
  },
  modalClose: {
    fontSize: Theme.fontSize.xl,
    color: Theme.colors.textTertiary,
  },
  customerItem: {
    flexDirection: 'row',
    alignItems: 'center',
    paddingVertical: Theme.spacing.md,
    borderBottomWidth: 1,
    borderBottomColor: Theme.colors.divider,
  },
  customerItemSelected: {
    backgroundColor: Theme.colors.primary + '10',
  },
  customerItemInfo: {
    flex: 1,
  },
  customerItemName: {
    fontSize: Theme.fontSize.base,
    fontWeight: '600',
    color: Theme.colors.text,
    marginBottom: Theme.spacing.xs,
  },
  customerItemCompany: {
    fontSize: Theme.fontSize.sm,
    color: Theme.colors.textSecondary,
  },
  customerItemCheck: {
    fontSize: Theme.fontSize.lg,
    color: Theme.colors.primary,
    fontWeight: 'bold',
  },
  sourceItem: {
    flexDirection: 'row',
    alignItems: 'center',
    paddingVertical: Theme.spacing.md,
    borderBottomWidth: 1,
    borderBottomColor: Theme.colors.divider,
  },
  sourceItemSelected: {
    backgroundColor: Theme.colors.primary + '10',
  },
  sourceItemText: {
    fontSize: Theme.fontSize.base,
    color: Theme.colors.text,
    flex: 1,
  },
  sourceItemTextSelected: {
    color: Theme.colors.primary,
    fontWeight: '600',
  },
  sourceItemCheck: {
    fontSize: Theme.fontSize.lg,
    color: Theme.colors.primary,
    fontWeight: 'bold',
  },
});

export default OpportunityFormScreen;
