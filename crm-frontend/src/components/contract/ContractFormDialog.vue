<template>
  <el-dialog
    :model-value="visible"
    :title="mode === 'edit' ? '编辑合同' : '新建合同'"
    width="900px"
    destroy-on-close
    top="5vh"
    @update:model-value="handleVisibleChange"
  >
    <el-tabs v-model="contractFormTab" type="border-card">
      <!-- Tab1: 基本信息 -->
      <el-tab-pane label="📋 基本信息" name="basic">
        <el-form ref="formRef" :model="form" :rules="formRules" label-width="110px">
          <el-row :gutter="20">
            <el-col :span="12">
              <el-form-item label="合同编号" prop="contract_no">
                <el-input v-model="form.contract_no" placeholder="系统自动生成或手动输入" :disabled="mode === 'edit' && form.contract_no">
                  <template #append v-if="mode !== 'edit' || !form.contract_no">
                    <el-button @click="generateContractNo">自动生成</el-button>
                  </template>
                </el-input>
              </el-form-item>
            </el-col>
            <el-col :span="12">
              <el-form-item label="合同名称" prop="contract_name">
                <el-input v-model="form.contract_name" placeholder="自动生成或手动输入" />
                <div class="form-tip">💡 根据客户和产品明细自动生成，也可手动修改</div>
              </el-form-item>
            </el-col>
          </el-row>

          <el-row :gutter="20">
            <el-col :span="12">
              <el-form-item label="客户" prop="customer_id">
                <el-select
                  v-model="form.customer_id"
                  filterable
                  placeholder="选择客户"
                  style="width:100%"
                  @change="onCustomerChange"
                >
                  <el-option
                    v-for="c in customerOptions"
                    :key="c.id"
                    :label="c.company_name"
                    :value="Number(c.id)"
                  />
                </el-select>
              </el-form-item>
            </el-col>
            <el-col :span="12">
              <el-form-item label="关联商机">
                <el-select
                  v-model="form.opportunity_id"
                  filterable
                  clearable
                  placeholder="选择关联商机(可选)"
                  style="width:100%"
                >
                  <el-option
                    v-for="o in opportunityOptions"
                    :key="o.id"
                    :label="o.name + ' (¥' + (o.amount||0) + ')'"
                    :value="Number(o.id)"
                  />
                </el-select>
              </el-form-item>
            </el-col>
          </el-row>

          <el-row :gutter="20">
            <el-col :span="8">
              <el-form-item label="合同类型">
                <el-select v-model="form.contract_type" style="width:100%">
                  <el-option label="软件销售" value="软件销售" />
                  <el-option label="硬件采购" value="硬件采购" />
                  <el-option label="技术服务" value="技术服务" />
                  <el-option label="软件开发" value="软件开发" />
                  <el-option label="运维服务" value="运维服务" />
                  <el-option label="咨询顾问" value="咨询顾问" />
                  <el-option label="混合合同" value="混合合同" />
                </el-select>
              </el-form-item>
            </el-col>
            <el-col :span="8">
              <el-form-item label="合同模板">
                <el-select v-model="form.template_id" placeholder="选择模板" style="width:100%" @change="onTemplateChange">
                  <el-option label="标准销售合同" value="software" />
                  <el-option label="采购合同" value="hardware" />
                  <el-option label="服务协议(SLA)" value="service" />
                  <el-option label="技术开发合同" value="dev" />
                  <el-option label="保密协议(NDA)" value="nda" />
                  <el-option label="自定义模板" value="custom" />
                </el-select>
              </el-form-item>
            </el-col>
            <el-col :span="8">
              <el-form-item label="签约日期" prop="sign_date">
                <el-date-picker v-model="form.sign_date" type="date" value-format="YYYY-MM-DD" placeholder="选择日期" style="width:100%" />
              </el-form-item>
            </el-col>
          </el-row>

          <el-divider content-position="left">📅 合同期限</el-divider>

          <el-row :gutter="20">
            <el-col :span="8">
              <el-form-item label="开始日期" prop="start_date">
                <el-date-picker v-model="form.start_date" type="date" value-format="YYYY-MM-DD" style="width:100%" />
              </el-form-item>
            </el-col>
            <el-col :span="8">
              <el-form-item label="结束日期" prop="end_date">
                <el-date-picker v-model="form.end_date" type="date" value-format="YYYY-MM-DD" style="width:100%" />
              </el-form-item>
            </el-col>
            <el-col :span="8">
              <el-form-item label="合同期限">
                <el-input :model-value="calculateContractDuration()" disabled placeholder="自动计算" />
              </el-form-item>
            </el-col>
          </el-row>

          <el-alert 
            v-if="form.start_date && form.end_date && new Date(form.end_date) < new Date(form.start_date)" 
            title="⚠️ 结束日期不能早于开始日期" 
            type="error" 
            :closable="false" 
            show-icon 
            style="margin-bottom: 16px"
          />

        </el-form>
      </el-tab-pane>

      <!-- Tab2: 商务信息 -->
      <el-tab-pane label="💰 商务信息" name="business">
        <el-form ref="formRef2" :model="form" label-width="110px">
          <el-row :gutter="20">
            <el-col :span="8">
              <el-form-item label="合同金额" prop="total_amount">
                <el-input-number v-model="form.total_amount" :min="0" :precision="2" :controls="false" style="width:100%" placeholder="0.00">
                  <template #prepend>¥</template>
                </el-input-number>
              </el-form-item>
            </el-col>
            <el-col :span="8">
              <el-form-item label="已付金额">
                <el-input-number :model-value="form.paid_amount || 0" :min="0" :precision="2" disabled style="width:100%" />
              </el-form-item>
            </el-col>
            <el-col :span="8">
              <el-form-item label="待付余额">
                <el-input-number :model-value="(form.total_amount || 0) - (form.paid_amount || 0)" :min="0" :precision="2" disabled style="width:100%" />
              </el-form-item>
            </el-col>
          </el-row>

          <el-row :gutter="20">
            <el-col :span="12">
              <el-form-item label="付款方式">
                <el-select v-model="form.payment_method" clearable placeholder="选择付款方式" style="width:100%">
                  <el-option label="银行转账" value="银行转账" />
                  <el-option label="现金支付" value="现金支付" />
                  <el-option label="支票" value="支票" />
                  <el-option label="银行承兑汇票" value="银行承兑汇票" />
                  <el-option label="商业承兑汇票" value="商业承兑汇票" />
                  <el-option label="信用证(L/C)" value="信用证" />
                  <el-option label="分期付款" value="分期付款" />
                  <el-option label="其他" value="其他" />
                </el-select>
              </el-form-item>
            </el-col>
          </el-row>

          <el-form-item label="交货/服务期限">
            <el-input v-model="form.delivery_period" placeholder="如：合同签订后15个工作日内交付 / 服务期12个月" />
          </el-form-item>

          <el-divider content-position="left">📦 合同产品/服务明细</el-divider>

          <div class="product-items-header">
            <span style="font-weight:600; color:#303133;">明细列表</span>
            <el-button type="primary" size="small" @click="addContractItem">
              <el-icon><Plus /></el-icon> 添加产品
            </el-button>
          </div>

          <el-table 
            :data="form.items || []" 
            style="width: 100%; margin-bottom: 16px" 
            border 
            size="small"
            :summary-method="getProductSummary"
            show-summary
            empty-text="暂无产品，请点击上方按钮添加"
          >
            <el-table-column label="序号" width="55" align="center">
              <template #default="scope">{{ scope.$index + 1 }}</template>
            </el-table-column>
            <el-table-column label="产品/服务名称" min-width="180">
              <template #default="scope">
                <el-select 
                  v-model="scope.row.product_id" 
                  filterable 
                  placeholder="选择产品或输入服务"
                  @change="(val) => onContractProductChange(scope.row, val)"
                  style="width:100%"
                >
                  <el-option 
                    v-for="p in productOptions" 
                    :key="p.id" 
                    :label="p.name + (p.product_code ? ' (' + p.product_code + ')' : '')" 
                    :value="p.id"
                  >
                    <span>{{ p.name }}</span>
                    <span style="color:#909399;float:right;font-size:12px">¥{{ p.sale_price || 0 }}</span>
                  </el-option>
                  <el-option label="[自定义服务项目]" value="__custom__" />
                </el-select>
              </template>
            </el-table-column>
            <el-table-column label="规格型号" width="120">
              <template #default="scope">
                <el-input 
                  v-if="scope.row.product_id === '__custom__'" 
                  v-model="scope.row.specification" 
                  placeholder="规格/描述" 
                  size="small"
                />
                <span v-else>{{ scope.row.specification || '-' }}</span>
              </template>
            </el-table-column>
            <el-table-column label="数量" width="80" align="center">
              <template #default="scope">
                <el-input-number 
                  v-model="scope.row.quantity" 
                  :min="1" 
                  size="small" 
                  controls-position="right"
                  @change="() => calculateRowAmount(scope.row)"
                />
              </template>
            </el-table-column>
            <el-table-column label="单价(元)" width="120" align="right">
              <template #default="scope">
                <el-input-number 
                  v-model="scope.row.unit_price" 
                  :min="0" 
                  :precision="2" 
                  size="small" 
                  controls-position="right"
                  @change="() => calculateRowAmount(scope.row)"
                />
              </template>
            </el-table-column>
            <el-table-column label="小计(元)" width="110" align="right">
              <template #default="scope">
                <strong style="color:#409EFF">¥{{ formatMoney(scope.row.subtotal || 0) }}</strong>
              </template>
            </el-table-column>
            <el-table-column label="操作" width="70" align="center">
              <template #default="scope">
                <el-button 
                  type="danger" 
                  link 
                  size="small" 
                  @click="removeContractItem(scope.$index)"
                >
                  删除
                </el-button>
              </template>
            </el-table-column>
          </el-table>

          <!-- 产品明细汇总 -->
          <div v-if="form.items && form.items.length > 0" class="product-summary-panel">
            <div class="summary-row">
              <div class="summary-item highlight">
                <span class="summary-label">📊 产品合计</span>
                <span class="summary-value">¥{{ formatMoney(getItemsSubtotal()) }}</span>
              </div>
            </div>
            <el-button
              type="primary"
              link
              size="small"
              @click="syncTotalFromItems"
              style="margin-top:8px"
            >
              🔄 同步到合同金额
            </el-button>
          </div>

          <el-alert 
            v-else 
            title="💡 提示：添加产品明细后可自动计算合同总金额，也可手动在上方输入合同金额" 
            type="info" 
            :closable="false" 
            show-icon 
            style="margin-bottom: 16px"
          />

          <el-divider content-position="left">📊 付款计划</el-divider>

          <el-form-item label="付款条件">
            <el-select v-model="form.payment_terms" clearable placeholder="选择付款条件" style="width:100%">
              <el-option label="一次性付清" value="一次性付清" />
              <el-option label="预付100%，发货后验收" value="预付100%" />
              <el-option label="预付30%，发货前40%，验收后30%" value="30-40-30" />
              <el-option label="预付50%，验收后50%" value="50-50" />
              <el-option label="预付20%，到货60%，质保金20%" value="20-60-20" />
              <el-option label="月结30天" value="月结30天" />
              <el-option label="月结60天" value="月结60天" />
              <el-option label="季度结算" value="季度结算" />
              <el-option label="货到付款(COD)" value="货到付款" />
              <el-option label="见票付款" value="见票付款" />
            </el-select>
          </el-form-item>

          <el-form-item label="交货/服务期限">
            <el-input v-model="form.delivery_period" placeholder="如：合同签订后15个工作日内交付 / 服务期12个月" />
          </el-form-item>

        </el-form>
      </el-tab-pane>

      <!-- Tab3: 双方信息 -->
      <el-tab-pane label="👥 双方信息" name="parties">
        <el-form ref="formRef3" :model="form" label-width="110px">
          <el-divider content-position="left">🏢 甲方（客户方）</el-divider>

          <el-row :gutter="20">
            <el-col :span="12">
              <el-form-item label="甲方名称">
                <el-input v-model="form.party_a_name" :placeholder="getCustomerName(form.customer_id)" />
              </el-form-item>
            </el-col>
            <el-col :span="12">
              <el-form-item label="联系人">
                <el-input v-model="form.contact_person" placeholder="客户方联系人姓名" />
              </el-form-item>
            </el-col>
          </el-row>

          <el-row :gutter="20">
            <el-col :span="12">
              <el-form-item label="联系电话">
                <el-input v-model="form.contact_phone" placeholder="手机号或座机" />
              </el-form-item>
            </el-col>
            <el-col :span="12">
              <el-form-item label="联系邮箱">
                <el-input v-model="form.contact_email" placeholder="email@example.com" />
              </el-form-item>
            </el-col>
          </el-row>

          <el-form-item label="甲方地址">
            <el-input v-model="form.address" placeholder="合同履行地/项目地点/邮寄地址" />
          </el-form-item>

          <el-divider content-position="left">🏭 乙方（我方）</el-divider>

          <el-row :gutter="20">
            <el-col :span="12">
              <el-form-item label="乙方代表" prop="signer_name">
                <el-input v-model="form.signer_name" placeholder="我方签约人姓名" />
              </el-form-item>
            </el-col>
            <el-col :span="12">
              <el-form-item label="部门/职位">
                <el-input v-model="form.signer_position" placeholder="如：销售部经理" />
              </el-form-item>
            </el-col>
          </el-row>

          <el-form-item label="乙方联系方式">
            <el-input v-model="form.signer_contact" placeholder="我方联系电话或邮箱" />
          </el-form-item>

        </el-form>
      </el-tab-pane>

      <!-- Tab4: 条款与附件 -->
      <el-tab-pane label="📝 条款与附件" name="terms">
        <el-form ref="formRef4" :model="form" label-width="110px">

          <el-form-item label="特殊条款">
            <el-input v-model="form.special_terms" type="textarea" :rows="4" placeholder="&#10;例如：&#10;1. 质保期为验收合格后12个月&#10;2. 违约金为合同总额的5%&#10;3. 争议解决方式：协商→仲裁&#10;4. 知识产权归属约定&#10;5. 保密条款及期限" />
          </el-form-item>

          <el-form-item label="验收标准">
            <el-input v-model="form.acceptance_criteria" type="textarea" :rows="3" placeholder="项目/产品验收的具体标准和要求..." />
          </el-form-item>

          <el-form-item label="质保条款">
            <el-input v-model="form.warranty_terms" type="textarea" :rows="2" placeholder="质保范围、期限、响应时间等..." />
          </el-form-item>

          <el-divider content-position="left">📎 合同附件</el-divider>

          <el-form-item label="上传附件">
            <el-upload
              class="upload-demo"
              action="#"
              :auto-upload="false"
              :on-change="handleFileChange"
              :file-list="form.attachments || []"
              multiple
              accept=".pdf,.doc,.docx,.xls,.xlsx,.png,.jpg,.jpeg"
            >
              <el-button type="primary"><el-icon><Upload /></el-icon> 选择文件</el-button>
              <template #tip>
                <div class="el-upload__tip">
                  支持 PDF、Word、Excel、图片格式，单个文件不超过10MB
                </div>
              </template>
            </el-upload>
          </el-form-item>

          <el-form-item label="备注说明">
            <el-input v-model="form.remark" type="textarea" :rows="3" placeholder="其他需要备注的信息..." />
          </el-form-item>

        </el-form>
      </el-tab-pane>
    </el-tabs>

    <template #footer>
      <div style="display:flex; justify-content:space-between; align-items:center;">
        <div>
          <el-tag v-if="contractFormTab !== 'basic'" type="info" size="large" @click="contractFormTab = 'basic'" style="cursor:pointer; margin-right:10px">
            ← 上一步
          </el-tag>
          <el-tag v-if="contractFormTab !== 'terms'" type="primary" size="large" @click="nextContractTab()" style="cursor:pointer">
            下一步 →
          </el-tag>
        </div>
        <div>
          <el-button @click="handleCancel">取消</el-button>
          <el-button type="success" :loading="submitLoading" @click="submitForm">
            {{ mode === 'edit' ? '保存修改' : '创建合同' }}
          </el-button>
        </div>
      </div>
    </template>
  </el-dialog>
