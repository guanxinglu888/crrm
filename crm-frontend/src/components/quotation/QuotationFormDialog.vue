<template>
  <el-dialog
    :model-value="visible"
    :title="dialogTitle"
    width="900px"
    destroy-on-close
    top="5vh"
    @update:model-value="(val) => emit('update:visible', val)"
    @close="handleClose"
  >
    <el-tabs v-model="quotationFormTab" type="border-card">
      <!-- Tab1: 基本信息 -->
      <el-tab-pane label="基本信息" name="basic">
        <el-form :model="formData" label-width="110px">
          <el-row :gutter="20">
            <el-col :span="12">
              <el-form-item label="报价编号">
                <el-input id="quotation_no" v-model="formData.quotation_no" placeholder="系统自动生成或手动输入" :disabled="mode === 'edit' && formData.quotation_no">
                  <template #append v-if="mode !== 'edit' || !formData.quotation_no">
                    <el-button @click="generateQuotationNo">自动生成</el-button>
                  </template>
                </el-input>
              </el-form-item>
            </el-col>
            <el-col :span="12">
              <el-form-item label="报价名称">
                <el-input id="quotation_name" v-model="formData.quotation_name" placeholder="自动生成或手动输入" />
                <div class="form-tip">根据客户和产品明细自动生成</div>
              </el-form-item>
            </el-col>
          </el-row>

          <el-row :gutter="20">
            <el-col :span="12">
              <el-form-item label="客户" required>
                <el-select id="customer_id" v-model="formData.customer_id" filterable placeholder="选择客户" style="width:100%" @change="onCustomerChange">
                  <el-option v-for="c in customers" :key="c.id" :label="c.company_name" :value="c.id" />
                </el-select>
              </el-form-item>
            </el-col>
            <el-col :span="12">
              <el-form-item label="关联商机">
                <el-select id="opportunity_id" v-model="formData.opportunity_id" filterable clearable placeholder="选择关联商机(可选)" style="width:100%">
                  <el-option v-for="o in opportunities" :key="o.id" :label="o.name + ' (¥' + (o.amount||0) + ')'" :value="o.id" />
                </el-select>
              </el-form-item>
            </el-col>
          </el-row>

          <el-row :gutter="20">
            <el-col :span="8">
              <el-form-item label="有效期至">
                <el-date-picker id="valid_until" v-model="formData.valid_until" type="date" value-format="YYYY-MM-DD" style="width:100%" />
              </el-form-item>
            </el-col>
            <el-col :span="8">
              <el-form-item label="报价状态">
                <el-select id="status" v-model="formData.status" style="width:100%">
                  <el-option label="草稿" :value="0" />
                  <el-option label="已发送" :value="1" />
                  <el-option label="已确认" :value="2" />
                  <el-option label="已拒绝" :value="3" />
                  <el-option label="已过期" :value="4" />
                </el-select>
              </el-form-item>
            </el-col>
            <el-col :span="8">
              <el-form-item label="折扣率">
                <el-input-number id="discount" v-model="formData.discount" :min="0.5" :max="1" :step="0.05" :precision="2" style="width:100%" />
              </el-form-item>
            </el-col>
          </el-row>

          <el-divider content-position="left">联系信息</el-divider>

          <el-row :gutter="20">
            <el-col :span="8">
              <el-form-item label="联系人">
                <el-input id="contact_person" v-model="formData.contact_person" placeholder="客户方联系人" />
              </el-form-item>
            </el-col>
            <el-col :span="8">
              <el-form-item label="联系电话">
                <el-input id="contact_phone" v-model="formData.contact_phone" placeholder="手机号或座机" />
              </el-form-item>
            </el-col>
            <el-col :span="8">
              <el-form-item label="联系邮箱">
                <el-input id="contact_email" v-model="formData.contact_email" placeholder="email@example.com" />
              </el-form-item>
            </el-col>
          </el-row>
        </el-form>
      </el-tab-pane>

      <!-- Tab2: 商务与付款 -->
      <el-tab-pane label="商务与付款" name="business">
        <el-form :model="formData" label-width="110px">
          <el-row :gutter="20">
            <el-col :span="24">
              <el-form-item label="付款条件">
                <el-select id="payment_terms" v-model="formData.payment_terms" placeholder="选择付款方式" clearable style="width:100%">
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
            </el-col>
          </el-row>

          <el-form-item label="交货/服务期限">
            <el-input id="delivery_period" v-model="formData.delivery_period" placeholder="如：合同签订后15个工作日内交付 / 服务期12个月" />
          </el-form-item>

          <el-form-item label="货币单位">
            <el-radio-group id="currency" v-model="formData.currency" size="small">
              <el-radio-button value="CNY">CNY 人民币</el-radio-button>
              <el-radio-button value="USD">USD 美元</el-radio-button>
              <el-radio-button value="EUR">EUR 欧元</el-radio-button>
            </el-radio-group>
          </el-form-item>

          <el-divider content-position="left">说明信息</el-divider>

          <el-form-item label="报价说明">
            <el-input id="description" v-model="formData.description" type="textarea" :rows="3" placeholder="&#10;例如：&#10;1. 本报价有效期为30天&#10;2. 价格包含安装调试费用&#10;3. 质保期自验收合格之日起计算&#10;4. 付款方式详见商务条款" />
          </el-form-item>

          <el-form-item label="备注">
            <el-input id="remark" v-model="formData.remark" type="textarea" :rows="2" placeholder="其他需要备注的信息..." />
          </el-form-item>
        </el-form>
      </el-tab-pane>

      <!-- Tab3: 产品明细 -->
      <el-tab-pane label="产品明细" name="items">
        <el-form :model="formData" label-width="110px">
          <div class="product-items-header">
            <span style="font-weight:600; color:#303133;">明细列表</span>
            <el-button type="primary" size="small" @click="addItem">
              <el-icon><Plus /></el-icon> 添加产品
            </el-button>
          </div>

          <el-table
            :data="formData.items"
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
                  @change="(val) => onProductChange(scope.row, val)"
                  style="width:100%"
                >
                  <el-option
                    v-for="p in products"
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
                  @change="() => calculateRowCost(scope.row)"
                />
              </template>
            </el-table-column>
            <el-table-column label="单价(售价)" width="120" align="right">
              <template #default="scope">
                <el-input-number
                  v-model="scope.row.unit_price"
                  :min="0"
                  :precision="2"
                  size="small"
                  controls-position="right"
                  @change="() => calculateRowCost(scope.row)"
                />
              </template>
            </el-table-column>
            <el-table-column label="成本价" width="100" align="right">
              <template #default="scope">
                <span class="cost-price-text">¥{{ formatAmount(scope.row.cost_price || 0) }}</span>
              </template>
            </el-table-column>
            <el-table-column label="销售小计" width="110" align="right">
              <template #default="scope">
                <strong style="color:#409EFF">¥{{ formatAmount(scope.row.subtotal || 0) }}</strong>
              </template>
            </el-table-column>
            <el-table-column label="行利润" width="100" align="right">
              <template #default="scope">
                <span :class="getRowProfitClass(scope.row)">¥{{ formatAmount(scope.row.row_profit || 0) }}</span>
              </template>
            </el-table-column>
            <el-table-column label="利润率" width="80" align="center">
              <template #default="scope">
                <el-tag :type="getRateTagType(scope.row.row_profit_rate)" size="small">{{ scope.row.row_profit_rate || '0.0' }}%</el-tag>
              </template>
            </el-table-column>
            <el-table-column label="操作" width="70" align="center">
              <template #default="scope">
                <el-button
                  type="danger"
                  link
                  size="small"
                  @click="removeItem(scope.$index)"
                >
                  删除
                </el-button>
              </template>
            </el-table-column>
          </el-table>

          <div v-if="formData.items.length > 0" class="cost-summary-panel">
            <div class="summary-row">
              <div class="summary-item highlight">
                <span class="summary-label">销售总额</span>
                <span class="summary-value">¥{{ formatAmount(quotationSummary.totalSales) }}</span>
              </div>
              <div class="summary-item input-item">
                <span class="summary-label">成交金额</span>
                <el-input-number
                  v-model="formData.deal_amount"
                  :min="0"
                  :precision="2"
                  :step="100"
                  size="small"
                  style="width: 120px"
                  @change="onDealAmountChange"
                />
              </div>
              <div class="summary-item warning">
                <span class="summary-label">优惠金额</span>
                <span class="summary-value discount">¥{{ formatAmount(quotationSummary.discountAmount) }}</span>
              </div>
            </div>

            <div class="summary-row">
              <div class="summary-item">
                <span class="summary-label">总成本</span>
                <span class="summary-value cost">¥{{ formatAmount(quotationSummary.totalCost) }}</span>
              </div>
              <div class="summary-item" :class="quotationSummary.grossProfit >= 0 ? 'success' : 'danger'">
                <span class="summary-label">毛利润</span>
                <span class="summary-value">¥{{ formatAmount(quotationSummary.grossProfit) }}</span>
              </div>
              <div class="summary-item success">
                <span class="summary-label">综合利率</span>
                <el-tag :type="getRateTagType(quotationSummary.profitRate)" size="large" effect="dark">{{ quotationSummary.profitRate }}%</el-tag>
              </div>
            </div>
          </div>

          <el-alert
            v-else
            title="提示：添加产品明细后可查看金额汇总和利润分析"
            type="info"
            :closable="false"
            show-icon
            style="margin-bottom: 16px"
          />
        </el-form>
      </el-tab-pane>
    </el-tabs>

    <template #footer>
      <div style="display:flex; justify-content:space-between; align-items:center;">
        <div>
          <el-tag v-if="quotationFormTab !== 'basic'" type="info" size="large" @click="quotationFormTab = 'basic'" style="cursor:pointer; margin-right:10px">
            上一步
          </el-tag>
          <el-tag v-if="quotationFormTab !== 'items'" type="primary" size="large" @click="nextQuotationTab()" style="cursor:pointer">
            下一步
          </el-tag>
        </div>
        <div>
          <el-button @click="handleClose">取消</el-button>
          <el-button type="primary" :loading="submitLoading" @click="saveQuotation">
            {{ mode === 'edit' ? '保存修改' : '创建报价' }}
          </el-button>
        </div>
      </div>
    </template>
  </el-dialog>
