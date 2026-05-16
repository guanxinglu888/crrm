<template>
  <el-dialog :model-value="visible" :title="mode === 'edit' ? '编辑续费' : '新建续费'" width="750px" destroy-on-close @update:model-value="handleVisibleChange">
    <el-form :model="form" :rules="formRules" ref="formRef" label-width="120px">
      <el-row :gutter="20">
        <el-col :span="12">
          <el-form-item label="客户" prop="customer_id">
            <el-select v-model="form.customer_id" filterable placeholder="选择客户" style="width:100%">
              <el-option v-for="c in customerOptions" :key="c.id" :label="c.company_name" :value="c.id" />
            </el-select>
          </el-form-item>
        </el-col>
        <el-col :span="12">
          <el-form-item label="原合同">
            <el-select v-model="form.contract_id" filterable clearable placeholder="选择合同" style="width:100%" @change="onContractChange">
              <el-option v-for="ct in contractOptions" :key="ct.id" :label="ct.contract_no+' '+ct.contract_name" :value="ct.id" />
            </el-select>
          </el-form-item>
        </el-col>
        <el-col :span="12">
          <el-form-item label="合同金额">
            <el-input-number v-model="form.contract_amount" :min="0" :precision="2" style="width: 100%" disabled />
          </el-form-item>
        </el-col>
        <el-col :span="12">
          <el-form-item label="续费金额" prop="renewal_amount">
            <el-input-number v-model="form.renewal_amount" :min="0" :precision="2" style="width: 100%" @change="onAmountChange" />
          </el-form-item>
        </el-col>
        <el-col :span="12">
          <el-form-item label="优惠方案">
            <el-select v-model="form.discount_type" placeholder="选择优惠" style="width:100%" @change="onDiscountChange">
              <el-option label="无优惠" value="none" />
              <el-option label="9折" value="discount_9" />
              <el-option label="8折" value="discount_8" />
              <el-option label="送1月" value="free_1m" />
              <el-option label="送3月" value="free_3m" />
              <el-option label="自定义折扣" value="custom" />
            </el-select>
          </el-form-item>
        </el-col>
        <el-col :span="12">
          <el-form-item label="优惠后金额">
            <el-input-number :model-value="calculatedDiscountedAmount" :min="0" :precision="2" disabled style="width: 100%" />
          </el-form-item>
        </el-col>
        <el-col :span="12">
          <el-form-item label="自定义折扣(%)" v-if="form.discount_type === 'custom'">
            <el-slider v-model="form.custom_discount" :min="1" :max="99" show-input :step="1" />
          </el-form-item>
        </el-col>
        <el-col :span="12"><el-form-item label="提醒日期"><el-date-picker v-model="form.reminder_date" type="date" value-format="YYYY-MM-DD" style="width: 100%" /></el-form-item></el-col>
        <el-col :span="12"><el-form-item label="续费开始日期"><el-date-picker v-model="form.renewal_start_date" type="date" value-format="YYYY-MM-DD" style="width: 100%" /></el-form-item></el-col>
        <el-col :span="12"><el-form-item label="续费结束日期"><el-date-picker v-model="form.renewal_end_date" type="date" value-format="YYYY-MM-DD" style="width: 100%" /></el-form-item></el-col>
        <el-col :span="12">
          <el-form-item label="自动续费">
            <el-switch v-model="form.auto_renewal" :active-value="1" :inactive-value="0" />
          </el-form-item>
        </el-col>
        <el-col :span="12">
          <el-form-item label="提前提醒(天)" v-if="form.auto_renewal === 1">
            <el-input-number v-model="form.reminder_days_ahead" :min="1" :max="90" style="width: 100%" />
          </el-form-item>
        </el-col>
        <el-col :span="24"><el-form-item label="备注"><el-input v-model="form.remark" type="textarea" :rows="2" /></el-form-item></el-col>
      </el-row>
    </el-form>
    <template #footer>
      <el-button @click="handleVisibleChange(false)">取消</el-button>
      <el-button type="primary" @click="handleSubmit" :loading="submitLoading">确定</el-button>
    </template>
  </el-dialog>
