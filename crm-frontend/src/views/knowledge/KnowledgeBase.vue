<template>
  <div class="knowledge-container">
    <el-card class="header-card">
      <div class="header-actions">
        <div class="title-section">
          <h2>📚 产品知识库</h2>
          <p class="subtitle">产品手册、销售技巧、常见问题解答</p>
        </div>
        <div class="action-buttons">
          <el-button type="primary" @click="showCreateDialog">
            <el-icon><Plus /></el-icon> 新建文章
          </el-button>
        </div>
      </div>
    </el-card>

    <el-row :gutter="20">
      <el-col :span="4">
        <el-card class="category-card">
          <template #header>
            <span>文章分类</span>
          </template>
          <el-menu :default-active="activeCategory" @select="handleCategorySelect">
            <el-menu-item index="">
              <el-icon><Document /></el-icon>
              <span>全部文章</span>
            </el-menu-item>
            <el-menu-item index="product_faq">
              <el-icon><QuestionFilled /></el-icon>
              <span>产品FAQ</span>
            </el-menu-item>
            <el-menu-item index="sales_tips">
              <el-icon><TrendCharts /></el-icon>
              <span>销售技巧</span>
            </el-menu-item>
            <el-menu-item index="case_study">
              <el-icon><Briefcase /></el-icon>
              <span>案例分析</span>
            </el-menu-item>
            <el-menu-item index="article">
              <el-icon><Document /></el-icon>
              <span>知识文章</span>
            </el-menu-item>
          </el-menu>
        </el-card>
      </el-col>

      <el-col :span="20">
        <el-card class="content-card">
          <div class="search-bar">
            <el-input v-model="searchKeyword" placeholder="搜索文章标题/内容" style="width: 300px" clearable @keyup.enter="handleSearch">
              <template #prefix><el-icon><Search /></el-icon></template>
            </el-input>
            <el-button type="primary" @click="handleSearch">
              <el-icon><Search /></el-icon>搜索
            </el-button>
          </div>

          <div v-if="featuredArticles.length > 0 && !searchKeyword" class="featured-section">
            <h3>⭐ 推荐文章</h3>
            <el-row :gutter="20">
              <el-col :span="8" v-for="article in featuredArticles" :key="article.id">
                <div class="featured-card" @click="viewArticle(article)">
                  <div class="featured-title">{{ article.title }}</div>
                  <div class="featured-summary">{{ article.summary || '暂无摘要' }}</div>
                  <div class="featured-meta">
                    <span><el-icon><View /></el-icon> {{ article.view_count }}</span>
                    <span><el-icon><Star /></el-icon> {{ article.like_count }}</span>
                    <span>{{ formatDate(article.create_time) }}</span>
                  </div>
                </div>
              </el-col>
            </el-row>
          </div>

          <div class="article-list">
            <h3>{{ searchKeyword ? '搜索结果' : '最新文章' }}</h3>
            <div v-if="articleList.length === 0" class="empty-state">
              <el-empty description="暂无文章" />
            </div>
            <div v-else class="article-item" v-for="article in articleList" :key="article.id" @click="viewArticle(article)">
              <div class="article-header">
                <el-tag size="small" :type="getTypeTagType(article.article_type)">
                  {{ getTypeText(article.article_type) }}
                </el-tag>
                <h4 class="article-title">{{ article.title }}</h4>
                <el-tag v-if="article.is_top" type="warning" size="small">置顶</el-tag>
              </div>
              <div class="article-summary">{{ article.summary || '暂无摘要' }}</div>
              <div class="article-footer">
                <span class="article-author">{{ article.author_name || '未知作者' }}</span>
                <span class="article-date">{{ formatDate(article.create_time) }}</span>
                <span class="article-stats">
                  <el-icon><View /></el-icon> {{ article.view_count }}
                  <el-icon style="margin-left: 10px"><Star /></el-icon> {{ article.like_count }}
                </span>
              </div>
            </div>
          </div>

          <el-pagination
            v-model:current-page="pagination.page"
            v-model:page-size="pagination.size"
            :total="pagination.total"
            :page-sizes="[10, 20, 50]"
            layout="total, sizes, prev, pager, next"
            @current-change="loadArticles"
            @size-change="loadArticles"
            style="margin-top: 20px; justify-content: flex-end"
          />
        </el-card>
      </el-col>
    </el-row>

    <el-dialog v-model="createDialogVisible" :title="isEdit ? '编辑文章' : '新建文章'" width="800px" destroy-on-close>
      <el-form :model="articleForm" :rules="formRules" ref="formRef" label-width="100px">
        <el-form-item label="文章标题" prop="title">
          <el-input v-model="articleForm.title" placeholder="请输入文章标题" />
        </el-form-item>
        <el-row :gutter="20">
          <el-col :span="12">
            <el-form-item label="文章类型">
              <el-select v-model="articleForm.article_type" style="width: 100%">
                <el-option label="知识文章" value="article" />
                <el-option label="产品FAQ" value="product_faq" />
                <el-option label="销售技巧" value="sales_tips" />
                <el-option label="案例分析" value="case_study" />
              </el-select>
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="分类">
              <el-select v-model="articleForm.category" allow-create filterable style="width: 100%">
                <el-option v-for="c in categoryOptions" :key="c" :label="c" :value="c" />
              </el-select>
            </el-form-item>
          </el-col>
        </el-row>
        <el-form-item label="文章摘要">
          <el-input v-model="articleForm.summary" type="textarea" :rows="2" placeholder="请输入文章摘要" />
        </el-form-item>
        <el-form-item label="文章内容" prop="content">
          <el-input v-model="articleForm.content" type="textarea" :rows="10" placeholder="请输入文章内容（支持富文本）" />
        </el-form-item>
        <el-row :gutter="20">
          <el-col :span="12">
            <el-form-item label="标签">
              <el-input v-model="articleForm.tags" placeholder="多个标签用逗号分隔" />
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="发布状态">
              <el-radio-group v-model="articleForm.is_published">
                <el-radio :label="1">立即发布</el-radio>
                <el-radio :label="0">存为草稿</el-radio>
              </el-radio-group>
            </el-form-item>
          </el-col>
        </el-row>
      </el-form>
      <template #footer>
        <el-button @click="createDialogVisible = false">取消</el-button>
        <el-button type="primary" @click="handleSubmit" :loading="submitLoading">保存</el-button>
      </template>
    </el-dialog>

    <el-dialog v-model="detailDialogVisible" title="文章详情" width="900px" destroy-on-close>
      <template v-if="currentArticle">
        <div class="article-detail">
          <h2 class="detail-title">{{ currentArticle.title }}</h2>
          <div class="detail-meta">
            <span>作者: {{ currentArticle.author_name }}</span>
            <span>发布时间: {{ formatDate(currentArticle.create_time) }}</span>
            <span>浏览: {{ currentArticle.view_count }}</span>
            <span>点赞: {{ currentArticle.like_count }}</span>
          </div>
          <div class="detail-tags">
            <el-tag size="small" :type="getTypeTagType(currentArticle.article_type)">
              {{ getTypeText(currentArticle.article_type) }}
            </el-tag>
            <el-tag v-for="tag in (currentArticle.tags || '').split(',')" :key="tag" size="small" v-if="tag">
              {{ tag }}
            </el-tag>
          </div>
          <el-divider />
          <div class="detail-content">{{ currentArticle.content }}</div>

          <div class="detail-actions">
            <el-button type="primary" @click="handleLike">
              <el-icon><Star /></el-icon> 点赞 ({{ currentArticle.like_count }})
            </el-button>
          </div>
        </div>
      </template>
    </el-dialog>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive, onMounted } from 'vue'
