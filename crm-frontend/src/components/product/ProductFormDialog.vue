<template>
  <el-dialog :model-value="visible" :title="mode === 'edit' ? '编辑产品' : '新增产品'" width="600px" @update:model-value="handleVisibleChange">
    <el-form ref="formRef" :model="formData" :rules="formRules" label-width="100px">
      <el-form-item label="产品编码" prop="product_code">
        <el-input v-model="formData.product_code" placeholder="留空自动生成" />
      </el-form-item>
      <el-form-item label="产品名称" prop="name">
        <el-input v-model="formData.name" />
      </el-form-item>
      <el-form-item label="产品分类" prop="category">
        <el-radio-group v-model="formData.category">
          <el-radio label="软件">软件</el-radio>
          <el-radio label="硬件">硬件</el-radio>
        </el-radio-group>
      </el-form-item>
      <el-form-item label="规格型号" prop="specification">
        <el-input v-model="formData.specification" />
      </el-form-item>
      <el-form-item label="单位" prop="unit">
        <el-input v-model="formData.unit" placeholder="如：套/台/个" />
      </el-form-item>
      <el-form-item label="成本价" prop="cost_price">
        <el-input-number v-model="formData.cost_price" :min="0" :precision="2" />
      </el-form-item>
      <el-form-item label="销售价" prop="sale_price">
        <el-input-number v-model="formData.sale_price" :min="0" :precision="2" />
      </el-form-item>
      <el-form-item label="最低价" prop="min_price">
        <el-input-number v-model="formData.min_price" :min="0" :precision="2" />
      </el-form-item>
      <el-form-item label="库存数量" prop="stock_quantity" v-if="formData.category === '硬件'">
        <el-input-number v-model="formData.stock_quantity" :min="0" />
      </el-form-item>
      <el-form-item label="状态" prop="status">
        <el-switch v-model="formData.status" :active-value="1" :inactive-value="0" />
      </el-form-item>
      <el-form-item label="产品描述" prop="description">
        <el-input v-model="formData.description" type="textarea" :rows="3" />
      </el-form-item>
    </el-form>
    <template #footer>
      <el-button @click="handleCancel">取消</el-button>
      <el-button type="primary" :loading="submitting" @click="handleSubmit">保存</el-button>
    </template>
  </el-dialog>
</template>

<script setup lang="ts">
import { ref, reactive, watch } from 'vue'
import { ElMessage } from 'element-plus'
import type { FormInstance, FormRules } from 'element-plus'
import request from '@/api/request'
import { updateProduct, createProduct } from '@/api/product'

interface Props {
  visible: boolean
  mode: 'create' | 'edit'
  editData: Record<string, any> | null
}

const props = defineProps<Props>()
const emit = defineEmits<{
  (e: 'update:visible', value: boolean): void
  (e: 'success'): void
}>()

const formRef = ref<FormInstance>()
const submitting = ref(false)

const formData = reactive({
  product_code: '',
  name: '',
  category: '软件',
  specification: '',
  unit: '套',
  cost_price: 0,
  sale_price: 0,
  min_price: 0,
  stock_quantity: 0,
  status: 1,
  description: ''
})

const formRules: FormRules = {
  name: [{ required: true, message: '请输入产品名称', trigger: 'blur' }]
}

watch(() => props.visible, (val) => {
  if (val && props.mode === 'edit' && props.editData) {
    Object.assign(formData, {
      product_code: props.editData.product_code || '',
      name: props.editData.name || '',
      category: props.editData.category || '软件',
      specification: props.editData.specification || '',
      unit: props.editData.unit || '套',
      cost_price: props.editData.cost_price ?? 0,
      sale_price: props.editData.sale_price ?? 0,
      min_price: props.editData.min_price ?? 0,
      stock_quantity: props.editData.stock_quantity ?? 0,
      status: props.editData.status ?? 1,
      description: props.editData.description || ''
    })
  } else if (val) {
    resetForm()
  }
})

function resetForm() {
  Object.assign(formData, {
    product_code: '',
    name: '',
    category: '软件',
    specification: '',
    unit: '套',
    cost_price: 0,
    sale_price: 0,
    min_price: 0,
    stock_quantity: 0,
    status: 1,
    description: ''
  })
  formRef.value?.resetFields()
}

function handleVisibleChange(value: boolean) {
  emit('update:visible', value)
}

function handleCancel() {
  emit('update:visible', false)
}

async function handleSubmit() {
  const valid = await formRef.value?.validate().catch(() => false)
  if (!valid) return

  submitting.value = true
  try {
    const submitData: Record<string, any> = { ...formData }
    if (submitData.product_code === '') delete submitData.product_code
    if (submitData.specification === '') delete submitData.specification
    if (submitData.description === '') delete submitData.description

    if (props.mode === 'edit' && props.editData?.id) {
      await updateProduct(props.editData.id, submitData)
    } else {
      await createProduct(submitData)
    }
    ElMessage.success('产品保存成功')
    emit('update:visible', false)
    emit('success')
  } catch (error: any) {
    console.error('保存错误:', error)
    const msg = error.response?.data?.detail || '保存产品失败'
    ElMessage.error(msg)
  } finally {
    submitting.value = false
  }
}
</script>

<style scoped>
</style>
