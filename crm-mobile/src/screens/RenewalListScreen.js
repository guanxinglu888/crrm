import React, {useState, useEffect} from 'react';
import {View, Text, StyleSheet, FlatList, TouchableOpacity, RefreshControl} from 'react-native';
import axios from 'axios';
import AsyncStorage from '@react-native-async-storage/async-storage';
import API_URL from '../config/api';

const RenewalListScreen = () => {
  const [renewals, setRenewals] = useState([]);
  const [refreshing, setRefreshing] = useState(false);

  const fetchRenewals = async () => {
    try {
      const token = await AsyncStorage.getItem('token');
      const response = await axios.get(`${API_URL}/api/renewal`, {
        headers: {Authorization: `Bearer ${token}`},
        params: {page: 1, size: 50}
      });
      if (response.data.code === 200) {
        setRenewals(response.data.data.items || []);
      }
    } catch (error) {
      console.error('获取续费列表失败', error);
    }
  };

  useEffect(() => {
    fetchRenewals();
  }, []);

  const onRefresh = () => {
    setRefreshing(true);
    fetchRenewals().then(() => setRefreshing(false));
  };

  const statusMap = {
    0: '待续费',
    1: '续费中',
    2: '已完成',
    3: '已流失'
  };

  const statusColorMap = {
    0: '#f56c6c',
    1: '#e6a23c',
    2: '#67c23a',
    3: '#999'
  };

  const renderItem = ({item}) => (
    <TouchableOpacity style={styles.item}>
      <View style={styles.itemHeader}>
        <Text style={styles.title}>续费合同</Text>
        <View style={[styles.statusTag, {backgroundColor: statusColorMap[item.status] || '#999'}]}>
          <Text style={styles.statusText}>{statusMap[item.status]}</Text>
        </View>
      </View>
      <Text style={styles.infoText}>续费金额: ¥{item.renewal_amount || 0}</Text>
      <Text style={styles.infoText}>开始日期: {item.renewal_start_date || '-'}</Text>
      <Text style={styles.infoText}>结束日期: {item.renewal_end_date || '-'}</Text>
      {item.reminder_date && (
        <Text style={[styles.infoText, styles.reminder]}>
          提醒日期: {item.reminder_date}
        </Text>
      )}
    </TouchableOpacity>
  );

  return (
    <View style={styles.container}>
      <FlatList
        data={renewals}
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
  title: {
    fontSize: 16,
    fontWeight: 'bold',
    color: '#333',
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
  reminder: {
    color: '#f56c6c',
    fontWeight: 'bold',
  },
});

export default RenewalListScreen;