</template>

<script setup lang="ts">
import { ref, computed, watch } from 'vue'
import { ElMessage } from 'element-plus'
import { Plus } from '@element-plus/icons-vue'
import request from '@/api/request'
import { getOpportunityList } from '@/api/opportunity'
import { createQuotation, updateQuotation } from '@/api/quotation'
import { getProductList } from '@/api/product'
import { cleanFormData, fieldTypes } from '@/utils/formCleaner'

interface Props {
  visible: boolean
  mode: 'create' | 'edit'
  editData?: any
  prefillOpportunity?: any
}

const props = withDefaults(defineProps<Props>(), {
  editData: () => null,
  prefillOpportunity: () => null
})

const emit = defineEmits(['update:visible', 'success'])

const dialogTitle = computed(() => {
  if (props.mode === 'edit') return '编辑报价'
  if (props.prefillOpportunity) return '新建报价（来自商机）'
  return '新建报价'
})

const quotationFormTab = ref('basic')
const submitLoading = ref(false)

const customers = ref<any[]>([])
const opportunities = ref<any[]>([])
const products = ref<any[]>([])

const defaultFormData = () => ({
  quotation_no: '',
  quotation_name: '',
  customer_id: null as any,
  opportunity_id: null as any,
  valid_until: '',
  discount: 1.0,
  deal_amount: null as number | null,
  payment_terms: '',
  delivery_period: '',
  contact_person: '',
  contact_phone: '',
  contact_email: '',
  status: 0,
  currency: 'CNY',
  description: '',
  remark: '',
  items: [] as any[]
})