</template>

<script setup lang="ts">
import { ref, reactive, computed, watch, onMounted } from 'vue'
import { Plus, Upload } from '@element-plus/icons-vue'
import request from '@/api/request'
import { createContract, updateContract } from '@/api/contract'
import { getOpportunityList } from '@/api/opportunity'
import { getCustomerList } from '@/api/customer'
import { getProductList } from '@/api/product'
import { ElMessage } from 'element-plus'

const props = defineProps<{
  visible: boolean
  mode: 'create' | 'edit'
  editId?: number | string | null
  editData?: object | null
  prefillOpportunity?: object | null
}>()

const emit = defineEmits<{
  (e: 'update:visible', value: boolean): void
  (e: 'success'): void
}>()

// 表单状态
const contractFormTab = ref('basic')
const submitLoading = ref(false)
const formRef = ref(null)
const formRef2 = ref(null)
const formRef3 = ref(null)
const formRef4 = ref(null)

// 下拉选项
const customerOptions = ref([])
const opportunityOptions = ref([])
const productOptions = ref([])

// 表单数据
const form = ref<any>({})

// 表单校验规则
const formRules = {
  contract_no: [
    { required: true, message: '请输入或生成合同编号', trigger: 'blur' },
    { max: 50, message: '合同编号最多50个字符', trigger: 'blur' }
  ],
  contract_name: [
    { required: true, message: '请输入合同名称', trigger: 'blur' },
    { min: 2, max: 100, message: '合同名称长度应在2-100个字符之间', trigger: 'blur' }
  ],
  customer_id: [
    { required: true, message: '请选择客户', trigger: 'change' },
    { type: 'number', min: 1, message: '客户ID必须为正整数', trigger: 'change' }
  ],
  opportunity_id: [
    { type: 'number', min: 1, message: '商机ID必须为正整数', trigger: 'change' }
  ],
  sign_date: [
    { required: true, message: '请选择签约日期', trigger: 'change' }
  ],
  start_date: [
    { required: true, message: '请选择开始日期', trigger: 'change' }
  ],
  end_date: [
    { required: true, message: '请选择结束日期', trigger: 'change' }
  ],
  total_amount: [
    { required: true, message: '请输入合同金额', trigger: 'blur' },
    { type: 'number', min: 0, message: '合同金额必须大于或等于0', trigger: 'blur' }
  ],
  contact_phone: [
    { pattern: /^1[3-9]\d{9}$|^0\d{2,3}-?\d{7,8}$/, message: '请输入有效的手机号或座机号', trigger: 'blur' }
  ],
  contact_email: [
    { type: 'email', message: '请输入有效的邮箱地址', trigger: 'blur' }
  ],
  signer_name: [
    { max: 50, message: '签约人姓名最多50个字符', trigger: 'blur' }
  ]
}

