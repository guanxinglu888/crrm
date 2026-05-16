import React, { useEffect, useState } from 'react';
import {
  View,
  Text,
  StyleSheet,
  ScrollView,
  TouchableOpacity,
  ActivityIndicator,
  Alert,
  Modal,
  KeyboardAvoidingView,
  Platform,
} from 'react-native';
import { useRoute, useNavigation } from '@react-navigation/native';
import { Theme } from '@/config/theme';
import { LoadingSpinner, EmptyState, Input } from '@/components/common';
import { StageProgress } from '@/components/opportunity';
import { opportunityApi } from '@/services/api/opportunity.api';
import { OPPORTUNITY_STAGES } from '@/utils/constants';
import { formatDate, formatCurrency } from '@/utils/formatters';
import { useOpportunityStore } from '@/store/useOpportunityStore';

export const OpportunityDetailScreen: React.FC = () => {
  const route = useRoute();
  const navigation = useNavigation();
  const [loading, setLoading] = useState(true);
  const [opportunity, setOpportunity] = useState<any>(null);
  const [showStageModal, setShowStageModal] = useState(false);
  const [stageNote, setStageNote] = useState('');
  const [advancingStage, setAdvancingStage] = useState(false);

  const opportunityId = (route.params as any)?.opportunityId;
  const { advanceStage } = useOpportunityStore();

  useEffect(() => {
    loadDetail();
  }, [opportunityId]);

  const loadDetail = async () => {
    try {
      setLoading(true);
      const response = await opportunityApi.getDetail(opportunityId);
      setOpportunity(response.data);
    } catch (error: any) {
      Alert.alert('加载失败', error.message || '无法加载商机详情');
    } finally {
      setLoading(false);
    }
  };

  const handleAdvanceStage = async () => {
    if (!opportunity) return;

    const stages = Object.keys(OPPORTUNITY_STAGES).filter(
      (key) => key !== 'closed_lost' && key !== opportunity.stage
    );
    const currentIndex = Object.keys(OPPORTUNITY_STAGES).indexOf(opportunity.stage);
    const nextStage = stages[currentIndex];

    if (!nextStage) {
      Alert.alert('提示', '已是最终阶段');
      return;
    }

    setShowStageModal(true);
  };

  const confirmAdvanceStage = async () => {
    if (!opportunity) return;

    const stages = Object.keys(OPPORTUNITY_STAGES).filter(
      (key) => key !== 'closed_lost' && key !== opportunity.stage
    );
    const currentIndex = Object.keys(OPPORTUNITY_STAGES).indexOf(opportunity.stage);
    const nextStage = stages[currentIndex];

    try {
      setAdvancingStage(true);
      await advanceStage(opportunity.id, nextStage, stageNote);
      setShowStageModal(false);
      setStageNote('');
      loadDetail();
      Alert.alert('成功', '阶段推进成功');
    } catch (error: any) {
      Alert.alert('推进失败', error.message || '无法推进阶段');
    } finally {
      setAdvancingStage(false);
    }
  };

  if (loading) {
    return <LoadingSpinner fullscreen text="加载中..." />;
  }

  if (!opportunity) {
    return <EmptyState icon="" title="商机不存在" description="该商机可能已被删除" />;
  }

  const stageConfig = OPPORTUNITY_STAGES[opportunity.stage as keyof typeof OPPORTUNITY_STAGES]
    || OPPORTUNITY_STAGES.initial;

  const nextStageKey = Object.keys(OPPORTUNITY_STAGES)[
    Object.keys(OPPORTUNITY_STAGES).indexOf(opportunity.stage) + 1
  ];
  const nextStageLabel = nextStageKey
    ? OPPORTUNITY_STAGES[nextStageKey as keyof typeof OPPORTUNITY_STAGES]?.label
    : null;

  return (
    <View style={styles.container}>
      <ScrollView style={styles.scrollView}>
        <View style={styles.header}>
          <Text style={styles.name}>{opportunity.name}</Text>
          <View style={[styles.stageBadge, { backgroundColor: stageConfig.color + '20' }]}>
            <Text style={[styles.stageText, { color: stageConfig.color }]}>
              {opportunity.stage_name}
            </Text>
          </View>
          <View style={styles.amountRow}>
            <Text style={styles.amountLabel}>预计金额</Text>
            <Text style={styles.amountValue}>
              {formatCurrency(opportunity.amount || 0)}
            </Text>
          </View>
          <View style={styles.winRateRow}>
            <Text style={styles.winRateLabel}>赢率</Text>
            <Text style={styles.winRateValue}>{opportunity.win_rate || 0}%</Text>
          </View>
        </View>

        <View style={styles.section}>
          <Text style={styles.sectionTitle}>阶段进度</Text>
          <StageProgress currentStage={opportunity.stage} showLabel />
        </View>

        <View style={styles.section}>
          <Text style={styles.sectionTitle}>基本信息</Text>
          <View style={styles.infoGrid}>
            <InfoRow label="客户" value={opportunity.customer_name} />
            <InfoRow label="来源" value={opportunity.source || '未填写'} />
            <InfoRow label="负责人" value={opportunity.owner_name || '未分配'} />
            <InfoRow label="预计成交时间" value={opportunity.expected_close_date || '未设置'} />
            <InfoRow label="创建时间" value={formatDate(opportunity.created_at)} />
            <InfoRow label="更新时间" value={formatDate(opportunity.updated_at)} />
          </View>
        </View>

        {opportunity.description && (
          <View style={styles.section}>
            <Text style={styles.sectionTitle}>商机描述</Text>
            <Text style={styles.descriptionText}>{opportunity.description}</Text>
          </View>
        )}

        <View style={styles.section}>
          <View style={styles.sectionHeader}>
            <Text style={styles.sectionTitle}>
              关联客户
            </Text>
          </View>
          <TouchableOpacity
            style={styles.customerCard}
            onPress={() =>
              navigation.navigate('CustomerDetail' as never, {
                customerId: opportunity.customer_id,
              } as never)
            }
          >
            <Text style={styles.customerIcon}>🏢</Text>
            <Text style={styles.customerName}>{opportunity.customer_name}</Text>
            <Text style={styles.customerArrow}>→</Text>
          </TouchableOpacity>
        </View>
      </ScrollView>

      <View style={styles.bottomBar}>
        <TouchableOpacity
          style={[styles.bottomButton, styles.primaryButton]}
          onPress={handleAdvanceStage}
        >
          <Text style={styles.primaryButtonText}>
            推进阶段
          </Text>
        </TouchableOpacity>
        <TouchableOpacity
          style={styles.bottomButton}
          onPress={() =>
            navigation.navigate('OpportunityForm' as never, {
              opportunityId,
            } as never)
          }
        >
          <Text style={styles.bottomButtonText}>编辑</Text>
        </TouchableOpacity>
      </View>

      <Modal
        visible={showStageModal}
        transparent
        animationType="fade"
        onRequestClose={() => setShowStageModal(false)}
      >
        <KeyboardAvoidingView
          style={styles.modalOverlay}
          behavior={Platform.OS === 'ios' ? 'padding' : undefined}
        >
          <View style={styles.modalContent}>
            <Text style={styles.modalTitle}>推进阶段</Text>
            <Text style={styles.modalSubtitle}>
              当前阶段: {opportunity.stage_name}
            </Text>
            {nextStageLabel && (
              <Text style={styles.modalNextStage}>
                下一阶段: {nextStageLabel}
              </Text>
            )}
            <Input
              label="备注"
              value={stageNote}
              onChangeText={setStageNote}
              placeholder="请输入推进备注"
              multiline
              numberOfLines={3}
            />
            <View style={styles.modalButtons}>
              <TouchableOpacity
                style={[styles.modalButton, styles.cancelButton]}
                onPress={() => setShowStageModal(false)}
              >
                <Text style={styles.cancelButtonText}>取消</Text>
              </TouchableOpacity>
              <TouchableOpacity
                style={[styles.modalButton, styles.confirmButton]}
                onPress={confirmAdvanceStage}
                disabled={advancingStage}
              >
                {advancingStage ? (
                  <ActivityIndicator size="small" color="#fff" />
                ) : (
                  <Text style={styles.confirmButtonText}>确认推进</Text>
                )}
              </TouchableOpacity>
            </View>
          </View>
        </KeyboardAvoidingView>
      </Modal>
    </View>
  );
};

