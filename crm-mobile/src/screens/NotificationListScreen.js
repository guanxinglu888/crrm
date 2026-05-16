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
import {NotificationService} from '../services';
import AsyncStorage from '@react-native-async-storage/async-storage';
import {Colors, FontSize, Spacing, BorderRadius} from '../theme';
import {Button, LoadingSpinner, EmptyState} from '../components';

const {width} = Dimensions.get('window');

const NotificationListScreen = ({navigation}) => {
  const [notifications, setNotifications] = useState([]);
  const [unreadCount, setUnreadCount] = useState(0);
  const [loading, setLoading] = useState(true);
  const [refreshing, setRefreshing] = useState(false);

  useEffect(() => {
    loadNotifications();
    loadUnreadCount();
  }, []);

  const loadNotifications = async () => {
    try {
      setLoading(true);
      const response = await NotificationService.getNotificationList({
        page: 1,
        size: 20,
      });

      if (response && (response.success || response.code === 200)) {
        setNotifications(response.data?.items || []);
      }
    } catch (error) {
      console.error('获取消息列表失败:', error);
    } finally {
      setLoading(false);
      setRefreshing(false);
    }
  };

  const loadUnreadCount = async () => {
    try {
      const response = await NotificationService.getUnreadCount();
      if (response && (response.success || response.code === 200)) {
        setUnreadCount(response.data?.count || 0);
      }
    } catch (error) {
      console.error('获取未读数失败:', error);
    }
  };

  const onRefresh = useCallback(() => {
    setRefreshing(true);
    loadNotifications();
    loadUnreadCount();
  }, []);

  const handleMarkAsRead = async (notificationId) => {
    try {
      await NotificationService.markAsRead(notificationId);
      setNotifications((prev) =>
        prev.map((item) =>
          item.id === notificationId ? {...item, is_read: 1} : item
        )
      );
      setUnreadCount((prev) => Math.max(0, prev - 1));
    } catch (error) {
      console.error('标记已读失败:', error);
    }
  };

  const handleMarkAllAsRead = async () => {
    try {
      Alert.alert(
        '全部已读',
        '确定将所有消息标记为已读吗？',
        [
          {text: '取消', style: 'cancel'},
          {
            text: '确定',
            onPress: async () => {
              await NotificationService.markAllAsRead();
              setNotifications((prev) =>
                prev.map((item) => ({...item, is_read: 1}))
              );
              setUnreadCount(0);
            },
          },
        ]
      );
    } catch (error) {
      console.error('操作失败:', error);
    }
  };

  const handleDelete = async (notificationId) => {
    try {
      Alert.alert(
        '删除消息',
        '确定删除该消息吗？',
        [
          {text: '取消', style: 'cancel'},
          {
            text: '删除',
            style: 'destructive',
            onPress: async () => {
              await NotificationService.deleteNotification(notificationId);
              setNotifications((prev) =>
                prev.filter((item) => item.id !== notificationId)
              );
            },
          },
        ]
      );
    } catch (error) {
      console.error('删除失败:', error);
    }
  };

  const handlePressNotification = async (item) => {
    if (!item.is_read) {
      await handleMarkAsRead(item.id);
    }

    if (item.related_type && item.related_id) {
      navigation.navigate(getRouteName(item.related_type), {
        id: item.related_id,
      });
    }
  };

  const getRouteName = (type) => {
    const routeMap = {
      customer: 'CustomerDetail',
      opportunity: 'OpportunityList',
      contract: 'ContractList',
      task: 'TaskList',
      lead: 'LeadList',
      approval: 'ApprovalList',
    };
    return routeMap[type] || 'Home';
  };

  const renderNotificationItem = ({item}) => {
    const isUnread = !item.is_read;
    const config = getNotificationConfig(item.notification_type);

    return (
      <TouchableOpacity
        style={[styles.notificationCard, isUnread && styles.unreadCard]}
        onPress={() => handlePressNotification(item)}
        activeOpacity={0.7}>
        <View
          style={[styles.iconContainer, {backgroundColor: config.bgColor}]}>
          <Icon name={config.icon} size={22} color={config.color} />
        </View>

        <View style={styles.content}>
          <View style={styles.header}>
            <Text
              style={[styles.title, isUnread && styles.unreadTitle]}
              numberOfLines={1}>
              {item.title}
            </Text>
            <Text style={styles.time}>
              {formatRelativeTime(item.create_time)}
            </Text>
          </View>

          <Text style={styles.contentText} numberOfLines={2}>
            {item.content}
          </Text>

          <View style={styles.footer}>
            <View style={[styles.typeBadge, {backgroundColor: config.bgColor}]}>
              <Text style={[styles.typeText, {color: config.color}]}>
                {config.label}
              </Text>
            </View>

            {isUnread && <View style={styles.unreadDot} />}
          </View>
        </View>

        <TouchableOpacity
          style={styles.moreBtn}
          onPress={() => showMoreOptions(item.id)}>
          <Icon name="more-vert" size={20} color={Colors.textSecondary} />
        </TouchableOpacity>
      </TouchableOpacity>
    );
  };

  const getNotificationConfig = (type) => {
    const configMap = {
      system: {
        icon: 'campaign',
        color: '#909399',
        bgColor: '#f4f4f5',
        label: '系统通知',
      },
      workflow: {
        icon: 'assignment-turned-in',
        color: '#e6a23c',
        bgColor: '#fdf6ec',
        label: '流程通知',
      },
      reminder: {
        icon: 'notifications-active',
        color: '#f56c6c',
        bgColor: '#fef0f0',
        label: '日程提醒',
      },
      todo: {
        icon: 'check-circle-outline',
        color: '#409eff',
        bgColor: '#ecf5ff',
        label: '待办事项',
      },
    };
    return configMap[type] || configMap.system;
  };

  const showMoreOptions = (notificationId) => {
    Alert.alert(
      '操作选项',
      null,
      [
        {
          text: '标记已读',
          onPress: () => handleMarkAsRead(notificationId),
        },
        {
          text: '删除消息',
          style: 'destructive',
          onPress: () => handleDelete(notificationId),
        },
        {text: '取消', style: 'cancel'},
      ]
    );
  };

  return (
    <SafeAreaView style={styles.container}>
      <View style={styles.header}>
        <Text style={styles.headerTitle}>消息通知</Text>
        {unreadCount > 0 && (
          <TouchableOpacity
            style={styles.markAllBtn}
            onPress={handleMarkAllAsRead}>
            <Text style={styles.markAllText}>全部已读</Text>
          </TouchableOpacity>
        )}
      </View>

      {loading ? (
        <LoadingSpinner />
      ) : (
        <FlatList
          data={notifications}
          renderItem={renderNotificationItem}
          keyExtractor={(item) => String(item.id)}
          contentContainerStyle={styles.listContent}
          refreshControl={
            <RefreshControl refreshing={refreshing} onRefresh={onRefresh} />
          }
          ListEmptyComponent={
            <EmptyState
              icon="notifications-none"
              text="暂无消息通知"
            />
          }
        />
      )}
    </SafeAreaView>
  );
};

