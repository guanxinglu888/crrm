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
import { Input, EmptyState, LoadingSpinner } from '@/components/common';
import { useRenewalStore } from '@/store/useRenewalStore';
import { formatCurrency, formatDate, formatRelativeTime } from '@/utils/formatters';

const RENEWAL_STATUS = {
  0: { label: '待确认', color: Theme.colors.warning, bgColor: '#fff7e6' },
  1: { label: '进行中', color: Theme.colors.primary, bgColor: '#ecf5ff' },
  2: { label: '已完成', color: Theme.colors.success, bgColor: '#f0f9eb' },
  3: { label: '已流失', color: Theme.colors.danger, bgColor: '#fef0f0' },
};

const MOCK_RENEWALS = [
  {
    id: 1,
    contract_id: 1,
    customer_name: '北京科技有限公司',
    renewal_amount: 150000,
    renewal_end_date: '2025-03-14',
    status: 0,
    reminder_date: '2025-02-14',
    remark: '年度技术服务合同续费',
  },
  {
    id: 2,
    contract_id: 2,
    customer_name: '上海数据集团',
    renewal_amount: 280000,
    renewal_end_date: '2024-12-31',
    status: 1,
    reminder_date: '2024-11-30',
    remark: '软件系统采购合同续费',
  },
  {
    id: 3,
    contract_id: 3,
    customer_name: '深圳创新科技',
    renewal_amount: 95000,
    renewal_end_date: '2024-06-30',
    status: 2,
    remark: '运维服务合同已完成续费',
  },
  {
    id: 4,
    contract_id: 4,
    customer_name: '广州互联网公司',
    renewal_amount: 120000,
    renewal_end_date: '2024-08-31',
    status: 3,
    remark: '客户选择不再续费',
  },
];

const STATUS_FILTERS = [
  { key: null, label: '全部', count: 12 },
  { key: 0, label: '待确认', count: 3 },
  { key: 1, label: '进行中', count: 5 },
  { key: 2, label: '已完成', count: 3 },
  { key: 3, label: '已流失', count: 1 },
];