const InfoRow: React.FC<{ label: string; value: string }> = ({
  label,
  value,
}) => (
  <View style={styles.infoRow}>
    <Text style={styles.infoLabel}>{label}</Text>
    <Text style={styles.infoValue} numberOfLines={1}>
      {value}
    </Text>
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
  name: {
    fontSize: Theme.fontSize.xl,
    fontWeight: 'bold',
    color: Theme.colors.text,
    marginBottom: Theme.spacing.sm,
  },
  stageBadge: {
    alignSelf: 'flex-start',
    paddingHorizontal: Theme.spacing.md,
    paddingVertical: Theme.spacing.xs,
    borderRadius: Theme.borderRadius.sm,
    marginBottom: Theme.spacing.md,
  },
  stageText: {
    fontSize: Theme.fontSize.sm,
    fontWeight: '600',
  },
  amountRow: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'center',
    marginBottom: Theme.spacing.xs,
  },
  amountLabel: {
    fontSize: Theme.fontSize.sm,
    color: Theme.colors.textSecondary,
  },
  amountValue: {
    fontSize: Theme.fontSize.xl,
    fontWeight: 'bold',
    color: Theme.colors.primary,
  },
  winRateRow: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'center',
  },
  winRateLabel: {
    fontSize: Theme.fontSize.sm,
    color: Theme.colors.textSecondary,
  },
  winRateValue: {
    fontSize: Theme.fontSize.base,
    fontWeight: '600',
    color: Theme.colors.success,
  },
  section: {
    backgroundColor: Theme.colors.surface,
    marginTop: Theme.spacing.md,
    padding: Theme.spacing.lg,
  },
  sectionTitle: {
    fontSize: Theme.fontSize.lg,
    fontWeight: '600',
    color: Theme.colors.text,
    marginBottom: Theme.spacing.md,
  },
  sectionHeader: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'center',
    marginBottom: Theme.spacing.md,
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
    minWidth: 100,
  },
  infoValue: {
    fontSize: Theme.fontSize.sm,
    color: Theme.colors.text,
    flex: 1,
    textAlign: 'right',
  },
  descriptionText: {
    fontSize: Theme.fontSize.sm,
    color: Theme.colors.textSecondary,
    lineHeight: 22,
  },
  customerCard: {
    flexDirection: 'row',
    alignItems: 'center',
    backgroundColor: Theme.colors.background,
    borderRadius: Theme.borderRadius.md,
    padding: Theme.spacing.md,
  },
  customerIcon: {
    fontSize: Theme.fontSize.lg,
    marginRight: Theme.spacing.md,
  },
  customerName: {
    flex: 1,
    fontSize: Theme.fontSize.base,
    color: Theme.colors.text,
  },
  customerArrow: {
    fontSize: Theme.fontSize.lg,
    color: Theme.colors.textTertiary,
  },
  bottomBar: {
    flexDirection: 'row',
    justifyContent: 'space-around',
    padding: Theme.spacing.md,
    backgroundColor: Theme.colors.surface,
    borderTopWidth: 1,
    borderTopColor: Theme.colors.divider,
  },
  bottomButton: {
    flex: 1,
    paddingVertical: Theme.spacing.md,
    borderRadius: Theme.borderRadius.md,
    alignItems: 'center',
    marginHorizontal: Theme.spacing.sm,
  },
  primaryButton: {
    backgroundColor: Theme.colors.primary,
  },
  primaryButtonText: {
    color: '#fff',
    fontSize: Theme.fontSize.base,
    fontWeight: '600',
  },
  bottomButtonText: {
    fontSize: Theme.fontSize.base,
    color: Theme.colors.textSecondary,
  },
  modalOverlay: {
    flex: 1,
    backgroundColor: 'rgba(0, 0, 0, 0.5)',
    justifyContent: 'center',
    padding: Theme.spacing.lg,
  },
  modalContent: {
    backgroundColor: Theme.colors.surface,
    borderRadius: Theme.borderRadius.lg,
    padding: Theme.spacing.lg,
  },
  modalTitle: {
    fontSize: Theme.fontSize.xl,
    fontWeight: 'bold',
    color: Theme.colors.text,
    marginBottom: Theme.spacing.sm,
  },
  modalSubtitle: {
    fontSize: Theme.fontSize.base,
    color: Theme.colors.textSecondary,
    marginBottom: Theme.spacing.xs,
  },
  modalNextStage: {
    fontSize: Theme.fontSize.base,
    color: Theme.colors.primary,
    fontWeight: '600',
    marginBottom: Theme.spacing.md,
  },
  modalButtons: {
    flexDirection: 'row',
    gap: Theme.spacing.md,
    marginTop: Theme.spacing.md,
  },
  modalButton: {
    flex: 1,
    paddingVertical: Theme.spacing.md,
    borderRadius: Theme.borderRadius.md,
    alignItems: 'center',
  },
  cancelButton: {
    backgroundColor: Theme.colors.background,
  },
  cancelButtonText: {
    color: Theme.colors.textSecondary,
    fontSize: Theme.fontSize.base,
  },
  confirmButton: {
    backgroundColor: Theme.colors.primary,
  },
  confirmButtonText: {
    color: '#fff',
    fontSize: Theme.fontSize.base,
    fontWeight: '600',
  },
});

export default OpportunityDetailScreen;
