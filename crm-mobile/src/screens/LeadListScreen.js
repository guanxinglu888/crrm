import React, {useState, useEffect} from 'react';
import {View, Text, StyleSheet, FlatList, TouchableOpacity, RefreshControl} from 'react-native';
import axios from 'axios';
import AsyncStorage from '@react-native-async-storage/async-storage';
import API_URL from '../config/api';

const LeadListScreen = () => {
  const [leads, setLeads] = useState([]);
  const [refreshing, setRefreshing] = useState(false);

  const fetchLeads = async () => {
    try {
      const token = await AsyncStorage.getItem('token');
      const response = await axios.get(`${API_URL}/api/lead/list`, {
        headers: {Authorization: `Bearer ${token}`},
        params: {page: 1, size: 50}
      });
      if (response.data.success) {
        setLeads(response.data.data?.items || []);
      } else if (response.data.code === 200) {
        setLeads(response.data.data?.items || []);
      }
    } catch (error) {
      console.error('获取线索列表失败', error);
    }
  };

  useEffect(() => {
    fetchLeads();
  }, []);

  const onRefresh = () => {
    setRefreshing(true);
    fetchLeads().then(() => setRefreshing(false));
  };

  const statusMap = {
    0: '新建',
    1: '已联系',
    2: '已转化',
    3: '无效'
  };

  const statusColorMap = {
    0: '#409eff',
    1: '#e6a23c',
    2: '#67c23a',
    3: '#999'
  };

  const renderItem = ({item}) => (
    <TouchableOpacity style={styles.item}>
      <View style={styles.itemHeader}>
        <Text style={styles.company}>{item.company_name}</Text>
        <View style={[styles.statusTag, {backgroundColor: statusColorMap[item.status] || '#999'}]}>
          <Text style={styles.statusText}>{statusMap[item.status]}</Text>
        </View>
      </View>
      <View style={styles.infoRow}>
        <Text style={styles.infoText}>联系人: {item.contact_person || '-'}</Text>
        <Text style={styles.infoText}>电话: {item.phone || '-'}</Text>
      </View>
      <View style={styles.infoRow}>
        <Text style={styles.infoText}>来源: {item.source || '-'}</Text>
        <Text style={styles.infoText}>等级: {item.level || '-'}</Text>
      </View>
    </TouchableOpacity>
  );

  return (
    <View style={styles.container}>
      <FlatList
        data={leads}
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
  company: {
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
  infoRow: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    marginBottom: 5,
  },
  infoText: {
    fontSize: 13,
    color: '#666',
  },
});

export default LeadListScreen;
