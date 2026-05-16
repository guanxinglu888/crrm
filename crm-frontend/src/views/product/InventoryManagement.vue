<template>
  <div class="inventory-management">
    <!-- 主卡片区域 -->
    <el-card>
      <!-- 卡片头部：标题 + 视图切换 -->
      <template #header>
        <div class="card-header">
          <span>库存管理</span>
          <el-radio-group v-model="viewMode" @change="handleViewChange">
            <el-radio-button value="list">列表视图</el-radio-button>
            <el-radio-button value="alert">预警视图</el-radio-button>
          </el-radio-group>
        </div>
      </template>

      <!-- 搜索表单（仅列表视图显示） -->
      <el-form :inline="true" class="search-form" v-if="viewMode === 'list'">
        <el-form-item label="产品名称">
          <el-input v-model="searchForm.keyword" placeholder="产品名称/编码" clearable />
        </el-form-item>
        <el-form-item label="分类">
          <el-select v-model="searchForm.category" placeholder="全部" clearable>
            <el-option label="软件" value="软件" />
            <el-option label="硬件" value="硬件" />
          </el-select>
        </el-form-item>
        <el-form-item>
          <el-button type="primary" @click="handleSearch">搜索</el-button>
        </el-form-item>
      </el-form>

      <!-- 产品数据表格 -->
      <el-table
        :data="displayList"
        v-loading="loading"
        border
        stripe
        style="width: 100%"
      >
        <!-- 编码列 -->
        <el-table-column prop="product_code" label="编码" width="120" />

        <!-- 名称列 -->
        <el-table-column prop="name" label="产品名称" min-width="200" />

        <!-- 分类列（带标签） -->
        <el-table-column prop="category" label="分类" width="100">
          <template #default="{ row }">
            <el-tag :type="row.category === '软件' ? 'success' : 'warning'" size="small">
              {{ row.category }}
            </el-tag>
          </template>
        </el-table-column>

        <!-- 库存数量列（可编辑） -->
        <el-table-column label="库存数量" width="140" align="center">
          <template #default="{ row }">
            <div v-if="editingStockId === row.id" class="inline-edit">
              <el-input-number
                v-model="row._editStock"
                :min="0"
                size="small"
                controls-position="right"
                style="width: 110px"
              />
              <el-button size="small" type="primary" link @click="saveStock(row)">保存</el-button>
              <el-button size="small" link @click="cancelEditStock(row)">取消</el-button>
            </div>
            <span
              v-else
              :class="{ 'low-stock': isLowStock(row) }"
              class="stock-text"
              @dblclick="startEditStock(row)"
            >
              {{ row.stock_quantity ?? 0 }} {{ row.unit || '' }}
              <el-icon class="edit-icon"><Edit /></el-icon>
            </span>
          </template>
        </el-table-column>

        <!-- 预警值列 -->
        <el-table-column label="预警值" width="90" align="center">
          <template #default="{ row }">
            <span>{{ row.min_stock ?? '-' }}</span>
          </template>
        </el-table-column>

        <!-- 操作列 -->
        <el-table-column label="操作" width="200" fixed="right">
          <template #default="{ row }">
            <el-button size="small" type="primary" @click="showStockDialog(row)">
              出入库
            </el-button>
            <el-button size="small" type="warning" @click="showMinStockDialog(row)">
              设预警
            </el-button>
          </template>
        </el-table-column>
      </el-table>

      <!-- 分页器（仅列表视图显示） -->
      <el-pagination
        v-if="viewMode === 'list'"
        class="pagination"
        @current-change="handlePageChange"
        :current-page="currentPage"
        :page-size="pageSize"
        layout="total, prev, pager, next"
        :total="total"
      />

      <!-- 预警视图空提示 -->
      <el-empty v-if="viewMode === 'alert' && displayList.length === 0 && !loading" description="暂无库存预警" />
    </el-card>

    <!-- 出入库对话框 -->
    <el-dialog
      v-model="stockDialogVisible"
      title="库存变动"
      width="450px"
      destroy-on-close
    >
      <el-form :model="stockForm" label-width="100px">
        <el-form-item label="产品名称">
          <el-input :model-value="currentProduct?.name" disabled />
        </el-form-item>
        <el-form-item label="当前库存">
          <el-input
            :model-value="(currentProduct?.stock_quantity ?? 0) + ' ' + (currentProduct?.unit || '')"
            disabled
          />
        </el-form-item>
        <el-form-item label="变动类型">
          <el-radio-group v-model="stockForm.type">
            <el-radio value="in">入库(+)</el-radio>
            <el-radio value="out">出库(-)</el-radio>
          </el-radio-group>
        </el-form-item>
        <el-form-item label="变动数量">
          <el-input-number
            v-model="stockForm.quantity"
            :min="1"
            style="width: 100%"
          />
        </el-form-item>
        <el-form-item label="备注">
          <el-input
            v-model="stockForm.remark"
            type="textarea"
            :rows="2"
            placeholder="可选填写备注信息"
          />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="stockDialogVisible = false">取消</el-button>
        <el-button type="primary" @click="confirmStockChange" :loading="stockLoading">
          确认{{ stockForm.type === 'in' ? '入库' : '出库' }}
        </el-button>
      </template>
    </el-dialog>

    <!-- 设置预警值对话框 -->
    <el-dialog
      v-model="minStockDialogVisible"
      title="设置预警值"
      width="400px"
      destroy-on-close
    >
      <el-form label-width="100px">
        <el-form-item label="产品名称">
          <el-input :model-value="currentProduct?.name" disabled />
        </el-form-item>
        <el-form-item label="当前预警值">
          <el-input :model-value="currentProduct?.min_stock ?? '未设置'" disabled />
        </el-form-item>
        <el-form-item label="新预警值">
          <el-input-number
            v-model="minStockForm.min_stock"
            :min="0"
            style="width: 100%"
          />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="minStockDialogVisible = false">取消</el-button>
        <el-button type="primary" @click="confirmMinStock" :loading="minStockLoading">
          保存
        </el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive, computed, onMounted } from 'vue'
