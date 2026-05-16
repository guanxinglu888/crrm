import React, {useState, useEffect, useCallback} from 'react';
import {View, Text, StyleSheet, FlatList, TouchableOpacity, RefreshControl, TextInput, Alert} from 'react-native';
import Icon from 'react-native-vector-icons/MaterialIcons';
import axios from 'axios';
import AsyncStorage from '@react-native-async-storage/async-storage';
import API_URL from '../config/api';

const QuotationListScreen = ({navigation}) => {
  const [quotations, setQuotations] = useState([]);
  const [refreshing, setRefreshing] = useState(false);
  const [loadingMore, setLoadingMore] = useState(false);
  const [searchText, setSearchText] = useState('');
  const [activeTab, setActiveTab] = useState(0);
  const [page, setPage] = useState(1);
  const [hasMore, setHasMore] = useState(true);

  const tabs = ['全部', '草稿', '已发送', '已接受', '已拒绝'];

  const fetchQuotations = useCallback(async (isRefresh = false, isLoadMore = false) => {
    try {
      if (isLoadMore && !hasMore) return;
      if (isLoadMore) setLoadingMore(true);

      const token = await AsyncStorage.getItem('token');
      const currentPage = isLoadMore ? page : 1;
      const statusFilter = activeTab === 0 ? '' : activeTab - 1;

      const response = await axios.get(`${API_URL}/api/quotation/list`, {
        headers: {Authorization: `Bearer ${token}`},
        params: {
          page: currentPage,
          size: 20,
          keyword: searchText,
          status: statusFilter
        }
      });

      let data = [];
      if (response.data.success || response.data.code === 200) {
        data = response.data.data?.items || [];
        setHasMore(data.length >= 20);
      }

      if (isLoadMore) {
        setQuotations(prev => [...prev, ...data]);
        setPage(currentPage + 1);
      } else {
        setQuotations(data);
        setPage(2);
      }
    } catch (error) {
      console.error('获取报价列表失败', error);
      Alert.alert('错误', '获取报价列表失败，请稍后重试');
    } finally {
      if (isRefresh) setRefreshing(false);
      if (isLoadMore) setLoadingMore(false);
    }
  }, [activeTab, searchText, hasMore, page]);

  useEffect(() => {
    fetchQuotations();
  }, [activeTab]);

  const onRefresh = () => {
    setRefreshing(true);
    fetchQuotations(true, false);
  };

  const onLoadMore = () => {
    if (!loadingMore && hasMore) {
      fetchQuotations(false, true);
    }
  };

  const handleSearch = () => {
    fetchQuotations();
  };

  const statusMap = {
    0: '草稿',
    1: '已发送',
    2: '已接受',
    3: '已拒绝'
  };

  const statusColorMap = {
    0: '#909399',
    1: '#409eff',
    2: '#67c23a',
    3: '#f56c6c'
  };

  const showDetail = (item) => {
    Alert.alert(
      '报价详情',
      `单号: ${item.quotation_no}\n客户: ${item.customer_name}\n金额: ¥${item.total_amount || 0}\n状态: ${statusMap[item.status]}\n创建时间: ${item.created_at || '-'}\n有效期至: ${item.valid_until || '-'}`,
      [{text: '确定'}]
    );
  };

  const renderFooter = () => {
    if (!loadingMore) return null;
    return (
      <View style={styles.loadingFooter}>
        <Text style={styles.loadingText}>加载中...</Text>
      </View>
    );
  };

  const renderEmpty = () => {
    return (
      <View style={styles.emptyContainer}>
        <Icon name="description" size={80} color="#ccc" />
        <Text style={styles.emptyText}>暂无报价数据</Text>
      </View>
    );
  };

  const renderItem = ({item}) => (
    <TouchableOpacity style={styles.item} onPress={() => showDetail(item)}>
      <View style={styles.itemHeader}>
        <View style={styles.headerLeft}>
          <Text style={styles.quotationNo}>{item.quotation_no}</Text>
          <Text style={styles.customerName}>{item.customer_name}</Text>
        </View>
        <View style={[styles.statusTag, {backgroundColor: statusColorMap[item.status] || '#999'}]}>
          <Text style={styles.statusText}>{statusMap[item.status]}</Text>
        </View>
      </View>
      <View style={styles.itemBody}>
        <Text style={styles.amount}>¥{item.total_amount || 0}</Text>
        <Text style={styles.date}>创建: {item.created_at?.substring(0, 10) || '-'}</Text>
      </View>
      <View style={styles.itemFooter}>
        <Text style={styles.infoText}>联系人: {item.contact_person || '-'}</Text>
        <Text style={styles.infoText}>有效期: {item.valid_until?.substring(0, 10) || '-'}</Text>
      </View>
    </TouchableOpacity>
  );

  return (
    <View style={styles.container}>
      <View style={styles.searchBar}>
        <TextInput
          style={styles.searchInput}
          placeholder="搜索报价单号/客户名称"
          placeholderTextColor="#999"
          value={searchText}
          onChangeText={setSearchText}
          onSubmitEditing={handleSearch}
        />
        <TouchableOpacity style={styles.searchButton} onPress={handleSearch}>
          <Icon name="search" size={20} color="#fff" />
        </TouchableOpacity>
      </View>

      <View style={styles.tabContainer}>
        {tabs.map((tab, index) => (
          <TouchableOpacity
            key={index}
            style={[styles.tab, activeTab === index && styles.activeTab]}
            onPress={() => setActiveTab(index)}>
            <Text style={[styles.tabText, activeTab === index && styles.activeTabText]}>
              {tab}
            </Text>
          </TouchableOpacity>
        ))}
      </View>

      <FlatList
        data={quotations}
        renderItem={renderItem}
        keyExtractor={(item, index) => `${item.id}-${index}`}
        refreshControl={
          <RefreshControl refreshing={refreshing} onRefresh={onRefresh} colors={['#409eff']} />
        }
        ListFooterComponent={renderFooter}
        ListEmptyComponent={renderEmpty}
        onEndReached={onLoadMore}
        onEndReachedThreshold={0.1}
        contentContainerStyle={quotations.length === 0 ? styles.emptyListContent : styles.listContent}
      />

      <TouchableOpacity style={styles.fabButton} onPress={() => Alert.alert('提示', '新建报价功能开发中')}>
        <Icon name="add" size={24} color="#fff" />
      </TouchableOpacity>
    </View>
  );
};

