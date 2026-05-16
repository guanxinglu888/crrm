<template>
  <el-dialog :model-value="visible" :title="dialogTitle" width="900px" top="5vh" destroy-on-close @update:model-value="$emit('update:visible', $event)" @closed="handleClosed">
    <el-tabs v-model="opportunityFormTab" type="border-card">
      <el-tab-pane label="📋 基本信息" name="basic">
        <el-form :model="form" :rules="rules" ref="formRef" label-width="120px">
          <el-row :gutter="20">
            <el-col :span="12">
              <el-form-item label="商机编号">
                <el-input v-model="form.opportunity_no" disabled>
                  <template #prefix><span style="color: #909399;">#</span></template>
                </el-input>
                <div class="form-tip">系统自动生成，不可修改</div>
              </el-form-item>
            </el-col>
            <el-col :span="12">
              <el-form-item label="商机名称" prop="name">
                <el-input v-model="form.name" placeholder="选择客户和产品后可自动生成" />
                <div class="form-tip">可根据客户+产品自动生成，也可手动输入</div>
              </el-form-item>
            </el-col>
            <el-col :span="12">
              <el-form-item label="客户" prop="customer_id">
                <el-select v-model="form.customer_id" filterable placeholder="选择客户" style="width: 100%" @change="onCustomerChange">
                  <el-option v-for="c in customerOptions" :key="c.id" :label="c.company_name" :value="c.id" />
                </el-select>
              </el-form-item>
            </el-col>
            <el-col :span="12">
              <el-form-item label="负责人">
                <el-select v-model="form.owner_id" filterable clearable placeholder="选择负责人" style="width: 100%">
                  <el-option v-for="u in userOptions" :key="u.id" :label="u.real_name || u.username" :value="u.id" />
                </el-select>
              </el-form-item>
            </el-col>
            <el-col :span="12">
              <el-form-item label="阶段">
                <el-select v-model="form.stage" style="width: 100%" @change="handleStageChange">
                  <el-option label="初步接触" value="初步接触" />
                  <el-option label="需求确认" value="需求确认" />
                  <el-option label="方案报价" value="方案报价" />
                  <el-option label="谈判审核" value="谈判审核" />
                  <el-option label="赢单" value="赢单" />
                  <el-option label="输单" value="输单" />
                </el-select>
              </el-form-item>
            </el-col>
            <el-col :span="12">
              <el-form-item label="优先级">
                <el-select v-model="form.priority" placeholder="选择优先级" style="width: 100%">
                  <el-option label="🔴 高" value="高" />
                  <el-option label="🟡 中" value="中" />
                  <el-option label="🟢 低" value="低" />
                </el-select>
              </el-form-item>
            </el-col>
            <el-col :span="24">
              <el-form-item label="成功率">
                <div style="display: flex; align-items: center; gap: 16px;">
                  <el-slider v-model="form.probability" :min="0" :max="100" :step="5" show-input :show-input-controls="false" input-size="small" style="flex: 1;" />
                  <span style="font-weight: 600; color: #409EFF; min-width: 45px;">{{ form.probability }}%</span>
                </div>
                <div class="form-tip">拖动滑块调整成交概率，切换阶段时会自动调整</div>
              </el-form-item>
            </el-col>
            <el-col :span="12">
              <el-form-item label="预计金额">
                <el-input-number v-model="form.amount" :min="0" :precision="2" :controls="false" style="width: 100%" placeholder="请输入金额">
                  <template #prepend>¥</template>
                </el-input-number>
              </el-form-item>
            </el-col>
            <el-col :span="12">
              <el-form-item label="预计成交日期">
                <el-date-picker v-model="form.expected_close_date" type="date" value-format="YYYY-MM-DD" style="width: 100%" />
              </el-form-item>
            </el-col>
          </el-row>
        </el-form>
      </el-tab-pane>

      <el-tab-pane label="👥 客户与产品" name="customer_product">
        <el-form :model="form" label-width="120px">
          <el-row :gutter="20">
            <el-col :span="12">
              <el-form-item label="决策人">
                <el-input v-model="form.decision_maker" placeholder="客户方决策人姓名" />
              </el-form-item>
            </el-col>
            <el-col :span="12">
              <el-form-item label="决策人职位">
                <el-input v-model="form.decision_maker_position" placeholder="如：总经理、采购经理等" />
              </el-form-item>
            </el-col>
            <el-col :span="12">
              <el-form-item label="决策人电话">
                <el-input v-model="form.decision_maker_phone" placeholder="决策人联系电话" />
              </el-form-item>
            </el-col>
            <el-col :span="12">
              <el-form-item label="来源渠道">
                <el-select v-model="form.source" placeholder="选择来源" clearable style="width: 100%">
                  <el-option label="官网咨询" value="官网咨询" />
                  <el-option label="电话营销" value="电话营销" />
                  <el-option label="客户转介绍" value="客户转介绍" />
                  <el-option label="展会活动" value="展会活动" />
                  <el-option label="网络推广" value="网络推广" />
                  <el-option label="合作伙伴" value="合作伙伴" />
                  <el-option label="其他" value="其他" />
                </el-select>
              </el-form-item>
            </el-col>
            <el-col :span="12">
              <el-form-item label="下次跟进时间">
                <el-date-picker v-model="form.next_follow_up" type="datetime" value-format="YYYY-MM-DD HH:mm:ss" style="width: 100%" />
              </el-form-item>
            </el-col>
            <el-col :span="12">
              <el-form-item label="预计签约日期">
                <el-date-picker v-model="form.expected_sign_date" type="date" value-format="YYYY-MM-DD" style="width: 100%" />
              </el-form-item>
            </el-col>
            <el-col :span="24">
              <el-form-item label="关联产品">
                <el-select
                  v-model="form.product_ids"
                  multiple
                  filterable
                  placeholder="请选择产品（可多选）"
                  style="width: 100%"
                  @change="autoGenerateOpportunityName"
                >
                  <el-option
                    v-for="product in productOptions"
                    :key="product.id"
                    :label="product.name + (product.product_code ? ' (' + product.product_code + ')' : '')"
                    :value="product.id"
                  />
                </el-select>
                <div class="form-tip">选择产品后可自动生成商机名称</div>
              </el-form-item>
            </el-col>
            <el-col :span="24">
              <el-form-item label="客户需求描述">
                <el-input v-model="form.customer_requirement" type="textarea" :rows="4" placeholder="请详细描述客户的核心需求、业务痛点和期望解决方案..." />
              </el-form-item>
            </el-col>
          </el-row>
        </el-form>
      </el-tab-pane>

      <el-tab-pane label="⚔️ 竞争分析" name="competition">
        <el-form :model="form" label-width="120px">
          <el-row :gutter="20">
            <el-col :span="24">
              <el-form-item label="竞争对手">
                <el-select
                  v-model="form.competitorList"
                  multiple
                  filterable
                  allow-create
                  default-first-option
                  placeholder="请选择或输入竞争对手"
                  style="width: 100%"
                >
                  <el-option
                    v-for="comp in competitorOptions"
                    :key="comp.id"
                    :label="comp.name"
                    :value="comp.name"
                  />
                </el-select>
              </el-form-item>
            </el-col>
            <el-col :span="24">
              <el-form-item label="我们的优势">
                <el-input v-model="form.our_advantage" type="textarea" :rows="3" placeholder="请描述我们相对于竞争对手的核心优势..." />
              </el-form-item>
            </el-col>
            <el-col :span="24">
              <el-form-item label="竞争策略">
                <el-input v-model="form.competition_strategy" type="textarea" :rows="3" placeholder="请描述针对该商机的竞争策略和应对方案..." />
              </el-form-item>
            </el-col>
            <el-col :span="12">
              <el-form-item label="风险等级">
                <el-select v-model="form.risk_level" placeholder="评估风险等级" style="width: 100%">
                  <el-option label="🟢 低风险" value="低" />
                  <el-option label="🟡 中风险" value="中" />
                  <el-option label="🔴 高风险" value="高" />
                </el-select>
              </el-form-item>
            </el-col>
            <el-col :span="12">
              <el-form-item label="风险评估参考">
                <div class="form-tip" style="line-height: 1.8; padding: 8px 0;">
                  低：客户意向明确、预算充足、决策链短<br/>
                  中：存在一定不确定性、需持续跟进<br/>
                  高：竞争激烈、客户犹豫、预算不明
                </div>
              </el-form-item>
            </el-col>
            <el-col :span="24">
              <el-form-item label="风险说明">
                <el-input v-model="form.risk_notes" type="textarea" :rows="3" placeholder="请详细说明可能存在的风险因素及应对措施..." />
              </el-form-item>
            </el-col>
            <el-col :span="24">
              <el-form-item label="备注">
                <el-input v-model="form.remark" type="textarea" :rows="2" placeholder="其他需要备注的信息..." />
              </el-form-item>
            </el-col>
          </el-row>
        </el-form>
      </el-tab-pane>
    </el-tabs>
    <template #footer>
      <div style="display: flex; justify-content: space-between; width: 100%;">
        <div>
          <el-button @click="prevOpportunityTab" :disabled="opportunityFormTab === 'basic'">上一步</el-button>
          <el-button @click="nextOpportunityTab" :disabled="opportunityFormTab === 'competition'">下一步</el-button>
        </div>
        <div>
          <el-button @click="$emit('update:visible', false)">取消</el-button>
          <el-button type="primary" @click="handleSubmit" :loading="submitLoading">{{ submitBtnText }}</el-button>
        </div>
      </div>
    </template>
  </el-dialog>
