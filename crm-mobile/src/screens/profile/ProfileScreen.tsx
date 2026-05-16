import React from 'react';
import {
  View,
  Text,
  StyleSheet,
  ScrollView,
  TouchableOpacity,
  Alert,
  Linking,
} from 'react-native';
import { Theme } from '@/config/theme';
import { useAuthStore } from '@/store/useAuthStore';
import { useAuth } from '@/hooks/useAuth';

interface MenuItemProps {
  icon: string;
  title: string;
  subtitle?: string;
  onPress: () => void;
  showArrow?: boolean;
  danger?: boolean;
}

const MenuItem: React.FC<MenuItemProps> = ({
  icon,
  title,
  subtitle,
  onPress,
  showArrow = true,
  danger = false,
}) => (
  <TouchableOpacity style={styles.menuItem} onPress={onPress} activeOpacity={0.7}>
    <View style={styles.menuIcon}>
      <Text style={styles.iconText}>{icon}</Text>
    </View>
    <View style={styles.menuContent}>
      <Text style={[styles.menuTitle, danger && styles.dangerText]}>{title}</Text>
      {subtitle && <Text style={styles.menuSubtitle}>{subtitle}</Text>}
    </View>
    {showArrow && <Text style={styles.arrowText}>›</Text>}
  </TouchableOpacity>
);

export const ProfileScreen: React.FC = () => {
  const { user, logout } = useAuthStore();
  const { handleLogout } = useAuth();

  const handleLogoutPress = () => {
    Alert.alert('确认退出', '确定要退出登录吗？', [
      { text: '取消', style: 'cancel' },
      {
        text: '确定',
        style: 'destructive',
        onPress: handleLogout,
      },
    ]);
  };

  const handleNavigate = (screen: string) => {
    Alert.alert('提示', `${screen}功能开发中`);
  };

  return (
    <ScrollView style={styles.container}>
      {/* 用户信息区域 */}
      <View style={styles.profileHeader}>
        <View style={styles.avatarContainer}>
          <Text style={styles.avatarText}>
            {user?.name?.charAt(0).toUpperCase() || 'U'}
          </Text>
        </View>
        <View style={styles.userInfo}>
          <Text style={styles.userName}>{user?.name || '用户'}</Text>
          <Text style={styles.userRole}>{user?.role || '员工'}</Text>
          <Text style={styles.userDepartment}>
            {user?.department || '暂无部门'}
          </Text>
        </View>
      </View>

      {/* 统计卡片 */}
      <View style={styles.statsSection}>
        <View style={styles.statItem}>
          <Text style={styles.statValue}>128</Text>
          <Text style={styles.statLabel}>客户数</Text>
        </View>
        <View style={styles.statDivider} />
        <View style={styles.statItem}>
          <Text style={styles.statValue}>45</Text>
          <Text style={styles.statLabel}>商机数</Text>
        </View>
        <View style={styles.statDivider} />
        <View style={styles.statItem}>
          <Text style={styles.statValue}>32</Text>
          <Text style={styles.statLabel}>合同数</Text>
        </View>
      </View>

      {/* 菜单区域 */}
      <View style={styles.menuSection}>
        <Text style={styles.sectionTitle}>个人中心</Text>
        <MenuItem
          icon="👤"
          title="个人资料"
          subtitle="编辑个人信息"
          onPress={() => handleNavigate('个人资料')}
        />
        <MenuItem
          icon="🔐"
          title="修改密码"
          subtitle="修改登录密码"
          onPress={() => handleNavigate('修改密码')}
        />
        <MenuItem
          icon="🔔"
          title="消息通知"
          subtitle="设置通知偏好"
          onPress={() => handleNavigate('消息通知')}
        />
      </View>

      <View style={styles.menuSection}>
        <Text style={styles.sectionTitle}>系统设置</Text>
        <MenuItem
          icon="📱"
          title="设备设置"
          subtitle="管理当前设备"
          onPress={() => handleNavigate('设备设置')}
        />
        <MenuItem
          icon="🔒"
          title="隐私政策"
          onPress={() => handleNavigate('隐私政策')}
        />
        <MenuItem
          icon="📋"
          title="使用条款"
          onPress={() => handleNavigate('使用条款')}
        />
        <MenuItem
          icon="❓"
          title="帮助与反馈"
          subtitle="常见问题与反馈"
          onPress={() => handleNavigate('帮助与反馈')}
        />
      </View>

      <View style={styles.menuSection}>
        <MenuItem
          icon="ℹ️"
          title="关于我们"
          subtitle={`版本 1.0.0`}
          onPress={() => handleNavigate('关于我们')}
        />
      </View>

      <View style={styles.logoutSection}>
        <MenuItem
          icon="🚪"
          title="退出登录"
          onPress={handleLogoutPress}
          showArrow={false}
          danger
        />
      </View>

      {/* 底部信息 */}
      <View style={styles.footer}>
        <Text style={styles.footerText}>CRM Mobile v1.0.0</Text>
        <Text style={styles.copyright}>© 2024 CRM System</Text>
      </View>
    </ScrollView>
  );
};

