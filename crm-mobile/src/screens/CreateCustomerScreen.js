import React, {useState, useEffect, useRef, useCallback} from 'react';
import {
  View,
  Text,
  StyleSheet,
  ScrollView,
  KeyboardAvoidingView,
  Platform,
  TouchableOpacity,
  Alert,
  Modal,
  Image,
  ActivityIndicator,
  Animated,
} from 'react-native';
import Icon from 'react-native-vector-icons/MaterialIcons';
import AsyncStorage from '@react-native-async-storage/async-storage';
import {CustomerService} from '../services';
import {Colors, FontSize, Spacing, BorderRadius, Guidelines} from '../theme';
import {Button, Input, LoadingSpinner} from '../components';

const DRAFT_KEY = 'customer_create_draft';

const CITY_DATA = {
  北京市: {
    东城区: [],
    西城区: [],
    朝阳区: [],
    海淀区: [],
    丰台区: [],
  },
  上海市: {
    黄浦区: [],
    徐汇区: [],
    长宁区: [],
    静安区: [],
    普陀区: [],
  },
  广东省: {
    广州市: ['越秀区', '天河区', '海珠区', '荔湾区'],
    深圳市: ['福田区', '罗湖区', '南山区', '宝安区'],
    东莞市: [],
    佛山市: [],
  },
  浙江省: {
   杭州市: ['上城区', '下城区', '西湖区', '拱墅区'],
    宁波市: ['海曙区', '江北区', '鄞州区'],
    温州市: [],
  },
  江苏省: {
    南京市: ['玄武区', '秦淮区', '鼓楼区', '建邺区'],
    苏州市: ['姑苏区', '吴中区', '相城区', '工业园区'],
    无锡市: [],
  },
};