// 模板默认值
const templateDefaults: Record<string, any> = {
  software: {
    contract_type: '软件',
    remark: '本合同为标准软件产品销售及实施服务合同，包含软件授权、部署实施、培训及技术支持等条款。'
  },
  hardware: {
    contract_type: '硬件',
    remark: '本合同为硬件设备采购合同，包含设备供应、安装调试、质保及售后服务等条款。'
  },
  service: {
    contract_type: '服务',
    remark: '本合同为技术服务协议，包含技术咨询、运维支持、系统优化等服务内容。'
  },
  mixed: {
    contract_type: '混合',
    remark: '本合同为软硬件综合采购合同，包含软硬件产品供应、集成实施及综合服务等条款。'
  }
}

// 工具函数：格式化金额
const formatMoney = (v: any) => {
  return v != null ? Number(v).toLocaleString('zh-CN', { minimumFractionDigits: 2, maximumFractionDigits: 2 }) : '0.00'
}

// 获取客户名称
const getCustomerName = (id: any) => {
  const c = customerOptions.value.find((x: any) => x.id === id)
  return c ? c.company_name : (id || '-')
}

// 监听 visible 变化，初始化表单
watch(() => props.visible, (newVal) => {
  if (newVal) {
    initForm()
  }
})

// 初始化表单数据
const initForm = () => {
  contractFormTab.value = 'basic'
  
  // 获取今天的日期（YYYY-MM-DD格式）
  const today = new Date().toISOString().slice(0, 10)
  
  // 计算1年后的日期
  const oneYearLater = new Date()
  oneYearLater.setFullYear(oneYearLater.getFullYear() + 1)
  const endDate = oneYearLater.toISOString().slice(0, 10)

  if (props.mode === 'edit' && props.editData) {
    // 编辑模式：使用传入的数据
    form.value = { ...props.editData }
  } else {
    // 新建模式：初始化空表单
    form.value = {
      contract_no: '',
      contract_name: '',
      customer_id: null,
      opportunity_id: null,
      contract_type: '软件销售',
      template_id: 'software',
      total_amount: 0,
      paid_amount: 0,
      start_date: today,
      end_date: endDate,
      sign_date: today,
      signer_name: '',
      signer_position: '',
      signer_contact: '',
      contact_person: '',
      contact_phone: '',
      contact_email: '',
      address: '',
      party_a_name: '',
      payment_method: '',
      payment_terms: '',
      delivery_period: '',
      special_terms: '',
      acceptance_criteria: '',
      warranty_terms: '',
      items: [],
      attachments: [],
      remark: ''
    }

    // 如果有商机预填充数据
    if (props.prefillOpportunity) {
      applyPrefillOpportunity(props.prefillOpportunity as any)
    }

    // 自动生成合同编号
    generateContractNo()
  }
}

