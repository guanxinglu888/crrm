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
import { OpportunityCard } from '@/components/opportunity';
import { useOpportunityStore } from '@/store/useOpportunityStore';
import { OPPORTUNITY_STAGES } from '@/utils/constants';
import { formatCurrency } from '@/utils/formatters';

const STAGE_FILTERS = Object.entries(OPPORTUNITY_STAGES).map(([key, value]) => ({
  key,
  ...value,
}));

export const OpportunityListScreen: React.FC = () => {
  const navigation = useNavigation();
  const [searchKeyword, setSearchKeyword] = useState('');
  const [activeFilter, setActiveFilter] = useState('');

  const {
    opportunities,
    loading,
    refreshing,
    hasMore,
    fetchOpportunities,
    refreshOpportunities,
    loadMore,
    setKeyword,
    setStageFilter,
  } = useOpportunityStore();

  useEffect(() => {
    fetchOpportunities(true);
  }, []);

  const handleSearch = useCallback(() => {
    setKeyword(searchKeyword);
  }, [searchKeyword, setKeyword]);

  const handleFilter = useCallback(
    (stage: string) => {
      const newStage = activeFilter === stage ? '' : stage;
      setActiveFilter(newStage);
      setStageFilter(newStage);
    },
    [activeFilter, setStageFilter]
  );

  const totalAmount = opportunities.reduce((sum, item) => sum + (item.amount || 0), 0);

  const renderItem = useCallback(
    ({ item }) => (
      <OpportunityCard
        opportunity={item}
        onPress={() =>
          navigation.navigate('OpportunityDetail', { opportunityId: item.id })
        }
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
        icon=""
        title="暂无商机"
        description="点击右上角添加新商机"
        actionLabel="新建商机"
        onAction={() =>
          navigation.navigate('OpportunityForm' as never, {} as never)
        }
      />
    );
  };

  const renderListHeader = () => (
    <View style={styles.summaryBar}>
      <View style={styles.summaryItem}>
        <Text style={styles.summaryLabel}>商机数量</Text>
        <Text style={styles.summaryValue}>{opportunities.length}</Text>
      </View>
      <View style={styles.summaryDivider} />
      <View style={styles.summaryItem}>
        <Text style={styles.summaryLabel}>预计总额</Text>
        <Text style={[styles.summaryValue, styles.summaryAmount]}>
          {formatCurrency(totalAmount)}
        </Text>
      </View>
    </View>
  );

  return (
    <View style={styles.container}>
      <View style={styles.header}>
        <View style={styles.searchBar}>
          <Input
            value={searchKeyword}
            onChangeText={setSearchKeyword}
            placeholder="搜索商机名称或客户"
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

          {STAGE_FILTERS.filter((s) => s.key !== 'closed_lost').map((config) => (
            <TouchableOpacity
              key={config.key}
              style={[
                styles.filterChip,
                activeFilter === config.key && styles.filterChipActive,
              ]}
              onPress={() => handleFilter(config.key)}
            >
              <Text
                style={[
                  styles.filterText,
                  activeFilter === config.key && styles.filterTextActive,
                ]}
              >
                {config.label}
              </Text>
            </TouchableOpacity>
          ))}
        </View>
      </View>

      <FlatList
        data={opportunities}
        renderItem={renderItem}
        keyExtractor={(item) => String(item.id)}
        contentContainerStyle={styles.listContent}
        ListHeaderComponent={renderListHeader}
        ListEmptyComponent={renderEmpty}
        ListFooterComponent={renderFooter}
        onEndReached={loadMore}
        onEndReachedThreshold={0.3}
        refreshControl={
          <RefreshControl
            refreshing={refreshing}
            onRefresh={refreshOpportunities}
            colors={[Theme.colors.primary]}
            tintColor={Theme.colors.primary}
          />
        }
      />

      <TouchableOpacity
        style={styles.fab}
        onPress={() => navigation.navigate('OpportunityForm' as never, {} as never)}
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
  summaryBar: {
    flexDirection: 'row',
    backgroundColor: Theme.colors.primary + '10',
    borderRadius: Theme.borderRadius.md,
    padding: Theme.spacing.md,
    marginBottom: Theme.spacing.md,
  },
  summaryItem: {
    flex: 1,
    alignItems: 'center',
  },
  summaryDivider: {
    width: 1,
    backgroundColor: Theme.colors.primary + '30',
    marginHorizontal: Theme.spacing.md,
  },
  summaryLabel: {
    fontSize: Theme.fontSize.xs,
    color: Theme.colors.textSecondary,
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

export default OpportunityListScreen;
