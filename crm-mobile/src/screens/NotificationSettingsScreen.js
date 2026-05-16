import React, {useState, useEffect} from 'react';
import {
  View,
  Text,
  StyleSheet,
  ScrollView,
  SafeAreaView,
  Switch,
  TouchableOpacity,
  Alert,
  Platform,
} from 'react-native';
import Icon from 'react-native-vector-icons/MaterialIcons';
import pushNotificationService from '../services/PushNotificationService';
import {NotificationService} from '../services';
import {Colors, FontSize, Spacing, BorderRadius} from '../theme';
import {Button, LoadingSpinner} from '../components';

const NotificationSettingsScreen = ({navigation}) => {
  const [loading, setLoading] = useState(true);
  const [pushEnabled, setPushEnabled] = useState(false);
  const [permissionStatus, setPermissionStatus] = useState(null);
  const [channels, setChannels] = useState([]);
  const [notificationsEnabled, setNotificationsEnabled] = useState({
    system: true,
    workflow: true,
    reminder: true,
    todo: true,
  });

  useEffect(() => {
    loadSettings();
  }, []);

  const loadSettings = async () => {
    try {
      setLoading(true);

      // 检查 FCM 权限
      const permission = await pushNotificationService.checkPermission();
      setPushEnabled(permission.enabled);
      setPermissionStatus(permission);

      // 获取推送配置
      const configResponse = await NotificationService.getUnreadCount();
      // 这里应该调用 /api/push/config 接口

      // 模拟频道数据
      setChannels([
        {
          id: 'crm_notifications',
          name: 'CRM 系统通知',
          description: '审批、任务等业务通知',
          icon: 'campaign',
        },
        {
          id: 'reminders',
          name: '日程提醒',
          description: '续费、回访等提醒',
          icon: 'notifications-active',
        },
        {
          id: 'system',
          name: '系统消息',
          description: '系统公告和更新',
          icon: 'info',
        },
      ]);
    } catch (error) {
      console.error('加载通知设置失败:', error);
    } finally {
      setLoading(false);
    }
  };

  const handleTogglePush = async (value) => {
    if (value) {
      // 尝试启用推送通知
      const success = await pushNotificationService.initialize();

      if (success) {
        setPushEnabled(true);
        const permission = await pushNotificationService.checkPermission();
        setPermissionStatus(permission);
      } else {
        Alert.alert(
          '权限请求失败',
          '无法获取通知权限。请在系统设置中手动开启。',
          [
            {text: '取消', style: 'cancel'},
            {
              text: '去设置',
              onPress: () => pushNotificationService.openSettings(),
            },
          ]
        );
      }
    } else {
      // 禁用推送（不注销设备，仅标记）
      setPushEnabled(false);
    }
  };

  const handleToggleChannel = (channelId) => {
    // 切换频道开关状态
    console.log(`切换频道: ${channelId}`);
  };

  const handleTestNotification = async () => {
    if (!pushEnabled) {
      Alert.alert('提示', '请先开启推送通知功能');
      return;
    }

    try {
      Alert.alert(
        '发送测试通知',
        '确定要发送一条测试通知吗？',
        [
          {text: '取消', style: 'cancel'},
          {
            text: '确定',
            onPress: async () => {
              // 调用后端接口发送测试通知
              Alert.alert('测试通知已发送', '请查看是否收到推送消息');
            },
          },
        ]
      );
    } catch (error) {
      Alert.alert('错误', '发送测试通知失败');
    }
  };

  const renderChannelItem = (channel) => (
    <View key={channel.id} style={styles.channelItem}>
      <View style={styles.channelInfo}>
        <View style={styles.channelIcon}>
          <Icon name={channel.icon} size={22} color={Colors.primary} />
        </View>
        <View>
          <Text style={styles.channelName}>{channel.name}</Text>
          <Text style={styles.channelDesc}>{channel.description}</Text>
        </View>
      </View>

      <Switch
        value={pushEnabled}
        onValueChange={() => handleToggleChannel(channel.id)}
        trackColor={{false: Colors.borderLight, true: Colors.primaryLight}}
        thumbColor={pushEnabled ? Colors.primary : '#f4f3f4'}
      />
    </View>
  );

  if (loading) {
    return <LoadingSpinner />;
  }

  return (
    <SafeAreaView style={styles.container}>
      <ScrollView style={styles.scrollView} showsVerticalScrollIndicator={false}>
        {/* 主开关 */}
        <View style={styles.mainToggleCard}>
          <View style={styles.mainToggleHeader}>
            <View style={[styles.mainToggleIcon, {backgroundColor: '#ecf5ff'}]}>
              <Icon name="notifications" size={28} color={Colors.primary} />
            </View>
            <View style={styles.mainToggleText}>
              <Text style={styles.mainToggleTitle}>推送通知</Text>
              <Text style={styles.mainToggleSubTitle}>
                {permissionStatus
                  ? `权限状态: ${permissionStatus.statusName}`
                  : '未检测'}
              </Text>
            </View>
          </View>

          <Switch
            value={pushEnabled}
            onValueChange={handleTogglePush}
            trackColor={{false: Colors.borderLight, true: Colors.primaryLight}}
            thumbColor={pushEnabled ? Colors.primary : '#f4f3f4'}
          />
        </View>

        {/* 状态信息 */}
        {!pushEnabled && (
          <TouchableOpacity
            style={styles.enablePrompt}
            onPress={() => handleTogglePush(true)}>
            <Icon name="add-circle-outline" size={20} color={Colors.primary} />
            <Text style={styles.enablePromptText}>
              开启推送通知以接收重要业务提醒
            </Text>
          </TouchableOpacity>
        )}

        {/* 通知频道 */}
        <View style={styles.section}>
          <Text style={styles.sectionTitle}>通知类型</Text>
          <Text style={styles.sectionDesc}>选择您希望接收的通知类型</Text>

          <View style={styles.channelList}>{channels.map(renderChannelItem)}</View>
        </View>

        {/* 测试按钮 */}
        {pushEnabled && (
          <View style={styles.testSection}>
            <Button
              title="发送测试通知"
              variant="outline"
              onPress={handleTestNotification}
              icon="send"
            />
          </View>
        )}

        {/* 使用说明 */}
        <View style={styles.helpSection}>
          <Text style={styles.helpTitle}>使用说明</Text>

          <View style={styles.helpItem}>
            <Icon
              name="check-circle"
              size={18}
              color={Colors.secondary}
            />
            <Text style={styles.helpText}>
              开启后可接收审批、任务、续费等重要提醒
            </Text>
          </View>

          <View style={styles.helpItem}>
            <Icon
              name="check-circle"
              size={18}
              color={Colors.secondary}
            />
            <Text style={styles.helpText}>
              可在系统设置中自定义通知铃声和振动模式
            </Text>
          </View>

          <View style={styles.helpItem}>
            <Icon
              name="info"
              size={18}
              color={Colors.warning}
            />
            <Text style={styles.helpText}>
              请保持应用后台运行以确保及时接收通知
            </Text>
          </View>
        </View>
      </ScrollView>
    </SafeAreaView>
  );
};