import { ElMessage } from 'element-plus'
import { Edit } from '@element-plus/icons-vue'
import request from '@/api/request'
import { getProductList, updateProduct } from '@/api/product'

// ==================== 响应式状态 ====================

const loading = ref(false)
const viewMode = ref('list')
const inventoryList = ref([])
const alertList = ref([])

// 分页相关
const currentPage = ref(1)
const pageSize = ref(20)
const total = ref(0)

// 搜索条件
const searchForm = reactive({
  keyword: '',
  category: ''
})

// 行内编辑库存
const editingStockId = ref(null)

// 出入库对话框
const stockDialogVisible = ref(false)
const stockLoading = ref(false)
const currentProduct = ref(null)
const stockForm = reactive({
  type: 'in',
  quantity: 1,
  remark: ''
})

// 预警值对话框
const minStockDialogVisible = ref(false)
const minStockLoading = ref(false)
const minStockForm = reactive({
  min_stock: 10
})

// ==================== 计算属性 ====================

/** 根据当前视图模式返回对应的数据列表 */
const displayList = computed(() => {
  return viewMode.value === 'list' ? inventoryList.value : alertList.value
})

/** 判断是否低于预警值 */
const isLowStock = (row) => {
  const qty = row.stock_quantity ?? 0
  const min = row.min_stock ?? 999999
  return qty <= min
}

// ==================== 数据加载 ====================

/** 加载产品数据 */
const loadData = async () => {
  loading.value = true
  try {
    const params = {
      page: currentPage.value,
      size: pageSize.value
    }
    if (searchForm.keyword) params.keyword = searchForm.keyword
    if (searchForm.category) params.category = searchForm.category

    const res = await getProductList(params)
    const items = res.data?.items || []

    if (viewMode.value === 'list') {
      // 列表视图：展示全量数据
      inventoryList.value = items
      total.value = res.data?.total || 0
    } else {
      // 预警视图：仅展示库存不足的产品
      alertList.value = items.filter(
        item => item.min_stock != null && (item.stock_quantity ?? 0) <= item.min_stock
      )
    }
  } catch (e) {
    ElMessage.error('加载产品数据失败')
  } finally {
    loading.value = false
  }
}

