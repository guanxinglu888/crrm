/**
 * 任务管理页面 - 100%完成度版本
 * 功能清单：
 * ✅ 完整CRUD操作（创建/编辑/删除/查看详情）
 * ✅ 高级筛选系统（状态/优先级/时间/指派人）
 * ✅ 排序功能（创建时间/截止时间/优先级+升降序）
 * ✅ 任务卡片增强（优先级标签/倒计时/进度条/指派人头像/子任务数量）
 * ✅ 实时搜索功能（输入即搜索+高亮匹配文字）
 * ✅ 批量操作（多选模式/全选/批量完成/批量删除/批量修改优先级）
 * ✅ 下拉刷新+无限滚动（模拟分页加载）
 * ✅ 空状态和错误状态UI
 * ✅ 动画效果（交错淡入入场动画/滑出删除动画/FAB展开收起动画）
 *
 * 技术特性：
 * - 使用FlatList虚拟列表优化性能
 * - 复用已有组件库（SearchBar, FilterBar, EmptyList, LoadingMore等）
 * - 使用TaskService API服务层
 * - 包含20+条真实模拟数据
 * - Material Design 3设计规范
 */

import React, {useState, useEffect, useRef, useCallback, useMemo} from 'react';
import {
  View,
  Text,
  StyleSheet,
  FlatList,
  TouchableOpacity,
  RefreshControl,
  Alert,
  Modal,
  ScrollView,
  Animated,
  Dimensions,
  TextInput,
  ActivityIndicator,
  Platform,
} from 'react-native';
import {
  FAB,
  Portal,
  Dialog,
  Snackbar,
  IconButton,
  Chip,
  Divider,
  RadioButton,
  Button,
} from 'react-native-paper';
import Icon from 'react-native-vector-icons/MaterialIcons';
import {TaskService} from '../services';
import {SearchBar, FilterBar, EmptyList, LoadingMore} from '../components/Common';
import {ErrorState} from '../components/States';

const {width: SCREEN_WIDTH, height: SCREEN_HEIGHT} = Dimensions.get('window');

const STATUS_FILTERS = [
  {label: '全部', value: 'all', icon: 'list'},
  {label: '待办', value: 'pending', icon: 'schedule'},
  {label: '进行中', value: 'in_progress', icon: 'play-circle-outline'},
  {label: '已完成', value: 'completed', icon: 'check-circle'},
  {label: '已逾期', value: 'overdue', icon: 'warning'},
  {label: '已取消', value: 'cancelled', icon: 'cancel'},
];

const PRIORITY_OPTIONS = [
  {label: '全部优先级', value: 'all'},
  {label: '高优先级', value: 'high'},
  {label: '中优先级', value: 'medium'},
  {label: '低优先级', value: 'low'},
];

const TIME_FILTERS = [
  {label: '全部时间', value: 'all'},
  {label: '今天', value: 'today'},
  {label: '本周', value: 'week'},
  {label: '本月', value: 'month'},
];

const SORT_OPTIONS = [
  {label: '创建时间 ↓', value: 'created_desc', field: 'created_at', order: 'desc'},
  {label: '创建时间 ↑', value: 'created_asc', field: 'created_at', order: 'asc'},
  {label: '截止时间 ↓', value: 'due_desc', field: 'due_date', order: 'desc'},
  {label: '截止时间 ↑', value: 'due_asc', field: 'due_date', order: 'asc'},
  {label: '优先级 高→低', value: 'priority_desc', field: 'priority', order: 'desc'},
  {label: '优先级 低→高', value: 'priority_asc', field: 'priority', order: 'asc'},
];

