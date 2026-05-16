<template>
  <el-dialog :model-value="visible" :title="mode === 'edit' ? '编辑客户' : '新建客户'" width="800px" destroy-on-close @update:model-value="$emit('update:visible', $event)">
    <el-form :model="form" :rules="rules" ref="formRef" label-width="120px">
      <el-row :gutter="20">
        <el-col :span="12">
          <el-form-item label="企业名称" prop="company_name">
            <el-input v-model="form.company_name" />
          </el-form-item>
        </el-col>
        <el-col :span="12">
          <el-form-item label="法定代表人">
            <el-input v-model="form.legal_person" />
          </el-form-item>
        </el-col>
        <el-col :span="12">
          <el-form-item label="联系电话">
            <el-input v-model="form.phone" />
          </el-form-item>
        </el-col>
        <el-col :span="12">
          <el-form-item label="统一社会信用代码">
            <el-input v-model="form.credit_code" />
          </el-form-item>
        </el-col>
        <el-col :span="12">
          <el-form-item label="所属行业">
            <el-select v-model="form.industry" filterable allow-create placeholder="选择或输入行业" style="width: 100%">
              <el-option v-for="item in INDUSTRY_OPTIONS" :key="item" :label="item" :value="item" />
            </el-select>
          </el-form-item>
        </el-col>
        <el-col :span="12">
          <el-form-item label="客户等级">
            <el-select v-model="form.level" style="width: 100%">
              <el-option v-for="item in CUSTOMER_LEVEL_OPTIONS" :key="item.value" :label="item.label" :value="item.value" />
            </el-select>
          </el-form-item>
        </el-col>
        <el-col :span="12">
          <el-form-item label="省份">
            <el-input v-model="form.province" />
          </el-form-item>
        </el-col>
        <el-col :span="12">
          <el-form-item label="城市">
            <el-input v-model="form.city" />
          </el-form-item>
        </el-col>
        <el-col :span="24">
          <el-form-item label="注册地址">
            <el-input v-model="form.address" />
          </el-form-item>
        </el-col>
        <el-col :span="12">
          <el-form-item label="联系人">
            <el-input v-model="form.contact_person" />
          </el-form-item>
        </el-col>
        <el-col :span="12">
          <el-form-item label="介绍人">
            <el-input v-model="form.introducer" placeholder="请输入介绍人姓名" />
          </el-form-item>
        </el-col>
        <el-col :span="12">
          <el-form-item label="门店名称">
            <el-input v-model="form.store_name" />
          </el-form-item>
        </el-col>
        <el-col :span="12">
          <el-form-item label="是否连锁">
            <el-switch v-model="form.is_chain" :active-value="1" :inactive-value="0" />
          </el-form-item>
        </el-col>
        <el-col :span="24">
          <el-form-item label="经营范围">
            <el-input v-model="form.business_scope" type="textarea" :rows="3" />
          </el-form-item>
        </el-col>
        <el-col :span="24">
          <el-form-item label="备注">
            <el-input v-model="form.remark" type="textarea" :rows="2" />
          </el-form-item>
        </el-col>
      </el-row>
    </el-form>
    <template #footer>
      <el-button @click="$emit('update:visible', false)">取消</el-button>
      <el-button type="primary" @click="handleSubmit" :loading="submitLoading">确定</el-button>
    </template>
  </el-dialog>
</template>

<script setup lang="ts">
import { ref, reactive, watch } from 'vue'
import { ElMessage } from 'element-plus'
import { createCustomer, updateCustomer } from '@/api/customer'
import { INDUSTRY_OPTIONS, CUSTOMER_LEVEL_OPTIONS } from '@/constants'
import { cleanFormData, fieldTypes } from '@/utils/formCleaner'

interface Props {
  visible: boolean
  mode: 'create' | 'edit'
  editData?: any
}

const props = defineProps<Props>()
const emit = defineEmits<{
  (e: 'update:visible', value: boolean): void
  (e: 'success'): void
}>()

const formRef = ref()
const submitLoading = ref(false)

const form = reactive({
  company_name: '', legal_person: '', phone: '', credit_code: '',
  industry: '', level: '', province: '', city: '', address: '',
  contact_person: '', store_name: '', is_chain: 0, business_scope: '',
  remark: '', introducer: ''
})

const rules = {
  company_name: [{ required: true, message: '请输入企业名称', trigger: 'blur' }]
}

watch(() => props.visible, (val) => {
  if (val) {
    if (props.mode === 'edit' && props.editData) {
      Object.assign(form, props.editData)
    } else {
      Object.assign(form, {
        company_name: '', legal_person: '', phone: '', credit_code: '',
        industry: '', level: '', province: '', city: '', address: '',
        contact_person: '', store_name: '', is_chain: 0, business_scope: '',
        remark: '', introducer: ''
      })
    }
    formRef.value?.clearValidate()
  }
})

const handleSubmit = async () => {
  const valid = await formRef.value.validate().catch(() => false)
  if (!valid) return
  submitLoading.value = true
  try {
    const cleaned = cleanFormData(form, fieldTypes.customer.int, fieldTypes.customer.float)
    if (props.mode === 'edit') {
      await updateCustomer(cleaned.id, cleaned)
      ElMessage.success('更新成功')
    } else {
      await createCustomer(cleaned)
      ElMessage.success('创建成功')
    }
    emit('update:visible', false)
    emit('success')
  } catch (e) {}
  finally { submitLoading.value = false }
}
</script>

<style scoped>
</style>
