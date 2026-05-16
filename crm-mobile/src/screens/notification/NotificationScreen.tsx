import React, { useState, useEffect } from 'react';
import {
  View,
  Text,
  StyleSheet,
  ScrollView,
  TouchableOpacity,
  RefreshControl,
  Alert,
} from 'react-native';
import { Theme } from '@/config/theme';
import { LoadingSpinner, EmptyState } from '@/components/common';
import { formatRelativeTime } from '@/utils/formatters';

interface Notification {
  id: number;
  title: string;
  content: string;
  type: 'system' | 'reminder' | 'task' | 'followup';
  read: boolean;
  created_at: string;
  related_id?: number;
  related_type?: string;
}

interface NotificationSection {
  title: string;
  data: Notification[];
}

export const NotificationScreen: React.FC = () => {
  const [loading, setLoading] = useState(true);
  const [refreshing, setRefreshing] = useState(false);
  const [notifications, setNotifications] = useState<NotificationSection[]>([]);

  useEffect(() => {
    loadNotifications();
  }, []);

  const loadNotifications = async () => {
    try {
      setLoading(true);
      // TODO: 对接后端接口
      // 模拟数据
      const todayNotifs: Notification[] = [
        {
          id: 1,
          title: '任务提醒',
          content: '10:00 跟进张三-ABC公司',
          type: 'reminder',
          read: false,
          created_at: new Date(Date.now() - 3600000).toISOString(),
        },
        {
          id: 2,
          title: '商机更新',
          content: 'XYZ公司商机已更新为谈判阶段',
          type: 'task',
          read: false,
          created_at: new Date(Date.now() - 7200000).toISOString(),
        },
      ];

      const yesterdayNotifs: Notification[] = [
        {
          id: 3,
          title: '合同签署',
          content: 'DEF公司合同已完成签署',
          type: 'system',
          read: true,
          created_at: new Date(Date.now() - 86400000).toISOString(),
        },
        {
          id: 4,
          title: '跟进记录',
          content: '你有一条未完成的跟进记录',
          type: 'followup',
          read: true,
          created_at: new Date(Date.now() - 90000000).toISOString(),
        },
      ];

      setNotifications([
        { title: '今天', data: todayNotifs },
        { title: '昨天', data: yesterdayNotifs },
      ]);
    } catch (error) {
      console.error('加载通知失败:', error);
    } finally {
      setLoading(false);
    }
  };

  const handleRefresh = async () => {
    setRefreshing(true);
    await loadNotifications();
    setRefreshing(false);
  };

  const handleNotificationPress = (notification: Notification) => {
    // 标记已读
    if (!notification.read) {
      markAsRead(notification.id);
    }
    Alert.alert('通知详情', notification.content);
  };

  const markAsRead = async (id: number) => {
    try {
      // TODO: 调用后端标记已读
      setNotifications((prev) =>
        prev.map((section) => ({
          ...section,
          data: section.data.map((item) =>
            item.id === id ? { ...item, read: true } : item
          ),
        }))
      );
    } catch (error) {
      console.error('标记已读失败:', error);
    }
  };

  const markAllAsRead = async () => {
    try {
      // TODO: 调用后端
      setNotifications((prev) =>
        prev.map((section) => ({
          ...section,
          data: section.data.map((item) => ({ ...item, read: true })),
        }))
      );
      Alert.alert('成功', '所有通知已标记为已读');
    } catch (error) {
      console.error('批量标记失败:', error);
    }
  };

  const getIconForType = (type: string) => {
    const icons: Record<string, string> = {
      system: '🔔',
      reminder: '⏰',
      task: '📋',
      followup: '📞',
    };
    return icons[type] || '📢';
  };

  if (loading) {
    return <LoadingSpinner fullscreen text="加载中..." />;
  }

  const totalUnread = notifications.reduce(
    (acc, section) => acc + section.data.filter((n) => !n.read).length,
    0
  );

  return (
    <View style={styles.container}>
      <View style={styles.header}>
        <Text style={styles.headerTitle}>消息通知</Text>
        {totalUnread > 0 && (
          <TouchableOpacity style={styles.markAllButton} onPress={markAllAsRead}>
            <Text style={styles.markAllText}>全部已读</Text>
          </TouchableOpacity>
        )}
      </View>

      {notifications.length === 0 ? (
        <EmptyState
          icon="🔔"
          title="暂无通知"
          description="暂时没有新的消息通知"
        />
      ) : (
        <ScrollView
          style={styles.content}
          refreshControl={
            <RefreshControl
              refreshing={refreshing}
              onRefresh={handleRefresh}
              colors={[Theme.colors.primary]}
              tintColor={Theme.colors.primary}
            />
          }
        >
          {notifications.map((section, sectionIndex) => (
            <View key={sectionIndex}>
              <View style={styles.sectionHeader}>
                <Text style={styles.sectionTitle}>{section.title}</Text>
              </View>
              {section.data.map((notification) => (
                <TouchableOpacity
                  key={notification.id}
                  style={[
                    styles.notificationItem,
                    !notification.read && styles.unreadItem,
                  ]}
                  onPress={() => handleNotificationPress(notification)}
                >
                  <View style={styles.notificationIcon}>
                    <Text style={styles.iconText}>
                      {getIconForType(notification.type)}
                    </Text>
                  </View>
                  <View style={styles.notificationContent}>
                    <Text style={styles.notificationTitle}>{notification.title}</Text>
                    <Text style={styles.notificationText}>{notification.content}</Text>
                    <Text style={styles.notificationTime}>
                      {formatRelativeTime(notification.created_at)}
                    </Text>
                  </View>
                  {!notification.read && <View style={styles.unreadDot} />}
                </TouchableOpacity>
              ))}
            </View>
          ))}
        </ScrollView>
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
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'center',
    padding: Theme.spacing.lg,
    backgroundColor: Theme.colors.surface,
    borderBottomWidth: 1,
    borderBottomColor: Theme.colors.divider,
  },
  headerTitle: {
    fontSize: Theme.fontSize.lg,
    fontWeight: '600',
    color: Theme.colors.text,
  },
  markAllButton: {
    padding: Theme.spacing.xs,
  },
  markAllText: {
    fontSize: Theme.fontSize.sm,
    color: Theme.colors.primary,
  },
  content: {
    flex: 1,
  },
  sectionHeader: {
    paddingHorizontal: Theme.spacing.lg,
    paddingVertical: Theme.spacing.md,
    backgroundColor: Theme.colors.background,
  },
  sectionTitle: {
    fontSize: Theme.fontSize.sm,
    fontWeight: '600',
    color: Theme.colors.textSecondary,
  },
  notificationItem: {
    flexDirection: 'row',
    padding: Theme.spacing.lg,
    backgroundColor: Theme.colors.surface,
    borderBottomWidth: 1,
    borderBottomColor: Theme.colors.divider,
  },
  unreadItem: {
    backgroundColor: '#f0f9ff',
  },
  notificationIcon: {
    marginRight: Theme.spacing.md,
    marginTop: Theme.spacing.xs,
  },
  iconText: {
    fontSize: Theme.fontSize.xxl,
  },
  notificationContent: {
    flex: 1,
  },
  notificationTitle: {
    fontSize: Theme.fontSize.base,
    fontWeight: '500',
    color: Theme.colors.text,
    marginBottom: Theme.spacing.xs,
  },
  notificationText: {
    fontSize: Theme.fontSize.sm,
    color: Theme.colors.textSecondary,
    marginBottom: Theme.spacing.xs,
  },
  notificationTime: {
    fontSize: Theme.fontSize.xs,
    color: Theme.colors.textTertiary,
  },
  unreadDot: {
    width: 8,
    height: 8,
    borderRadius: 4,
    backgroundColor: Theme.colors.primary,
    marginLeft: Theme.spacing.sm,
    marginTop: Theme.spacing.md,
  },
});

export default NotificationScreen;
