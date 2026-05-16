import React, { useEffect } from 'react';
import {
  View,
  Text,
  StyleSheet,
  ScrollView,
  TouchableOpacity,
  ActivityIndicator,
  Alert,
} from 'react-native';
import { useRoute, useNavigation, useFocusEffect } from '@react-navigation/native';
import { Theme } from '@/config/theme';
import { LoadingSpinner, EmptyState } from '@/components/common';
import { useRenewalStore } from '@/store/useRenewalStore';
import { formatCurrency, formatDate } from '@/utils/formatters';

const RENEWAL_STATUS = {
  0: { label: '待确认', color: Theme.colors.warning, bgColor: '#fff7e6' },
  1: { label: '进行中', color: Theme.colors.primary, bgColor: '#ecf5ff' },
  2: { label: '已完成', color: Theme.colors.success, bgColor: '#f0f9eb' },
  3: { label: '已流失', color: Theme.colors.danger, bgColor: '#fef0f0' },
};

const MOCK_RENEWAL = {
  id: 1,
  contract_id: 1,
  contract_name: '年度技术服务合同',
  customer_id: 1,
  customer_name: '北京科技有限公司',
  renewal_amount: 150000,
  renewal_start_date: '2024-03-15',
  renewal_end_date: '2025-03-14',
  status: 0,
  reminder_date: '2025-02-14',
  reminder_status: 0,
  remark: '年度技术服务合同续费，客户表示有续费意向，需要跟进确认具体金额和服务范围。',
  owner_id: 1,
  owner_name: '张三',
  create_time: '2024-02-15 10:30:00',
  update_time: '2024-02-20 14:20:00',
};

