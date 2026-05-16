import React, {useState, useEffect, useCallback, useRef} from 'react';
import {
  View,
  Text,
  StyleSheet,
  ScrollView,
  TouchableOpacity,
  RefreshControl,
  Share,
  Alert,
  Dimensions,
  Modal,
  Linking,
  FlatList,
  Animated,
} from 'react-native';
import Icon from 'react-native-vector-icons/MaterialIcons';
import {CustomerService} from '../services';
import AsyncStorage from '@react-native-async-storage/async-storage';
import {Colors, FontSize, Spacing, BorderRadius, Guidelines} from '../theme';
import {Card, Button, LoadingSpinner, EmptyState, ErrorState} from '../components';

const {width} = Dimensions.get('window');

const FAVORITE_KEY_PREFIX = 'customer_favorite_';

const CustomerDetailScreen = ({route, navigation}) => {
  const {id} = route.params || {};
  const [customer, setCustomer] = useState(null);
  const [loading, setLoading] = useState(true);
  const [refreshing, setRefreshing] = useState(false);
  const [error, setError] = useState(null);
  const [activeTab, setActiveTab] = useState(0);
  const [isFavorited, setIsFavorited] = useState(false);
  const [showMenu, setShowMenu] = useState(false);
  const [isImportant, setIsImportant] = useState(false);
  const menuAnim = useRef(new Animated.Value(0)).current;

  useEffect(() => {
    if (id) {
      fetchCustomerDetail();
      loadFavoriteStatus();
      loadImportantStatus();
    }
  }, [id]);

  useFocusEffect(
    useCallback(() => {
      if (id) {
        fetchCustomerDetail();
      }
    }, [id]),
  );

  const fetchCustomerDetail = async () => {
    try {
      setLoading(true);
      setError(null);

      const response = await CustomerService.getCustomerDetail(id);

      if (response && (response.success || response.code === 200)) {
        setCustomer(response.data || {});
      } else {
        setError(response?.message || '获取客户详情失败');
      }
    } catch (err) {
      console.error('获取客户详情失败:', err);
      setError(err.message || '网络错误');
    } finally {
      setLoading(false);
      setRefreshing(false);
    }
  };

  const onRefresh = () => {
    setRefreshing(true);
    fetchCustomerDetail();
  };

  const loadFavoriteStatus = async () => {
    try {
      const saved = await AsyncStorage.getItem(`${FAVORITE_KEY_PREFIX}${id}`);
      setIsFavorited(saved === 'true');
    } catch (e) {
      console.error('读取收藏状态失败:', e);
    }
  };

  const toggleFavorite = async () => {
    const newStatus = !isFavorited;
    setIsFavorited(newStatus);
    try {
      await AsyncStorage.setItem(`${FAVORITE_KEY_PREFIX}${id}`, String(newStatus));
    } catch (e) {
      console.error('保存收藏状态失败:', e);
      setIsFavorited(!newStatus);
    }
  };

  const loadImportantStatus = async () => {
    try {
      const saved = await AsyncStorage.getItem(`customer_important_${id}`);
      setIsImportant(saved === 'true');
    } catch (e) {
      console.error('读取重要标记失败:', e);
    }
  };

  const toggleImportant = async () => {
    const newStatus = !isImportant;
    setIsImportant(newStatus);
    setShowMenu(false);
    try {
      await AsyncStorage.setItem(`customer_important_${id}`, String(newStatus));
      Alert.alert('成功', newStatus ? '已标记为重要客户' : '已取消重要标记');
    } catch (e) {
      console.error('保存重要标记失败:', e);
      setIsImportant(!newStatus);
    }
  };

  const handleCall = () => {
    if (customer?.phone) {
      Alert.alert('拨打电话', `确定要拨打 ${customer.phone} 吗？`, [
        {text: '取消', style: 'cancel'},
        {
          text: '拨打',
          onPress: () => {
            Linking.openURL(`tel:${customer.phone}`);
          },
        },
      ]);
    } else {
      Alert.alert('提示', '该客户暂无联系电话');
    }
  };

  const handleSendSMS = () => {
    if (customer?.phone) {
      Linking.openURL(`sms:${customer.phone}`);
    } else {
      Alert.alert('提示', '该客户暂无联系电话');
    }
  };

  const handleSendEmail = () => {
    if (customer?.email) {
      Linking.openURL(`mailto:${customer.email}`);
    } else {
      Alert.alert('提示', '该客户暂无邮箱地址');
    }
  };

  const handleNavigation = () => {
    if (customer?.address) {
      const query = encodeURIComponent(customer.address);
      Linking.openURL(`https://uri.amap.com/search?keyword=${query}`);
    } else {
      Alert.alert('提示', '该客户暂无地址信息');
    }
  };

  const handleShare = async () => {
    try {
      const shareContent = `
客户名称: ${customer?.company_name}
联系人: ${customer?.contact_person}
电话: ${customer?.phone}
地址: ${customer?.address || '-'}
      `.trim();

      await Share.share({
        message: shareContent,
        title: `${customer?.company_name} - 客户信息`,
      });
    } catch (error) {
      console.error('分享失败:', error);
    }
  };

  const handleEdit = () => {
    setShowMenu(false);
    navigation.navigate('CreateCustomer', {
      mode: 'edit',
      customerId: id,
      initialData: customer,
    });
  };

  const handleDelete = () => {
    setShowMenu(false);
    Alert.alert(
      '确认删除',
      `确定要删除客户"${customer?.company_name}"吗？\n\n删除后数据将无法恢复，关联的跟进记录、商机和合同也会被清除。`,
      [
        {text: '取消', style: 'cancel'},
        {
          text: '确定删除',
          style: 'destructive',
          onPress: confirmDelete,
        },
      ],
    );
  };

  const confirmDelete = async () => {
    try {
      const response = await CustomerService.deleteCustomer(id);
      if (response && (response.success || response.code === 200)) {
        await AsyncStorage.removeItem(`${FAVORITE_KEY_PREFIX}${id}`);
        await AsyncStorage.removeItem(`customer_important_${id}`);
        Alert.alert('删除成功', '客户已被成功删除', [
          {text: '返回列表', onPress: () => navigation.goBack()},
        ]);
      } else {
        Alert.alert('删除失败', response?.message || '请稍后重试');
      }
    } catch (err) {
      console.error('删除客户失败:', err);
      Alert.alert('错误', err.message || '网络错误，请检查连接');
    }
  };

  const handleTransfer = () => {
    setShowMenu(false);
    Alert.alert(
      '转移客户',
      '请输入要转移到的目标负责人工号或姓名',
      [
        {text: '取消', style: 'cancel'},
        {
          text: '选择人员',
          onPress: () => {
            Alert.alert('提示', '人员选择功能开发中，即将上线');
          },
        },
      ],
      {
        type: 'plain-text-input',
        placeholder: '输入工号或姓名',
      },
    );
  };

  const openMenu = () => {
    setShowMenu(true);
    Animated.spring(menuAnim, {
      toValue: 1,
      useNativeDriver: true,
      friction: 8,
      tension: 100,
    }).start();
  };

  const closeMenu = () => {
    Animated.timing(menuAnim, {
      toValue: 0,
      duration: 150,
      useNativeDriver: true,
    }).start(() => {
      setShowMenu(false);
    });
  };

  const menuItems = [
    {icon: 'edit', label: '编辑客户', color: Colors.primary, action: handleEdit},
    {icon: 'delete-outline', label: '删除客户', color: Colors.danger, action: handleDelete},
    {icon: 'swap-horiz', label: '转移客户', color: Colors.warning, action: handleTransfer},
    {
      icon: isImportant ? 'star' : 'star-border',
      label: isImportant ? '取消重要' : '标记重要',
      color: '#e6a23c',
      action: toggleImportant,
    },
  ];

  const tabs = [
    {name: '基本信息', icon: 'info'},
    {name: '跟进记录', icon: 'history'},
    {name: '关联商机', icon: 'trending-up'},
    {name: '合同记录', icon: 'description'},
  ];

  if (loading && !customer) {
    return (
      <View style={styles.container}>
        <LoadingSpinner fullScreen />
      </View>
    );
  }

  if (error && !customer) {
    return (
      <View style={styles.container}>
        <ErrorState message={error} onRetry={fetchCustomerDetail} />
      </View>
    );
  }

  return (
    <View style={styles.container}>
      <ScrollView
        style={styles.scrollView}
        showsVerticalScrollIndicator={false}
        refreshControl={
          <RefreshControl refreshing={refreshing} onRefresh={onRefresh} />
        }>
        {/* 头部卡片 */}
        <View style={styles.headerCard}>
          <View style={styles.headerTop}>
            <TouchableOpacity
              style={styles.backBtn}
              onPress={() => navigation.goBack()}>
              <Icon name="arrow-back" size={24} color="#fff" />
            </TouchableOpacity>

            <Text style={styles.headerTitle}>客户详情</Text>

            <View style={styles.headerActions}>
              <TouchableOpacity
                style={[styles.iconBtn, styles.favoriteBtn]}
                onPress={toggleFavorite}>
                <Animated.View>
                  <Icon
                    name={isFavorited ? 'favorite' : 'favorite-border'}
                    size={22}
                    color={isFavorited ? '#ff4757' : '#fff'}
                  />
                </Animated.View>
              </TouchableOpacity>
              <TouchableOpacity
                style={styles.iconBtn}
                onPress={handleShare}>
                <Icon name="share" size={22} color="#fff" />
              </TouchableOpacity>
              <TouchableOpacity
                style={styles.iconBtn}
                onPress={openMenu}>
                <Icon name="more-vert" size={22} color="#fff" />
              </TouchableOpacity>
            </View>
          </View>

          {/* 客户基本信息 */}
          <View style={styles.companyInfo}>
            <View style={[styles.avatar, isImportant && styles.avatarImportant]}>
              <Text style={styles.avatarText}>
                {(customer?.company_name || '客').charAt(0)}
              </Text>
              {isImportant && (
                <View style={styles.importantBadge}>
                  <Icon name="star" size={10} color="#fff" />
                </View>
              )}
            </View>
            <View style={styles.companyText}>
              <View style={styles.companyNameRow}>
                <Text style={styles.companyName}>
                  {customer?.company_name || '-'}
                </Text>
                {isFavorited && (
                  <Icon name="favorite" size={16} color="#ff4757" style={styles.favoriteInline} />
                )}
              </View>
              <Text style={styles.contactName}>
                {customer?.contact_person || '未设置联系人'}
              </Text>
            </View>
            <View
              style={[
                styles.statusBadge,
                {
                  backgroundColor:
                    customer?.status === 1 ? '#f0f9eb' : '#fef0f0',
                },
              ]}>
              <Text
                style={[
                  styles.statusText,
                  {
                    color: customer?.status === 1 ? '#67c23a' : '#f56c6c',
                  },
                ]}>
                {customer?.status === 1 ? '私有客户' : '公海客户'}
              </Text>
            </View>
          </View>
        </View>

        {/* 快捷操作 */}
        <View style={styles.quickActions}>
          <TouchableOpacity style={styles.actionItem} onPress={handleCall}>
            <View style={[styles.actionIcon, {backgroundColor: '#ecf5ff'}]}>
              <Icon name="phone" size={22} color={Colors.primary} />
            </View>
            <Text style={styles.actionText}>拨打电话</Text>
          </TouchableOpacity>

          <TouchableOpacity style={styles.actionItem} onPress={handleSendSMS}>
            <View style={[styles.actionIcon, {backgroundColor: '#fef0f0'}]}>
              <Icon name="message" size={22} color={Colors.danger} />
            </View>
            <Text style={styles.actionText}>发送短信</Text>
          </TouchableOpacity>

          <TouchableOpacity style={styles.actionItem} onPress={handleSendEmail}>
            <View style={[styles.actionIcon, {backgroundColor: '#fdf6ec'}]}>
              <Icon name="email" size={22} color={Colors.warning} />
            </View>
            <Text style={styles.actionText}>发送邮件</Text>
          </TouchableOpacity>

          <TouchableOpacity style={styles.actionItem} onPress={handleNavigation}>
            <View style={[styles.actionIcon, {backgroundColor: '#f0f9eb'}]}>
              <Icon name="location-on" size={22} color={Colors.secondary} />
            </View>
            <Text style={styles.actionText}>导航定位</Text>
          </TouchableOpacity>
        </View>

        {/* Tab切换 */}
        <View style={styles.tabContainer}>
          {tabs.map((tab, index) => (
            <TouchableOpacity
              key={index}
              style={[
                styles.tabItem,
                activeTab === index && styles.tabActive,
              ]}
              onPress={() => setActiveTab(index)}>
              <Icon
                name={tab.icon}
                size={18}
                color={activeTab === index ? Colors.primary : Colors.textSecondary}
              />
              <Text
                style={[
                  styles.tabText,
                  activeTab === index && styles.tabTextActive,
                ]}>
                {tab.name}
              </Text>
            </TouchableOpacity>
          ))}
        </View>

        {/* 基本信息 Tab内容 */}
        {activeTab === 0 && (
          <View style={styles.tabContent}>
            <Card style={styles.infoSection}>
              <Text style={styles.sectionTitle}>联系信息</Text>
              <InfoRow label="公司全称" value={customer?.company_name} icon="business" />
              <InfoRow label="联系人" value={customer?.contact_person} icon="person" />
              <InfoRow label="联系电话" value={customer?.phone} icon="phone" />
              <InfoRow label="备用电话" value={customer?.phone2 || '-'} icon="phone-android" />
              <InfoRow label="电子邮箱" value={customer?.email || '-'} icon="email" />
            </Card>

            <Card style={styles.infoSection}>
              <Text style={styles.sectionTitle}>地址信息</Text>
              <InfoRow label="详细地址" value={customer?.address || '-'} icon="location-on" />
              <InfoRow label="所在城市" value={customer?.city || '-'} icon="location-city" />
              <InfoRow label="门店/部门" value={customer?.store_name || '-'} icon="store" />
            </Card>

            <Card style={styles.infoSection}>
              <Text style={styles.sectionTitle}>其他信息</Text>
              <InfoRow label="客户来源" value={customer?.source || '-'} icon="source" />
              <InfoRow label="客户等级" value={customer?.level || '-'} icon="star" />
              <InfoRow label="所属行业" value={customer?.industry || '-'} icon="category" />
              <InfoRow label="创建时间" value={formatDate(customer?.created_at)} icon="schedule" />
              <InfoRow label="最后更新" value={formatDate(customer?.updated_at)} icon="update" />
            </Card>
          </View>
        )}

        {/* 跟进记录 Tab内容 */}
        {activeTab === 1 && renderFollowUpRecords()}

        {/* 关联商机 Tab内容 */}
        {activeTab === 2 && renderOpportunities()}

        {/* 合同记录 Tab内容 */}
        {activeTab === 3 && renderContracts()}

        <View style={{height: 100}} />
      </ScrollView>

      {/* 底部操作栏 */}
      <View style={styles.bottomBar}>
        <Button
          title="添加跟进"
          variant="outline"
          onPress={() => navigation.navigate('FollowUp', {customerId: id})}
          style={styles.bottomBtn}
        />
        <Button
          title="创建商机"
          variant="primary"
          onPress={() => navigation.navigate('OpportunityList', {customerId: id})}
          style={styles.bottomBtn}
        />
      </View>

      {/* 更多操作菜单弹窗 */}
      <Modal visible={showMenu} transparent animationType="none" onRequestClose={closeMenu}>
        <TouchableOpacity style={styles.menuOverlay} activeOpacity={1} onPress={closeMenu}>
          <View style={styles.menuContainer}>
            <Animated.View
              style={[
                styles.menuBox,
                {
                  opacity: menuAnim,
                  transform: [
                    {
                      scale: menuAnim.interpolate({
                        inputRange: [0, 1],
                        outputRange: [0.8, 1],
                      }),
                    },
                  ],
                },
              ]}>
              <View style={styles.menuHeader}>
                <Text style={styles.menuHeaderText}>更多操作</Text>
                <TouchableOpacity onPress={closeMenu}>
                  <Icon name="close" size={20} color={Colors.textSecondary} />
                </TouchableOpacity>
              </View>
              {menuItems.map((item, index) => (
                <TouchableOpacity
                  key={index}
                  style={styles.menuItem}
                  onPress={item.action}
                  activeOpacity={0.7}>
                  <View style={[styles.menuItemIconWrap, {backgroundColor: item.color + '15'}]}>
                    <Icon name={item.icon} size={20} color={item.color} />
                  </View>
                  <Text style={styles.menuItemLabel}>{item.label}</Text>
                  <Icon name="chevron-right" size={18} color={Colors.textPlaceholder} />
                </TouchableOpacity>
              ))}
            </Animated.View>
          </View>
        </TouchableOpacity>
      </Modal>
    </View>
  );

  /* 渲染跟进记录列表 */
  function renderFollowUpRecords() {
    const followUpData = getMockFollowUps();
    return (
      <View style={styles.tabContent}>
        <View style={styles.listHeader}>
          <Text style={styles.listHeaderTitle}>共 {followUpData.length} 条记录</Text>
          <TouchableOpacity
            style={styles.addRecordBtn}
            onPress={() => navigation.navigate('FollowUp', {customerId: id})}>
            <Icon name="add" size={16} color={Colors.primary} />
            <Text style={styles.addRecordText}>新增</Text>
          </TouchableOpacity>
        </View>
        {followUpData.length > 0 ? (
          followUpData.map((record, index) => (
            <Card key={index} style={styles.recordCard}>
              <View style={styles.recordHeader}>
                <View style={[styles.followTypeBadge, {backgroundColor: getFollowTypeColor(record.type) + '15'}]}>
                  <Text style={[styles.followTypeText, {color: getFollowTypeColor(record.type)}]}>
                    {record.type}
                  </Text>
                </View>
                <Text style={styles.recordTime}>{record.time}</Text>
              </View>
              <Text style={styles.recordContent}>{record.content}</Text>
              <View style={styles.recordFooter}>
                <View style={styles.recordFooterItem}>
                  <Icon name="person-outline" size={14} color={Colors.textSecondary} />
                  <Text style={styles.recordFooterText}>{record.follower}</Text>
                </View>
                {record.nextTime && (
                  <View style={styles.recordFooterItem}>
                    <Icon name="schedule" size={14} color={Colors.textSecondary} />
                    <Text style={styles.recordFooterText}>下次: {record.nextTime}</Text>
                  </View>
                )}
              </View>
            </Card>
          ))
        ) : (
          <EmptyState
            icon="history"
            title="暂无跟进记录"
            description="点击下方按钮添加首次跟进"
            actionLabel="添加跟进"
            onAction={() => navigation.navigate('FollowUp', {customerId: id})}
          />
        )}
      </View>
    );
  }

  /* 渲染商机列表 */
  function renderOpportunities() {
    const opportunityData = getMockOpportunities();
    return (
      <View style={styles.tabContent}>
        <View style={styles.listHeader}>
          <Text style={styles.listHeaderTitle}>共 {opportunityData.length} 个商机</Text>
          <TouchableOpacity
            style={styles.addRecordBtn}
            onPress={() => navigation.navigate('OpportunityList', {customerId: id})}>
            <Icon name="add" size={16} color={Colors.primary} />
            <Text style={styles.addRecordText}>新建</Text>
          </TouchableOpacity>
        </View>
        {opportunityData.map((opp, index) => (
          <Card key={index} style={styles.recordCard} onPress={() => Alert.alert('提示', '商机详情功能开发中')}>
            <View style={styles.oppHeader}>
              <Text style={styles.oppName}>{opp.name}</Text>
              <View style={[styles.oppStageBadge, {backgroundColor: getStageColor(opp.stage) + '15'}]}>
                <Text style={[styles.oppStageText, {color: getStageColor(opp.stage)}]}>{opp.stage}</Text>
              </View>
            </View>
            <View style={styles.oppInfoRow}>
              <View style={styles.oppInfoItem}>
                <Icon name="attach-money" size={14} color={Colors.secondary} />
                <Text style={styles.oppInfoText}>预计金额: ¥{opp.amount.toLocaleString()}</Text>
              </View>
              <View style={styles.oppInfoItem}>
                <Icon name="percent" size={14} color={Colors.warning} />
                <Text style={styles.oppInfoText}>成交概率: {opp.probability}%</Text>
              </View>
            </View>
            <View style={styles.oppInfoRow}>
              <View style={styles.oppInfoItem}>
                <Icon name="calendar-today" size={14} color={Colors.info} />
                <Text style={styles.oppInfoText}>预计成交: {opp.expectedDate}</Text>
              </View>
              <View style={styles.oppInfoItem}>
                <Icon name="person-outline" size={14} color={Colors.textSecondary} />
                <Text style={styles.oppInfoText}>负责人: {opp.owner}</Text>
              </View>
            </View>
            <View style={styles.oppProgressBar}>
              <View style={[styles.oppProgressFill, {width: `${opp.probability}%`, backgroundColor: getStageColor(opp.stage)}]} />
            </View>
          </Card>
        ))}
      </View>
    );
  }

  /* 渲染合同列表 */
  function renderContracts() {
    const contractData = getMockContracts();
    return (
      <View style={styles.tabContent}>
        <View style={styles.listHeader}>
          <Text style={styles.listHeaderTitle}>共 {contractData.length} 份合同</Text>
          <TouchableOpacity
            style={styles.addRecordBtn}
            onPress={() => navigation.navigate('ContractList', {customerId: id})}>
            <Icon name="add" size={16} color={Colors.primary} />
            <Text style={styles.addRecordText}>新建</Text>
          </TouchableOpacity>
        </View>
        {contractData.map((contract, index) => (
          <Card key={index} style={styles.recordCard} onPress={() => Alert.alert('提示', '合同详情功能开发中')}>
            <View style={styles.contractHeader}>
              <View style={styles.contractIconWrap}>
                <Icon name="description" size={20} color={Colors.primary} />
              </View>
              <View style={styles.contractTitleArea}>
                <Text style={styles.contractName}>{contract.name}</Text>
                <Text style={styles.contractCode}>合同编号: {contract.code}</Text>
              </View>
              <View style={[styles.contractStatusBadge, {backgroundColor: getContractStatusColor(contract.status) + '15'}]}>
                <Text style={[styles.contractStatusText, {color: getContractStatusColor(contract.status)}]}>
                  {contract.status}
                </Text>
              </View>
            </View>
            <View style={styles.dividerLine} />
            <View style={styles.contractBody}>
              <View style={styles.contractInfoGrid}>
                <View style={styles.contractInfoCell}>
                  <Text style={styles.contractInfoLabel}>合同金额</Text>
                  <Text style={styles.contractInfoValue}>¥{contract.amount.toLocaleString()}</Text>
                </View>
                <View style={styles.contractInfoCell}>
                  <Text style={styles.contractInfoLabel}>签订日期</Text>
                  <Text style={styles.contractInfoValue}>{contract.signDate}</Text>
                </View>
                <View style={styles.contractInfoCell}>
                  <Text style={styles.contractInfoLabel}>生效日期</Text>
                  <Text style={styles.contractInfoValue}>{contract.startDate}</Text>
                </View>
                <View style={styles.contractInfoCell}>
                  <Text style={styles.contractInfoLabel}>到期日期</Text>
                  <Text style={styles.contractInfoValue}>{contract.endDate}</Text>
                </View>
              </View>
            </View>
            <View style={styles.dividerLine} />
            <View style={styles.contractFooter}>
              <View style={styles.contractFooterItem}>
                <Icon name="person-outline" size={13} color={Colors.textSecondary} />
                <Text style={styles.contractFooterText}>签约人: {contract.signer}</Text>
              </View>
              <TouchableOpacity style={styles.contractActionBtn}>
                <Text style={styles.contractActionText}>查看详情</Text>
                <Icon name="arrow-forward-ios" size={12} color={Colors.primary} />
              </TouchableOpacity>
            </View>
          </Card>
        ))}
      </View>
    );
  }
};