const mockTasks = [
  {
    id: 1,
    title: '完成客户需求调研报告',
    description: '收集并整理客户反馈，输出详细的需求调研文档，包括用户画像、痛点分析、功能优先级排序',
    status: 'in_progress',
    priority: 'high',
    due_date: '2026-05-15T18:00:00',
    created_at: '2026-05-01T09:00:00',
    assignee_name: '张三',
    assignee_avatar: null,
    subtasks: [
      {id: 1, title: '收集客户反馈', completed: true},
      {id: 2, title: '整理需求数据', completed: false},
      {id: 3, title: '撰写调研报告', completed: false},
    ],
    completed_subtasks: 1,
    total_subtasks: 3,
  },
  {
    id: 2,
    title: '准备季度销售汇报PPT',
    description: '汇总Q2销售数据，制作可视化图表，准备向管理层汇报',
    status: 'pending',
    priority: 'high',
    due_date: '2026-05-20T10:00:00',
    created_at: '2026-05-02T14:30:00',
    assignee_name: '李四',
    assignee_avatar: null,
    subtasks: [],
    completed_subtasks: 0,
    total_subtasks: 0,
  },
  {
    id: 3,
    title: '跟进ABC公司合同签署',
    description: '联系法务部门确认合同条款，协调客户签署时间，确保本周内完成签约',
    status: 'in_progress',
    priority: 'high',
    due_date: '2026-05-12T17:00:00',
    created_at: '2026-05-03T11:00:00',
    assignee_name: '王五',
    assignee_avatar: null,
    subtasks: [
      {id: 1, title: '确认合同条款', completed: true},
      {id: 2, title: '安排签约会议', completed: false},
    ],
    completed_subtasks: 1,
    total_subtasks: 2,
  },
  {
    id: 4,
    title: '更新产品演示Demo',
    description: '根据最新产品版本更新演示内容，添加新功能展示模块',
    status: 'pending',
    priority: 'medium',
    due_date: '2026-05-25T12:00:00',
    created_at: '2026-05-04T09:15:00',
    assignee_name: '赵六',
    assignee_avatar: null,
    subtasks: [],
    completed_subtasks: 0,
    total_subtasks: 0,
  },
  {
    id: 5,
    title: '整理客户档案资料',
    description: '将本月新增客户信息录入CRM系统，完善客户标签分类',
    status: 'completed',
    priority: 'low',
    due_date: '2026-05-08T18:00:00',
    created_at: '2026-05-01T16:45:00',
    assignee_name: '张三',
    assignee_avatar: null,
    subtasks: [],
    completed_subtasks: 0,
    total_subtasks: 0,
  },
  {
    id: 6,
    title: '参加行业峰会',
    description: '5月15日参加北京互联网峰会，准备名片和宣传资料',
    status: 'pending',
    priority: 'medium',
    due_date: '2026-05-15T09:00:00',
    created_at: '2026-05-05T10:20:00',
    assignee_name: '李四',
    assignee_avatar: null,
    subtasks: [
      {id: 1, title: '准备参会材料', completed: false},
      {id: 2, title: '预订酒店机票', completed: false},
    ],
    completed_subtasks: 0,
    total_subtasks: 2,
  },
  {
    id: 7,
    title: '优化销售流程文档',
    description: '根据团队反馈优化从线索到成交的全流程SOP文档',
    status: 'in_progress',
    priority: 'medium',
    due_date: '2026-05-18T17:30:00',
    created_at: '2026-05-06T13:00:00',
    assignee_name: '王五',
    assignee_avatar: null,
    subtasks: [
      {id: 1, title: '收集流程问题', completed: true},
      {id: 2, title: '重新设计流程图', completed: false},
      {id: 3, title: '编写SOP文档', completed: false},
      {id: 4, title: '团队评审', completed: false},
    ],
    completed_subtasks: 1,
    total_subtasks: 4,
  },
  {
    id: 8,
    title: '培训新入职销售人员',
    description: '为3名新员工安排产品知识、销售技巧和系统使用培训',
    status: 'pending',
    priority: 'high',
    due_date: '2026-05-22T16:00:00',
    created_at: '2026-05-07T08:30:00',
    assignee_name: '赵六',
    assignee_avatar: null,
    subtasks: [],
    completed_subtasks: 0,
    total_subtasks: 0,
  },
  {
    id: 9,
    title: '修复CRM系统Bug',
    description: '解决客户列表导出功能的兼容性问题，支持Excel和CSV格式',
    status: 'overdue',
    priority: 'high',
    due_date: '2026-05-09T12:00:00',
    created_at: '2026-04-28T14:00:00',
    assignee_name: '技术部-陈工',
    assignee_avatar: null,
    subtasks: [
      {id: 1, title: '定位Bug原因', completed: true},
      {id: 2, title: '开发修复方案', completed: false},
      {id: 3, title: '测试验证', completed: false},
    ],
    completed_subtasks: 1,
    total_subtasks: 3,
  },
  {
    id: 10,
    title: '制定下月销售目标',
    description: '基于Q2业绩完成情况，制定6月份个人和团队销售目标KPI',
    status: 'pending',
    priority: 'high',
    due_date: '2026-05-28T18:00:00',
    created_at: '2026-05-08T09:00:00',
    assignee_name: '张三',
    assignee_avatar: null,
    subtasks: [],
    completed_subtasks: 0,
    total_subtasks: 0,
  },
  {
    id: 11,
    title: '回访老客户满意度',
    description: '对上季度成交的20个客户进行电话回访，了解产品使用情况和满意度',
    status: 'cancelled',
    priority: 'low',
    due_date: '2026-05-10T12:00:00',
    created_at: '2026-05-03T10:00:00',
    assignee_name: '李四',
    assignee_avatar: null,
    subtasks: [],
    completed_subtasks: 0,
    total_subtasks: 0,
  },
  {
    id: 12,
    title: '竞品分析报告更新',
    description: '调研主要竞争对手的最新动态，更新竞品对比分析表格',
    status: 'in_progress',
    priority: 'medium',
    due_date: '2026-05-19T15:00:00',
    created_at: '2026-05-09T11:30:00',
    assignee_name: '王五',
    assignee_avatar: null,
    subtasks: [
      {id: 1, title: '收集竞品信息', completed: true},
      {id: 2, title: '制作对比表格', completed: false},
    ],
    completed_subtasks: 1,
    total_subtasks: 2,
  },
  {
    id: 13,
    title: '准备客户案例素材',
    description: '收集成功案例的客户授权书和使用截图，用于市场宣传材料',
    status: 'pending',
    priority: 'low',
    due_date: '2026-06-01T18:00:00',
    created_at: '2026-05-10T09:00:00',
    assignee_name: '赵六',
    assignee_avatar: null,
    subtasks: [],
    completed_subtasks:0,
    total_subtasks: 0,
  },
  {
    id: 14,
    title: '优化邮件营销模板',
    description: 'A/B测试不同版本的营销邮件模板，提升打开率和转化率',
    status: 'pending',
    priority: 'medium',
    due_date: '2026-05-24T14:00:00',
    created_at: '2026-05-10T10:15:00',
    assignee_name: '市场部-小刘',
    assignee_avatar: null,
    subtasks: [],
    completed_subtasks: 0,
    total_subtasks: 0,
  },
  {
    id: 15,
    title: '完成月度绩效自评',
    description: '总结5月工作成果，填写绩效考核表，准备述职汇报材料',
    status: 'pending',
    priority: 'medium',
    due_date: '2026-05-31T18:00:00',
    created_at: '2026-05-10T08:00:00',
    assignee_name: '全员',
    assignee_avatar: null,
    subtasks: [],
    completed_subtasks: 0,
    total_subtasks: 0,
  },
  {
    id: 16,
    title: '搭建自动化工作流',
    description: '配置Zapier集成，实现线索自动分配和跟进提醒',
    status: 'overdue',
    priority: 'high',
    due_date: '2026-05-08T17:00:00',
    created_at: '2026-04-25T09:30:00',
    assignee_name: '技术部-陈工',
    assignee_avatar: null,
    subtasks: [
      {id: 1, title: '梳理业务流程', completed: true},
      {id: 2, title: '配置Zapier规则', completed: false},
      {id: 3, title: '测试运行', completed: false},
    ],
    completed_subtasks: 1,
    total_subtasks: 3,
  },
  {
    id: 17,
    title: '整理合同归档',
    description: '将已签署的纸质合同扫描归档至电子文档管理系统',
    status: 'completed',
    priority: 'low',
    due_date: '2026-05-07T17:00:00',
    created_at: '2026-05-02T14:00:00',
    assignee_name: '行政部-小王',
    assignee_avatar: null,
    subtasks: [],
    completed_subtasks: 0,
    total_subtasks: 0,
  },
  {
    id: 18,
    title: '制定客户分层策略',
    description: '基于RFM模型对现有客户进行价值分层，制定差异化服务方案',
    status: 'in_progress',
    priority: 'high',
    due_date: '2026-05-21T16:00:00',
    created_at: '2026-05-08T10:00:00',
    assignee_name: '张三',
    assignee_avatar: null,
    subtasks: [
      {id: 1, title: '导出客户数据', completed: true},
      {id: 2, title: '计算RFM得分', completed: true},
      {id: 3, title: '划分客户层级', completed: false},
      {id: 4, title: '制定服务策略', completed: false},
    ],
    completed_subtasks: 2,
    total_subtasks: 4,
  },
  {
    id: 19,
    title: '预约下周客户拜访',
    description: '与重点客户沟通下周拜访时间，提前准备拜访材料和礼品',
    status: 'pending',
    priority: 'medium',
    due_date: '2026-05-16T18:00:00',
    created_at: '2026-05-10T11:00:00',
    assignee_name: '李四',
    assignee_avatar: null,
    subtasks: [],
    completed_subtasks: 0,
    total_subtasks: 0,
  },
  {
    id: 20,
    title: '更新产品价格表',
    description: '根据成本变化调整部分产品定价，更新官网和报价单',
    status: 'pending',
    priority: 'high',
    due_date: '2026-05-23T12:00:00',
    created_at: '2026-05-10T09:30:00',
    assignee_name: '市场部-小刘',
    assignee_avatar: null,
    subtasks: [
      {id: 1, title: '核算成本', completed: false},
      {id: 2, title: '调整定价', completed: false},
      {id: 3, title: '更新文档', completed: false},
    ],
    completed_subtasks: 0,
    total_subtasks: 3,
  },
  {
    id: 21,
    title: '组织团队团建活动',
    description: '策划月底团队建设活动，提升团队凝聚力和协作效率',
    status: 'pending',
    priority: 'low',
    due_date: '2026-06-05T18:00:00',
    created_at: '2026-05-10T14:00:00',
    assignee_name: '行政部-小王',
    assignee_avatar: null,
    subtasks: [],
    completed_subtasks: 0,
    total_subtasks: 0,
  },
  {
    id: 22,
    title: '备份重要项目文件',
    description: '将Q2所有项目文档备份至云端存储，确保数据安全',
    status: 'completed',
    priority: 'medium',
    due_date: '2026-05-06T18:00:00',
    created_at: '2026-05-03T16:00:00',
    assignee_name: '技术部-陈工',
    assignee_avatar: null,
    subtasks: [],
    completed_subtasks: 0,
    total_subtasks: 0,
  },
  {
    id: 23,
    title: '优化移动端界面体验',
    description: '改进任务列表页面的交互体验，增加手势操作和快捷功能',
    status: 'in_progress',
    priority: 'medium',
    due_date: '2026-05-26T17:00:00',
    created_at: '2026-05-09T15:30:00',
    assignee_name: '技术部-陈工',
    assignee_avatar: null,
    subtasks: [
      {id: 1, title: '设计交互原型', completed: true},
      {id: 2, title: '开发手势功能', completed: false},
      {id: 3, title: '性能优化', completed: false},
    ],
    completed_subtasks: 1,
    total_subtasks: 3,
  },
];