</template>

<script setup lang="ts">
import { ref, reactive, computed, watch } from 'vue'
import { ElMessage } from 'element-plus'
import request from '@/api/request'
import { createOpportunity, updateOpportunity } from '@/api/opportunity'
import { getProductList } from '@/api/product'
import { cleanFormData, fieldTypes } from '@/utils/formCleaner'

const props = defineProps<{
  visible: boolean
  mode?: 'create' | 'edit'
  editData?: any
  prefillCustomer?: any
}>()

const emit = defineEmits<{
  'update:visible': [value: boolean]
  success: []
}>()

const formRef = ref()
const submitLoading = ref(false)
const opportunityFormTab = ref('basic')
const customerOptions = ref([])
const userOptions = ref([])
const productOptions = ref([])
const competitorOptions = ref([])

const dialogTitle = computed(() => {
  if (props.mode === 'edit') return '编辑商机'
  if (props.prefillCustomer) return '快速转商机'
  return '新建商机'
})

const submitBtnText = computed(() => {
  if (props.mode === 'edit') return '确定'
  if (props.prefillCustomer) return '确认转商机'
  return '确定'
})

const form = reactive({
  id: null,
  opportunity_no: '',
  name: '',
  customer_id: null as number | null,
  amount: null,
  stage: '',
  probability: 20,
  expected_close_date: '',
  owner_id: null as number | null,
  priority: '中',
  source: '',
  decision_maker: '',
  decision_maker_position: '',
  decision_maker_phone: '',
  expected_sign_date: '',
  next_follow_up: '',
  customer_requirement: '',
  product_ids: [] as number[],
  remark: '',
  competitorList: [] as string[],
  our_advantage: '',
  competition_strategy: '',
  risk_level: '中',
  risk_notes: ''
})

