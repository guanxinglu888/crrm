<template>
  <el-dialog :model-value="visible" :title="mode === 'edit' ? '编辑线索' : '新建线索'" width="700px" destroy-on-close @update:model-value="handleVisibleChange">
    <el-form :model="form" :rules="rules" ref="formRef" label-width="100px">
      <el-row :gutter="20">
        <el-col :span="12">
          <el-form-item label="企业名称" prop="company_name">
            <el-input v-model="form.company_name" />
          </el-form-item>
        </el-col>
        <el-col :span="12">
          <el-form-item label="联系人">
            <el-input v-model="form.contact_person" />
          </el-form-item>
        </el-col>
        <el-col :span="12">
          <el-form-item label="电话">
            <el-input v-model="form.phone" />
          </el-form-item>
        </el-col>
        <el-col :span="12">
          <el-form-item label="邮箱">
            <el-input v-model="form.email" />
          </el-form-item>
        </el-col>
        <el-col :span="12">
          <el-form-item label="职位">
            <el-input v-model="form.position" />
          </el-form-item>
        </el-col>
        <el-col :span="12">
          <el-form-item label="来源">
            <el-select v-model="form.source" style="width: 100%">
              <el-option label="网络推广" value="网络推广" />
              <el-option label="电话咨询" value="电话咨询" />
              <el-option label="客户介绍" value="客户介绍" />
              <el-option label="展会活动" value="展会活动" />
              <el-option label="自主开发" value="自主开发" />
            </el-select>
          </el-form-item>
        </el-col>
        <el-col :span="12">
          <el-form-item label="等级">
            <el-select v-model="form.level" style="width: 100%">
              <el-option label="A" value="A" />
              <el-option label="B" value="B" />
              <el-option label="C" value="C" />
              <el-option label="D" value="D" />
            </el-select>
          </el-form-item>
        </el-col>
        <el-col :span="12">
          <el-form-item label="行业">
            <el-input v-model="form.industry" />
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
          <el-form-item label="地址">
            <el-input v-model="form.address" />
          </el-form-item>
        </el-col>
        <el-col :span="24">
          <el-form-item label="备注">
            <el-input v-model="form.remark" type="textarea" :rows="3" />
          </el-form-item>
        </el-col>
      </el-row>
    </el-form>
    <template #footer>
      <el-button @click="handleVisibleChange(false)">取消</el-button>
      <el-button type="primary" @click="handleSubmit" :loading="submitLoading">确定</el-button>
    </template>
  </el-dialog>
</template>

<script setup lang="ts">
import { ref, reactive, watch } from 'vue'
import { ElMessage } from 'element-plus'
import request from '@/api/request'
import { cleanFormData, fieldTypes } from '@/utils/formCleaner'

const props = defineProps<{
  visible: boolean
  mode: 'create' | 'edit'
  editData?: any
}>()

const emit = defineEmits<{
  (e: 'update:visible', val: boolean): void
  (e: 'success'): void
}>()

const formRef = ref()
const submitLoading = ref(false)

const form = reactive({
  id: null as any,
  company_name: '',
  contact_person: '',
  phone: '',
  email: '',
  position: '',
  source: '',
  industry: '',
  province: '',
  city: '',
  address: '',
  level: '',
  remark: ''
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
        id: null, company_name: '', contact_person: '', phone: '', email: '',
        position: '', source: '', industry: '', province: '', city: '',
        address: '', level: '', remark: ''
      })
    }
  }
})

function handleVisibleChange(val: boolean) {
  emit('update:visible', val)
}

async function handleSubmit() {
  if (!formRef.value) return
  await formRef.value.validate(async (valid: boolean) => {
    if (!valid) return
    submitLoading.value = true
    try {
      const cleaned = cleanFormData(form, fieldTypes.lead.int, fieldTypes.lead.float)
      if (props.mode === 'edit') {
        await updateLead(form.id, cleaned)
        ElMessage.success('更新成功')
      } else {
        await createLead(cleaned)
        ElMessage.success('创建成功')
      }
      handleVisibleChange(false)
      emit('success')
    } catch (e) {
      ElMessage.error(props.mode === 'edit' ? '更新失败' : '创建失败')
    } finally {
      submitLoading.value = false
    }
  })
}
</script>