import { ElMessage } from 'element-plus'
import { Plus, Search, Document, QuestionFilled, TrendCharts, Briefcase, View, Star } from '@element-plus/icons-vue'
import request from '@/api/request'

const activeCategory = ref('')
const searchKeyword = ref('')
const articleList = ref([])
const featuredArticles = ref([])
const categoryOptions = ref(['产品介绍', '使用教程', '常见问题', '销售指南', '客户案例'])

const pagination = reactive({ page: 1, size: 10, total: 0 })
const createDialogVisible = ref(false)
const detailDialogVisible = ref(false)
const isEdit = ref(false)
const submitLoading = ref(false)
const formRef = ref()
const currentArticle = ref(null)

const articleForm = reactive({
  id: null,
  title: '',
  content: '',
  summary: '',
  category: '',
  tags: '',
  article_type: 'article',
  is_published: 1
})

const formRules = {
  title: [{ required: true, message: '请输入文章标题', trigger: 'blur' }],
  content: [{ required: true, message: '请输入文章内容', trigger: 'blur' }]
}

const getTypeText = (type) => {
  const map = { article: '知识文章', product_faq: '产品FAQ', sales_tips: '销售技巧', case_study: '案例分析' }
  return map[type] || type
}

const getTypeTagType = (type) => {
  const map = { article: '', product_faq: 'success', sales_tips: 'warning', case_study: 'info' }
  return map[type] || ''
}

const formatDate = (dateStr) => {
  if (!dateStr) return '-'
  const d = new Date(dateStr)
  return d.toLocaleDateString('zh-CN')
}

const loadArticles = async () => {
  try {
    const params = {
      page: pagination.page,
      size: pagination.size,
      article_type: activeCategory.value || undefined,
      keyword: searchKeyword.value || undefined
    }
    const res = await request.get('/knowledge/article/list', { params })
    articleList.value = res.data?.items || []
    pagination.total = res.data?.total || 0
  } catch (e) { console.error(e) }
}

