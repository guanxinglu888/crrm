<template>
  <div class="product-container">
    <el-card>
      <template #header>
        <div class="card-header">
          <span>产品信息管理</span>
          <el-button type="primary" @click="showCreateDialog = true">新增产品</el-button>
        </div>
      </template>

      <el-form :inline="true" class="search-form">
        <el-form-item label="产品名称">
          <el-input v-model="searchForm.keyword" placeholder="请输入产品名称" />
        </el-form-item>
        <el-form-item label="产品分类">
          <el-select v-model="searchForm.category" placeholder="全部">
            <el-option label="全部" value="" />
            <el-option label="软件" value="软件" />
            <el-option label="硬件" value="硬件" />
          </el-select>
        </el-form-item>
        <el-form-item label="状态">
          <el-select v-model="searchForm.status" placeholder="全部">
            <el-option label="全部" value="" />
            <el-option label="启用" :value="1" />
            <el-option label="停用" :value="0" />
          </el-select>
        </el-form-item>
        <el-form-item>
          <el-button type="primary" @click="fetchProducts">搜索</el-button>
        </el-form-item>
      </el-form>

      <el-table :data="products" v-loading="loading" style="width: 100%">
        <el-table-column prop="product_code" label="产品编码" width="120" />
        <el-table-column prop="name" label="产品名称" width="200" />
        <el-table-column prop="category" label="分类" width="100">
          <template #default="scope">
            <el-tag :type="scope.row.category === '软件' ? 'success' : 'warning'">{{ scope.row.category }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="specification" label="规格型号" width="150" />
        <el-table-column prop="unit" label="单位" width="80" />
        <el-table-column prop="cost_price" label="成本价" width="100">
          <template #default="scope">¥{{ formatAmount(scope.row.cost_price) }}</template>
        </el-table-column>
        <el-table-column prop="sale_price" label="销售价" width="100">
          <template #default="scope">¥{{ formatAmount(scope.row.sale_price) }}</template>
        </el-table-column>
        <el-table-column prop="stock_quantity" label="库存" width="80" />
        <el-table-column prop="status" label="状态" width="80">
          <template #default="scope">
            <el-tag :type="scope.row.status === 1 ? 'success' : 'info'">{{ scope.row.status === 1 ? '启用' : '停用' }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column label="操作" width="220" fixed="right">
          <template #default="scope">
            <el-button size="small" @click="editProduct(scope.row)">编辑</el-button>
            <el-button size="small" :type="scope.row.status === 1 ? 'warning' : 'success'" @click="toggleStatus(scope.row)">
              {{ scope.row.status === 1 ? '下架' : '上架' }}
            </el-button>
            <el-button size="small" type="danger" @click="deleteProduct(scope.row)">删除</el-button>
          </template>
        </el-table-column>
      </el-table>

      <el-pagination
        class="pagination"
        @current-change="handlePageChange"
        :current-page="currentPage"
        :page-size="pageSize"
        layout="total, prev, pager, next"
        :total="total"
      />
    </el-card>

    <ProductFormDialog
      v-model:visible="showCreateDialog"
      :mode="editingId ? 'edit' : 'create'"
      :editData="editingData"
      @success="onFormSuccess"
    />
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import request from '@/api/request'
import { getProductList, deleteProduct, updateProduct } from '@/api/product'
import { cleanSearchParams } from '@/utils/formCleaner'
import ProductFormDialog from '@/components/product/ProductFormDialog.vue'

const products = ref([])
const loading = ref(false)
const currentPage = ref(1)
const pageSize = ref(20)
const total = ref(0)
const showCreateDialog = ref(false)
const editingId = ref(null)
const editingData = ref<Record<string, any> | null>(null)
const searchForm = ref({ keyword: '', category: '', status: '' })

const formatAmount = (amount) => {
  if (!amount) return '0.00'
  return parseFloat(amount).toLocaleString('zh-CN', { minimumFractionDigits: 2, maximumFractionDigits: 2 })
}

const fetchProducts = async () => {
  loading.value = true
  try {
    const params = cleanSearchParams({ page: currentPage.value, size: pageSize.value, ...searchForm.value })
    const res = await getProductList(params)
    products.value = res.data?.items || []
    total.value = res.data?.total || 0
  } catch (error) {
    ElMessage.error('获取产品列表失败')
  } finally { loading.value = false }
}

const editProduct = (row: Record<string, any>) => {
  editingId.value = row.id
  editingData.value = { ...row }
  showCreateDialog.value = true
}

const onFormSuccess = () => {
  editingId.value = null
  editingData.value = null
  fetchProducts()
}

const deleteProduct = async (row) => {
  try {
    await ElMessageBox.confirm('确定删除该产品吗？', '提示', { type: 'warning' })
    await deleteProduct(row.id)
    ElMessage.success('产品已删除')
    fetchProducts()
  } catch (error) {
    if (error !== 'cancel') ElMessage.error('删除产品失败')
  }
}

const toggleStatus = async (row) => {
  const newStatus = row.status === 1 ? 0 : 1
  const action = newStatus === 1 ? '上架' : '下架'
  try {
    await ElMessageBox.confirm('确定' + action + '该产品吗？', '提示', { type: 'info' })
    await updateProduct(row.id, { status: newStatus })
    ElMessage.success('产品已' + action)
    fetchProducts()
  } catch (error) {
    if (error !== 'cancel') ElMessage.error(action + '失败')
  }
}

const handlePageChange = (page) => {
  currentPage.value = page
  fetchProducts()
}

onMounted(() => {
  fetchProducts()
})
</script>

<style scoped>
.product-container { padding: 12px; }
.card-header { display: flex; justify-content: space-between; align-items: center; }
.search-form { margin-bottom: 12px; }
.pagination { margin-top: 12px; display: flex; justify-content: flex-end; }
</style>