/* 模拟跟进记录数据 */
function getMockFollowUps() {
  return [
    {
      type: '电话',
      time: '2025-05-09 14:30',
      content: '与客户沟通了产品升级方案，客户对新的价格体系表示认可，约定下周三进行详细方案演示。',
      follower: '张伟',
      nextTime: '2025-05-14 10:00',
    },
    {
      type: '上门',
      time: '2025-05-06 10:15',
      content: '实地拜访客户公司，参观了生产车间，了解实际业务场景，收集了详细需求文档。',
      follower: '张伟',
      nextTime: null,
    },
    {
      type: '微信',
      time: '2025-05-03 16:45',
      content: '通过微信发送产品资料和技术白皮书，客户反馈需要内部讨论后再回复。',
      follower: '李娜',
      nextTime: '2025-05-10 09:00',
    },
    {
      type: '电话',
      time: '2025-04-28 11:20',
      content: '首次电话联系，介绍公司产品和优势，客户表示有兴趣进一步了解，预约了上门拜访时间。',
      follower: '张伟',
      nextTime: null,
    },
    {
      type: '邮件',
      time: '2025-04-25 09:00',
      content: '发送正式的产品介绍邮件和公司资质文件，附上产品手册和案例集。',
      follower: '李娜',
      nextTime: null,
    },
  ];
}

