import React, { useEffect, useState } from 'react';
import {
  View,
  Text,
  StyleSheet,
  ScrollView,
  TouchableOpacity,
  ActivityIndicator,
  Alert,
} from 'react-native';
import { useRoute, useNavigation } from '@react-navigation/native';
import { Theme } from '@/config/theme';
import { LoadingSpinner, EmptyState } from '@/components/common';
import { CustomerCard } from '@/components/customer';
import { TimelineItem } from '@/components/followup';
import { customerApi } from '@/services/api/customer.api';
import { CUSTOMER_LEVELS, FOLLOWUP_TYPES } from '@/utils/constants';
import { formatDate, formatCurrency, formatPhoneNumber } from '@/utils/formatters';

export const CustomerDetailScreen: React.FC = () => {
  const route = useRoute();
  const navigation = useNavigation();
  const [loading, setLoading] = useState(true);
  const [customer, setCustomer] = useState<any>(null);
  const [followups, setFollowups] = useState<any[]>([]);

  const customerId = (route.params as any)?.customerId;

  useEffect(() => {
    loadCustomerDetail();
  }, [customerId]);

  const loadCustomerDetail = async () => {
    try {
      setLoading(true);
      const response = await customerApi.getDetail(customerId);
      setCustomer(response.data);
      setFollowups(response.data.followups || []);
    } catch (error: any) {
      Alert.alert('加载失败', error.message || '无法加载客户详情');
    } finally {
      setLoading(false);
    }
  };

  if (loading) {
    return <LoadingSpinner fullscreen text="加载中..." />;
  }

  if (!customer) {
    return <EmptyState icon="❌" title="客户不存在" description="该客户可能已被删除" />;
  }

  const levelConfig = CUSTOMER_LEVELS[customer.level] || CUSTOMER_LEVELS.D;

  return (
    <ScrollView style={styles.container}>
      <View style={styles.header}>
        <View style={styles.avatarContainer}>
          <Text style={styles.avatarText}>
            {customer.name?.charAt(0)?.toUpperCase() || '?'}
          </Text>
        </View>
        <Text style={styles.name}>{customer.name}</Text>
        <View style={[styles.levelBadge, { backgroundColor: levelConfig.bgColor }]}>
          <Text style={[styles.levelText, { color: levelConfig.color }]}>
            {levelConfig.label}
          </Text>
        </View>
        <Text style={styles.company}>{customer.company}</Text>
      </View>

      <View style={styles.section}>
        <Text style={styles.sectionTitle}>📋 基本信息</Text>
        <View style={styles.infoGrid}>
          <InfoRow label="手机" value={formatPhoneNumber(customer.phone)} copyable />
          <InfoRow label="邮箱" value={customer.email || '未填写'} />
          <InfoRow label="地址" value={customer.address || '未填写'} />
          <InfoRow label="负责人" value={customer.owner_name || '未分配'} />
          <InfoRow label="创建时间" value={formatDate(customer.created_at)} />
          <InfoRow label="更新时间" value={formatDate(customer.update_time)} />
        </View>
      </View>

      <View style={styles.section}>
        <View style={styles.sectionHeader}>
          <Text style={styles.sectionTitle}>
            💼 商机机会 ({customer.opportunities?.length || 0})
          </Text>
          <TouchableOpacity>
            <Text style={styles.viewAllText}>查看全部 →</Text>
          </TouchableOpacity>
        </View>
        {customer.opportunities?.slice(0, 3).map((opp: any) => (
          <View key={opp.id} style={styles.opportunityCard}>
            <Text style={styles.oppName}>{opp.name}</Text>
            <View style={styles.oppInfo}>
              <Text style={styles.oppAmount}>
                {formatCurrency(opp.amount || 0)}
              </Text>
              <Text style={styles.oppStage}>{opp.stage_name}</Text>
            </View>
          </View>
        ))}
      </View>

      <View style={styles.section}>
        <Text style={styles.sectionTitle}>
          📝 跟进记录 ({followups.length})
        </Text>
        {followups.length === 0 ? (
          <EmptyState icon="📭" title="暂无跟进记录" />
        ) : (
          followups.slice(0, 10).map((item, index) => (
            <TimelineItem
              key={item.id}
              title={item.title}
              description={item.content}
              time={formatDate(item.created_at, 'MM-DD HH:mm')}
              type={item.type || 'other'}
              isFirst={index === 0}
              isLast={index === followups.slice(0, 10).length - 1}
            />
          ))
        )}
      </View>

      <View style={styles.bottomActions}>
        <TouchableOpacity
          style={[styles.actionButton, styles.primaryAction]}
          onPress={() =>
            navigation.navigate('FollowUpForm' as never, {
              customerId,
            } as never)
          }
        >
          <Text style={styles.actionIcon}>📝</Text>
          <Text style={styles.actionText}>添加跟进</Text>
        </TouchableOpacity>

        <TouchableOpacity style={styles.actionButton}>
          <Text style={styles.actionIcon}>📞</Text>
          <Text style={styles.actionText}>打电话</Text>
        </TouchableOpacity>

        <TouchableOpacity
          style={styles.actionButton}
          onPress={() =>
            navigation.navigate('CustomerForm' as never, {
              customerId,
            } as never)
          }
        >
          <Text style={styles.actionIcon}>✏️</Text>
          <Text style={styles.actionText}>编辑</Text>
        </TouchableOpacity>
      </View>
    </ScrollView>
  );
};

