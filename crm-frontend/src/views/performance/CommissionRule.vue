<template>
  <div class="commission-rule">
    <div class="toolbar">
      <el-button type="primary" @click="handleAdd">新建规则</el-button>
    </div>

    <!-- 规则列表 -->
    <el-table :data="ruleList" v-loading="loading" border stripe>
      <el-table-column prop="name" label="规则名称" min-width="150" />
      <el-table-column label="适用范围" width="120">
        <template #default="{ row }">{{ scopeMap[row.scope] || row.scope }}</template>
      </el-table-column>
      <el-table-column label="提成类型" width="120">
        <template #default="{ row }">{{ typeMap[row.rule_type] || row.rule_type }}</template>
      </el-table-column>
      <el-table-column label="提成值" width="140">
        <template #default="{ row }">{{ formatCommission(row) }}</template>
      </el-table-column>
      <el-table-column label="状态" width="100" align="center">
        <template #default="{ row }">
          <el-switch :model-value="row.status === 1" @change="(val) => handleToggleStatus(row, val)" />
        </template>
      </el-table-column>
      <el-table-column label="操作" width="180" fixed="right">
        <template #default="{ row }">
          <el-button link type="primary" @click="handleEdit(row)">编辑</el-button>
          <el-popconfirm title="确定删除该规则？" @confirm="handleDelete(row.id)">
            <template #reference><el-button link type="danger">删除</el-button></template>
          </el-popconfirm>
        </template>
      </el-table-column>
    </el-table>

    <!-- 新建/编辑对话框 -->
    <el-dialog v-model="dialogVisible" :title="isEdit ? '编辑规则' : '新建规则'" width="640px" destroy-on-close @close="resetForm">
      <el-form ref="formRef" :model="form" :rules="formRules" label-width="100px">
        <el-form-item label="规则名称" prop="name"><el-input v-model="form.name" placeholder="请输入规则名称" /></el-form-item>
        <el-form-item label="适用范围" prop="scope">
          <el-select v-model="form.scope" style="width: 100%">
            <el-option label="全部" value="all" />
            <el-option label="指定产品" value="product" />
            <el-option label="指定客户" value="customer" />
          </el-select>
        </el-form-item>
        <el-form-item label="提成类型" prop="rule_type">
          <el-select v-model="form.rule_type" style="width: 100%" @change="onTypeChange">
            <el-option label="固定比例" value="fixed_rate" />
            <el-option label="阶梯比例" value="tiered_rate" />
            <el-option label="固定金额" value="fixed_amount" />
          </el-select>
        </el-form-item>
        <!-- 固定比例/固定金额 -->
        <el-form-item v-if="form.rule_type !== 'tiered_rate'" :label="form.rule_type === 'fixed_amount' ? '提成金额' : '提成比例'" prop="commission_value">
          <el-input-number v-model="form.commission_value" :min="0" :precision="2" style="width: 100%">
            <template v-if="form.rule_type === 'fixed_rate'" #suffix>%</template>
            <template v-else-if="form.rule_type === 'fixed_amount'" #prefix>¥</template>
          </el-input-number>
        </el-form-item>
        <!-- 阶梯比例配置 -->
        <el-form-item v-if="form.rule_type === 'tiered_rate'" label="阶梯配置">
          <div class="tier-section" style="width: 100%">
            <div class="tier-header">
              <span>金额下限</span><span>金额上限</span><span>提成比例(%)</span><span>操作</span>
            </div>
            <div v-for="(item, index) in form.tiers" :key="index" class="tier-row">
              <el-input-number v-model="item.min_amount" :min="0" :precision="2" placeholder="0" size="small" style="width: 130px" />
              <el-input-number v-model="item.max_amount" :min="0" :precision="2" placeholder="无上限" size="small" style="width: 130px" />
              <el-input-number v-model="item.rate" :min="0" :max="100" :precision="2" placeholder="%" size="small" style="width: 110px" />
              <el-button type="danger" link size="small" @click="removeTier(index)" :disabled="form.tiers.length <= 1">删除</el-button>
            </div>
            <el-button type="primary" plain size="small" @click="addTier" style="margin-top: 8px">+ 添加阶梯</el-button>
          </div>
        </el-form-item>
        <el-form-item label="状态" prop="status">
          <el-radio-group v-model="form.status">
            <el-radio :value="1">启用</el-radio>
            <el-radio :value="0">禁用</el-radio>
          </el-radio-group>
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="dialogVisible = false">取消</el-button>
        <el-button type="primary" @click="handleSubmit">确定</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive, onMounted } from 'vue'
import { ElMessage } from 'element-plus'
import request from '@/api/request'

const loading = ref(false)
const ruleList = ref([])
const dialogVisible = ref(false)
const isEdit = ref(false)
const formRef = ref(null)

// 适用范围映射
const scopeMap = { all: '全部', product: '指定产品', customer: '指定客户' }
// 提成类型映射
const typeMap = { fixed_rate: '固定比例', tiered_rate: '阶梯比例', fixed_amount: '固定金额' }