const styles = StyleSheet.create({
  container: {
    flex: 1,
    backgroundColor: '#f0f2f5',
  },
  searchBar: {
    flexDirection: 'row',
    backgroundColor: '#fff',
    margin: 10,
    marginBottom: 5,
    borderRadius: 8,
    paddingHorizontal: 12,
    alignItems: 'center',
    elevation: 2,
  },
  searchInput: {
    flex: 1,
    height: 40,
    fontSize: 14,
    color: '#333',
  },
  searchButton: {
    width: 32,
    height: 32,
    backgroundColor: '#409eff',
    borderRadius: 16,
    justifyContent: 'center',
    alignItems: 'center',
  },
  tabContainer: {
    flexDirection: 'row',
    backgroundColor: '#fff',
    marginHorizontal: 10,
    marginBottom: 10,
    borderRadius: 8,
    padding: 4,
    elevation: 2,
  },
  tab: {
    flex: 1,
    paddingVertical: 8,
    alignItems: 'center',
    borderRadius: 6,
  },
  activeTab: {
    backgroundColor: '#409eff',
  },
  tabText: {
    fontSize: 13,
    color: '#666',
  },
  activeTabText: {
    color: '#fff',
    fontWeight: 'bold',
  },
  listContent: {
    padding: 10,
    paddingBottom: 80,
  },
  emptyListContent: {
    flex: 1,
  },
  item: {
    backgroundColor: '#fff',
    marginBottom: 10,
    borderRadius: 8,
    padding: 15,
    elevation: 2,
  },
  itemHeader: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'flex-start',
    marginBottom: 10,
  },
  headerLeft: {
    flex: 1,
  },
  quotationNo: {
    fontSize: 15,
    fontWeight: 'bold',
    color: '#333',
    marginBottom: 4,
  },
  customerName: {
    fontSize: 13,
    color: '#666',
  },
  statusTag: {
    paddingHorizontal: 10,
    paddingVertical: 4,
    borderRadius: 12,
  },
  statusText: {
    fontSize: 11,
    color: '#fff',
    fontWeight: '500',
  },
  itemBody: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'center',
    marginBottom: 8,
    paddingBottom: 8,
    borderBottomWidth: 1,
    borderBottomColor: '#f0f0f0',
  },
  amount: {
    fontSize: 18,
    fontWeight: 'bold',
    color: '#f56c6c',
  },
  date: {
    fontSize: 12,
    color: '#999',
  },
  itemFooter: {
    flexDirection: 'row',
    justifyContent: 'space-between',
  },
  infoText: {
    fontSize: 12,
    color: '#666',
  },
  loadingFooter: {
    paddingVertical: 20,
    alignItems: 'center',
  },
  loadingText: {
    fontSize: 14,
    color: '#999',
  },
  emptyContainer: {
    flex: 1,
    justifyContent: 'center',
    alignItems: 'center',
    paddingTop: 100,
  },
  emptyText: {
    marginTop: 20,
    fontSize: 16,
    color: '#999',
  },
  fabButton: {
    position: 'absolute',
    right: 20,
    bottom: 30,
    width: 56,
    height: 56,
    borderRadius: 28,
    backgroundColor: '#409eff',
    justifyContent: 'center',
    alignItems: 'center',
    elevation: 5,
    shadowColor: '#000',
    shadowOffset: {width: 0, height: 2},
    shadowOpacity: 0.25,
    shadowRadius: 3.84,
  },
});

export default QuotationListScreen;
