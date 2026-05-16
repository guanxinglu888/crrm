/**
 * 产品管理页面
 * 用于查看和管理产品信息、库存等
 */
import React, {useState, useEffect} from 'react';
import {
  View,
  Text,
  StyleSheet,
  FlatList,
  TouchableOpacity,
  RefreshControl,
  Image,
} from 'react-native';
import {Card, Title, Paragraph, Searchbar, Chip, Badge, Snackbar} from 'react-native-paper';
import Icon from 'react-native-vector-icons/MaterialIcons';
import api from '../config/api';

const ProductListScreen = ({navigation}) => {
  const [products, setProducts] = useState([]);
  const [loading, setLoading] = useState(true);
  const [refreshing, setRefreshing] = useState(false);
  const [searchQuery, setSearchQuery] = useState('');
  const [selectedCategory, setSelectedCategory] = useState('all');
  const [snackbarVisible, setSnackbarVisible] = useState(false);
  const [snackbarMessage, setSnackbarMessage] = useState('');

  useEffect(() => {
    fetchProducts();
  }, []);

  const fetchProducts = async () => {
    try {
      setLoading(true);
      const response = await api.get('/product/list', {
        params: {
          page: 1,
          size: 50,
          category: selectedCategory !== 'all' ? selectedCategory : undefined,
          keyword: searchQuery || undefined,
        },
      });

      if (response.data.code === 200) {
        setProducts(response.data.data.items || []);
      } else {
        showError('获取产品列表失败');
      }
    } catch (error) {
      console.error('获取产品列表失败:', error);
      showError('网络错误');
    } finally {
      setLoading(false);
      setRefreshing(false);
    }
  };

  const onRefresh = () => {
    setRefreshing(true);
    fetchProducts();
  };

  const showError = (message) => {
    setSnackbarMessage(message);
    setSnackbarVisible(true);
  };

  const categories = [
    {key: 'all', label: '全部'},
    {key: '软件', label: '软件'},
    {key: '硬件', label: '硬件'},
    {key: '服务', label: '服务'},
  ];

  const getCategoryColor = (category) => {
    switch (category) {
      case '软件':
        return '#409eff';
      case '硬件':
        return '#67c23a';
      case '服务':
        return '#e6a23c';
      default:
        return '#909399';
    }
  };

  const formatAmount = (amount) => {
    if (!amount && amount !== 0) return '0.00';
    return Number(amount).toLocaleString('zh-CN', {
      minimumFractionDigits: 2,
      maximumFractionDigits: 2,
    });
  };

  const getStockStatus = (stock) => {
    if (stock <= 0) return {color: '#f56c6c', text: '缺货'};
    if (stock < 10) return {color: '#e6a23c', text: '库存紧张'};
    if (stock < 50) return {color: '#409eff', text: '库存正常'};
    return {color: '#67c23a', text: '库存充足'};
  };

  const renderProductItem = ({item}) => {
    const stockStatus = getStockStatus(item.stock_quantity || 0);

    return (
      <TouchableOpacity onPress={() => navigation.navigate('ProductDetail', {productId: item.id})}>
        <Card style={styles.card}>
          <Card.Content>
            <View style={styles.headerRow}>
              <View style={styles.productInfo}>
                <Title style={styles.productName} numberOfLines={1}>
                  {item.name}
                </Title>
                <Paragraph style={styles.productCode}>{item.product_code}</Paragraph>
              </View>

              <Chip
                compact
                style={[styles.categoryChip, {backgroundColor: getCategoryColor(item.category) + '20'}]}
                textStyle={{color: getCategoryColor(item.category)}}
                onPress={() => {}}>
                {item.category || '未分类'}
              </Chip>
            </View>

            {item.specification && (
              <Text style={styles.specification}>规格: {item.specification}</Text>
            )}

            <View style={styles.priceRow}>
              <View style={styles.priceItem}>
                <Text style={styles.priceLabel}>成本价</Text>
                <Text style={styles.costPrice}>¥{formatAmount(item.cost_price)}</Text>
              </View>

              <View style={styles.priceItem}>
                <Text style={styles.priceLabel}>销售价</Text>
                <Text style={styles.salePrice}>¥{formatAmount(item.sale_price)}</Text>
              </View>

              <View style={styles.priceItem}>
                <Text style={styles.priceLabel}>库存</Text>
                <View style={[styles.stockBadge, {backgroundColor: stockStatus.color + '20'}]}>
                  <Text style={[styles.stockText, {color: stockStatus.color}]}>
                    {item.stock_quantity || 0}
                  </Text>
                </View>
              </View>
            </View>

            <View style={styles.footerRow}>
              <Badge
                size={20}
                style={[
                  styles.statusBadge,
                  {backgroundColor: item.status === 1 ? '#67c23a' : '#909399'},
                ]}>
                {item.status === 1 ? '在售' : '停售'}
              </Badge>

              <Text style={styles.unit}>单位: {item.unit || '-'}</Text>
            </View>
          </Card.Content>
        </Card>
      </TouchableOpacity>
    );
  };

  const renderEmpty = () => (
    <View style={styles.emptyContainer}>
      <Icon name="inventory-2" size={80} color="#dcdfe6" />
      <Text style={styles.emptyText}>暂无产品信息</Text>
      <Text style={styles.emptySubText}>请联系管理员添加产品</Text>
    </View>
  );

  return (
    <View style={styles.container}>
      {/* 搜索栏 */}
      <Searchbar
        placeholder="搜索产品..."
        value={searchQuery}
        onChangeText={setSearchQuery}
        onSubmitEditing={fetchProducts}
        style={styles.searchBar}
        icon={() => <Icon name="search" size={24} color="#409eff" />}
        clearIcon={() => <Icon name="close" size={24} color="#909399" />}
      />

      {/* 分类筛选 */}
      <FlatList
        horizontal
        showsHorizontalScrollIndicator={false}
        data={categories}
        keyExtractor={(item) => item.key}
        renderItem={({item}) => (
          <TouchableOpacity
            onPress={() => {
              setSelectedCategory(item.key);
              setTimeout(fetchProducts, 100);
            }}
            style={[
              styles.categoryButton,
              selectedCategory === item.key && styles.categoryButtonActive,
            ]}>
            <Text
              style={[
                styles.categoryButtonText,
                selectedCategory === item.key && styles.categoryButtonTextActive,
              ]}>
              {item.label}
            </Text>
          </TouchableOpacity>
        )}
        contentContainerStyle={styles.categoryContent}
        style={styles.categoryList}
      />

      {/* 产品列表 */}
      <FlatList
        data={products}
        renderItem={renderProductItem}
        keyExtractor={(item) => item.id.toString()}
        contentContainerStyle={products.length === 0 && styles.listContent}
        ListEmptyComponent={renderEmpty}
        refreshControl={<RefreshControl refreshing={refreshing} onRefresh={onRefresh />}
      />

      <Snackbar
        visible={snackbarVisible}
        onDismiss={() => setSnackbarVisible(false)}
        duration={3000}
        action={{label: '确定'}}>
        {snackbarMessage}
      </Snackbar>
    </View>
  );
};

const styles = StyleSheet.create({
  container: {
    flex: 1,
    backgroundColor: '#f5f7fa',
  },
  searchBar: {
    margin: 10,
    elevation: 2,
    borderRadius: 25,
  },
  categoryList: {
    maxHeight: 50,
    backgroundColor: '#fff',
    borderBottomWidth: 1,
    borderBottomColor: #ebeef5',
  },
  categoryContent: {
    paddingHorizontal: 10,
    paddingVertical: 8,
  },
  categoryButton: {
    paddingHorizontal: 16,
    paddingVertical: 8,
    borderRadius: 20,
    backgroundColor: '#f5f7fa',
    marginRight: 8,
  },
  categoryButtonActive: {
    backgroundColor: '#409eff',
  },
  categoryButtonText: {
    color: '#606266',
    fontSize: 13,
    fontWeight: '500',
  },
  categoryButtonTextActive: {
    color: '#fff',
  },
  card: {
    marginHorizontal: 10,
    marginVertical: 5,
    borderRadius: 8,
    elevation: 2,
  },
  headerRow: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'flex-start',
    marginBottom: 8,
  },
  productInfo: {
    flex: 1,
    marginRight: 10,
  },
  productName: {
    fontSize: 16,
    fontWeight: 'bold',
    lineHeight: 22,
  },
  productCode: {
    color: '#909399',
    fontSize: 12,
    marginTop: 2,
  },
  categoryChip: {
    height: 24,
  },
  specification: {
    color: '#606266',
    fontSize: 13,
    marginBottom: 12,
  },
  priceRow: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    marginBottom: 12,
    paddingHorizontal: 5,
  },
  priceItem: {
    alignItems: 'center',
  },
  priceLabel: {
    fontSize: 11,
    color: '#909399',
    marginBottom: 4,
  },
  costPrice: {
    fontSize: 14,
    color: '#f56c6c',
    fontWeight: '600',
  },
  salePrice: {
    fontSize: 14,
    color: '#67c23a',
    fontWeight: '600',
  },
  stockBadge: {
    paddingHorizontal: 8,
    paddingVertical: 2,
    borderRadius: 10,
  },
  stockText: {
    fontSize: 13,
    fontWeight: '600',
  },
  footerRow: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'center',
  },
  statusBadge: {},
  unit: {
    color: '#909399',
    fontSize: 12,
  },
  listContent: {
    flexGrow: 1,
  },
  emptyContainer: {
    flex: 1,
    justifyContent: 'center',
    alignItems: 'center',
    paddingTop: 100,
  },
  emptyText: {
    fontSize: 18,
    color: #909399',
    marginTop: 20,
    fontWeight: '500',
  },
  emptySubText: {
    fontSize: 14,
    color: '#c0c4cc',
    marginTop: 8,
  },
});

export default ProductListScreen;