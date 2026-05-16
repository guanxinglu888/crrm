import React, {useState, useEffect} from 'react';
import {View, Text, StyleSheet, FlatList, TouchableOpacity, RefreshControl} from 'react-native';
import axios from 'axios';
import AsyncStorage from '@react-native-async-storage/async-storage';
import API_URL from '../config/api';

const ContractListScreen = ({navigation}) => {
  const [contracts, setContracts] = useState([]);
  const [refreshing, setRefreshing] = useState(false);

  const fetchContracts = async () => {
    try {
      const token = await AsyncStorage.getItem('token');
      const response = await axios.get(`${API_URL}/api/contract/list`, {
        headers: {Authorization: `Bearer ${token}`},
        params: {page: 1, size: 50}
      });
      if (response.data.success) {
        setContracts(response.data.data?.items || []);
      } else if (response.data.code === 200) {
        setContracts(response.data.data?.items || []);
      }
    } catch (error) {
      console.error('获取合同列表失败', error);
    }
  };

  useEffect(() => {
    fetchContracts();
  }, []);

  const onRefresh = () => {
    setRefreshing(true);
    fetchContracts().then(() => setRefreshing(false));
  };

  const statusMap = {
    0: '草稿',
    1: '执行中',
    2: '已完成',
    3: '已终止'
  };

  const renderItem = ({item}) => (
    <TouchableOpacity style={styles.item}>
      <View style={styles.itemHeader}>
        <Text style={styles.name}>{item.contract_name}</Text>
        <Text style={styles.amount}>¥{item.total_amount || 0}</Text>
      </View>
      <View style={styles.itemFooter}>
        <Text style={styles.info}>合同号: {item.contract_no}</Text>
        <Text style={[styles.status, {color: item.status === 1 ? '#67c23a' : '#999'}]}>
          {statusMap[item.status]}
        </Text>
      </View>
      <View style={styles.itemFooter}>
        <Text style={styles.date}>开始: {item.start_date || '-'}</Text>
        <Text style={styles.date}>结束: {item.end_date || '-'}</Text>
      </View>
    </TouchableOpacity>
  );

  return (
    <View style={styles.container}>
      <FlatList
        data={contracts}
        renderItem={renderItem}
        keyExtractor={item => item.id.toString()}
        refreshControl={
          <RefreshControl refreshing={refreshing} onRefresh={onRefresh} />
        }
        contentContainerStyle={styles.listContainer}
      />
    </View>
  );
};

const styles = StyleSheet.create({
  container: {
    flex: 1,
    backgroundColor: '#f0f2f5',
  },
  listContainer: {
    padding: 10,
  },
  item: {
    backgroundColor: '#fff',
    borderRadius: 10,
    padding: 15,
    marginBottom: 10,
  },
  itemHeader: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'center',
    marginBottom: 10,
  },
  name: {
    fontSize: 16,
    fontWeight: 'bold',
    color: '#333',
    flex: 1,
  },
  amount: {
    fontSize: 16,
    fontWeight: 'bold',
    color: '#f56c6c',
  },
  itemFooter: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'center',
    marginTop: 5,
  },
  info: {
    fontSize: 12,
    color: '#666',
  },
  status: {
    fontSize: 12,
    fontWeight: 'bold',
  },
  date: {
    fontSize: 12,
    color: '#999',
  },
});

export default ContractListScreen;