const formData = ref(defaultFormData())

function getValidDate(daysOffset: number): string {
  const d = new Date()
  d.setDate(d.getDate() + daysOffset)
  return d.toISOString().slice(0, 10)
}

function resetFormData() {
  const today = getValidDate(0)
  const thirtyDaysLater = getValidDate(30)
  formData.value = {
    ...defaultFormData(),
    valid_until: thirtyDaysLater
  }
}

function loadEditData() {
  if (!props.editData) return
  const d = props.editData
  formData.value = {
    quotation_no: d.quotation_no || '',
    quotation_name: d.quotation_name || '',
    customer_id: d.customer_id || null,
    opportunity_id: d.opportunity_id || null,
    valid_until: d.valid_until || '',
    discount: d.discount ?? 1.0,
    deal_amount: d.deal_amount ?? null,
    payment_terms: d.payment_terms || '',
    delivery_period: d.delivery_period || '',
    contact_person: d.contact_person || '',
    contact_phone: d.contact_phone || '',
    contact_email: d.contact_email || '',
    status: d.status ?? 0,
    currency: d.currency || 'CNY',
    description: d.description || '',
    remark: d.remark || '',
    items: (d.items || []).map((item: any) => ({
      product_id: item.product_id || null,
      product_name: item.product_name || '',
      specification: item.specification || '',
      quantity: item.quantity || 1,
      unit_price: item.unit_price || 0,
      cost_price: item.cost_price || 0,
      subtotal: item.subtotal || 0,
      row_cost: item.row_cost || 0,
      row_profit: item.row_profit || 0,
      row_profit_rate: item.row_profit_rate || '0.0'
    }))
  }
}

