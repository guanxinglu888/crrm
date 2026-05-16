import React, {useState, useEffect} from 'react';
import {
  View,
  Text,
  StyleSheet,
  TouchableOpacity,
  ScrollView,
  SafeAreaView,
  RefreshControl,
} from 'react-native';
import Icon from 'react-native-vector-icons/MaterialIcons';
import AsyncStorage from '@react-native-async-storage/async-storage';
import {Colors, FontSize, Spacing, BorderRadius} from '../theme';

const HomeScreen = ({navigation}) => {
  const [stats, setStats] = useState({
    leadCount: 24,
    opportunityCount: 16,
    contractCount: 8,
    renewalCount: 5,
    customerCount: 156,
    taskCount: 32,
    todayTasks: 7,
    overdueTasks: 2,
    completedTasks: 18,
    monthRevenue: 258000,
    targetProgress: 72,
  });
  const [refreshing, setRefreshing] = useState(false);
  const [userName, setUserName] = useState('');

  useEffect(() => {
    loadUserInfo();
  }, []);

  const loadUserInfo = async () => {
    try {
      const info = await AsyncStorage.getItem('userInfo');
      if (info) {
        const user = JSON.parse(info);
        setUserName(user.real_name || user.username || '用户');
      }
    } catch (error) {
      console.error('读取用户信息失败:', error);
    }
  };

  const onRefresh = () => {
    setRefreshing(true);
    setTimeout(() => {
      setRefreshing(false);
    }, 1000);
  };

  const quickActions = [
    {id: 1, name: '新建线索', icon: 'person-add', color: '#67c23a', bgColor: '#f0f9eb', route: 'LeadList'},
    {id: 2, name: '新建商机', icon: 'trending-up', color: '#e6a23c', bgColor: '#fdf6ec', route: 'OpportunityList'},
    {id: 3, name: '新建合同', icon: 'description', color: '#f56c6c', bgColor: '#fef0f0', route: 'ContractList'},
    {id: 4, name: '今日待办', icon: 'today', color: '#409eff', bgColor: '#ecf5ff', route: 'TaskList'},
    {id: 5, name: '我的客户', icon: 'people', color: '#67c23a', bgColor: '#f0f9eb', route: 'CustomerList'},
    {id: 6, name: '回访计划', icon: 'phone', color: '#e6a23c', bgColor: '#fdf6ec', route: 'FollowUp'},
    {id: 7, name: '续费提醒', icon: 'replay', color: '#f56c6c', bgColor: '#fef0f0', route: 'RenewalList'},
    {id: 8, name: '审批管理', icon: 'assignment-turned-in', color: '#e6a23c', bgColor: '#fdf6ec', route: 'ApprovalList'},
  ];

  const statCards = [
    {label: '线索', value: stats.leadCount, icon: 'assignment', color: '#67c23a'},
    {label: '商机', value: stats.opportunityCount, icon: 'show-chart', color: '#e6a23c'},
    {label: '合同', value: stats.contractCount, icon: 'description', color: '#f56c6c'},
    {label: '客户', value: stats.customerCount, icon: 'people', color: '#409eff'},
  ];

  const renderStatCard = (item, index) => (
    <TouchableOpacity
      key={index}
      style={[styles.statCard, index === 0 && styles.statCardFirst]}
      activeOpacity={0.7}>
      <View style={[styles.statIconBg, {backgroundColor: item.color + '15'}]}>
        <Icon name={item.icon} size={20} color={item.color} />
      </View>
      <Text style={[styles.statValue, {color: item.color}]}>{item.value}</Text>
      <Text style={styles.statLabel}>{item.label}</Text>
    </TouchableOpacity>
  );

  const renderQuickAction = (action) => (
    <TouchableOpacity
      key={action.id}
      style={styles.quickActionItem}
      onPress={() => navigation.navigate(action.route)}
      activeOpacity={0.7}>
      <View style={[styles.quickActionIcon, {backgroundColor: action.bgColor}]}>
        <Icon name={action.icon} size={22} color={action.color} />
      </View>
      <Text style={styles.quickActionText} numberOfLines={1}>{action.name}</Text>
    </TouchableOpacity>
  );

  const getGreeting = () => {
    const hour = new Date().getHours();
    if (hour < 6) return '夜深了';
    if (hour < 12) return '早上好';
    if (hour < 14) return '中午好';
    if (hour < 18) return '下午好';
    if (hour < 22) return '晚上好';
    return '夜深了';
  };

  return (
    <SafeAreaView style={styles.container}>
      <ScrollView
        style={styles.scrollView}
        showsVerticalScrollIndicator={false}
        refreshControl={
          <RefreshControl refreshing={refreshing} onRefresh={onRefresh} colors={[Colors.primary]} />
        }>
        
        {/* 头部区域 */}
        <View style={styles.header}>
          <View style={styles.headerTop}>
            <View style={styles.headerLeft}>
              <Text style={styles.greeting}>{getGreeting()}，</Text>
              <Text style={styles.userName}>{userName || '用户'}</Text>
            </View>
            <TouchableOpacity
              style={styles.avatarBtn}
              onPress={() => navigation.navigate('Profile')}
              activeOpacity={0.7}>
              <Icon name="account-circle" size={44} color="#fff" />
            </TouchableOpacity>
          </View>
        </View>

        {/* 统计卡片 */}
        <View style={styles.statsContainer}>
          {statCards.map((card, index) => renderStatCard(card, index))}
        </View>

        {/* 快捷操作 */}
        <View style={styles.section}>
          <Text style={styles.sectionTitle}>快捷操作</Text>
          <View style={styles.quickActionsGrid}>
            {quickActions.map((action) => renderQuickAction(action))}
          </View>
        </View>

        {/* 快捷功能入口 */}
        <View style={styles.section}>
          <Text style={styles.sectionTitle}>功能导航</Text>
          <View style={styles.navigationGrid}>
            <TouchableOpacity style={styles.navItem} onPress={() => navigation.navigate('CustomerList')}>
              <View style={[styles.navIcon, {backgroundColor: '#ecf5ff'}]}>
                <Icon name="people" size={24} color={Colors.primary} />
              </View>
              <Text style={styles.navText}>客户管理</Text>
            </TouchableOpacity>
            <TouchableOpacity style={styles.navItem} onPress={() => navigation.navigate('LeadList')}>
              <View style={[styles.navIcon, {backgroundColor: '#f0f9eb'}]}>
                <Icon name="person-add" size={24} color="#67c23a" />
              </View>
              <Text style={styles.navText}>线索管理</Text>
            </TouchableOpacity>
            <TouchableOpacity style={styles.navItem} onPress={() => navigation.navigate('OpportunityList')}>
              <View style={[styles.navIcon, {backgroundColor: '#fdf6ec'}]}>
                <Icon name="trending-up" size={24} color="#e6a23c" />
              </View>
              <Text style={styles.navText}>商机管理</Text>
            </TouchableOpacity>
            <TouchableOpacity style={styles.navItem} onPress={() => navigation.navigate('ContractList')}>
              <View style={[styles.navIcon, {backgroundColor: '#fef0f0'}]}>
                <Icon name="description" size={24} color="#f56c6c" />
              </View>
              <Text style={styles.navText}>合同管理</Text>
            </TouchableOpacity>
          </View>
        </View>

        <View style={{height: 100}} />
      </ScrollView>

      {/* 底部导航栏 */}
      <View style={styles.bottomNav}>
        {[
          {name: '首页', icon: 'home', route: 'Home', active: true},
          {name: '客户', icon: 'people', route: 'CustomerList'},
          {name: '商机', icon: 'trending-up', route: 'OpportunityList'},
          {name: '任务', icon: 'work', route: 'TaskList'},
          {name: '我的', icon: 'person', route: 'Profile'},
        ].map((tab, index) => (
          <TouchableOpacity
            key={index}
            style={[styles.navItemBottom, tab.active && styles.navItemActive]}
            onPress={() => navigation.navigate(tab.route)}
            activeOpacity={0.7}>
            <Icon name={tab.icon} size={24} color={tab.active ? Colors.primary : Colors.textPlaceholder} />
            <Text style={[styles.navTextBottom, tab.active && styles.navTextActive]}>{tab.name}</Text>
          </TouchableOpacity>
        ))}
      </View>
    </SafeAreaView>
  );
};

