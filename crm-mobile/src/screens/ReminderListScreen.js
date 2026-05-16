import React, {useState, useEffect} from 'react';
import {View, Text, StyleSheet, FlatList, RefreshControl, TouchableOpacity} from 'react-native';
import axios from 'axios';
import AsyncStorage from '@react-native-async-storage/async-storage';
import Icon from 'react-native-vector-icons/MaterialIcons';
import API_URL from '../config/api';

const ReminderListScreen = () => {
  const [reminders, setReminders] = useState([]);
  const [refreshing, setRefreshing] = useState(false);

  const fetchReminders = async () => {
    try {
      const token = await AsyncStorage.getItem('token');
      const response = await axios.get(`${API_URL}/api/reminder`, {
        headers: {Authorization: `Bearer ${token}`},
        params: {page: 1, size: 50}
      });
      if (response.data.code === 200) {
        setReminders(response.data.data.items || []);
      }
    } catch (error) {
      console.error('获取日程提醒失败', error);
    }
  };

  useEffect(() => {
    fetchReminders();
  }, []);

  const onRefresh = () => {
    setRefreshing(true);
    fetchReminders().then(() => setRefreshing(false));
  };

  const statusMap = {
    0: '待提醒',
    1: '已提醒',
    2: '已完成',
    3: '已忽略'
  };

  const typeColorMap = {
    '合同到期': '#f56c6c',
    '回访': '#409eff',
    '交付': '#e6a23c',
    '续费': '#67c23a',
    '商机跟进': '#909399'
  };

  const renderItem = ({item}) => (
    <View style={styles.item}>
      <View style={styles.itemHeader}>
        <Text style={styles.title}>{item.title}</Text>
        <View style={[styles.statusTag, {backgroundColor: item.status === 0 ? '#f56c6c' : '#67c23a'}]}>
          <Text style={styles.statusText}>{statusMap[item.status]}</Text>
        </View>
      </View>
      <Text style={styles.content}>{item.content}</Text>
      <View style={styles.itemFooter}>
        <View style={styles.typeTag}>
          <Text style={styles.typeText}>{item.reminder_type || '其他'}</Text>
        </View>
        <Text style={styles.time}>
          <Icon name="access-time" size={14} color="#999" />
          {item.reminder_time}
        </Text>
      </View>
    </View>
  );

  return (
    <View style={styles.container}>
      <FlatList
        data={reminders}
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
    marginBottom: 8,
  },
  title: {
    fontSize: 16,
    fontWeight: 'bold',
    color: '#333',
    flex: 1,
  },
  statusTag: {
    paddingHorizontal: 10,
    paddingVertical: 4,
    borderRadius: 12,
  },
  statusText: {
    color: '#fff',
    fontSize: 12,
  },
  content: {
    fontSize: 14,
    color: '#666',
    marginBottom: 10,
  },
  itemFooter: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'center',
  },
  typeTag: {
    backgroundColor: '#f0f0f0',
    paddingHorizontal: 10,
    paddingVertical: 4,
    borderRadius: 4,
  },
  typeText: {
    fontSize: 12,
    color: '#666',
  },
  time: {
    fontSize: 12,
    color: '#999',
    alignItems: 'center',
  },
});

export default ReminderListScreen;