const rules = {
  name: [{ required: true, message: '请输入商机名称', trigger: 'blur' }],
  customer_id: [{ required: true, message: '请选择客户', trigger: 'blur' }]
}

function generateOpportunityNo(): string {
  const now = new Date()
  const year = now.getFullYear()
  const month = String(now.getMonth() + 1).padStart(2, '0')
  const day = String(now.getDate()).padStart(2, '0')
  const random = String(Math.floor(Math.random() * 999) + 1).padStart(3, '0')
  return 'SJ' + year + month + day + '-' + random
}

function resetForm() {
  opportunityFormTab.value = 'basic'
  Object.assign(form, {
    id: null,
    opportunity_no: generateOpportunityNo(),
    name: '',
    customer_id: null,
    amount: null,
    stage: '',
    probability: 20,
    expected_close_date: '',
    owner_id: null,
    priority: '中',
    source: '',
    decision_maker: '',
    decision_maker_position: '',
    decision_maker_phone: '',
    expected_sign_date: '',
    next_follow_up: '',
    customer_requirement: '',
    product_ids: [],
    remark: '',
    competitorList: [],
    our_advantage: '',
    competition_strategy: '',
    risk_level: '中',
    risk_notes: ''
  })
}

watch(() => props.visible, async (val) => {
  if (!val) return
  await loadBaseData()
  if (props.mode === 'edit' && props.editData) {
    fillEditData(props.editData)
  } else if (props.prefillCustomer) {
    fillPrefillData(props.prefillCustomer)
  } else {
    resetForm()
  }
})

async function loadBaseData() {
  try {
    const [customerRes, userRes, productRes, competitorRes] = await Promise.allSettled([
      getCustomerList({ page: 1, size: 500, status: 1 }),
      request.get('/user/list'),
      getProductList({ page: 1, size: 200 }),
      request.get('/competitor/list', { params: { page: 1, size: 100, status: 'active' } })
    ])
    if (customerRes.status === 'fulfilled') customerOptions.value = customerRes.value.data?.items || []
    if (userRes.status === 'fulfilled') userOptions.value = userRes.value.data?.items || []
    if (productRes.status === 'fulfilled') productOptions.value = productRes.value.items || []
    if (competitorRes.status === 'fulfilled') competitorOptions.value = competitorRes.value.data?.items || []
  } catch(e) { console.error('加载基础数据失败:', e) }
}