const formatRelativeTime = (dateStr) => {
  if (!dateStr) return '';

  const date = new Date(dateStr);
  const now = new Date();
  const diff = now.getTime() - date.getTime();

  const minutes = Math.floor(diff / 60000);
  const hours = Math.floor(diff / 3600000);
  const days = Math.floor(diff / 86400000);

  if (minutes < 1) return '刚刚';
  if (minutes < 60) return `${minutes}分钟前`;
  if (hours < 24) return `${hours}小时前`;
  if (days < 7) return `${days}天前`;

  return `${date.getMonth() + 1}/${date.getDate()}`;
};

const styles = StyleSheet.create({
  container: {
    flex: 1,
    backgroundColor: Colors.background,
  },
  header: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'center',
    paddingHorizontal: Spacing.lg,
    paddingVertical: Spacing.md,
    backgroundColor: '#fff',
    borderBottomWidth: 1,
    borderBottomColor: Colors.borderLight,
  },
  headerTitle: {
    fontSize: FontSize.xl,
    fontWeight: '700',
    color: Colors.textPrimary,
  },
  markAllBtn: {
    paddingHorizontal: Spacing.md,
    paddingVertical: Spacing.xs,
    backgroundColor: Colors.primaryLight,
    borderRadius: BorderRadius.sm,
  },
  markAllText: {
    fontSize: FontSize.sm,
    color: Colors.primary,
    fontWeight: '600',
  },
  listContent: {
    padding: Spacing.md,
    paddingBottom: 100,
  },
  notificationCard: {
    flexDirection: 'row',
    backgroundColor: '#fff',
    padding: Spacing.lg,
    marginBottom: Spacing.sm,
    borderRadius: BorderRadius.lg,
    elevation: 1,
    shadowColor: '#000',
    shadowOffset: {width: 0, height: 1},
    shadowOpacity: 0.06,
    shadowRadius: 2,
  },
  unreadCard: {
    borderLeftWidth: 3,
    borderLeftColor: Colors.primary,
  },
  iconContainer: {
    width: 44,
    height: 44,
    borderRadius: 22,
    justifyContent: 'center',
    alignItems: 'center',
    marginRight: Spacing.md,
  },
  content: {
    flex: 1,
  },
  header: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'center',
    marginBottom: Spacing.xs,
  },
  title: {
    fontSize: FontSize.md,
    fontWeight: '600',
    color: Colors.textPrimary,
    flex: 1,
    marginRight: Spacing.sm,
  },
  unreadTitle: {
    color: Colors.textPrimary,
    fontWeight: '700',
  },
  time: {
    fontSize: FontSize.xs,
    color: Colors.textPlaceholder,
  },
  contentText: {
    fontSize: FontSize.sm,
    color: Colors.textSecondary,
    lineHeight: 20,
    marginBottom: Spacing.sm,
  },
  footer: {
    flexDirection: 'row',
    alignItems: 'center',
    justifyContent: 'space-between',
  },
  typeBadge: {
    paddingHorizontal: Spacing.sm,
    paddingVertical: 2,
    borderRadius: BorderRadius.sm,
  },
  typeText: {
    fontSize: FontSize.xs,
    fontWeight: '500',
  },
  unreadDot: {
    width: 8,
    height: 8,
    borderRadius: 4,
    backgroundColor: Colors.danger,
  },
  moreBtn: {
    padding: Spacing.xs,
    marginLeft: Spacing.xs,
  },
});

export default NotificationListScreen;
