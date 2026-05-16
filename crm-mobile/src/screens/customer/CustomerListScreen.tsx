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
import { CustomerCard } from '@/components/customer';
import { useCustomerStore } from '@/store/useCustomerStore';
import { CUSTOMER_STATUS } from '@/utils/constants';

export const CustomerListScreen: React.FC = () => {
  const navigation = useNavigation();
  const [searchKeyword, setSearchKeyword] = useState('');
  const [activeFilter, setActiveFilter] = useState('');

  const {
    customers,
    loading,
    refreshing,
    hasMore,
    fetchCustomers,
    refreshCustomers,
    loadMore,
    setKeyword,
    setStatusFilter,
  } = useCustomerStore();

  useEffect(() => {
    fetchCustomers(true);
  }, []);

  const handleSearch = useCallback(() => {
    setKeyword(searchKeyword);
  }, [searchKeyword, setKeyword]);

  const handleFilter = useCallback(
    (status: string) => {
      const newStatus = activeFilter === status ? '' : status;
      setActiveFilter(newStatus);
      setStatusFilter(newStatus);
    },
    [activeFilter, setStatusFilter]
  );

  const renderItem = useCallback(
    ({ item }) => (
      <CustomerCard
        customer={item}
        onPress={() =>
          navigation.navigate('CustomerDetail', { customerId: item.id })
        }
        onPhonePress={() => {
          // TODO: 调用系统拨号
          console.log('拨打电话:', item.phone);
        }}
      />
    ),
    [navigation]
  );

  const renderFooter = () => {
    if (!loading) return null;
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
        title="暂无客户"
        description="点击右上角添加新客户"
        actionLabel="新建客户"
        onAction={() =>
          navigation.navigate('CustomerForm' as never, {} as never)
        }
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
            placeholder="搜索客户名称或公司"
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

          {Object.entries(CUSTOMER_STATUS).map(([key, config]) => (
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
        data={customers}
        renderItem={renderItem}
        keyExtractor={(item) => String(item.id)}
        contentContainerStyle={styles.listContent}
        ListEmptyComponent={renderEmpty}
        ListFooterComponent={renderFooter}
        onEndReached={loadMore}
        onEndReachedThreshold={0.3}
        refreshControl={
          <RefreshControl
            refreshing={refreshing}
            onRefresh={refreshCustomers}
            colors={[Theme.colors.primary]}
            tintColor={Theme.colors.primary}
          />
        }
      />

      <TouchableOpacity
        style={styles.fab}
        onPress={() => navigation.navigate('CustomerForm' as never, {} as never)}
      >
        <Text style={styles.fabIcon}>+</Text>
      </TouchableOpacity>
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
  fab: {
    position: 'absolute',
    bottom: Theme.spacing.xl,
    right: Theme.spacing.xl,
    width: 56,
    height: 56,
    borderRadius: 28,
    backgroundColor: Theme.colors.primary,
    justifyContent: 'center',
    alignItems: 'center',
    ...Theme.shadows.lg,
  },
  fabIcon: {
    fontSize: Theme.fontSize.xxxl,
    color: '#fff',
    fontWeight: 'bold',
  },
});

export default CustomerListScreen;
