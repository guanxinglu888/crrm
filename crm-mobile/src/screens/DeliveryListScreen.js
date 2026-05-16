import React, {useState, useEffect} from 'react';
import {View, Text, StyleSheet, FlatList, TouchableOpacity, RefreshControl} from 'react-native';
import axios from 'axios';
import AsyncStorage from '@react-native-async-storage/async-storage';
import API_URL from '../config/api';

const DeliveryListScreen = () => {
  const [deliveries, setDeliveries] = useState([]);
  const [refreshing, setRefreshing] = useState(false);

  const fetchDeliveries = async () => {
    try {
      const token = await AsyncStorage.getItem('token');
      const response = await axios.get(`${API_URL}/api/delivery/list`, {
        headers: {Authorization: `Bearer ${token}`},
        params: {page: 1, size: 50}
      });
      if (response.data.success) {
        setDeliveries(response.data.data?.items || []);
      } else if (response.data.code === 200) {
        setDeliveries(response.data.data?.items || []);
      }
    } catch (error) {
      console.error('获取交付列表失败', error);
    }
  };

  useEffect(() => {
    fetchDeliveries();
  }, []);

  const onRefresh = () => {
    setRefreshing(true);
    fetchDeliveries().then(() => setRefreshing(false));
  };

  const statusMap = {
    0: '待交付',
    1: '交付中',
    2: '已交付',
    3: '已验收'
  };

  const statusColorMap = {
    0: '#f56c6c',
    1: '#e6a23c',
    2: '#409eff',
    3: '#67c23a'
  };

  const renderItem = ({item}) => (
    <TouchableOpacity style={styles.item}>
      <View style={styles.itemHeader}>
        <Text style={styles.deliveryNo}>{item.delivery_no}</Text>
        <View style={[styles.statusTag, {backgroundColor: statusColorMap[item.status] || '#999'}]}>
          <Text style={styles.statusText}>{statusMap[item.status]}</Text>
        </View>
      </View>
      <Text style={styles.infoText}>交付类型: {item.delivery_type || '-'}</Text>
      <Text style={styles.infoText}>交付日期: {item.delivery_date || '-'}</Text>
      <Text style={styles.infoText}>验收状态: {item.accept_status === 1 ? '已通过' : item.accept_status === 2 ? '未通过' : '未验收'}</Text>
    </TouchableOpacity>
  );

  return (
    <View style={styles.container}>
      <FlatList
        data={deliveries}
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
  deliveryNo: {
    fontSize: 16,
    fontWeight: 'bold',
    color: '#333',
    flex: 1,
  },
  statusTag: {
    paddingHorizontal: 10,
    paddingVertical: 4,
    borderRadius: 4,
  },
  statusText: {
    color: '#fff',
    fontSize: 12,
  },
  infoText: {
    fontSize: 13,
    color: '#666',
    marginBottom: 4,
  },
});

export default DeliveryListScreen;
