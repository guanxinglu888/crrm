import React, {useState, useEffect, useCallback, useRef, useMemo} from 'react';
import {
  View,
  Text,
  StyleSheet,
  FlatList,
  TouchableOpacity,
  RefreshControl,
  Modal,
  Animated,
  Dimensions,
  Alert,
  Share,
  Linking,
} from 'react-native';
import Icon from 'react-native-vector-icons/MaterialIcons';
import AsyncStorage from '@react-native-async-storage/async-storage';
import {
  SearchBar,
  FilterBar,
  FilterChip,
  EmptyList,
  LoadingMore,
} from '../components/Common';
import {EmptyState, LoadingSpinner, ErrorState} from '../components/States';

const {width: SCREEN_WIDTH, height: SCREEN_HEIGHT} = Dimensions.get('window');

const SEARCH_HISTORY_KEY = 'customer_search_history';
const PAGE_SIZE = 15;

const MOCK_CUSTOMERS = [
  {id: 1, company_name: '华为技术有限公司', contact_person: '张伟', phone: '13800138001', address: '深圳市龙岗区坂田华为基地', level: 'A', source: '展会', industry: 'IT', city: '深圳', status: 1, last_contact: '2024-01-15', created_at: '2023-06-10', starred: true},
  {id: 2, company_name: '阿里巴巴集团', contact_person: '李娜', phone: '13800138002', address: '杭州市余杭区文一西路969号', level: 'A', source: '网络推广', industry: 'IT', city: '杭州', status: 1, last_contact: '2024-01-14', created_at: '2023-05-20', starred: true},
  {id: 3, company_name: '腾讯科技（深圳）有限公司', contact_person: '王强', phone: '13800138003', address: '深圳市南山区科技园腾讯大厦', level: 'A', source: '转介绍', industry: 'IT', city: '深圳', status: 1, last_contact: '2024-01-13', created_at: '2023-07-15', starred: false},
  {id: 4, company_name: '中国工商银行股份有限公司', contact_person: '刘洋', phone: '13800138004', address: '北京市西城区复兴门内大街55号', level: 'B', source: '主动开发', industry: '金融', city: '北京', status: 1, last_contact: '2024-01-12', created_at: '2023-08-05', starred: false},
  {id: 5, company_name: '比亚迪股份有限公司', contact_person: '陈静', phone: '13800138005', address: '深圳市坪山区比亚迪路3009号', level: 'A', source: '展会', industry: '制造', city: '深圳', status: 1, last_contact: '2024-01-11', created_at: '2023-09-01', starred: true},
  {id: 6, company_name: '京东集团', contact_person: '赵磊', phone: '13800138006', address: '北京市大兴区科创十一街18号院', level: 'B', source: '网络推广', industry: '零售', city: '北京', status: 1, last_contact: '2024-01-10', created_at: '2023-09-15', starred: false},
  {id: 7, company_name: '美的集团股份有限公司', contact_person: '孙丽', phone: '13800138007', address: '佛山市顺德区美的大道6号', level: 'B', source: '转介绍', industry: '制造', city: '佛山', status: 0, last_contact: '2024-01-09', created_at: '2023-10-01', starred: false},
  {id: 8, company_name: '字节跳动科技有限公司', contact_person: '周杰', phone: '13800138008', address: '北京市海淀区北三环西路甲18号', level: 'A', source: '主动开发', industry: 'IT', city: '北京', status: 1, last_contact: '2024-01-08', created_at: '2023-10-20', starred: true},
  {id: 9, company_name: '中国平安保险（集团）股份有限公司', contact_person: '吴敏', phone: '13800138009', address: '深圳市福田区益田路6003号荣超商务中心', level: 'B', source: '其他', industry: '金融', city: '深圳', status: 1, last_contact: '2024-01-07', created_at: '2023-11-01', starred: false},
  {id: 10, company_name: '小米科技有限责任公司', contact_person: '郑涛', phone: '13800138010', address: '北京市海淀区清河中街68号华润五彩城', level: 'B', source: '网络推广', industry: 'IT', city: '北京', status: 1, last_contact: '2024-01-06', created_at: '2023-11-15', starred: false},
  {id: 11, company_name: '海尔智家股份有限公司', contact_person: '冯雪', phone: '13800138011', address: '青岛市崂山区海尔路1号', level: 'C', source: '转介绍', industry: '制造', city: '青岛', status: 0, last_contact: '2024-01-05', created_at: '2023-12-01', starred: false},
  {id: 12, company_name: '网易（杭州）网络有限公司', contact_person: '何勇', phone: '13800138012', address: '杭州市滨江区网商路599号网易大厦', level: 'C', source: '主动开发', industry: 'IT', city: '杭州', status: 1, last_contact: '2024-01-04', created_at: '2023-12-10', starred: false},
  {id: 13, company_name: '上海汽车集团股份有限公司', contact_person: '林芳', phone: '13800138013', address: '上海市浦东新区张江高科技园区', level: 'A', source: '展会', industry: '制造', city: '上海', status: 1, last_contact: '2024-01-03', created_at: '2023-12-20', starred: true},
  {id: 14, company_name: '新东方教育科技集团有限公司', contact_person: '罗明', phone: '13800138014', address: '北京市海淀区海淀中街6号', level: 'C', source: '网络推广', industry: '教育', city: '北京', status: 0, last_contact: '2024-01-02', created_at: '2024-01-01', starred: false},
  {id: 15, company_name: '药明康德生命化学有限公司', contact_person: '梁华', phone: '13800138015', address: '上海市外高桥保税区富特中路288号', level: 'B', source: '主动开发', industry: '医疗', city: '上海', status: 1, last_contact: '2024-01-01', created_at: '2024-01-05', starred: false},
  {id: 16, company_name: '顺丰控股股份有限公司', contact_person: '宋婷', phone: '13800138016', address: '深圳市福田区福华路新世界商务中心', level: 'B', source: '转介绍', industry: '物流', city: '深圳', status: 1, last_contact: '2023-12-30', created_at: '2024-01-10', starred: false},
  {id: 17, company_name: '万科企业股份有限公司', contact_person: '唐军', phone: '13800138017', address: '深圳市盐田区大梅沙环梅路33号万科中心', level: 'A', source: '展会', industry: '房地产', city: '深圳', status: 1, last_contact: '2023-12-29', created_at: '2024-01-15', starred: true},
  {id: 18, company_name: '格力电器股份有限公司', contact_person: '韩冰', phone: '13800138018', address: '珠海市前山金鸡西路', level: 'B', source: '网络推广', industry: '制造', city: '珠海', status: 0, last_contact: '2023-12-28', created_at: '2024-01-18', starred: false},
  {id: 19, company_name: '滴滴出行科技有限公司', contact_person: '曹阳', phone: '13800138019', address: '北京市海淀区中关村软件园二期', level: 'C', source: '主动开发', industry: 'IT', city: '北京', status: 1, last_contact: '2023-12-27', created_at: '2024-01-20', starred: false},
  {id: 20, company_name: '美团点评', contact_person: '许燕', phone: '13800138020', address: '北京市朝阳区望京东路6号', level: 'B', source: '转介绍', industry: 'IT', city: '北京', status: 1, last_contact: '2023-12-26', created_at: '2024-01-22', starred: false},
  {id: 21, company_name: '宁德时代新能源科技股份有限公司', contact_person: '邓超', phone: '13800138021', address: '福建省宁德市东侨经济开发区', level: 'A', source: '展会', industry: '制造', city: '宁德', status: 1, last_contact: '2023-12-25', created_at: '2024-01-25', starred: true},
  {id: 22, company_name: '中芯国际集成电路制造有限公司', contact_person: '萧然', phone: '13800138022', address: '上海市浦东新区张江路18号', level: 'A', source: '主动开发', industry: '制造', city: '上海', status: 1, last_contact: '2023-12-24', created_at: '2024-01-28', starred: false},
  {id: 23, company_name: '好未来教育集团', contact_person: '彭飞', phone: '13800138023', address: '北京市海淀区中关村大街32号', level: 'D', source: '网络推广', industry: '教育', city: '北京', status: 0, last_contact: '2023-12-20', created_at: '2024-02-01', starred: false},
  {id: 24, company_name: '瑞幸咖啡（中国）有限公司', contact_person: '蒋玲', phone: '13800138024', address: '厦门市思明区观音山商务营运中心', level: 'C', source: '其他', industry: '零售', city: '厦门', status: 1, last_contact: '2023-12-18', created_at: '2024-02-03', starred: false},
  {id: 25, company_name: '科大讯飞股份有限公司', contact_person: '袁浩', phone: '13800138025', address: '合肥市高新区望江西路666号', level: 'B', source: '转介绍', industry: 'IT', city: '合肥', status: 1, last_contact: '2023-12-15', created_at: '2024-02-05', starred: false},
  {id: 26, company_name: '长城汽车股份有限公司', contact_person: '卢萍', phone: '13800138026', address: '河北省保定市朝阳南大街2266号', level: 'C', source: '主动开发', industry: '制造', city: '保定', status: 0, last_contact: '2023-12-10', created_at: '2024-02-08', starred: false},
  {id: 27, company_name: '安踏体育用品有限公司', contact_person: '戴峰', phone: '13800138027', address: '福建省厦门市思明区观音山商务中心', level: 'D', source: '网络推广', industry: '零售', city: '厦门', status: 1, last_contact: '2023-12-05', created_at: '2024-02-10', starred: false},
  {id: 28, company_name: '云南白药集团股份有限公司', contact_person: '夏雨', phone: '13800138028', address: '昆明市呈贡县云南白药街3686号', level: 'C', source: '展会', industry: '医疗', city: '昆明', status: 1, last_contact: '2023-12-01', created_at: '2024-02-12', starred: false},
];

