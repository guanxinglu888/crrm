import React from 'react';
import {
  View,
  Text,
  TextInput,
  TouchableOpacity,
  StyleSheet,
} from 'react-native';
import Icon from 'react-native-vector-icons/MaterialIcons';
import {Colors, FontSize, Spacing, BorderRadius} from '../theme';

const SearchBar = ({
  value,
  onChangeText,
  placeholder = '搜索...',
  onSearch,
  onClear,
  showCancel = false,
  onCancel,
}) => {
  return (
    <View style={styles.container}>
      <View style={styles.searchWrapper}>
        <Icon name="search" size={20} color={Colors.textSecondary} style={styles.searchIcon} />
        <TextInput
          style={styles.input}
          value={value}
          onChangeText={onChangeText}
          placeholder={placeholder}
          placeholderTextColor={Colors.textPlaceholder}
          returnKeyType="search"
          onSubmitEditing={onSearch}
          clearButtonMode="while-editing"
        />
        {value?.length > 0 && (
          <TouchableOpacity onPress={onClear} style={styles.clearBtn}>
            <Icon name="cancel" size={18} color={Colors.textPlaceholder} />
          </TouchableOpacity>
        )}
      </View>

      {showCancel && (
        <TouchableOpacity onPress={onCancel} style={styles.cancelBtn}>
          <Text style={styles.cancelText}>取消</Text>
        </TouchableOpacity>
      )}
    </View>
  );
};

const FilterChip = ({label, selected, onSelect, icon}) => (
  <TouchableOpacity
    style={[styles.chip, selected && styles.chipSelected]}
    onPress={onSelect}
    activeOpacity={0.7}>
    {icon && (
      <Icon
        name={icon}
        size={14}
        color={selected ? '#fff' : Colors.textSecondary}
        style={styles.chipIcon}
      />
    )}
    <Text style={[styles.chipText, selected && styles.chipTextSelected]}>
      {label}
    </Text>
  </TouchableOpacity>
);

const FilterBar = ({filters, selectedFilter, onFilterChange}) => (
  <View style={styles.filterContainer}>
    <ScrollView
      horizontal
      showsHorizontalScrollIndicator={false}
      contentContainerStyle={styles.filterScroll}>
      {filters.map((filter, index) => (
        <FilterChip
          key={index}
          label={filter.label}
          icon={filter.icon}
          selected={selectedFilter === filter.value || selectedFilter === index}
          onSelect={() =>
            onFilterChange(filter.value !== undefined ? filter.value : index)
          }
        />
      ))}
    </ScrollView>
  </View>
);

const EmptyList = ({
  icon = 'inbox',
  title = '暂无数据',
  description = '',
  actionLabel,
  onAction,
}) => (
  <View style={styles.emptyContainer}>
    <Icon name={icon} size={80} color="#dcdfe6" />
    <Text style={styles.emptyTitle}>{title}</Text>
    {description ? (
      <Text style={styles.emptyDescription}>{description}</Text>
    ) : null}
    {actionLabel && onAction ? (
      <TouchableOpacity style={styles.actionBtn} onPress={onAction}>
        <Text style={styles.actionText}>{actionLabel}</Text>
      </TouchableOpacity>
    ) : null}
  </View>
);

const LoadingMore = ({loading, hasMore}) => {
  if (!hasMore) {
    return (
      <View style={styles.loadMoreContainer}>
        <Text style={styles.noMoreText}>— 没有更多了 —</Text>
      </View>
    );
  }

  if (loading) {
    return (
      <View style={styles.loadMoreContainer}>
        <Text style={styles.loadingText}>加载中...</Text>
      </View>
    );
  }

  return null;
};

const styles = StyleSheet.create({
  container: {
    flexDirection: 'row',
    alignItems: 'center',
    backgroundColor: '#fff',
    paddingHorizontal: Spacing.md,
    paddingVertical: Spacing.sm,
  },
  searchWrapper: {
    flex: 1,
    flexDirection: 'row',
    alignItems: 'center',
    backgroundColor: Colors.bgSecondary,
    borderRadius: BorderRadius.full,
    paddingHorizontal: Spacing.md,
    height: 40,
  },
  searchIcon: {
    marginRight: Spacing.sm,
  },
  input: {
    flex: 1,
    fontSize: FontSize.md,
    color: Colors.textPrimary,
    paddingVertical: 0,
  },
  clearBtn: {
    marginLeft: Spacing.xs,
  },
  cancelBtn: {
    marginLeft: Spacing.md,
  },
  cancelText: {
    fontSize: FontSize.md,
    color: Colors.primary,
    fontWeight: '500',
  },
  filterContainer: {
    backgroundColor: '#fff',
    paddingHorizontal: Spacing.md,
    paddingTop: Spacing.sm,
    paddingBottom: Spacing.md,
    borderBottomWidth: 1,
    borderBottomColor: Colors.borderLight,
  },
  filterScroll: {
    paddingRight: Spacing.md,
  },
  chip: {
    flexDirection: 'row',
    alignItems: 'center',
    paddingHorizontal: Spacing.md + Spacing.xs,
    paddingVertical: Spacing.sm + Spacing.xs,
    backgroundColor: Colors.bgSecondary,
    borderRadius: BorderRadius.full,
    marginRight: Spacing.sm,
    borderWidth: 1,
    borderColor: Colors.borderLight,
  },
  chipSelected: {
    backgroundColor: Colors.primary,
    borderColor: Colors.primary,
  },
  chipIcon: {
    marginRight: Spacing.xs,
  },
  chipText: {
    fontSize: FontSize.sm,
    color: Colors.textRegular,
    fontWeight: '500',
  },
  chipTextSelected: {
    color: '#fff',
  },
  emptyContainer: {
    flex: 1,
    justifyContent: 'center',
    alignItems: 'center',
    paddingTop: 80,
    paddingHorizontal: Spacing.xxxl,
  },
  emptyTitle: {
    fontSize: FontSize.lg,
    fontWeight: '600',
    color: Colors.textPrimary,
    marginTop: Spacing.lg,
  },
  emptyDescription: {
    fontSize: FontSize.md,
    color: Colors.textSecondary,
    marginTop: Spacing.sm,
    textAlign: 'center',
    lineHeight: 20,
  },
  actionBtn: {
    marginTop: Spacing.xl,
    paddingHorizontal: Spacing.xxl,
    paddingVertical: Spacing.md + Spacing.sm,
    backgroundColor: Colors.primary,
    borderRadius: BorderRadius.lg,
  },
  actionText: {
    color: '#fff',
    fontSize: FontSize.md,
    fontWeight: '600',
  },
  loadMoreContainer: {
    paddingVertical: Spacing.lg,
    alignItems: 'center',
  },
  noMoreText: {
    fontSize: FontSize.sm,
    color: Colors.textPlaceholder,
  },
  loadingText: {
    fontSize: FontSize.sm,
    color: Colors.textSecondary,
  },
});

export {SearchBar, FilterChip, FilterBar, EmptyList, LoadingMore};
