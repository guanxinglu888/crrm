import React, { useEffect, useState } from 'react';
import {
  View,
  Text,
  StyleSheet,
  ScrollView,
  TouchableOpacity,
  RefreshControl,
} from 'react-native';
import { Theme } from '@/config/theme';
import { LoadingSpinner, EmptyState } from '@/components/common';
import client from '@/services/api/client';
import { formatCurrency } from '@/utils/formatters';

interface KPICardProps {
  icon: string;
  title: string;
  value: string | number;
  subtitle?: string;
  color: string;
  onPress?: () => void;
}

const KPICard: React.FC<KPICardProps> = ({ icon, title, value, subtitle, color, onPress }) => (
  <TouchableOpacity
    style={[styles.kpiCard, { borderLeftColor: color }]}
    onPress={onPress}
    activeOpacity={0.7}
  >
    <View style={styles.kpiHeader}>
      <Text style={styles.kpiIcon}>{icon}</Text>
      <Text style={styles.kpiTitle}>{title}</Text>
    </View>
    <Text style={[styles.kpiValue, { color }]}>{value}</Text>
    {subtitle && <Text style={styles.kpiSubtitle}>{subtitle}</Text>}
  </TouchableOpacity>
);

interface TaskItemProps {
  title: string;
  time: string;
  completed: boolean;
  onPress?: () => void;
}

const TaskItem: React.FC<TaskItemProps> = ({ title, time, completed, onPress }) => (
  <TouchableOpacity
    style={[styles.taskItem, completed && styles.taskCompleted]}
    onPress={onPress}
    activeOpacity={0.7}
  >
    <View style={styles.taskCheckbox}>
      {completed && <View style={styles.taskCheckmark} />}
    </View>
    <View style={styles.taskContent}>
      <Text style={[styles.taskTitle, completed && styles.taskCompletedText]}>{title}</Text>
      <Text style={styles.taskTime}>{time}</Text>
    </View>
  </TouchableOpacity>
);

export const HomeScreen: React.FC = () => {
  const [loading, setLoading] = useState(true);
  const [refreshing, setRefreshing] = useState(false);
  const [stats, setStats] = useState({
    todayNew: 0,
    monthTarget: 0,
    pendingTasks: 0,
    expiringContracts: 0,
  });
  const [tasks, setTasks] = useState<any[]>([]);

  useEffect(() => {
    loadDashboardData();
  }, []);

  const loadDashboardData = async () => {
    try {
      setLoading(true);
      // TODO: 对接后端 /api/mobile/dashboard/stats 接口
      // 模拟数据
      setStats({
        todayNew: 12,
        monthTarget: 85,
        pendingTasks: 8,
        expiringContracts: 3,
      });

      setTasks([
        { id: 1, title: '10:00 跟进张三-ABC公司', time: '09:00', completed: false },
        { id: 2, title: '14:00 提交报价单-XYZ', time: '13:30', completed: false },
        { id: 3, title: '16:00 团队周会', time: '15:00', completed: true },
        { id: 4, title: '18:00 合同签署-DEF', time: '17:00', completed: false },
      ]);
    } catch (error: any) {
      console.error('加载仪表盘数据失败:', error);
    } finally {
      setLoading(false);
    }
  };

  const handleRefresh = async () => {
    setRefreshing(true);
    await loadDashboardData();
    setRefreshing(false);
  };

  if (loading) {
    return <LoadingSpinner fullscreen text="加载中..." />;
  }

  return (
    <ScrollView
      style={styles.container}
      refreshControl={
        <RefreshControl
          refreshing={refreshing}
          onRefresh={handleRefresh}
          colors={[Theme.colors.primary]}
          tintColor={Theme.colors.primary}
        />
      }
    >
      <View style={styles.kpiGrid}>
        <KPICard
          icon="📊"
          title="今日新增"
          value={stats.todayNew}
          subtitle="↑ 23% 较昨日"
          color={Theme.colors.primary}
          onPress={() => {}}
        />
        <KPICard
          icon="💰"
          title="本月业绩"
          value={stats.monthTarget + '%'}
          subtitle="▲ 15% 较上月"
          color={Theme.colors.success}
          onPress={() => {}}
        />
        <KPICard
          icon="📋"
          title="待办跟进"
          value={stats.pendingTasks}
          subtitle="↓ 5% 较昨日"
          color={Theme.colors.warning}
          onPress={() => {}}
        />
        <KPICard
          icon="⚠️"
          title="即将到期"
          value={stats.expiringContracts}
          subtitle="→ 查看"
          color={Theme.colors.danger}
          onPress={() => {}}
        />
      </View>

      <View style={styles.section}>
        <View style={styles.sectionHeader}>
          <Text style={styles.sectionTitle}>📈 销售趋势</Text>
          <TouchableOpacity>
            <Text style={styles.viewMoreText}>查看详情 →</Text>
          </TouchableOpacity>
        </View>
        <View style={styles.chartPlaceholder}>
          <Text style={styles.chartIcon}>📈</Text>
          <Text style={styles.chartText}>本月销售趋势图</Text>
          <Text style={styles.chartHint}>（图表功能开发中）</Text>
        </View>
      </View>

      <View style={styles.section}>
        <Text style={styles.sectionTitle}>⚡ 快捷操作</Text>
        <View style={styles.quickActions}>
          <TouchableOpacity style={styles.quickActionItem}>
            <Text style={styles.quickActionIcon}>➕</Text>
            <Text style={styles.quickActionText}>新建客户</Text>
          </TouchableOpacity>
          <TouchableOpacity style={styles.quickActionItem}>
            <Text style={styles.quickActionIcon}>💼</Text>
            <Text style={styles.quickActionText}>新建商机</Text>
          </TouchableOpacity>
          <TouchableOpacity style={styles.quickActionItem}>
            <Text style={styles.quickActionIcon}>📞</Text>
            <Text style={styles.quickActionText}>添加跟进</Text>
          </TouchableOpacity>
          <TouchableOpacity style={styles.quickActionItem}>
            <Text style={styles.quickActionIcon}>📷</Text>
            <Text style={styles.quickActionText}>扫描名片</Text>
          </TouchableOpacity>
        </View>
      </View>

      <View style={styles.section}>
        <View style={styles.sectionHeader}>
          <Text style={styles.sectionTitle}>📋 今日待办 ({tasks.length})</Text>
          <TouchableOpacity>
            <Text style={styles.viewMoreText}>查看全部 →</Text>
          </TouchableOpacity>
        </View>

        {tasks.map((task) => (
          <TaskItem
            key={task.id}
            title={task.title}
            time={task.time}
            completed={task.completed}
          />
        ))}
      </View>
    </ScrollView>
  );
};