// 应用商机预填充
const applyPrefillOpportunity = (opportunity: any) => {
  if (!opportunity) return
  
  // 填充客户ID
  if (opportunity.customer_id) {
    form.value.customer_id = opportunity.customer_id
    // 自动填充甲方信息
    const customer = customerOptions.value.find((c: any) => c.id === opportunity.customer_id)
    if (customer) {
      form.value.party_a_name = customer.company_name
      form.value.contact_person = customer.contact_person || ''
      form.value.contact_phone = customer.phone || ''
      form.value.address = customer.address || ''
    }
  }
  
  // 填充关联商机ID
  if (opportunity.id) {
    form.value.opportunity_id = opportunity.id
  }
  
  // 填充合同名称（基于商机名称）
  if (opportunity.name) {
    form.value.contract_name = opportunity.name + ' - 转合同'
  }
  
  // 填充合同金额
  if (opportunity.amount && Number(opportunity.amount) > 0) {
    form.value.total_amount = Number(opportunity.amount)
  }
  
  // 如果商机有产品明细，也复制过来
  if (opportunity.items && Array.isArray(opportunity.items) && opportunity.items.length > 0) {
    form.value.items = opportunity.items.map((item: any) => ({
      id: item.id || Date.now() + Math.random(),
      product_id: item.product_id || null,
      product_name: item.product_name || '',
      specification: item.specification || '',
      quantity: item.quantity || 1,
      unit_price: item.unit_price || 0,
      subtotal: (item.quantity || 1) * (item.unit_price || 0)
    }))
  }
  
  ElMessage.info('已从商机自动填充基本信息')
}

