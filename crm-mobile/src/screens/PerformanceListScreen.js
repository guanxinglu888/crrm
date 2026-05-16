import React, {useState, useEffect} from 'react';
import {View, Text, StyleSheet, ScrollView, RefreshControl} from 'react-native';
import axios from 'axios';
import AsyncStorage from '@react-native-async-storage/async-storage';
import API_URL from '../config/api';

const PerformanceListScreen = () => {
  const [performances, setPerformances] = useState([]);
  const [refreshing, setRefreshing] = useState(false);
  const [summary, setSummary] = useState({});

  const fetchPerformance = async () => {
    try {
      const token = await AsyncStorage.getItem('token');
      const response = await axios.get(`${API_URL}/api/performance`, {
        headers: {Authorization: `Bearer ${token}`},
        params: {page: 1, size: 12}
      });
      if (response.data.code === 200) {
        setPerformances(response.data.data.items || []);
        setSummary(response.data.data.summary || {});
      }
    } catch (error) {
      console.error('获取业绩数据失败', error);
    }
  };

  useEffect(() => {
    fetchPerformance();
  }, []);

  const formatAmount = (value) => {
    const num = Number(value) || 0;
    return num.toLocaleString('zh-CN');
  };

  const calcProgress = (contract, target) => {
    const c = Number(contract) || 0;
    const t = Number(target) || 0;
    if (t <= 0) return 0;
    return Math.min((c / t) * 100, 100);
  };

  const onRefresh = () => {
    setRefreshing(true);
    fetchPerformance().finally(() => setRefreshing(false));
  };

  return (
    <ScrollView
      style={styles.container}
      refreshControl={
        <RefreshControl refreshing={refreshing} onRefresh={onRefresh} />
      }>
      <View style={styles.summaryCard}>
        <Text style={styles.summaryTitle}>业绩汇总</Text>
        <View style={styles.summaryRow}>
          <View style={styles.summaryItem}>
            <Text style={styles.summaryValue}>¥{formatAmount(summary.total_contract_amount)}</Text>
            <Text style={styles.summaryLabel}>合同总额</Text>
          </View>
          <View style={styles.summaryItem}>
            <Text style={styles.summaryValue}>¥{formatAmount(summary.total_paid_amount)}</Text>
            <Text style={styles.summaryLabel}>回款总额</Text>
          </View>
        </View>
        <View style={styles.summaryRow}>
          <View style={styles.summaryItem}>
            <Text style={styles.summaryValue}>¥{formatAmount(summary.total_commission)}</Text>
            <Text style={styles.summaryLabel}>总提成</Text>
          </View>
          <View style={styles.summaryItem}>
            <Text style={styles.summaryValue}>{summary.total_contracts || 0}</Text>
            <Text style={styles.summaryLabel}>合同数</Text>
          </View>
        </View>
      </View>

      <Text style={styles.sectionTitle}>月度业绩明细</Text>
      {performances.length === 0 ? (
        <View style={styles.emptyContainer}>
          <Text style={styles.emptyText}>暂无业绩数据</Text>
        </View>
      ) : (
        performances.map((item) => (
        <View key={item.id} style={styles.item}>
          <Text style={styles.month}>{item.year}年{item.month}月</Text>
          <View style={styles.detailRow}>
            <Text style={styles.label}>目标: ¥{formatAmount(item.target_amount)}</Text>
            <Text style={styles.label}>合同: ¥{formatAmount(item.contract_amount)}</Text>
          </View>
          <View style={styles.detailRow}>
            <Text style={styles.label}>回款: ¥{formatAmount(item.paid_amount)}</Text>
            <Text style={styles.label}>提成: ¥{formatAmount(item.commission)}</Text>
          </View>
          <View style={styles.progressBar}>
            <View 
              style={[
                styles.progressFill, 
                {width: `${calcProgress(item.contract_amount, item.target_amount)}%`}
              ]} 
            />
          </View>
        </View>
      ))
      )}
    </ScrollView>
  );
};

const styles = StyleSheet.create({
  container: {
    flex: 1,
    backgroundColor: '#f0f2f5',
  },
  summaryCard: {
    backgroundColor: '#409eff',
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
  month: {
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
  progressBar: {
    height: 8,
    backgroundColor: '#f0f0f0',
    borderRadius: 4,
    marginTop: 10,
    overflow: 'hidden',
  },
  progressFill: {
    height: '100%',
    backgroundColor: '#67c23a',
    borderRadius: 4,
  },
  emptyContainer: {
    alignItems: 'center',
    paddingVertical: 40,
  },
  emptyText: {
    fontSize: 14,
    color: '#999',
  },
});

export default PerformanceListScreen;
