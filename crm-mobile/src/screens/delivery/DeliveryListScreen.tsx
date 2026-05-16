import React, { useState, useCallback, useEffect } from 'react';
import {
  View,
  Text,
  StyleSheet,
  FlatList,
  TouchableOpacity,
  RefreshControl,
  ActivityIndicator,
} from 'react-native';
import { useNavigation } from '@react-navigation/native';
import { Theme } from '@/config/theme';
import { EmptyState } from '@/components/common';
import { useDeliveryStore } from '@/store/useDeliveryStore';
import { formatDate, formatRelativeTime } from '@/utils/formatters';

const DELIVERY_STATUS = {
  in_progress: { label: '进行中', color: Theme.colors.primary, bgColor: '#ecf5ff' },
  paused: { label: '已暂停', color: Theme.colors.warning, bgColor: '#fff7e6' },
  completed: { label: '已完成', color: Theme.colors.success, bgColor: '#f0f9eb' },
  delayed: { label: '延期', color: Theme.colors.danger, bgColor: '#fef0f0' },
};

const MOCK_DELIVERIES = [
  {
    id: 1,
    project_name: 'ERP系统部署项目',
    customer_name: '北京科技有限公司',
    progress: 75,
    status: 'in_progress',
    deadline: '2024-06-30',
    owner_name: '张三',
  },
  {
    id: 2,
    project_name: '数据迁移服务',
    customer_name: '上海数据集团',
    progress: 100,
    status: 'completed',
    deadline: '2024-04-15',
    owner_name: '李四',
  },
  {
    id: 3,
    project_name: '定制化开发项目',
    customer_name: '深圳创新科技',
    progress: 40,
    status: 'delayed',
    deadline: '2024-05-20',
    owner_name: '王五',
  },
  {
    id: 4,
    project_name: '运维服务项目',
    customer_name: '广州互联网公司',
    progress: 60,
    status: 'paused',
    deadline: '2024-08-31',
    owner_name: '赵六',
  },
];

const ProgressBar: React.FC<{ progress: number; status: string }> = ({ progress, status }) => {
  const statusConfig = DELIVERY_STATUS[status] || DELIVERY_STATUS.in_progress;
  const barColor = progress >= 100 ? Theme.colors.success : statusConfig.color;

  return (
    <View style={styles.progressContainer}>
      <View style={styles.progressTrack}>
        <View
          style={[
            styles.progressFill,
            { width: progress + '%', backgroundColor: barColor },
          ]}
        />
      </View>
      <Text style={[styles.progressText, { color: barColor }]}>{progress}%</Text>
    </View>
  );
};