// 加载客户选项
const loadCustomers = async () => {
  try {
    const res = await getCustomerList({ page: 1, size: 500, status: 1 })
    customerOptions.value = res.data?.items || []
  } catch (e) {
    if (e.name !== 'CanceledError' && e.message !== 'canceled' && e.code !== 'ERR_CANCELED') {
      console.error(e)
    }
  }
}

// 加载商机选项
const loadOpportunities = async () => {
  try {
    const res = await getOpportunityList({ page: 1, size: 200, status: [0, 1] })
    opportunityOptions.value = res.data?.items || []
  } catch (e) {
    if (e.name !== 'CanceledError' && e.message !== 'canceled' && e.code !== 'ERR_CANCELED') {
      console.error(e)
    }
  }
}

// 加载产品选项
const loadProducts = async () => {
  try {
    const res = await getProductList({ page: 1, size: 500, status: 1 })
    productOptions.value = res.data?.items || []
  } catch (e) { console.error(e) }
}

// 合同编号自动生成
const generateContractNo = () => {
  const now = new Date()
  const year = now.getFullYear()
  const month = String(now.getMonth() + 1).padStart(2, '0')
  const day = String(now.getDate()).padStart(2, '0')
  const random = Math.floor(Math.random() * 1000).toString().padStart(3, '0')
  form.value.contract_no = 'HT' + year + month + day + '-' + random
  ElMessage.success('已生成合同编号：' + form.value.contract_no)
}

