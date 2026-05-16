import React, {useState, useEffect} from 'react';
import {View, Text, StyleSheet, ScrollView, RefreshControl} from 'react-native';
import axios from 'axios';
import AsyncStorage from '@react-native-async-storage/async-storage';
import API_URL from '../config/api';

const CostProfitScreen = () => {
  const [costProfits, setCostProfits] = useState([]);
  const [refreshing, setRefreshing] = useState(false);
  const [summary, setSummary] = useState({});

  const fetchCostProfits = async () => {
    try {
      const token = await AsyncStorage.getItem('token');
      const response = await axios.get(`${API_URL}/api/costprofit`, {
        headers: {Authorization: `Bearer ${token}`},
        params: {page: 1, size: 50}
      });
      if (response.data.code === 200) {
        setCostProfits(response.data.data.items || []);
        setSummary(response.data.data.summary || {});
      }
    } catch (error) {
      console.error('获取成本利润数据失败', error);
    }
  };

  useEffect(() => {
    fetchCostProfits();
  }, []);

  const onRefresh = () => {
    setRefreshing(true);
    fetchCostProfits().then(() => setRefreshing(false));
  };

  return (
    <ScrollView
      style={styles.container}
      refreshControl={
        <RefreshControl refreshing={refreshing} onRefresh={onRefresh} />
      }>
      <View style={styles.summaryCard}>
        <Text style={styles.summaryTitle}>利润汇总</Text>
        <View style={styles.summaryRow}>
          <View style={styles.summaryItem}>
            <Text style={styles.summaryValue}>¥{summary.total_revenue || 0}</Text>
            <Text style={styles.summaryLabel}>总收入</Text>
          </View>
          <View style={styles.summaryItem}>
            <Text style={styles.summaryValue}>¥{summary.total_cost || 0}</Text>
            <Text style={styles.summaryLabel}>总成本</Text>
          </View>
        </View>
        <View style={styles.summaryRow}>
          <View style={styles.summaryItem}>
            <Text style={styles.summaryValue}>¥{summary.total_profit || 0}</Text>
            <Text style={styles.summaryLabel}>总利润</Text>
          </View>
          <View style={styles.summaryItem}>
            <Text style={styles.summaryValue}>{summary.avg_profit_rate || 0}%</Text>
            <Text style={styles.summaryLabel}>平均利润率</Text>
          </View>
        </View>
      </View>

      <Text style={styles.sectionTitle}>项目明细</Text>
      {costProfits.map((item) => (
        <View key={item.id} style={styles.item}>
          <Text style={styles.projectName}>{item.project_name || '未命名项目'}</Text>
          <View style={styles.detailRow}>
            <Text style={styles.label}>收入: ¥{item.revenue || 0}</Text>
            <Text style={styles.label}>总成本: ¥{item.total_cost || 0}</Text>
          </View>
          <View style={styles.detailRow}>
            <Text style={styles.label}>产品成本: ¥{item.product_cost || 0}</Text>
            <Text style={styles.label}>人工成本: ¥{item.labor_cost || 0}</Text>
          </View>
          <View style={styles.profitRow}>
            <Text style={styles.profitLabel}>利润: ¥{item.profit || 0}</Text>
            <Text style={[styles.profitLabel, {color: item.profit_rate >= 20 ? '#67c23a' : '#f56c6c'}]}>
              利润率: {item.profit_rate || 0}%
            </Text>
          </View>
          {item.remark && <Text style={styles.remark}>备注: {item.remark}</Text>}
        </View>
      ))}
    </ScrollView>
  );
};

const styles = StyleSheet.create({
  container: {
    flex: 1,
    backgroundColor: '#f0f2f5',
  },
  summaryCard: {
    backgroundColor: '#67c23a',
    margin: 10,
    borderRadius: 10,
    padding: 15,
  },
  summaryTitle: {
    fontSize: 18,
    fontWeight: 'bold',
    color: '#fff',
    marginBottom: 15,
  },
  summaryRow: {
    flexDirection: 'row',
    justifyContent: 'space-around',
    marginBottom: 10,
  },
  summaryItem: {
    alignItems: 'center',
  },
  summaryValue: {
    fontSize: 20,
    fontWeight: 'bold',
    color: '#fff',
  },
  summaryLabel: {
    fontSize: 12,
    color: 'rgba(255,255,255,0.8)',
    marginTop: 4,
  },
  sectionTitle: {
    fontSize: 16,
    fontWeight: 'bold',
    margin: 10,
    marginTop: 5,
  },
  item: {
    backgroundColor: '#fff',
    marginHorizontal: 10,
    marginBottom: 10,
    borderRadius: 10,
    padding: 15,
  },
  projectName: {
    fontSize: 16,
    fontWeight: 'bold',
    color: '#333',
    marginBottom: 10,
  },
  detailRow: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    marginBottom: 5,
  },
  label: {
    fontSize: 13,
    color: '#666',
  },
  profitRow: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    marginTop: 8,
    paddingTop: 8,
    borderTopWidth: 1,
    borderTopColor: '#f0f0f0',
  },
  profitLabel: {
    fontSize: 14,
    fontWeight: 'bold',
    color: '#67c23a',
  },
  remark: {
    fontSize: 12,
    color: '#999',
    marginTop: 8,
  },
});

export default CostProfitScreen;
