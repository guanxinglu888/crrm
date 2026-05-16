import React, { useEffect, useState } from 'react';
import {
  View,
  Text,
  StyleSheet,
  ScrollView,
  TouchableOpacity,
  ActivityIndicator,
  Alert,
} from 'react-native';
import { useRoute } from '@react-navigation/native';
import { Theme } from '@/config/theme';
import { LoadingSpinner, EmptyState } from '@/components/common';
import { useDeliveryStore } from '@/store/useDeliveryStore';
import { formatDate } from '@/utils/formatters';

const DELIVERY_STATUS = {
  in_progress: { label: '进行中', color: Theme.colors.primary, bgColor: '#ecf5ff' },
  paused: { label: '已暂停', color: Theme.colors.warning, bgColor: '#fff7e6' },
  completed: { label: '已完成', color: Theme.colors.success, bgColor: '#f0f9eb' },
  delayed: { label: '延期', color: Theme.colors.danger, bgColor: '#fef0f0' },
};

const DOCUMENT_TYPES = {
  pdf: { label: 'PDF', icon: '📄', color: '#f56c6c' },
  image: { label: '图片', icon: '🖼️', color: '#409eff' },
  other: { label: '文件', icon: '📎', color: '#909399' },
};

const MOCK_DETAIL = {
  id: 1,
  project_name: 'ERP系统部署项目',
  customer_name: '北京科技有限公司',
  progress: 75,
  status: 'in_progress',
  deadline: '2024-06-30',
  owner_name: '张三',
  description: '本项目包括ERP系统的安装、配置、数据迁移、用户培训等服务。',
  tasks: [
    { id: 1, name: '需求确认', completed: true, deadline: '2024-03-01' },
    { id: 2, name: '系统部署', completed: true, deadline: '2024-03-15' },
    { id: 3, name: '数据迁移', completed: true, deadline: '2024-04-01' },
    { id: 4, name: '用户培训', completed: false, deadline: '2024-05-15' },
    { id: 5, name: '上线验收', completed: false, deadline: '2024-06-30' },
  ],
  documents: [
    { id: 1, name: '项目计划书.pdf', type: 'pdf', size: 2048000, upload_date: '2024-02-20', download_url: '' },
    { id: 2, name: '系统部署文档.pdf', type: 'pdf', size: 1536000, upload_date: '2024-03-10', download_url: '' },
    { id: 3, name: '现场照片.jpg', type: 'image', size: 512000, upload_date: '2024-03-20', download_url: '' },
  ],
  contract_name: '年度技术服务合同',
  contract_no: 'HT-2024-001',
};

const ProgressBar: React.FC<{ progress: number }> = ({ progress }) => {
  const barColor = progress >= 100 ? Theme.colors.success : Theme.colors.primary;

  return (
    <View style={styles.progressContainer}>
      <View style={styles.progressTrack}>
        <View
          style={[
            styles.progressFill,
            { width: progress + '%', backgroundColor: barColor },
          ]}
        />
      </View>
      <Text style={[styles.progressText, { color: barColor }]}>{progress}%</Text>
    </View>
  );
};