// 计算合同期限
const calculateContractDuration = () => {
  if (!form.value.start_date || !form.value.end_date) return '-'
  const start = new Date(form.value.start_date)
  const end = new Date(form.value.end_date)
  const diffTime = Math.abs(end - start)
  const diffDays = Math.ceil(diffTime / (1000 * 60 * 60 * 24))
  
  if (diffDays < 30) return diffDays + '天'
  if (diffDays < 365) return Math.floor(diffDays / 30) + '个月'
  const years = Math.floor(diffDays / 365)
  const months = Math.floor((diffDays % 365) / 30)
  return years > 0 ? (months > 0 ? years + '年' + months + '个月' : years + '年') : months + '个月'
}

// 计算含税金额
const calculateTaxIncludedAmount = () => {
  return Number(form.value.total_amount || 0)
}

// Tab切换
const nextContractTab = () => {
  const tabs = ['basic', 'business', 'parties', 'terms']
  const currentIndex = tabs.indexOf(contractFormTab.value)
  if (currentIndex < tabs.length - 1) {
    contractFormTab.value = tabs[currentIndex + 1]
  }
}

// 客户变更时自动填充甲方信息
const onCustomerChange = (customerId: any) => {
  const customer = customerOptions.value.find((c: any) => c.id === customerId)
  if (customer) {
    form.value.party_a_name = customer.company_name
    form.value.contact_person = customer.contact_person || ''
    form.value.contact_phone = customer.phone || ''
    form.value.address = customer.address || ''
  }
  autoGenerateContractName()
}