const CreateCustomerScreen = ({navigation}) => {
  const [loading, setLoading] = useState(false);
  const [formData, setFormData] = useState({
    company_name: '',
    contact_person: '',
    phone: '',
    phone2: '',
    email: '',
    address: '',
    province: '',
    city: '',
    district: '',
    source: '',
    level: '',
    industry: '',
    store_name: '',
    remark: '',
  });
  const [errors, setErrors] = useState({});

  const [uploadedImage, setUploadedImage] = useState(null);
  const [uploadProgress, setUploadProgress] = useState(0);
  const [isUploading, setIsUploading] = useState(false);

  const [showCityPicker, setShowCityPicker] = useState(false);
  const [cityPickerType, setCityPickerType] = useState('province');
  const [tempProvince, setTempProvince] = useState('');
  const [tempCity, setTempCity] = useState('');
  const [tempDistrict, setTempDistrict] = useState('');

  const [hasDraft, setHasDraft] = useState(false);
  const draftTimerRef = useRef(null);
  const isRestoringRef = useRef(false);

  const [isOtherInfoCollapsed, setIsOtherInfoCollapsed] = useState(true);
  const collapseAnim = useRef(new Animated.Value(0)).current;

  const [isSearchingPhone, setIsSearchingPhone] = useState(false);
  const [phoneSearchResult, setPhoneSearchResult] = useState(null);

  useEffect(() => {
    checkDraft();
    return () => {
      if (draftTimerRef.current) {
        clearTimeout(draftTimerRef.current);
      }
    };
  }, []);

  const checkDraft = async () => {
    try {
      const draft = await AsyncStorage.getItem(DRAFT_KEY);
      if (draft) {
        const draftData = JSON.parse(draft);
        if (Object.keys(draftData).some((key) => draftData[key])) {
          setHasDraft(true);
        }
      }
    } catch (error) {
      console.error('读取草稿失败:', error);
    }
  };

  const restoreDraft = async () => {
    try {
      const draft = await AsyncStorage.getItem(DRAFT_KEY);
      if (draft) {
        const draftData = JSON.parse(draft);
        isRestoringRef.current = true;
        setFormData(draftData);
        if (draftData.province || draftData.city || draftData.district) {
          setTempProvince(draftData.province || '');
          setTempCity(draftData.city || '');
          setTempDistrict(draftData.district || '');
        }
        if (draftData.uploadedImage) {
          setUploadedImage(draftData.uploadedImage);
        }
        isRestoringRef.current = false;
        setHasDraft(false);
        Alert.alert('提示', '草稿已恢复');
      }
    } catch (error) {
      console.error('恢复草稿失败:', error);
      Alert.alert('错误', '恢复草稿失败');
    }
  };

  const saveDraft = useCallback(
    async (data) => {
      try {
        const draftData = {...data};
        if (uploadedImage) {
          draftData.uploadedImage = uploadedImage;
        }
        await AsyncStorage.setItem(DRAFT_KEY, JSON.stringify(draftData));
      } catch (error) {
        console.error('保存草稿失败:', error);
      }
    },
    [uploadedImage],
  );

  const debouncedSaveDraft = useCallback(
    (data) => {
      if (isRestoringRef.current) return;
      if (draftTimerRef.current) {
        clearTimeout(draftTimerRef.current);
      }
      draftTimerRef.current = setTimeout(() => {
        saveDraft(data);
      }, 500);
    },
    [saveDraft],
  );

  const clearDraft = async () => {
    try {
      await AsyncStorage.removeItem(DRAFT_KEY);
      setHasDraft(false);
    } catch (error) {
      console.error('清除草稿失败:', error);
    }
  };

  const updateField = (field, value) => {
    setFormData((prev) => {
      const newData = {...prev, [field]: value};
      debouncedSaveDraft(newData);
      return newData;
    });
    if (errors[field]) {
      setErrors((prev) => ({...prev, [field]: ''}));
    }

    if (field === 'phone' && value.length === 11) {
      searchCustomerByPhone(value);
    }
  };

  const searchCustomerByPhone = async (phone) => {
    setIsSearchingPhone(true);
    setPhoneSearchResult(null);

    setTimeout(() => {
      const mockCustomers = {
        '13800138000': {
          company_name: '示例科技有限公司',
          contact_person: '张三',
          industry: 'IT/互联网',
          level: 'A级',
        },
        '13900139000': {
          company_name: '测试集团有限公司',
          contact_person: '李四',
          industry: '金融',
          level: 'B级',
        },
      };

      const result = mockCustomers[phone];
      if (result) {
        setPhoneSearchResult(result);
        Alert.alert(
          '发现已有客户',
          `手机号 ${phone} 已存在客户：\n公司：${result.company_name}\n联系人：${result.contact_person}\n\n是否填充信息？`,
          [
            {text: '取消', style: 'cancel'},
            {
              text: '填充',
              onPress: () => fillCustomerInfo(result),
            },
          ],
        );
      }
      setIsSearchingPhone(false);
    }, 800);
  };

  const fillCustomerInfo = (info) => {
    setFormData((prev) => ({
      ...prev,
      company_name: info.company_name || prev.company_name,
      contact_person: info.contact_person || prev.contact_person,
      industry: info.industry || prev.industry,
      level: info.level || prev.level,
    }));
    setPhoneSearchResult(null);
  };

  const handleImagePick = () => {
    Alert.alert('选择图片', '请选择图片来源', [
      {
        text: '相机拍照',
        onPress: () => simulateImagePick('camera'),
      },
      {
        text: '从相册选择',
        onPress: () => simulateImagePick('gallery'),
      },
      {text: '取消', style: 'cancel'},
    ]);
  };

  const simulateImagePick = (source) => {
    setIsUploading(true);
    setUploadProgress(0);

    const progressInterval = setInterval(() => {
      setUploadProgress((prev) => {
        if (prev >= 100) {
          clearInterval(progressInterval);
          return 100;
        }
        return prev + 10;
      });
    }, 100);

    setTimeout(() => {
      clearInterval(progressInterval);
      setUploadProgress(100);

      const mockImageUrl =
        source === 'camera'
          ? 'https://via.placeholder.com/200x200/4A90E2/FFFFFF?text=Camera+Photo'
          : 'https://via.placeholder.com/200x200/7B68EE/FFFFFF?text=Gallery+Photo';

      setUploadedImage(mockImageUrl);
      setIsUploading(false);
      setUploadProgress(0);

      setTimeout(() => {
        saveDraft({...formData, uploadedImage: mockImageUrl});
      }, 100);
    }, 1200);
  };

  const handleRemoveImage = () => {
    Alert.alert('确认删除', '确定要删除已上传的图片吗？', [
      {text: '取消', style: 'cancel'},
      {
        text: '删除',
        onPress: () => {
          setUploadedImage(null);
          saveDraft({...formData, uploadedImage: null});
        },
      },
    ]);
  };

  const openCityPicker = () => {
    setTempProvince(formData.province || Object.keys(CITY_DATA)[0]);
    setTempCity(formData.city || '');
    setTempDistrict(formData.district || '');
    setCityPickerType('province');
    setShowCityPicker(true);
  };

  const selectProvince = (province) => {
    setTempProvince(province);
    setTempCity('');
    setTempDistrict('');
    const cities = CITY_DATA[province];
    if (cities && Object.keys(cities).length > 0) {
      setCityPickerType('city');
    } else {
      confirmCitySelection(province, '', '');
    }
  };

  const selectCity = (city) => {
    setTempCity(city);
    setTempDistrict('');
    const districts = CITY_DATA[tempProvince]?.[city];
    if (districts && districts.length > 0) {
      setCityPickerType('district');
    } else {
      confirmCitySelection(tempProvince, city, '');
    }
  };

  const selectDistrict = (district) => {
    setTempDistrict(district);
    confirmCitySelection(tempProvince, tempCity, district);
  };

  const confirmCitySelection = (province, city, district) => {
    setFormData((prev) => {
      const newData = {
        ...prev,
        province,
        city,
        district,
      };
      debouncedSaveDraft(newData);
      return newData;
    });
    setShowCityPicker(false);
  };

  const getFullAddressText = () => {
    const parts = [formData.province, formData.city, formData.district].filter(
      Boolean,
    );
    return parts.join(' / ') || '请选择省/市/区';
  };

  const toggleOtherInfo = () => {
    const toValue = isOtherInfoCollapsed ? 1 : 0;
    Animated.timing(collapseAnim, {
      toValue,
      duration: 300,
      useNativeDriver: false,
    }).start();
    setIsOtherInfoCollapsed(!isOtherInfoCollapsed);
  };

  const validateForm = () => {
    const newErrors = {};

    if (!formData.company_name.trim()) {
      newErrors.company_name = '请输入公司名称';
    }

    if (!formData.contact_person.trim()) {
      newErrors.contact_person = '请输入联系人姓名';
    }

    if (!formData.phone.trim()) {
      newErrors.phone = '请输入联系电话';
    } else if (!/^1[3-9]\d{9}$/.test(formData.phone.replace(/\s/g, ''))) {
      newErrors.phone = '请输入有效的手机号码';
    }

    if (formData.email && !/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(formData.email)) {
      newErrors.email = '请输入有效的邮箱地址';
    }

    setErrors(newErrors);
    return Object.keys(newErrors).length === 0;
  };

  const handleSubmit = async () => {
    if (!validateForm()) return;

    setLoading(true);

    try {
      const submitData = {...formData};
      if (uploadedImage) {
        submitData.company_logo = uploadedImage;
      }

      const response = await CustomerService.createCustomer(submitData);

      if (response && (response.success || response.code === 200)) {
        await clearDraft();
        Alert.alert('成功', '客户创建成功！', [
          {text: '继续创建', onPress: resetForm},
          {text: '返回列表', onPress: () => navigation.goBack()},
        ]);
      } else {
        Alert.alert('失败', response?.message || '创建失败，请重试');
      }
    } catch (error) {
      console.error('创建客户失败:', error);
      Alert.alert('错误', error.message || '网络错误，请检查连接');
    } finally {
      setLoading(false);
    }
  };

  const resetForm = () => {
    setFormData({
      company_name: '',
      contact_person: '',
      phone: '',
      phone2: '',
      email: '',
      address: '',
      province: '',
      city: '',
      district: '',
      source: '',
      level: '',
      industry: '',
      store_name: '',
      remark: '',
    });
    setErrors({});
    setUploadedImage(null);
    setTempProvince('');
    setTempCity('');
    setTempDistrict('');
    setPhoneSearchResult(null);
  };

  const renderImageUploader = () => (
    <View style={styles.imageUploaderContainer}>
      <Text style={styles.imageUploaderTitle}>企业照片</Text>
      <View style={styles.imageUploaderContent}>
        {uploadedImage ? (
          <View style={styles.imagePreviewWrapper}>
            <Image source={{uri: uploadedImage}} style={styles.imagePreview} />
            {isUploading && (
              <View style={styles.uploadOverlay}>
                <ActivityIndicator size="small" color="#fff" />
                <Text style={styles.uploadProgressText}>
                  {uploadProgress}%
                </Text>
              </View>
            )}
            <TouchableOpacity
              style={styles.removeImageButton}
              onPress={handleRemoveImage}>
              <Icon name="close" size={16} color="#fff" />
            </TouchableOpacity>
          </View>
        ) : (
          <TouchableOpacity
            style={styles.imageUploadPlaceholder}
            onPress={handleImagePick}
            disabled={isUploading}>
            {isUploading ? (
              <View style={styles.uploadingContainer}>
                <ActivityIndicator size="large" color={Colors.primary} />
                <Text style={styles.uploadingText}>上传中...</Text>
                <View style={styles.progressBarContainer}>
                  <View
                    style={[
                      styles.progressBar,
                      {width: `${uploadProgress}%`},
                    ]}
                  />
                </View>
                <Text style={styles.progressPercent}>{uploadProgress}%</Text>
              </View>
            ) : (
              <>
                <Icon
                  name="add-photo-alternate"
                  size={40}
                  color={Colors.textSecondary}
                />
                <Text style={styles.uploadPlaceholderText}>
                  点击上传Logo或门头照片
                </Text>
                <Text style={styles.uploadHintText}>支持相机或相册</Text>
              </>
            )}
          </TouchableOpacity>
        )}
      </View>
    </View>
  );

  const renderCityPickerModal = () => (
    <Modal
      visible={showCityPicker}
      animationType="slide"
      transparent
      onRequestClose={() => setShowCityPicker(false)}>
      <View style={styles.modalOverlay}>
        <View style={styles.modalContent}>
          <View style={styles.modalHeader}>
            <TouchableOpacity
              onPress={() => setShowCityPicker(false)}
              style={styles.modalCancelBtn}>
              <Text style={styles.modalCancelText}>取消</Text>
            </TouchableOpacity>
            <Text style={styles.modalTitle}>选择地址</Text>
            <View style={styles.modalPlaceholder} />
          </View>

          <View style={styles.addressPath}>
            <Text
              style={[
                styles.addressPathItem,
                tempProvince && styles.addressPathActive,
              ]}
              onPress={() => setCityPickerType('province')}>
              {tempProvince || '省份'}
            </Text>
            <Text style={styles.addressPathSeparator}>/</Text>
            <Text
              style={[
                styles.addressPathItem,
                cityPickerType === 'city' &&
                  tempProvince &&
                  styles.addressPathActive,
                tempCity && styles.addressPathFilled,
              ]}
              onPress={
                cityPickerType !== 'province' ? () => setCityPickerType('city') : undefined
              }>
              {tempCity || '城市'}
            </Text>
            <Text style={styles.addressPathSeparator}>/</Text>
            <Text
              style={[
                styles.addressPathItem,
                cityPickerType === 'district' &&
                  tempCity &&
                  styles.addressPathActive,
                tempDistrict && styles.addressPathFilled,
              ]}>
              {tempDistrict || '区县'}
            </Text>
          </View>

          <ScrollView style={styles.pickerList}>
            {cityPickerType === 'province' &&
              Object.keys(CITY_DATA).map((province) => (
                <TouchableOpacity
                  key={province}
                  style={[
                    styles.pickerItem,
                    tempProvince === province && styles.pickerItemSelected,
                  ]}
                  onPress={() => selectProvince(province)}>
                  <Text
                    style={[
                      styles.pickerItemText,
                      tempProvince === province && styles.pickerItemTextSelected,
                    ]}>
                    {province}
                  </Text>
                  {tempProvince === province && (
                    <Icon name="check" size={20} color={Colors.primary} />
                  )}
                </TouchableOpacity>
              ))}

            {cityPickerType === 'city' &&
              tempProvince &&
              Object.keys(CITY_DATA[tempProvince] || {}).map((city) => (
                <TouchableOpacity
                  key={city}
                  style={[
                    styles.pickerItem,
                    tempCity === city && styles.pickerItemSelected,
                  ]}
                  onPress={() => selectCity(city)}>
                  <Text
                    style={[
                      styles.pickerItemText,
                      tempCity === city && styles.pickerItemTextSelected,
                    ]}>
                    {city}
                  </Text>
                  {tempCity === city && (
                    <Icon name="check" size={20} color={Colors.primary} />
                  )}
                </TouchableOpacity>
              ))}

            {cityPickerType === 'district' &&
              tempCity &&
              (CITY_DATA[tempProvince]?.[tempCity] || []).map((district) => (
                <TouchableOpacity
                  key={district}
                  style={[
                    styles.pickerItem,
                    tempDistrict === district && styles.pickerItemSelected,
                  ]}
                  onPress={() => selectDistrict(district)}>
                  <Text
                    style={[
                      styles.pickerItemText,
                      tempDistrict === district && styles.pickerItemTextSelected,
                    ]}>
                    {district}
                  </Text>
                  {tempDistrict === district && (
                    <Icon name="check" size={20} color={Colors.primary} />
                  )}
                </TouchableOpacity>
              ))}
          </ScrollView>
        </View>
      </View>
    </Modal>
  );

  const renderOtherInfoSection = () => (
    <Animated.View
      style={[
        styles.section,
        {
          maxHeight: collapseAnim.interpolate({
            inputRange: [0, 1],
            outputRange: [80, 500],
          }),
          overflow: 'hidden',
        },
      ]}>
      <TouchableOpacity
        style={styles.collapseHeader}
        onPress={toggleOtherInfo}
        activeOpacity={0.7}>
        <Text style={styles.sectionTitle}>
          <Icon name="info" size={18} color={Colors.primary} />
          {' '}其他信息
        </Text>
        <Icon
          name={isOtherInfoCollapsed ? 'keyboard-arrow-down' : 'keyboard-arrow-up'}
          size={24}
          color={Colors.textSecondary}
        />
      </TouchableOpacity>

      {!isOtherInfoCollapsed && (
        <View style={styles.collapseContent}>
          <Input
            label="客户来源"
            value={formData.source}
            onChangeText={(text) => updateField('source', text)}
            placeholder="如：网络推广、展会等"
            icon="source"
          />

          <Input
            label="客户等级"
            value={formData.level}
            onChangeText={(text) => updateField('level', text)}
            placeholder="如：A、B、C级"
            icon="star"
          />

          <Input
            label="所属行业"
            value={formData.industry}
            onChangeText={(text) => updateField('industry', text)}
            placeholder="如：IT、金融、制造等"
            icon="category"
          />

          <Input
            label="备注信息"
            value={formData.remark}
            onChangeText={(text) => updateField('remark', text)}
            placeholder="选填，可添加备注说明"
            icon="note"
            multiline
            numberOfLines={4}
          />
        </View>
      )}
    </Animated.View>
  );

  return (
    <KeyboardAvoidingView
      style={styles.container}
      behavior={Platform.OS === 'ios' ? 'padding' : 'height'}>
      <ScrollView
        style={styles.scrollView}
        showsVerticalScrollIndicator={false}
        keyboardShouldPersistTaps="handled">
        {/* 头部 */}
        <View style={styles.header}>
          <TouchableOpacity
            style={styles.backBtn}
            onPress={() => navigation.goBack()}>
            <Icon name="close" size={24} color="#fff" />
          </TouchableOpacity>
          <Text style={styles.headerTitle}>新建客户</Text>
          <View style={styles.headerRight}>
            {hasDraft && (
              <TouchableOpacity
                style={styles.draftIndicator}
                onPress={restoreDraft}>
                <Icon name="note" size={16} color="#FFD700" />
              </TouchableOpacity>
            )}
            <TouchableOpacity style={styles.clearBtn} onPress={resetForm}>
              <Icon name="refresh" size={20} color="#fff" />
            </TouchableOpacity>
          </View>
        </View>

        {/* 图片上传区域 */}
        {renderImageUploader()}

        {/* 基本信息 */}
        <View style={styles.section}>
          <Text style={styles.sectionTitle}>
            <Icon name="business" size={18} color={Colors.primary} />
            {' '}基本信息
          </Text>

          <Input
            label="公司名称 *"
            value={formData.company_name}
            onChangeText={(text) => updateField('company_name', text)}
            placeholder="请输入公司全称"
            icon="business"
            error={errors.company_name}
          />

          <Input
            label="联系人 *"
            value={formData.contact_person}
            onChangeText={(text) => updateField('contact_person', text)}
            placeholder="请输入联系人姓名"
            icon="person"
            error={errors.contact_person}
          />

          <View style={styles.phoneInputWrapper}>
            <Input
              label="联系电话 *"
              value={formData.phone}
              onChangeText={(text) => updateField('phone', text)}
              placeholder="请输入手机号"
              icon="phone"
              keyboardType="phone-pad"
              error={errors.phone}
            />
            {isSearchingPhone && (
              <View style={styles.searchingIndicator}>
                <ActivityIndicator size="small" color={Colors.primary} />
                <Text style={styles.searchingText}>查询中...</Text>
              </View>
            )}
          </View>

          {phoneSearchResult && (
            <View style={styles.searchResultCard}>
              <Icon name="person-search" size={20} color={Colors.primary} />
              <View style={styles.searchResultContent}>
                <Text style={styles.searchResultCompany}>
                  {phoneSearchResult.company_name}
                </Text>
                <Text style={styles.searchResultContact}>
                  {phoneSearchResult.contact_person} | {phoneSearchResult.industry}
                </Text>
              </View>
            </View>
          )}

          <Input
            label="备用电话"
            value={formData.phone2}
            onChangeText={(text) => updateField('phone2', text)}
            placeholder="选填"
            icon="phone-android"
            keyboardType="phone-pad"
          />

          <Input
            label="电子邮箱"
            value={formData.email}
            onChangeText={(text) => updateField('email', text)}
            placeholder="选填"
            icon="email"
            keyboardType="email-address"
            autoCapitalize="none"
            error={errors.email}
          />
        </View>

        {/* 地址信息 */}
        <View style={styles.section}>
          <Text style={styles.sectionTitle}>
            <Icon name="location-on" size={18} color={Colors.primary} />
            {' '}地址信息
          </Text>

          <TouchableOpacity
            style={styles.citySelector}
            onPress={openCityPicker}>
            <View style={styles.citySelectorLeft}>
              <Icon
                name="location-city"
                size={20}
                color={Colors.textSecondary}
              />
              <View style={styles.cityLabelContainer}>
                <Text style={styles.cityLabel}>所在地区</Text>
                <Text
                  style={[
                    styles.cityValue,
                    !formData.province && styles.cityPlaceholder,
                  ]}>
                  {getFullAddressText()}
                </Text>
              </View>
            </View>
            <Icon
              name="chevron-right"
              size={24}
              color={Colors.textSecondary}
            />
          </TouchableOpacity>

          <Input
            label="详细地址"
            value={formData.address}
            onChangeText={(text) => updateField('address', text)}
            placeholder="请输入详细地址"
            icon="location-on"
          />

          <Input
            label="门店/部门"
            value={formData.store_name}
            onChangeText={(text) => updateField('store_name', text)}
            placeholder="选填"
            icon="store"
          />
        </View>

        {/* 其他信息（可折叠） */}
        {renderOtherInfoSection()}

        {/* 提交按钮 */}
        <View style={styles.submitContainer}>
          <Button
            title={loading ? '正在提交...' : '提 交'}
            onPress={handleSubmit}
            variant="primary"
            size="lg"
            fullWidth
            loading={loading}
            disabled={loading}
          />

          <Button
            title="保存草稿"
            variant="outline"
            size="lg"
            fullWidth
            onPress={async () => {
              await saveDraft(formData);
              Alert.alert('成功', '草稿已保存');
            }}
            style={styles.draftBtn}
          />
        </View>

        <View style={{height: Guideline.isIOS ? 100 : 60}} />
      </ScrollView>

      {renderCityPickerModal()}

      {loading && (
        <View style={styles.loadingOverlay}>
          <LoadingSpinner size="large" color={Colors.primary} />
        </View>
      )}
    </KeyboardAvoidingView>
  );
};