/* 模拟商机数据 */
function getMockOpportunities() {
  return [
    {
      name: '企业ERP系统采购项目',
      stage: '方案报价',
      amount: 280000,
      probability: 60,
      expectedDate: '2025-07-15',
      owner: '张伟',
    },
    {
      name: '办公设备年度采购合同',
      stage: '商务谈判',
      amount: 156000,
      probability: 80,
      expectedDate: '2025-06-01',
      owner: '王芳',
    },
    {
      name: '云服务迁移项目',
      stage: '需求确认',
      amount: 450000,
      probability: 35,
      expectedDate: '2025-08-20',
      owner: '张伟',
    },
    {
      name: '网络安全加固项目',
      stage: '初步接触',
      amount: 120000,
      probability: 20,
      expectedDate: '2025-09-10',
      owner: '李娜',
    },
  ];
}

/* 模拟合同数据 */
function getMockContracts() {
  return [
    {
      name: '2025年度软件服务框架协议',
      code: 'HT-20250315-001',
      status: '执行中',
      amount: 360000,
      signDate: '2025-03-15',
      startDate: '2025-04-01',
      endDate: '2026-03-31',
      signer: '张伟',
    },
    {
      name: '设备采购补充合同',
      code: 'HT-20250208-002',
      status: '执行中',
      amount: 86500,
      signDate: '2025-02-08',
      startDate: '2025-02-15',
      endDate: '2025-08-15',
      signer: '王芳',
    },
    {
      name: '技术咨询顾问服务合同',
      code: 'HT-20241120-003',
      status: '已完成',
      amount: 48000,
      signDate: '2024-11-20',
      startDate: '2024-12-01',
      endDate: '2025-04-30',
      signer: '李娜',
    },
  ];
}