</template>

<script setup lang="ts">
import { ref, reactive, computed, watch } from 'vue'
import { ElMessage } from 'element-plus'
import request from '@/api/request'
import { updateRenewal, createRenewal } from '@/api/renewal'

const props = defineProps<{
  visible: boolean
  mode: 'create' | 'edit'
  editData?: any
  customerOptions: any[]
  contractOptions: any[]
}>()

const emit = defineEmits<{
  (e: 'update:visible', val: boolean): void
  (e: 'success'): void
}>()

const formRef = ref()
const submitLoading = ref(false)

const discountMap: Record<string, { label: string; rate: number }> = {
  none: { label: '无优惠', rate: 1 },
  discount_9: { label: '9折', rate: 0.9 },
  discount_8: { label: '8折', rate: 0.8 },
  free_1m: { label: '送1月', rate: 1 },
  free_3m: { label: '送3月', rate: 1 },
  custom: { label: '自定义', rate: 1 }
}

const form = reactive({
  id: null as any,
  contract_id: null as any,
  customer_id: null as any,
  contract_amount: 0,
  renewal_amount: null as number | null,
  renewal_start_date: '',
  renewal_end_date: '',
  reminder_date: '',
  remark: '',
  discount_type: 'none',
  custom_discount: 90,
  auto_renewal: 0,
  reminder_days_ahead: 7
})

const formRules = {
  customer_id: [{ required: true, message: '请选择客户', trigger: 'change' }],
  renewal_amount: [{ required: true, message: '请输入续费金额', trigger: 'blur' }]
}

const calculatedDiscountedAmount = computed(() => {
  const amount = Number(form.renewal_amount || 0)
  if (!amount) return 0
  if (form.discount_type === 'custom') return amount * (form.custom_discount / 100)
  return amount * (discountMap[form.discount_type]?.rate || 1)
})

watch(() => props.visible, (val) => {
  if (val) {
    if (props.mode === 'edit' && props.editData) {
      Object.assign(form, {
        id: props.editData.id,
        contract_id: props.editData.contract_id,
        customer_id: props.editData.customer_id,
        contract_amount: props.editData.contract_amount || 0,
        renewal_amount: props.editData.renewal_amount,
        renewal_start_date: props.editData.renewal_start_date || '',
        renewal_end_date: props.editData.renewal_end_date || '',
        reminder_date: props.editData.reminder_date || '',
        remark: props.editData.remark || '',
        discount_type: props.editData.discount_type || 'none',
        custom_discount: props.editData.custom_discount || 90,
        auto_renewal: props.editData.auto_renewal ?? 0,
        reminder_days_ahead: props.editData.reminder_days_ahead ?? 7
      })
    } else {
      Object.assign(form, {
        id: null, contract_id: null, customer_id: null,
        contract_amount: 0, renewal_amount: null,
        renewal_start_date: '', renewal_end_date: '', reminder_date: '',
        remark: '', discount_type: 'none', custom_discount: 90,
        auto_renewal: 0, reminder_days_ahead: 7
      })
    }
  }
})

function handleVisibleChange(val: boolean) {
  emit('update:visible', val)
}

function onContractChange(val: any) {
  if (val) {
    const ct = props.contractOptions.find(c => c.id === val)
    if (ct) {
      form.contract_amount = ct.amount || ct.contract_amount || 0
      if (!form.renewal_amount) form.renewal_amount = form.contract_amount
    }
  }
}

function onAmountChange() {}

function onDiscountChange() {}

async function handleSubmit() {
  submitLoading.value = true
  try {
    const payload = { ...form }
    if (payload.discount_type === 'none') delete payload.discount_type
    if (props.mode === 'edit') {
      await updateRenewal(form.id, payload)
      ElMessage.success('更新成功')
    } else {
      await createRenewal(payload)
      ElMessage.success('创建成功')
    }
    handleVisibleChange(false)
    emit('success')
  } catch (e) {
    ElMessage.error('操作失败')
  } finally {
    submitLoading.value = false
  }
}
</script>
