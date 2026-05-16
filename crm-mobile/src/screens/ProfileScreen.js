import React, {useState, useEffect, useRef, useCallback} from 'react';
import {
  View,
  Text,
  StyleSheet,
  ScrollView,
  TouchableOpacity,
  Alert,
  Switch,
  RefreshControl,
  Modal,
  TextInput,
  Animated,
  Dimensions,
  ActivityIndicator,
  Image,
} from 'react-native';
import Icon from 'react-native-vector-icons/MaterialIcons';
import AsyncStorage from '@react-native-async-storage/async-storage';
import {Colors, FontSize, Spacing, BorderRadius, Guidelines} from '../theme';
import {Card, Button, Input} from '../components';

const {width: SCREEN_WIDTH} = Dimensions.get('window');

const ProfileScreen = ({navigation}) => {
  const [userInfo, setUserInfo] = useState({});
  const [refreshing, setRefreshing] = useState(false);
  const [notificationsEnabled, setNotificationsEnabled] = useState(true);
  const [darkMode, setDarkMode] = useState(false);

  // 数据统计状态
  const [stats, setStats] = useState({customers: 128, opportunities: 56, contracts: 23});
  const animatedCustomers = useRef(new Animated.Value(0)).current;
  const animatedOpportunities = useRef(new Animated.Value(0)).current;
  const animatedContracts = useRef(new Animated.Value(0)).current;

  // 修改密码Modal状态
  const [showPasswordModal, setShowPasswordModal] = useState(false);
  const [oldPassword, setOldPassword] = useState('');
  const [newPassword, setNewPassword] = useState('');
  const [confirmPassword, setConfirmPassword] = useState('');
  const [passwordStrength, setPasswordStrength] = useState({level: '', color: '#dcdfe6', width: '0%'});
  const [showOldPwd, setShowOldPwd] = useState(false);
  const [showNewPwd, setShowNewPwd] = useState(false);
  const [showConfirmPwd, setShowConfirmPwd] = useState(false);
  const passwordModalAnim = useRef(new Animated.Value(0)).current;

  // 关于我们Modal状态
  const [showAboutModal, setShowAboutModal] = useState(false);
  const aboutModalAnim = useRef(new Animated.Value(0)).current;
  const [aboutTab, setAboutTab] = useState('info');
  const [checkingUpdate, setCheckingUpdate] = useState(false);

  // 头像选择状态
  const [showAvatarPicker, setShowAvatarPicker] = useState(false);
  const avatarPickerAnim = useRef(new Animated.Value(0)).current;
  const [userAvatar, setUserAvatar] = useState(null);
  const [avatarPreview, setAvatarPreview] = useState(null);

  // 个人资料编辑Modal状态
  const [showEditProfileModal, setShowEditProfileModal] = useState(false);
  const editProfileAnim = useRef(new Animated.Value(0)).current;
  const [editForm, setEditForm] = useState({nickname: '', phone: '', email: '', position: '', department: ''});

  // 语言选择Modal状态
  const [showLanguageModal, setShowLanguageModal] = useState(false);
  const languageModalAnim = useRef(new Animated.Value(0)).current;
  const [currentLanguage, setCurrentLanguage] = useState('zh');

  // 存储空间Modal状态
  const [showStorageModal, setShowStorageModal] = useState(false);
  const storageModalAnim = useRef(new Animated.Value(0)).current;

  // 帮助与反馈Modal状态
  const [showHelpModal, setShowHelpModal] = useState(false);
  const helpModalAnim = useRef(new Animated.Value(0)).current;
  const [helpTab, setHelpTab] = useState('faq');
  const [feedbackType, setFeedbackType] = useState('suggestion');
  const [feedbackContent, setFeedbackContent] = useState('');

  // Toast提示状态
  const [toastVisible, setToastVisible] = useState(false);
  const [toastMessage, setToastMessage] = useState('');

  useEffect(() => {
    loadUserInfo();
    loadSettings();
    loadUserAvatar();
    fetchStatsData();
  }, []);

  // 加载用户信息
  const loadUserInfo = async () => {
    try {
      const info = await AsyncStorage.getItem('userInfo');
      if (info) {
        const parsedInfo = JSON.parse(info);
        setUserInfo(parsedInfo);
        setEditForm({
          nickname: parsedInfo.real_name || parsedInfo.username || '',
          phone: parsedInfo.phone || '',
          email: parsedInfo.email || '',
          position: parsedInfo.role || '',
          department: parsedInfo.department || '',
        });
      }
    } catch (error) {
      console.error('读取用户信息失败:', error);
    }
  };

  // 加载设置
  const loadSettings = async () => {
    try {
      const notifications = await AsyncStorage.getItem('notifications_enabled');
      const dark = await AsyncStorage.getItem('dark_mode');
      const lang = await AsyncStorage.getItem('app_language');
      if (notifications !== null) setNotificationsEnabled(notifications === 'true');
      if (dark !== null) setDarkMode(dark === 'true');
      if (lang !== null) setCurrentLanguage(lang);
    } catch (error) {
      console.error('读取设置失败:', error);
    }
  };

  // 加载用户头像
  const loadUserAvatar = async () => {
    try {
      const avatar = await AsyncStorage.getItem('user_avatar');
      if (avatar) setUserAvatar(avatar);
    } catch (error) {
      console.error('读取头像失败:', error);
    }
  };

  // 模拟获取统计数据
  const fetchStatsData = () => {
    const mockStats = {customers: 128, opportunities: 56, contracts: 23};
    animateNumber(animatedCustomers, mockStats.customers);
    animateNumber(animatedOpportunities, mockStats.opportunities);
    animateNumber(animatedContracts, mockStats.contracts);
    setStats(mockStats);
  };

  // 数字滚动动画
  const animateNumber = (animatedValue, targetValue) => {
    animatedValue.setValue(0);
    Animated.timing(animatedValue, {
      toValue: targetValue,
      duration: 1000,
      useNativeDriver: false,
    }).start();
  };

  // 显示Toast提示
  const showToast = (message) => {
    setToastMessage(message);
    setToastVisible(true);
    setTimeout(() => setToastVisible(false), 2000);
  };

  // 记录操作日志
  const logAction = async (action, detail = '') => {
    try {
      const logs = JSON.parse((await AsyncStorage.getItem('action_logs')) || '[]');
      logs.push({
        action,
        detail,
        timestamp: new Date().toISOString(),
      });
      await AsyncStorage.setItem('action_logs', JSON.stringify(logs.slice(-100)));
    } catch (error) {
      console.error('记录日志失败:', error);
    }
  };

  // ==================== 修改密码功能 ====================
  const openPasswordModal = () => {
    setShowPasswordModal(true);
    Animated.spring(passwordModalAnim, {
      toValue: 1,
      useNativeDriver: true,
      friction: 8,
    }).start();
  };

  const closePasswordModal = () => {
    Animated.timing(passwordModalAnim, {
      toValue: 0,
      duration: 250,
      useNativeDriver: true,
    }).start(() => {
      setShowPasswordModal(false);
      resetPasswordForm();
    });
  };

  const resetPasswordForm = () => {
    setOldPassword('');
    setNewPassword('');
    setConfirmPassword('');
    setPasswordStrength({level: '', color: '#dcdfe6', width: '0%'});
  };

  // 密码强度检测
  const checkPasswordStrength = (password) => {
    let strength = 0;
    if (password.length >= 6) strength++;
    if (password.length >= 10) strength++;
    if (/[a-z]/.test(password) && /[A-Z]/.test(password)) strength++;
    if (/\d/.test(password)) strength++;
    if (/[^a-zA-Z\d]/.test(password)) strength++;

    if (strength <= 1) return {level: '弱', color: '#f56c6c', width: '33%'};
    if (strength <= 3) return {level: '中', color: '#e6a23c', width: '66%'};
    return {level: '强', color: '#67c23a', width: '100%'};
  };

  const handleNewPasswordChange = (text) => {
    setNewPassword(text);
    setPasswordStrength(checkPasswordStrength(text));
  };

  const handleSubmitPassword = async () => {
    if (!oldPassword.trim()) {
      Alert.alert('提示', '请输入旧密码');
      return;
    }
    if (newPassword.length < 6) {
      Alert.alert('提示', '新密码长度不能少于6位');
      return;
    }
    if (newPassword !== confirmPassword) {
      Alert.alert('提示', '两次输入的新密码不一致');
      return;
    }

    try {
      // 模拟API调用
      await new Promise(resolve => setTimeout(resolve, 1500));
      logAction('修改密码', `用户${userInfo.username || ''}修改密码`);
      closePasswordModal();
      Alert.alert('成功', '密码修改成功，请重新登录');
    } catch (error) {
      Alert.alert('错误', '密码修改失败，请稍后重试');
    }
  };

  // ==================== 关于我们功能 ====================
  const openAboutModal = () => {
    setShowAboutModal(true);
    setAboutTab('info');
    Animated.spring(aboutModalAnim, {
      toValue: 1,
      useNativeDriver: true,
      friction: 8,
    }).start();
  };

  const closeAboutModal = () => {
    Animated.timing(aboutModalAnim, {
      toValue: 0,
      duration: 250,
      useNativeDriver: true,
    }).start(() => setShowAboutModal(false));
  };

  const handleCheckUpdate = async () => {
    setCheckingUpdate(true);
    await new Promise(resolve => setTimeout(resolve, 2000));
    setCheckingUpdate(false);
    Alert.alert('检查更新', '当前已是最新版本 v2.2.0\nBuild号: 20260510');
    logAction('检查应用更新', '已是最新版本 v2.2.0');
  };

  // ==================== 头像更换功能 ====================
  const openAvatarPicker = () => {
    setShowAvatarPicker(true);
    Animated.spring(avatarPickerAnim, {
      toValue: 1,
      useNativeDriver: true,
      friction: 8,
    }).start();
  };

  const closeAvatarPicker = () => {
    Animated.timing(avatarPickerAnim, {
      toValue: 0,
      duration: 200,
      useNativeDriver: true,
    }).start(() => setShowAvatarPicker(false));
  };

  const handleSelectCamera = () => {
    closeAvatarPicker();
    // 模拟拍照后返回的图片URI
    setTimeout(() => {
      const mockUri = 'camera://' + Date.now();
      setAvatarPreview(mockUri);
      confirmAvatarChange(mockUri);
    }, 500);
  };

  const handleSelectGallery = () => {
    closeAvatarPicker();
    // 模拟从相册选择的图片URI
    setTimeout(() => {
      const mockUri = 'gallery://' + Date.now();
      setAvatarPreview(mockUri);
      confirmAvatarChange(mockUri);
    }, 500);
  };

  const confirmAvatarChange = async (uri) => {
    try {
      await AsyncStorage.setItem('user_avatar', uri);
      setUserAvatar(uri);
      logAction('更换头像', `新头像已设置`);
      showToast('头像更新成功');
    } catch (error) {
      console.error('保存头像失败:', error);
    }
  };

  // ==================== 个人资料编辑功能 ====================
  const openEditProfileModal = () => {
    setShowEditProfileModal(true);
    Animated.spring(editProfileAnim, {
      toValue: 1,
      useNativeDriver: true,
      friction: 8,
    }).start();
  };

  const closeEditProfileModal = () => {
    Animated.timing(editProfileAnim, {
      toValue: 0,
      duration: 250,
      useNativeDriver: true,
    }).start(() => setShowEditProfileModal(false));
  };

  const handleSaveProfile = async () => {
    try {
      const updatedInfo = {...userInfo, ...editForm};
      await AsyncStorage.setItem('userInfo', JSON.stringify(updatedInfo));
      setUserInfo(updatedInfo);
      logAction('编辑个人资料', `昵称:${editForm.nickname}`);
      closeEditProfileModal();
      showToast('个人资料保存成功');
    } catch (error) {
      console.error('保存个人资料失败:', error);
      Alert.alert('错误', '保存失败，请重试');
    }
  };

  // ==================== 退出登录功能（增强版）====================
  const handleLogout = () => {
    Alert.alert(
      '确认退出',
      '确定要退出登录吗？\n\n退出后将清除所有本地数据，需要重新登录才能使用。',
      [
        {text: '取消', style: 'cancel'},
        {
          text: '退出登录',
          style: 'destructive',
          onPress: async () => {
            try {
              // 记录退出日志
              await logAction('退出登录', `用户${userInfo.username || ''}退出系统`);

              // 清理所有本地存储数据
              const allKeys = await AsyncStorage.getAllKeys();
              const keysToRemove = allKeys.filter(key =>
                !key.startsWith('cache_') && key !== 'action_logs'
              );
              await AsyncStorage.multiRemove(keysToRemove);

              // 使用淡出动画跳转到登录页
              navigation.reset({
                index: 0,
                routes: [{name: 'Login'}],
              });
            } catch (error) {
              console.error('登出失败:', error);
              Alert.alert('错误', '登出失败，请重试');
            }
          },
        },
      ]
    );
  };

  // ==================== 设置项功能完善 ====================
  const toggleNotifications = async (value) => {
    try {
      setNotificationsEnabled(value);
      await AsyncStorage.setItem('notifications_enabled', String(value));
      showToast(value ? '消息通知已开启' : '消息通知已关闭');
      logAction('切换通知设置', value ? '开启' : '关闭');
    } catch (error) {
      console.error('保存通知设置失败:', error);
    }
  };

  const toggleDarkMode = async (value) => {
    try {
      setDarkMode(value);
      await AsyncStorage.setItem('dark_mode', String(value));
      showToast('深色模式即将支持，敬请期待！');
      logAction('切换深色模式', value ? '开启' : '关闭');
    } catch (error) {
      console.error('保存主题设置失败:', error);
    }
  };

  // 语言选择
  const openLanguageModal = () => {
    setShowLanguageModal(true);
    Animated.spring(languageModalAnim, {
      toValue: 1,
      useNativeDriver: true,
      friction: 8,
    }).start();
  };

  const closeLanguageModal = () => {
    Animated.timing(languageModalAnim, {
      toValue: 0,
      duration: 200,
      useNativeDriver: true,
    }).start(() => setShowLanguageModal(false));
  };

  const selectLanguage = async (lang) => {
    setCurrentLanguage(lang);
    await AsyncStorage.setItem('app_language', lang);
    closeLanguageModal();
    showToast(`语言已切换为${lang === 'zh' ? '简体中文' : 'English'}`);
    logAction('切换语言', lang === 'zh' ? '中文' : 'English');
  };

  // 存储空间详情
  const openStorageModal = async () => {
    setShowStorageModal(true);
    Animated.spring(storageModalAnim, {
      toValue: 1,
      useNativeDriver: true,
      friction: 8,
    }).start();
  };

  const closeStorageModal = () => {
    Animated.timing(storageModalAnim, {
      toValue: 0,
      duration: 200,
      useNativeDriver: true,
    }).start(() => setShowStorageModal(false));
  };

  const getStorageInfo = async () => {
    try {
      const keys = await AsyncStorage.getAllKeys();
      const cacheKeys = keys.filter(k => k.startsWith('cache_'));
      let totalSize = 0;
      for (const key of keys) {
        const value = await AsyncStorage.getItem(key);
        totalSize += (value || '').length * 2; // UTF-16编码每个字符2字节
      }
      return {
        total: (totalSize / 1024 / 1024).toFixed(2),
        cache: ((cacheKeys.length * 1024) / 1024 / 1024).toFixed(2),
        data: ((totalSize - cacheKeys.length * 1024) / 1024 / 1024).toFixed(2),
        itemCount: keys.length,
      };
    } catch (error) {
      return {total: '0.00', cache: '0.00', data: '0.00', itemCount: 0};
    }
  };

  // 缓存清理
  const handleClearCache = () => {
    Alert.alert('清理缓存', '确定要清理应用缓存数据吗？\n\n将清理所有临时缓存文件。', [
      {text: '取消', style: 'cancel'},
      {
        text: '清理',
        style: 'destructive',
        onPress: async () => {
          try {
            const keys = await AsyncStorage.getAllKeys();
            const cacheKeys = keys.filter((key) => key.startsWith('cache_'));
            await AsyncStorage.multiRemove(cacheKeys);
            logAction('清理缓存', `清理了${cacheKeys.length}条缓存`);
            Alert.alert('成功', `已清理 ${cacheKeys.length} 条缓存数据`);
          } catch (error) {
            Alert.alert('错误', '清理缓存失败');
          }
        },
      },
    ]);
  };

  // ==================== 帮助与反馈功能 ====================
  const openHelpModal = () => {
    setShowHelpModal(true);
    setHelpTab('faq');
    Animated.spring(helpModalAnim, {
      toValue: 1,
      useNativeDriver: true,
      friction: 8,
    }).start();
  };

  const closeHelpModal = () => {
    Animated.timing(helpModalAnim, {
      toValue: 0,
      duration: 250,
      useNativeDriver: true,
    }).start(() => setShowHelpModal(false));
  };

  // FAQ数据
  const faqList = [
    {q: '如何添加新客户？', a: '进入客户管理页面，点击右上角"+"按钮，填写客户信息后提交即可。'},
    {q: '如何跟进商机？', a: '在商机列表中选择对应商机，点击"跟进"按钮记录沟通内容和下一步计划。'},
    {q: '数据如何同步？', a: '在有网络的情况下，数据会自动同步到服务器。离线状态下数据保存在本地。'},
    {q: '忘记密码怎么办？', a: '请联系管理员重置密码，或使用"账号安全"中的找回密码功能。'},
    {q: '如何导出报表？', a: '进入统计分析页面，选择需要导出的报表类型，点击导出按钮即可下载Excel文件。'},
    {q: '应用支持哪些设备？', a: '目前支持iOS 12+和Android 8.0+设备，建议使用最新系统版本以获得最佳体验。'},
  ];

  const handleSubmitFeedback = async () => {
    if (!feedbackContent.trim()) {
      Alert.alert('提示', '请输入反馈内容');
      return;
    }
    try {
      await new Promise(resolve => setTimeout(resolve, 1000));
      logAction('提交意见反馈', `类型:${feedbackType}`);
      setFeedbackContent('');
      Alert.alert('感谢您的反馈', '我们已收到您的建议，会尽快处理！');
    } catch (error) {
      Alert.alert('错误', '提交失败，请重试');
    }
  };

  const contactSupport = (type) => {
    if (type === 'phone') {
      Alert.alert('联系客服', '客服热线：400-888-9999\n工作时间：周一至周五 9:00-18:00');
    } else if (type === 'email') {
      Alert.alert('发送邮件', '技术支持邮箱：support@crm-app.com\n我们会在24小时内回复您');
    }
    logAction('联系客服', type === 'phone' ? '拨打电话' : '发送邮件');
  };

  // 下拉刷新
  const onRefresh = () => {
    setRefreshing(true);
    setTimeout(() => {
      loadUserInfo();
      loadUserAvatar();
      fetchStatsData();
      setRefreshing(false);
    }, 1000);
  };

  // 统计卡片点击跳转
  const handleStatPress = (type) => {
    const routes = {
      customers: 'CustomerList',
      opportunities: 'OpportunityList',
      contracts: 'ContractList',
    };
    if (routes[type]) {
      navigation.navigate(routes[type]);
      logAction('查看统计详情', type);
    }
  };

  // 菜单项配置
  const menuItems = [
    {
      id: 1,
      icon: 'person-outline',
      label: '个人资料',
      subtitle: '修改头像、昵称等',
      onPress: openEditProfileModal,
    },
    {
      id: 2,
      icon: 'lock-outline',
      label: '账号安全',
      subtitle: '密码、登录设备管理',
      onPress: openPasswordModal,
    },
    {
      id: 3,
      icon: 'notifications-none',
      label: '消息通知',
      subtitle: '推送、提醒设置',
      rightElement: (
        <Switch
          value={notificationsEnabled}
          onValueChange={toggleNotifications}
          trackColor={{false: '#dcdfe6', true: Colors.primary}}
        />
      ),
    },
    {
      id: 4,
      icon: 'dark-mode',
      label: '深色模式',
      subtitle: '护眼模式',
      rightElement: (
        <Switch
          value={darkMode}
          onValueChange={toggleDarkMode}
          trackColor={{false: '#dcdfe6', true: Colors.primary}}
        />
      ),
    },
    {
      id: 5,
      icon: 'language',
      subtitle: currentLanguage === 'zh' ? '简体中文' : 'English',
      label: '语言设置',
      onPress: openLanguageModal,
    },
    {
      id: 6,
      icon: 'storage',
      label: '存储空间',
      subtitle: '查看占用情况',
      onPress: openStorageModal,
    },
    {
      id: 7,
      icon: 'info-outline',
      label: '关于我们',
      subtitle: '版本 v2.2.0',
      onPress: openAboutModal,
    },
    {
      id: 8,
      icon: 'help-outline',
      label: '帮助与反馈',
      subtitle: '常见问题、意见反馈',
      onPress: openHelpModal,
    },
  ];

  // 渲染数字滚动效果
  const renderAnimatedNumber = (animatedValue) => (
    <Animated.Text style={styles.statValue}>
      {animatedValue.interpolate({
        inputRange: [0, 300],
        outputRange: ['0', '300'],
        extrapolate: 'clamp',
      })}
    </Animated.Text>
  );

  return (
    <View style={styles.container}>
      <ScrollView
        showsVerticalScrollIndicator={false}
        refreshControl={<RefreshControl refreshing={refreshing} onRefresh={onRefresh} colors={[Colors.primary]}>
          {/* 用户信息头部 */}
          <View style={styles.header}>
            {/* 头像区域 - 可点击更换 */}
            <TouchableOpacity style={styles.avatarContainer} onPress={openAvatarPicker} activeOpacity={0.8}>
              {userAvatar ? (
                <Image source={{uri: userAvatar}} style={styles.avatarImage} />
              ) : (
                <View style={styles.avatar}>
                  <Text style={styles.avatarText}>
                    {(userInfo.real_name || userInfo.username || '用').charAt(0)}
                  </Text>
                </View>
              )}
              <View style={styles.editBadge}>
                <Icon name="camera-alt" size={12} color="#fff" />
              </View>
            </TouchableOpacity>

            {/* 用户名和角色 */}
            <Text style={styles.userName}>
              {userInfo.real_name || userInfo.username || '用户'}
            </Text>
            <Text style={styles.userRole}>
              {userInfo.role || userInfo.department || '销售代表'}
            </Text>
            <Text style={styles.userEmail}>
              {userInfo.email || '未绑定邮箱'}
            </Text>

            {/* 实时统计数据 */}
            <View style={styles.statsRow}>
              <TouchableOpacity style={styles.statItem} onPress={() => handleStatPress('customers')} activeOpacity={0.7}>
                <Animated.Text style={styles.statValue}>
                  {Math.round(animatedCustomers._value || stats.customers)}
                </Animated.Text>
                <Text style={styles.statLabel}>客户</Text>
              </TouchableOpacity>
              <View style={styles.statDivider} />
              <TouchableOpacity style={styles.statItem} onPress={() => handleStatPress('opportunities')} activeOpacity={0.7}>
                <Animated.Text style={styles.statValue}>
                  {Math.round(animatedOpportunities._value || stats.opportunities)}
                </Animated.Text>
                <Text style={styles.statLabel}>商机</Text>
              </TouchableOpacity>
              <View style={styles.statDivider} />
              <TouchableOpacity style={styles.statItem} onPress={() => handleStatPress('contracts')} activeOpacity={0.7}>
                <Animated.Text style={styles.statValue}>
                  {Math.round(animatedContracts._value || stats.contracts)}
                </Animated.Text>
                <Text style={styles.statLabel}>合同</Text>
              </TouchableOpacity>
            </View>
          </View>

          {/* 功能菜单 - 第一组 */}
          <Card style={styles.menuCard}>
            {menuItems.slice(0, 4).map((item, index) => (
              <TouchableOpacity
                key={item.id}
                style={[styles.menuItem, index === 3 && {borderBottomWidth: 0}]}
                onPress={item.onPress}
                activeOpacity={0.7}>
                <View style={styles.menuLeft}>
                  <View style={[styles.menuIcon, {backgroundColor: Colors.primaryLight}]}>
                    <Icon name={item.icon} size={20} color={Colors.primary} />
                  </View>
                  <View style={styles.menuTextContainer}>
                    <Text style={styles.menuLabel}>{item.label}</Text>
                    {item.subtitle && <Text style={styles.menuSubtitle}>{item.subtitle}</Text>}
                  </View>
                </View>
                {item.rightElement || <Icon name="chevron-right" size={20} color={Colors.textPlaceholder} />}
              </TouchableOpacity>
            ))}
          </Card>

          {/* 功能菜单 - 第二组 */}
          <Card style={styles.menuCard}>
            {menuItems.slice(4).map((item, index) => (
              <TouchableOpacity
                key={item.id}
                style={[styles.menuItem, index === 3 && {borderBottomWidth: 0}]}
                onPress={item.onPress}
                activeOpacity={0.7}>
                <View style={styles.menuLeft}>
                  <View style={[styles.menuIcon, {backgroundColor: Colors.bgSecondary}]}>
                    <Icon name={item.icon} size={20} color={Colors.textSecondary} />
                  </View>
                  <View style={styles.menuTextContainer}>
                    <Text style={styles.menuLabel}>{item.label}</Text>
                    {item.subtitle && <Text style={styles.menuSubtitle}>{item.subtitle}</Text>}
                  </View>
                </View>
                <Icon name="chevron-right" size={20} color={Colors.textPlaceholder} />
              </TouchableOpacity>
            ))}
          </Card>

          {/* 退出登录按钮 */}
          <View style={styles.logoutContainer}>
            <Button title="退出登录" variant="outline" fullWidth onPress={handleLogout} style={styles.logoutBtn} />
            <Text style={styles.versionText}>CRM Mobile v2.2.0 Build 20260510</Text>
          </View>

          <View style={{height: Guideline.isIOS ? 40 : 20}} />
        </RefreshControl>
      </ScrollView>

      {/* Toast提示 */}
      {toastVisible && (
        <View style={styles.toastContainer}>
          <View style={styles.toastBox}>
            <Icon name="check-circle" size={18} color="#fff" />
            <Text style={styles.toastText}>{toastMessage}</Text>
          </View>
        </View>
      )}

      {/* ========== 修改密码Modal ========== */}
      <Modal visible={showPasswordModal} transparent animationType="none">
        <View style={styles.modalOverlay}>
          <TouchableOpacity style={styles.modalBackdrop} onPress={closePasswordModal} activeOpacity={1} />
          <Animated.View
            style={[
              styles.passwordModal,
              {
                opacity: passwordModalAnim,
                transform: [{translateY: passwordModalAnim.interpolate({inputRange: [0, 1], outputRange: [50, 0]})}],
              },
            ]}>
            <View style={styles.modalHeader}>
              <Text style={styles.modalTitle}>修改密码</Text>
              <TouchableOpacity onPress={closePasswordModal} hitSlop={{top: 10, bottom: 10, left: 10, right: 10}}>
                <Icon name="close" size={24} color={Colors.textSecondary} />
              </TouchableOpacity>
            </View>

            <View style={styles.passwordForm}>
              {/* 旧密码输入 */}
              <View style={styles.inputWrapper}>
                <Icon name="lock" size={20} color={Colors.textSecondary} style={styles.inputIcon} />
                <TextInput
                  style={styles.passwordInput}
                  placeholder="请输入旧密码"
                  secureTextEntry={!showOldPwd}
                  value={oldPassword}
                  onChangeText={setOldPassword}
                  placeholderTextColor={Colors.textPlaceholder}
                />
                <TouchableOpacity onPress={() => setShowOldPwd(!showOldPwd)}>
                  <Icon name={showOldPwd ? 'visibility-off' : 'visibility'} size={20} color={Colors.textSecondary} />
                </TouchableOpacity>
              </View>

              {/* 新密码输入 */}
              <View style={styles.inputWrapper}>
                <Icon name="enhanced-encryption" size={20} color={Colors.textSecondary} style={styles.inputIcon} />
                <TextInput
                  style={styles.passwordInput}
                  placeholder="请输入新密码（至少6位）"
                  secureTextEntry={!showNewPwd}
                  value={newPassword}
                  onChangeText={handleNewPasswordChange}
                  placeholderTextColor={Colors.textPlaceholder}
                />
                <TouchableOpacity onPress={() => setShowNewPwd(!showNewPwd)}>
                  <Icon name={showNewPwd ? 'visibility-off' : 'visibility'} size={20} color={Colors.textSecondary} />
                </TouchableOpacity>
              </View>

              {/* 密码强度指示器 */}
              {newPassword.length > 0 && (
                <View style={styles.strengthContainer}>
                  <View style={styles.strengthBarBg}>
                    <Animated.View style={[styles.strengthBarFill, {width: passwordStrength.width, backgroundColor: passwordStrength.color}]} />
                  </View>
                  <Text style={[styles.strengthText, {color: passwordStrength.color}]}>
                    密码强度：{passwordStrength.level}
                  </Text>
                </View>
              )}

              {/* 确认密码输入 */}
              <View style={styles.inputWrapper}>
                <Icon name="lock-outline" size={20} color={Colors.textSecondary} style={styles.inputIcon} />
                <TextInput
                  style={styles.passwordInput}
                  placeholder="请再次输入新密码"
                  secureTextEntry={!showConfirmPwd}
                  value={confirmPassword}
                  onChangeText={setConfirmPassword}
                  placeholderTextColor={Colors.textPlaceholder}
                />
                <TouchableOpacity onPress={() => setShowConfirmPwd(!showConfirmPwd)}>
                  <Icon name={showConfirmPwd ? 'visibility-off' : 'visibility'} size={20} color={Colors.textSecondary} />
                </TouchableOpacity>
              </View>
            </View>

            <View style={styles.modalFooter}>
              <Button title="取消" variant="outline" style={styles.modalBtn} onPress={closePasswordModal} />
              <View style={styles.btnSpacing} />
              <Button title="确认修改" style={styles.modalBtn} onPress={handleSubmitPassword} />
            </View>
          </Animated.View>
        </View>
      </Modal>

      {/* ========== 关于我们Modal ========== */}
      <Modal visible={showAboutModal} transparent animationType="none">
        <View style={styles.modalOverlay}>
          <TouchableOpacity style={styles.modalBackdrop} onPress={closeAboutModal} activeOpacity={1} />
          <Animated.View
            style={[
              styles.aboutModal,
              {
                opacity: aboutModalAnim,
                transform: [{scale: aboutModalAnim.interpolate({inputRange: [0, 1], outputRange: [0.9, 1]})}],
              },
            ]}>
            <View style={styles.modalHeader}>
              <Text style={styles.modalTitle}>关于我们</Text>
              <TouchableOpacity onPress={closeAboutModal} hitSlop={{top: 10, bottom: 10, left: 10, right: 10}}>
                <Icon name="close" size={24} color={Colors.textSecondary} />
              </TouchableOpacity>
            </View>

            {/* 标签页切换 */}
            <View style={styles.tabBar}>
              {[
                {key: 'info', label: '应用信息'},
                {key: 'license', label: '开源许可'},
                {key: 'privacy', label: '隐私政策'},
              ].map(tab => (
                <TouchableOpacity
                  key={tab.key}
                  style={[styles.tabItem, aboutTab === tab.key && styles.tabItemActive]}
                  onPress={() => setAboutTab(tab.key)}>
                  <Text style={[styles.tabText, aboutTab === tab.key && styles.tabTextActive]}>{tab.label}</Text>
                </TouchableOpacity>
              ))}
            </View>

            {/* 应用信息内容 */}
            {aboutTab === 'info' && (
              <ScrollView style={styles.aboutContent} showsVerticalScrollIndicator={false}>
                <View style={styles.appLogo}>
                  <View style={styles.appLogoCircle}>
                    <Text style={styles.appLogoText}>C</Text>
                  </View>
                  <Text style={styles.appName}>CRM Mobile</Text>
                  <Text style={styles.appVersion}>v2.2.0 (Build 20260510)</Text>
                </View>

                <View style={styles.infoSection}>
                  <Text style={styles.infoTitle}>开发团队</Text>
                  <Text style={styles.infoText}>CRM研发中心 · 移动端团队</Text>
                </View>

                <View style={styles.infoSection}>
                  <Text style={styles.infoTitle}>官方网站</Text>
                  <Text style={styles.infoLink}>www.crm-mobile.com</Text>
                </View>

                <View style={styles.infoSection}>
                  <Text style={styles.infoTitle}>技术支持</Text>
                  <Text style={styles.infoLink}>support@crm-app.com</Text>
                </View>

                <TouchableOpacity style={styles.updateBtn} onPress={handleCheckUpdate} disabled={checkingUpdate}>
                  {checkingUpdate ? (
                    <ActivityIndicator size="small" color={Colors.primary} />
                  ) : (
                    <>
                      <Icon name="system-update" size={18} color={Colors.primary} />
                      <Text style={styles.updateBtnText}>检查更新</Text>
                    </>
                  )}
                </TouchableOpacity>
              </ScrollView>
            )}

            {/* 开源许可内容 */}
            {aboutTab === 'license' && (
              <ScrollView style={styles.aboutContent} showsVerticalScrollIndicator={false}>
                {[
                  {name: 'React Native', license: 'MIT License'},
                  {name: '@react-navigation/native', license: 'MIT License'},
                  {name: '@react-native-async-storage/async-storage', license: 'MIT License'},
                  {name: 'react-native-vector-icons', license: 'MIT License'},
                  {name: 'react-native-gesture-handler', license: 'MIT License'},
                  {name: 'react-native-reanimated', license: 'MIT License'},
                  {name: 'react-native-screens', license: 'MIT License'},
                  {name: '@react-native-community/netinfo', license: 'MIT License'},
                ].map((lib, index) => (
                  <View key={index} style={styles.licenseItem}>
                    <Text style={styles.licenseName}>{lib.name}</Text>
                    <Text style={styles.licenseType}>{lib.license}</Text>
                  </View>
                ))}
              </ScrollView>
            )}

            {/* 隐私政策内容 */}
            {aboutTab === 'privacy' && (
              <ScrollView style={styles.aboutContent} showsVerticalScrollIndicator={false}>
                <Text style={styles.privacyTitle}>隐私政策摘要</Text>
                <Text style={styles.privacyText}>
                  我们重视您的隐私保护。本应用收集的信息仅用于提供CRM服务。
                </Text>
                <Text style={styles.privacySubTitle}>我们收集的信息：</Text>
                <Text style={styles.privacyText}>
                  • 账户信息（用户名、邮箱）{'\n'}
                  • 设备信息（用于适配优化）{'\n'}
                  • 使用数据（用于改进服务）
                </Text>
                <Text style={styles.privacySubTitle}>信息安全：</Text>
                <Text style={styles.privacyText}>
                  所有数据均采用加密传输和存储，未经您授权不会向第三方披露。
                </Text>
                <Text style={styles.privacySubTitle}>服务条款：</Text>
                <Text style={styles.privacyText}>
                  使用本应用即表示您同意我们的服务条款。如有疑问请联系技术支持。
                </Text>
              </ScrollView>
            )}
          </Animated.View>
        </View>
      </Modal>

      {/* ========== 头像选择器 ========== */}
      <Modal visible={showAvatarPicker} transparent animationType="none">
        <View style={styles.modalOverlay}>
          <TouchableOpacity style={styles.modalBackdrop} onPress={closeAvatarPicker} activeOpacity={1} />
          <Animated.View
            style={[
              styles.avatarPicker,
              {
                opacity: avatarPickerAnim,
                transform: [{translateY: avatarPickerAnim.interpolate({inputRange: [0, 1], outputRange: [200, 0]})}],
              },
            ]}>
            <View style={styles.pickerHandle} />
            <Text style={styles.pickerTitle}>选择头像</Text>
            <TouchableOpacity style={styles.pickerOption} onPress={handleSelectCamera}>
              <Icon name="photo-camera" size={24} color={Colors.primary} />
              <Text style={styles.pickerOptionText}>拍照</Text>
            </TouchableOpacity>
            <View style={styles.pickerDivider} />
            <TouchableOpacity style={styles.pickerOption} onPress={handleSelectGallery}>
              <Icon name="photo-library" size={24} color={Colors.primary} />
              <Text style={styles.pickerOptionText}>从相册选择</Text>
            </TouchableOpacity>
            <TouchableOpacity style={styles.pickerCancel} onPress={closeAvatarPicker}>
              <Text style={styles.pickerCancelText}>取消</Text>
            </TouchableOpacity>
          </Animated.View>
        </View>
      </Modal>

      {/* ========== 个人资料编辑Modal ========== */}
      <Modal visible={showEditProfileModal} transparent animationType="none">
        <View style={styles.modalOverlay}>
          <TouchableOpacity style={styles.modalBackdrop} onPress={closeEditProfileModal} activeOpacity={1} />
          <Animated.View
            style={[
              styles.editProfileModal,
              {
                opacity: editProfileAnim,
                transform: [{translateY: editProfileAnim.interpolate({inputRange: [0, 1], outputRange: [50, 0]})}],
              },
            ]}>
            <View style={styles.modalHeader}>
              <Text style={styles.modalTitle}>编辑个人资料</Text>
              <TouchableOpacity onPress={closeEditProfileModal} hitSlop={{top: 10, bottom: 10, left: 10, right: 10}}>
                <Icon name="close" size={24} color={Colors.textSecondary} />
              </TouchableOpacity>
            </View>

            <ScrollView style={styles.editForm} showsVerticalScrollIndicator={false}>
              <View style={styles.formField}>
                <Text style={styles.fieldLabel}>昵称</Text>
                <TextInput
                  style={styles.formInput}
                  value={editForm.nickname}
                  onChangeText={(text) => setEditForm({...editForm, nickname: text})}
                  placeholder="请输入昵称"
                  placeholderTextColor={Colors.textPlaceholder}
                />
              </View>
              <View style={styles.formField}>
                <Text style={styles.fieldLabel}>手机号</Text>
                <TextInput
                  style={styles.formInput}
                  value={editForm.phone}
                  onChangeText={(text) => setEditForm({...editForm, phone: text})}
                  placeholder="请输入手机号"
                  keyboardType="phone-pad"
                  placeholderTextColor={Colors.textPlaceholder}
                />
              </View>
              <View style={styles.formField}>
                <Text style={styles.fieldLabel}>邮箱</Text>
                <TextInput
                  style={styles.formInput}
                  value={editForm.email}
                  onChangeText={(text) => setEditForm({...editForm, email: text})}
                  placeholder="请输入邮箱"
                  keyboardType="email-address"
                  autoCapitalize="none"
                  placeholderTextColor={Colors.textPlaceholder}
                />
              </View>
              <View style={styles.formField}>
                <Text style={styles.fieldLabel}>职位</Text>
                <TextInput
                  style={styles.formInput}
                  value={editForm.position}
                  onChangeText={(text) => setEditForm({...editForm, position: text})}
                  placeholder="请输入职位"
                  placeholderTextColor={Colors.textPlaceholder}
                />
              </View>
              <View style={styles.formField}>
                <Text style={styles.fieldLabel}>部门</Text>
                <TextInput
                  style={styles.formInput}
                  value={editForm.department}
                  onChangeText={(text) => setEditForm({...editForm, department: text})}
                  placeholder="请输入部门"
                  placeholderTextColor={Colors.textPlaceholder}
                />
              </View>
            </ScrollView>

            <View style={styles.modalFooter}>
              <Button title="取消" variant="outline" style={styles.modalBtn} onPress={closeEditProfileModal} />
              <View style={styles.btnSpacing} />
              <Button title="保存" style={styles.modalBtn} onPress={handleSaveProfile} />
            </View>
          </Animated.View>
        </View>
      </Modal>

      {/* ========== 语言选择Modal ========== */}
      <Modal visible={showLanguageModal} transparent animationType="none">
        <View style={styles.modalOverlay}>
          <TouchableOpacity style={styles.modalBackdrop} onPress={closeLanguageModal} activeOpacity={1} />
          <Animated.View
            style={[
              styles.languageModal,
              {
                opacity: languageModalAnim,
                transform: [{scale: languageModalAnim.interpolate({inputRange: [0, 1], outputRange: [0.9, 1]})}],
              },
            ]}>
            <View style={styles.modalHeader}>
              <Text style={styles.modalTitle}>选择语言</Text>
              <TouchableOpacity onPress={closeLanguageModal} hitSlop={{top: 10, bottom: 10, left: 10, right: 10}}>
                <Icon name="close" size={24} color={Colors.textSecondary} />
              </TouchableOpacity>
            </View>
            {[
              {code: 'zh', name: '简体中文', icon: '🇨🇳'},
              {code: 'en', name: 'English', icon: '🇺🇸'},
            ].map(lang => (
              <TouchableOpacity
                key={lang.code}
                style={[styles.languageOption, currentLanguage === lang.code && styles.languageOptionActive]}
                onPress={() => selectLanguage(lang.code)}>
                <Text style={styles.languageFlag}>{lang.icon}</Text>
                <Text style={styles.languageName}>{lang.name}</Text>
                {currentLanguage === lang.code && <Icon name="check" size={22} color={Colors.primary} />}
              </TouchableOpacity>
            ))}
          </Animated.View>
        </View>
      </Modal>

      {/* ========== 存储空间Modal ========== */}
      <Modal visible={showStorageModal} transparent animationType="none">
        <View style={styles.modalOverlay}>
          <TouchableOpacity style={styles.modalBackdrop} onPress={closeStorageModal} activeOpacity={1} />
          <Animated.View
            style={[
              styles.storageModal,
              {
                opacity: storageModalAnim,
                transform: [{translateY: storageModalAnim.interpolate({inputRange: [0, 1], outputRange: [50, 0]})}],
              },
            ]}>
            <View style={styles.modalHeader}>
              <Text style={styles.modalTitle}>存储空间</Text>
              <TouchableOpacity onPress={closeStorageModal} hitSlop={{top: 10, bottom: 10, left: 10, right: 10}}>
                <Icon name="close" size={24} color={Colors.textSecondary} />
              </TouchableOpacity>
            </View>
            <StorageInfoContent />
            <View style={styles.modalFooter}>
              <Button title="清理缓存" variant="outline" style={styles.modalBtn} onPress={() => { closeStorageModal(); handleClearCache(); }} />
              <View style={styles.btnSpacing} />
              <Button title="关闭" style={styles.modalBtn} onPress={closeStorageModal} />
            </View>
          </Animated.View>
        </View>
      </Modal>

      {/* ========== 帮助与反馈Modal ========== */}
      <Modal visible={showHelpModal} transparent animationType="none">
        <View style={styles.modalOverlay}>
          <TouchableOpacity style={styles.modalBackdrop} onPress={closeHelpModal} activeOpacity={1} />
          <Animated.View
            style={[
              styles.helpModal,
              {
                opacity: helpModalAnim,
                transform: [{scale: helpModalAnim.interpolate({inputRange: [0, 1], outputRange: [0.95, 1]})}],
              },
            ]}>
            <View style={styles.modalHeader}>
              <Text style={styles.modalTitle}>帮助与反馈</Text>
              <TouchableOpacity onPress={closeHelpModal} hitSlop={{top: 10, bottom: 10, left: 10, right: 10}}>
                <Icon name="close" size={24} color={Colors.textSecondary} />
              </TouchableOpacity>
            </View>

            {/* 标签页切换 */}
            <View style={styles.tabBar}>
              <TouchableOpacity
                style={[styles.tabItem, helpTab === 'faq' && styles.tabItemActive]}
                onPress={() => setHelpTab('faq')}>
                <Text style={[styles.tabText, helpTab === 'faq' && styles.tabTextActive]}>常见问题</Text>
              </TouchableOpacity>
              <TouchableOpacity
                style={[styles.tabItem, helpTab === 'feedback' && styles.tabItemActive]}
                onPress={() => setHelpTab('feedback')}>
                <Text style={[styles.tabText, helpTab === 'feedback' && styles.tabTextActive]}>意见反馈</Text>
              </TouchableOpacity>
            </View>

            {/* FAQ内容 */}
            {helpTab === 'faq' && (
              <ScrollView style={styles.helpContent} showsVerticalScrollIndicator={false}>
                {faqList.map((item, index) => (
                  <View key={index} style={styles.faqItem}>
                    <Text style={styles.faqQuestion}>
                      <Text style={styles.faqQMark}>Q：</Text>{item.q}
                    </Text>
                    <Text style={styles.faqAnswer}>
                      <Text style={styles.faqAMark}>A：</Text>{item.a}
                    </Text>
                  </View>
                ))}

                <View style={styles.contactSection}>
                  <Text style={styles.contactTitle}>联系客服</Text>
                  <View style={styles.contactButtons}>
                    <TouchableOpacity style={styles.contactBtn} onPress={() => contactSupport('phone')}>
                      <Icon name="phone" size={20} color={Colors.primary} />
                      <Text style={styles.contactBtnText}>拨打热线</Text>
                    </TouchableOpacity>
                    <TouchableOpacity style={styles.contactBtn} onPress={() => contactSupport('email')}>
                      <Icon name="email" size={20} color={Colors.primary} />
                      <Text style={styles.contactBtnText}>发送邮件</Text>
                    </TouchableOpacity>
                  </View>
                </View>
              </ScrollView>
            )}

            {/* 反馈表单 */}
            {helpTab === 'feedback' && (
              <ScrollView style={styles.helpContent} showsVerticalScrollIndicator={false}>
                <View style={styles.feedbackTypeContainer}>
                  <Text style={styles.fieldLabel}>反馈类型</Text>
                  <View style={styles.feedbackTypeRow}>
                    {[
                      {key: 'suggestion', label: '功能建议'},
                      {key: 'bug', label: 'Bug报告'},
                      {key: 'other', label: '其他'},
                    ].map(type => (
                      <TouchableOpacity
                        key={type.key}
                        style={[feedbackType === type.key ? styles.feedbackTypeActive : styles.feedbackTypeInactive]}
                        onPress={() => setFeedbackType(type.key)}>
                        <Text style={feedbackType === type.key ? styles.feedbackTypeActiveText : styles.feedbackTypeInactiveText}>
                          {type.label}
                        </Text>
                      </TouchableOpacity>
                    ))}
                  </View>
                </View>

                <View style={styles.formField}>
                  <Text style={styles.fieldLabel}>反馈内容</Text>
                  <TextInput
                    style={[styles.formInput, styles.feedbackTextarea]}
                    value={feedbackContent}
                    onChangeText={setFeedbackContent}
                    placeholder="请详细描述您的意见或遇到的问题..."
                    multiline
                    numberOfLines={5}
                    textAlignVertical="top"
                    placeholderTextColor={Colors.textPlaceholder}
                  />
                </View>

                <Button title="提交反馈" fullWidth onPress={handleSubmitFeedback} style={styles.submitBtn} />
              </ScrollView>
            )}
          </Animated.View>
        </View>
      </Modal>
    </View>
  );
};

// 存储信息展示组件
const StorageInfoContent = () => {
  const [storageData, setStorageData] = useState({total: '0.00', cache: '0.00', data: '0.00', itemCount: 0});
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    loadStorageData();
  }, []);

  const loadStorageData = async () => {
    setLoading(true);
    try {
      const keys = await AsyncStorage.getAllKeys();
      const cacheKeys = keys.filter(k => k.startsWith('cache_'));
      let totalSize = 0;
      for (const key of keys) {
        const value = await AsyncStorage.getItem(key);
        totalSize += (value || '').length * 2;
      }
      setStorageData({
        total: (totalSize / 1024 / 1024).toFixed(2),
        cache: ((cacheKeys.length * 512) / 1024 / 1024).toFixed(2),
        data: ((totalSize - cacheKeys.length * 512) / 1024 / 1024).toFixed(2),
        itemCount: keys.length,
      });
    } catch (error) {
      console.error('获取存储信息失败:', error);
    }
    setLoading(false);
  };

  if (loading) {
    return (
      <View style={styles.storageLoading}>
        <ActivityIndicator size="small" color={Colors.primary} />
        <Text style={styles.storageLoadingText}>正在计算...</Text>
      </View>
    );
  }

  return (
    <View style={styles.storageContent}>
      <View style={styles.storageTotal}>
        <Icon name="storage" size={32} color={Colors.primary} />
        <Text style={styles.storageTotalValue}>{storageData.total} MB</Text>
        <Text style={styles.storageTotalLabel}>总占用空间</Text>
      </View>
      <View style={styles.storageDetail}>
        <View style={styles.storageItem}>
          <View style={[styles.storageDot, {backgroundColor: Colors.warning}]} />
          <Text style={styles.storageItemLabel}>缓存数据</Text>
          <Text style={styles.storageItemValue}>{storageData.cache} MB</Text>
        </View>
        <View style={styles.storageItem}>
          <View style={[styles.storageDot, {backgroundColor: Colors.primary}]} />
          <Text style={styles.storageItemLabel}>业务数据</Text>
          <Text style={styles.storageItemValue}>{storageData.data} MB</Text>
        </View>
        <View style={styles.storageItem}>
          <View style={[styles.storageDot, {backgroundColor: Colors.success}]} />
          <Text style={styles.storageItemLabel}>存储条目</Text>
          <Text style={styles.storageItemValue}>{storageData.itemCount} 项</Text>
        </View>
      </View>
    </View>
  );
};