const LEVEL_CONFIG = {
  A: {label: 'A级', color: '#FFD700', textColor: '#000', bgColor: '#FFF9E6'},
  B: {label: 'B级', color: '#C0C0C0', textColor: '#333', bgColor: '#F5F5F5'},
  C: {label: 'C级', color: '#CD7F32', textColor: '#fff', bgColor: '#FFF4E6'},
  D: {label: 'D级', color: '#999', textColor: '#fff', bgColor: '#F0F0F0'},
};

const SOURCE_MAP = {
  '网络推广': 'network',
  '展会': 'exhibition',
  '转介绍': 'referral',
  '主动开发': 'development',
  '其他': 'other',
};

const INDUSTRY_OPTIONS = ['IT', '金融', '制造', '零售', '教育', '医疗', '房地产', '物流', '其他'];
const CITY_OPTIONS = ['北京', '上海', '广州', '深圳', '杭州', '成都', '武汉', '南京', '西安', '重庆', '青岛', '佛山', '珠海', '宁德', '合肥', '保定', '厦门', '昆明'];

const QUICK_FILTERS = [
  {label: '全部', value: 'all', icon: 'apps'},
  {label: '我的客户', value: 'mine', icon: 'person'},
  {label: '公海客户', value: 'public', icon: 'people'},
  {label: '最近添加', value: 'recent', icon: 'schedule'},
  {label: '星标客户', value: 'starred', icon: 'star'},
];

const SORT_OPTIONS = [
  {label: '创建时间 ↓', value: 'created_desc', field: 'created_at', order: 'desc'},
  {label: '创建时间 ↑', value: 'created_asc', field: 'created_at', order: 'asc'},
  {label: '最后联系 ↓', value: 'contact_desc', field: 'last_contact', order: 'desc'},
  {label: '最后联系 ↑', value: 'contact_asc', field: 'last_contact', order: 'asc'},
  {label: '名称 A-Z', value: 'name_asc', field: 'company_name', order: 'asc'},
  {label: '名称 Z-A', value: 'name_desc', field: 'company_name', order: 'desc'},
  {label: '等级 高→低', value: 'level_desc', field: 'level', order: 'desc'},
];

const HOT_SEARCH_TAGS = ['重要客户', '最近联系', 'A级客户', '深圳地区', 'IT行业'];