export const DeliveryDetailScreen: React.FC = () => {
  const route = useRoute();
  const [useMockData] = useState(true);
  const [delivery, setDelivery] = useState<any>(null);
  const [updatingProgress, setUpdatingProgress] = useState(false);
  const [tasks, setTasks] = useState<any[]>([]);

  const deliveryId = (route.params as any)?.deliveryId;
  const { currentDelivery, fetchDeliveryDetail, loading, updateDeliveryProgress } = useDeliveryStore();

  useEffect(() => {
    if (useMockData) {
      setDelivery(MOCK_DETAIL);
      setTasks(MOCK_DETAIL.tasks);
    } else {
      fetchDeliveryDetail(deliveryId);
    }
  }, [deliveryId]);

  useEffect(() => {
    if (!useMockData && currentDelivery) {
      setDelivery(currentDelivery);
      setTasks(currentDelivery.tasks || []);
    }
  }, [currentDelivery, useMockData]);

  const getStatusStyle = (status: string) => {
    return DELIVERY_STATUS[status] || { label: status, color: Theme.colors.textSecondary, bgColor: Theme.colors.background };
  };

  const getDocTypeStyle = (type: string) => {
    return DOCUMENT_TYPES[type] || DOCUMENT_TYPES.other;
  };

  const handleToggleTask = useCallback((taskId: number) => {
    if (useMockData) {
      setTasks((prev) =>
        prev.map((t) => (t.id === taskId ? { ...t, completed: !t.completed } : t))
      );
    }
  }, [useMockData]);

  const handleUpdateProgress = useCallback(async () => {
    if (useMockData) {
      const completedTasks = tasks.filter((t) => t.completed).length;
      const newProgress = Math.round((completedTasks / tasks.length) * 100);
      setDelivery((prev: any) => ({ ...prev, progress: newProgress }));
      Alert.alert('成功', '进度已更新为 ' + newProgress + '%');
      return;
    }

    try {
      setUpdatingProgress(true);
      const completedTasks = tasks.filter((t) => t.completed).length;
      const newProgress = Math.round((completedTasks / tasks.length) * 100);
      await updateDeliveryProgress(deliveryId, { progress: newProgress, note: '自动计算' });
      Alert.alert('成功', '进度已更新为 ' + newProgress + '%');
    } catch (error: any) {
      Alert.alert('错误', error.message || '更新失败');
    } finally {
      setUpdatingProgress(false);
    }
  }, [useMockData, tasks, deliveryId, updateDeliveryProgress]);

  if (loading) {
    return <LoadingSpinner fullscreen text="加载中..." />;
  }

  if (!delivery) {
    return <EmptyState icon="❌" title="交付项目不存在" description="该项目可能已被删除" />;
  }

  const statusStyle = getStatusStyle(delivery.status);
  const completedTasks = tasks.filter((t) => t.completed).length;

  return (
    <View style={styles.container}>
      <ScrollView style={styles.scrollView}>
        <View style={styles.header}>
          <Text style={styles.projectName}>{delivery.project_name}</Text>
          <View style={[styles.statusBadge, { backgroundColor: statusStyle.bgColor }]}>
            <Text style={[styles.statusText, { color: statusStyle.color }]}>
              {statusStyle.label}
            </Text>
          </View>
        </View>

        <View style={styles.section}>
          <Text style={styles.sectionTitle}>📋 项目信息</Text>
          <InfoRow label="客户名称" value={delivery.customer_name} />
          <InfoRow label="负责人" value={delivery.owner_name} />
          <InfoRow label="截止日期" value={formatDate(delivery.deadline)} />
          {delivery.contract_name && <InfoRow label="关联合同" value={delivery.contract_name} />}
          {delivery.contract_no && <InfoRow label="合同编号" value={delivery.contract_no} />}
          {delivery.description && <InfoRow label="项目描述" value={delivery.description} />}
        </View>

        <View style={styles.section}>
          <Text style={styles.sectionTitle}>📊 项目进度</Text>
          <ProgressBar progress={delivery.progress} />
          <View style={styles.progressInfo}>
            <Text style={styles.progressInfoText}>
              已完成 {completedTasks}/{tasks.length} 个任务
            </Text>
          </View>

          <TouchableOpacity
            style={styles.updateButton}
            onPress={handleUpdateProgress}
            disabled={updatingProgress}
          >
            {updatingProgress ? (
              <ActivityIndicator size="small" color="#fff" />
            ) : (
              <Text style={styles.updateButtonText}>更新进度</Text>
            )}
          </TouchableOpacity>
        </View>

        <View style={styles.section}>
          <View style={styles.sectionHeader}>
            <Text style={styles.sectionTitle}>
              📝 任务清单 ({completedTasks}/{tasks.length})
            </Text>
          </View>

          {tasks.map((task) => (
            <TouchableOpacity
              key={task.id}
              style={[
                styles.taskItem,
                task.completed && styles.taskItemCompleted,
              ]}
              onPress={() => handleToggleTask(task.id)}
            >
              <View style={styles.taskCheckbox}>
                <Text style={[styles.checkboxIcon, task.completed && styles.checkboxIconChecked]}>
                  {task.completed ? '✅' : '⬜'}
                </Text>
              </View>
              <View style={styles.taskInfo}>
                <Text
                  style={[
                    styles.taskName,
                    task.completed && styles.taskNameCompleted,
                  ]}
                  numberOfLines={1}
                >
                  {task.name}
                </Text>
                <Text style={styles.taskDeadline}>截止: {formatDate(task.deadline)}</Text>
              </View>
            </TouchableOpacity>
          ))}
        </View>

        <View style={styles.section}>
          <View style={styles.sectionHeader}>
            <Text style={styles.sectionTitle}>
              📁 文档列表 ({delivery.documents?.length || 0})
            </Text>
          </View>

          {delivery.documents?.map((doc: any) => {
            const docType = getDocTypeStyle(doc.type);
            return (
              <TouchableOpacity key={doc.id} style={styles.documentItem}>
                <View style={styles.documentHeader}>
                  <Text style={styles.documentIcon}>{docType.icon}</Text>
                  <View style={styles.documentInfo}>
                    <Text style={styles.documentName} numberOfLines={1}>
                      {doc.name}
                    </Text>
                    <Text style={styles.documentMeta}>
                      {(doc.size / 1024).toFixed(1)} KB · {formatDate(doc.upload_date)}
                    </Text>
                  </View>
                </View>
                <TouchableOpacity style={styles.downloadButton}>
                  <Text style={styles.downloadButtonText}>下载</Text>
                </TouchableOpacity>
              </TouchableOpacity>
            );
          })}

          {(!delivery.documents || delivery.documents.length === 0) && (
            <EmptyState icon="📭" title="暂无文档" />
          )}
        </View>

        <View style={styles.bottomPadding} />
      </ScrollView>
    </View>
  );
};

const InfoRow: React.FC<{ label: string; value: string }> = ({ label, value }) => (
  <View style={styles.infoRow}>
    <Text style={styles.infoLabel}>{label}</Text>
    <Text style={styles.infoValue}>{value}</Text>
  </View>
);

