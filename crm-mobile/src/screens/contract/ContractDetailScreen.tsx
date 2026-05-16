import React, { useEffect, useState } from 'react';
import {
  View,
  Text,
  StyleSheet,
  ScrollView,
  TouchableOpacity,
  ActivityIndicator,
  Alert,
  Image,
} from 'react-native';
import { useRoute, useNavigation } from '@react-navigation/native';
import { Theme } from '@/config/theme';
import { LoadingSpinner, EmptyState } from '@/components/common';
import { useContractStore } from '@/store/useContractStore';
import { formatCurrency, formatDate, formatRelativeTime } from '@/utils/formatters';

const CONTRACT_STATUS = {
  pending_sign: { label: '待签署', color: Theme.colors.warning, bgColor: '#fff7e6' },
  executing: { label: '执行中', color: Theme.colors.primary, bgColor: '#ecf5ff' },
  completed: { label: '已完成', color: Theme.colors.success, bgColor: '#f0f9eb' },
  terminated: { label: '已终止', color: Theme.colors.danger, bgColor: '#fef0f0' },
  expiring: { label: '即将到期', color: '#e6a23c', bgColor: '#fdf6ec' },
};

const PAYMENT_STATUS = {
  unpaid: { label: '未支付', color: Theme.colors.danger },
  partial: { label: '部分支付', color: Theme.colors.warning },
  paid: { label: '已支付', color: Theme.colors.success },
  overdue: { label: '已逾期', color: Theme.colors.danger },
};

const MOCK_DETAIL = {
  id: 1,
  name: '年度技术服务合同',
  contract_no: 'HT-2024-001',
  customer_name: '北京科技有限公司',
  amount: 150000,
  status: 'pending_sign',
  sign_date: '2024-03-15',
  expire_date: '2025-03-14',
  owner_name: '张三',
  description: '本合同为年度技术服务合同，涵盖系统维护、技术支持、功能升级等服务内容。',
  signature_image: '',
  payment_plans: [
    { id: 1, period: 1, amount: 45000, pay_date: '2024-04-15', status: 'paid' },
    { id: 2, period: 2, amount: 45000, pay_date: '2024-07-15', status: 'unpaid' },
    { id: 3, period: 3, amount: 30000, pay_date: '2024-10-15', status: 'unpaid' },
    { id: 4, period: 4, amount: 30000, pay_date: '2025-01-15', status: 'unpaid' },
  ],
  opportunity: {
    id: 101,
    name: '年度技术服务商机',
    amount: 150000,
    stage_name: '赢单',
  },
};