export const RenewalDetailScreen: React.FC = () => {
  const route = useRoute<any>();
  const navigation = useNavigation<any>();
  const { id } = route.params || {};

  const { currentRenewal, loading, fetchRenewalDetail, clearCurrentRenewal, renewToContract } = useRenewalStore();

  useFocusEffect(
    React.useCallback(() => {
      if (id) {
        fetchRenewalDetail(id);
      }
      return () => {
        clearCurrentRenewal();
      };
    }, [id])
  );

  const renewal = currentRenewal || MOCK_RENEWAL;
  const statusInfo = RENEWAL_STATUS[renewal.status as keyof typeof RENEWAL_STATUS];

  const handleToContract = () => {
    Alert.alert(
      '确认转合同',
      '是否将此续费记录转为正式合同？',
      [
        { text: '取消', style: 'cancel' },
        {
          text: '确认',
          onPress: async () => {
            try {
              await renewToContract(id, {
                contract_name: `${renewal.customer_name} - 续签合同`,
                contract_type: '软件',
              });
              Alert.alert('成功', '已转为正式合同');
              navigation.goBack();
            } catch (error) {
              Alert.alert('失败', '转合同失败，请重试');
            }
          },
        },
      ]
    );
  };

  const handleEdit = () => {
    navigation.navigate('RenewalForm', { mode: 'edit', id: renewal.id });
  };

  const renderStatusBadge = () => (
    <View style={[styles.statusBadge, { backgroundColor: statusInfo.bgColor }]}>
      <Text style={[styles.statusText, { color: statusInfo.color }]}>
        {statusInfo.label}
      </Text>
    </View>
  );

  const renderBasicInfo = () => (
    <View style={styles.card}>
      <View style={styles.cardHeader}>
        <Text style={styles.cardTitle}>基本信息</Text>
        {renderStatusBadge()}
      </View>

      <View style={styles.infoGrid}>
        <View style={styles.infoItem}>
          <Text style={styles.infoLabel}>客户名称</Text>
          <Text style={styles.infoValue}>{renewal.customer_name}</Text>
        </View>
        <View style={styles.infoItem}>
          <Text style={styles.infoLabel}>关联合同</Text>
          <Text style={styles.infoValue}>{renewal.contract_name}</Text>
        </View>
        <View style={styles.infoItem}>
          <Text style={styles.infoLabel}>续费金额</Text>
          <Text style={[styles.infoValue, styles.amountValue]}>
            {formatCurrency(renewal.renewal_amount)}
          </Text>
        </View>
        <View style={styles.infoItem}>
          <Text style={styles.infoLabel}>续费开始</Text>
          <Text style={styles.infoValue}>
            {renewal.renewal_start_date ? formatDate(renewal.renewal_start_date) : '-'}
          </Text>
        </View>
        <View style={styles.infoItem}>
          <Text style={styles.infoLabel}>续费到期</Text>
          <Text style={styles.infoValue}>{formatDate(renewal.renewal_end_date)}</Text>
        </View>
        <View style={styles.infoItem}>
          <Text style={styles.infoLabel}>提醒日期</Text>
          <Text style={styles.infoValue}>
            {renewal.reminder_date ? formatDate(renewal.reminder_date) : '-'}
          </Text>
        </View>
        <View style={styles.infoItem}>
          <Text style={styles.infoLabel}>负责人</Text>
          <Text style={styles.infoValue}>{renewal.owner_name}</Text>
        </View>
        <View style={styles.infoItem}>
          <Text style={styles.infoLabel}>创建时间</Text>
          <Text style={styles.infoValue}>{renewal.create_time}</Text>
        </View>
      </View>
    </View>
  );

  const renderRemark = () => (
    <View style={styles.card}>
      <Text style={styles.cardTitle}>备注信息</Text>
      <Text style={styles.remarkText}>{renewal.remark || '暂无备注'}</Text>
    </View>
  );

  const renderActions = () => {
    if (renewal.status === 2) return null;

    return (
      <View style={styles.actionBar}>
        <TouchableOpacity style={styles.actionButton} onPress={handleEdit}>
          <Text style={styles.actionButtonText}>编辑</Text>
        </TouchableOpacity>
        {renewal.status === 0 && (
          <TouchableOpacity
            style={[styles.actionButton, styles.primaryButton]}
            onPress={handleToContract}
          >
            <Text style={styles.primaryButtonText}>转合同</Text>
          </TouchableOpacity>
        )}
      </View>
    );
  };

  if (loading && !currentRenewal) {
    return (
      <View style={styles.centerContainer}>
        <ActivityIndicator size="large" color={Theme.colors.primary} />
      </View>
    );
  }

  return (
    <View style={styles.container}>
      <ScrollView showsVerticalScrollIndicator={false}>
        {renderBasicInfo()}
        {renderRemark()}
        <View style={{ height: 80 }} />
      </ScrollView>
      {renderActions()}
    </View>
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
  card: {
    backgroundColor: '#fff',
    margin: Theme.spacing.sm,
    borderRadius: Theme.borderRadius.md,
    padding: Theme.spacing.md,
    shadowColor: '#000',
    shadowOffset: { width: 0, height: 1 },
    shadowOpacity: 0.1,
    shadowRadius: 2,
    elevation: 2,
  },
  cardHeader: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'center',
    marginBottom: Theme.spacing.md,
  },
  cardTitle: {
    fontSize: Theme.fontSize.base,
    fontWeight: '600',
    color: Theme.colors.textPrimary,
  },
  statusBadge: {
    paddingHorizontal: Theme.spacing.sm,
    paddingVertical: Theme.spacing.xs,
    borderRadius: Theme.borderRadius.xs,
  },
  statusText: {
    fontSize: Theme.fontSize.sm,
    fontWeight: '500',
  },
  infoGrid: {
    flexDirection: 'row',
    flexWrap: 'wrap',
  },
  infoItem: {
    width: '50%',
    marginBottom: Theme.spacing.md,
  },
  infoLabel: {
    fontSize: Theme.fontSize.xs,
    color: Theme.colors.textTertiary,
    marginBottom: 4,
  },
  infoValue: {
    fontSize: Theme.fontSize.sm,
    color: Theme.colors.textPrimary,
  },
  amountValue: {
    color: Theme.colors.danger,
    fontWeight: '600',
  },
  remarkText: {
    fontSize: Theme.fontSize.sm,
    color: Theme.colors.textSecondary,
    lineHeight: 20,
  },
  actionBar: {
    flexDirection: 'row',
    padding: Theme.spacing.md,
    borderTopWidth: 1,
    borderTopColor: Theme.colors.divider,
    backgroundColor: '#fff',
  },
  actionButton: {
    flex: 1,
    paddingVertical: Theme.spacing.sm,
    borderRadius: Theme.borderRadius.sm,
    alignItems: 'center',
    borderWidth: 1,
    borderColor: Theme.colors.primary,
    marginRight: Theme.spacing.sm,
  },
  actionButtonText: {
    fontSize: Theme.fontSize.base,
    color: Theme.colors.primary,
    fontWeight: '600',
  },
  primaryButton: {
    backgroundColor: Theme.colors.primary,
    borderColor: Theme.colors.primary,
  },
  primaryButtonText: {
    color: '#fff',
  },
});

export default RenewalDetailScreen;
