<template>
  <div class="competitor-container">
    <el-card>
      <template #header>
        <div class="card-header">
          <span>竞争对手管理</span>
          <el-button type="primary" @click="handleCreate">新增竞争对手</el-button>
        </div>
      </template>

      <el-form :inline="true" class="search-form">
        <el-form-item label="关键词">
          <el-input v-model="searchForm.keyword" placeholder="竞品名称/公司名称" clearable />
        </el-form-item>
        <el-form-item label="分类">
          <el-select v-model="searchForm.category" placeholder="全部" clearable>
            <el-option label="全部" value="" />
            <el-option label="直接竞争" value="直接竞争" />
            <el-option label="间接竞争" value="间接竞争" />
            <el-option label="潜在竞争" value="潜在竞争" />
          </el-select>
        </el-form-item>
        <el-form-item label="状态">
          <el-select v-model="searchForm.status" placeholder="全部" clearable>
            <el-option label="全部" value="" />
            <el-option label="活跃" value="active" />
            <el-option label="停用" value="inactive" />
          </el-select>
        </el-form-item>
        <el-form-item>
          <el-button type="primary" @click="fetchData">搜索</el-button>
          <el-button @click="resetSearch">重置</el-button>
        </el-form-item>
      </el-form>

      <el-table :data="tableData" v-loading="loading" border style="width: 100%">
        <el-table-column prop="id" label="ID" width="70" />
        <el-table-column prop="name" label="竞品名称" width="180" show-overflow-tooltip />
        <el-table-column prop="company" label="所属公司" width="180" show-overflow-tooltip />
        <el-table-column prop="category" label="分类" width="100">
          <template #default="scope">
            <el-tag :type="getCategoryType(scope.row.category)">{{ scope.row.category || '未分类' }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="target_market" label="目标市场" width="150" show-overflow-tooltip />
        <el-table-column prop="pricing" label="定价策略" width="120" show-overflow-tooltip />
        <el-table-column prop="market_share" label="市场份额" width="100" />
        <el-table-column prop="website" label="官网" width="150">
          <template #default="scope">
            <a v-if="scope.row.website" :href="scope.row.website" target="_blank" style="color: #409eff; text-decoration: none;">
              {{ scope.row.website }}
            </a>
            <span v-else>-</span>
          </template>
        </el-table-column>
        <el-table-column prop="status" label="状态" width="80">
          <template #default="scope">
            <el-tag :type="scope.row.status === 'active' ? 'success' : 'info'">
              {{ scope.row.status === 'active' ? '活跃' : '停用' }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="create_time" label="创建时间" width="160">
          <template #default="scope">{{ formatTime(scope.row.create_time) }}</template>
        </el-table-column>
        <el-table-column label="操作" width="220" fixed="right">
          <template #default="scope">
            <el-button size="small" type="primary" @click="handleEdit(scope.row)">编辑</el-button>
            <el-button size="small" :type="scope.row.status === 'active' ? 'warning' : 'success'" @click="toggleStatus(scope.row)">
              {{ scope.row.status === 'active' ? '停用' : '启用' }}
            </el-button>
            <el-button size="small" type="danger" @click="handleDelete(scope.row)">删除</el-button>
          </template>
        </el-table-column>
      </el-table>

      <div class="pagination-wrapper">
        <el-pagination
          background
          @current-change="handlePageChange"
          :current-page="currentPage"
          :page-size="pageSize"
          layout="total, prev, pager, next, jumper"
          :total="total"
        />
      </div>
    </el-card>

    <!-- 新增/编辑对话框 -->
    <el-dialog
      v-model="dialogVisible"
      :title="editingId ? '编辑竞争对手' : '新增竞争对手'"
      width="700px"
      :close-on-click-modal="false"
    >
      <el-form
        ref="formRef"
        :model="formData"
        :rules="formRules"
        label-width="120px"
        label-position="right"
      >
        <el-row :gutter="20">
          <el-col :span="12">
            <el-form-item label="竞品名称" prop="name">
              <el-input v-model="formData.name" placeholder="请输入竞品名称" />
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="所属公司" prop="company">
              <el-input v-model="formData.company" placeholder="请输入公司名称" />
            </el-form-item>
          </el-col>
        </el-row>

        <el-row :gutter="20">
          <el-col :span="12">
            <el-form-item label="分类" prop="category">
              <el-select v-model="formData.category" placeholder="请选择分类" style="width: 100%;">
                <el-option label="直接竞争" value="直接竞争" />
                <el-option label="间接竞争" value="间接竞争" />
                <el-option label="潜在竞争" value="潜在竞争" />
              </el-select>
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="目标市场" prop="target_market">
              <el-input v-model="formData.target_market" placeholder="如：中小企业、政府等" />
            </el-form-item>
          </el-col>
        </el-row>

        <el-row :gutter="20">
          <el-col :span="12">
            <el-form-item label="定价策略" prop="pricing">
              <el-select v-model="formData.pricing" placeholder="请选择定价策略" style="width: 100%;">
                <el-option label="高端定位" value="高端定位" />
                <el-option label="中端定位" value="中端定位" />
                <el-option label="低端定位" value="低端定位" />
                <el-option label="免费策略" value="免费策略" />
              </el-select>
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="市场份额" prop="market_share">
              <el-input v-model="formData.market_share" placeholder="如：30%、领先等" />
            </el-form-item>
          </el-col>
        </el-row>

        <el-form-item label="官方网站" prop="website">
          <el-input v-model="formData.website" placeholder="https://example.com" />
        </el-form-item>

        <el-form-item label="产品描述" prop="description">
          <el-input
            v-model="formData.description"
            type="textarea"
            :rows="3"
            placeholder="简要描述竞品的主要产品或服务"
          />
        </el-form-item>

        <el-row :gutter="20">
          <el-col :span="12">
            <el-form-item label="竞争优势" prop="strengths">
              <el-input
                v-model="formData.strengths"
                type="textarea"
                :rows="3"
                placeholder="竞品的主要优势"
              />
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="竞争劣势" prop="weaknesses">
              <el-input
                v-model="formData.weaknesses"
                type="textarea"
                :rows="3"
                placeholder="竞品的主要劣势"
              />
            </el-form-item>
          </el-col>
        </el-row>

        <el-form-item label="状态" prop="status">
          <el-radio-group v-model="formData.status">
            <el-radio label="active">活跃</el-radio>
            <el-radio label="inactive">停用</el-radio>
          </el-radio-group>
        </el-form-item>
      </el-form>

      <template #footer>
        <el-button @click="dialogVisible = false">取消</el-button>
        <el-button type="primary" :loading="submitLoading" @click="handleSubmit">确定</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { getCompetitorList, createCompetitor, updateCompetitor, deleteCompetitor } from '@/api/competitor'
import dayjs from 'dayjs'

const loading = ref(false)
const submitLoading = ref(false)
const dialogVisible = ref(false)
const editingId = ref(null)
const tableData = ref([])
const currentPage = ref(1)
const pageSize = ref(20)
const total = ref(0)
const formRef = ref(null)

const searchForm = reactive({
  keyword: '',
  category: '',
  status: ''
})

const formData = reactive({
  name: '',
  company: '',
  website: '',
  description: '',
  category: '',
  target_market: '',
  pricing: '',
  strengths: '',
  weaknesses: '',
  market_share: '',
  status: 'active'
})

const formRules = {
  name: [
    { required: true, message: '请输入竞品名称', trigger: 'blur' }
  ]
}

const getCategoryType = (category) => {
  const typeMap = {
    '直接竞争': 'danger',
    '间接竞争': 'warning',
    '潜在竞争': 'info'
  }
  return typeMap[category] || ''
}

const formatTime = (time) => {
  return time ? dayjs(time).format('YYYY-MM-DD HH:mm:ss') : '-'
}

const fetchData = async () => {
  loading.value = true
  try {
    const params = {
      page: currentPage.value,
      size: pageSize.value,
      ...searchForm
    }
    
    Object.keys(params).forEach(key => {
      if (params[key] === '' || params[key] === null || params[key] === undefined) {
        delete params[key]
      }
    })

    const res = await getCompetitorList(params)
    if (res.code === 200) {
      tableData.value = res.data.items || []
      total.value = res.data.total || 0
    } else {
      ElMessage.error(res.message || '获取数据失败')
    }
  } catch (error) {
    console.error('获取竞争对手列表失败:', error)
    ElMessage.error('获取数据失败')
  } finally {
    loading.value = false
  }
}

const resetSearch = () => {
  searchForm.keyword = ''
  searchForm.category = ''
  searchForm.status = ''
  currentPage.value = 1
  fetchData()
}

const handlePageChange = (page) => {
  currentPage.value = page
  fetchData()
}

const resetForm = () => {
  editingId.value = null
  formData.name = ''
  formData.company = ''
  formData.website = ''
  formData.description = ''
  formData.category = ''
  formData.target_market = ''
  formData.pricing = ''
  formData.strengths = ''
  formData.weaknesses = ''
  formData.market_share = ''
  formData.status = 'active'
}

const handleCreate = () => {
  resetForm()
  dialogVisible.value = true
}

const handleEdit = (row) => {
  editingId.value = row.id
  formData.name = row.name || ''
  formData.company = row.company || ''
  formData.website = row.website || ''
  formData.description = row.description || ''
  formData.category = row.category || ''
  formData.target_market = row.target_market || ''
  formData.pricing = row.pricing || ''
  formData.strengths = row.strengths || ''
  formData.weaknesses = row.weaknesses || ''
  formData.market_share = row.market_share || ''
  formData.status = row.status || 'active'
  dialogVisible.value = true
}

const handleSubmit = async () => {
  if (!formRef.value) return
  
  try {
    await formRef.value.validate()
  } catch {
    return
  }

  submitLoading.value = true
  try {
    const data = { ...formData }
    
    let res
    if (editingId.value) {
      res = await updateCompetitor(editingId.value, data)
    } else {
      res = await createCompetitor(data)
    }

    if (res.code === 200) {
      ElMessage.success(editingId.value ? '更新成功' : '添加成功')
      dialogVisible.value = false
      fetchData()
    } else {
      ElMessage.error(res.message || '操作失败')
    }
  } catch (error) {
    console.error('操作失败:', error)
    ElMessage.error('操作失败')
  } finally {
    submitLoading.value = false
  }
}

const toggleStatus = async (row) => {
  const newStatus = row.status === 'active' ? 'inactive' : 'active'
  const actionText = newStatus === 'active' ? '启用' : '停用'
  
  try {
    await ElMessageBox.confirm(
      '确定要' + actionText + '该竞争对手吗？',
      '确认操作',
      { confirmButtonText: '确定', cancelButtonText: '取消', type: 'warning' }
    )

    const res = await updateCompetitor(row.id, { status: newStatus })
    if (res.code === 200) {
      ElMessage.success(actionText + '成功')
      fetchData()
    } else {
      ElMessage.error(res.message || (actionText + '失败'))
    }
  } catch (error) {
    if (error !== 'cancel') {
      console.error('切换状态失败:', error)
      ElMessage.error('操作失败')
    }
  }
}

const handleDelete = async (row) => {
  try {
    await ElMessageBox.confirm(
      '确定要删除竞争对手"' + row.name + '"吗？删除后无法恢复。',
      '确认删除',
      { confirmButtonText: '确定', cancelButtonText: '取消', type: 'warning' }
    )

    const res = await deleteCompetitor(row.id)
    if (res.code === 200) {
      ElMessage.success('删除成功')
      fetchData()
    } else {
      ElMessage.error(res.message || '删除失败')
    }
  } catch (error) {
    if (error !== 'cancel') {
      console.error('删除失败:', error)
      ElMessage.error('删除失败')
    }
  }
}

onMounted(() => {
  fetchData()
})
</script>

<style scoped>
.competitor-container {
  padding: 12px;
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.search-form {
  margin-bottom: 12px;
}

.pagination-wrapper {
  margin-top: 12px;
  display: flex;
  justify-content: flex-end;
}
</style>