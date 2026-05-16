import React, {useState, useEffect} from 'react';
import {View, Text, StyleSheet, FlatList, TouchableOpacity, RefreshControl} from 'react-native';
import axios from 'axios';
import AsyncStorage from '@react-native-async-storage/async-storage';
import API_URL from '../config/api';

const OpportunityListScreen = ({navigation}) => {
  const [opportunities, setOpportunities] = useState([]);
  const [refreshing, setRefreshing] = useState(false);

  const fetchOpportunities = async () => {
    try {
      const token = await AsyncStorage.getItem('token');
      const response = await axios.get(`${API_URL}/api/opportunity/list`, {
        headers: {Authorization: `Bearer ${token}`},
        params: {page: 1, size: 50}
      });
      if (response.data.success) {
        setOpportunities(response.data.data?.items || []);
      } else if (response.data.code === 200) {
        setOpportunities(response.data.data?.items || []);
      }
    } catch (error) {
      console.error('获取商机列表失败', error);
    }
  };

  useEffect(() => {
    fetchOpportunities();
  }, []);

  const onRefresh = () => {
    setRefreshing(true);
    fetchOpportunities().then(() => setRefreshing(false));
  };

  const stageMap = {
    0: '需求确认',
    1: '方案报价',
    2: '谈判审核',
    3: '赢单',
    4: '输单'
  };

  const renderItem = ({item}) => (
    <TouchableOpacity style={styles.item}>
      <View style={styles.itemHeader}>
        <Text style={styles.name}>{item.name}</Text>
        <Text style={styles.amount}>¥{item.amount || 0}</Text>
      </View>
      <View style={styles.itemFooter}>
        <Text style={styles.stage}>{stageMap[item.stage] || '未知'}</Text>
        <Text style={styles.probability}>成功率: {item.probability || 0}%</Text>
        <Text style={styles.date}>预计成交: {item.expected_close_date || '-'}</Text>
      </View>
    </TouchableOpacity>
  );

  return (
    <View style={styles.container}>
      <FlatList
        data={opportunities}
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
  },
  stage: {
    fontSize: 12,
    color: '#409eff',
    backgroundColor: '#ecf5ff',
    padding: 4,
    borderRadius: 4,
  },
  probability: {
    fontSize: 12,
    color: '#67c23a',
  },
  date: {
    fontSize: 12,
    color: '#999',
  },
});

export default OpportunityListScreen;
