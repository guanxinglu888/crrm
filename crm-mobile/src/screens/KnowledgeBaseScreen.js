/**
 * 知识库页面
 * 用于查看和管理销售知识库、产品文档等
 */
import React, {useState, useEffect} from 'react';
import {
  View,
  Text,
  StyleSheet,
  FlatList,
  TouchableOpacity,
  RefreshControl,
  TextInput,
  Dimensions,
} from 'react-native';
import {Card, Title, Paragraph, Searchbar, Chip, IconButton, Snackbar} from 'react-native-paper';
import Icon from 'react-native-vector-icons/MaterialIcons';
import api from '../config/api';

const {width: SCREEN_WIDTH} = Dimensions.get('window');

const KnowledgeBaseScreen = ({navigation}) => {
  const [articles, setArticles] = useState([]);
  const [loading, setLoading] = useState(true);
  const [refreshing, setRefreshing] = useState(false);
  const [searchQuery, setSearchQuery] = useState('');
  const [selectedCategory, setSelectedCategory] = useState('all');
  const [snackbarVisible, setSnackbarVisible] = useState(false);
  const [snackbarMessage, setSnackbarMessage] = useState('');

  useEffect(() => {
    fetchArticles();
  }, []);

  const fetchArticles = async () => {
    try {
      setLoading(true);
      const response = await api.get('/knowledge/list', {
        params: {
          page: 1,
          size: 50,
          category: selectedCategory !== 'all' ? selectedCategory : undefined,
          keyword: searchQuery || undefined,
        },
      });

      if (response.data.code === 200) {
        setArticles(response.data.data.items || []);
      } else {
        showError('获取知识库失败');
      }
    } catch (error) {
      console.error('获取知识库失败:', error);
      showError('网络错误');
    } finally {
      setLoading(false);
      setRefreshing(false);
    }
  };

  const onRefresh = () => {
    setRefreshing(true);
    fetchArticles();
  };

  const showError = (message) => {
    setSnackbarMessage(message);
    setSnackbarVisible(true);
  };

  const categories = [
    {key: 'all', label: '全部'},
    {key: 'product', label: '产品资料'},
    {key: 'sales', label: '销售技巧'},
    {key: 'case', label: '成功案例'},
    {key: 'faq', label: '常见问题'},
    {key: 'policy', label: '公司政策'},
    {key: 'training', label: '培训资料'},
  ];

  const getCategoryColor = (category) => {
    const colorMap = {
      product: '#409eff',
      sales: '#67c23a',
      case: '#e6a23c',
      faq: '#f56c6c',
      policy: '#909399',
      training: '#b37feb',
    };
    return colorMap[category] || '#909399';
  };

  const getCategoryLabel = (category) => {
    const cat = categories.find((c) => c.key === category);
    return cat ? cat.label : category;
  };

  const renderArticleItem = ({item}) => (
    <TouchableOpacity
      onPress={() => navigation.navigate('KnowledgeDetail', {articleId: item.id})}>
      <Card style={styles.card}>
        <Card.Content>
          <View style={styles.headerRow}>
            <Title style={styles.title} numberOfLines={2}>
              {item.title}
            </Title>
          </View>

          <Paragraph style={styles.summary} numberOfLines={3}>
            {item.content ? item.content.replace(/<[^>]*>/g, '').substring(0, 150) + '...' : '暂无内容'}
          </Paragraph>

          <View style={styles.footerRow}>
            <Chip
              compact
              style={[styles.categoryChip, {backgroundColor: getCategoryColor(item.category) + '20'}]}
              textStyle={{color: getCategoryColor(item.category)}}
              onPress={() => {}}>
              {getCategoryLabel(item.category)}
            </Chip>

            <View style={styles.metaInfo}>
              <Icon name="visibility" size={14} color="#909399" />
              <Text style={styles.metaText}>{item.view_count || 0}</Text>

              <Icon name="person" size={14} color="#909399" style={{marginLeft: 10}} />
              <Text style={styles.metaText} numberOfLines={1}>
                {item.author_name || '系统'}
              </Text>
            </View>
          </View>

          {item.create_time && (
            <Text style={styles.dateText}>
              发布于: {new Date(item.create_time).toLocaleDateString()}
            </Text>
          )}
        </Card.Content>
      </Card>
    </TouchableOpacity>
  );

  const renderEmpty = () => (
    <View style={styles.emptyContainer}>
      <Icon name="library-books" size={80} color="#dcdfe6" />
      <Text style={styles.emptyText}>暂无知识文章</Text>
      <Text style={styles.emptySubText}>知识库正在建设中...</Text>
    </View>
  );

  return (
    <View style={styles.container}>
      {/* 搜索栏 */}
      <Searchbar
        placeholder="搜索知识库..."
        value={searchQuery}
        onChangeText={setSearchQuery}
        onSubmitEditing={fetchArticles}
        style={styles.searchBar}
        icon={() => <Icon name="search" size={24} color="#409eff" />}
        clearIcon={() => <Icon name="close" size={24} color="#909399" />}
      />

      {/* 分类筛选 */}
      <ScrollView
        horizontal
        showsHorizontalScrollIndicator={false}
        style={styles.categoryContainer}
        contentContainerStyle={styles.categoryContent}>
        {categories.map((cat) => (
          <TouchableOpacity
            key={cat.key}
            onPress={() => {
              setSelectedCategory(cat.key);
              setTimeout(fetchArticles, 100);
            }}
            style={[
              styles.categoryButton,
              selectedCategory === cat.key && styles.categoryButtonActive,
            ]}>
            <Text
              style={[
                styles.categoryButtonText,
                selectedCategory === cat.key && styles.categoryButtonTextActive,
              ]}>
              {cat.label}
            </Text>
          </TouchableOpacity>
        ))}
      </ScrollView>

      {/* 文章列表 */}
      <FlatList
        data={articles}
        renderItem={renderArticleItem}
        keyExtractor={(item) => item.id.toString()}
        contentContainerStyle={articles.length === 0 && styles.listContent}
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
  categoryContainer: {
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
    marginBottom: 5,
  },
  title: {
    fontSize: 16,
    fontWeight: 'bold',
    lineHeight: 22,
  },
  summary: {
    color: '#606266',
    fontSize: 13,
    lineHeight: 19,
    marginBottom: 12,
  },
  footerRow: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'center',
    marginBottom: 8,
  },
  categoryChip: {
    height: 24,
  },
  metaInfo: {
    flexDirection: 'row',
    alignItems: 'center',
  },
  metaText: {
    marginLeft: 4,
    fontSize: 12,
    color: '#909399',
  },
  dateText: {
    fontSize: 11,
    color: '#c0c4cc',
    fontStyle: 'italic',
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

export default KnowledgeBaseScreen;