/* 跟进方式颜色映射 */
function getFollowTypeColor(type) {
  const colorMap = {
    '电话': Colors.primary,
    '微信': '#07c160',
    '上门': Colors.warning,
    '邮件': Colors.info,
  };
  return colorMap[type] || Colors.textSecondary;
}

/* 商机阶段颜色映射 */
function getStageColor(stage) {
  const colorMap = {
    '初步接触': '#909399',
    '需求确认': Colors.primary,
    '方案报价': Colors.warning,
    '商务谈判': '#e6a23c',
    '成交签约': Colors.secondary,
  };
  return colorMap[stage] || Colors.info;
}

/* 合同状态颜色映射 */
function getContractStatusColor(status) {
  const colorMap = {
    '草稿': Colors.info,
    '待签署': Colors.warning,
    '执行中': Colors.secondary,
    '已完成': Colors.primary,
    '已终止': Colors.danger,
  };
  return colorMap[status] || Colors.textSecondary;
}

/* 信息行组件 */
const InfoRow = ({label, value, icon}) => (
  <View style={styles.infoRow}>
    <View style={styles.infoLabelContainer}>
      {icon && (
        <Icon
          name={icon}
          size={16}
          color={Colors.textSecondary}
          style={styles.infoIcon}
        />
      )}
      <Text style={styles.infoLabel}>{label}</Text>
    </View>
    <Text style={styles.infoValue} numberOfLines={2}>
      {value || '-'}
    </Text>
  </View>
);