export const ContractDetailScreen: React.FC = () => {
  const route = useRoute();
  const navigation = useNavigation();
  const [useMockData] = useState(true);
  const [contract, setContract] = useState<any>(null);

  const contractId = (route.params as any)?.contractId;
  const { currentContract, fetchContractDetail, loading } = useContractStore();

  useEffect(() => {
    if (useMockData) {
      setContract(MOCK_DETAIL);
    } else {
      fetchContractDetail(contractId);
    }
  }, [contractId]);

  useEffect(() => {
    if (!useMockData && currentContract) {
      setContract(currentContract);
    }
  }, [currentContract, useMockData]);

  const getStatusStyle = (status: string) => {
    return CONTRACT_STATUS[status] || { label: status, color: Theme.colors.textSecondary, bgColor: Theme.colors.background };
  };

  const getPaymentStatusStyle = (status: string) => {
    return PAYMENT_STATUS[status] || { label: status, color: Theme.colors.textSecondary };
  };

  if (loading) {
    return <LoadingSpinner fullscreen text="加载中..." />;
  }

  if (!contract) {
    return <EmptyState icon="❌" title="合同不存在" description="该合同可能已被删除" />;
  }

  const statusStyle = getStatusStyle(contract.status);

  return (
    <View style={styles.container}>
      <ScrollView style={styles.scrollView}>
        <View style={styles.header}>
          <Text style={styles.contractName}>{contract.name}</Text>
          <View style={[styles.statusBadge, { backgroundColor: statusStyle.bgColor }]}>
            <Text style={[styles.statusText, { color: statusStyle.color }]}>
              {statusStyle.label}
            </Text>
          </View>
        </View>

        <View style={styles.section}>
          <Text style={styles.sectionTitle}>📋 基本信息</Text>
          <InfoRow label="合同编号" value={contract.contract_no} />
          <InfoRow label="客户名称" value={contract.customer_name} />
          <InfoRow label="合同金额" value={formatCurrency(contract.amount)} valueStyle={styles.amountValue} />
          <InfoRow label="负责人" value={contract.owner_name} />
          <InfoRow label="签署日期" value={formatDate(contract.sign_date)} />
          <InfoRow label="有效期至" value={formatDate(contract.expire_date)} />
          {contract.description && <InfoRow label="合同描述" value={contract.description} />}
        </View>

        <View style={styles.section}>
          <View style={styles.sectionHeader}>
            <Text style={styles.sectionTitle}>
              💰 付款计划 ({contract.payment_plans?.length || 0})
            </Text>
          </View>

          {contract.payment_plans?.map((plan: any) => {
            const paymentStatus = getPaymentStatusStyle(plan.status);
            return (
              <View key={plan.id} style={styles.paymentCard}>
                <View style={styles.paymentHeader}>
                  <Text style={styles.paymentPeriod}>第 {plan.period} 期</Text>
                  <View style={[styles.paymentStatusBadge, { backgroundColor: paymentStatus.color + '15' }]}>
                    <Text style={[styles.paymentStatusText, { color: paymentStatus.color }]}>
                      {paymentStatus.label}
                    </Text>
                  </View>
                </View>
                <View style={styles.paymentInfo}>
                  <Text style={styles.paymentAmount}>
                    {formatCurrency(plan.amount)}
                  </Text>
                  <Text style={styles.paymentDate}>
                    付款日期: {formatDate(plan.pay_date)}
                  </Text>
                </View>
              </View>
            );
          })}
        </View>

        {contract.signature_image ? (
          <View style={styles.section}>
            <Text style={styles.sectionTitle}>✍️ 电子签名</Text>
            <View style={styles.signatureContainer}>
              <Image
                source={{ uri: contract.signature_image }}
                style={styles.signatureImage}
                resizeMode="contain"
              />
            </View>
          </View>
        ) : contract.status === 'pending_sign' ? (
          <View style={styles.section}>
            <Text style={styles.sectionTitle}>✍️ 电子签名</Text>
            <TouchableOpacity
              style={styles.signButton}
              onPress={() =>
                navigation.navigate('ContractSign' as never, { contractId: contract.id } as never)
              }
            >
              <Text style={styles.signButtonIcon}>✍️</Text>
              <Text style={styles.signButtonText}>签署合同</Text>
            </TouchableOpacity>
          </View>
        ) : null}

        {contract.opportunity && (
          <View style={styles.section}>
            <Text style={styles.sectionTitle}>🔗 关联商机</Text>
            <TouchableOpacity style={styles.opportunityCard}>
              <Text style={styles.oppName}>{contract.opportunity.name}</Text>
              <View style={styles.oppInfo}>
                <Text style={styles.oppAmount}>
                  {formatCurrency(contract.opportunity.amount)}
                </Text>
                <Text style={styles.oppStage}>{contract.opportunity.stage_name}</Text>
              </View>
            </TouchableOpacity>
          </View>
        )}

        <View style={styles.bottomPadding} />
      </ScrollView>

      {contract.status === 'pending_sign' && (
        <View style={styles.bottomBar}>
          <TouchableOpacity
            style={[styles.bottomButton, styles.secondaryButton]}
            onPress={() => Alert.alert('提示', '下载PDF功能开发中')}
          >
            <Text style={styles.secondaryButtonText}>下载PDF</Text>
          </TouchableOpacity>
          <TouchableOpacity
            style={[styles.bottomButton, styles.primaryButton]}
            onPress={() =>
              navigation.navigate('ContractSign' as never, { contractId: contract.id } as never)
            }
          >
            <Text style={styles.primaryButtonText}>签署合同</Text>
          </TouchableOpacity>
        </View>
      )}
      {contract.status === 'completed' && (
        <View style={styles.bottomBar}>
          <TouchableOpacity
            style={[styles.bottomButton, styles.secondaryButton]}
            onPress={() => Alert.alert('提示', '下载PDF功能开发中')}
          >
            <Text style={styles.secondaryButtonText}>下载PDF</Text>
          </TouchableOpacity>
          <TouchableOpacity
            style={[styles.bottomButton, styles.primaryButton]}
            onPress={() =>
              navigation.navigate('RenewalForm' as never, {
                mode: 'create',
                contractId: contract.id,
                contractName: contract.name,
                customerId: contract.customer_name,
                amount: contract.amount,
                expireDate: contract.expire_date,
              } as never)
            }
          >
            <Text style={styles.primaryButtonText}>创建续费</Text>
          </TouchableOpacity>
        </View>
      )}
    </View>
  );
};

const InfoRow: React.FC<{
  label: string;
  value: string;
  valueStyle?: object;
}> = ({ label, value, valueStyle }) => (
  <View style={styles.infoRow}>
    <Text style={styles.infoLabel}>{label}</Text>
    <Text style={[styles.infoValue, valueStyle]}>{value}</Text>
  </View>
);