const styles = StyleSheet.create({
  container: {
    flex: 1,
    backgroundColor: Colors.bgTertiary,
  },
  scrollView: {
    flex: 1,
  },
  header: {
    backgroundColor: Colors.primary,
    paddingTop: Spacing.lg,
    paddingBottom: Spacing.xxl * 1.5,
    paddingHorizontal: Spacing.lg,
    borderBottomLeftRadius: BorderRadius.xl,
    borderBottomRightRadius: BorderRadius.xl,
  },
  headerTop: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'center',
  },
  headerLeft: {
    flex: 1,
  },
  greeting: {
    fontSize: FontSize.lg,
    color: 'rgba(255,255,255,0.85)',
    marginBottom: 2,
  },
  userName: {
    fontSize: FontSize.xxxl,
    fontWeight: 'bold',
    color: '#fff',
  },
  avatarBtn: {
    width: 54,
    height: 54,
    borderRadius: 27,
    backgroundColor: 'rgba(255,255,255,0.2)',
    justifyContent: 'center',
    alignItems: 'center',
  },
  statsContainer: {
    flexDirection: 'row',
    marginHorizontal: Spacing.lg,
    marginTop: -Spacing.xxl,
    backgroundColor: '#fff',
    borderRadius: BorderRadius.xl,
    padding: Spacing.lg,
    elevation: 4,
    shadowColor: '#000',
    shadowOffset: {width: 0, height: 4},
    shadowOpacity: 0.12,
    shadowRadius: 8,
  },
  statCard: {
    flex: 1,
    alignItems: 'center',
    borderLeftWidth: 1,
    borderColor: Colors.borderLight,
    paddingLeft: Spacing.sm,
  },
  statCardFirst: {
    borderLeftWidth: 0,
    paddingLeft: 0,
  },
  statIconBg: {
    width: 42,
    height: 42,
    borderRadius: 21,
    justifyContent: 'center',
    alignItems: 'center',
    marginBottom: Spacing.sm,
  },
  statValue: {
    fontSize: FontSize.xxl,
    fontWeight: 'bold',
    marginBottom: 2,
  },
  statLabel: {
    fontSize: FontSize.sm,
    color: Colors.textSecondary,
  },
  section: {
    backgroundColor: '#fff',
    marginHorizontal: Spacing.lg,
    marginTop: Spacing.md,
    borderRadius: BorderRadius.xl,
    padding: Spacing.lg,
  },
  sectionTitle: {
    fontSize: FontSize.lg,
    fontWeight: '700',
    color: Colors.textPrimary,
    marginBottom: Spacing.lg,
  },
  quickActionsGrid: {
    flexDirection: 'row',
    flexWrap: 'wrap',
    justifyContent: 'space-between',
  },
  quickActionItem: {
    width: '25%',
    alignItems: 'center',
    marginBottom: Spacing.lg,
  },
  quickActionIcon: {
    width: 50,
    height: 50,
    borderRadius: 25,
    justifyContent: 'center',
    alignItems: 'center',
    marginBottom: Spacing.sm,
  },
  quickActionText: {
    fontSize: FontSize.sm,
    color: Colors.textPrimary,
    textAlign: 'center',
    fontWeight: '500',
  },
  navigationGrid: {
    flexDirection: 'row',
    justifyContent: 'space-between',
  },
  navItem: {
    width: '22%',
    alignItems: 'center',
  },
  navIcon: {
    width: 52,
    height: 52,
    borderRadius: 16,
    justifyContent: 'center',
    alignItems: 'center',
    marginBottom: Spacing.sm,
  },
  navText: {
    fontSize: FontSize.sm,
    color: Colors.textPrimary,
    fontWeight: '500',
  },
  bottomNav: {
    position: 'absolute',
    bottom: 0,
    left: 0,
    right: 0,
    flexDirection: 'row',
    backgroundColor: '#fff',
    borderTopWidth: 1,
    borderTopColor: Colors.borderLight,
    elevation: 10,
    shadowColor: '#000',
    shadowOffset: {width: 0, height: -2},
    shadowOpacity: 0.08,
    shadowRadius: 8,
    paddingBottom: 8,
    paddingTop: Spacing.sm,
  },
  navItemBottom: {
    flex: 1,
    alignItems: 'center',
    justifyContent: 'center',
    paddingTop: Spacing.xs,
  },
  navItemActive: {},
  navTextBottom: {
    fontSize: 11,
    color: Colors.textPlaceholder,
    marginTop: 2,
    fontWeight: '500',
  },
  navTextActive: {
    color: Colors.primary,
    fontWeight: '700',
  },
});

export default HomeScreen;