// 自动生成合同名称（根据客户+产品）
const autoGenerateContractName = () => {
  const customerId = form.value.customer_id
  
  let customerName = ''
  if (customerId) {
    const customer = customerOptions.value.find((c: any) => c.id === customerId)
    if (customer) {
      customerName = customer.company_name || ''
    }
  }
  
  let productNames: string[] = []
  if (form.value.items && form.value.items.length > 0) {
    productNames = form.value.items
      .filter((item: any) => item.product_name && item.product_id !== '__custom__')
      .slice(0, 2)
      .map((item: any) => item.product_name)
    
    const customItems = form.value.items.filter((item: any) => 
      item.product_id === '__custom__' && item.product_name
    )
    if (customItems.length > 0) {
      productNames.push(customItems[0].product_name)
      productNames = productNames.slice(0, 2)
    }
  }
  
  let contractName = ''
  
  if (customerName && productNames.length > 0) {
    const productsStr = productNames.join('/')
    contractName = customerName + ' ' + productsStr + ' 采购合同'
  } else if (customerName) {
    contractName = customerName + ' 采购合同'
  } else if (productNames.length > 0) {
    const productsStr = productNames.join('/')
    contractName = productsStr + ' 销售合同'
  }
  
  if (contractName) {
    form.value.contract_name = contractName
  }
}

// 添加合同产品行
const addContractItem = () => {
  if (!form.value.items) {
    form.value.items = []
  }
  form.value.items.push({
    id: Date.now(),
    product_id: null,
    product_name: '',
    specification: '',
    quantity: 1,
    unit_price: 0,
    subtotal: 0
  })
}

// 删除合同产品行
const removeContractItem = (index: number) => {
  form.value.items.splice(index, 1)
  autoGenerateContractName()
}

// 合同产品变更时自动填充信息
const onContractProductChange = (row: any, productId: any) => {
  if (productId === '__custom__') {
    row.product_name = ''
    row.specification = ''
    row.unit_price = 0
  } else {
    const product = productOptions.value.find((p: any) => p.id === productId)
    if (product) {
      row.product_name = product.name
      row.specification = product.specification || product.model || ''
      row.unit_price = Number(product.sale_price) || 0
      calculateRowAmount(row)
    }
  }
  autoGenerateContractName()
}

// 计算单行小计
const calculateRowAmount = (row: any) => {
  const quantity = Number(row.quantity) || 0
  const unitPrice = Number(row.unit_price) || 0
  row.subtotal = quantity * unitPrice
}

// 计算单行税额
const calculateRowTax = (row: any): number => {
  return 0
}

// 获取产品合计（不含税）
const getItemsSubtotal = () => {
  if (!form.value.items || form.value.items.length === 0) return 0
  return form.value.items.reduce((sum: number, item: any) => sum + (Number(item.subtotal) || 0), 0)
}

// 获取总税额
const getItemsTotalTax = () => {
  return 0
}

// 获取含税总计
const getItemsTotalWithTax = () => {
  return getItemsSubtotal()
}

// 同步产品总计到合同金额
const syncTotalFromItems = () => {
  if (!form.value.items || form.value.items.length === 0) return
  const subtotal = getItemsSubtotal()
  form.value.total_amount = subtotal
  ElMessage.success('已同步合同金额：¥' + formatMoney(subtotal))
}

