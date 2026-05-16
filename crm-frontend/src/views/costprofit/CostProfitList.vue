<template>
  <div class="cost-profit-list">
    <div class="stats-bar">
      <el-row :gutter="20">
        <el-col :span="6"><el-card shadow="hover"><el-statistic title="总收入" :value="stats.total_revenue" :precision="2" prefix="¥" /></el-card></el-col>
        <el-col :span="6"><el-card shadow="hover"><el-statistic title="总成本" :value="stats.total_cost" :precision="2" prefix="¥" /></el-card></el-col>
        <el-col :span="6"><el-card shadow="hover"><el-statistic title="总利润" :value="stats.total_profit" :precision="2" prefix="¥" /></el-card></el-col>
        <el-col :span="6"><el-card shadow="hover"><el-statistic title="利润率" :value="stats.profit_rate" suffix="%" :precision="1" /></el-card></el-col>
      </el-row>
    </div>
    <div class="search-bar">
      <el-input v-model="searchForm.keyword" placeholder="搜索项目名称" style="width: 300px" clearable @keyup.enter="handleSearch">
        <template #prefix><el-icon><Search /></el-icon></template>
      </el-input>
      <el-button type="primary" @click="handleSearch">搜索</el-button>
      <el-button type="success" @click="showCreateDialog"><el-icon><Plus /></el-icon>新建记录</el-button>
    </div>
    <el-table :data="costProfitList" v-loading="loading" border stripe>
      <el-table-column prop="project_name" label="项目名称" min-width="180" show-overflow-tooltip />
      <el-table-column prop="revenue" label="收入" width="120">
        <template #default="{ row }">¥{{ row.revenue ? Number(row.revenue).toFixed(2) : '0.00' }}</template>
      </el-table-column>
      <el-table-column prop="product_cost" label="产品成本" width="120">
        <template #default="{ row }">¥{{ row.product_cost ? Number(row.product_cost).toFixed(2) : '0.00' }}</template>
      </el-table-column>
      <el-table-column prop="labor_cost" label="人工成本" width="120">
        <template #default="{ row }">¥{{ row.labor_cost ? Number(row.labor_cost).toFixed(2) : '0.00' }}</template>
      </el-table-column>
      <el-table-column prop="other_cost" label="其他成本" width="120">
        <template #default="{ row }">¥{{ row.other_cost ? Number(row.other_cost).toFixed(2) : '0.00' }}</template>
      </el-table-column>
      <el-table-column prop="total_cost" label="总成本" width="120">
        <template #default="{ row }">¥{{ row.total_cost ? Number(row.total_cost).toFixed(2) : '0.00' }}</template>
      </el-table-column>
      <el-table-column prop="profit" label="利润" width="120">
        <template #default="{ row }">
          <span :style="{ color: row.profit >= 0 ? '#67c23a' : '#f56c6c' }">¥{{ row.profit ? Number(row.profit).toFixed(2) : '0.00' }}</span>
        </template>
      </el-table-column>
      <el-table-column prop="profit_rate" label="利润率" width="100">
        <template #default="{ row }">{{ row.profit_rate ? row.profit_rate.toFixed(1) + '%' : '0.0%' }}</template>
      </el-table-column>
      <el-table-column label="操作" width="150" fixed="right">
        <template #default="{ row }"><el-button type="primary" link @click="handleEdit(row)">编辑</el-button><el-button type="danger" link @click="handleDelete(row)">删除</el-button></template>
      </el-table-column>
    </el-table>
    <el-pagination v-model:current-page="pagination.page" v-model:page-size="pagination.size" :total="pagination.total" layout="total, sizes, prev, pager, next" @current-change="loadData" @size-change="loadData" style="margin-top: 20px; justify-content: flex-end" />
    <el-dialog v-model="dialogVisible" :title="isEdit ? '编辑记录' : '新建记录'" width="700px" destroy-on-close>
      <el-form :model="form" ref="formRef" label-width="100px">
        <el-row :gutter="20">
          <el-col :span="12"><el-form-item label="项目名称" prop="project_name"><el-input v-model="form.project_name" /></el-form-item></el-col>
          <el-col :span="12"><el-form-item label="合同ID"><el-input-number v-model="form.contract_id" :min="1" style="width: 100%" /></el-form-item></el-col>
          <el-col :span="12"><el-form-item label="收入"><el-input-number v-model="form.revenue" :min="0" :precision="2" style="width: 100%" /></el-form-item></el-col>
          <el-col :span="12"><el-form-item label="产品成本"><el-input-number v-model="form.product_cost" :min="0" :precision="2" style="width: 100%" @change="calculateTotal" /></el-form-item></el-col>
          <el-col :span="12"><el-form-item label="人工成本"><el-input-number v-model="form.labor_cost" :min="0" :precision="2" style="width: 100%" @change="calculateTotal" /></el-form-item></el-col>
          <el-col :span="12"><el-form-item label="其他成本"><el-input-number v-model="form.other_cost" :min="0" :precision="2" style="width: 100%" @change="calculateTotal" /></el-form-item></el-col>
          <el-col :span="12"><el-form-item label="总成本"><el-input-number v-model="form.total_cost" :min="0" :precision="2" style="width: 100%" disabled /></el-form-item></el-col>
          <el-col :span="12"><el-form-item label="利润"><el-input-number v-model="form.profit" :precision="2" style="width: 100%" disabled /></el-form-item></el-col>
          <el-col :span="12"><el-form-item label="利润率(%)"><el-input-number v-model="form.profit_rate" :precision="1" style="width: 100%" disabled /></el-form-item></el-col>
          <el-col :span="24"><el-form-item label="备注"><el-input v-model="form.remark" type="textarea" :rows="2" /></el-form-item></el-col>
        </el-row>
      </el-form>
      <template #footer><el-button @click="dialogVisible = false">取消</el-button><el-button type="primary" @click="handleSubmit" :loading="submitLoading">确定</el-button></template>
    </el-dialog>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { Search, Plus } from '@element-plus/icons-vue'