// 表单数据
const form = reactive({
  id: null,
  name: '',
  scope: 'all',
  rule_type: 'fixed_rate',
  commission_value: 0,
  tiers: [{ min_amount: 0, max_amount: null, rate: 5 }],
  status: 1
})

// 表单校验规则
const formRules = {
  name: [{ required: true, message: '请输入规则名称', trigger: 'blur' }],
  scope: [{ required: true, message: '请选择适用范围', trigger: 'change' }],
  rule_type: [{ required: true, message: '请选择提成类型', trigger: 'change' }]
}

// 格式化提成值显示
const formatCommission = (row) => {
  if (row.rule_type === 'tiered_rate') return (row.tiers?.length || 0) + '级阶梯'
  if (row.rule_type === 'fixed_rate') return row.commission_value + '%'
  if (row.rule_type === 'fixed_amount') return '¥' + Number(row.commission_value).toFixed(2)
  return '-'
}

// 加载规则列表
const loadData = async () => {
  loading.value = true
  try {
    const res = await request.get('/commission-rule/list')
    ruleList.value = res.data?.items || res.data || []
  } catch {
    ElMessage.error('加载规则列表失败')
  } finally {
    loading.value = false
  }
}

// 新增阶梯行
const addTier = () => {
  form.tiers.push({ min_amount: 0, max_amount: null, rate: 5 })
}
// 删除阶梯行
const removeTier = (index) => {
  form.tiers.splice(index, 1)
}

// 提成类型切换时重置相关字段
const onTypeChange = () => {
  form.commission_value = 0
  if (form.rule_type === 'tiered_rate' && form.tiers.length === 0) {
    form.tiers.push({ min_amount: 0, max_amount: null, rate: 5 })
  }
}

// 重置表单
const resetForm = () => {
  Object.assign(form, {
    id: null, name: '', scope: 'all', rule_type: 'fixed_rate',
    commission_value: 0, tiers: [{ min_amount: 0, max_amount: null, rate: 5 }], status: 1
  })
  isEdit.value = false
}

// 打开新建对话框
const handleAdd = () => {
  resetForm()
  dialogVisible.value = true
}

// 打开编辑对话框
const handleEdit = (row) => {
  isEdit.value = true
  Object.assign(form, {
    id: row.id,
    name: row.name,
    scope: row.scope,
    rule_type: row.rule_type,
    commission_value: row.commission_value || 0,
    tiers: row.tiers?.length ? JSON.parse(JSON.stringify(row.tiers)) : [{ min_amount: 0, max_amount: null, rate: 5 }],
    status: row.status ?? 1
  })
  dialogVisible.value = true
}

// 提交表单（新建或编辑）
const handleSubmit = async () => {
  try {
    await formRef.value.validate()
  } catch {
    return
  }

  const payload = {
    name: form.name,
    scope: form.scope,
    rule_type: form.rule_type,
    commission_value: form.rule_type !== 'tiered_rate' ? form.commission_value : undefined,
    tiers: form.rule_type === 'tiered_rate' ? form.tiers : undefined,
    status: form.status
  }

  try {
    if (isEdit.value) {
      await request.put('/commission-rule/' + form.id, payload)
      ElMessage.success('更新成功')
    } else {
      await request.post('/commission-rule/', payload)
      ElMessage.success('创建成功')
    }
    dialogVisible.value = false
    loadData()
  } catch (e) {
    ElMessage.error(e.response?.data?.detail || '操作失败')
  }
}

// 切换状态（启用/禁用）
const handleToggleStatus = async (row, val) => {
  try {
    await request.put('/commission-rule/' + row.id, { ...row, status: val ? 1 : 0 })
    ElMessage.success(val ? '已启用' : '已禁用')
    loadData()
  } catch {
    ElMessage.error('状态修改失败')
  }
}

// 删除规则
const handleDelete = async (id) => {
  try {
    await request.delete('/commission-rule/' + id)
    ElMessage.success('删除成功')
    loadData()
  } catch {
    ElMessage.error('删除失败')
  }
}

onMounted(() => loadData())
</script>

<style scoped>
.toolbar { margin-bottom: 16px; }
.tier-section { border: 1px solid #ebeef5; border-radius: 4px; padding: 12px; background: #fafafa; }
.tier-header { display: flex; gap: 8px; margin-bottom: 8px; font-size: 13px; color: #606266; font-weight: 500; padding-bottom: 8px; border-bottom: 1px solid #ebeef5; }
.tier-header span:nth-child(1) { width: 138px; text-align: center; }
.tier-header span:nth-child(2) { width: 138px; text-align: center; }
.tier-header span:nth-child(3) { width: 118px; text-align: center; }
.tier-header span:nth-child(4) { flex: 1; }
.tier-row { display: flex; gap: 8px; align-items: center; margin-bottom: 8px; }
</style>
