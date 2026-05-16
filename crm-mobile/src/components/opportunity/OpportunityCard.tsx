import React from 'react';
import { View, Text, StyleSheet, TouchableOpacity } from 'react-native';
import { Theme } from '@/config/theme';
import { OpportunityListItem } from '@/types';
import { OPPORTUNITY_STAGES } from '@/utils/constants';
import { formatCurrency, formatRelativeTime } from '@/utils/formatters';

interface OpportunityCardProps {
  opportunity: OpportunityListItem;
  onPress: () => void;
}

export const OpportunityCard: React.FC<OpportunityCardProps> = ({
  opportunity,
  onPress,
}) => {
  const stageConfig = OPPORTUNITY_STAGES[opportunity.stage as keyof typeof OPPORTUNITY_STAGES]
    || OPPORTUNITY_STAGES.initial;

  return (
    <TouchableOpacity style={styles.container} onPress={onPress} activeOpacity={0.7}>
      <View style={styles.header}>
        <View style={styles.nameContainer}>
          <Text style={styles.name} numberOfLines={1}>
            {opportunity.name}
          </Text>
          <Text style={styles.customer} numberOfLines={1}>
            {opportunity.customer_name}
          </Text>
        </View>
        <View style={[styles.stageBadge, { backgroundColor: stageConfig.color + '20' }]}>
          <Text style={[styles.stageText, { color: stageConfig.color }]}>
            {opportunity.stage_name}
          </Text>
        </View>
      </View>

      <View style={styles.content}>
        <View style={styles.detailRow}>
          <View style={styles.detailItem}>
            <Text style={styles.detailLabel}>预计金额</Text>
            <Text style={styles.amountText}>
              {formatCurrency(opportunity.amount || 0)}
            </Text>
          </View>
          <View style={styles.detailItem}>
            <Text style={styles.detailLabel}>预计成交时间</Text>
            <Text style={styles.dateText} numberOfLines={1}>
              {opportunity.expected_close_date || '未设置'}
            </Text>
          </View>
        </View>
      </View>

      <View style={styles.footer}>
        <View style={[styles.ownerBadge]}>
          <Text style={styles.ownerText}>{opportunity.owner_name}</Text>
        </View>
        <Text style={styles.time}>
          {formatRelativeTime(opportunity.expected_close_date || '')}
        </Text>
      </View>
    </TouchableOpacity>
  );
};

const styles = StyleSheet.create({
  container: {
    backgroundColor: Theme.colors.surface,
    borderRadius: Theme.borderRadius.lg,
    padding: Theme.spacing.md,
    marginBottom: Theme.spacing.md,
    ...Theme.shadows.sm,
  },
  header: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'flex-start',
    marginBottom: Theme.spacing.md,
  },
  nameContainer: {
    flex: 1,
    marginRight: Theme.spacing.sm,
  },
  name: {
    fontSize: Theme.fontSize.base,
    fontWeight: '600',
    color: Theme.colors.text,
    marginBottom: Theme.spacing.xs,
  },
  customer: {
    fontSize: Theme.fontSize.sm,
    color: Theme.colors.textSecondary,
  },
  stageBadge: {
    paddingHorizontal: Theme.spacing.sm,
    paddingVertical: Theme.spacing.xs,
    borderRadius: Theme.borderRadius.sm,
    flexShrink: 0,
  },
  stageText: {
    fontSize: Theme.fontSize.xs,
    fontWeight: '600',
  },
  content: {
    borderTopWidth: 1,
    borderTopColor: Theme.colors.divider,
    paddingTop: Theme.spacing.md,
  },
  detailRow: {
    flexDirection: 'row',
    justifyContent: 'space-between',
  },
  detailItem: {
    flex: 1,
  },
  detailLabel: {
    fontSize: Theme.fontSize.xs,
    color: Theme.colors.textTertiary,
    marginBottom: Theme.spacing.xs,
  },
  amountText: {
    fontSize: Theme.fontSize.lg,
    fontWeight: '600',
    color: Theme.colors.primary,
  },
  dateText: {
    fontSize: Theme.fontSize.sm,
    color: Theme.colors.text,
  },
  footer: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'center',
    marginTop: Theme.spacing.sm,
  },
  ownerBadge: {
    backgroundColor: Theme.colors.background,
    paddingHorizontal: Theme.spacing.sm,
    paddingVertical: Theme.spacing.xs,
    borderRadius: Theme.borderRadius.sm,
  },
  ownerText: {
    fontSize: Theme.fontSize.xs,
    color: Theme.colors.textSecondary,
  },
  time: {
    fontSize: Theme.fontSize.xs,
    color: Theme.colors.textTertiary,
  },
});

export default OpportunityCard;
