import React, {useState, useEffect, useCallback} from 'react';
import {
  View,
  Text,
  StyleSheet,
  FlatList,
  TouchableOpacity,
  SafeAreaView,
  RefreshControl,
  Dimensions,
} from 'react-native';
import Icon from 'react-native-vector-icons/MaterialIcons';
import {ApprovalService} from '../services';
import {Colors, FontSize, Spacing, BorderRadius} from '../theme';
import {Button, LoadingSpinner, EmptyState} from '../components';

const {width} = Dimensions.get('window');

const ApprovalListScreen = ({navigation}) => {
  const [activeTab, setActiveTab] = useState('pending');
  const [pendingList, setPendingList] = useState([]);
  const [historyList, setHistoryList] = useState([]);
  const [loading, setLoading] = useState(true);
  const [refreshing, setRefreshing] = useState(false);

  useEffect(() => {
    loadData();
  }, [activeTab]);

  const loadData = async () => {
    try {
      setLoading(true);
      if (activeTab === 'pending') {
        const response = await ApprovalService.getPendingList();
        if (response && (response.code === 200 || response.success)) {
          setPendingList(response.data || []);
        }
      } else {
        const response = await ApprovalService.getApprovalHistory({page: 1, size: 20});
        if (response && (response.code === 200 || response.success)) {
          setHistoryList(response.data?.items || []);
        }
      }
    } catch (error) {
      console.error('获取审批列表失败:', error);
    } finally {
      setLoading(false);
      setRefreshing(false);
    }
  };

  const onRefresh = useCallback(() => {
    setRefreshing(true);
    loadData();
  }, [activeTab]);

  const handleApprove = async (recordId) => {
    try {
      const response = await ApprovalService.approveRequest(recordId, {
        comment: '已审批通过',
      });

      if (response && response.code === 200) {
        Alert.alert('成功', '审批已通过', [{text: '确定'}]);
        loadData();
      }
    } catch (error) {
      Alert.alert('错误', '审批操作失败');
    }
  };

  const handleReject = async (recordId) => {
    try {
      const response = await ApprovalService.rejectRequest(recordId, {
        comment: '已驳回',
      });

      if (response && response.code === 200) {
        Alert.alert('成功', '已驳回该申请', [{text: '确定'}]);
        loadData();
      }
    } catch (error) {
      Alert.alert('错误', '操作失败');
    }
  };

  const renderApprovalItem = ({item}) => (
    <TouchableOpacity style={styles.card}>
      <View style={styles.cardHeader}>
        <View style={styles.titleRow}>
          <Icon
            name={getWorkflowIcon(item.workflow_type)}
            size={22}
            color={Colors.primary}
          />
          <Text style={styles.cardTitle} numberOfLines={1}>
            {item.title || item.business_name || '审批申请'}
          </Text>
        </View>
        <View
          style={[
            styles.statusBadge,
            {
              backgroundColor:
                item.status === 'pending'
                  ? '#fef0f0'
                  : item.status === 'approved'
                  ? '#f0f9eb'
                  : '#fdf6ec',
            },
          ]}>
          <Text
            style={[
              styles.statusText,
            ]}>
            {item.status === 'pending'
              ? '待审批'
              : item.status === 'approved'
              ? '已通过'
              : '已驳回'}
          </Text>
        </View>
      </View>

      <View style={styles.cardBody}>
        <InfoRow label="申请人" value={item.applicant_name || '-'} />
        <InfoRow
          label="申请时间"
          value={item.create_time ? formatDate(item.create_time) : '-'}
        />
        <InfoRow label="类型" value={getWorkflowType(item.workflow_type)} />
        {item.amount && (
          <InfoRow label="金额" value={`¥${formatMoney(item.amount)}`} />
        )}
      </View>

      {activeTab === 'pending' && item.status === 'pending' && (
        <View style={styles.actionRow}>
          <Button
            title="驳回"
            variant="outline"
            size="sm"
            onPress={() => handleReject(item.id)}
            style={styles.rejectBtn}
          />
          <Button
            title="通过"
            variant="primary"
            size="sm"
            onPress={() => handleApprove(item.id)}
            style={styles.approveBtn}
          />
        </View>
      )}
    </TouchableOpacity>
  );

  const getWorkflowIcon = (type) => {
    const iconMap = {
      contract: 'description',
      payment: 'payment',
      leave: 'event',
      expense: 'receipt',
      purchase: 'shopping-cart',
    };
    return iconMap[type] || 'assignment';
  };

  const getWorkflowType = (type) => {
    const typeMap = {
      contract: '合同审批',
      payment: '付款审批',
      leave: '请假审批',
      expense: '费用报销',
      purchase: '采购审批',
    };
    return typeMap[type] || '其他审批';
  };

  return (
    <SafeAreaView style={styles.container}>
      <View style={styles.tabContainer}>
        <TouchableOpacity
          style={[styles.tab, activeTab === 'pending' && styles.activeTab]}
          onPress={() => setActiveTab('pending')}>
          <Text
            style={[
              styles.tabText,
              activeTab === 'pending' && styles.activeTabText,
            ]}>
            待审批
          </Text>
          {pendingList.length > 0 && (
            <View style={styles.badge}>
              <Text style={styles.badgeText}>{pendingList.length}</Text>
            </View>
          )}
        </TouchableOpacity>
        <TouchableOpacity
          style={[styles.tab, activeTab === 'history' && styles.activeTab]}
          onPress={() => setActiveTab('history')}>
          <Text
            style={[
              styles.tabText,
              activeTab === 'history' && styles.activeTabText,
            ]}>
            审批历史
          </Text>
        </TouchableOpacity>
      </View>

      {loading ? (
        <LoadingSpinner />
      ) : (
        <FlatList
          data={activeTab === 'pending' ? pendingList : historyList}
          renderItem={renderApprovalItem}
          keyExtractor={(item) => String(item.id)}
          contentContainerStyle={styles.listContent}
          refreshControl={
            <RefreshControl refreshing={refreshing} onRefresh={onRefresh} />
          }
          ListEmptyComponent={
            <EmptyState
              icon="inbox"
              text={activeTab === 'pending' ? '暂无待审批事项' : '暂无审批记录'}
            />
          }
        />
      )}
    </SafeAreaView>
  );
};