const CustomerListScreen = ({navigation}) => {
  const [customers, setCustomers] = useState([]);
  const [allCustomers, setAllCustomers] = useState([]);
  const [refreshing, setRefreshing] = useState(false);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [searchText, setSearchText] = useState('');
  const [searchHistory, setSearchHistory] = useState([]);
  const [showSearchHistory, setShowSearchHistory] = useState(false);
  const [selectedQuickFilter, setSelectedQuickFilter] = useState('all');
  const [showFilterPanel, setShowFilterPanel] = useState(false);
  const [advancedFilters, setAdvancedFilters] = useState({
    levels: [],
    sources: [],
    industries: [],
    cities: [],
    createTimeRange: null,
    lastContactRange: null,
  });
  const [selectedSort, setSelectedSort] = useState('created_desc');
  const [showSortModal, setShowSortModal] = useState(false);
  const [currentPage, setCurrentPage] = useState(1);
  const [hasMore, setHasMore] = useState(true);
  const [loadingMore, setLoadingMore] = useState(false);
  const [batchMode, setBatchMode] = useState(false);
  const [selectedIds, setSelectedIds] = useState(new Set());
  const [showActionMenu, setShowActionMenu] = useState(false);
  const [actionMenuCustomer, setActionMenuCustomer] = useState(null);
  const filterPanelAnim = useRef(new Animated.Value(SCREEN_HEIGHT)).current;
  const sortModalAnim = useRef(new Animated.Value(0)).current;
  const searchTimeoutRef = useRef(null);

  useEffect(() => {
    loadSearchHistory();
    loadInitialData();
  }, []);

  useEffect(() => {
    if (searchText.length > 0) {
      setShowSearchHistory(true);
    } else {
      setShowSearchHistory(false);
    }
  }, [searchText]);

  const loadSearchHistory = async () => {
    try {
      const history = await AsyncStorage.getItem(SEARCH_HISTORY_KEY);
      if (history) {
        setSearchHistory(JSON.parse(history));
      }
    } catch (e) {
      console.error('加载搜索历史失败:', e);
    }
  };

  const saveSearchHistory = async (text) => {
    try {
      let newHistory = [text, ...searchHistory.filter((h) => h !== text)];
      newHistory = newHistory.slice(0, 5);
      await AsyncStorage.setItem(SEARCH_HISTORY_KEY, JSON.stringify(newHistory));
      setSearchHistory(newHistory);
    } catch (e) {
      console.error('保存搜索历史失败:', e);
    }
  };

  const clearSearchHistory = async () => {
    try {
      await AsyncStorage.removeItem(SEARCH_HISTORY_KEY);
      setSearchHistory([]);
    } catch (e) {
      console.error('清空搜索历史失败:', e);
    }
  };

  const handleSearchChange = (text) => {
    setSearchText(text);
    if (searchTimeoutRef.current) {
      clearTimeout(searchTimeoutRef.current);
    }
    searchTimeoutRef.current = setTimeout(() => {
      if (text.trim()) {
        saveSearchHistory(text.trim());
      }
      applyFiltersAndSort();
    }, 300);
  };

  const handleSearchClear = () => {
    setSearchText('');
    setShowSearchHistory(false);
    applyFiltersAndSort();
  };

  const handleHotTagPress = (tag) => {
    switch (tag) {
      case '重要客户':
        setAdvancedFilters({...advancedFilters, levels: ['A']});
        break;
      case '最近联系':
        setSelectedSort('contact_desc');
        break;
      case 'A级客户':
        setAdvancedFilters({...advancedFilters, levels: ['A']});
        break;
      case '深圳地区':
        setAdvancedFilters({...advancedFilters, cities: ['深圳']});
        break;
      case 'IT行业':
        setAdvancedFilters({...advancedFilters, industries: ['IT']});
        break;
    }
    setShowSearchHistory(false);
    applyFiltersAndSort();
  };

  const loadInitialData = async () => {
    setLoading(true);
    setError(null);
    try {
      await new Promise((resolve) => setTimeout(resolve, 800));
      setAllCustomers(MOCK_CUSTOMERS);
      setCustomers(MOCK_CUSTOMERS.slice(0, PAGE_SIZE));
      setCurrentPage(1);
      setHasMore(MOCK_CUSTOMERS.length > PAGE_SIZE);
    } catch (e) {
      console.error('加载数据失败:', e);
      setError('加载客户列表失败');
    } finally {
      setLoading(false);
    }
  };

  const onRefresh = async () => {
    setRefreshing(true);
    await loadInitialData();
    setRefreshing(false);
  };

  const getFilteredData = useCallback(() => {
    let filtered = [...allCustomers];

    if (searchText.trim()) {
      const keyword = searchText.trim().toLowerCase();
      filtered = filtered.filter(
        (c) =>
          c.company_name.toLowerCase().includes(keyword) ||
          (c.contact_person && c.contact_person.toLowerCase().includes(keyword)) ||
          (c.phone && c.phone.includes(keyword)) ||
          (c.address && c.address.toLowerCase().includes(keyword)),
      );
    }

    if (selectedQuickFilter === 'mine') {
      filtered = filtered.filter((c) => c.status === 1);
    } else if (selectedQuickFilter === 'public') {
      filtered = filtered.filter((c) => c.status === 0);
    } else if (selectedQuickFilter === 'recent') {
      const sevenDaysAgo = new Date();
      sevenDaysAgo.setDate(sevenDaysAgo.getDate() - 7);
      filtered = filtered.filter((c) => new Date(c.created_at) >= sevenDaysAgo);
    } else if (selectedQuickFilter === 'starred') {
      filtered = filtered.filter((c) => c.starred);
    }

    if (advancedFilters.levels.length > 0) {
      filtered = filtered.filter((c) => advancedFilters.levels.includes(c.level));
    }
    if (advancedFilters.sources.length > 0) {
      filtered = filtered.filter((c) => advancedFilters.sources.includes(c.source));
    }
    if (advancedFilters.industries.length > 0) {
      filtered = filtered.filter((c) => advancedFilters.industries.includes(c.industry));
    }
    if (advancedFilters.cities.length > 0) {
      filtered = filtered.filter((c) => advancedFilters.cities.includes(c.city));
    }

    const currentSort = SORT_OPTIONS.find((s) => s.value === selectedSort);
    if (currentSort) {
      filtered.sort((a, b) => {
        let aVal = a[currentSort.field];
        let bVal = b[currentSort.field];
        if (currentSort.field === 'level') {
          const levelOrder = {A: 0, B: 1, C: 2, D: 3};
          aVal = levelOrder[aVal] ?? 99;
          bVal = levelOrder[bVal] ?? 99;
        }
        if (aVal < bVal) return currentSort.order === 'asc' ? -1 : 1;
        if (aVal > bVal) return currentSort.order === 'asc' ? 1 : -1;
        return 0;
      });
    }

    return filtered;
  }, [allCustomers, searchText, selectedQuickFilter, advancedFilters, selectedSort]);

  const applyFiltersAndSort = useCallback(() => {
    const filtered = getFilteredData();
    setCustomers(filtered.slice(0, currentPage * PAGE_SIZE));
    setHasMore(filtered.length > currentPage * PAGE_SIZE);
  }, [getFilteredData, currentPage]);

  useEffect(() => {
    if (!loading) {
      applyFiltersAndSort();
    }
  }, [applyFiltersAndSort, loading]);

  const toggleFilterPanel = () => {
    if (showFilterPanel) {
      Animated.timing(filterPanelAnim, {
        toValue: SCREEN_HEIGHT,
        duration: 300,
        useNativeDriver: true,
      }).start(() => setShowFilterPanel(false));
    } else {
      setShowFilterPanel(true);
      Animated.timing(filterPanelAnim, {
        toValue: 0,
        duration: 300,
        useNativeDriver: true,
      }).start();
    }
  };

  const toggleLevelFilter = (level) => {
    setAdvancedFilters((prev) => ({
      ...prev,
      levels: prev.levels.includes(level)
        ? prev.levels.filter((l) => l !== level)
        : [...prev.levels, level],
    }));
  };

  const toggleSourceFilter = (source) => {
    setAdvancedFilters((prev) => ({
      ...prev,
      sources: prev.sources.includes(source)
        ? prev.sources.filter((s) => s !== source)
        : [...prev.sources, source],
    }));
  };

  const toggleIndustryFilter = (industry) => {
    setAdvancedFilters((prev) => ({
      ...prev,
      industries: prev.industries.includes(industry)
        ? prev.industries.filter((i) => i !== industry)
        : [...prev.industries, industry],
    }));
  };

  const toggleCityFilter = (city) => {
    setAdvancedFilters((prev) => ({
      ...prev,
      cities: prev.cities.includes(city)
        ? prev.cities.filter((c) => c !== city)
        : [...prev.cities, city],
    }));
  };

  const resetAllFilters = () => {
    setAdvancedFilters({
      levels: [],
      sources: [],
      industries: [],
      cities: [],
      createTimeRange: null,
      lastContactRange: null,
    });
    setSelectedQuickFilter('all');
    setSelectedSort('created_desc');
  };

  const getActiveFilterCount = () => {
    let count = 0;
    count += advancedFilters.levels.length;
    count += advancedFilters.sources.length;
    count += advancedFilters.industries.length;
    count += advancedFilters.cities.length;
    if (advancedFilters.createTimeRange) count++;
    if (advancedFilters.lastContactRange) count++;
    return count;
  };

  const toggleSortModal = () => {
    if (showSortModal) {
      Animated.timing(sortModalAnim, {
        toValue: 0,
        duration: 200,
        useNativeDriver: true,
      }).start(() => setShowSortModal(false));
    } else {
      setShowSortModal(true);
      Animated.spring(sortModalAnim, {
        toValue: 1,
        useNativeDriver: true,
      }).start();
    }
  };

  const handleSortSelect = (sortValue) => {
    setSelectedSort(sortValue);
    toggleSortModal();
  };

  const loadMoreData = async () => {
    if (loadingMore || !hasMore || batchMode) return;

    setLoadingMore(true);
    await new Promise((resolve) => setTimeout(resolve, 500));

    const filtered = getFilteredData();
    const nextPage = currentPage + 1;
    const newEndIndex = nextPage * PAGE_SIZE;

    if (newEndIndex >= filtered.length) {
      setCustomers(filtered);
      setHasMore(false);
    } else {
      setCustomers(filtered.slice(0, newEndIndex));
      setHasMore(true);
    }
    setCurrentPage(nextPage);
    setLoadingMore(false);
  };

  const toggleBatchMode = () => {
    setBatchMode(!batchMode);
    setSelectedIds(new Set());
  };

  const toggleSelectItem = (id) => {
    setSelectedIds((prev) => {
      const newSet = new Set(prev);
      if (newSet.has(id)) {
        newSet.delete(id);
      } else {
        newSet.add(id);
      }
      return newSet;
    });
  };

  const selectAll = () => {
    if (selectedIds.size === customers.length) {
      setSelectedIds(new Set());
    } else {
      setSelectedIds(new Set(customers.map((c) => c.id)));
    }
  };

  const toggleStarred = (customer) => {
    setAllCustomers((prev) =>
      prev.map((c) => (c.id === customer.id ? {...c, starred: !c.starred} : c)),
    );
  };

  const showActionSheet = (customer) => {
    setActionMenuCustomer(customer);
    setShowActionMenu(true);
  };

  const makePhoneCall = (phone) => {
    if (phone) {
      Linking.openURL(`tel:${phone}`);
    }
  };

  const sendSMS = (phone) => {
    if (phone) {
      Linking.openURL(`sms:${phone}`);
    }
  };

  const shareCustomer = async (customer) => {
    try {
      await Share.share({
        message: `${customer.company_name}\n联系人：${customer.contact_person}\n电话：${customer.phone}`,
      });
    } catch (e) {
      console.error('分享失败:', e);
    }
  };

  const deleteCustomer = (customer) => {
    Alert.alert('确认删除', `确定要删除 ${customer.company_name} 吗？`, [
      {text: '取消', style: 'cancel'},
      {
        text: '删除',
        style: 'destructive',
        onPress: () => {
          setAllCustomers((prev) => prev.filter((c) => c.id !== customer.id));
          setSelectedIds((prev) => {
            const newSet = new Set(prev);
            newSet.delete(customer.id);
            return newSet;
          });
        },
      },
    ]);
  };

  const batchDelete = () => {
    Alert.alert('批量删除', `确定要删除选中的 ${selectedIds.size} 个客户吗？此操作不可恢复。`, [
      {text: '取消', style: 'cancel'},
      {
        text: '删除',
        style: 'destructive',
        onPress: () => {
          setAllCustomers((prev) => prev.filter((c) => !selectedIds.has(c.id)));
          setBatchMode(false);
          setSelectedIds(new Set());
        },
      },
    ]);
  };

  const batchExport = () => {
    Alert.alert('批量导出', `已导出 ${selectedIds.size} 个客户数据`);
  };

  const batchTransfer = () => {
    Alert.alert('批量转移', '请选择新的负责人', [{text: '取消'}]);
  };

  const batchAddTags = () => {
    Alert.alert('批量添加标签', '请选择要添加的标签', [{text: '取消'}]);
  };

  const generateAvatarColor = (name) => {
    const colors = ['#FF6B6B', '#4ECDC4', '#45B7D1', '#96CEB4', '#FFEAA7', '#DDA0DD', '#98D8C8', '#F7DC6F', '#BB8FCE', '#85C1E9'];
    let hash = 0;
    for (let i = 0; i < name.length; i++) {
      hash = name.charCodeAt(i) + ((hash << 5) - hash);
    }
    return colors[Math.abs(hash) % colors.length];
  };

  const getRelativeTime = (dateStr) => {
    if (!dateStr) return '从未';
    const date = new Date(dateStr);
    const now = new Date();
    const diffMs = now - date;
    const diffDays = Math.floor(diffMs / (1000 * 60 * 60 * 24));

    if (diffDays === 0) return '今天';
    if (diffDays === 1) return '昨天';
    if (diffDays < 7) return `${diffDays}天前`;
    if (diffDays < 30) return `${Math.floor(diffDays / 7)}周前`;
    if (diffDays < 365) return `${Math.floor(diffDays / 30)}个月前`;
    return `${Math.floor(diffMs / 365)}年前`;
  };

  const renderAvatar = (customer) => {
    const initial = customer.company_name.charAt(0);
    const bgColor = generateAvatarColor(customer.company_name);

    return (
      <View style={[styles.avatar, {backgroundColor: bgColor}]}>
        <Text style={styles.avatarText}>{initial}</Text>
      </View>
    );
  };

  const renderLevelBadge = (level) => {
    const config = LEVEL_CONFIG[level] || LEVEL_CONFIG['D'];
    return (
      <View style={[styles.levelBadge, {backgroundColor: config.bgColor}]}>
        <Text style={[styles.levelBadgeText, {color: config.color}]}>{config.label}</Text>
      </View>
    );
  };

  const renderCustomerCard = ({item}) => {
    const isSelected = selectedIds.has(item.id);

    return (
      <TouchableOpacity
        activeOpacity={0.7}
        onLongPress={() => {
          if (!batchMode) {
            showActionSheet(item);
          }
        }}
        onPress={() => {
          if (batchMode) {
            toggleSelectItem(item.id);
          } else {
            navigation.navigate('CustomerDetail', {customerId: item.id});
          }
        }}
        delayLongPress={500}>
        <View style={[styles.cardContainer, isSelected && styles.cardSelected]}>
          {batchMode && (
            <TouchableOpacity
              style={styles.checkbox}
              onPress={() => toggleSelectItem(item.id)}
              hitSlop={{top: 10, bottom: 10, left: 10, right: 10}}>
              <Icon
                name={isSelected ? 'check-circle' : 'radio-button-unchecked'}
                size={24}
                color={isSelected ? '#007AFF' : '#ccc'}
              />
            </TouchableOpacity>
          )}

          {renderAvatar(item)}

          <View style={styles.cardContent}>
            <View style={styles.cardHeader}>
              <Text style={styles.companyName} numberOfLines={1}>
                {item.company_name}
              </Text>
              <View style={styles.headerRight}>
                {renderLevelBadge(item.level)}
                <TouchableOpacity
                  onPress={() => toggleStarred(item)}
                  hitSlop={{top: 10, bottom: 10, left: 10, right: 10}}
                  style={styles.starButton}>
                  <Icon
                    name={item.starred ? 'favorite' : 'favorite-border'}
                    size={22}
                    color={item.starred ? '#FF4081' : '#ccc'}
                  />
                </TouchableOpacity>
              </View>
            </View>

            <View style={styles.infoRow}>
              <Icon name="person" size={14} color="#666" />
              <Text style={styles.infoText}>{item.contact_person || '-'}</Text>
              <Icon name="phone" size={14} color="#666" style={styles.infoIcon} />
              <Text style={styles.infoText}>{item.phone || '-'}</Text>
            </View>

            <View style={styles.infoRow}>
              <Icon name="business" size={14} color="#666" />
              <Text style={styles.sourceText} numberOfLines={1}>
                {item.source} · {item.industry}
              </Text>
              <Icon name="location-on" size={14} color="#666" style={styles.infoIcon} />
              <Text style={styles.cityText} numberOfLines={1}>
                {item.city}
              </Text>
            </View>

            <View style={styles.footerRow}>
              <View style={[styles.statusBadge, item.status === 1 ? styles.statusPrivate : styles.statusPublic]}>
                <Text style={[styles.statusText, item.status === 1 ? styles.statusTextPrivate : styles.statusTextPublic]}>
                  {item.status === 1 ? '我的客户' : '公海'}
                </Text>
              </View>
              <Text style={styles.lastContactText}>最后联系: {getRelativeTime(item.last_contact)}</Text>
            </View>
          </View>

          {!batchMode && (
            <View style={styles.quickActions}>
              <TouchableOpacity
                style={styles.quickActionButton}
                onPress={() => makePhoneCall(item.phone)}>
                <Icon name="call" size={20} color="#4CAF50" />
              </TouchableOpacity>
              <TouchableOpacity
                style={styles.quickActionButton}
                onPress={() => sendSMS(item.phone)}>
                <Icon name="sms" size={20} color="#2196F3" />
              </TouchableOpacity>
              <TouchableOpacity
                style={styles.quickActionButton}
                onPress={() => navigation.navigate('CustomerDetail', {customerId: item.id})}>
                <Icon name="chevron-right" size={20} color="#999" />
              </TouchableOpacity>
            </View>
          )}
        </View>
      </TouchableOpacity>
    );
  };

  const ListHeaderComponent = () => (
    <>
      <SearchBar
        value={searchText}
        onChangeText={handleSearchChange}
        placeholder="搜索公司名称/联系人/电话/地址"
        onClear={handleSearchClear}
      />

      {showSearchHistory && searchText.length > 0 && (
        <View style={styles.searchHistoryContainer}>
          {searchHistory.length > 0 && (
            <>
              <View style={styles.historyHeader}>
                <Text style={styles.historyTitle}>搜索历史</Text>
                <TouchableOpacity onPress={clearSearchHistory}>
                  <Text style={styles.clearHistoryText}>清空</Text>
                </TouchableOpacity>
              </View>
              <View style={styles.historyList}>
                {searchHistory.map((item, index) => (
                  <TouchableOpacity
                    key={index}
                    style={styles.historyItem}
                    onPress={() => {
                      setSearchText(item);
                      setShowSearchHistory(false);
                      applyFiltersAndSort();
                    }}>
                    <Icon name="history" size={16} color="#999" />
                    <Text style={styles.historyText} numberOfLines={1}>
                      {item}
                    </Text>
                  </TouchableOpacity>
                ))}
              </View>
            </>
          )}

          <View style={styles.hotTagsSection}>
            <Text style={styles.hotTagsTitle}>热门搜索</Text>
            <View style={styles.hotTagsList}>
              {HOT_SEARCH_TAGS.map((tag, index) => (
                <TouchableOpacity
                  key={index}
                  style={styles.hotTag}
                  onPress={() => handleHotTagPress(tag)}>
                  <Text style={styles.hotTagText}>{tag}</Text>
                </TouchableOpacity>
              ))}
            </View>
          </View>
        </View>
      )}

      <View style={styles.toolbarRow}>
        <FilterBar
          filters={QUICK_FILTERS}
          selectedFilter={selectedQuickFilter}
          onFilterChange={(value) => {
            setSelectedQuickFilter(value);
            setCurrentPage(1);
          }}
        />

        <View style={styles.toolbarRight}>
          <TouchableOpacity
            style={styles.iconButton}
            onPress={toggleFilterPanel}
            hitSlop={{top: 10, bottom: 10, left: 10, right: 10}}>
            <Icon name="filter-list" size={24} color="#333" />
            {getActiveFilterCount() > 0 && (
              <View style={styles.badge}>
                <Text style={styles.badgeText}>{getActiveFilterCount()}</Text>
              </View>
            )}
          </TouchableOpacity>

          <TouchableOpacity
            style={styles.iconButton}
            onPress={toggleSortModal}
            hitSlop={{top: 10, bottom: 10, left: 10, right: 10}}>
            <Icon name="swap-vert" size={24} color="#333" />
          </TouchableOpacity>

          <TouchableOpacity
            style={styles.iconButton}
            onPress={toggleBatchMode}
            hitSlop={{top: 10, bottom: 10, left: 10, right: 10}}>
            <Icon
              name={batchMode ? 'close' : 'checklist'}
              size={24}
              color={batchMode ? '#FF4081' : '#333'}
            />
          </TouchableOpacity>
        </View>
      </View>
    </>
  );

  const ListFooterComponent = () => <LoadingMore loading={loadingMore} hasMore={hasMore} />;

  const ListEmptyComponent = () => {
    if (loading) {
      return <LoadingSpinner fullScreen />;
    }

    if (error) {
      return <ErrorState message={error} onRetry={loadInitialData} />;
    }

    const hasActiveFilters =
      searchText.trim() ||
      selectedQuickFilter !== 'all' ||
      getActiveFilterCount() > 0;

    if (hasActiveFilters) {
      return (
        <EmptyList
          icon="search-off"
          title="没有找到匹配的客户"
          description="尝试调整搜索关键词或筛选条件"
          actionLabel="清除筛选"
          onAction={resetAllFilters}
        />
      );
    }

    return (
      <EmptyList
        icon="contacts"
        title="暂无客户数据"
        description="点击右下角按钮创建您的第一个客户"
        actionLabel="创建客户"
        onAction={() => navigation.navigate('CreateCustomer')}
      />
    );
  };

  const renderFilterPanel = () => (
    <Modal visible={showFilterPanel} transparent animationType="none">
      <TouchableOpacity
        style={styles.overlay}
        activeOpacity={1}
        onPress={toggleFilterPanel}>
        <Animated.View
          style={[
            styles.filterPanel,
            {transform: [{translateY: filterPanelAnim}]},
          ]}
          onStartShouldSetResponder={() => true}>
          <View style={styles.panelHeader}>
            <Text style={styles.panelTitle}>高级筛选</Text>
            <View style={styles.panelHeaderRight}>
              {getActiveFilterCount() > 0 && (
                <TouchableOpacity onPress={resetAllFilters} style={styles.resetButton}>
                  <Text style={styles.resetButtonText}>重置</Text>
                </TouchableOpacity>
              )}
              <TouchableOpacity onPress={toggleFilterPanel} style={styles.closeButton}>
                <Icon name="close" size={24} color="#333" />
              </TouchableOpacity>
            </View>
          </View>

          <View style={styles.panelContent}>
            <View style={styles.filterSection}>
              <Text style={styles.filterSectionTitle}>客户等级</Text>
              <View style={styles.chipGroup}>
                {Object.keys(LEVEL_CONFIG).map((level) => (
                  <FilterChip
                    key={level}
                    label={LEVEL_CONFIG[level].label}
                    selected={advancedFilters.levels.includes(level)}
                    onSelect={() => toggleLevelFilter(level)}
                  />
                ))}
              </View>
            </View>

            <View style={styles.filterSection}>
              <Text style={styles.filterSectionTitle}>客户来源</Text>
              <View style={styles.chipGroup}>
                {Object.keys(SOURCE_MAP).map((source) => (
                  <FilterChip
                    key={source}
                    label={source}
                    selected={advancedFilters.sources.includes(source)}
                    onSelect={() => toggleSourceFilter(source)}
                  />
                ))}
              </View>
            </View>

            <View style={styles.filterSection}>
              <Text style={styles.filterSectionTitle}>所属行业</Text>
              <View style={styles.chipGroupWrap}>
                {INDUSTRY_OPTIONS.map((industry) => (
                  <FilterChip
                    key={industry}
                    label={industry}
                    selected={advancedFilters.industries.includes(industry)}
                    onSelect={() => toggleIndustryFilter(industry)}
                  />
                ))}
              </View>
            </View>

            <View style={styles.filterSection}>
              <Text style={styles.filterSectionTitle}>所在城市</Text>
              <View style={styles.chipGroupWrap}>
                {CITY_OPTIONS.map((city) => (
                  <FilterChip
                    key={city}
                    label={city}
                    selected={advancedFilters.cities.includes(city)}
                    onSelect={() => toggleCityFilter(city)}
                  />
                ))}
              </View>
            </View>
          </View>

          <View style={styles.panelFooter}>
            <TouchableOpacity
              style={styles.applyButton}
              onPress={() => {
                setCurrentPage(1);
                toggleFilterPanel();
              }}>
              <Text style={styles.applyButtonText}>
                应用筛选 {getActiveFilterCount() > 0 ? `(${getActiveFilterCount()})` : ''}
              </Text>
            </TouchableOpacity>
          </View>
        </Animated.View>
      </TouchableOpacity>
    </Modal>
  );

  const renderSortModal = () => (
    <Modal visible={showSortModal} transparent animationType="none">
      <TouchableOpacity
        style={styles.sortOverlay}
        activeOpacity={1}
        onPress={toggleSortModal}>
        <Animated.View
          style={[
            styles.sortModal,
            {
              opacity: sortModalAnim,
              transform: [
                {
                  scale: sortModalAnim.interpolate({
                    inputRange: [0, 1],
                    outputRange: [0.9, 1],
                  }),
                },
              ],
            },
          ]}
          onStartShouldSetResponder={() => true}>
          {SORT_OPTIONS.map((option) => (
            <TouchableOpacity
              key={option.value}
              style={[
                styles.sortOption,
                selectedSort === option.value && styles.sortOptionSelected,
              ]}
              onPress={() => handleSortSelect(option.value)}>
              <Text
                style={[
                  styles.sortOptionText,
                  selectedSort === option.value && styles.sortOptionTextSelected,
                ]}>
                {option.label}
              </Text>
              {selectedSort === option.value && (
                <Icon name="check" size={20} color="#007AFF" />
              )}
            </TouchableOpacity>
          ))}
        </Animated.View>
      </TouchableOpacity>
    </Modal>
  );

  const renderActionMenu = () => (
    <Modal visible={showActionMenu} transparent animationType="fade">
      <TouchableOpacity
        style={styles.actionOverlay}
        activeOpacity={1}
        onPress={() => setShowActionMenu(false)}>
        <View style={styles.actionMenu}>
          <View style={styles.actionMenuHeader}>
            <Text style={styles.actionMenuTitle} numberOfLines={1}>
              {actionMenuCustomer?.company_name}
            </Text>
          </View>

          <TouchableOpacity
            style={styles.actionMenuItem}
            onPress={() => {
              makePhoneCall(actionMenuCustomer?.phone);
              setShowActionMenu(false);
            }}>
            <Icon name="call" size={22} color="#4CAF50" />
            <Text style={styles.actionMenuText}>拨打电话</Text>
          </TouchableOpacity>

          <TouchableOpacity
            style={styles.actionMenuItem}
            onPress={() => {
              sendSMS(actionMenuCustomer?.phone);
              setShowActionMenu(false);
            }}>
            <Icon name="sms" size={22} color="#2196F3" />
            <Text style={styles.actionMenuText}>发送短信</Text>
          </TouchableOpacity>

          <TouchableOpacity
            style={styles.actionMenuItem}
            onPress={() => {
              shareCustomer(actionMenuCustomer);
              setShowActionMenu(false);
            }}>
            <Icon name="share" size={22} color="#FF9800" />
            <Text style={styles.actionMenuText}>分享客户</Text>
          </TouchableOpacity>

          <TouchableOpacity
            style={styles.actionMenuItem}
            onPress={() => {
              navigation.navigate('CustomerDetail', {customerId: actionMenuCustomer?.id});
              setShowActionMenu(false);
            }}>
            <Icon name="visibility" size={22} color="#2196F3" />
            <Text style={styles.actionMenuText}>查看详情</Text>
          </TouchableOpacity>

          <View style={styles.actionMenuDivider} />

          <TouchableOpacity
            style={[styles.actionMenuItem, styles.actionMenuDanger]}
            onPress={() => {
              deleteCustomer(actionMenuCustomer);
              setShowActionMenu(false);
            }}>
            <Icon name="delete" size={22} color="#F44336" />
            <Text style={[styles.actionMenuText, styles.actionMenuTextDanger]}>删除客户</Text>
          </TouchableOpacity>
        </View>
      </TouchableOpacity>
    </Modal>
  );

  const renderBatchActionsBar = () => (
    batchMode && (
      <View style={styles.batchBar}>
        <TouchableOpacity style={styles.batchBarLeft} onPress={selectAll}>
          <Icon
            name={
              selectedIds.size === customers.length && customers.length > 0
                ? 'check-box'
                : 'check-box-outline-blank'
            }
            size={24}
            color="#666"
          />
          <Text style={styles.batchBarText}>
            {selectedIds.size > 0 ? `已选${selectedIds.size}项` : '全选'}
          </Text>
        </TouchableOpacity>

        <View style={styles.batchBarRight}>
          <TouchableOpacity
            style={styles.batchActionBtn}
            onPress={batchTransfer}
            disabled={selectedIds.size === 0}>
            <Icon name="person-add" size={20} color="#2196F3" />
            <Text style={styles.batchActionText}>转移</Text>
          </TouchableOpacity>

          <TouchableOpacity
            style={styles.batchActionBtn}
            onPress={batchAddTags}
            disabled={selectedIds.size === 0}>
            <Icon name="label" size={20} color="#FF9800" />
            <Text style={styles.batchActionText}>标签</Text>
          </TouchableOpacity>

          <TouchableOpacity
            style={styles.batchActionBtn}
            onPress={batchExport}
            disabled={selectedIds.size === 0}>
            <Icon name="file-download" size={20} color="#4CAF50" />
            <Text style={styles.batchActionText}>导出</Text>
          </TouchableOpacity>

          <TouchableOpacity
            style={[styles.batchActionBtn, styles.batchDeleteBtn]}
            onPress={batchDelete}
            disabled={selectedIds.size === 0}>
            <Icon name="delete" size={20} color="#F44336" />
            <Text style={[styles.batchActionText, styles.batchDeleteText]}>删除</Text>
          </TouchableOpacity>
        </View>
      </View>
    )
  );

  const renderFAB = () => (
    <TouchableOpacity
      style={styles.fab}
      onPress={() => navigation.navigate('CreateCustomer')}
      activeOpacity={0.8}>
      <Icon name="add" size={28} color="#fff" />
    </TouchableOpacity>
  );

  return (
    <View style={styles.container}>
      <FlatList
        data={customers}
        renderItem={renderCustomerCard}
        keyExtractor={(item) => item.id.toString()}
        ListHeaderComponent={ListHeaderComponent}
        ListFooterComponent={ListFooterComponent}
        ListEmptyComponent={ListEmptyComponent}
        refreshControl={
          <RefreshControl refreshing={refreshing} onRefresh={onRefresh} colors={['#007AFF']} />
        }
        onEndReached={loadMoreData}
        onEndReachedThreshold={0.3}
        removeClippedSubviews={true}
        maxToRenderPerBatch={10}
        updateCellsBatchingPeriod={50}
        windowSize={21}
        initialNumToRender={10}
        contentContainerStyle={[
          styles.listContent,
          customers.length === 0 && styles.listContentEmpty,
        ]}
      />

      {renderBatchActionsBar()}
      {renderFAB()}
      {renderFilterPanel()}
      {renderSortModal()}
      {renderActionMenu()}
    </View>
  );
};