export const DeliveryListScreen: React.FC = () => {
  const navigation = useNavigation();
  const [activeFilter, setActiveFilter] = useState('');
  const [useMockData] = useState(true);

  const {
    deliveries,
    loading,
    refreshing,
    hasMore,
    fetchDeliveries,
    refreshDeliveries,
    loadMore,
    setStatusFilter,
  } = useDeliveryStore();

  useEffect(() => {
    if (!useMockData) {
      fetchDeliveries(true);
    }
  }, []);

  const displayDeliveries = useMockData ? MOCK_DELIVERIES : deliveries;

  const handleFilter = useCallback(
    (status: string) => {
      const newStatus = activeFilter === status ? '' : status;
      setActiveFilter(newStatus);
      if (!useMockData) {
        setStatusFilter(newStatus);
      }
    },
    [activeFilter, setStatusFilter, useMockData]
  );

  const getStatusStyle = (status: string) => {
    return DELIVERY_STATUS[status] || { label: status, color: Theme.colors.textSecondary, bgColor: Theme.colors.background };
  };

  const renderItem = useCallback(
    ({ item }) => {
      const statusStyle = getStatusStyle(item.status);
      return (
        <TouchableOpacity
          style={styles.card}
          onPress={() =>
            navigation.navigate('DeliveryDetail' as never, { deliveryId: item.id } as never)
          }
        >
          <View style={styles.cardHeader}>
            <Text style={styles.projectName} numberOfLines={1}>
              {item.project_name}
            </Text>
            <View style={[styles.statusBadge, { backgroundColor: statusStyle.bgColor }]}>
              <Text style={[styles.statusText, { color: statusStyle.color }]}>
                {statusStyle.label}
              </Text>
            </View>
          </View>

          <View style={styles.infoRow}>
            <Text style={styles.infoLabel}>客户</Text>
            <Text style={styles.infoValue}>{item.customer_name}</Text>
          </View>

          <View style={styles.infoRow}>
            <Text style={styles.infoLabel}>进度</Text>
            <ProgressBar progress={item.progress} status={item.status} />
          </View>

          <View style={styles.infoRow}>
            <Text style={styles.infoLabel}>截止日期</Text>
            <Text style={styles.infoValue}>{formatDate(item.deadline)}</Text>
          </View>

          <View style={styles.divider} />

          <View style={styles.cardFooter}>
            <Text style={styles.ownerText}>负责人: {item.owner_name}</Text>
            <Text style={styles.relativeTime}>
              {formatRelativeTime(item.deadline)}
            </Text>
          </View>
        </TouchableOpacity>
      );
    },
    [navigation]
  );

  const renderFooter = () => {
    if (!loading || useMockData) return null;
    return (
      <View style={styles.footer}>
        <ActivityIndicator size="small" color={Theme.colors.primary} />
        <Text style={styles.footerText}>加载中...</Text>
      </View>
    );
  };

  const renderEmpty = () => {
    if (loading) return null;
    return (
      <EmptyState
        icon="📭"
        title="暂无交付项目"
        description="交付数据将在这里显示"
      />
    );
  };

  return (
    <View style={styles.container}>
      <View style={styles.header}>
        <View style={styles.filterBar}>
          <TouchableOpacity
            style={[
              styles.filterChip,
              activeFilter === '' && styles.filterChipActive,
            ]}
            onPress={() => handleFilter('')}
          >
            <Text
              style={[
                styles.filterText,
                activeFilter === '' && styles.filterTextActive,
              ]}
            >
              全部
            </Text>
          </TouchableOpacity>

          {Object.entries(DELIVERY_STATUS).map(([key, config]) => (
            <TouchableOpacity
              key={key}
              style={[
                styles.filterChip,
                activeFilter === key && styles.filterChipActive,
              ]}
              onPress={() => handleFilter(key)}
            >
              <Text
                style={[
                  styles.filterText,
                  activeFilter === key && styles.filterTextActive,
                ]}
              >
                {config.label}
              </Text>
            </TouchableOpacity>
          ))}
        </View>
      </View>

      <FlatList
        data={displayDeliveries}
        renderItem={renderItem}
        keyExtractor={(item) => String(item.id)}
        contentContainerStyle={styles.listContent}
        ListEmptyComponent={renderEmpty}
        ListFooterComponent={renderFooter}
        onEndReached={!useMockData ? loadMore : undefined}
        onEndReachedThreshold={0.3}
        refreshControl={
          <RefreshControl
            refreshing={refreshing}
            onRefresh={!useMockData ? refreshDeliveries : undefined}
            colors={[Theme.colors.primary]}
            tintColor={Theme.colors.primary}
          />
        }
      />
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
  filterBar: {
    flexDirection: 'row',
    flexWrap: 'wrap',
    gap: Theme.spacing.sm,
  },
  filterChip: {
    paddingHorizontal: Theme.spacing.md,
    paddingVertical: Theme.spacing.xs,
    borderRadius: Theme.borderRadius.full,
    backgroundColor: Theme.colors.background,
    borderWidth: 1,
    borderColor: Theme.colors.border,
  },
  filterChipActive: {
    backgroundColor: Theme.colors.primary,
    borderColor: Theme.colors.primary,
  },
  filterText: {
    fontSize: Theme.fontSize.xs,
    color: Theme.colors.textSecondary,
  },
  filterTextActive: {
    color: '#fff',
    fontWeight: '600',
  },
  listContent: {
    padding: Theme.spacing.md,
    paddingBottom: 80,
  },
  card: {
    backgroundColor: Theme.colors.surface,
    borderRadius: Theme.borderRadius.md,
    padding: Theme.spacing.md,
    marginBottom: Theme.spacing.md,
    ...Theme.shadows.sm,
  },
  cardHeader: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'flex-start',
    marginBottom: Theme.spacing.sm,
  },
  projectName: {
    fontSize: Theme.fontSize.base,
    fontWeight: '600',
    color: Theme.colors.text,
    flex: 1,
    marginRight: Theme.spacing.sm,
  },
  statusBadge: {
    paddingHorizontal: Theme.spacing.sm,
    paddingVertical: 2,
    borderRadius: Theme.borderRadius.sm,
  },
  statusText: {
    fontSize: Theme.fontSize.xs,
    fontWeight: '500',
  },
  infoRow: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'center',
    paddingVertical: Theme.spacing.xs,
  },
  infoLabel: {
    fontSize: Theme.fontSize.sm,
    color: Theme.colors.textTertiary,
    minWidth: 70,
  },
  infoValue: {
    fontSize: Theme.fontSize.sm,
    color: Theme.colors.text,
    flex: 1,
    textAlign: 'right',
  },
  progressContainer: {
    flex: 1,
    flexDirection: 'row',
    alignItems: 'center',
  },
  progressTrack: {
    flex: 1,
    height: 8,
    backgroundColor: Theme.colors.background,
    borderRadius: 4,
    marginRight: Theme.spacing.sm,
    overflow: 'hidden',
  },
  progressFill: {
    height: '100%',
    borderRadius: 4,
  },
  progressText: {
    fontSize: Theme.fontSize.sm,
    fontWeight: '600',
    minWidth: 40,
    textAlign: 'right',
  },
  divider: {
    height: 1,
    backgroundColor: Theme.colors.divider,
    marginVertical: Theme.spacing.sm,
  },
  cardFooter: {
    flexDirection: 'row',
    justifyContent: 'space-between',
  },
  ownerText: {
    fontSize: Theme.fontSize.xs,
    color: Theme.colors.textTertiary,
  },
  relativeTime: {
    fontSize: Theme.fontSize.xs,
    color: Theme.colors.textTertiary,
  },
  footer: {
    flexDirection: 'row',
    justifyContent: 'center',
    alignItems: 'center',
    paddingVertical: Theme.spacing.md,
  },
  footerText: {
    marginLeft: Theme.spacing.sm,
    fontSize: Theme.fontSize.sm,
    color: Theme.colors.textTertiary,
  },
});

export default DeliveryListScreen;