const InfoRow = ({label, value}) => (
  <View style={styles.infoRow}>
    <Text style={styles.infoLabel}>{label}</Text>
    <Text style={styles.infoValue} numberOfLines={1}>
      {value}
    </Text>
  </View>
);

const formatDate = (dateStr) => {
  if (!dateStr) return '-';
  const date = new Date(dateStr);
  return `${date.getFullYear()}-${String(date.getMonth() + 1).padStart(2, '0')}-${String(date.getDate()).padStart(2, '0')}`;
};

const formatMoney = (amount) => {
  if (!amount) return '0.00';
  return Number(amount).toLocaleString('zh-CN', {minimumFractionDigits: 2});
};

const styles = StyleSheet.create({
  container: {
    flex: 1,
    backgroundColor: Colors.background,
  },
  tabContainer: {
    flexDirection: 'row',
    backgroundColor: '#fff',
    marginHorizontal: Spacing.md,
    marginTop: Spacing.md,
    borderRadius: BorderRadius.lg,
    padding: Spacing.xs,
  },
  tab: {
    flex: 1,
    paddingVertical: Spacing.sm,
    alignItems: 'center',
    flexDirection: 'row',
    justifyContent: 'center',
    borderRadius: BorderRadius.md,
  },
  activeTab: {
    backgroundColor: Colors.primary,
  },
  tabText: {
    fontSize: FontSize.md,
    color: Colors.textSecondary,
    fontWeight: '500',
  },
  activeTabText: {
    color: '#fff',
  },
  badge: {
    backgroundColor: Colors.danger,
    paddingHorizontal: 6,
    paddingVertical: 2,
    borderRadius: 10,
    marginLeft: Spacing.xs,
  },
  badgeText: {
    fontSize: FontSize.xs,
    color: '#fff',
    fontWeight: 'bold',
  },
  listContent: {
    padding: Spacing.md,
    paddingBottom: 100,
  },
  card: {
    backgroundColor: '#fff',
    padding: Spacing.lg,
    marginBottom: Spacing.md,
    borderRadius: BorderRadius.lg,
    elevation: 2,
    shadowColor: '#000',
    shadowOffset: {width: 0, height: 2},
    shadowOpacity: 0.08,
    shadowRadius: 4,
  },
  cardHeader: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'center',
    marginBottom: Spacing.md,
  },
  titleRow: {
    flexDirection: 'row',
    alignItems: 'center',
    flex: 1,
  },
  cardTitle: {
    fontSize: FontSize.lg,
    fontWeight: '600',
    color: Colors.textPrimary,
    marginLeft: Spacing.sm,
    flex: 1,
  },
  statusBadge: {
    paddingHorizontal: Spacing.sm,
    paddingVertical: Spacing.xs,
    borderRadius: BorderRadius.sm,
  },
  statusText: {
    fontSize: FontSize.sm,
    fontWeight: '500',
  },
  cardBody: {
    marginBottom: Spacing.md,
  },
  infoRow: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'center',
    paddingVertical: Spacing.xs,
  },
  infoLabel: {
    fontSize: FontSize.sm,
    color: Colors.textSecondary,
    width: 80,
  },
  infoValue: {
    fontSize: FontSize.sm,
    color: Colors.textPrimary,
    flex: 1,
    textAlign: 'right',
  },
  actionRow: {
    flexDirection: 'row',
    justifyContent: 'flex-end',
    gap: Spacing.sm,
    borderTopWidth: 1,
    borderTopColor: Colors.borderLight,
    paddingTop: Spacing.md,
  },
  rejectBtn: {
    minWidth: 80,
  },
  approveBtn: {
    minWidth: 80,
  },
});

export default ApprovalListScreen;
