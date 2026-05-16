import React, { useEffect, useState, useCallback } from 'react';
import {
  View,
  Text,
  StyleSheet,
  ScrollView,
  TouchableOpacity,
  ActivityIndicator,
  Alert,
} from 'react-native';
import { useNavigation } from '@react-navigation/native';
import { Theme } from '@/config/theme';
import { LoadingSpinner, EmptyState } from '@/components/common';
import { useOpportunityStore } from '@/store/useOpportunityStore';
import { OPPORTUNITY_STAGES } from '@/utils/constants';
import { formatCurrency } from '@/utils/formatters';
import { OpportunityFunnelStage } from '@/types';

const TIME_RANGES = [
  { key: 'week', label: '本周' },
  { key: 'month', label: '本月' },
  { key: 'quarter', label: '本季' },
  { key: 'year', label: '全年' },
];

export const OpportunityFunnelScreen: React.FC = () => {
  const navigation = useNavigation();
  const [activeRange, setActiveRange] = useState('month');
  const [loading, setLoading] = useState(false);
  const { funnelData, funnelLoading, fetchFunnelData } = useOpportunityStore();

  useEffect(() => {
    fetchFunnelData(activeRange);
  }, [activeRange]);

  const handleTimeRangeChange = useCallback((range: string) => {
    setActiveRange(range);
  }, []);

  const handleStagePress = useCallback(
    (stageKey: string) => {
      navigation.navigate('OpportunityList' as never, {
        stageFilter: stageKey,
      } as never);
    },
    [navigation]
  );

  if (funnelLoading && !funnelData) {
    return <LoadingSpinner fullscreen text="加载漏斗数据..." />;
  }

  if (!funnelData || funnelData.stages.length === 0) {
    return <EmptyState icon="" title="暂无漏斗数据" description="该时间段内没有商机数据" />;
  }

  const maxCount = Math.max(...funnelData.stages.map((s) => s.count), 1);

  return (
    <View style={styles.container}>
      <View style={styles.header}>
        <Text style={styles.headerTitle}>销售漏斗</Text>
        <View style={styles.timeRangeBar}>
          {TIME_RANGES.map((range) => (
            <TouchableOpacity
              key={range.key}
              style={[
                styles.timeRangeChip,
                activeRange === range.key && styles.timeRangeChipActive,
              ]}
              onPress={() => handleTimeRangeChange(range.key)}
            >
              <Text
                style={[
                  styles.timeRangeText,
                  activeRange === range.key && styles.timeRangeTextActive,
                ]}
              >
                {range.label}
              </Text>
            </TouchableOpacity>
          ))}
        </View>
      </View>

      <ScrollView style={styles.scrollView}>
        <View style={styles.summarySection}>
          <View style={styles.summaryCard}>
            <Text style={styles.summaryLabel}>总商机数</Text>
            <Text style={styles.summaryValue}>{funnelData.total_count}</Text>
          </View>
          <View style={styles.summaryCard}>
            <Text style={styles.summaryLabel}>总金额</Text>
            <Text style={[styles.summaryValue, styles.summaryAmount]}>
              {formatCurrency(funnelData.total_amount)}
            </Text>
          </View>
          <View style={styles.summaryCard}>
            <Text style={styles.summaryLabel}>总体转化率</Text>
            <Text style={[styles.summaryValue, styles.summaryRate]}>
              {funnelData.overall_conversion_rate?.toFixed(1) || 0}%
            </Text>
          </View>
        </View>

        <View style={styles.funnelSection}>
          <Text style={styles.sectionTitle}>漏斗详情</Text>

          {funnelData.stages.map((stage, index) => {
            const barWidth = (stage.count / maxCount) * 100;
            const stageConfig =
              OPPORTUNITY_STAGES[stage.stage as keyof typeof OPPORTUNITY_STAGES] ||
              OPPORTUNITY_STAGES.initial;

            return (
              <TouchableOpacity
                key={stage.stage}
                style={styles.funnelItem}
                onPress={() => handleStagePress(stage.stage)}
                activeOpacity={0.7}
              >
                <View style={styles.funnelHeader}>
                  <View style={styles.funnelStageInfo}>
                    <View
                      style={[
                        styles.funnelDot,
                        { backgroundColor: stageConfig.color },
                      ]}
                    />
                    <Text style={styles.funnelStageName}>{stage.stage_name}</Text>
                  </View>
                  <Text style={styles.funnelConversionRate}>
                    {stage.conversion_rate?.toFixed(1) || 0}%
                  </Text>
                </View>

                <View style={styles.funnelBarContainer}>
                  <View
                    style={[
                      styles.funnelBar,
                      {
                        width: barWidth + '%',
                        backgroundColor: stageConfig.color + '30',
                        borderColor: stageConfig.color,
                      },
                    ]}
                  />
                </View>

                <View style={styles.funnelStats}>
                  <Text style={styles.funnelCount}>
                    {stage.count} 个商机
                  </Text>
                  <Text style={styles.funnelAmount}>
                    {formatCurrency(stage.total_amount)}
                  </Text>
                </View>
              </TouchableOpacity>
            );
          })}
        </View>
      </ScrollView>
    </View>
  );
};