function applyPrefillOpportunity() {
  if (!props.prefillOpportunity) return
  const opp = props.prefillOpportunity
  if (!formData.value.customer_id && opp.customer_id) {
    formData.value.customer_id = opp.customer_id
  }
  if (!formData.value.opportunity_id && opp.id) {
    formData.value.opportunity_id = opp.id
  }
  if (!formData.value.quotation_name && opp.name) {
    formData.value.quotation_name = opp.name + ' 报价单'
  }
  if (opp.customer_company_name && !formData.value.contact_person) {
    const cust = customers.value.find(c => c.id === opp.customer_id)
    if (cust && cust.contact_person) {
      formData.value.contact_person = cust.contact_person
    }
  }
}

async function fetchDropdownData() {
  try {
    const [cRes, oRes, pRes] = await Promise.all([
      getCustomerList({ page: 1, size: 100 }),
      getOpportunityList({ page: 1, size: 100 }),
      getProductList({ page: 1, size: 100 })
    ])
    customers.value = cRes.data.items || []
    opportunities.value = oRes.data.items || []
    products.value = pRes.data.items || []
  } catch (error) {
    console.error('获取下拉数据失败', error)
  }
}

watch(() => props.visible, async (val) => {
  if (val) {
    quotationFormTab.value = 'basic'
    await fetchDropdownData()
    if (props.mode === 'edit') {
      loadEditData()
    } else {
      resetFormData()
      // 应用预填的客户数据（从客户详情页传入）
      if (props.editData) {
        if (props.editData.customer_id) {
          formData.value.customer_id = props.editData.customer_id
        }
        if (props.editData.contact_person) {
          formData.value.contact_person = props.editData.contact_person
        }
        if (props.editData.contact_phone) {
          formData.value.contact_phone = props.editData.contact_phone
        }
        if (props.editData.contact_email) {
          formData.value.contact_email = props.editData.contact_email
        }
        // 自动生成报价名称
        autoGenerateQuotationName()
      }
      generateQuotationNo()
      applyPrefillOpportunity()
    }
  }
})

function handleClose() {
  emit('update:visible', false)
}

function formatAmount(amount: any): string {
  if (!amount && amount !== 0) return '0.00'
  return parseFloat(amount).toLocaleString('zh-CN', { minimumFractionDigits: 2, maximumFractionDigits: 2 })
}

function generateQuotationNo() {
  const now = new Date()
  const year = now.getFullYear()
  const month = String(now.getMonth() + 1).padStart(2, '0')
  const day = String(now.getDate()).padStart(2, '0')
  const random = Math.floor(Math.random() * 1000).toString().padStart(3, '0')
  formData.value.quotation_no = 'BJ' + year + month + day + '-' + random
  ElMessage.success('已生成报价编号：' + formData.value.quotation_no)
}

function autoGenerateQuotationName() {
  const customerId = formData.value.customer_id

  let customerName = ''
  if (customerId) {
    const customer = customers.value.find(c => c.id === customerId)
    if (customer) {
      customerName = customer.company_name || ''
    }
  }

  let productNames: string[] = []
  if (formData.value.items && formData.value.items.length > 0) {
    productNames = formData.value.items
      .filter(item => item.product_name && item.product_id !== '__custom__')
      .slice(0, 2)
      .map(item => item.product_name)

    const customItems = formData.value.items.filter(item =>
      item.product_id === '__custom__' && item.product_name
    )
    if (customItems.length > 0) {
      productNames.push(customItems[0].product_name)
      productNames = productNames.slice(0, 2)
    }
  }

  let quotationName = ''
  if (customerName && productNames.length > 0) {
    const productsStr = productNames.join('/')
    quotationName = customerName + ' ' + productsStr + ' 报价单'
  } else if (customerName) {
    quotationName = customerName + ' 产品报价单'
  } else if (productNames.length > 0) {
    const productsStr = productNames.join('/')
    quotationName = productsStr + ' 报价单'
  }

  if (quotationName) {
    formData.value.quotation_name = quotationName
  }
}

