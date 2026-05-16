import React, { useEffect, useState, useCallback } from 'react';
import {
  View,
  Text,
  StyleSheet,
  FlatList,
  TouchableOpacity,
  RefreshControl,
  Alert,
} from 'react-native';
import { Theme } from '@/config/theme';
import { EmptyState, LoadingSpinner } from '@/components/common';
import { formatRelativeTime } from '@/utils/formatters';

interface Notification {
  id: number;
  title: string;
  content: string;
  type: 'opportunity' | 'followup' | 'contract' | 'system';
  is_read: boolean;
  created_at: string;
  related_id?: number;
}

export const NotificationScreen: React.FC = () => {
  const [notifications, setNotifications] = useState<Notification[]>([]);
  const [loading, setLoading] = useState(true);
  const [refreshing, setRefreshing] = useState(false);
  const [filter, setFilter] = useState<'all' | 'unread'>('all');

  useEffect(() => {
    loadNotifications();
  }, [filter]);

  const loadNotifications = async () => {
    try {
      setLoading(true);
      // TODO: 对接后端 /api/mobile/notification/list 接口
      const mockData: Notification[] = [
        {
          id: 1,
          title: '商机即将到期',
          content: 'ABC公司的ERP系统升级商机预计本周到期，请及时跟进',
          type: 'opportunity',
          is_read: false,
          created_at: new Date().toISOString(),
          related_id: 1001,
        },
        {
          id: 2,
          title: '合同到期提醒',
          content: 'XYZ集团的年度服务合同将在7天后到期',
          type: 'contract',
          is_read: false,
          created_at: new Date(Date.now() - 3600000).toISOString(),
          related_id: 2001,
        },
        {
          id: 3,
          title: '跟进记录已添加',
          content: '王五为您负责的客户添加了新的跟进记录',
          type: 'followup',
          is_read: true,
          created_at: new Date(Date.now() - 86400000).toISOString(),
        },
        {
          id: 4,
          title: '系统通知',
          content: 'CRM系统将于本周六凌晨2点进行维护升级',
          type: 'system',
          is_read: true,
          created_at: new Date(Date.now() - 172800000).toISOString(),
        },
      ];

      const filtered = filter === 'unread' ? mockData.filter((n) => !n.is_read) : mockData;
      setNotifications(filtered);
    } catch (error: any) {
      Alert.alert('加载失败', error.message);
    } finally {
      setLoading(false);
    }
  };

  const handleRefresh = async () => {
    setRefreshing(true);
    await loadNotifications();
    setRefreshing(false);
  };

  const markAsRead = async (id: number) => {
    try {
      // TODO: 对接后端 /api/mobile/notification/{id}/read 接口
      setNotifications((prev) =>
        prev.map((n) => (n.id === id ? { ...n, is_read: true } : n))
      );
    } catch (error: any) {
      Alert.alert('操作失败', error.message);
    }
  };

  const markAllAsRead = async () => {
    try {
      // TODO: 对接后端 /api/mobile/notification/read-all 接口
      setNotifications((prev) => prev.map((n) => ({ ...n, is_read: true })));
      Alert.alert('成功', '已标记全部为已读');
    } catch (error: any) {
      Alert.alert('操作失败', error.message);
    }
  };

  const renderNotification = useCallback(
    ({ item }: { item: Notification }) => {
      const typeIcons: Record<string, string> = {
        opportunity: '💼',
        followup: '📝',
        contract: '📄',
        system: '🔔',
      };

      return (
        <TouchableOpacity
          style={[styles.notificationItem, !item.is_read && styles.unreadItem]}
          onPress={() => markAsRead(item.id)}
          activeOpacity={0.7}
        >
          <View style={styles.notificationIcon}>
            <Text style={styles.iconText}>{typeIcons[item.type] || '📢'}</Text>
          </View>
          <View style={styles.notificationContent}>
            <View style={styles.notificationHeader}>
              <Text style={styles.notificationTitle}>{item.title}</Text>
              {!item.is_read && <View style={styles.unreadDot} />}
            </View>
            <Text style={styles.notificationContent}>{item.content}</Text>
            <Text style={styles.notificationTime}>
              {formatRelativeTime(item.created_at)}
            </Text>
          </View>
        </TouchableOpacity>
      );
    },
    [markAsRead]
  );

  const unreadCount = notifications.filter((n) => !n.is_read).length;

  return (
    <View style={styles.container}>
      <View style={styles.header}>
        <View style={styles.filterTabs}>
          <TouchableOpacity
            style={[styles.tab, filter === 'all' && styles.activeTab]}
            onPress={() => setFilter('all')}
          >
            <Text style={[styles.tabText, filter === 'all' && styles.activeTabText]}>
              全部
            </Text>
          </TouchableOpacity>
          <TouchableOpacity
            style={[styles.tab, filter === 'unread' && styles.activeTab]}
            onPress={() => setFilter('unread')}
          >
            <Text style={[styles.tabText, filter === 'unread' && styles.activeTabText]}>
              未读 {unreadCount > 0 && `(${unreadCount})`}
            </Text>
          </TouchableOpacity>
        </View>

        {unreadCount > 0 && (
          <TouchableOpacity style={styles.markAllButton} onPress={markAllAsRead}>
            <Text style={styles.markAllText}>全部已读</Text>
          </TouchableOpacity>
        )}
      </View>

      {loading ? (
        <LoadingSpinner fullscreen text="加载中..." />
      ) : (
        <FlatList
          data={notifications}
          renderItem={renderNotification}
          keyExtractor={(item) => String(item.id)}
          contentContainerStyle={styles.listContent}
          ListEmptyComponent={
            <EmptyState icon="📭" title="暂无通知" description="当有新消息时会在这里显示" />
          }
          refreshControl={
            <RefreshControl
              refreshing={refreshing}
              onRefresh={handleRefresh}
              colors={[Theme.colors.primary]}
              tintColor={Theme.colors.primary}
            />
          }
        />
      )}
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
  filterTabs: {
    flexDirection: 'row',
    gap: Theme.spacing.md,
    marginBottom: Theme.spacing.sm,
  },
  tab: {
    paddingHorizontal: Theme.spacing.lg,
    paddingVertical: Theme.spacing.sm,
    borderRadius: Theme.borderRadius.full,
    backgroundColor: Theme.colors.background,
  },
  activeTab: {
    backgroundColor: Theme.colors.primary,
  },
  tabText: {
    fontSize: Theme.fontSize.sm,
    color: Theme.colors.textSecondary,
  },
  activeTabText: {
    color: '#fff',
    fontWeight: '600',
  },
  markAllButton: {
    alignSelf: 'flex-end',
    paddingHorizontal: Theme.spacing.md,
    paddingVertical: Theme.spacing.xs,
  },
  markAllText: {
    fontSize: Theme.fontSize.sm,
    color: Theme.colors.primary,
    fontWeight: '600',
  },
  listContent: {
    padding: Theme.spacing.md,
  },
  notificationItem: {
    flexDirection: 'row',
    backgroundColor: Theme.colors.surface,
    borderRadius: Theme.borderRadius.lg,
    padding: Theme.spacing.md,
    marginBottom: Theme.spacing.md,
    ...Theme.shadows.sm,
  },
  unreadItem: {
    borderLeftWidth: 4,
    borderLeftColor: Theme.colors.primary,
  },
  notificationIcon: {
    width: 40,
    height: 40,
    borderRadius: 20,
    backgroundColor: Theme.colors.background,
    justifyContent: 'center',
    alignItems: 'center',
    marginRight: Theme.spacing.md,
  },
  iconText: {
    fontSize: Theme.fontSize.lg,
  },
  notificationContent: {
    flex: 1,
  },
  notificationHeader: {
    flexDirection: 'row',
    alignItems: 'center',
    marginBottom: Theme.spacing.xs,
  },
  notificationTitle: {
    fontSize: Theme.fontSize.base,
    fontWeight: '600',
    color: Theme.colors.text,
  },
  unreadDot: {
    width: 8,
    height: 8,
    borderRadius: 4,
    backgroundColor: Theme.colors.primary,
    marginLeft: Theme.spacing.sm,
  },
  notificationContent: {
    fontSize: Theme.fontSize.sm,
    color: Theme.colors.textSecondary,
    lineHeight: 20,
    marginBottom: Theme.spacing.xs,
  },
  notificationTime: {
    fontSize: Theme.fontSize.xs,
    color: Theme.colors.textTertiary,
  },
});

export default NotificationScreen;