const styles = StyleSheet.create({
  container: {
    flex: 1,
    backgroundColor: '#f5f7fa',
  },
  listContent: {
    padding: 10,
    paddingBottom: 100,
  },
  listContentEmpty: {
    flex: 1,
  },
  cardContainer: {
    flexDirection: 'row',
    alignItems: 'center',
    backgroundColor: '#fff',
    borderRadius: 12,
    marginBottom: 10,
    padding: 12,
    elevation: 2,
    shadowColor: '#000',
    shadowOffset: {width: 0, height: 1},
    shadowOpacity: 0.08,
    shadowRadius: 4,
  },
  cardSelected: {
    borderWidth: 2,
    borderColor: '#007AFF',
    backgroundColor: '#E3F2FD',
  },
  checkbox: {
    marginRight: 8,
    padding: 4,
  },
  avatar: {
    width: 48,
    height: 48,
    borderRadius: 24,
    justifyContent: 'center',
    alignItems: 'center',
    marginRight: 12,
  },
  avatarText: {
    fontSize: 20,
    fontWeight: 'bold',
    color: '#fff',
  },
  cardContent: {
    flex: 1,
  },
  cardHeader: {
    flexDirection: 'row',
    alignItems: 'center',
    justifyContent: 'space-between',
    marginBottom: 6,
  },
  companyName: {
    fontSize: 16,
    fontWeight: 'bold',
    color: '#333',
    flex: 1,
    marginRight: 8,
  },
  headerRight: {
    flexDirection: 'row',
    alignItems: 'center',
  },
  starButton: {
    marginLeft: 8,
    padding: 4,
  },
  levelBadge: {
    paddingHorizontal: 8,
    paddingVertical: 2,
    borderRadius: 10,
  },
  levelBadgeText: {
    fontSize: 11,
    fontWeight: '600',
  },
  infoRow: {
    flexDirection: 'row',
    alignItems: 'center',
    marginBottom: 4,
  },
  infoText: {
    fontSize: 13,
    color: '#666',
    marginRight: 12,
    flex: 1,
  },
  infoIcon: {
    marginLeft: 4,
  },
  sourceText: {
    fontSize: 12,
    color: '#999',
    marginRight: 8,
    flex: 1,
  },
  cityText: {
    fontSize: 12,
    color: '#999',
    flex: 1,
  },
  footerRow: {
    flexDirection: 'row',
    alignItems: 'center',
    justifyContent: 'space-between',
    marginTop: 6,
  },
  statusBadge: {
    paddingHorizontal: 8,
    paddingVertical: 2,
    borderRadius: 10,
  },
  statusPrivate: {
    backgroundColor: '#E8F5E9',
  },
  statusPublic: {
    backgroundColor: '#FFF3E0',
  },
  statusText: {
    fontSize: 11,
    fontWeight: '500',
  },
  statusTextPrivate: {
    color: '#4CAF50',
  },
  statusTextPublic: {
    color: '#FF9800',
  },
  lastContactText: {
    fontSize: 11,
    color: '#999',
  },
  quickActions: {
    flexDirection: 'row',
    alignItems: 'center',
    marginLeft: 8,
  },
  quickActionButton: {
    width: 36,
    height: 36,
    borderRadius: 18,
    backgroundColor: '#f5f5f5',
    justifyContent: 'center',
    alignItems: 'center',
    marginLeft: 6,
  },
  searchHistoryContainer: {
    backgroundColor: '#fff',
    marginHorizontal: 10,
    marginBottom: 10,
    borderRadius: 10,
    padding: 12,
  },
  historyHeader: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'center',
    marginBottom: 10,
  },
  historyTitle: {
    fontSize: 14,
    fontWeight: '600',
    color: '#333',
  },
  clearHistoryText: {
    fontSize: 13,
    color: '#007AFF',
  },
  historyList: {
    marginBottom: 12,
  },
  historyItem: {
    flexDirection: 'row',
    alignItems: 'center',
    paddingVertical: 8,
    borderBottomWidth: StyleSheet.hairlineWidth,
    borderBottomColor: '#eee',
  },
  historyText: {
    fontSize: 13,
    color: '#666',
    marginLeft: 8,
    flex: 1,
  },
  hotTagsSection: {
    borderTopWidth: StyleSheet.hairlineWidth,
    borderTopColor: '#eee',
    paddingTop: 10,
  },
  hotTagsTitle: {
    fontSize: 14,
    fontWeight: '600',
    color: '#333',
    marginBottom: 10,
  },
  hotTagsList: {
    flexDirection: 'row',
    flexWrap: 'wrap',
  },
  hotTag: {
    backgroundColor: '#E3F2FD',
    paddingHorizontal: 12,
    paddingVertical: 6,
    borderRadius: 15,
    marginRight: 8,
    marginBottom: 6,
  },
  hotTagText: {
    fontSize: 12,
    color: '#1976D2',
  },
  toolbarRow: {
    flexDirection: 'row',
    alignItems: 'center',
    justifyContent: 'space-between',
    backgroundColor: '#fff',
    paddingHorizontal: 10,
    paddingBottom: 10,
  },
  toolbarRight: {
    flexDirection: 'row',
    alignItems: 'center',
  },
  iconButton: {
    width: 40,
    height: 40,
    justifyContent: 'center',
    alignItems: 'center',
    position: 'relative',
  },
  badge: {
    position: 'absolute',
    top: 4,
    right: 4,
    backgroundColor: '#F44336',
    borderRadius: 10,
    minWidth: 18,
    height: 18,
    justifyContent: 'center',
    alignItems: 'center',
    paddingHorizontal: 4,
  },
  badgeText: {
    fontSize: 10,
    color: '#fff',
    fontWeight: 'bold',
  },
  overlay: {
    flex: 1,
    backgroundColor: 'rgba(0, 0, 0, 0.5)',
    justifyContent: 'flex-end',
  },
  filterPanel: {
    backgroundColor: '#fff',
    borderTopLeftRadius: 20,
    borderTopRightRadius: 20,
    maxHeight: '80%',
  },
  panelHeader: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'center',
    padding: 16,
    borderBottomWidth: 1,
    borderBottomColor: '#eee',
  },
  panelTitle: {
    fontSize: 18,
    fontWeight: 'bold',
    color: '#333',
  },
  panelHeaderRight: {
    flexDirection: 'row',
    alignItems: 'center',
  },
  resetButton: {
    marginRight: 16,
  },
  resetButtonText: {
    fontSize: 14,
    color: '#F44336',
  },
  closeButton: {
    padding: 4,
  },
  panelContent: {
    padding: 16,
    maxHeight: '70%',
  },
  filterSection: {
    marginBottom: 20,
  },
  filterSectionTitle: {
    fontSize: 14,
    fontWeight: '600',
    color: '#333',
    marginBottom: 10,
  },
  chipGroup: {
    flexDirection: 'row',
    flexWrap: 'wrap',
  },
  chipGroupWrap: {
    flexDirection: 'row',
    flexWrap: 'wrap',
  },
  panelFooter: {
    padding: 16,
    borderTopWidth: 1,
    borderTopColor: '#eee',
  },
  applyButton: {
    backgroundColor: '#007AFF',
    borderRadius: 10,
    paddingVertical: 14,
    alignItems: 'center',
  },
  applyButtonText: {
    color: '#fff',
    fontSize: 16,
    fontWeight: '600',
  },
  sortOverlay: {
    flex: 1,
    backgroundColor: 'rgba(0, 0, 0, 0.5)',
    justifyContent: 'center',
    alignItems: 'center',
  },
  sortModal: {
    backgroundColor: '#fff',
    borderRadius: 16,
    width: '80%',
    padding: 8,
  },
  sortOption: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'center',
    paddingVertical: 14,
    paddingHorizontal: 16,
    borderBottomWidth: StyleSheet.hairlineWidth,
    borderBottomColor: '#eee',
  },
  sortOptionSelected: {
    backgroundColor: '#E3F2FD',
  },
  sortOptionText: {
    fontSize: 15,
    color: '#333',
  },
  sortOptionTextSelected: {
    color: '#007AFF',
    fontWeight: '600',
  },
  actionOverlay: {
    flex: 1,
    backgroundColor: 'rgba(0, 0, 0, 0.5)',
    justifyContent: 'flex-end',
  },
  actionMenu: {
    backgroundColor: '#fff',
    borderTopLeftRadius: 20,
    borderTopRightRadius: 20,
    paddingBottom: 30,
  },
  actionMenuHeader: {
    padding: 16,
    borderBottomWidth: 1,
    borderBottomColor: '#eee',
  },
  actionMenuTitle: {
    fontSize: 16,
    fontWeight: '600',
    color: '#333',
    textAlign: 'center',
  },
  actionMenuItem: {
    flexDirection: 'row',
    alignItems: 'center',
    paddingVertical: 16,
    paddingHorizontal: 20,
    borderBottomWidth: StyleSheet.hairlineWidth,
    borderBottomColor: '#f0f0f0',
  },
  actionMenuDanger: {
    backgroundColor: '#FFEBEE',
  },
  actionMenuText: {
    fontSize: 15,
    color: '#333',
    marginLeft: 16,
  },
  actionMenuTextDanger: {
    color: '#F44336',
  },
  actionMenuDivider: {
    height: 8,
    backgroundColor: '#f5f5f5',
  },
  batchBar: {
    position: 'absolute',
    bottom: 0,
    left: 0,
    right: 0,
    backgroundColor: '#fff',
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'center',
    paddingVertical: 12,
    paddingHorizontal: 16,
    borderTopWidth: 1,
    borderTopColor: '#eee',
    elevation: 8,
    shadowColor: '#000',
    shadowOffset: {width: 0, height: -2},
    shadowOpacity: 0.1,
    shadowRadius: 4,
  },
  batchBarLeft: {
    flexDirection: 'row',
    alignItems: 'center',
  },
  batchBarText: {
    fontSize: 14,
    color: '#666',
    marginLeft: 8,
  },
  batchBarRight: {
    flexDirection: 'row',
    alignItems: 'center',
  },
  batchActionBtn: {
    flexDirection: 'row',
    alignItems: 'center',
    marginLeft: 16,
    paddingVertical: 6,
    paddingHorizontal: 10,
  },
  batchActionText: {
    fontSize: 13,
    color: '#666',
    marginLeft: 4,
  },
  batchDeleteBtn: {
    marginLeft: 16,
  },
  batchDeleteText: {
    color: '#F44336',
  },
  fab: {
    position: 'absolute',
    right: 20,
    bottom: 80,
    width: 56,
    height: 56,
    borderRadius: 28,
    backgroundColor: '#007AFF',
    justifyContent: 'center',
    alignItems: 'center',
    elevation: 8,
    shadowColor: '#000',
    shadowOffset: {width: 0, height: 4},
    shadowOpacity: 0.3,
    shadowRadius: 6,
  },
});

export default CustomerListScreen;