export const RenewalListScreen: React.FC = () => {
  const navigation = useNavigation<any>();
  const [keyword, setKeyword] = useState('');
  const [activeFilter, setActiveFilter] = useState<number | null>(null);

  const {
    renewals,
    loading,
    refreshing,
    hasMore,
    fetchRenewals,
    refreshRenewals,
    loadMore,
    setStatusFilter,
  } = useRenewalStore();

  useEffect(() => {
    fetchRenewals(true);
  }, []);

  const handleFilterChange = useCallback((status: number | null) => {
    setActiveFilter(status);
    setStatusFilter(status);
  }, [setStatusFilter]);

  const handleSearch = useCallback(() => {
    useRenewalStore.getState().setKeyword(keyword);
  }, [keyword]);

  const renderItem = useCallback(({ item }: { item: typeof MOCK_RENEWALS[0] }) => {
    const statusInfo = RENEWAL_STATUS[item.status as keyof typeof RENEWAL_STATUS];
    const daysUntilExpiry = Math.ceil(
      (new Date(item.renewal_end_date).getTime() - Date.now()) / (1000 * 60 * 60 * 24)
    );
    const isExpiringSoon = daysUntilExpiry <= 30 && daysUntilExpiry > 0 && item.status < 2;

    return (
      <TouchableOpacity
        style={styles.card}
        activeOpacity={0.7}
        onPress={() => navigation.navigate('RenewalDetail', { id: item.id })}
      >
        <View style={styles.cardHeader}>
          <Text style={styles.customerName} numberOfLines={1}>
            {item.customer_name}
          </Text>
          <View style={[styles.statusBadge, { backgroundColor: statusInfo.bgColor }]}>
            <Text style={[styles.statusText, { color: statusInfo.color }]}>
              {statusInfo.label}
            </Text>
          </View>
        </View>

        <View style={styles.infoRow}>
          <Text style={styles.label}>续费金额：</Text>
          <Text style={styles.amount}>{formatCurrency(item.renewal_amount)}</Text>
        </View>

        <View style={styles.infoRow}>
          <Text style={styles.label}>到期日期：</Text>
          <Text style={styles.date}>
            {formatDate(item.renewal_end_date)}
            {isExpiringSoon && (
              <Text style={styles.expiringTag}>
                {' '}
                (剩 {daysUntilExpiry} 天)
              </Text>
            )}
          </Text>
        </View>

        {item.remark && (
          <Text style={styles.remark} numberOfLines={1}>
            {item.remark}
          </Text>
        )}
      </TouchableOpacity>
    );
  }, [navigation]);

  const renderFilterBar = useCallback(
    () => (
      <View style={styles.filterBar}>
        {STATUS_FILTERS.map((filter) => (
          <TouchableOpacity
            key={String(filter.key)}
            style={[
              styles.filterTab,
              activeFilter === filter.key && styles.filterTabActive,
            ]}
            onPress={() => handleFilterChange(filter.key)}
          >
            <Text
              style={[
                styles.filterText,
                activeFilter === filter.key && styles.filterTextActive,
              ]}
            >
              {filter.label}
            </Text>
            <Text style={styles.filterCount}>{filter.count}</Text>
          </TouchableOpacity>
        ))}
      </View>
    ),
    [activeFilter, handleFilterChange]
  );

  const renderSearchBar = useCallback(
    () => (
      <View style={styles.searchContainer}>
        <Input
          placeholder="搜索客户/备注"
          value={keyword}
          onChangeText={setKeyword}
          onSubmitEditing={handleSearch}
          style={styles.searchInput}
        />
        <TouchableOpacity style={styles.searchButton} onPress={handleSearch}>
          <Text style={styles.searchButtonText}>搜索</Text>
        </TouchableOpacity>
      </View>
    ),
    [keyword, handleSearch]
  );

  const renderFooter = useCallback(() => {
    if (loading && renewals.length > 0) {
      return <LoadingSpinner size="small" />;
    }
    if (!hasMore && renewals.length > 0) {
      return <EmptyState message="没有更多数据了" />;
    }
    return null;
  }, [loading, hasMore, renewals.length]);

  return (
    <View style={styles.container}>
      {renderSearchBar()}
      {renderFilterBar()}

      {loading && renewals.length === 0 ? (
        <View style={styles.centerContainer}>
          <ActivityIndicator size="large" color={Theme.colors.primary} />
          <Text style={styles.loadingText}>加载中...</Text>
        </View>
      ) : renewals.length === 0 && MOCK_RENEWALS.length === 0 ? (
        <EmptyState
          message="暂无续费记录"
          actionText="新建续费"
          onAction={() => navigation.navigate('RenewalForm', { mode: 'create' })}
        />
      ) : (
        <FlatList
          data={renewals.length > 0 ? renewals : MOCK_RENEWALS}
          keyExtractor={(item) => String(item.id)}
          renderItem={renderItem}
          contentContainerStyle={styles.listContent}
          ListFooterComponent={renderFooter}
          refreshControl={
            <RefreshControl
              refreshing={refreshing}
              onRefresh={refreshRenewals}
              colors={[Theme.colors.primary]}
              tintColor={Theme.colors.primary}
            />
          }
          onEndReached={loadMore}
          onEndReachedThreshold={0.3}
        />
      )}

      <TouchableOpacity
        style={styles.fab}
        onPress={() => navigation.navigate('RenewalForm', { mode: 'create' })}
      >
        <Text style={styles.fabText}>+</Text>
      </TouchableOpacity>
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
  loadingText: {
    marginTop: Theme.spacing.sm,
    color: Theme.colors.textSecondary,
    fontSize: Theme.fontSize.sm,
  },
  searchContainer: {
    flexDirection: 'row',
    padding: Theme.spacing.sm,
    backgroundColor: '#fff',
    borderBottomWidth: 1,
    borderBottomColor: Theme.colors.divider,
  },
  searchInput: {
    flex: 1,
    marginRight: Theme.spacing.sm,
  },
  searchButton: {
    backgroundColor: Theme.colors.primary,
    paddingHorizontal: Theme.spacing.md,
    justifyContent: 'center',
    borderRadius: Theme.borderRadius.sm,
  },
  searchButtonText: {
    color: '#fff',
    fontSize: Theme.fontSize.sm,
    fontWeight: '600',
  },
  filterBar: {
    flexDirection: 'row',
    backgroundColor: '#fff',
    borderBottomWidth: 1,
    borderBottomColor: Theme.colors.divider,
  },
  filterTab: {
    flex: 1,
    paddingVertical: Theme.spacing.sm,
    alignItems: 'center',
    borderBottomWidth: 2,
    borderBottomColor: 'transparent',
  },
  filterTabActive: {
    borderBottomColor: Theme.colors.primary,
  },
  filterText: {
    fontSize: Theme.fontSize.sm,
    color: Theme.colors.textSecondary,
  },
  filterTextActive: {
    color: Theme.colors.primary,
    fontWeight: '600',
  },
  filterCount: {
    fontSize: Theme.fontSize.xs,
    color: Theme.colors.textTertiary,
    marginTop: 2,
  },
  listContent: {
    padding: Theme.spacing.sm,
  },
  card: {
    backgroundColor: '#fff',
    borderRadius: Theme.borderRadius.md,
    padding: Theme.spacing.md,
    marginBottom: Theme.spacing.sm,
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
    marginBottom: Theme.spacing.sm,
  },
  customerName: {
    flex: 1,
    fontSize: Theme.fontSize.base,
    fontWeight: '600',
    color: Theme.colors.textPrimary,
  },
  statusBadge: {
    paddingHorizontal: Theme.spacing.sm,
    paddingVertical: 2,
    borderRadius: Theme.borderRadius.xs,
    marginLeft: Theme.spacing.sm,
  },
  statusText: {
    fontSize: Theme.fontSize.xs,
    fontWeight: '500',
  },
  infoRow: {
    flexDirection: 'row',
    marginBottom: Theme.spacing.xs,
  },
  label: {
    fontSize: Theme.fontSize.sm,
    color: Theme.colors.textSecondary,
  },
  amount: {
    fontSize: Theme.fontSize.base,
    fontWeight: '600',
    color: Theme.colors.danger,
  },
  date: {
    fontSize: Theme.fontSize.sm,
    color: Theme.colors.textPrimary,
  },
  expiringTag: {
    color: Theme.colors.danger,
    fontWeight: '600',
  },
  remark: {
    fontSize: Theme.fontSize.sm,
    color: Theme.colors.textTertiary,
    marginTop: Theme.spacing.xs,
    paddingTop: Theme.spacing.xs,
    borderTopWidth: 1,
    borderTopColor: Theme.colors.divider,
  },
  fab: {
    position: 'absolute',
    bottom: Theme.spacing.lg,
    right: Theme.spacing.lg,
    width: 56,
    height: 56,
    borderRadius: 28,
    backgroundColor: Theme.colors.primary,
    justifyContent: 'center',
    alignItems: 'center',
    elevation: 4,
    shadowColor: Theme.colors.primary,
    shadowOffset: { width: 0, height: 2 },
    shadowOpacity: 0.3,
    shadowRadius: 4,
  },
  fabText: {
    fontSize: 28,
    color: '#fff',
    fontWeight: '300',
  },
});

export default RenewalListScreen;
