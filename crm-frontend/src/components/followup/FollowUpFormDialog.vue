<template>
  <el-dialog
    :model-value="visible"
    :title="quickMode ? '快速跟进' : (mode === 'edit' ? '编辑回访' : '新建回访')"
    :width="quickMode ? '520px' : '750px'"
    destroy-on-close
    @update:model-value="handleVisibleChange"
  >
    <el-form :model="form" :rules="formRules" ref="formRef" label-width="120px">
      <el-row :gutter="20">
        <template v-if="!quickMode">
          <el-col :span="12">
            <el-form-item label="客户" prop="customer_id">
              <el-select v-model="form.customer_id" filterable placeholder="选择客户" style="width:100%">
                <el-option v-for="c in customerOptions" :key="c.id" :label="c.company_name" :value="c.id" />
              </el-select>
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="关联合同">
              <el-select v-model="form.contract_id" filterable clearable placeholder="选择合同" style="width:100%">
                <el-option v-for="ct in contractOptions" :key="ct.id" :label="ct.contract_no+' '+ct.contract_name" :value="ct.id" />
              </el-select>
            </el-form-item>
          </el-col>
        </template>
        <el-col :span="quickMode ? 24 : 12">
          <el-form-item label="回访方式">
            <el-select v-model="form.follow_type" style="width: 100%">
              <el-option label="电话" value="电话" /><el-option label="上门" value="上门" /><el-option label="邮件" value="邮件" /><el-option label="微信" value="微信" /><el-option label="其他" value="其他" />
            </el-select>
          </el-form-item>
        </el-col>
        <el-col v-if="!quickMode" :span="12">
          <el-form-item label="回访时间">
            <el-date-picker v-model="form.follow_time" type="datetime" value-format="YYYY-MM-DD HH:mm:ss" style="width: 100%" />
          </el-form-item>
        </el-col>
        <el-col v-if="!quickMode" :span="12">
          <el-form-item label="耗时(分钟)">
            <el-input-number v-model="form.duration" :min="0" :max="1440" style="width:100%" placeholder="分钟数" />
          </el-form-item>
        </el-col>
        <el-col :span="quickMode ? 24 : 12">
          <el-form-item label="满意度评分">
            <el-rate v-model="form.satisfaction" :max="5" show-text :texts="['很差','较差','一般','满意','非常满意']" />
          </el-form-item>
        </el-col>
        <el-col v-if="!quickMode" :span="12">
          <el-form-item label="反馈摘要">
            <el-select v-model="form.feedback_summary" style="width:100%" placeholder="请选择">
              <el-option label="非常满意" value="非常满意" /><el-option label="满意" value="满意" /><el-option label="一般" value="一般" /><el-option label="不满意" value="不满意" /><el-option label="需改进" value="需改进" />
            </el-select>
          </el-form-item>
        </el-col>
        <el-col :span="24">
          <el-form-item label="回访内容" prop="content">
            <el-input v-model="form.content" type="textarea" :rows="quickMode ? 4 : 3" placeholder="请输入本次跟进内容、沟通要点等..." />
          </el-form-item>
        </el-col>
        <el-col v-if="!quickMode" :span="24">
          <el-form-item label="客户反馈">
            <el-input v-model="form.feedback" type="textarea" :rows="2" />
          </el-form-item>
        </el-col>
        <el-col v-if="!quickMode" :span="12">
          <el-form-item label="续费意向">
            <el-select v-model="form.renewal_intent" style="width: 100%" placeholder="请选择">
              <el-option label="强烈" value="强烈" /><el-option label="一般" value="一般" /><el-option label="较弱" value="较弱" /><el-option label="无意向" value="无意向" />
            </el-select>
          </el-form-item>
        </el-col>
        <el-col v-if="!quickMode" :span="24">
          <el-form-item label="存在问题">
            <el-input v-model="form.problem" type="textarea" :rows="2" placeholder="记录客户反馈的问题" />
          </el-form-item>
        </el-col>
        <el-col v-if="!quickMode" :span="24">
          <el-form-item label="新需求">
            <el-input v-model="form.new_requirement" type="textarea" :rows="2" placeholder="记录客户的新需求" />
          </el-form-item>
        </el-col>
        <el-col :span="quickMode ? 24 : 12">
          <el-form-item label="下次跟进时间">
            <el-date-picker v-model="form.next_follow_time" :type="quickMode ? 'datetime' : 'date'" :value-format="quickMode ? 'YYYY-MM-DD HH:mm:ss' : 'YYYY-MM-DD'" style="width: 100%" />
          </el-form-item>
        </el-col>
        <el-col v-if="!quickMode" :span="12">
          <el-form-item label="回访周期">
            <el-select v-model="form.follow_cycle" style="width:100%" @change="onCycleChange">
              <el-option label="1周" value="1周" /><el-option label="2周" value="2周" />
              <el-option label="1个月" value="1个月" /><el-option label="3个月" value="3个月" />
              <el-option label="自定义" value="自定义" />
              <el-option v-if="smartCycleRecommendation" :label="'💡 推荐: ' + smartCycleRecommendation" :value="smartCycleRecommendation" style="color:#67C23A;font-weight:bold" />
            </el-select>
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
import { createFollowUp, updateFollowUp } from '@/api/followup'
import { useSmartReminder } from '@/composables/useSmartReminder'
import type { CustomerReminderContext } from '@/composables/useSmartReminder'