const styles = StyleSheet.create({
  container: {
    flex: 1,
    backgroundColor: Theme.colors.background,
  },
  header: {
    backgroundColor: Theme.colors.surface,
    padding: Theme.spacing.md,
    borderBottomWidth: 1,
    borderBottomColor: Theme.colors.divider,
  },
  headerTitle: {
    fontSize: Theme.fontSize.xl,
    fontWeight: 'bold',
    color: Theme.colors.text,
    marginBottom: Theme.spacing.md,
  },
  timeRangeBar: {
    flexDirection: 'row',
    gap: Theme.spacing.sm,
  },
  timeRangeChip: {
    paddingHorizontal: Theme.spacing.md,
    paddingVertical: Theme.spacing.xs,
    borderRadius: Theme.borderRadius.full,
    backgroundColor: Theme.colors.background,
    borderWidth: 1,
    borderColor: Theme.colors.border,
  },
  timeRangeChipActive: {
    backgroundColor: Theme.colors.primary,
    borderColor: Theme.colors.primary,
  },
  timeRangeText: {
    fontSize: Theme.fontSize.xs,
    color: Theme.colors.textSecondary,
  },
  timeRangeTextActive: {
    color: '#fff',
    fontWeight: '600',
  },
  scrollView: {
    flex: 1,
  },
  summarySection: {
    flexDirection: 'row',
    padding: Theme.spacing.md,
    gap: Theme.spacing.md,
  },
  summaryCard: {
    flex: 1,
    backgroundColor: Theme.colors.surface,
    borderRadius: Theme.borderRadius.md,
    padding: Theme.spacing.md,
    alignItems: 'center',
    ...Theme.shadows.sm,
  },
  summaryLabel: {
    fontSize: Theme.fontSize.xs,
    color: Theme.colors.textTertiary,
    marginBottom: Theme.spacing.xs,
  },
  summaryValue: {
    fontSize: Theme.fontSize.lg,
    fontWeight: 'bold',
    color: Theme.colors.text,
  },
  summaryAmount: {
    color: Theme.colors.primary,
  },
  summaryRate: {
    color: Theme.colors.success,
  },
  funnelSection: {
    backgroundColor: Theme.colors.surface,
    marginTop: Theme.spacing.md,
    padding: Theme.spacing.lg,
  },
  sectionTitle: {
    fontSize: Theme.fontSize.lg,
    fontWeight: '600',
    color: Theme.colors.text,
    marginBottom: Theme.spacing.lg,
  },
  funnelItem: {
    marginBottom: Theme.spacing.lg,
  },
  funnelHeader: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'center',
    marginBottom: Theme.spacing.sm,
  },
  funnelStageInfo: {
    flexDirection: 'row',
    alignItems: 'center',
  },
  funnelDot: {
    width: 10,
    height: 10,
    borderRadius: 5,
    marginRight: Theme.spacing.sm,
  },
  funnelStageName: {
    fontSize: Theme.fontSize.base,
    fontWeight: '600',
    color: Theme.colors.text,
  },
  funnelConversionRate: {
    fontSize: Theme.fontSize.sm,
    color: Theme.colors.textSecondary,
  },
  funnelBarContainer: {
    height: 8,
    backgroundColor: Theme.colors.background,
    borderRadius: 4,
    marginBottom: Theme.spacing.sm,
  },
  funnelBar: {
    height: 8,
    borderRadius: 4,
    borderWidth: 1,
  },
  funnelStats: {
    flexDirection: 'row',
    justifyContent: 'space-between',
  },
  funnelCount: {
    fontSize: Theme.fontSize.sm,
    color: Theme.colors.textSecondary,
  },
  funnelAmount: {
    fontSize: Theme.fontSize.sm,
    color: Theme.colors.primary,
    fontWeight: '600',
  },
});

export default OpportunityFunnelScreen;