const styles = StyleSheet.create({
  container: {
    flex: 1,
    backgroundColor: Theme.colors.background,
  },
  scrollView: {
    flex: 1,
  },
  header: {
    backgroundColor: Theme.colors.surface,
    padding: Theme.spacing.lg,
    borderBottomWidth: 1,
    borderBottomColor: Theme.colors.divider,
  },
  contractName: {
    fontSize: Theme.fontSize.xl,
    fontWeight: 'bold',
    color: Theme.colors.text,
    marginBottom: Theme.spacing.sm,
  },
  statusBadge: {
    alignSelf: 'flex-start',
    paddingHorizontal: Theme.spacing.md,
    paddingVertical: Theme.spacing.xs,
    borderRadius: Theme.borderRadius.sm,
  },
  statusText: {
    fontSize: Theme.fontSize.sm,
    fontWeight: '600',
  },
  section: {
    backgroundColor: Theme.colors.surface,
    marginTop: Theme.spacing.md,
    padding: Theme.spacing.md,
  },
  sectionHeader: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'center',
    marginBottom: Theme.spacing.sm,
  },
  sectionTitle: {
    fontSize: Theme.fontSize.lg,
    fontWeight: '600',
    color: Theme.colors.text,
    marginBottom: Theme.spacing.md,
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
  infoValue: {
    fontSize: Theme.fontSize.sm,
    color: Theme.colors.text,
    flex: 1,
    textAlign: 'right',
  },
  amountValue: {
    color: Theme.colors.primary,
    fontWeight: '600',
    fontSize: Theme.fontSize.base,
  },
  paymentCard: {
    backgroundColor: Theme.colors.background,
    borderRadius: Theme.borderRadius.md,
    padding: Theme.spacing.md,
    marginBottom: Theme.spacing.sm,
  },
  paymentHeader: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'center',
    marginBottom: Theme.spacing.sm,
  },
  paymentPeriod: {
    fontSize: Theme.fontSize.base,
    fontWeight: '600',
    color: Theme.colors.text,
  },
  paymentStatusBadge: {
    paddingHorizontal: Theme.spacing.sm,
    paddingVertical: 2,
    borderRadius: Theme.borderRadius.sm,
  },
  paymentStatusText: {
    fontSize: Theme.fontSize.xs,
    fontWeight: '500',
  },
  paymentInfo: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'center',
  },
  paymentAmount: {
    fontSize: Theme.fontSize.base,
    fontWeight: '600',
    color: Theme.colors.primary,
  },
  paymentDate: {
    fontSize: Theme.fontSize.sm,
    color: Theme.colors.textSecondary,
  },
  signatureContainer: {
    backgroundColor: Theme.colors.background,
    borderRadius: Theme.borderRadius.md,
    padding: Theme.spacing.md,
    alignItems: 'center',
  },
  signatureImage: {
    width: '100%',
    height: 150,
    borderRadius: Theme.borderRadius.sm,
  },
  signButton: {
    flexDirection: 'row',
    alignItems: 'center',
    justifyContent: 'center',
    backgroundColor: Theme.colors.primary,
    borderRadius: Theme.borderRadius.md,
    padding: Theme.spacing.md,
  },
  signButtonIcon: {
    fontSize: Theme.fontSize.xl,
    marginRight: Theme.spacing.sm,
  },
  signButtonText: {
    color: '#fff',
    fontSize: Theme.fontSize.base,
    fontWeight: '600',
  },
  opportunityCard: {
    backgroundColor: Theme.colors.background,
    borderRadius: Theme.borderRadius.md,
    padding: Theme.spacing.md,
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
  bottomPadding: {
    height: 80,
  },
  bottomBar: {
    flexDirection: 'row',
    padding: Theme.spacing.md,
    backgroundColor: Theme.colors.surface,
    borderTopWidth: 1,
    borderTopColor: Theme.colors.divider,
    gap: Theme.spacing.md,
  },
  bottomButton: {
    flex: 1,
    paddingVertical: Theme.spacing.md,
    borderRadius: Theme.borderRadius.md,
    alignItems: 'center',
  },
  primaryButton: {
    backgroundColor: Theme.colors.primary,
  },
  primaryButtonText: {
    color: '#fff',
    fontSize: Theme.fontSize.base,
    fontWeight: '600',
  },
  secondaryButton: {
    backgroundColor: Theme.colors.background,
    borderWidth: 1,
    borderColor: Theme.colors.border,
  },
  secondaryButtonText: {
    color: Theme.colors.text,
    fontSize: Theme.fontSize.base,
    fontWeight: '600',
  },
});

export default ContractDetailScreen;