// 表格汇总方法
const getProductSummary = ({ columns, data }: any) => {
  const sums: string[] = []
  columns.forEach((column: any, index: number) => {
    if (index === 0) {
      sums[index] = '合计'
      return
    }
    if (index === 4) {
      const values = data.map((item: any) => Number(item.subtotal) || 0)
      sums[index] = '¥' + formatMoney(values.reduce((prev: number, curr: number) => prev + curr, 0))
    } else {
      sums[index] = ''
    }
  })
  return sums
}

// 模板变更处理
const onTemplateChange = (val: string) => {
  if (val && templateDefaults[val]) {
    form.value.contract_type = templateDefaults[val].contract_type
    form.value.remark = templateDefaults[val].remark
  }
}

// 文件上传处理
const handleFileChange = (file: any) => {
  if (!form.value.attachments) {
    form.value.attachments = []
  }
  form.value.attachments.push({
    name: file.name,
    size: file.size,
    raw: file.raw
  })
}

// 提交表单
const submitForm = async () => {
  try {
    const valid = await formRef.value?.validate().catch(() => false)
    if (!valid) return

    submitLoading.value = true

    // 数据清洗：确保整数字段为number类型，空字符串转为null
    const payload = { ...form.value }

    // 整数字段清洗
    const intFields = ['customer_id', 'opportunity_id', 'quotation_id', 'template_id']
    intFields.forEach(field => {
      const val = payload[field]
      if (val === '' || val === 'null' || val === 'undefined') {
        payload[field] = null
      } else if (typeof val === 'string') {
        const num = parseInt(val, 10)
        payload[field] = isNaN(num) ? null : num
      } else if (val === undefined) {
        payload[field] = null
      }
    })

    // 浮点数字段清洗
    const floatFields = ['total_amount', 'paid_amount']
    floatFields.forEach(field => {
      const val = payload[field]
      if (val === '' || val === 'null' || val === 'undefined') {
        payload[field] = null
      } else if (typeof val === 'string') {
        const num = parseFloat(val)
        payload[field] = isNaN(num) ? null : num
      } else if (val === undefined) {
        payload[field] = null
      }
    })

    // 移除前端自定义字段，避免后端报错
    delete payload.items
    delete payload.attachments

    if (props.mode === 'edit') {
      const contractId = props.editId || (props.editData as any)?.id
      if (!contractId) {
        ElMessage.error('合同ID不存在，无法保存')
        submitLoading.value = false
        return
      }
      await updateContract(contractId, payload)
      ElMessage.success('更新成功')
    } else {
      await createContract(payload)
      ElMessage.success('创建成功')
    }

    emit('update:visible', false)
    emit('success')
  } catch (e: any) {
    const errorMsg = e.response?.data?.message || e.response?.data?.detail || '操作失败'
    ElMessage.error(errorMsg)
  } finally {
    submitLoading.value = false
  }
}

// 取消操作
const handleCancel = () => {
  emit('update:visible', false)
}

// 处理弹窗可见性变化
const handleVisibleChange = (value: boolean) => {
  emit('update:visible', value)
}

// 组件挂载时加载数据
onMounted(() => {
  loadCustomers()
  loadOpportunities()
  loadProducts()
})
</script>

<style scoped>
/* 表单提示文字 */
.form-tip {
  font-size: 12px;
  color: #909399;
  margin-top: 4px;
  line-height: 1.4;
}

/* 合同产品明细样式 */
.product-items-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 12px;
  padding: 8px 12px;
  background-color: #f5f7fa;
  border-radius: 6px;
}

.product-summary-panel {
  margin-top: 16px;
  padding: 16px;
  background: linear-gradient(135deg, #f0f9eb 0%, #ecf5ff 100%);
  border-radius: 8px;
  border: 1px solid #e1f3d8;
}

.summary-row {
  display: flex;
  gap: 20px;
  align-items: center;
}

.summary-item {
  display: flex;
  flex-direction: column;
  gap: 4px;
  padding: 10px 20px;
  border-radius: 6px;
  background: white;
  box-shadow: 0 2px 4px rgba(0, 0, 0, 0.05);
  min-width: 180px;
}

.summary-item.highlight {
  background: linear-gradient(135deg, #409eff 0%, #66b1ff 100%);
  color: white;
}

.summary-item.success {
  background: linear-gradient(135deg, #67c23a 0%, #85ce61 100%);
  color: white;
}

.summary-label {
  font-size: 13px;
  opacity: 0.9;
}

.summary-value {
  font-size: 22px;
  font-weight: 700;
}
</style>