const styles = StyleSheet.create({
  container: {
    flex: 1,
    backgroundColor: Colors.bgTertiary,
  },

  // ====== 头部区域样式 ======
  header: {
    backgroundColor: Colors.primary,
    paddingTop: (Guidelines.statusBarHeight || 0) + Spacing.xl,
    paddingBottom: Spacing.xxl,
    paddingHorizontal: Spacing.xxl,
    alignItems: 'center',
    borderBottomLeftRadius: BorderRadius.xl * 1.5,
    borderBottomRightRadius: BorderRadius.xl * 1.5,
  },
  avatarContainer: {
    position: 'relative',
    marginBottom: Spacing.lg,
  },
  avatar: {
    width: 90,
    height: 90,
    borderRadius: 45,
    backgroundColor: '#fff',
    justifyContent: 'center',
    alignItems: 'center',
    elevation: 4,
    shadowColor: '#000',
    shadowOffset: {width: 0, height: 4},
    shadowOpacity: 0.15,
    shadowRadius: 8,
  },
  avatarImage: {
    width: 90,
    height: 90,
    borderRadius: 45,
    backgroundColor: '#fff',
    elevation: 4,
    shadowColor: '#000',
    shadowOffset: {width: 0, height: 4},
    shadowOpacity: 0.15,
    shadowRadius: 8,
  },
  avatarText: {
    fontSize: 36,
    fontWeight: 'bold',
    color: Colors.primary,
  },
  editBadge: {
    position: 'absolute',
    bottom: 0,
    right: 0,
    width: 28,
    height: 28,
    borderRadius: 14,
    backgroundColor: Colors.warning,
    justifyContent: 'center',
    alignItems: 'center',
    borderWidth: 3,
    borderColor: '#fff',
  },
  userName: {
    fontSize: FontSize.xxxl,
    fontWeight: 'bold',
    color: '#fff',
    marginBottom: Spacing.xs,
  },
  userRole: {
    fontSize: FontSize.md,
    color: 'rgba(255,255,255,0.85)',
    marginBottom: Spacing.xs,
  },
  userEmail: {
    fontSize: FontSize.sm,
    color: 'rgba(255,255,255,0.7)',
  },
  statsRow: {
    flexDirection: 'row',
    alignItems: 'center',
    marginTop: Spacing.xl,
    backgroundColor: 'rgba(255,255,255,0.15)',
    borderRadius: BorderRadius.lg,
    paddingVertical: Spacing.md + Spacing.sm,
    paddingHorizontal: Spacing.xxl,
  },
  statItem: {
    flex: 1,
    alignItems: 'center',
  },
  statValue: {
    fontSize: FontSize.xl,
    fontWeight: 'bold',
    color: '#fff',
  },
  statLabel: {
    fontSize: FontSize.sm,
    color: 'rgba(255,255,255,0.8)',
    marginTop: 2,
  },
  statDivider: {
    width: 1,
    height: 30,
    backgroundColor: 'rgba(255,255,255,0.3)',
  },

  // ====== 菜单卡片样式 ======
  menuCard: {
    marginHorizontal: Spacing.lg,
    marginTop: Spacing.lg,
    padding: 0,
    overflow: 'hidden',
  },
  menuItem: {
    flexDirection: 'row',
    alignItems: 'center',
    justifyContent: 'space-between',
    paddingVertical: Spacing.lg + Spacing.sm,
    paddingHorizontal: Spacing.lg,
    borderBottomWidth: 1,
    borderBottomColor: Colors.bgSecondary,
  },
  menuLeft: {
    flexDirection: 'row',
    alignItems: 'center',
    flex: 1,
  },
  menuIcon: {
    width: 40,
    height: 40,
    borderRadius: 20,
    justifyContent: 'center',
    alignItems: 'center',
    marginRight: Spacing.md,
  },
  menuTextContainer: {
    flex: 1,
  },
  menuLabel: {
    fontSize: FontSize.md,
    fontWeight: '500',
    color: Colors.textPrimary,
  },
  menuSubtitle: {
    fontSize: FontSize.sm,
    color: Colors.textPlaceholder,
    marginTop: 2,
  },

  // ====== 退出登录区域 ======
  logoutContainer: {
    paddingHorizontal: Spacing.lg,
    paddingTop: Spacing.xl,
    alignItems: 'center',
  },
  logoutBtn: {
    borderColor: Colors.danger,
  },
  versionText: {
    marginTop: Spacing.lg,
    fontSize: FontSize.sm,
    color: Colors.textPlaceholder,
  },

  // ====== Toast提示样式 ======
  toastContainer: {
    position: 'absolute',
    top: 80,
    left: 0,
    right: 0,
    alignItems: 'center',
    zIndex: 9999,
  },
  toastBox: {
    flexDirection: 'row',
    alignItems: 'center',
    backgroundColor: 'rgba(0,0,0,0.75)',
    paddingHorizontal: Spacing.lg,
    paddingVertical: Spacing.md,
    borderRadius: BorderRadius.lg,
  },
  toastText: {
    color: '#fff',
    fontSize: FontSize.md,
    marginLeft: Spacing.sm,
  },

  // ====== Modal通用样式 ======
  modalOverlay: {
    flex: 1,
    justifyContent: 'center',
    alignItems: 'center',
    backgroundColor: 'rgba(0,0,0,0.5)',
  },
  modalBackdrop: {
    ...StyleSheet.absoluteFillObject,
  },
  modalHeader: {
    flexDirection: 'row',
    alignItems: 'center',
    justifyContent: 'space-between',
    paddingHorizontal: Spacing.lg,
    paddingVertical: Spacing.md,
    borderBottomWidth: 1,
    borderBottomColor: Colors.borderLight,
  },
  modalTitle: {
    fontSize: FontSize.xl,
    fontWeight: 'bold',
    color: Colors.textPrimary,
  },
  modalFooter: {
    flexDirection: 'row',
    paddingHorizontal: Spacing.lg,
    paddingVertical: Spacing.md,
    borderTopWidth: 1,
    borderTopColor: Colors.borderLight,
  },
  modalBtn: {
    flex: 1,
  },
  btnSpacing: {
    width: Spacing.md,
  },

  // ====== 修改密码Modal样式 ======
  passwordModal: {
    width: SCREEN_WIDTH - Spacing.xxl * 2,
    maxHeight: SCREEN_WIDTH * 1.3,
    backgroundColor: '#fff',
    borderRadius: BorderRadius.xl,
    overflow: 'hidden',
  },
  passwordForm: {
    padding: Spacing.lg,
  },
  inputWrapper: {
    flexDirection: 'row',
    alignItems: 'center',
    borderWidth: 1,
    borderColor: Colors.border,
    borderRadius: BorderRadius.md,
    paddingHorizontal: Spacing.md,
    marginVertical: Spacing.xs,
    backgroundColor: Colors.bgPrimary,
  },
  inputIcon: {
    marginRight: Spacing.sm,
  },
  passwordInput: {
    flex: 1,
    fontSize: FontSize.md,
    color: Colors.textPrimary,
    paddingVertical: Spacing.md,
  },
  strengthContainer: {
    marginTop: Spacing.xs,
    marginBottom: Spacing.sm,
  },
  strengthBarBg: {
    height: 4,
    backgroundColor: Colors.bgSecondary,
    borderRadius: 2,
    overflow: 'hidden',
  },
  strengthBarFill: {
    height: '100%',
    borderRadius: 2,
  },
  strengthText: {
    fontSize: FontSize.xs,
    marginTop: Spacing.xs,
    textAlign: 'right',
  },

  // ====== 关于我们Modal样式 ======
  aboutModal: {
    width: SCREEN_WIDTH - Spacing.xxl * 2,
    maxHeight: SCREEN_HEIGHT * 0.75,
    backgroundColor: '#fff',
    borderRadius: BorderRadius.xl,
    overflow: 'hidden',
  },
  tabBar: {
    flexDirection: 'row',
    borderBottomWidth: 1,
    borderBottomColor: Colors.borderLight,
  },
  tabItem: {
    flex: 1,
    paddingVertical: Spacing.md,
    alignItems: 'center',
    borderBottomWidth: 2,
    borderBottomColor: 'transparent',
  },
  tabItemActive: {
    borderBottomColor: Colors.primary,
  },
  tabText: {
    fontSize: FontSize.md,
    color: Colors.textSecondary,
  },
  tabTextActive: {
    color: Colors.primary,
    fontWeight: '600',
  },
  aboutContent: {
    padding: Spacing.lg,
    maxHeight: SCREEN_HEIGHT * 0.55,
  },
  appLogo: {
    alignItems: 'center',
    paddingBottom: Spacing.lg,
    borderBottomWidth: 1,
    borderBottomColor: Colors.borderLight,
    marginBottom: Spacing.lg,
  },
  appLogoCircle: {
    width: 64,
    height: 64,
    borderRadius: 32,
    backgroundColor: Colors.primary,
    justifyContent: 'center',
    alignItems: 'center',
    marginBottom: Spacing.md,
  },
  appLogoText: {
    fontSize: 28,
    fontWeight: 'bold',
    color: '#fff',
  },
  appName: {
    fontSize: FontSize.xxl,
    fontWeight: 'bold',
    color: Colors.textPrimary,
  },
  appVersion: {
    fontSize: FontSize.sm,
    color: Colors.textSecondary,
    marginTop: Spacing.xs,
  },
  infoSection: {
    marginBottom: Spacing.md,
  },
  infoTitle: {
    fontSize: FontSize.sm,
    color: Colors.textSecondary,
    marginBottom: Spacing.xs,
  },
  infoText: {
    fontSize: FontSize.md,
    color: Colors.textPrimary,
  },
  infoLink: {
    fontSize: FontSize.md,
    color: Colors.primary,
  },
  updateBtn: {
    flexDirection: 'row',
    alignItems: 'center',
    justifyContent: 'center',
    paddingVertical: Spacing.md,
    marginTop: Spacing.md,
    borderWidth: 1,
    borderColor: Colors.primary,
    borderRadius: BorderRadius.md,
  },
  updateBtnText: {
    fontSize: FontSize.md,
    color: Colors.primary,
    marginLeft: Spacing.sm,
  },
  licenseItem: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'center',
    paddingVertical: Spacing.md,
    borderBottomWidth: 1,
    borderBottomColor: Colors.borderLight,
  },
  licenseName: {
    fontSize: FontSize.md,
    color: Colors.textPrimary,
  },
  licenseType: {
    fontSize: FontSize.sm,
    color: Colors.textSecondary,
    backgroundColor: Colors.bgSecondary,
    paddingHorizontal: Spacing.sm,
    paddingVertical: 2,
    borderRadius: BorderRadius.sm,
  },
  privacyTitle: {
    fontSize: FontSize.lg,
    fontWeight: 'bold',
    color: Colors.textPrimary,
    marginBottom: Spacing.md,
  },
  privacySubTitle: {
    fontSize: FontSize.md,
    fontWeight: '600',
    color: Colors.textPrimary,
    marginTop: Spacing.md,
    marginBottom: Spacing.xs,
  },
  privacyText: {
    fontSize: FontSize.sm,
    color: Colors.textRegular,
    lineHeight: 20,
  },

  // ====== 头像选择器样式 ======
  avatarPicker: {
    position: 'absolute',
    bottom: 0,
    left: 0,
    right: 0,
    backgroundColor: '#fff',
    borderTopLeftRadius: BorderRadius.xl,
    borderTopRightRadius: BorderRadius.xl,
    paddingBottom: Guideline.isIOS ? 34 : 20,
  },
  pickerHandle: {
    width: 36,
    height: 4,
    backgroundColor: Colors.border,
    borderRadius: 2,
    alignSelf: 'center',
    marginTop: Spacing.sm,
    marginBottom: Spacing.md,
  },
  pickerTitle: {
    fontSize: FontSize.lg,
    fontWeight: 'bold',
    color: Colors.textPrimary,
    textAlign: 'center',
    marginBottom: Spacing.lg,
  },
  pickerOption: {
    flexDirection: 'row',
    alignItems: 'center',
    paddingHorizontal: Spacing.xxl,
    paddingVertical: Spacing.lg,
  },
  pickerOptionText: {
    fontSize: FontSize.lg,
    color: Colors.textPrimary,
    marginLeft: Spacing.lg,
  },
  pickerDivider: {
    height: 1,
    backgroundColor: Colors.borderLight,
  },
  pickerCancel: {
    paddingVertical: Spacing.lg,
    marginTop: Spacing.sm,
    borderTopWidth: 1,
    borderTopColor: Colors.borderLight,
  },
  pickerCancelText: {
    fontSize: FontSize.lg,
    color: Colors.danger,
    textAlign: 'center',
  },

  // ====== 个人资料编辑Modal样式 ======
  editProfileModal: {
    width: SCREEN_WIDTH - Spacing.xxl * 2,
    maxHeight: SCREEN_HEIGHT * 0.75,
    backgroundColor: '#fff',
    borderRadius: BorderRadius.xl,
    overflow: 'hidden',
  },
  editForm: {
    padding: Spacing.lg,
    maxHeight: SCREEN_HEIGHT * 0.45,
  },
  formField: {
    marginBottom: Spacing.md,
  },
  fieldLabel: {
    fontSize: FontSize.sm,
    color: Colors.textSecondary,
    marginBottom: Spacing.xs,
    fontWeight: '500',
  },
  formInput: {
    borderWidth: 1,
    borderColor: Colors.border,
    borderRadius: BorderRadius.md,
    paddingHorizontal: Spacing.md,
    paddingVertical: Spacing.md,
    fontSize: FontSize.md,
    color: Colors.textPrimary,
    backgroundColor: Colors.bgPrimary,
  },
  feedbackTextarea: {
    minHeight: 100,
    textAlignVertical: 'top',
  },

  // ====== 语言选择Modal样式 ======
  languageModal: {
    width: SCREEN_WIDTH - Spacing.xxl * 2,
    backgroundColor: '#fff',
    borderRadius: BorderRadius.xl,
    overflow: 'hidden',
  },
  languageOption: {
    flexDirection: 'row',
    alignItems: 'center',
    paddingHorizontal: Spacing.lg,
    paddingVertical: Spacing.lg,
    borderBottomWidth: 1,
    borderBottomColor: Colors.borderLight,
  },
  languageOptionActive: {
    backgroundColor: Colors.primaryLight,
  },
  languageFlag: {
    fontSize: 24,
    marginRight: Spacing.md,
  },
  languageName: {
    flex: 1,
    fontSize: FontSize.md,
    color: Colors.textPrimary,
  },

  // ====== 存储空间Modal样式 ======
  storageModal: {
    width: SCREEN_WIDTH - Spacing.xxl * 2,
    backgroundColor: '#fff',
    borderRadius: BorderRadius.xl,
    overflow: 'hidden',
  },
  storageLoading: {
    alignItems: 'center',
    paddingVertical: Spacing.xxl,
  },
  storageLoadingText: {
    fontSize: FontSize.md,
    color: Colors.textSecondary,
    marginTop: Spacing.sm,
  },
  storageContent: {
    padding: Spacing.lg,
  },
  storageTotal: {
    alignItems: 'center',
    paddingVertical: Spacing.lg,
    borderBottomWidth: 1,
    borderBottomColor: Colors.borderLight,
  },
  storageTotalValue: {
    fontSize: FontSize.title,
    fontWeight: 'bold',
    color: Colors.textPrimary,
    marginTop: Spacing.sm,
  },
  storageTotalLabel: {
    fontSize: FontSize.sm,
    color: Colors.textSecondary,
    marginTop: Spacing.xs,
  },
  storageDetail: {
    paddingTop: Spacing.md,
  },
  storageItem: {
    flexDirection: 'row',
    alignItems: 'center',
    paddingVertical: Spacing.md,
  },
  storageDot: {
    width: 10,
    height: 10,
    borderRadius: 5,
    marginRight: Spacing.md,
  },
  storageItemLabel: {
    flex: 1,
    fontSize: FontSize.md,
    color: Colors.textRegular,
  },
  storageItemValue: {
    fontSize: FontSize.md,
    fontWeight: '600',
    color: Colors.textPrimary,
  },

  // ====== 帮助与反馈Modal样式 ======
  helpModal: {
    width: SCREEN_WIDTH - Spacing.xxl * 2,
    maxHeight: SCREEN_HEIGHT * 0.8,
    backgroundColor: '#fff',
    borderRadius: BorderRadius.xl,
    overflow: 'hidden',
  },
  helpContent: {
    padding: Spacing.lg,
    maxHeight: SCREEN_HEIGHT * 0.58,
  },
  faqItem: {
    marginBottom: Spacing.lg,
    paddingBottom: Spacing.lg,
    borderBottomWidth: 1,
    borderBottomColor: Colors.borderLight,
  },
  faqQuestion: {
    fontSize: FontSize.md,
    fontWeight: '600',
    color: Colors.textPrimary,
    lineHeight: 22,
  },
  faqQMark: {
    color: Colors.primary,
  },
  faqAnswer: {
    fontSize: FontSize.sm,
    color: Colors.textRegular,
    lineHeight: 20,
    marginTop: Spacing.sm,
  },
  faqAMark: {
    color: Colors.success,
    fontWeight: '600',
  },
  contactSection: {
    marginTop: Spacing.md,
    paddingTop: Spacing.lg,
    borderTopWidth: 1,
    borderTopColor: Colors.borderLight,
  },
  contactTitle: {
    fontSize: FontSize.md,
    fontWeight: '600',
    color: Colors.textPrimary,
    marginBottom: Spacing.md,
  },
  contactButtons: {
    flexDirection: 'row',
    gap: Spacing.md,
  },
  contactBtn: {
    flex: 1,
    flexDirection: 'row',
    alignItems: 'center',
    justifyContent: 'center',
    paddingVertical: Spacing.md,
    borderWidth: 1,
    borderColor: Colors.primary,
    borderRadius: BorderRadius.md,
  },
  contactBtnText: {
    fontSize: FontSize.md,
    color: Colors.primary,
    marginLeft: Spacing.xs,
  },
  feedbackTypeContainer: {
    marginBottom: Spacing.md,
  },
  feedbackTypeRow: {
    flexDirection: 'row',
    gap: Spacing.sm,
  },
  feedbackTypeInactive: {
    flex: 1,
    paddingVertical: Spacing.sm,
    borderWidth: 1,
    borderColor: Colors.border,
    borderRadius: BorderRadius.md,
    alignItems: 'center',
  },
  feedbackTypeActive: {
    flex: 1,
    paddingVertical: Spacing.sm,
    borderWidth: 1,
    borderColor: Colors.primary,
    borderRadius: BorderRadius.md,
    alignItems: 'center',
    backgroundColor: Colors.primaryLight,
  },
  feedbackTypeInactiveText: {
    fontSize: FontSize.sm,
    color: Colors.textSecondary,
  },
  feedbackTypeActiveText: {
    fontSize: FontSize.sm,
    color: Colors.primary,
    fontWeight: '600',
  },
  submitBtn: {
    marginTop: Spacing.lg,
  },
});

export default ProfileScreen;