const { analyzeCustomer } = useSmartReminder()

const props = withDefaults(defineProps<{
  visible: boolean
  mode: 'create' | 'edit'
  editData?: any
  customerOptions: any[]
  contractOptions: any[]
  quickMode?: boolean
  prefillCustomerId?: number | null
  prefillOpportunityId?: number | null
}>(), {
  quickMode: false,
  prefillCustomerId: null,
  prefillOpportunityId: null
})

const emit = defineEmits<{
  (e: 'update:visible', val: boolean): void
  (e: 'success'): void
}>()

const formRef = ref()
const submitLoading = ref(false)

const smartCycleRecommendation = ref('')

const form = reactive({
  id: null as any,
  customer_id: null as any,
  contract_id: null as any,
  opportunity_id: null as any,
  follow_type: '',
  follow_time: '',
  content: '',
  feedback: '',
  next_follow_time: '',
  satisfaction: null as number | null,
  renewal_intent: '',
  problem: '',
  new_requirement: '',
  duration: null as number | null,
  feedback_summary: '',
  follow_cycle: ''
})

const formRules = {
  customer_id: [{ required: true, message: '请选择客户', trigger: 'change' }],
  content: [{ required: true, message: '请输入回访内容', trigger: 'blur' }]
}

watch(() => [props.visible, props.customerOptions], ([val]) => {
  if (val) {
    smartCycleRecommendation.value = ''
    if (props.mode === 'edit' && props.editData) {
      Object.assign(form, { ...props.editData })
    } else {
      Object.assign(form, {
        id: null,
        customer_id: props.quickMode ? props.prefillCustomerId : null,
        contract_id: null,
        opportunity_id: props.quickMode ? props.prefillOpportunityId : null,
        follow_type: '电话',
        follow_time: '',
        content: '',
        feedback: '',
        next_follow_time: '',
        satisfaction: props.quickMode ? 5 : null,
        renewal_intent: '',
        problem: '',
        new_requirement: '',
        duration: null,
        feedback_summary: '',
        follow_cycle: ''
      })
    }
  }
})

watch(() => form.customer_id, async (newCustomerId) => {
  if (!newCustomerId || !props.visible || props.quickMode) { smartCycleRecommendation.value = ''; return }
  try {
    const customer = props.customerOptions.find(c => c.id === newCustomerId)
    if (!customer) return
    const ctx: CustomerReminderContext = {
      customer_id: customer.id,
      customer_name: customer.company_name,
      level: customer.level || 'C',
      last_follow_time: customer.last_follow_time || customer.updated_at,
      opportunity_stage: '',
      expected_close_date: '',
      amount: 0,
      created_at: customer.created_at,
      days_since_last_follow: 0,
      has_pending_tasks: false,
      is_important: customer.level === 'A'
    }
    const result = analyzeCustomer(ctx)
    if (result.urgency_score >= 70) smartCycleRecommendation.value = '1周'
    else if (result.urgency_score >= 40) smartCycleRecommendation.value = '2周'
    else if (customer.level === 'A') smartCycleRecommendation.value = '1个月'
    else smartCycleRecommendation.value = '3个月'
  } catch (e) { smartCycleRecommendation.value = '' }
}, { immediate: false })

function onCycleChange(val: string) {
  if (val && val.startsWith('💡')) {
    ElMessage.info('已应用智能推荐的回访周期: ' + val.replace('💡 推荐: ', ''))
  }
}

function handleVisibleChange(val: boolean) {
  emit('update:visible', val)
}

async function handleSubmit() {
  submitLoading.value = true
  try {
    if (props.mode === 'edit') {
      await updateFollowUp(form.id, form)
      ElMessage.success('更新成功')
    } else {
      await createFollowUp(form)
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