const styles = StyleSheet.create({
  container: {
    flex: 1,
    backgroundColor: Theme.colors.background,
  },
  kpiGrid: {
    flexDirection: 'row',
    flexWrap: 'wrap',
    padding: Theme.spacing.md,
    gap: Theme.spacing.md,
  },
  kpiCard: {
    flex: 1,
    minWidth: '45%',
    backgroundColor: Theme.colors.surface,
    borderRadius: Theme.borderRadius.lg,
    padding: Theme.spacing.md,
    borderLeftWidth: 4,
    ...Theme.shadows.sm,
  },
  kpiHeader: {
    flexDirection: 'row',
    alignItems: 'center',
    marginBottom: Theme.spacing.sm,
  },
  kpiIcon: {
    fontSize: Theme.fontSize.lg,
    marginRight: Theme.spacing.xs,
  },
  kpiTitle: {
    fontSize: Theme.fontSize.sm,
    color: Theme.colors.textSecondary,
  },
  kpiValue: {
    fontSize: Theme.fontSize.xxl,
    fontWeight: 'bold',
    marginBottom: Theme.spacing.xs,
  },
  kpiSubtitle: {
    fontSize: Theme.fontSize.xs,
    color: Theme.colors.textTertiary,
  },
  section: {
    backgroundColor: Theme.colors.surface,
    marginTop: Theme.spacing.md,
    padding: Theme.spacing.lg,
  },
  sectionHeader: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'center',
    marginBottom: Theme.spacing.md,
  },
  sectionTitle: {
    fontSize: Theme.fontSize.lg,
    fontWeight: '600',
    color: Theme.colors.text,
  },
  viewMoreText: {
    fontSize: Theme.fontSize.sm,
    color: Theme.colors.primary,
  },
  chartPlaceholder: {
    backgroundColor: Theme.colors.background,
    borderRadius: Theme.borderRadius.lg,
    padding: Theme.spacing.xxl,
    alignItems: 'center',
  },
  chartIcon: {
    fontSize: 48,
    marginBottom: Theme.spacing.md,
  },
  chartText: {
    fontSize: Theme.fontSize.base,
    fontWeight: '600',
    color: Theme.colors.text,
  },
  chartHint: {
    fontSize: Theme.fontSize.sm,
    color: Theme.colors.textTertiary,
    marginTop: Theme.spacing.xs,
  },
  quickActions: {
    flexDirection: 'row',
    flexWrap: 'wrap',
    gap: Theme.spacing.md,
  },
  quickActionItem: {
    flex: 1,
    minWidth: '20%',
    alignItems: 'center',
    padding: Theme.spacing.md,
    backgroundColor: Theme.colors.background,
    borderRadius: Theme.borderRadius.lg,
  },
  quickActionIcon: {
    fontSize: Theme.fontSize.xxl,
    marginBottom: Theme.spacing.xs,
  },
  quickActionText: {
    fontSize: Theme.fontSize.xs,
    color: Theme.colors.text,
    textAlign: 'center',
  },
  taskItem: {
    flexDirection: 'row',
    alignItems: 'center',
    paddingVertical: Theme.spacing.md,
    borderBottomWidth: 1,
    borderBottomColor: Theme.colors.divider,
  },
  taskCompleted: {
    opacity: 0.6,
  },
  taskCheckbox: {
    width: 20,
    height: 20,
    borderRadius: 4,
    borderWidth: 2,
    borderColor: Theme.colors.border,
    justifyContent: 'center',
    alignItems: 'center',
    marginRight: Theme.spacing.md,
  },
  taskCheckmark: {
    width: 12,
    height: 12,
    borderRadius: 2,
    backgroundColor: Theme.colors.primary,
  },
  taskContent: {
    flex: 1,
  },
  taskTitle: {
    fontSize: Theme.fontSize.base,
    color: Theme.colors.text,
    marginBottom: Theme.spacing.xs,
  },
  taskCompletedText: {
    textDecorationLine: 'line-through',
    color: Theme.colors.textTertiary,
  },
  taskTime: {
    fontSize: Theme.fontSize.xs,
    color: Theme.colors.textTertiary,
  },
});

export default HomeScreen;