const styles = StyleSheet.create({
  container: {
    flex: 1,
    backgroundColor: Colors.bgSecondary,
  },
  scrollView: {
    flex: 1,
  },
  header: {
    backgroundColor: Colors.primary,
    flexDirection: 'row',
    alignItems: 'center',
    justifyContent: 'space-between',
    paddingTop: Guidelines.statusBarHeight + Spacing.sm,
    paddingBottom: Spacing.lg,
    paddingHorizontal: Spacing.lg,
  },
  backBtn: {
    width: 40,
    height: 40,
    borderRadius: 20,
    backgroundColor: 'rgba(255,255,255,0.2)',
    justifyContent: 'center',
    alignItems: 'center',
  },
  headerTitle: {
    fontSize: FontSize.xl,
    fontWeight: 'bold',
    color: '#fff',
  },
  headerRight: {
    flexDirection: 'row',
    alignItems: 'center',
  },
  clearBtn: {
    width: 36,
    height: 36,
    borderRadius: 18,
    backgroundColor: 'rgba(255,255,255,0.2)',
    justifyContent: 'center',
    alignItems: 'center',
    marginLeft: Spacing.sm,
  },
  draftIndicator: {
    width: 28,
    height: 28,
    borderRadius: 14,
    backgroundColor: 'rgba(255,215,0,0.3)',
    justifyContent: 'center',
    alignItems: 'center',
  },

  // 图片上传样式
  imageUploaderContainer: {
    backgroundColor: '#fff',
    marginHorizontal: Spacing.lg,
    marginTop: Spacing.lg,
    borderRadius: BorderRadius.xl,
    padding: Spacing.xxl,
    elevation: 2,
    shadowColor: '#000',
    shadowOffset: {width: 0, height: 2},
    shadowOpacity: 0.06,
    shadowRadius: 4,
  },
  imageUploaderTitle: {
    fontSize: FontSize.lg,
    fontWeight: '700',
    color: Colors.textPrimary,
    marginBottom: Spacing.xl,
    paddingBottom: Spacing.md,
    borderBottomWidth: 2,
    borderBottomColor: Colors.primaryLight,
  },
  imageUploaderContent: {
    alignItems: 'center',
  },
  imagePreviewWrapper: {
    position: 'relative',
  },
  imagePreview: {
    width: 150,
    height: 150,
    borderRadius: BorderRadius.xl,
    borderWidth: 2,
    borderColor: Colors.primaryLight,
  },
  uploadOverlay: {
    position: 'absolute',
    top: 0,
    left: 0,
    right: 0,
    bottom: 0,
    backgroundColor: 'rgba(0,0,0,0.5)',
    borderRadius: BorderRadius.xl,
    justifyContent: 'center',
    alignItems: 'center',
  },
  uploadProgressText: {
    color: '#fff',
    marginTop: Spacing.sm,
    fontSize: FontSize.md,
  },
  removeImageButton: {
    position: 'absolute',
    top: -8,
    right: -8,
    width: 28,
    height: 28,
    borderRadius: 14,
    backgroundColor: Colors.error,
    justifyContent: 'center',
    alignItems: 'center',
    elevation: 3,
    shadowColor: '#000',
    shadowOffset: {width: 0, height: 2},
    shadowOpacity: 0.25,
    shadowRadius: 4,
  },
  imageUploadPlaceholder: {
    width: 150,
    height: 150,
    borderRadius: BorderRadius.xl,
    borderWidth: 2,
    borderStyle: 'dashed',
    borderColor: Colors.primaryLight,
    justifyContent: 'center',
    alignItems: 'center',
    backgroundColor: Colors.bgSecondary,
  },
  uploadPlaceholderText: {
    fontSize: FontSize.sm,
    color: Colors.textSecondary,
    marginTop: Spacing.sm,
  },
  uploadHintText: {
    fontSize: FontSize.xs,
    color: Colors.textTertiary,
    marginTop: Spacing.xs,
  },
  uploadingContainer: {
    alignItems: 'center',
  },
  uploadingText: {
    fontSize: FontSize.sm,
    color: Colors.primary,
    marginTop: Spacing.sm,
  },
  progressBarContainer: {
    width: 120,
    height: 6,
    backgroundColor: Colors.bgSecondary,
    borderRadius: 3,
    marginTop: Spacing.sm,
    overflow: 'hidden',
  },
  progressBar: {
    height: '100%',
    backgroundColor: Colors.primary,
    borderRadius: 3,
  },
  progressPercent: {
    fontSize: FontSize.xs,
    color: Colors.textSecondary,
    marginTop: Spacing.xs,
  },

  // 通用区块样式
  section: {
    backgroundColor: '#fff',
    marginHorizontal: Spacing.lg,
    marginTop: Spacing.lg,
    borderRadius: BorderRadius.xl,
    padding: Spacing.xxl,
    elevation: 2,
    shadowColor: '#000',
    shadowOffset: {width: 0, height: 2},
    shadowOpacity: 0.06,
    shadowRadius: 4,
  },
  sectionTitle: {
    fontSize: FontSize.lg,
    fontWeight: '700',
    color: Colors.textPrimary,
    marginBottom: Spacing.xl,
    paddingBottom: Spacing.md,
    borderBottomWidth: 2,
    borderBottomColor: Colors.primaryLight,
  },

  // 手机号智能查询样式
  phoneInputWrapper: {
    position: 'relative',
  },
  searchingIndicator: {
    position: 'absolute',
    right: 10,
    top: 35,
    flexDirection: 'row',
    alignItems: 'center',
    backgroundColor: '#fff',
    paddingHorizontal: Spacing.sm,
    paddingVertical: Spacing.xs,
    borderRadius: BorderRadius.md,
    elevation: 2,
    shadowColor: '#000',
    shadowOffset: {width: 0, height: 1},
    shadowOpacity: 0.1,
    shadowRadius: 2,
  },
  searchingText: {
    fontSize: FontSize.xs,
    color: Colors.primary,
    marginLeft: Spacing.xs,
  },
  searchResultCard: {
    flexDirection: 'row',
    alignItems: 'center',
    backgroundColor: Colors.primaryLight + '20',
    padding: Spacing.md,
    borderRadius: BorderRadius.lg,
    marginTop: Spacing.sm,
    borderLeftWidth: 4,
    borderLeftColor: Colors.primary,
  },
  searchResultContent: {
    marginLeft: Spacing.sm,
    flex: 1,
  },
  searchResultCompany: {
    fontSize: FontSize.md,
    fontWeight: '600',
    color: Colors.textPrimary,
  },
  searchResultContact: {
    fontSize: FontSize.sm,
    color: Colors.textSecondary,
    marginTop: 2,
  },

  // 城市选择器样式
  citySelector: {
    flexDirection: 'row',
    alignItems: 'center',
    justifyContent: 'space-between',
    paddingVertical: Spacing.md,
    borderBottomWidth: 1,
    borderBottomColor: Colors.border,
    marginBottom: Spacing.lg,
  },
  citySelectorLeft: {
    flexDirection: 'row',
    alignItems: 'center',
    flex: 1,
  },
  cityLabelContainer: {
    marginLeft: Spacing.md,
    flex: 1,
  },
  cityLabel: {
    fontSize: FontSize.sm,
    color: Colors.textSecondary,
    marginBottom: 4,
  },
  cityValue: {
    fontSize: FontSize.md,
    color: Colors.textPrimary,
  },
  cityPlaceholder: {
    color: Colors.textTertiary,
  },

  // Modal 样式
  modalOverlay: {
    flex: 1,
    backgroundColor: 'rgba(0,0,0,0.5)',
    justifyContent: 'flex-end',
  },
  modalContent: {
    backgroundColor: '#fff',
    borderTopLeftRadius: BorderRadius.xxl,
    borderTopRightRadius: BorderRadius.xxl,
    maxHeight: '70%',
  },
  modalHeader: {
    flexDirection: 'row',
    alignItems: 'center',
    justifyContent: 'space-between',
    paddingVertical: Spacing.lg,
    paddingHorizontal: Spacing.xxl,
    borderBottomWidth: 1,
    borderBottomColor: Colors.border,
  },
  modalCancelBtn: {
    padding: Spacing.sm,
  },
  modalCancelText: {
    fontSize: FontSize.md,
    color: Colors.textSecondary,
  },
  modalTitle: {
    fontSize: FontSize.lg,
    fontWeight: '600',
    color: Colors.textPrimary,
  },
  modalPlaceholder: {
    width: 50,
  },
  addressPath: {
    flexDirection: 'row',
    alignItems: 'center',
    paddingVertical: Spacing.md,
    paddingHorizontal: Spacing.xxl,
    backgroundColor: Colors.bgSecondary,
  },
  addressPathItem: {
    fontSize: FontSize.md,
    color: Colors.textSecondary,
    paddingVertical: Spacing.xs,
    paddingHorizontal: Spacing.sm,
  },
  addressPathActive: {
    color: Colors.primary,
    fontWeight: '600',
  },
  addressPathFilled: {
    color: Colors.textPrimary,
  },
  addressPathSeparator: {
    color: Colors.textTertiary,
    marginHorizontal: Spacing.xs,
  },
  pickerList: {
    maxHeight: 400,
  },
  pickerItem: {
    flexDirection: 'row',
    alignItems: 'center',
    justifyContent: 'space-between',
    paddingVertical: Spacing.lg,
    paddingHorizontal: Spacing.xxl,
    borderBottomWidth: 1,
    borderBottomColor: Colors.border,
  },
  pickerItemSelected: {
    backgroundColor: Colors.primaryLight + '15',
  },
  pickerItemText: {
    fontSize: FontSize.md,
    color: Colors.textPrimary,
  },
  pickerItemTextSelected: {
    color: Colors.primary,
    fontWeight: '600',
  },

  // 折叠区域样式
  collapseHeader: {
    flexDirection: 'row',
    alignItems: 'center',
    justifyContent: 'space-between',
    marginBottom: 0,
  },
  collapseContent: {
    marginTop: Spacing.lg,
  },

  // 提交按钮区域
  submitContainer: {
    paddingHorizontal: Spacing.lg,
    paddingTop: Spacing.xl,
  },
  draftBtn: {
    marginTop: Spacing.md,
  },
  loadingOverlay: {
    ...StyleSheet.absoluteFillObject,
    backgroundColor: 'rgba(255,255,255,0.8)',
    justifyContent: 'center',
    alignItems: 'center',
  },
});

export default CreateCustomerScreen;