/* 日期格式化 */
const formatDate = (dateStr) => {
  if (!dateStr) return '-';
  try {
    const date = new Date(dateStr);
    return date.toLocaleString('zh-CN');
  } catch {
    return dateStr;
  }
};

/* FocusEffect hook（兼容处理） */
function useFocusEffect(callback) {
  useEffect(() => {
    let isActive = true;
    const sub = callback();
    return () => {
      isActive = false;
      if (typeof sub === 'function') sub();
    };
  }, []);
}

const styles = StyleSheet.create({
  container: {
    flex: 1,
    backgroundColor: Colors.bgTertiary,
  },
  scrollView: {
    flex: 1,
  },
  headerCard: {
    backgroundColor: Colors.primary,
    paddingTop: Guidelines.statusBarHeight + Spacing.sm,
    paddingBottom: Spacing.xxl,
    paddingHorizontal: Spacing.lg,
    borderBottomLeftRadius: BorderRadius.xl * 1.5,
    borderBottomRightRadius: BorderRadius.xl * 1.5,
  },
  headerTop: {
    flexDirection: 'row',
    alignItems: 'center',
    justifyContent: 'space-between',
    marginBottom: Spacing.xl,
  },
  backBtn: {
    width: 40,
    height: 40,
    borderRadius: 20,
    backgroundColor: 'rgba(255,255,255,0.2)',
    justifyContent: 'center',
    alignItems: 'center',
  },
  headerTitle: {
    fontSize: FontSize.xl,
    fontWeight: 'bold',
    color: '#fff',
    flex: 1,
    textAlign: 'center',
    marginRight: 40,
  },
  headerActions: {
    flexDirection: 'row',
  },
  iconBtn: {
    width: 36,
    height: 36,
    borderRadius: 18,
    backgroundColor: 'rgba(255,255,255,0.2)',
    justifyContent: 'center',
    alignItems: 'center',
    marginLeft: Spacing.sm,
  },
  favoriteBtn: {
    overflow: 'hidden',
  },
  companyInfo: {
    flexDirection: 'row',
    alignItems: 'center',
  },
  avatar: {
    width: 64,
    height: 64,
    borderRadius: 32,
    backgroundColor: '#fff',
    justifyContent: 'center',
    alignItems: 'center',
    marginRight: Spacing.lg,
  },
  avatarImportant: {
    borderWidth: 3,
    borderColor: '#ffd700',
  },
  importantBadge: {
    position: 'absolute',
    bottom: -2,
    right: -2,
    width: 20,
    height: 20,
    borderRadius: 10,
    backgroundColor: '#ffd700',
    justifyContent: 'center',
    alignItems: 'center',
    borderWidth: 2,
    borderColor: '#fff',
  },
  avatarText: {
    fontSize: FontSize.xxxl,
    fontWeight: 'bold',
    color: Colors.primary,
  },
  companyText: {
    flex: 1,
  },
  companyNameRow: {
    flexDirection: 'row',
    alignItems: 'center',
  },
  companyName: {
    fontSize: FontSize.xl,
    fontWeight: 'bold',
    color: '#fff',
    marginBottom: Spacing.xs,
  },
  favoriteInline: {
    marginLeft: Spacing.xs,
  },
  contactName: {
    fontSize: FontSize.md,
    color: 'rgba(255,255,255,0.85)',
  },
  statusBadge: {
    paddingHorizontal: Spacing.md,
    paddingVertical: Spacing.xs,
    borderRadius: BorderRadius.full,
  },
  statusText: {
    fontSize: FontSize.sm,
    fontWeight: '600',
  },
  quickActions: {
    flexDirection: 'row',
    backgroundColor: '#fff',
    marginHorizontal: Spacing.lg,
    marginTop: -Spacing.xxl,
    borderRadius: BorderRadius.xl,
    padding: Spacing.lg,
    elevation: 4,
    shadowColor: '#000',
    shadowOffset: {width: 0, height: 4},
    shadowOpacity: 0.12,
    shadowRadius: 8,
  },
  actionItem: {
    flex: 1,
    alignItems: 'center',
  },
  actionIcon: {
    width: 52,
    height: 52,
    borderRadius: 26,
    justifyContent: 'center',
    alignItems: 'center',
    marginBottom: Spacing.sm,
  },
  actionText: {
    fontSize: FontSize.sm,
    color: Colors.textPrimary,
    fontWeight: '500',
  },
  tabContainer: {
    flexDirection: 'row',
    backgroundColor: '#fff',
    marginHorizontal: Spacing.lg,
    marginTop: Spacing.lg,
    borderRadius: BorderRadius.lg,
    padding: Spacing.xs,
    elevation: 2,
  },
  tabItem: {
    flex: 1,
    flexDirection: 'row',
    alignItems: 'center',
    justifyContent: 'center',
    paddingVertical: Spacing.md,
    borderRadius: BorderRadius.md,
  },
  tabActive: {
    backgroundColor: Colors.primaryLight,
  },
  tabText: {
    marginLeft: Spacing.xs,
    fontSize: FontSize.sm,
    color: Colors.textSecondary,
    fontWeight: '500',
  },
  tabTextActive: {
    color: Colors.primary,
    fontWeight: '700',
  },
  tabContent: {
    paddingHorizontal: Spacing.lg,
    paddingTop: Spacing.lg,
  },
  infoSection: {
    marginBottom: Spacing.lg,
  },
  sectionTitle: {
    fontSize: FontSize.lg,
    fontWeight: '700',
    color: Colors.textPrimary,
    marginBottom: Spacing.lg,
    paddingBottom: Spacing.md,
    borderBottomWidth: 2,
    borderBottomColor: Colors.primaryLight,
  },
  infoRow: {
    flexDirection: 'row',
    alignItems: 'flex-start',
    paddingBottom: Spacing.md,
    borderBottomWidth: 1,
    borderBottomColor: Colors.bgSecondary,
    marginBottom: Spacing.md,
  },
  infoLabelContainer: {
    flexDirection: 'row',
    alignItems: 'center',
    width: 100,
  },
  infoIcon: {
    marginRight: Spacing.xs,
  },
  infoLabel: {
    fontSize: FontSize.md,
    color: Colors.textSecondary,
    fontWeight: '500',
  },
  infoValue: {
    flex: 1,
    fontSize: FontSize.md,
    color: Colors.textPrimary,
    textAlign: 'right',
    lineHeight: 20,
  },
  bottomBar: {
    position: 'absolute',
    bottom: 0,
    left: 0,
    right: 0,
    flexDirection: 'row',
    backgroundColor: '#fff',
    paddingHorizontal: Spacing.lg,
    paddingVertical: Spacing.md,
    borderTopWidth: 1,
    borderTopColor: Colors.borderLight,
    elevation: 8,
    paddingBottom: Guideline.isIOS ? 24 : Spacing.md,
  },
  bottomBtn: {
    flex: 1,
    marginHorizontal: Spacing.xs,
  },

  /* 列表通用样式 */
  listHeader: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'center',
    marginBottom: Spacing.md,
  },
  listHeaderTitle: {
    fontSize: FontSize.sm,
    color: Colors.textSecondary,
    fontWeight: '500',
  },
  addRecordBtn: {
    flexDirection: 'row',
    alignItems: 'center',
    paddingVertical: Spacing.xs,
    paddingHorizontal: Spacing.md,
    backgroundColor: Colors.primaryLight,
    borderRadius: BorderRadius.full,
  },
  addRecordText: {
    fontSize: FontSize.sm,
    color: Colors.primary,
    fontWeight: '600',
    marginLeft: 2,
  },
  recordCard: {
    marginBottom: Spacing.md,
  },

  /* 跟进记录样式 */
  recordHeader: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'center',
    marginBottom: Spacing.sm,
  },
  followTypeBadge: {
    paddingHorizontal: Spacing.sm,
    paddingVertical: 2,
    borderRadius: BorderRadius.sm,
  },
  followTypeText: {
    fontSize: FontSize.xs,
    fontWeight: '600',
  },
  recordTime: {
    fontSize: FontSize.xs,
    color: Colors.textSecondary,
  },
  recordContent: {
    fontSize: FontSize.md,
    color: Colors.textPrimary,
    lineHeight: 20,
    marginBottom: Spacing.sm,
  },
  recordFooter: {
    flexDirection: 'row',
    alignItems: 'center',
    paddingTop: Spacing.sm,
    borderTopWidth: 1,
    borderTopColor: Colors.bgSecondary,
  },
  recordFooterItem: {
    flexDirection: 'row',
    alignItems: 'center',
    marginRight: Spacing.lg,
  },
  recordFooterText: {
    fontSize: FontSize.xs,
    color: Colors.textSecondary,
    marginLeft: 4,
  },

  /* 商机列表样式 */
  oppHeader: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'center',
    marginBottom: Spacing.sm,
  },
  oppName: {
    fontSize: FontSize.md,
    fontWeight: '700',
    color: Colors.textPrimary,
    flex: 1,
  },
  oppStageBadge: {
    paddingHorizontal: Spacing.sm,
    paddingVertical: 2,
    borderRadius: BorderRadius.sm,
  },
  oppStageText: {
    fontSize: FontSize.xs,
    fontWeight: '600',
  },
  oppInfoRow: {
    flexDirection: 'row',
    flexWrap: 'wrap',
    marginBottom: Spacing.xs,
  },
  oppInfoItem: {
    flexDirection: 'row',
    alignItems: 'center',
    width: '50%',
    marginBottom: Spacing.xs,
  },
  oppInfoText: {
    fontSize: FontSize.xs,
    color: Colors.textRegular,
    marginLeft: 4,
  },
  oppProgressBar: {
    height: 4,
    backgroundColor: Colors.bgSecondary,
    borderRadius: 2,
    marginTop: Spacing.sm,
    overflow: 'hidden',
  },
  oppProgressFill: {
    height: '100%',
    borderRadius: 2,
  },

  /* 合同列表样式 */
  contractHeader: {
    flexDirection: 'row',
    alignItems: 'flex-start',
  },
  contractIconWrap: {
    width: 40,
    height: 40,
    borderRadius: BorderRadius.md,
    backgroundColor: Colors.primaryLight,
    justifyContent: 'center',
    alignItems: 'center',
    marginRight: Spacing.md,
  },
  contractTitleArea: {
    flex: 1,
  },
  contractName: {
    fontSize: FontSize.md,
    fontWeight: '700',
    color: Colors.textPrimary,
    marginBottom: 2,
  },
  contractCode: {
    fontSize: FontSize.xs,
    color: Colors.textSecondary,
  },
  contractStatusBadge: {
    paddingHorizontal: Spacing.sm,
    paddingVertical: 2,
    borderRadius: BorderRadius.sm,
    alignSelf: 'flex-start',
  },
  contractStatusText: {
    fontSize: FontSize.xs,
    fontWeight: '600',
  },
  dividerLine: {
    height: 1,
    backgroundColor: Colors.bgSecondary,
    marginVertical: Spacing.md,
  },
  contractBody: {
    marginBottom: Spacing.sm,
  },
  contractInfoGrid: {
    flexDirection: 'row',
    flexWrap: 'wrap',
  },
  contractInfoCell: {
    width: '50%',
    marginBottom: Spacing.sm,
  },
  contractInfoLabel: {
    fontSize: FontSize.xs,
    color: Colors.textSecondary,
    marginBottom: 2,
  },
  contractInfoValue: {
    fontSize: FontSize.sm,
    color: Colors.textPrimary,
    fontWeight: '600',
  },
  contractFooter: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'center',
  },
  contractFooterItem: {
    flexDirection: 'row',
    alignItems: 'center',
  },
  contractFooterText: {
    fontSize: FontSize.xs,
    color: Colors.textSecondary,
    marginLeft: 4,
  },
  contractActionBtn: {
    flexDirection: 'row',
    alignItems: 'center',
  },
  contractActionText: {
    fontSize: FontSize.xs,
    color: Colors.primary,
    fontWeight: '500',
    marginRight: 2,
  },

  /* 更多操作菜单样式 */
  menuOverlay: {
    flex: 1,
    backgroundColor: 'rgba(0,0,0,0.45)',
    justifyContent: 'flex-end',
  },
  menuContainer: {
    paddingBottom: Guideline.isIOS ? 40 : 20,
    paddingHorizontal: Spacing.lg,
  },
  menuBox: {
    backgroundColor: '#fff',
    borderRadius: BorderRadius.xxl,
    padding: Spacing.lg,
    elevation: 10,
    shadowColor: '#000',
    shadowOffset: {width: 0, height: -4},
    shadowOpacity: 0.15,
    shadowRadius: 12,
  },
  menuHeader: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'center',
    marginBottom: Spacing.md,
    paddingBottom: Spacing.md,
    borderBottomWidth: 1,
    borderBottomColor: Colors.bgSecondary,
  },
  menuHeaderText: {
    fontSize: FontSize.lg,
    fontWeight: '700',
    color: Colors.textPrimary,
  },
  menuItem: {
    flexDirection: 'row',
    alignItems: 'center',
    paddingVertical: Spacing.md,
    borderBottomWidth: 1,
    borderBottomColor: Colors.bgSecondary,
  },
  menuItemIconWrap: {
    width: 36,
    height: 36,
    borderRadius: BorderRadius.md,
    justifyContent: 'center',
    alignItems: 'center',
    marginRight: Spacing.md,
  },
  menuItemLabel: {
    flex: 1,
    fontSize: FontSize.md,
    color: Colors.textPrimary,
    fontWeight: '500',
  },
});

export default CustomerDetailScreen;
