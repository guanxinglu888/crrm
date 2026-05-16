import React from 'react';
import { View, Text, StyleSheet, TouchableOpacity } from 'react-native';
import { Theme } from '@/config/theme';
import { CustomerListItem } from '@/types';
import { CUSTOMER_LEVELS, CUSTOMER_STATUS } from '@/utils/constants';
import { formatRelativeTime, formatCurrency, formatPhone } from '@/utils/formatters';

interface CustomerCardProps {
  customer: CustomerListItem;
  onPress: () => void;
  onPhonePress?: () => void;
}

export const CustomerCard: React.FC<CustomerCardProps> = ({
  customer,
  onPress,
  onPhonePress,
}) => {
  const levelConfig = CUSTOMER_LEVELS[customer.level] || CUSTOMER_LEVELS.D;
  const statusConfig = CUSTOMER_STATUS[customer.status] || CUSTOMER_STATUS.inactive;

  return (
    <TouchableOpacity style={styles.container} onPress={onPress} activeOpacity={0.7}>
      <View style={styles.header}>
        <View style={styles.avatarContainer}>
          <Text style={styles.avatarText}>
            {customer.name.charAt(0).toUpperCase()}
          </Text>
        </View>
        <View style={styles.infoContainer}>
          <Text style={styles.name}>{customer.name}</Text>
          <Text style={styles.company}>{customer.company}</Text>
        </View>
        <View style={[styles.levelBadge, { backgroundColor: levelConfig.bgColor }]}>
          <Text style={[styles.levelText, { color: levelConfig.color }]}>
            {levelConfig.label}
          </Text>
        </View>
      </View>

      <View style={styles.content}>
        <View style={styles.detailRow}>
          <Text style={styles.icon}>📞</Text>
          <Text style={styles.detailText}>{formatPhone(customer.phone)}</Text>
          {onPhonePress && (
            <TouchableOpacity style={styles.phoneButton} onPress={onPhonePress}>
              <Text style={styles.phoneButtonText}>拨打</Text>
            </TouchableOpacity>
          )}
        </View>

        <View style={styles.detailRow}>
          <Text style={styles.icon}>💰</Text>
          <Text style={styles.detailText}>
            机会: {formatCurrency(customer.total_amount || 0)}
          </Text>
        </View>

        <View style={styles.footer}>
          <View style={[styles.statusBadge, { backgroundColor: statusConfig.color + '20' }]}>
            <Text style={[styles.statusText, { color: statusConfig.color }]}>
              {statusConfig.label}
            </Text>
          </View>
          <Text style={styles.time}>
            🕐 {formatRelativeTime(customer.update_time)}
          </Text>
        </View>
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
    alignItems: 'center',
    marginBottom: Theme.spacing.md,
  },
  avatarContainer: {
    width: 48,
    height: 48,
    borderRadius: 24,
    backgroundColor: Theme.colors.primary,
    justifyContent: 'center',
    alignItems: 'center',
    marginRight: Theme.spacing.md,
  },
  avatarText: {
    fontSize: Theme.fontSize.lg,
    fontWeight: 'bold',
    color: '#fff',
  },
  infoContainer: {
    flex: 1,
  },
  name: {
    fontSize: Theme.fontSize.base,
    fontWeight: '600',
    color: Theme.colors.text,
    marginBottom: Theme.spacing.xs,
  },
  company: {
    fontSize: Theme.fontSize.sm,
    color: Theme.colors.textSecondary,
  },
  levelBadge: {
    paddingHorizontal: Theme.spacing.sm,
    paddingVertical: Theme.spacing.xs,
    borderRadius: Theme.borderRadius.sm,
  },
  levelText: {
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
    alignItems: 'center',
    marginBottom: Theme.spacing.xs,
  },
  icon: {
    marginRight: Theme.spacing.xs,
    fontSize: Theme.fontSize.sm,
  },
  detailText: {
    flex: 1,
    fontSize: Theme.fontSize.sm,
    color: Theme.colors.textSecondary,
  },
  phoneButton: {
    backgroundColor: Theme.colors.primary + '15',
    paddingHorizontal: Theme.spacing.sm,
    paddingVertical: Theme.spacing.xs,
    borderRadius: Theme.borderRadius.sm,
  },
  phoneButtonText: {
    fontSize: Theme.fontSize.xs,
    color: Theme.colors.primary,
    fontWeight: '600',
  },
  footer: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'center',
    marginTop: Theme.spacing.sm,
  },
  statusBadge: {
    paddingHorizontal: Theme.spacing.sm,
    paddingVertical: Theme.spacing.xs,
    borderRadius: Theme.borderRadius.sm,
  },
  statusText: {
    fontSize: Theme.fontSize.xs,
    fontWeight: '600',
  },
  time: {
    fontSize: Theme.fontSize.xs,
    color: Theme.colors.textTertiary,
  },
});

export default CustomerCard;