function onCustomerChange(customerId: any) {
  const customer = customers.value.find(c => c.id === customerId)
  if (customer) {
    if (!formData.value.contact_person && customer.contact_person) {
      formData.value.contact_person = customer.contact_person
    }
    if (!formData.value.contact_phone && customer.phone) {
      formData.value.contact_phone = customer.phone
    }
  }
  autoGenerateQuotationName()
}

function onProductChange(row: any, productId: any) {
  if (productId === '__custom__') {
    row.product_name = ''
    row.specification = ''
    row.unit_price = 0
    row.cost_price = 0
  } else {
    const product = products.value.find(p => p.id === row.product_id)
    if (product) {
      row.product_name = product.name
      row.specification = product.specification || ''
      row.unit_price = Number(product.sale_price) || 0
      row.cost_price = Number(product.cost_price) || 0
      calculateRowCost(row)
    }
  }
  autoGenerateQuotationName()
}

function calculateRowCost(row: any) {
  const qty = row.quantity || 0
  const unitPrice = row.unit_price || 0
  const costPrice = row.cost_price || 0

  row.subtotal = qty * unitPrice
  row.row_cost = qty * costPrice
  row.row_profit = row.subtotal - row.row_cost
  row.row_profit_rate = row.subtotal > 0 ? ((row.row_profit / row.subtotal) * 100).toFixed(1) : '0.0'
}

function getProductSummary(param: any) {
  const { columns, data } = param
  const sums: string[] = []
  columns.forEach((column: any, index: number) => {
    if (index === 0) {
      sums[index] = '合计'
      return
    }
    if (column.property === 'quantity') {
      const total = data.reduce((sum: number, row: any) => sum + (row.quantity || 0), 0)
      sums[index] = String(total)
    } else if (column.property === 'subtotal') {
      const total = data.reduce((sum: number, row: any) => sum + (row.subtotal || 0), 0)
      sums[index] = '¥' + formatAmount(total)
    } else if (column.property === 'row_profit') {
      const total = data.reduce((sum: number, row: any) => sum + (row.row_profit || 0), 0)
      sums[index] = '¥' + formatAmount(total)
    } else {
      sums[index] = ''
    }
  })
  return sums
}

const quotationSummary = computed(() => {
  const items = formData.value.items || []
  let totalSales = 0, totalCost = 0
  items.forEach(item => {
    totalSales += (item.subtotal || 0)
    totalCost += (item.row_cost || 0)
  })

  const dealAmount = formData.value.deal_amount ?? totalSales
  const discountAmount = Math.max(0, totalSales - dealAmount)
  const grossProfit = dealAmount - totalCost
  const profitRate = dealAmount > 0 ? ((grossProfit / dealAmount) * 100).toFixed(1) : '0.0'

  return {
    totalSales,
    totalCost,
    dealAmount,
    discountAmount,
    grossProfit,
    profitRate
  }
})

function onDealAmountChange(value: number | undefined) {
  if (value !== undefined && value !== null) {
    formData.value.deal_amount = value
  }
}

function addItem() {
  formData.value.items.push({
    product_id: null, product_name: '', specification: '',
    quantity: 1, unit_price: 0, cost_price: 0,
    subtotal: 0, row_cost: 0, row_profit: 0, row_profit_rate: '0.0'
  })
}

function removeItem(index: number) {
  formData.value.items.splice(index, 1)
  autoGenerateQuotationName()
}

function nextQuotationTab() {
  const tabs = ['basic', 'business', 'items']
  const currentIndex = tabs.indexOf(quotationFormTab.value)
  if (currentIndex < tabs.length - 1) {
    quotationFormTab.value = tabs[currentIndex + 1]
  }
}

function getRowProfitClass(row: any) {
  const profit = Number(row.row_profit || 0)
  return profit >= 0 ? 'profit-positive' : 'profit-negative'
}

function getRateTagType(rate: any) {
  const r = parseFloat(rate)
  if (r >= 30) return 'success'
  if (r >= 15) return 'warning'
  if (r > 0) return 'danger'
  return 'info'
}