function fillPrefillData(customer: any) {
  resetForm()
  form.name = customer.company_name + '商机'
  form.customer_id = customer.id
  form.stage = '需求确认'
  form.remark = '来源: 客户转化\n行业: ' + (customer.industry || '') + '\n联系人: ' + (customer.contact_person || '') + '\n电话: ' + (customer.phone || '')
}

function fillEditData(row: any) {
  resetForm()
  opportunityFormTab.value = 'basic'
  const competitorArr = row.competitor ? row.competitor.split(/[,，]/).map(s => s.trim()).filter(Boolean) : []
  const productIdsArr = row.product_info ? row.product_info.split(',').map(s => parseInt(s.trim())).filter(id => !isNaN(id)) : []
  Object.assign(form, {
    ...row,
    opportunity_no: row.opportunity_no || '',
    competitorList: competitorArr,
    product_ids: productIdsArr,
    priority: row.priority || '中',
    decision_maker_position: row.decision_maker_position || '',
    decision_maker_phone: row.decision_maker_phone || '',
    our_advantage: row.our_advantage || '',
    competition_strategy: row.competition_strategy || '',
    risk_level: row.risk_level || '中',
    risk_notes: row.risk_notes || ''
  })
}

function nextOpportunityTab() {
  const tabOrder = ['basic', 'customer_product', 'competition']
  const currentIndex = tabOrder.indexOf(opportunityFormTab.value)
  if (currentIndex < tabOrder.length - 1) {
    opportunityFormTab.value = tabOrder[currentIndex + 1]
  }
}

function prevOpportunityTab() {
  const tabOrder = ['basic', 'customer_product', 'competition']
  const currentIndex = tabOrder.indexOf(opportunityFormTab.value)
  if (currentIndex > 0) {
    opportunityFormTab.value = tabOrder[currentIndex - 1]
  }
}

function autoGenerateOpportunityName() {
  if (!form.customer_id || !form.product_ids || form.product_ids.length === 0) return
  const customer = customerOptions.value.find(c => c.id === form.customer_id)
  const productNames = form.product_ids.map(pid => {
    const p = productOptions.value.find(x => x.id === pid)
    return p ? p.name : ''
  }).filter(Boolean)
  if (customer && productNames.length > 0) {
    form.name = customer.company_name + '-' + productNames.join('+') + '-商机'
  }
}

function onCustomerChange() {
  autoGenerateOpportunityName()
}

function handleStageChange(val: string) {
  const stageProbabilityMap: Record<string, number> = {
    '初步接触': 10,
    '需求确认': 30,
    '方案报价': 50,
    '谈判审核': 70,
    '赢单': 100,
    '输单': 0
  }
  if (stageProbabilityMap[val] !== undefined) {
    form.probability = stageProbabilityMap[val]
  }
}

async function handleSubmit() {
  if (!formRef.value) return
  await formRef.value.validate(async (valid: boolean) => {
    if (!valid) return
    submitLoading.value = true
    try {
      const submitData = { ...form }
      submitData.competitor = form.competitorList.join(',')
      delete submitData.competitorList
      submitData.product_info = form.product_ids.join(',')
      delete submitData.product_ids
      const cleaned = cleanFormData(submitData, fieldTypes.opportunity.int, fieldTypes.opportunity.float)

      if (props.mode === 'edit') {
        await updateOpportunity(form.id, cleaned)
        ElMessage.success('更新成功')
      } else if (props.prefillCustomer) {
        await request.post('/customer/' + props.prefillCustomer.id + '/to-opportunity', cleaned)
        ElMessage.success('转商机成功！')
      } else {
        await createOpportunity(cleaned)
        ElMessage.success('创建成功')
      }

      emit('update:visible', false)
      emit('success')
    } catch (e: any) {
      const msg = props.mode === 'edit' ? '更新失败' : (props.prefillCustomer ? '转商机失败' : '创建失败')
      ElMessage.error(msg + ': ' + (e.response?.data?.detail || e.message || '未知错误'))
    } finally {
      submitLoading.value = false
    }
  })
}

function handleClosed() {
  opportunityFormTab.value = 'basic'
}
</script>

<style scoped>
.form-tip {
  font-size: 12px;
  color: #909399;
  margin-top: 4px;
  line-height: 1.4;
}
</style>