import request from '@/api/request'
import { cleanFormData, cleanSearchParams, fieldTypes } from '@/utils/formCleaner'

const loading = ref(false), submitLoading = ref(false), dialogVisible = ref(false), isEdit = ref(false), formRef = ref(), costProfitList = ref([])
const stats = reactive({ total_revenue: 0, total_cost: 0, total_profit: 0, profit_rate: 0 })
const searchForm = reactive({ keyword: '' }), pagination = reactive({ page: 1, size: 20, total: 0 })
const form = reactive({ id: null, contract_id: null, project_name: '', revenue: 0, product_cost: 0, labor_cost: 0, other_cost: 0, total_cost: 0, profit: 0, profit_rate: 0, remark: '' })

const calculateTotal = () => {
  form.total_cost = (form.product_cost || 0) + (form.labor_cost || 0) + (form.other_cost || 0)
  form.profit = (form.revenue || 0) - form.total_cost
  form.profit_rate = form.revenue > 0 ? (form.profit / form.revenue * 100) : 0
}

const loadData = async () => {
  loading.value = true
  try {
    const params = cleanSearchParams({ ...searchForm, page: pagination.page, size: pagination.size })
    const res = await request.get('/cost-profit/list', { params })
    costProfitList.value = res.data.items
    pagination.total = res.data.total
    stats.total_revenue = res.data.items.reduce((sum, i) => sum + Number(i.revenue || 0), 0)
    stats.total_cost = res.data.items.reduce((sum, i) => sum + Number(i.total_cost || 0), 0)
    stats.total_profit = stats.total_revenue - stats.total_cost
    stats.profit_rate = stats.total_revenue > 0 ? (stats.total_profit / stats.total_revenue * 100).toFixed(1) : 0
  } catch (e) { ElMessage.error('加载失败') }
  finally { loading.value = false }
}

const handleSearch = () => { pagination.page = 1; loadData() }
const showCreateDialog = () => { isEdit.value = false; Object.assign(form, { id: null, contract_id: null, project_name: '', revenue: 0, product_cost: 0, labor_cost: 0, other_cost: 0, total_cost: 0, profit: 0, profit_rate: 0, remark: '' }); dialogVisible.value = true }
const handleEdit = (row) => { isEdit.value = true; Object.assign(form, row); dialogVisible.value = true }

const handleSubmit = async () => {
  if (!formRef.value) return
  await formRef.value.validate(async (valid) => {
    if (!valid) return
    submitLoading.value = true
    try {
      calculateTotal()
      const cleaned = cleanFormData(form, fieldTypes.costProfit.int, fieldTypes.costProfit.float)
      if (isEdit.value) { await request.put('/cost-profit/' + form.id, cleaned); ElMessage.success('更新成功') }
      else { await request.post('/cost-profit/', cleaned); ElMessage.success('创建成功') }
      dialogVisible.value = false
      loadData()
    } catch (e) { ElMessage.error('操作失败') }
    finally { submitLoading.value = false }
  })
}

const handleDelete = async (row) => {
  try {
    await ElMessageBox.confirm('确定删除该记录吗?', '提示', { type: 'warning' })
    await request.delete('/cost-profit/' + row.id)
    ElMessage.success('删除成功')
    loadData()
  } catch (e) { if (e !== 'cancel') ElMessage.error('删除失败') }
}

onMounted(() => { loadData() })
</script>

<style scoped>
.cost-profit-list { padding: 12px; }
.stats-bar { margin-bottom: 12px; }
.search-bar { margin-bottom: 12px; display: flex; gap: 8px; }
</style>