async function saveQuotation() {
  if (!formData.value.customer_id) {
    ElMessage.warning('请选择客户')
    return
  }
  if (!formData.value.items || formData.value.items.length === 0) {
    ElMessage.warning('请至少添加一个产品明细')
    return
  }
  submitLoading.value = true
  try {
    const totalAmount = formData.value.items.reduce((sum: number, item: any) => sum + (item.subtotal || 0), 0)
    const dealAmount = formData.value.deal_amount ?? totalAmount
    const discountAmount = Math.max(0, totalAmount - dealAmount)

    const cleanItems = formData.value.items.map((item: any) => ({
      product_id: item.product_id || null,
      product_name: item.product_name || '',
      quantity: item.quantity || 1,
      unit_price: item.unit_price || 0,
      subtotal: item.subtotal || 0,
      remark: ''
    }))

    const payload = cleanFormData({
      ...formData.value,
      items: cleanItems,
      total_amount: totalAmount,
      deal_amount: dealAmount,
      discount_amount: discountAmount,
      final_amount: dealAmount
    }, fieldTypes.quotation.int, fieldTypes.quotation.float)

    console.log('[报价] 准备发送的数据:', JSON.stringify(payload, null, 2))

    if (props.mode === 'edit') {
      await updateQuotation(props.editData.id, payload)
      ElMessage.success('报价更新成功')
    } else {
      await createQuotation(payload)
      ElMessage.success('报价保存成功')
    }

    emit('update:visible', false)
    emit('success')
  } catch (error: any) {
    console.error('[报价] 保存失败:', error)
    console.error('[报价] 错误响应:', error?.response)
    const detail = error?.response?.data?.detail
    const msg = typeof detail === 'string' ? detail : (detail ? JSON.stringify(detail) : (error?.message || '未知错误'))
    ElMessage.error(props.mode === 'edit' ? ('更新报价失败: ' + msg) : ('保存报价失败: ' + msg))
  } finally {
    submitLoading.value = false
  }
}
</script>

<style scoped>
.form-tip {
  font-size: 12px;
  color: #909399;
  margin-top: 4px;
  line-height: 1.4;
}

.product-items-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 12px;
  padding: 8px 12px;
  background-color: #f5f7fa;
  border-radius: 6px;
}

.cost-summary-panel {
  background: linear-gradient(135deg, #f8fafc, #f1f5f9);
  border: 1px solid #e2e8f0;
  border-radius: 10px;
  padding: 14px 18px;
  margin-top: 12px;
}

.summary-row {
  display: flex;
  gap: 24px;
  flex-wrap: wrap;
}

.summary-item {
  display: flex;
  flex-direction: column;
  gap: 4px;
}

.summary-label {
  font-size: 12px;
  color: #6b7280;
}

.summary-value {
  font-size: 18px;
  font-weight: 700;
}

.summary-value.cost {
  color: #6b7280;
}

.summary-item.highlight {
  background: linear-gradient(135deg, #409eff 0%, #66b1ff 100%);
  color: white;
  padding: 12px 20px;
  border-radius: 8px;
}

.summary-item.warning {
  background: linear-gradient(135deg, #e6a23c 0%, #f0b868 100%);
  color: white;
  padding: 12px 20px;
  border-radius: 8px;
}

.summary-item.input-item {
  background: linear-gradient(135deg, #f0f9ff 0%, #e0f2fe 100%);
  border: 2px solid #409eff;
  padding: 12px 20px;
  border-radius: 8px;
}

.summary-item.input-item .summary-label {
  color: #409eff;
  font-weight: 600;
}

.summary-value.discount {
  color: #fff;
  font-weight: 700;
}

.summary-item.success {
  background: linear-gradient(135deg, #67c23a 0%, #85ce61 100%);
  color: white;
  padding: 12px 20px;
  border-radius: 8px;
}

.summary-item.danger {
  background: linear-gradient(135deg, #f56c6c 0%, #f78989 100%);
  color: white;
  padding: 12px 20px;
  border-radius: 8px;
}

.discount-row {
  border-top: 1px dashed #cbd5e1;
  padding-top: 10px;
  margin-top: 10px;
}

.discount-info {
  font-size: 13px;
  color: #475569;
  width: 100%;
  text-align: center;
}

.text-success {
  color: #10b981;
  font-weight: 600;
}

.text-danger {
  color: #ef4444;
  font-weight: 600;
}

.cost-price-text {
  color: #6b7280;
  font-size: 13px;
}

.profit-positive {
  color: #10b981;
  font-weight: 600;
}

.profit-negative {
  color: #ef4444;
  font-weight: 600;
}
</style>
