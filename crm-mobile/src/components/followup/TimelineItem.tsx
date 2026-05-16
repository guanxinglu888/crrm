import React from 'react';
import { View, Text, StyleSheet } from 'react-native';
import { Theme } from '@/config/theme';

interface TimelineItemProps {
  title: string;
  description: string;
  time: string;
  type: 'phone' | 'visit' | 'email' | 'wechat' | 'meeting' | 'other';
  isFirst?: boolean;
  isLast?: boolean;
}

export const TimelineItem: React.FC<TimelineItemProps> = ({
  title,
  description,
  time,
  type,
  isFirst = false,
  isLast = false,
}) => {
  const typeIcons: Record<string, string> = {
    phone: '📞',
    visit: '📍',
    email: '📧',
    wechat: '💬',
    meeting: '👥',
    other: '📝',
  };

  return (
    <View style={[styles.container, isFirst && styles.firstItem, isLast && styles.lastItem]}>
      <View style={styles.timeline}>
        <View style={styles.dot} />
        {!isLast && <View style={styles.line} />}
      </View>

      <View style={styles.content}>
        <View style={styles.header}>
          <Text style={styles.icon}>{typeIcons[type] || typeIcons.other}</Text>
          <Text style={styles.title}>{title}</Text>
          <Text style={styles.time}>{time}</Text>
        </View>
        <Text style={styles.description}>{description}</Text>
      </View>
    </View>
  );
};

const styles = StyleSheet.create({
  container: {
    flexDirection: 'row',
    paddingLeft: Theme.spacing.md,
  },
  firstItem: {
    paddingTop: 0,
  },
  lastItem: {
    paddingBottom: Theme.spacing.lg,
  },
  timeline: {
    alignItems: 'center',
    marginRight: Theme.spacing.md,
  },
  dot: {
    width: 12,
    height: 12,
    borderRadius: 6,
    backgroundColor: Theme.colors.primary,
    zIndex: 1,
  },
  line: {
    width: 2,
    height: 60,
    backgroundColor: Theme.colors.divider,
    marginTop: Theme.spacing.xs,
  },
  content: {
    flex: 1,
    backgroundColor: Theme.colors.surface,
    borderRadius: Theme.borderRadius.md,
    padding: Theme.spacing.md,
    ...Theme.shadows.sm,
  },
  header: {
    flexDirection: 'row',
    alignItems: 'center',
    marginBottom: Theme.spacing.sm,
  },
  icon: {
    fontSize: Theme.fontSize.lg,
    marginRight: Theme.spacing.sm,
  },
  title: {
    flex: 1,
    fontSize: Theme.fontSize.base,
    fontWeight: '600',
    color: Theme.colors.text,
  },
  time: {
    fontSize: Theme.fontSize.xs,
    color: Theme.colors.textTertiary,
  },
  description: {
    fontSize: Theme.fontSize.sm,
    color: Theme.colors.textSecondary,
    lineHeight: 20,
  },
});

export default TimelineItem;
