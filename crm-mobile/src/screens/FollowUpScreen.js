import React, {useState} from 'react';
import {View, Text, StyleSheet, ScrollView, TextInput, TouchableOpacity, Alert} from 'react-native';
import axios from 'axios';
import AsyncStorage from '@react-native-async-storage/async-storage';
import API_URL from '../config/api';

const FollowUpScreen = () => {
  const [formData, setFormData] = useState({
    customer_id: '',
    follow_type: '电话',
    content: '',
    feedback: '',
    next_follow_time: '',
    satisfaction: 3,
  });

  const handleFollowUp = async () => {
    if (!formData.customer_id || !formData.content) {
      Alert.alert('提示', '请填写客户ID和回访内容');
      return;
    }

    try {
      const token = await AsyncStorage.getItem('token');
      const response = await axios.post(`${API_URL}/api/followup`, formData, {
        headers: {Authorization: `Bearer ${token}`}
      });

      if (response.data.code === 200) {
        Alert.alert('成功', '回访记录已保存');
        setFormData({
          customer_id: '',
          follow_type: '电话',
          content: '',
          feedback: '',
          next_follow_time: '',
          satisfaction: 3,
        });
      }
    } catch (error) {
      Alert.alert('错误', '保存回访记录失败');
    }
  };

  return (
    <ScrollView style={styles.container}>
      <View style={styles.form}>
        <View style={styles.formGroup}>
          <Text style={styles.label}>客户ID</Text>
          <TextInput
            style={styles.input}
            value={formData.customer_id}
            onChangeText={(text) => setFormData({...formData, customer_id: text})}
            placeholder="请输入客户ID"
            keyboardType="numeric"
          />
        </View>

        <View style={styles.formGroup}>
          <Text style={styles.label}>回访方式</Text>
          <View style={styles.radioGroup}>
            {['电话', '上门', '邮件', '微信'].map((type) => (
              <TouchableOpacity
                key={type}
                style={[
                  styles.radioButton,
                  formData.follow_type === type && styles.radioButtonActive
                ]}
                onPress={() => setFormData({...formData, follow_type: type})}>
                <Text style={[
                  styles.radioText,
                  formData.follow_type === type && styles.radioTextActive
                ]}>
                  {type}
                </Text>
              </TouchableOpacity>
            ))}
          </View>
        </View>

        <View style={styles.formGroup}>
          <Text style={styles.label}>回访内容</Text>
          <TextInput
            style={[styles.input, styles.textArea]}
            value={formData.content}
            onChangeText={(text) => setFormData({...formData, content: text})}
            placeholder="请输入回访内容"
            multiline
            numberOfLines={4}
          />
        </View>

        <View style={styles.formGroup}>
          <Text style={styles.label}>客户反馈</Text>
          <TextInput
            style={[styles.input, styles.textArea]}
            value={formData.feedback}
            onChangeText={(text) => setFormData({...formData, feedback: text})}
            placeholder="请输入客户反馈"
            multiline
            numberOfLines={3}
          />
        </View>

        <View style={styles.formGroup}>
          <Text style={styles.label}>满意度</Text>
          <View style={styles.satisfactionGroup}>
            {[1, 2, 3, 4, 5].map((level) => (
              <TouchableOpacity
                key={level}
                style={[
                  styles.satisfactionButton,
                  formData.satisfaction >= level && styles.satisfactionButtonActive
                ]}
                onPress={() => setFormData({...formData, satisfaction: level})}>
                <Text style={[
                  styles.satisfactionText,
                  formData.satisfaction >= level && styles.satisfactionTextActive
                ]}>
                  {level}
                </Text>
              </TouchableOpacity>
            ))}
          </View>
        </View>

        <TouchableOpacity style={styles.submitBtn} onPress={handleFollowUp}>
          <Text style={styles.submitBtnText}>提交回访记录</Text>
        </TouchableOpacity>
      </View>
    </ScrollView>
  );
};

const styles = StyleSheet.create({
  container: {
    flex: 1,
    backgroundColor: '#f0f2f5',
  },
  form: {
    backgroundColor: '#fff',
    margin: 10,
    borderRadius: 10,
    padding: 15,
  },
  formGroup: {
    marginBottom: 15,
  },
  label: {
    fontSize: 16,
    fontWeight: 'bold',
    color: '#333',
    marginBottom: 10,
  },
  input: {
    borderWidth: 1,
    borderColor: '#ddd',
    borderRadius: 8,
    paddingHorizontal: 15,
    paddingVertical: 10,
    fontSize: 14,
  },
  textArea: {
    height: 100,
    textAlignVertical: 'top',
  },
  radioGroup: {
    flexDirection: 'row',
    flexWrap: 'wrap',
    gap: 10,
  },
  radioButton: {
    paddingHorizontal: 15,
    paddingVertical: 8,
    borderWidth: 1,
    borderColor: '#ddd',
    borderRadius: 20,
  },
  radioButtonActive: {
    backgroundColor: '#409eff',
    borderColor: '#409eff',
  },
  radioText: {
    fontSize: 14,
    color: '#666',
  },
  radioTextActive: {
    color: '#fff',
  },
  satisfactionGroup: {
    flexDirection: 'row',
    gap: 10,
  },
  satisfactionButton: {
    width: 40,
    height: 40,
    borderRadius: 20,
    borderWidth: 1,
    borderColor: '#ddd',
    justifyContent: 'center',
    alignItems: 'center',
  },
  satisfactionButtonActive: {
    backgroundColor: '#e6a23c',
    borderColor: '#e6a23c',
  },
  satisfactionText: {
    fontSize: 16,
    color: '#666',
  },
  satisfactionTextActive: {
    color: '#fff',
  },
  submitBtn: {
    backgroundColor: '#409eff',
    height: 50,
    borderRadius: 8,
    justifyContent: 'center',
    alignItems: 'center',
    marginTop: 20,
  },
  submitBtnText: {
    color: '#fff',
    fontSize: 16,
    fontWeight: 'bold',
  },
});

export default FollowUpScreen;