const styles = StyleSheet.create({
  container: {
    flex: 1,
    backgroundColor: Theme.colors.background,
  },
  profileHeader: {
    flexDirection: 'row',
    alignItems: 'center',
    padding: Theme.spacing.lg,
    backgroundColor: Theme.colors.surface,
    marginBottom: Theme.spacing.md,
  },
  avatarContainer: {
    width: 72,
    height: 72,
    borderRadius: 36,
    backgroundColor: Theme.colors.primary,
    justifyContent: 'center',
    alignItems: 'center',
    marginRight: Theme.spacing.lg,
  },
  avatarText: {
    fontSize: Theme.fontSize.xxxl,
    fontWeight: 'bold',
    color: '#fff',
  },
  userInfo: {
    flex: 1,
  },
  userName: {
    fontSize: Theme.fontSize.xl,
    fontWeight: '600',
    color: Theme.colors.text,
    marginBottom: Theme.spacing.xs,
  },
  userRole: {
    fontSize: Theme.fontSize.base,
    color: Theme.colors.primary,
    marginBottom: Theme.spacing.xs,
  },
  userDepartment: {
    fontSize: Theme.fontSize.sm,
    color: Theme.colors.textSecondary,
  },
  statsSection: {
    flexDirection: 'row',
    backgroundColor: Theme.colors.surface,
    paddingVertical: Theme.spacing.lg,
    marginBottom: Theme.spacing.md,
  },
  statItem: {
    flex: 1,
    alignItems: 'center',
  },
  statValue: {
    fontSize: Theme.fontSize.xxl,
    fontWeight: 'bold',
    color: Theme.colors.primary,
    marginBottom: Theme.spacing.xs,
  },
  statLabel: {
    fontSize: Theme.fontSize.sm,
    color: Theme.colors.textSecondary,
  },
  statDivider: {
    width: 1,
    backgroundColor: Theme.colors.divider,
  },
  menuSection: {
    backgroundColor: Theme.colors.surface,
    marginBottom: Theme.spacing.md,
  },
  sectionTitle: {
    fontSize: Theme.fontSize.sm,
    fontWeight: '600',
    color: Theme.colors.textSecondary,
    paddingHorizontal: Theme.spacing.lg,
    paddingVertical: Theme.spacing.md,
  },
  menuItem: {
    flexDirection: 'row',
    alignItems: 'center',
    paddingVertical: Theme.spacing.md,
    paddingHorizontal: Theme.spacing.lg,
    borderTopWidth: 1,
    borderTopColor: Theme.colors.divider,
  },
  menuIcon: {
    marginRight: Theme.spacing.md,
  },
  iconText: {
    fontSize: Theme.fontSize.xl,
  },
  menuContent: {
    flex: 1,
  },
  menuTitle: {
    fontSize: Theme.fontSize.base,
    color: Theme.colors.text,
  },
  menuSubtitle: {
    fontSize: Theme.fontSize.sm,
    color: Theme.colors.textTertiary,
    marginTop: Theme.spacing.xs,
  },
  dangerText: {
    color: Theme.colors.danger,
  },
  arrowText: {
    fontSize: Theme.fontSize.xxl,
    color: Theme.colors.textTertiary,
  },
  logoutSection: {
    marginBottom: Theme.spacing.lg,
  },
  footer: {
    padding: Theme.spacing.lg,
    alignItems: 'center',
  },
  footerText: {
    fontSize: Theme.fontSize.sm,
    color: Theme.colors.textTertiary,
    marginBottom: Theme.spacing.xs,
  },
  copyright: {
    fontSize: Theme.fontSize.xs,
    color: Theme.colors.textTertiary,
  },
});

export default ProfileScreen;