// ==================== 搜索与分页 ====================

/** 执行搜索，重置到第一页 */
const handleSearch = () => {
  currentPage.value = 1
  loadData()
}

/** 视图切换时重新加载数据 */
const handleViewChange = () => {
  currentPage.value = 1
  loadData()
}

/** 分页切换 */
const handlePageChange = (page) => {
  currentPage.value = page
  loadData()
}

// ==================== 库存行内编辑 ====================

/** 开始编辑库存数量（双击触发） */
const startEditStock = (row) => {
  editingStockId.value = row.id
  row._editStock = row.stock_quantity ?? 0
}

/** 保存编辑后的库存数量 */
const saveStock = async (row) => {
  try {
    await updateProduct(row.id, {
      stock_quantity: row._editStock
    })
    ElMessage.success('库存数量已更新')
    editingStockId.value = null
    delete row._editStock
    loadData()
  } catch (e) {
    ElMessage.error('更新库存失败')
  }
}

/** 取消行内编辑 */
const cancelEditStock = (row) => {
  editingStockId.value = null
  delete row._editStock
}

// ==================== 出入库操作 ====================

/** 打开出入库对话框 */
const showStockDialog = (row) => {
  currentProduct.value = row
  Object.assign(stockForm, { type: 'in', quantity: 1, remark: '' })
  stockDialogVisible.value = true
}

/** 确认出入库操作 */
const confirmStockChange = async () => {
  stockLoading.value = true
  try {
    const currentQty = currentProduct.value.stock_quantity ?? 0
    let newQty
    if (stockForm.type === 'in') {
      newQty = currentQty + stockForm.quantity
    } else {
      newQty = Math.max(0, currentQty - stockForm.quantity)
    }

    await updateProduct(currentProduct.value.id, {
      stock_quantity: newQty
    })

    const actionText = stockForm.type === 'in' ? '入库' : '出库'
    ElMessage.success(actionText + '成功')
    stockDialogVisible.value = false
    loadData()
  } catch (e) {
    ElMessage.error('操作失败，请重试')
  } finally {
    stockLoading.value = false
  }
}

// ==================== 预警值设置 ====================

/** 打开设置预警值对话框 */
const showMinStockDialog = (row) => {
  currentProduct.value = row
  minStockForm.min_stock = row.min_stock ?? 10
  minStockDialogVisible.value = true
}

/** 确认设置预警值 */
const confirmMinStock = async () => {
  minStockLoading.value = true
  try {
    await updateProduct(currentProduct.value.id, {
      min_stock: minStockForm.min_stock
    })
    ElMessage.success('预警值设置成功')
    minStockDialogVisible.value = false
    loadData()
  } catch (e) {
    ElMessage.error('设置预警值失败')
  } finally {
    minStockLoading.value = false
  }
}

// ==================== 生命周期 ====================

onMounted(() => {
  loadData()
})
</script>

<style scoped>
.inventory-management {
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

.pagination {
  margin-top: 12px;
  display: flex;
  justify-content: flex-end;
}

/* 低库存高亮样式 */
.low-stock {
  color: #f56c6c;
  font-weight: bold;
}

/* 可编辑库存文本 */
.stock-text {
  cursor: pointer;
  padding: 2px 6px;
  border-radius: 4px;
  transition: background-color 0.2s;
}

.stock-text:hover {
  background-color: #f5f7fa;
}

/* 编辑图标 */
.edit-icon {
  margin-left: 4px;
  font-size: 12px;
  color: #909399;
  vertical-align: middle;
}

/* 行内编辑容器 */
.inline-edit {
  display: flex;
  align-items: center;
  gap: 4px;
}
</style>