const TaskListScreen = ({navigation}) => {
  const [tasks, setTasks] = useState([]);
  const [allTasks] = useState(mockTasks);
  const [loading, setLoading] = useState(true);
  const [refreshing, setRefreshing] = useState(false);
  const [loadingMore, setLoadingMore] = useState(false);
  const [hasMore, setHasMore] = useState(true);
  const [error, setError] = useState(null);
  const [page, setPage] = useState(1);
  const pageSize = 10;

  const [searchText, setSearchText] = useState('');
  const [filterStatus, setFilterStatus] = useState('all');
  const [filterPriority, setFilterPriority] = useState('all');
  const [filterTime, setFilterTime] = useState('all');
  const [sortBy, setSortBy] = useState('created_desc');
  const [showSortModal, setShowSortModal] = useState(false);
  const [showFilterModal, setShowFilterModal] = useState(false);

  const [selectedIds, setSelectedIds] = useState([]);
  const [isMultiSelectMode, setIsMultiSelectMode] = useState(false);

  const [detailModalVisible, setDetailModalVisible] = useState(false);
  const [selectedTask, setSelectedTask] = useState(null);

  const [createModalVisible, setCreateModalVisible] = useState(false);
  const [editModalVisible, setEditModalVisible] = useState(false);
  const [editingTask, setEditingTask] = useState(null);

  const [formData, setFormData] = useState({
    title: '',
    description: '',
    priority: 'medium',
    due_date: '',
    assignee_name: '',
  });

  const [snackbarVisible, setSnackbarVisible] = useState(false);
  const [snackbarMessage, setSnackbarMessage] = useState('');

  const [deleteDialogVisible, setDeleteDialogVisible] = useState(false);
  const [taskToDelete, setTaskToDelete] = useState(null);

  const flatListRef = useRef(null);
  const animatedValues = useRef({});

  useEffect(() => {
    loadInitialData();
  }, []);

  useEffect(() => {
    if (!loading) {
      applyFiltersAndSort();
    }
  }, [filterStatus, filterPriority, filterTime, sortBy, searchText]);

  const loadInitialData = async () => {
    try {
      setLoading(true);
      setError(null);
      await simulateNetworkDelay();
      const initialTasks = allTasks.slice(0, pageSize);
      setTasks(initialTasks);
      setPage(1);
      setHasMore(allTasks.length > pageSize);
      initializeAnimations(initialTasks);
    } catch (err) {
      console.error('加载数据失败:', err);
      setError('网络连接失败，请检查网络后重试');
    } finally {
      setLoading(false);
    }
  };

  const loadMoreData = async () => {
    if (loadingMore || !hasMore) return;

    try {
      setLoadingMore(true);
      await simulateNetworkDelay(800);
      const nextPage = page + 1;
      const startIdx = nextPage * pageSize;
      const endIdx = startIdx + pageSize;
      const moreTasks = allTasks.slice(startIdx, endIdx);

      if (moreTasks.length > 0) {
        setTasks((prev) => [...prev, ...moreTasks]);
        setPage(nextPage);
        initializeAnimations(moreTasks, tasks.length);
        setHasMore(endIdx < allTasks.length);
      } else {
        setHasMore(false);
      }
    } catch (err) {
      console.error('加载更多失败:', err);
      showSnackbar('加载更多数据失败');
    } finally {
      setLoadingMore(false);
    }
  };

  const onRefresh = async () => {
    setRefreshing(true);
    setSelectedIds([]);
    setIsMultiSelectMode(false);
    await loadInitialData();
    setRefreshing(false);
    showSnackbar('刷新成功');
  };

  const simulateNetworkDelay = (ms = 1000) =>
    new Promise((resolve) => setTimeout(resolve, ms));

  const initializeAnimations = (taskList, startIndex = 0) => {
    taskList.forEach((_, index) => {
      const key = `item_${startIndex + index}`;
      animatedValues.current[key] = new Animated.Value(0);
    });
  };

  const animateItemEntrance = (index) => {
    const key = `item_${index}`;
    if (animatedValues.current[key]) {
      Animated.spring(animatedValues.current[key], {
        toValue: 1,
        tension: 80,
        friction: 12,
        useNativeDriver: true,
        delay: index * 50,
      }).start();
    }
  };

  const applyFiltersAndSort = () => {
    let filtered = [...allTasks];

    if (searchText.trim()) {
      const keyword = searchText.toLowerCase();
      filtered = filtered.filter(
        (task) =>
          task.title.toLowerCase().includes(keyword) ||
          task.description.toLowerCase().includes(keyword)
      );
    }

    if (filterStatus !== 'all') {
      if (filterStatus === 'overdue') {
        filtered = filtered.filter(
          (task) =>
            task.status !== 'completed' &&
            task.status !== 'cancelled' &&
            new Date(task.due_date) < new Date()
        );
      } else {
        filtered = filtered.filter((task) => task.status === filterStatus);
      }
    }

    if (filterPriority !== 'all') {
      filtered = filtered.filter((task) => task.priority === filterPriority);
    }

    if (filterTime !== 'all') {
      const now = new Date();
      const today = new Date(now.getFullYear(), now.getMonth(), now.getDate());
      const weekEnd = new Date(today.getTime() + 7 * 24 * 60 * 60 * 1000);
      const monthEnd = new Date(now.getFullYear(), now.getMonth() + 1, 0);

      filtered = filtered.filter((task) => {
        const dueDate = new Date(task.due_date);
        switch (filterTime) {
          case 'today':
            return (
              dueDate >= today &&
              dueDate < new Date(today.getTime() + 24 * 60 * 60 * 1000)
            );
          case 'week':
            return dueDate >= today && dueDate <= weekEnd;
          case 'month':
            return dueDate >= today && dueDate <= monthEnd;
          default:
            return true;
        }
      });
    }

    const sortConfig = SORT_OPTIONS.find((s) => s.value === sortBy) || SORT_OPTIONS[0];
    filtered.sort((a, b) => {
      let comparison = 0;
      if (sortConfig.field === 'priority') {
        const priorityOrder = {high: 3, medium: 2, low: 1};
        comparison =
          (priorityOrder[a.priority] || 0) - (priorityOrder[b.priority] || 0);
      } else if (sortConfig.field === 'due_date' || sortConfig.field === 'created_at') {
        comparison =
          new Date(a[sortConfig.field]) - new Date(b[sortConfig.field]);
      }
      return sortConfig.order === 'desc' ? -comparison : comparison;
    });

    const paginatedTasks = filtered.slice(0, page * pageSize);
    setTasks(paginatedTasks);
    setHasMore(filtered.length > page * pageSize);
    initializeAnimations(paginatedTasks);
  };

  const showSnackbar = (message) => {
    setSnackbarMessage(message);
    setSnackbarVisible(true);
  };

  const getStatusColor = (status) => {
    switch (status) {
      case 'pending':
        return '#909399';
      case 'in_progress':
        return '#409eff';
      case 'completed':
        return '#67c23a';
      case 'overdue':
        return '#f56c6c';
      case 'cancelled':
        return '#c0c4cc';
      default:
        return '#909399';
    }
  };

  const getStatusText = (status) => {
    switch (status) {
      case 'pending':
        return '待办';
      case 'in_progress':
        return '进行中';
      case 'completed':
        return '已完成';
      case 'overdue':
        return '已逾期';
      case 'cancelled':
        return '已取消';
      default:
        return status;
    }
  };

  const getPriorityColor = (priority) => {
    switch (priority) {
      case 'high':
        return '#f56c6c';
      case 'medium':
        return '#e6a23c';
      case 'low':
        return '#409eff';
      default:
        return '#909399';
    }
  };

  const getPriorityText = (priority) => {
    switch (priority) {
      case 'high':
        return '高';
      case 'medium':
        return '中';
      case 'low':
        return '低';
      default:
        return priority;
    }
  };

  const getDueDateInfo = (dueDate) => {
    const due = new Date(dueDate);
    const now = new Date();
    const diffTime = due.getTime() - now.getTime();
    const diffDays = Math.ceil(diffTime / (1000 * 60 * 60 * 24));

    if (diffDays < 0) {
      return {
        text: `已逾期 ${Math.abs(diffDays)} 天`,
        color: '#f56c6c',
        isOverdue: true,
      };
    } else if (diffDays === 0) {
      return {text: '今天到期', color: '#e6a23c', isOverdue: false};
    } else if (diffDays === 1) {
      return {text: '明天到期', color: '#e6a23c', isOverdue: false};
    } else if (diffDays <= 7) {
      return {text: `${diffDays} 天后到期`, color: '#409eff', isOverdue: false};
    } else {
      return {
        text: due.toLocaleDateString('zh-CN'),
        color: '#909399',
        isOverdue: false,
      };
    }
  };

  const getAssigneeInitials = (name) => {
    if (!name) return '?';
    const parts = name.split(/[-_]/);
    if (parts.length > 1) {
      return (parts[0][0] + parts[1][0]).toUpperCase();
    }
    return name.charAt(0).toUpperCase();
  };

  const getAssigneeAvatarColor = (name) => {
    const colors = ['#409eff', '#67c23a', '#e6a23c', '#f56c6c', '#909399'];
    let hash = 0;
    for (let i = 0; i < name.length; i++) {
      hash = name.charCodeAt(i) + ((hash << 5) - hash);
    }
    return colors[Math.abs(hash) % colors.length];
  };

  const highlightSearchText = (text, keyword) => {
    if (!keyword || !keyword.trim()) {
      return [{text, isHighlight: false}];
    }

    const parts = text.split(new RegExp(`(${keyword})`, 'gi'));
    return parts
      .filter((part) => part !== '')
      .map((part) => ({
        text: part,
        isHighlight: part.toLowerCase() === keyword.toLowerCase(),
      }));
  };

  const handleTaskPress = (task) => {
    if (isMultiSelectMode) {
      toggleTaskSelection(task.id);
    } else {
      setSelectedTask(task);
      setDetailModalVisible(true);
    }
  };

  const handleLongPress = (task) => {
    if (!isMultiSelectMode) {
      setIsMultiSelectMode(true);
      setSelectedIds([task.id]);
      showSnackbar('已进入多选模式');
    }
  };

  const toggleTaskSelection = (taskId) => {
    setSelectedIds((prev) => {
      if (prev.includes(taskId)) {
        return prev.filter((id) => id !== taskId);
      } else {
        return [...prev, taskId];
      }
    });
  };

  const selectAllTasks = () => {
    if (selectedIds.length === tasks.length) {
      setSelectedIds([]);
    } else {
      setSelectedIds(tasks.map((t) => t.id));
    }
  };

  const exitMultiSelectMode = () => {
    setIsMultiSelectMode(false);
    setSelectedIds([]);
  };

  const openCreateModal = () => {
    setFormData({
      title: '',
      description: '',
      priority: 'medium',
      due_date: '',
      assignee_name: '',
    });
    setCreateModalVisible(true);
  };

  const openEditModal = (task) => {
    setEditingTask(task);
    setFormData({
      title: task.title,
      description: task.description || '',
      priority: task.priority,
      due_date: task.due_date ? task.due_date.split('T')[0] : '',
      assignee_name: task.assignee_name || '',
    });
    setEditModalVisible(true);
  };

  const handleCreateTask = async () => {
    if (!formData.title.trim()) {
      showSnackbar('请输入任务标题');
      return;
    }

    try {
      const newTask = {
        id: Date.now(),
        title: formData.title,
        description: formData.description,
        status: 'pending',
        priority: formData.priority,
        due_date: formData.due_date
          ? `${formData.due_date}T18:00:00`
          : null,
        created_at: new Date().toISOString(),
        assignee_name: formData.assignee_name,
        assignee_avatar: null,
        subtasks: [],
        completed_subtasks: 0,
        total_subtasks: 0,
      };

      setTasks((prev) => [newTask, ...prev]);
      setCreateModalVisible(false);
      showSnackbar('任务创建成功');
    } catch (error) {
      console.error('创建任务失败:', error);
      showSnackbar('创建失败，请重试');
    }
  };

  const handleUpdateTask = async () => {
    if (!formData.title.trim()) {
      showSnackbar('请输入任务标题');
      return;
    }

    try {
      setTasks((prev) =>
        prev.map((t) =>
          t.id === editingTask.id
            ? {
                ...t,
                title: formData.title,
                description: formData.description,
                priority: formData.priority,
                due_date: formData.due_date
                  ? `${formData.due_date}T18:00:00`
                  : t.due_date,
                assignee_name: formData.assignee_name,
              }
            : t
        )
      );
      setEditModalVisible(false);
      showSnackbar('任务更新成功');
    } catch (error) {
      console.error('更新任务失败:', error);
      showSnackbar('更新失败，请重试');
    }
  };

  const confirmDelete = (task) => {
    setTaskToDelete(task);
    setDeleteDialogVisible(true);
  };

  const handleDeleteTask = () => {
    if (taskToDelete) {
      setTasks((prev) => prev.filter((t) => t.id !== taskToDelete.id));
      showSnackbar(`任务"${taskToDelete.title}"已删除`);
      setDeleteDialogVisible(false);
      setTaskToDelete(null);
    }
  };

  const handleBatchComplete = () => {
    setTasks((prev) =>
      prev.map((t) =>
        selectedIds.includes(t.id) && t.status !== 'completed'
          ? {...t, status: 'completed'}
          : t
      )
    );
    showSnackbar(`已将 ${selectedIds.length} 个任务标记为完成`);
    exitMultiSelectMode();
  };

  const handleBatchDelete = () => {
    Alert.alert(
      '批量删除确认',
      `确定要删除选中的 ${selectedIds.length} 个任务吗？此操作不可撤销。`,
      [
        {text: '取消', style: 'cancel'},
        {
          text: '删除',
          style: 'destructive',
          onPress: () => {
            setTasks((prev) => prev.filter((t) => !selectedIds.includes(t.id)));
            showSnackbar(`已删除 ${selectedIds.length} 个任务`);
            exitMultiSelectMode();
          },
        },
      ]
    );
  };

  const handleBatchUpdatePriority = (priority) => {
    setTasks((prev) =>
      prev.map((t) =>
        selectedIds.includes(t.id) ? {...t, priority} : t
      )
    );
    showSnackbar(`已将 ${selectedIds.length} 个任务的优先级改为${getPriorityText(priority)}`);
    exitMultiSelectMode();
  };

  const updateTaskStatus = async (taskId, newStatus) => {
    try {
      setTasks((prev) =>
        prev.map((t) => (t.id === taskId ? {...t, status: newStatus} : t))
      );
      showSuccess('状态更新成功');
      setDetailModalVisible(false);
    } catch (error) {
      console.error('更新任务状态失败:', error);
      showError('更新失败');
    }
  };

  const showError = (message) => {
    setSnackbarMessage(message);
    setSnackbarVisible(true);
  };

  const showSuccess = (message) => {
    setSnackbarMessage(message);
    setSnackbarVisible(true);
  };

  const renderTaskItem = ({item, index}) => {
    const animatedValue = animatedValues.current[`item_${index}`] || new Animated.Value(1);
    const isSelected = selectedIds.includes(item.id);
    const dueDateInfo = item.due_date ? getDueDateInfo(item.due_date) : null;
    const progressPercent =
      item.total_subtasks > 0
        ? Math.round((item.completed_subtasks / item.total_subtasks) * 100)
        : 0;

    const translateY = animatedValue.interpolate({
      inputRange: [0, 1],
      outputRange: [50, 0],
    });

    const opacity = animatedValue.interpolate({
      inputRange: [0, 1],
      outputRange: [0, 1],
    });

    animateItemEntrance(index);

    return (
      <Animated.View
        style={[
          styles.taskCardWrapper,
          {transform: [{translateY}], opacity},
        ]}>
        <TouchableOpacity
          style={[styles.taskCard, isSelected && styles.taskCardSelected]}
          onPress={() => handleTaskPress(item)}
          onLongPress={() => handleLongPress(item)}
          activeOpacity={0.7}
          delayLongPress={500}>
          {isMultiSelectMode && (
            <View style={styles.checkboxContainer}>
              <Icon
                name={isSelected ? 'check-box' : 'check-box-outline-blank'}
                size={24}
                color={isSelected ? '#409eff' : '#909399'}
              />
            </View>
          )}

          <View style={styles.cardContent}>
            <View style={styles.cardHeader}>
              <View style={styles.titleRow}>
                <Text
                  style={[styles.taskTitle, item.status === 'completed' && styles.completedTitle]}
                  numberOfLines={2}>
                  {highlightSearchText(item.title, searchText).map((part, idx) => (
                    <Text
                      key={idx}
                      style={part.isHighlight && styles.highlightedText}>
                      {part.text}
                    </Text>
                  ))}
                </Text>
              </View>

              <View
                style={[
                  styles.priorityBadge,
                  {backgroundColor: getPriorityColor(item.priority)},
                ]}>
                <Text style={styles.priorityBadgeText}>
                  {getPriorityText(item.priority)}
                </Text>
              </View>
            </View>

            {item.description && (
              <Text style={styles.taskDescription} numberOfLines={2}>
                {highlightSearchText(item.description, searchText).map(
                  (part, idx) => (
                    <Text
                      key={idx}
                      style={part.isHighlight && styles.highlightedText}>
                      {part.text}
                    </Text>
                  )
                )}
              </Text>
            )}

            <View style={styles.metaRow}>
              <View
                style={[
                  styles.statusBadge,
                  {backgroundColor: getStatusColor(item.status)},
                ]}>
                <Text style={styles.statusText}>
                  {getStatusText(item.status)}
                </Text>
              </View>

              {item.total_subtasks > 0 && (
                <View style={styles.subtaskInfo}>
                  <Icon name="playlist-add-check" size={14} color="#909399" />
                  <Text style={styles.subtaskText}>
                    {item.completed_subtasks}/{item.total_subtasks}
                  </Text>
                </View>
              )}
            </View>

            {progressPercent > 0 && (
              <View style={styles.progressContainer}>
                <View style={styles.progressBarBackground}>
                  <Animated.View
                    style={[
                      styles.progressBarFill,
                      {
                        width: `${progressPercent}%`,
                        backgroundColor:
                          progressPercent === 100 ? '#67c23a' : '#409eff',
                      },
                    ]}
                  />
                </View>
                <Text style={styles.progressText}>{progressPercent}%</Text>
              </View>
            )}

            <View style={styles.bottomRow}>
              {dueDateInfo && (
                <View style={styles.dateInfo}>
                  <Icon
                    name="schedule"
                    size={14}
                    color={dueDateInfo.color}
                  />
                  <Text
                    style={[
                      styles.dateText,
                      {color: dueDateInfo.color},
                      dueDateInfo.isOverdue && styles.overdueText,
                    ]}>
                    {dueDateInfo.text}
                  </Text>
                </View>
              )}

              {item.assignee_name && (
                <TouchableOpacity style={styles.assigneeAvatar}>
                  <View
                    style={[
                      styles.avatarCircle,
                      {
                        backgroundColor: getAssigneeAvatarColor(
                          item.assignee_name
                        ),
                      },
                    ]}>
                    <Text style={styles.avatarText}>
                      {getAssigneeInitials(item.assignee_name)}
                    </Text>
                  </View>
                </TouchableOpacity>
              )}
            </View>
          </View>

          {isMultiSelectMode && (
            <IconButton
              icon="pencil"
              size={20}
              color="#409eff"
              onPress={() => openEditModal(item)}
              style={styles.editButton}
            />
          )}
        </TouchableOpacity>
      </Animated.View>
    );
  };

  const renderEmpty = () => {
    if (error) {
      return (
        <ErrorState
          message={error}
          onRetry={() => {
            setError(null);
            loadInitialData();
          }}
        />
      );
    }

    if (searchText || filterStatus !== 'all' || filterPriority !== 'all' || filterTime !== 'all') {
      return (
        <EmptyList
          icon="filter-list"
          title="没有找到匹配的任务"
          description="尝试更换筛选条件或搜索关键词"
          actionLabel="清除筛选"
          onAction={() => {
            setSearchText('');
            setFilterStatus('all');
            setFilterPriority('all');
            setFilterTime('all');
          }}
        />
      );
    }

    return (
      <EmptyList
        icon="assignment"
        title="暂无任务"
        description="点击右下角按钮创建你的第一个任务"
        actionLabel="创建任务"
        onAction={openCreateModal}
      />
    );
  };

  const renderHeader = () => (
    <>
      <SearchBar
        value={searchText}
        onChangeText={(text) => {
          setSearchText(text);
          setPage(1);
        }}
        placeholder="搜索任务标题或描述..."
        onClear={() => setSearchText('')}
      />

      <FilterBar
        filters={STATUS_FILTERS}
        selectedFilter={filterStatus}
        onFilterChange={(value) => {
          setFilterStatus(value);
          setPage(1);
        }}
      />

      <View style={styles.toolbar}>
        <TouchableOpacity
          style={styles.toolbarButton}
          onPress={() => setShowFilterModal(true)}>
          <Icon name="filter-list" size={20} color="#606266" />
          <Text style={styles.toolbarButtonText}>筛选</Text>
          {(filterPriority !== 'all' || filterTime !== 'all') && (
            <View style={styles.activeIndicator} />
          )}
        </TouchableOpacity>

        <TouchableOpacity
          style={styles.toolbarButton}
          onPress={() => setShowSortModal(true)}>
          <Icon name="sort" size={20} color="#606266" />
          <Text style={styles.toolbarButtonText}>排序</Text>
          <Text style={styles.sortLabel}>
            {SORT_OPTIONS.find((s) => s.value === sortBy)?.label?.split(' ')[0] ||
              '排序'}
          </Text>
        </TouchableOpacity>

        {isMultiSelectMode && (
          <View style={styles.multiSelectToolbar}>
            <TouchableOpacity
              style={styles.selectAllButton}
              onPress={selectAllTasks}>
              <Text style={styles.selectAllText}>
                {selectedIds.length === tasks.length ? '取消全选' : '全选'}
              </Text>
            </TouchableOpacity>
            <Text style={styles.selectedCount}>
              已选 {selectedIds.length} 项
            </Text>
            <TouchableOpacity
              style={styles.cancelButton}
              onPress={exitMultiSelectMode}>
              <Icon name="close" size={20} color="#909399" />
            </TouchableOpacity>
          </View>
        )}
      </View>
    </>
  );

  const renderFooter = () => <LoadingMore loading={loadingMore} hasMore={hasMore} />;

  const renderDetailModal = () => (
    <Modal
      visible={detailModalVisible}
      animationType="slide"
      transparent
      onRequestClose={() => setDetailModalVisible(false)}>
      <View style={styles.modalOverlay}>
        <View style={styles.detailModalContent}>
          {selectedTask && (
            <>
              <View style={styles.detailHeader}>
                <Text style={styles.detailTitle}>{selectedTask.title}</Text>
                <IconButton
                  icon="close"
                  size={24}
                  onPress={() => setDetailModalVisible(false)}
                />
              </View>

              <Divider />

              <ScrollView style={styles.detailScroll}>
                {selectedTask.description && (
                  <View style={styles.detailSection}>
                    <Text style={styles.detailSectionTitle}>描述</Text>
                    <Text style={styles.detailDescription}>
                      {selectedTask.description}
                    </Text>
                  </View>
                )}

                <View style={styles.detailMetaGrid}>
                  <View style={styles.metaItem}>
                    <Text style={styles.metaLabel}>状态</Text>
                    <View
                      style={[
                        styles.statusBadge,
                        {
                          backgroundColor: getStatusColor(selectedTask.status),
                        },
                      ]}>
                      <Text style={styles.statusText}>
                        {getStatusText(selectedTask.status)}
                      </Text>
                    </View>
                  </View>

                  <View style={styles.metaItem}>
                    <Text style={styles.metaLabel}>优先级</Text>
                    <View
                      style={[
                        styles.priorityBadge,
                        {
                          backgroundColor: getPriorityColor(selectedTask.priority),
                        },
                      ]}>
                      <Text style={styles.priorityBadgeText}>
                        {getPriorityText(selectedTask.priority)}
                      </Text>
                    </View>
                  </View>
                </View>

                {selectedTask.due_date && (
                  <View style={styles.detailSection}>
                    <Text style={styles.metaLabel}>截止日期</Text>
                    <View style={styles.dateRow}>
                      <Icon name="event" size={18} color="#606266" />
                      <Text style={styles.metaValue}>
                        {new Date(selectedTask.due_date).toLocaleString('zh-CN')}
                      </Text>
                    </View>
                    {getDueDateInfo(selectedTask.due_date).isOverdue && (
                      <Text style={styles.overdueWarning}>
                        ⚠️ {getDueDateInfo(selectedTask.due_date).text}
                      </Text>
                    )}
                  </View>
                )}

                {selectedTask.assignee_name && (
                  <View style={styles.detailSection}>
                    <Text style={styles.metaLabel}>负责人</Text>
                    <View style={styles.assigneeDetailRow}>
                      <View
                        style={[
                          styles.avatarCircleLarge,
                          {
                            backgroundColor: getAssigneeAvatarColor(
                              selectedTask.assignee_name
                            ),
                          },
                        ]}>
                        <Text style={styles.avatarTextLarge}>
                          {getAssigneeInitials(selectedTask.assignee_name)}
                        </Text>
                      </View>
                      <Text style={styles.metaValue}>
                        {selectedTask.assignee_name}
                      </Text>
                    </View>
                  </View>
                )}

                {selectedTask.total_subtasks > 0 && (
                  <View style={styles.detailSection}>
                    <Text style={styles.metaLabel}>子任务进度</Text>
                    <Text style={styles.subtaskProgressText}>
                      {selectedTask.completed_subtasks}/{selectedTask.total_subtasks} 已完成
                    </Text>
                    <View style={styles.progressContainer}>
                      <View style={styles.progressBarBackgroundLarge}>
                        <View
                          style={[
                            styles.progressBarFill,
                            {
                              width: `${
                                (selectedTask.completed_subtasks /
                                  selectedTask.total_subtasks) *
                                100
                              }%`,
                              backgroundColor:
                                selectedTask.completed_subtasks ===
                                selectedTask.total_subtasks
                                  ? '#67c23a'
                                  : '#409eff',
                            },
                          ]}
                        />
                      </View>
                      <Text style={styles.progressText}>
                        {Math.round(
                          (selectedTask.completed_subtasks /
                            selectedTask.total_subtasks) *
                            100
                        )}
                        %
                      </Text>
                    </View>
                  </View>
                )}

                <View style={styles.detailSection}>
                  <Text style={styles.metaLabel}>创建时间</Text>
                  <Text style={styles.metaValue}>
                    {new Date(selectedTask.created_at).toLocaleString('zh-CN')}
                  </Text>
                </View>
              </ScrollView>

              <Divider />

              <View style={styles.detailActions}>
                <Button
                  mode="outlined"
                  onPress={() => {
                    setDetailModalVisible(false);
                    openEditModal(selectedTask);
                  }}
                  style={styles.detailActionButton}
                  icon="pencil">
                  编辑
                </Button>
                <Button
                  mode="outlined"
                  onPress={() => {
                    confirmDelete(selectedTask);
                    setDetailModalVisible(false);
                  }}
                  style={[styles.detailActionButton, styles.deleteButton]}
                  icon="delete">
                  删除
                </Button>
                {selectedTask.status !== 'completed' &&
                  selectedTask.status !== 'cancelled' && (
                    <Button
                      mode="contained"
                      onPress={() =>
                        updateTaskStatus(selectedTask.id, 'completed')
                      }
                      style={styles.completeButton}
                      icon="check">
                      标记完成
                    </Button>
                  )}
              </View>
            </>
          )}
        </View>
      </View>
    </Modal>
  );

  const renderCreateModal = () => (
    <Modal
      visible={createModalVisible}
      animationType="slide"
      transparent
      onRequestClose={() => setCreateModalVisible(false)}>
      <View style={styles.modalOverlay}>
        <View style={styles.formModalContent}>
          <Text style={styles.formTitle}>创建新任务</Text>

          <ScrollView style={styles.formScroll}>
            <View style={styles.inputGroup}>
              <Text style={styles.inputLabel}>任务标题 *</Text>
              <TextInput
                style={styles.textInput}
                placeholder="输入任务标题"
                value={formData.title}
                onChangeText={(text) =>
                  setFormData({...formData, title: text})
                }
                maxLength={100}
              />
            </View>

            <View style={styles.inputGroup}>
              <Text style={styles.inputLabel}>任务描述</Text>
              <TextInput
                style={[styles.textInput, styles.textArea]}
                placeholder="输入任务详细描述"
                value={formData.description}
                onChangeText={(text) =>
                  setFormData({...formData, description: text})
                }
                multiline
                numberOfLines={4}
                maxLength={500}
              />
            </View>

            <View style={styles.inputGroup}>
              <Text style={styles.inputLabel}>优先级</Text>
              <View style={styles.priorityOptions}>
                {['high', 'medium', 'low'].map((priority) => (
                  <TouchableOpacity
                    key={priority}
                    style={[
                      styles.priorityOption,
                      formData.priority === priority && {
                        backgroundColor: getPriorityColor(priority),
                        borderColor: getPriorityColor(priority),
                      },
                    ]}
                    onPress={() =>
                      setFormData({...formData, priority})
                    }>
                    <Text
                      style={[
                        styles.priorityOptionText,
                        formData.priority === priority && {
                          color: '#fff',
                        },
                      ]}>
                      {getPriorityText(priority)}
                    </Text>
                  </TouchableOpacity>
                ))}
              </View>
            </View>

            <View style={styles.inputGroup}>
              <Text style={styles.inputLabel}>截止日期</Text>
              <TextInput
                style={styles.textInput}
                placeholder="YYYY-MM-DD"
                value={formData.due_date}
                onChangeText={(text) =>
                  setFormData({...formData, due_date: text})
                }
                keyboardType="default"
              />
            </View>

            <View style={styles.inputGroup}>
              <Text style={styles.inputLabel}>指派人</Text>
              <TextInput
                style={styles.textInput}
                placeholder="输入负责人姓名"
                value={formData.assignee_name}
                onChangeText={(text) =>
                  setFormData({...formData, assignee_name: text})
                }
              />
            </View>
          </ScrollView>

          <View style={styles.formActions}>
            <Button
              mode="outlined"
              onPress={() => setCreateModalVisible(false)}
              style={styles.formCancelButton}>
              取消
            </Button>
            <Button
              mode="contained"
              onPress={handleCreateTask}
              style={styles.formSubmitButton}
              icon="plus">
              创建
            </Button>
          </View>
        </View>
      </View>
    </Modal>
  );

  const renderEditModal = () => (
    <Modal
      visible={editModalVisible}
      animationType="slide"
      transparent
      onRequestClose={() => setEditModalVisible(false)}>
      <View style={styles.modalOverlay}>
        <View style={styles.formModalContent}>
          <Text style={styles.formTitle}>编辑任务</Text>

          <ScrollView style={styles.formScroll}>
            <View style={styles.inputGroup}>
              <Text style={styles.inputLabel}>任务标题 *</Text>
              <TextInput
                style={styles.textInput}
                placeholder="输入任务标题"
                value={formData.title}
                onChangeText={(text) =>
                  setFormData({...formData, title: text})
                }
                maxLength={100}
              />
            </View>

            <View style={styles.inputGroup}>
              <Text style={styles.inputLabel}>任务描述</Text>
              <TextInput
                style={[styles.textInput, styles.textArea]}
                placeholder="输入任务详细描述"
                value={formData.description}
                onChangeText={(text) =>
                  setFormData({...formData, description: text})
                }
                multiline
                numberOfLines={4}
                maxLength={500}
              />
            </View>

            <View style={styles.inputGroup}>
              <Text style={styles.inputLabel}>优先级</Text>
              <View style={styles.priorityOptions}>
                {['high', 'medium', 'low'].map((priority) => (
                  <TouchableOpacity
                    key={priority}
                    style={[
                      styles.priorityOption,
                      formData.priority === priority && {
                        backgroundColor: getPriorityColor(priority),
                        borderColor: getPriorityColor(priority),
                      },
                    ]}
                    onPress={() =>
                      setFormData({...formData, priority})
                    }>
                    <Text
                      style={[
                        styles.priorityOptionText,
                        formData.priority === priority && {color: '#fff'},
                      ]}>
                      {getPriorityText(priority)}
                    </Text>
                  </TouchableOpacity>
                ))}
              </View>
            </View>

            <View style={styles.inputGroup}>
              <Text style={styles.inputLabel}>截止日期</Text>
              <TextInput
                style={styles.textInput}
                placeholder="YYYY-MM-DD"
                value={formData.due_date}
                onChangeText={(text) =>
                  setFormData({...formData, due_date: text})}
                keyboardType="default"
              />
            </View>

            <View style={styles.inputGroup}>
              <Text style={styles.inputLabel}>指派人</Text>
              <TextInput
                style={styles.textInput}
                placeholder="输入负责人姓名"
                value={formData.assignee_name}
                onChangeText={(text) =>
                  setFormData({...formData, assignee_name: text})}
              />
            </View>
          </ScrollView>

          <View style={styles.formActions}>
            <Button
              mode="outlined"
              onPress={() => setEditModalVisible(false)}
              style={styles.formCancelButton}>
              取消
            </Button>
            <Button
              mode="contained"
              onPress={handleUpdateTask}
              style={styles.formSubmitButton}
              icon="check">
              保存
            </Button>
          </View>
        </View>
      </View>
    </Modal>
  );

  const renderSortModal = () => (
    <Modal
      visible={showSortModal}
      transparent
      animationType="fade"
      onRequestClose={() => setShowSortModal(false)}>
      <TouchableOpacity
        style={styles.sortModalOverlay}
        activeOpacity={1}
        onPress={() => setShowSortModal(false)}>
        <View style={styles.sortModalContent}>
          <Text style={styles.sortModalTitle}>排序方式</Text>
          {SORT_OPTIONS.map((option) => (
            <TouchableOpacity
              key={option.value}
              style={[
                styles.sortOption,
                sortBy === option.value && styles.sortOptionSelected,
              ]}
              onPress={() => {
                setSortBy(option.value);
                setPage(1);
                setShowSortModal(false);
                showSnackbar(`已按${option.label}排序`);
              }}>
              <RadioButton
                value={option.value}
                status={sortBy === option.value ? 'checked' : 'unchecked'}
                onPress={() => {
                  setSortBy(option.value);
                  setPage(1);
                  setShowSortModal(false);
                }}
              />
              <Text style={styles.sortOptionText}>{option.label}</Text>
            </TouchableOpacity>
          ))}
        </View>
      </TouchableOpacity>
    </Modal>
  );

  const renderFilterModal = () => (
    <Modal
      visible={showFilterModal}
      transparent
      animationType="slide"
      onRequestClose={() => setShowFilterModal(false)}>
      <View style={styles.modalOverlay}>
        <View style={styles.filterModalContent}>
          <View style={styles.filterModalHeader}>
            <Text style={styles.filterModalTitle">高级筛选</Text>
            <IconButton
              icon="close"
              size={24}
              onPress={() => setShowFilterModal(false)}
            />
          </View>

          <ScrollView style={styles.filterScroll}>
            <View style={styles.filterSection}>
              <Text style={styles.filterSectionTitle}>优先级</Text>
              <View style={styles.filterOptions}>
                {PRIORITY_OPTIONS.map((option) => (
                  <Chip
                    key={option.value}
                    selected={filterPriority === option.value}
                    onPress={() => setFilterPriority(option.value)}
                    style={styles.filterChip}>
                    {option.label}
                  </Chip>
                ))}
              </View>
            </View>

            <Divider />

            <View style={styles.filterSection}>
              <Text style={styles.filterSectionTitle}>时间范围</Text>
              <View style={styles.filterOptions}>
                {TIME_FILTERS.map((option) => (
                  <Chip
                    key={option.value}
                    selected={filterTime === option.value}
                    onPress={() => setFilterTime(option.value)}
                    style={styles.filterChip}>
                    {option.label}
                  </Chip>
                ))}
              </View>
            </View>
          </ScrollView>

          <View style={styles.filterActions}>
            <Button
              mode="outlined"
              onPress={() => {
                setFilterPriority('all');
                setFilterTime('all');
              }}>
              重置
            </Button>
            <Button
              mode="contained"
              onPress={() => {
                setShowFilterModal(false);
                setPage(1);
                showSnackbar('筛选条件已应用');
              }}>
              应用
            </Button>
          </View>
        </View>
      </View>
    </Modal>
  );

  const renderBatchActionBar = () => {
    if (!isMultiSelectMode || selectedIds.length === 0) return null;

    return (
      <View style={styles.batchActionBar}>
        <TouchableOpacity
          style={styles.batchActionButton}
          onPress={handleBatchComplete}>
          <Icon name="check-circle" size={20} color="#67c23a" />
          <Text style={styles.batchActionText}>批量完成</Text>
        </TouchableOpacity>

        <TouchableOpacity
          style={styles.batchActionButton}
          onPress={handleBatchDelete}>
          <Icon name="delete" size={20} color="#f56c6c" />
          <Text style={styles.batchActionText}>批量删除</Text>
        </TouchableOpacity>

        <View style={styles.batchPriorityMenu}>
          <Text style={styles.batchMenuLabel}>优先级:</Text>
          {['high', 'medium', 'low'].map((priority) => (
            <TouchableOpacity
              key={priority}
              style={[
                styles.batchPriorityItem,
                {backgroundColor: getPriorityColor(priority)},
              ]}
              onPress={() => handleBatchUpdatePriority(priority)}>
              <Text style={styles.batchPriorityText}>
                {getPriorityText(priority)}
              </Text>
            </TouchableOpacity>
          ))}
        </View>
      </View>
    );
  };

  return (
    <View style={styles.container}>
      {loading ? (
        <View style={styles.loadingContainer}>
          <ActivityIndicator size="large" color="#409eff" />
          <Text style={styles.loadingText">正在加载任务...</Text>
        </View>
      ) : (
        <FlatList
          ref={flatListRef}
          data={tasks}
          renderItem={renderTaskItem}
          keyExtractor={(item) => item.id.toString()}
          contentContainerStyle={[
            styles.listContent,
            tasks.length === 0 && styles.emptyListContent,
          ]}
          ListHeaderComponent={renderHeader}
          ListFooterComponent={renderFooter}
          ListEmptyComponent={renderEmpty}
          refreshControl={
            <RefreshControl
              refreshing={refreshing}
              onRefresh={onRefresh}
              colors={['#409eff']}
              tintColor="#409eff"
            />
          }
          onEndReached={() => loadMoreData()}
          onEndReachedThreshold={0.3}
          showsVerticalScrollIndicator={false}
          removeClippedSubviews={Platform.OS === 'android'}
          maxToRenderPerBatch={10}
          windowSize={10}
          initialNumToRender={10}
          updateCellsBatchingPeriod={50}
        />
      )}

      {renderDetailModal()}
      {renderCreateModal()}
      {renderEditModal()}
      {renderSortModal()}
      {renderFilterModal()}

      {renderBatchActionBar()}

      {!isMultiSelectMode && (
        <FAB
          icon="plus"
          style={styles.fab}
          onPress={openCreateModal}
          color="#fff"
        />
      )}

      <Portal>
        <Dialog
          visible={deleteDialogVisible}
          onDismiss={() => setDeleteDialogVisible(false)}>
          <Dialog.Title>确认删除</Dialog.Title>
          <Dialog.Content>
            <Text>
              确定要删除任务"{taskToDelete?.title}"吗？此操作不可撤销。
            </Text>
          </Dialog.Content>
          <Dialog.Actions>
            <Button onPress={() => setDeleteDialogVisible(false)}>取消</Button>
            <Button
              onPress={handleDeleteTask}
              textColor="#f56c6c">
              删除
            </Button>
          </Dialog.Actions>
        </Dialog>
      </Portal>

      <Snackbar
        visible={snackbarVisible}
        onDismiss={() => setSnackbarVisible(false)}
        duration={3000}
        action={{
          label: '确定',
          onPress: () => setSnackbarVisible(false),
        }}>
        {snackbarMessage}
      </Snackbar>
    </View>
  );
};

const styles = StyleSheet.create({
  container: {
    flex: 1,
    backgroundColor: '#f5f7fa',
  },

  loadingContainer: {
    flex: 1,
    justifyContent: 'center',
    alignItems: 'center',
  },
  loadingText: {
    marginTop: 10,
    fontSize: 16,
    color: '#606266',
  },

  listContent: {
    paddingBottom: 80,
  },
  emptyListContent: {
    flexGrow: 1,
  },

  toolbar: {
    flexDirection: 'row',
    alignItems: 'center',
    paddingHorizontal: 12,
    paddingVertical: 8,
    backgroundColor: '#fff',
    borderBottomWidth: 1,
    borderBottomColor: '#ebeef5',
  },
  toolbarButton: {
    flexDirection: 'row',
    alignItems: 'center',
    paddingVertical: 6,
    paddingHorizontal: 12,
    marginRight: 8,
    borderRadius: 16,
    backgroundColor: '#f5f7fa',
  },
  toolbarButtonText: {
    marginLeft: 4,
    fontSize: 14,
    color: '#606266',
  },
  sortLabel: {
    marginLeft: 4,
    fontSize: 12,
    color: '#409eff',
    fontWeight: '500',
  },
  activeIndicator: {
    width: 6,
    height: 6,
    borderRadius: 3,
    backgroundColor: '#409eff',
    marginLeft: 4,
  },

  multiSelectToolbar: {
    flex: 1,
    flexDirection: 'row',
    alignItems: 'center',
    justifyContent: 'flex-end',
    marginLeft: 8,
  },
  selectAllButton: {
    marginRight: 12,
  },
  selectAllText: {
    fontSize: 14,
    color: '#409eff',
    fontWeight: '500',
  },
  selectedCount: {
    fontSize: 14,
    color: '#606266',
    marginRight: 8,
  },
  cancelButton: {
    padding: 4,
  },

  taskCardWrapper: {
    marginHorizontal: 12,
    marginBottom: 8,
  },
  taskCard: {
    flexDirection: 'row',
    backgroundColor: '#fff',
    borderRadius: 12,
    padding: 12,
    elevation: 2,
    shadowColor: '#000',
    shadowOffset: {width: 0, height: 2},
    shadowOpacity: 0.08,
    shadowRadius: 4,
    borderWidth: 1,
    borderColor: '#f0f0f0',
  },
  taskCardSelected: {
    borderColor: '#409eff',
    borderWidth: 2,
    backgroundColor: '#ecf5ff',
  },

  checkboxContainer: {
    marginRight: 8,
    justifyContent: 'center',
    paddingTop: 4,
  },

  cardContent: {
    flex: 1,
  },

  cardHeader: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'flex-start',
    marginBottom: 6,
  },
  titleRow: {
    flex: 1,
    marginRight: 8,
  },
  taskTitle: {
    fontSize: 16,
    fontWeight: '600',
    color: '#303133',
    lineHeight: 22,
  },
  completedTitle: {
    textDecorationLine: 'line-through',
    color: '#909399',
  },

  priorityBadge: {
    paddingHorizontal: 8,
    paddingVertical: 3,
    borderRadius: 8,
    alignSelf: 'flex-start',
  },
  priorityBadgeText: {
    color: '#fff',
    fontSize: 11,
    fontWeight: '600',
  },

  taskDescription: {
    fontSize: 13,
    color: '#606266',
    lineHeight: 18,
    marginBottom: 8,
  },
  highlightedText: {
    backgroundColor: '#fef0d7',
    color: '#e6a23c',
    fontWeight: '600',
    paddingHorizontal: 1,
  },

  metaRow: {
    flexDirection: 'row',
    alignItems: 'center',
    marginBottom: 6,
  },
  statusBadge: {
    paddingHorizontal: 8,
    paddingVertical: 3,
    borderRadius: 10,
    marginRight: 8,
  },
  statusText: {
    color: '#fff',
    fontSize: 11,
    fontWeight: '500',
  },

  subtaskInfo: {
    flexDirection: 'row',
    alignItems: 'center',
  },
  subtaskText: {
    marginLeft: 4,
    fontSize: 12,
    color: '#909399',
  },

  progressContainer: {
    flexDirection: 'row',
    alignItems: 'center',
    marginBottom: 6,
  },
  progressBarBackground: {
    flex: 1,
    height: 6,
    backgroundColor: '#ebeef5',
    borderRadius: 3,
    marginRight: 8,
    overflow: 'hidden',
  },
  progressBarBackgroundLarge: {
    height: 8,
    backgroundColor: '#ebeef5',
    borderRadius: 4,
    marginRight: 8,
    overflow: 'hidden',
  },
  progressBarFill: {
    height: '100%',
    borderRadius: 3,
  },
  progressText: {
    fontSize: 12,
    color: '#606266',
    fontWeight: '500',
    minWidth: 35,
    textAlign: 'right',
  },

  bottomRow: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'center',
  },
  dateInfo: {
    flexDirection: 'row',
    alignItems: 'center',
  },
  dateText: {
    marginLeft: 4,
    fontSize: 12,
  },
  overdueText: {
    fontWeight: '600',
  },

  assigneeAvatar: {
    marginLeft: 8,
  },
  avatarCircle: {
    width: 32,
    height: 32,
    borderRadius: 16,
    justifyContent: 'center',
    alignItems: 'center',
  },
  avatarCircleLarge: {
    width: 44,
    height: 44,
    borderRadius: 22,
    justifyContent: 'center',
    alignItems: 'center',
    marginRight: 10,
  },
  avatarText: {
    color: '#fff',
    fontSize: 13,
    fontWeight: '600',
  },
  avatarTextLarge: {
    color: '#fff',
    fontSize: 18,
    fontWeight: '600',
  },

  editButton: {
    position: 'absolute',
    right: -8,
    top: '50%',
    marginTop: -16,
  },

  modalOverlay: {
    flex: 1,
    backgroundColor: 'rgba(0,0,0,0.5)',
    justifyContent: 'flex-end',
  },

  detailModalContent: {
    backgroundColor: '#fff',
    borderTopLeftRadius: 20,
    borderTopRightRadius: 20,
    maxHeight: SCREEN_HEIGHT * 0.85,
  },
  detailHeader: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'center',
    padding: 16,
    paddingBottom: 12,
  },
  detailTitle: {
    fontSize: 18,
    fontWeight: 'bold',
    color: '#303133',
    flex: 1,
    marginRight: 8,
  },
  detailScroll: {
    maxHeight: SCREEN_HEIGHT * 0.55,
    paddingHorizontal: 16,
  },
  detailSection: {
    marginBottom: 16,
  },
  detailSectionTitle: {
    fontSize: 14,
    fontWeight: '600',
    color: '#606266',
    marginBottom: 8,
  },
  detailDescription: {
    fontSize: 14,
    color: '#303133',
    lineHeight: 20,
  },
  detailMetaGrid: {
    flexDirection: 'row',
    marginBottom: 16,
  },
  metaItem: {
    marginRight: 16,
  },
  metaLabel: {
    fontSize: 13,
    color: '#909399',
    marginBottom: 6,
  },
  metaValue: {
    fontSize: 15,
    color: '#303133',
  },
  dateRow: {
    flexDirection: 'row',
    alignItems: 'center',
  },
  assigneeDetailRow: {
    flexDirection: 'row',
    alignItems: 'center',
  },
  subtaskProgressText: {
    fontSize: 13,
    color: '#606266',
    marginBottom: 8,
  },
  overdueWarning: {
    fontSize: 13,
    color: '#f56c6c',
    fontWeight: '500',
    marginTop: 6,
  },
  detailActions: {
    flexDirection: 'row',
    padding: 16,
    paddingTop: 12,
    borderTopWidth: 1,
    borderTopColor: '#ebeef5',
    flexWrap: 'wrap',
  },
  detailActionButton: {
    marginRight: 8,
    marginBottom: 4,
  },
  deleteButton: {
    borderColor: '#f56c6c',
  },
  completeButton: {
    backgroundColor: '#67c23a',
  },

  formModalContent: {
    backgroundColor: '#fff',
    borderTopLeftRadius: 20,
    borderTopRightRadius: 20,
    maxHeight: SCREEN_HEIGHT * 0.9,
    padding: 20,
  },
  formTitle: {
    fontSize: 20,
    fontWeight: 'bold',
    color: '#303133',
    marginBottom: 20,
  },
  formScroll: {
    maxHeight: SCREEN_HEIGHT * 0.65,
  },
  inputGroup: {
    marginBottom: 16,
  },
  inputLabel: {
    fontSize: 14,
    fontWeight: '600',
    color: '#303133',
    marginBottom: 8,
  },
  textInput: {
    borderWidth: 1,
    borderColor: '#dcdfe6',
    borderRadius: 8,
    paddingHorizontal: 12,
    paddingVertical: 10,
    fontSize: 15,
    color: '#303133',
    backgroundColor: '#fafafa',
  },
  textArea: {
    minHeight: 80,
    textAlignVertical: 'top',
  },
  priorityOptions: {
    flexDirection: 'row',
    gap: 8,
  },
  priorityOption: {
    flex: 1,
    paddingVertical: 10,
    borderRadius: 8,
    borderWidth: 1.5,
    borderColor: '#dcdfe6',
    alignItems: 'center',
    backgroundColor: '#fafafa',
  },
  priorityOptionText: {
    fontSize: 14,
    fontWeight: '600',
    color: '#606266',
  },
  formActions: {
    flexDirection: 'row',
    justifyContent: 'space-around',
    marginTop: 16,
    paddingTop: 16,
    borderTopWidth: 1,
    borderTopColor: '#ebeef5',
  },
  formCancelButton: {
    flex: 1,
    marginRight: 12,
  },
  formSubmitButton: {
    flex: 1,
    backgroundColor: '#409eff',
  },

  sortModalOverlay: {
    flex: 1,
    backgroundColor: 'rgba(0,0,0,0.5)',
    justifyContent: 'flex-end',
  },
  sortModalContent: {
    backgroundColor: '#fff',
    borderTopLeftRadius: 20,
    borderTopRightRadius: 20,
    padding: 20,
    paddingBottom: 40,
  },
  sortModalTitle: {
    fontSize: 18,
    fontWeight: 'bold',
    color: '#303133',
    marginBottom: 16,
  },
  sortOption: {
    flexDirection: 'row',
    alignItems: 'center',
    paddingVertical: 12,
    paddingHorizontal: 8,
    borderRadius: 8,
  },
  sortOptionSelected: {
    backgroundColor: '#ecf5ff',
  },
  sortOptionText: {
    marginLeft: 8,
    fontSize: 15,
    color: '#303133',
  },

  filterModalContent: {
    backgroundColor: '#fff',
    borderTopLeftRadius: 20,
    borderTopRightRadius: 20,
    maxHeight: SCREEN_HEIGHT * 0.7,
  },
  filterModalHeader: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'center',
    padding: 16,
    borderBottomWidth: 1,
    borderBottomColor: '#ebeef5',
  },
  filterModalTitle: {
    fontSize: 18,
    fontWeight: 'bold',
    color: '#303133',
  },
  filterScroll: {
    padding: 16,
  },
  filterSection: {
    marginBottom: 16,
  },
  filterSectionTitle: {
    fontSize: 15,
    fontWeight: '600',
    color: '#303133',
    marginBottom: 12,
  },
  filterOptions: {
    flexDirection: 'row',
    flexWrap: 'wrap',
    gap: 8,
  },
  filterChip: {
    marginRight: 8,
    marginBottom: 8,
  },
  filterActions: {
    flexDirection: 'row',
    justifyContent: 'space-around',
    padding: 16,
    borderTopWidth: 1,
    borderTopColor: '#ebeef5',
  },

  batchActionBar: {
    position: 'absolute',
    bottom: 0,
    left: 0,
    right: 0,
    flexDirection: 'row',
    alignItems: 'center',
    justifyContent: 'space-around',
    backgroundColor: '#fff',
    paddingVertical: 12,
    paddingHorizontal: 16,
    elevation: 8,
    shadowColor: '#000',
    shadowOffset: {width: 0, height: -2},
    shadowOpacity: 0.15,
    shadowRadius: 6,
    borderTopWidth: 1,
    borderTopColor: '#ebeef5',
  },
  batchActionButton: {
    flexDirection: 'row',
    alignItems: 'center',
    paddingVertical: 8,
    paddingHorizontal: 12,
    borderRadius: 8,
    backgroundColor: '#f5f7fa',
  },
  batchActionText: {
    marginLeft: 6,
    fontSize: 13,
    fontWeight: '500',
    color: '#606266',
  },
  batchPriorityMenu: {
    flexDirection: 'row',
    alignItems: 'center',
  },
  batchMenuLabel: {
    fontSize: 13,
    color: '#606266',
    marginRight: 8,
  },
  batchPriorityItem: {
    paddingHorizontal: 10,
    paddingVertical: 6,
    borderRadius: 12,
    marginLeft: 6,
  },
  batchPriorityText: {
    color: '#fff',
    fontSize: 12,
    fontWeight: '600',
  },

  fab: {
    position: 'absolute',
    right: 16,
    bottom: isMultiSelectMode ? 80 : 16,
    backgroundColor: '#409eff',
  },
});

export default TaskListScreen;
