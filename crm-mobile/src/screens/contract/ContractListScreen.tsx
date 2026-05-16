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
import { useContractStore } from '@/store/useContractStore';
import { formatCurrency, formatDate, formatRelativeTime } from '@/utils/formatters';

const CONTRACT_STATUS = {
  pending_sign: { label: '待签署', color: Theme.colors.warning, bgColor: '#fff7e6' },
  executing: { label: '执行中', color: Theme.colors.primary, bgColor: '#ecf5ff' },
  completed: { label: '已完成', color: Theme.colors.success, bgColor: '#f0f9eb' },
  terminated: { label: '已终止', color: Theme.colors.danger, bgColor: '#fef0f0' },
  expiring: { label: '即将到期', color: '#e6a23c', bgColor: '#fdf6ec' },
};

const MOCK_CONTRACTS = [
  {
    id: 1,
    name: '年度技术服务合同',
    contract_no: 'HT-2024-001',
    customer_name: '北京科技有限公司',
    amount: 150000,
    status: 'pending_sign',
    sign_date: '2024-03-15',
    expire_date: '2025-03-14',
    owner_name: '张三',
  },
  {
    id: 2,
    name: '软件系统采购合同',
    contract_no: 'HT-2024-002',
    customer_name: '上海数据集团',
    amount: 280000,
    status: 'executing',
    sign_date: '2024-01-20',
    expire_date: '2024-12-31',
    owner_name: '李四',
  },
  {
    id: 3,
    name: '运维服务合同',
    contract_no: 'HT-2024-003',
    customer_name: '深圳创新科技',
    amount: 96000,
    status: 'completed',
    sign_date: '2023-06-01',
    expire_date: '2024-05-31',
    owner_name: '王五',
  },
  {
    id: 4,
    name: '定制化开发合同',
    contract_no: 'HT-2024-004',
    customer_name: '广州互联网公司',
    amount: 450000,
    status: 'expiring',
    sign_date: '2023-09-10',
    expire_date: '2024-09-09',
    owner_name: '赵六',
  },
];

export const ContractListScreen: React.FC = () => {
  const navigation = useNavigation();
  const [searchKeyword, setSearchKeyword] = useState('');
  const [activeFilter, setActiveFilter] = useState('');
  const [useMockData] = useState(true);

  const {
    contracts,
    loading,
    refreshing,
    hasMore,
    fetchContracts,
    refreshContracts,
    loadMore,
    setKeyword,
    setStatusFilter,
  } = useContractStore();

  useEffect(() => {
    if (!useMockData) {
      fetchContracts(true);
    }
  }, []);

  const displayContracts = useMockData ? MOCK_CONTRACTS : contracts;

  const handleSearch = useCallback(() => {
    if (!useMockData) {
      setKeyword(searchKeyword);
    }
  }, [searchKeyword, setKeyword, useMockData]);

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
    return CONTRACT_STATUS[status] || { label: status, color: Theme.colors.textSecondary, bgColor: Theme.colors.background };
  };

  const totalAmount = displayContracts.reduce((sum, item) => sum + item.amount, 0);

  const renderItem = useCallback(
    ({ item }) => {
      const statusStyle = getStatusStyle(item.status);
      return (
        <TouchableOpacity
          style={styles.card}
          onPress={() =>
            navigation.navigate('ContractDetail' as never, { contractId: item.id } as never)
          }
        >
          <View style={styles.cardHeader}>
            <Text style={styles.contractName} numberOfLines={1}>
              {item.name}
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
            <Text style={styles.infoLabel}>金额</Text>
            <Text style={[styles.amountText, { color: Theme.colors.primary }]}>
              {formatCurrency(item.amount)}
            </Text>
          </View>

          <View style={styles.infoRow}>
            <Text style={styles.infoLabel}>签署日期</Text>
            <Text style={styles.infoValue}>{formatDate(item.sign_date)}</Text>
          </View>

          <View style={styles.infoRow}>
            <Text style={styles.infoLabel}>有效期至</Text>
            <Text style={styles.infoValue}>{formatDate(item.expire_date)}</Text>
          </View>

          <View style={styles.divider} />

          <View style={styles.cardFooter}>
            <Text style={styles.contractNo}>
              合同编号: {item.contract_no}
            </Text>
            <Text style={styles.relativeTime}>
              {formatRelativeTime(item.sign_date)}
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
        title="暂无合同"
        description="合同数据将在这里显示"
      />
    );
  };

  return (
    <View style={styles.container}>
      <View style={styles.header}>
        <View style={styles.searchBar}>
          <Input
            value={searchKeyword}
            onChangeText={setSearchKeyword}
            placeholder="搜索合同名称或客户"
            icon={<Text style={styles.searchIcon}>🔍</Text>}
          />
          <TouchableOpacity style={styles.searchButton} onPress={handleSearch}>
            <Text style={styles.searchButtonText}>搜索</Text>
          </TouchableOpacity>
        </View>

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

          {Object.entries(CONTRACT_STATUS).map(([key, config]) => (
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

        <View style={styles.summaryBar}>
          <Text style={styles.summaryText}>
            合同总数: <Text style={styles.summaryCount}>{displayContracts.length}</Text>
          </Text>
          <Text style={styles.summaryText}>
            总金额: <Text style={[styles.summaryCount, { color: Theme.colors.primary }]}>{formatCurrency(totalAmount)}</Text>
          </Text>
        </View>
      </View>

      <FlatList
        data={displayContracts}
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
            onRefresh={!useMockData ? refreshContracts : undefined}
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
  searchBar: {
    flexDirection: 'row',
    alignItems: 'center',
    marginBottom: Theme.spacing.sm,
  },
  searchIcon: {
    fontSize: Theme.fontSize.base,
  },
  searchButton: {
    backgroundColor: Theme.colors.primary,
    paddingHorizontal: Theme.spacing.md,
    paddingVertical: Theme.spacing.sm,
    borderRadius: Theme.borderRadius.md,
    marginLeft: Theme.spacing.sm,
  },
  searchButtonText: {
    color: '#fff',
    fontSize: Theme.fontSize.sm,
    fontWeight: '600',
  },
  filterBar: {
    flexDirection: 'row',
    flexWrap: 'wrap',
    gap: Theme.spacing.sm,
    marginBottom: Theme.spacing.sm,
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
  summaryBar: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    paddingTop: Theme.spacing.sm,
    borderTopWidth: 1,
    borderTopColor: Theme.colors.divider,
  },
  summaryText: {
    fontSize: Theme.fontSize.sm,
    color: Theme.colors.textSecondary,
  },
  summaryCount: {
    fontSize: Theme.fontSize.base,
    fontWeight: '600',
    color: Theme.colors.text,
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
  contractName: {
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
  amountText: {
    fontSize: Theme.fontSize.base,
    fontWeight: '600',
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
  contractNo: {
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

export default ContractListScreen;