const InfoRow: React.FC<{ label: string; value: string; copyable?: boolean }> = ({
  label,
  value,
  copyable,
}) => (
  <View style={styles.infoRow}>
    <Text style={styles.infoLabel}>{label}</Text>
    <View style={styles.infoValueContainer}>
      <Text style={styles.infoValue}>{value}</Text>
      {copyable && (
        <TouchableOpacity>
          <Text style={styles.copyText}>复制</Text>
        </TouchableOpacity>
      )}
    </View>
  </View>
);

const styles = StyleSheet.create({
  container: {
    flex: 1,
    backgroundColor: Theme.colors.background,
  },
  header: {
    backgroundColor: Theme.colors.surface,
    padding: Theme.spacing.lg,
    alignItems: 'center',
    borderBottomWidth: 1,
    borderBottomColor: Theme.colors.divider,
  },
  avatarContainer: {
    width: 64,
    height: 64,
    borderRadius: 32,
    backgroundColor: Theme.colors.primary,
    justifyContent: 'center',
    alignItems: 'center',
    marginBottom: Theme.spacing.md,
  },
  avatarText: {
    fontSize: Theme.fontSize.xxxl,
    fontWeight: 'bold',
    color: '#fff',
  },
  name: {
    fontSize: Theme.fontSize.xl,
    fontWeight: 'bold',
    color: Theme.colors.text,
    marginBottom: Theme.spacing.xs,
  },
  company: {
    fontSize: Theme.fontSize.base,
    color: Theme.colors.textSecondary,
    marginTop: Theme.spacing.sm,
  },
  levelBadge: {
    paddingHorizontal: Theme.spacing.md,
    paddingVertical: Theme.spacing.xs,
    borderRadius: Theme.borderRadius.sm,
    marginTop: Theme.spacing.sm,
  },
  levelText: {
    fontSize: Theme.fontSize.xs,
    fontWeight: '600',
  },
  section: {
    backgroundColor: Theme.colors.surface,
    marginTop: Theme.spacing.md,
    padding: Theme.spacing.lg,
  },
  sectionHeader: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'center',
    marginBottom: Theme.spacing.md,
  },
  sectionTitle: {
    fontSize: Theme.fontSize.lg,
    fontWeight: '600',
    color: Theme.colors.text,
    marginBottom: Theme.spacing.md,
  },
  viewAllText: {
    fontSize: Theme.fontSize.sm,
    color: Theme.colors.primary,
  },
  infoGrid: {
    gap: Theme.spacing.md,
  },
  infoRow: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    paddingVertical: Theme.spacing.sm,
    borderBottomWidth: 1,
    borderBottomColor: Theme.colors.divider,
  },
  infoLabel: {
    fontSize: Theme.fontSize.sm,
    color: Theme.colors.textTertiary,
    minWidth: 80,
  },
  infoValueContainer: {
    flexDirection: 'row',
    alignItems: 'center',
  },
  infoValue: {
    fontSize: Theme.fontSize.sm,
    color: Theme.colors.text,
    flex: 1,
  },
  copyText: {
    fontSize: Theme.fontSize.xs,
    color: Theme.colors.primary,
    marginLeft: Theme.spacing.sm,
  },
  opportunityCard: {
    backgroundColor: Theme.colors.background,
    borderRadius: Theme.borderRadius.md,
    padding: Theme.spacing.md,
    marginBottom: Theme.spacing.sm,
  },
  oppName: {
    fontSize: Theme.fontSize.base,
    fontWeight: '600',
    color: Theme.colors.text,
    marginBottom: Theme.spacing.xs,
  },
  oppInfo: {
    flexDirection: 'row',
    justifyContent: 'space-between',
  },
  oppAmount: {
    fontSize: Theme.fontSize.sm,
    color: Theme.colors.primary,
    fontWeight: '600',
  },
  oppStage: {
    fontSize: Theme.fontSize.sm,
    color: Theme.colors.textSecondary,
  },
  bottomActions: {
    flexDirection: 'row',
    justifyContent: 'space-around',
    padding: Theme.spacing.lg,
    backgroundColor: Theme.colors.surface,
    marginTop: Theme.spacing.md,
    borderTopWidth: 1,
    borderTopColor: Theme.colors.divider,
  },
  actionButton: {
    alignItems: 'center',
    padding: Theme.spacing.md,
  },
  primaryAction: {
    backgroundColor: Theme.colors.primary,
    borderRadius: Theme.borderRadius.md,
    paddingHorizontal: Theme.spacing.lg,
  },
  actionIcon: {
    fontSize: Theme.fontSize.xl,
    marginBottom: Theme.spacing.xs,
  },
  actionText: {
    fontSize: Theme.fontSize.xs,
    color: Theme.colors.text,
  },
});

export default CustomerDetailScreen;