const styles = StyleSheet.create({
  container: {
    flex: 1,
    backgroundColor: Theme.colors.background,
  },
  scrollView: {
    flex: 1,
  },
  header: {
    backgroundColor: Theme.colors.surface,
    padding: Theme.spacing.lg,
    borderBottomWidth: 1,
    borderBottomColor: Theme.colors.divider,
  },
  projectName: {
    fontSize: Theme.fontSize.xl,
    fontWeight: 'bold',
    color: Theme.colors.text,
    marginBottom: Theme.spacing.sm,
  },
  statusBadge: {
    alignSelf: 'flex-start',
    paddingHorizontal: Theme.spacing.md,
    paddingVertical: Theme.spacing.xs,
    borderRadius: Theme.borderRadius.sm,
  },
  statusText: {
    fontSize: Theme.fontSize.sm,
    fontWeight: '600',
  },
  section: {
    backgroundColor: Theme.colors.surface,
    marginTop: Theme.spacing.md,
    padding: Theme.spacing.md,
  },
  sectionHeader: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'center',
    marginBottom: Theme.spacing.sm,
  },
  sectionTitle: {
    fontSize: Theme.fontSize.lg,
    fontWeight: '600',
    color: Theme.colors.text,
    marginBottom: Theme.spacing.md,
  },
  infoRow: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    paddingVertical: Theme.spacing.sm,
    borderBottomWidth: 1,
    borderBottomColor: Theme.colors.divider,
  },
  infoLabel: {
    fontSize: Theme.fontSize.sm,
    color: Theme.colors.textTertiary,
    minWidth: 80,
  },
  infoValue: {
    fontSize: Theme.fontSize.sm,
    color: Theme.colors.text,
    flex: 1,
    textAlign: 'right',
  },
  progressContainer: {
    flexDirection: 'row',
    alignItems: 'center',
    marginBottom: Theme.spacing.sm,
  },
  progressTrack: {
    flex: 1,
    height: 12,
    backgroundColor: Theme.colors.background,
    borderRadius: 6,
    marginRight: Theme.spacing.sm,
    overflow: 'hidden',
  },
  progressFill: {
    height: '100%',
    borderRadius: 6,
  },
  progressText: {
    fontSize: Theme.fontSize.base,
    fontWeight: '700',
    minWidth: 45,
    textAlign: 'right',
  },
  progressInfo: {
    marginBottom: Theme.spacing.md,
  },
  progressInfoText: {
    fontSize: Theme.fontSize.sm,
    color: Theme.colors.textSecondary,
  },
  updateButton: {
    backgroundColor: Theme.colors.primary,
    borderRadius: Theme.borderRadius.md,
    paddingVertical: Theme.spacing.sm,
    alignItems: 'center',
    marginTop: Theme.spacing.sm,
  },
  updateButtonText: {
    color: '#fff',
    fontSize: Theme.fontSize.base,
    fontWeight: '600',
  },
  taskItem: {
    flexDirection: 'row',
    alignItems: 'center',
    paddingVertical: Theme.spacing.sm,
    borderBottomWidth: 1,
    borderBottomColor: Theme.colors.divider,
  },
  taskItemCompleted: {
    backgroundColor: Theme.colors.background,
  },
  taskCheckbox: {
    marginRight: Theme.spacing.sm,
  },
  checkboxIcon: {
    fontSize: Theme.fontSize.lg,
  },
  checkboxIconChecked: {
    opacity: 1,
  },
  taskInfo: {
    flex: 1,
  },
  taskName: {
    fontSize: Theme.fontSize.base,
    color: Theme.colors.text,
    marginBottom: 2,
  },
  taskNameCompleted: {
    textDecorationLine: 'line-through',
    color: Theme.colors.textTertiary,
  },
  taskDeadline: {
    fontSize: Theme.fontSize.xs,
    color: Theme.colors.textTertiary,
  },
  documentItem: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'center',
    paddingVertical: Theme.spacing.sm,
    borderBottomWidth: 1,
    borderBottomColor: Theme.colors.divider,
  },
  documentHeader: {
    flexDirection: 'row',
    alignItems: 'center',
    flex: 1,
  },
  documentIcon: {
    fontSize: Theme.fontSize.xl,
    marginRight: Theme.spacing.sm,
  },
  documentInfo: {
    flex: 1,
  },
  documentName: {
    fontSize: Theme.fontSize.base,
    color: Theme.colors.text,
    marginBottom: 2,
  },
  documentMeta: {
    fontSize: Theme.fontSize.xs,
    color: Theme.colors.textTertiary,
  },
  downloadButton: {
    paddingHorizontal: Theme.spacing.md,
    paddingVertical: Theme.spacing.xs,
    borderRadius: Theme.borderRadius.sm,
    backgroundColor: Theme.colors.primary + '15',
  },
  downloadButtonText: {
    fontSize: Theme.fontSize.sm,
    color: Theme.colors.primary,
    fontWeight: '500',
  },
  bottomPadding: {
    height: 80,
  },
});

export default DeliveryDetailScreen;