const styles = StyleSheet.create({
  container: {
    flex: 1,
    backgroundColor: Colors.background,
  },
  scrollView: {
    flex: 1,
  },
  mainToggleCard: {
    backgroundColor: '#fff',
    margin: Spacing.md,
    padding: Spacing.lg,
    borderRadius: BorderRadius.lg,
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'center',
    elevation: 2,
    shadowColor: '#000',
    shadowOffset: {width: 0, height: 2},
    shadowOpacity: 0.08,
    shadowRadius: 4,
  },
  mainToggleHeader: {
    flexDirection: 'row',
    alignItems: 'center',
    flex: 1,
    marginRight: Spacing.md,
  },
  mainToggleIcon: {
    width: 52,
    height: 52,
    borderRadius: 26,
    justifyContent: 'center',
    alignItems: 'center',
    marginRight: Spacing.md,
  },
  mainToggleText: {
    flex: 1,
  },
  mainToggleTitle: {
    fontSize: FontSize.xl,
    fontWeight: '700',
    color: Colors.textPrimary,
    marginBottom: 4,
  },
  mainToggleSubTitle: {
    fontSize: FontSize.sm,
    color: Colors.textSecondary,
  },
  enablePrompt: {
    flexDirection: 'row',
    alignItems: 'center',
    marginHorizontal: Spacing.lg,
    marginTop: Spacing.sm,
    paddingVertical: Spacing.md,
    paddingHorizontal: Spacing.lg,
    backgroundColor: '#ecf5ff',
    borderRadius: BorderRadius.md,
  },
  enablePromptText: {
    marginLeft: Spacing.sm,
    fontSize: FontSize.sm,
    color: Colors.primary,
    fontWeight: '500',
  },
  section: {
    backgroundColor: '#fff',
    margin: Spacing.md,
    marginTop: 0,
    padding: Spacing.lg,
    borderRadius: BorderRadius.lg,
  },
  sectionTitle: {
    fontSize: FontSize.lg,
    fontWeight: '600',
    color: Colors.textPrimary,
    marginBottom: Spacing.xs,
  },
  sectionDesc: {
    fontSize: FontSize.sm,
    color: Colors.textSecondary,
    marginBottom: Spacing.lg,
  },
  channelList: {
    borderWidth: 1,
    borderColor: Colors.borderLight,
    borderRadius: BorderRadius.md,
  },
  channelItem: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'center',
    paddingVertical: Spacing.md,
    paddingHorizontal: Spacing.lg,
    borderBottomWidth: 1,
    borderBottomColor: Colors.borderLight,
  },
  channelInfo: {
    flexDirection: 'row',
    alignItems: 'center',
    flex: 1,
  },
  channelIcon: {
    width: 40,
    height: 40,
    borderRadius: 20,
    backgroundColor: Colors.primaryLight,
    justifyContent: 'center',
    alignItems: 'center',
    marginRight: Spacing.md,
  },
  channelName: {
    fontSize: FontSize.md,
    fontWeight: '500',
    color: Colors.textPrimary,
    marginBottom: 2,
  },
  channelDesc: {
    fontSize: FontSize.xs,
    color: Colors.textSecondary,
  },
  testSection: {
    marginHorizontal: Spacing.lg,
    marginTop: Spacing.md,
  },
  helpSection: {
    backgroundColor: '#fff',
    margin: Spacing.md,
    marginTop: 0,
    padding: Spacing.lg,
    borderRadius: BorderRadius.lg,
  },
  helpTitle: {
    fontSize: FontSize.md,
    fontWeight: '600',
    color: Colors.textPrimary,
    marginBottom: Spacing.md,
  },
  helpItem: {
    flexDirection: 'row',
    alignItems: 'flex-start',
    marginBottom: Spacing.sm,
  },
  helpText: {
    flex: 1,
    marginLeft: Spacing.sm,
    fontSize: FontSize.sm,
    color: Colors.textSecondary,
    lineHeight: 20,
  },
});

export default NotificationSettingsScreen;