const loadFeatured = async () => {
  try {
    const res = await request.get('/knowledge/featured', { params: { limit: 3 } })
    featuredArticles.value = res.data || []
  } catch (e) { console.error(e) }
}

const handleCategorySelect = (index) => {
  activeCategory.value = index
  pagination.page = 1
  loadArticles()
}

const handleSearch = () => {
  pagination.page = 1
  loadArticles()
}

const viewArticle = async (article) => {
  try {
    const res = await request.get('/knowledge/article/' + article.id)
    currentArticle.value = res.data
    detailDialogVisible.value = true
    loadArticles()
    loadFeatured()
  } catch (e) { ElMessage.error('加载失败') }
}

const showCreateDialog = () => {
  isEdit.value = false
  Object.assign(articleForm, {
    id: null, title: '', content: '', summary: '', category: '', tags: '', article_type: 'article', is_published: 1
  })
  createDialogVisible.value = true
}

const handleSubmit = async () => {
  if (!formRef.value) return
  await formRef.value.validate(async (valid) => {
    if (!valid) return
    submitLoading.value = true
    try {
      if (isEdit.value) {
        await request.put('/knowledge/article/' + articleForm.id, articleForm)
        ElMessage.success('更新成功')
      } else {
        await request.post('/knowledge/article', articleForm)
        ElMessage.success('创建成功')
      }
      createDialogVisible.value = false
      loadArticles()
      loadFeatured()
    } catch (e) { ElMessage.error('保存失败') }
    finally { submitLoading.value = false }
  })
}

const handleLike = async () => {
  try {
    await request.post('/knowledge/article/' + currentArticle.value.id + '/like')
    currentArticle.value.like_count = (currentArticle.value.like_count || 0) + 1
    loadFeatured()
  } catch (e) { ElMessage.error('点赞失败') }
}

onMounted(() => { loadArticles(); loadFeatured() })
</script>

<style scoped>
.knowledge-container {
  padding: 12px;
  background-color: #f5f7fa;
  min-height: 100vh;
}

.header-card { margin-bottom: 12px; }

.header-actions {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.title-section h2 {
  margin: 0 0 3px 0;
  font-size: 18px;
  color: #303133;
}

.subtitle { margin: 0; color: #909399; font-size: 12px; }

.category-card { height: fit-content; }

.search-bar {
  display: flex;
  gap: 8px;
  margin-bottom: 12px;
}

.featured-section, .article-list {
  margin-bottom: 20px;
}

.featured-section h3, .article-list h3 {
  margin: 0 0 10px 0;
  font-size: 14px;
  color: #303133;
}

.featured-card {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: white;
  padding: 14px;
  border-radius: 8px;
  cursor: pointer;
  transition: transform 0.2s;
  margin-bottom: 12px;
}

.featured-card:hover { transform: translateY(-5px); }

.featured-title {
  font-size: 14px;
  font-weight: bold;
  margin-bottom: 8px;
}

.featured-summary {
  font-size: 12px;
  opacity: 0.9;
  margin-bottom: 12px;
  min-height: 30px;
}

.featured-meta {
  display: flex;
  gap: 12px;
  font-size: 11px;
  opacity: 0.8;
}

.article-item {
  background: white;
  padding: 14px;
  border-radius: 8px;
  margin-bottom: 12px;
  cursor: pointer;
  transition: all 0.2s;
  border: 1px solid #ebeef5;
}

.article-item:hover {
  box-shadow: 0 4px 12px rgba(0,0,0,0.1);
  border-color: #409eff;
}

.article-header {
  display: flex;
  align-items: center;
  gap: 8px;
  margin-bottom: 8px;
}

.article-title {
  margin: 0;
  font-size: 14px;
  flex: 1;
}

.article-summary {
  color: #606266;
  font-size: 12px;
  margin-bottom: 12px;
  display: -webkit-box;
  -webkit-line-clamp: 2;
  -webkit-box-orient: vertical;
  overflow: hidden;
}

.article-footer {
  display: flex;
  justify-content: space-between;
  color: #909399;
  font-size: 11px;
}

.article-stats { display: flex; gap: 8px; }

.empty-state { padding: 30px 0; }

.article-detail { padding: 8px; }

.detail-title {
  margin: 0 0 10px 0;
  font-size: 20px;
  color: #303133;
}

.detail-meta {
  display: flex;
  gap: 15px;
  color: #909399;
  font-size: 12px;
  margin-bottom: 12px;
}

.detail-tags { margin-bottom: 15px; }

.detail-content {
  font-size: 13px;
  line-height: 1.8;
  color: #303133;
  min-height: 150px;
}

.detail-actions {
  margin-top: 20px;
  padding-top: 15px;
  border-top: 1px solid #ebeef5;
}
</style>
