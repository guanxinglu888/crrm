<template>
  <div class="print-preview-container">
    <el-dialog v-model="visible" title="打印预览" width="900px" fullscreen destroy-on-close>
      <div class="template-selector">
        <el-radio-group v-model="currentTemplate" size="small">
          <el-radio-button value="standard">标准模板</el-radio-button>
          <el-radio-button value="classic">经典模板</el-radio-button>
          <el-radio-button value="modern">现代模板</el-radio-button>
        </el-radio-group>
      </div>

      <div class="print-area" ref="printArea">
        <div v-if="type === 'contract'" class="contract-template" :class="'template-' + currentTemplate">
          <div class="print-header">
            <div class="company-name">{{ printData.company_name || '公司名称' }}</div>
            <div class="doc-title">合 同</div>
          </div>

          <div class="contract-info">
            <div class="info-row">
              <span class="label">合同编号：</span>
              <span class="value">{{ printData.contract_no }}</span>
            </div>
            <div class="info-row">
              <span class="label">签订日期：</span>
              <span class="value">{{ printData.sign_date }}</span>
            </div>
          </div>

          <table class="contract-table">
            <tr>
              <td class="cell-label">甲方（客户）</td>
              <td class="cell-content">
                <div><strong>单位名称：</strong>{{ printData.customer_name }}</div>
                <div><strong>地 址：</strong>{{ printData.customer_address }}</div>
                <div><strong>联系电话：</strong>{{ printData.customer_phone }}</div>
                <div><strong>联 系 人：</strong>{{ printData.customer_contact }}</div>
              </td>
            </tr>
            <tr>
              <td class="cell-label">乙方（供应商）</td>
              <td class="cell-content">
                <div><strong>单位名称：</strong>{{ printData.company_name }}</div>
                <div><strong>地 址：</strong>{{ printData.company_address }}</div>
                <div><strong>联系电话：</strong>{{ printData.company_phone }}</div>
              </td>
            </tr>
          </table>

          <div class="contract-body">
            <p class="intro">甲乙双方本着平等自愿、诚实信用的原则，经友好协商，就以下事宜达成一致，特签订本合同。</p>

            <div class="article">
              <h4>第一条 合同内容</h4>
              <p>乙方向甲方提供以下服务/产品：</p>
              <p class="contract-name"><strong>项目名称：{{ printData.contract_name }}</strong></p>
            </div>

            <div class="article">
              <h4>第二条 合同金额</h4>
              <p>本合同总金额为：<strong class="amount">{{ printData.total_amount | formatMoney }}</strong></p>
              <p>（大写：{{ printData.total_amount_cn }}）</p>
            </div>

            <div class="article">
              <h4>第三条 付款方式</h4>
              <p>{{ printData.payment_method }}</p>
            </div>

            <div class="article">
              <h4>第四条 合同期限</h4>
              <p>本合同自 <strong>{{ printData.start_date }}</strong> 起至 <strong>{{ printData.end_date }}</strong> 止。</p>
            </div>

            <div class="article" v-if="printData.remark">
              <h4>第五条 备注</h4>
              <p>{{ printData.remark }}</p>
            </div>
          </div>

          <div class="signature-area">
            <div class="signature-box">
              <div>甲方（签字/盖章）：_________________</div>
              <div class="date">日期：_______年____月____日</div>
            </div>
            <div class="signature-box">
              <div>乙方（签字/盖章）：_________________</div>
              <div class="date">日期：_______年____月____日</div>
            </div>
          </div>
        </div>

        <div v-else-if="type === 'quotation'" class="quotation-template" :class="'template-' + currentTemplate">
          <div class="print-header">
            <div class="company-name">{{ printData.company_name || '公司名称' }}</div>
            <div class="doc-title">报 价 单</div>
          </div>

          <div class="quotation-info">
            <div class="info-row">
              <span class="label">报价单号：</span>
              <span class="value">{{ printData.quotation_no }}</span>
            </div>
            <div class="info-row">
              <span class="label">日 期：</span>
              <span class="value">{{ printData.create_date }}</span>
            </div>
            <div class="info-row">
              <span class="label">有效期：</span>
              <span class="value">{{ printData.validity_days }}天</span>
            </div>
          </div>

          <table class="quotation-table">
            <thead>
              <tr>
                <th>序号</th>
                <th>产品/服务名称</th>
                <th>规格型号</th>
                <th>单位</th>
                <th>数量</th>
                <th>单价</th>
                <th>金额</th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="item in printData.items" :key="item.no">
                <td>{{ item.no }}</td>
                <td>{{ item.product_name }}</td>
                <td>{{ item.specification }}</td>
                <td>{{ item.unit }}</td>
                <td>{{ item.quantity }}</td>
                <td class="money">{{ item.unit_price | formatMoney }}</td>
                <td class="money">{{ item.subtotal | formatMoney }}</td>
              </tr>
              <tr v-if="!printData.items || printData.items.length === 0">
                <td colspan="7" class="empty">暂无产品明细</td>
              </tr>
            </tbody>
            <tfoot>
              <tr>
                <td colspan="5" class="label">小计</td>
                <td class="money">{{ printData.subtotal | formatMoney }}</td>
              </tr>
              <tr v-if="printData.discount_amount > 0">
                <td colspan="5" class="label">折扣</td>
                <td class="money">-{{ printData.discount_amount | formatMoney }}</td>
              </tr>
              <tr class="total-row">
                <td colspan="5" class="label"><strong>合计金额（大写）</strong></td>
                <td class="money"><strong>{{ printData.final_amount_cn }}</strong></td>
              </tr>
              <tr class="total-row">
                <td colspan="5" class="label"><strong>合计金额（小写）</strong></td>
                <td class="money"><strong>{{ printData.final_amount | formatMoney }}</strong></td>
              </tr>
            </tfoot>
          </table>

          <div class="customer-info">
            <h4>客户信息</h4>
            <div class="info-grid">
              <div><strong>客户名称：</strong>{{ printData.customer_name }}</div>
              <div><strong>地 址：</strong>{{ printData.customer_address }}</div>
              <div><strong>联系电话：</strong>{{ printData.customer_phone }}</div>
              <div><strong>联 系 人：</strong>{{ printData.customer_contact }}</div>
            </div>
          </div>

          <div class="remark-area" v-if="printData.remark">
            <h4>备注说明</h4>
            <p>{{ printData.remark }}</p>
          </div>

          <div class="signature-area">
            <div class="signature-box">
              <div>报价人：_________________</div>
              <div class="date">日 期：_______年____月____日</div>
            </div>
            <div class="company-info">
              <div>{{ printData.company_name }}</div>
              <div>地址：{{ printData.company_address }}</div>
              <div>电话：{{ printData.company_phone }}</div>
            </div>
          </div>
        </div>

        <div v-else class="loading">加载中...</div>
      </div>

      <template #footer>
        <el-button @click="visible = false">关闭</el-button>
        <el-button @click="handlePrint">打印</el-button>
        <el-button @click="handleExportPdf">导出PDF</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, watch, computed } from 'vue'
import request from '@/api/request'

const props = defineProps({
  modelValue: Boolean,
  type: {
    type: String,
    default: 'contract'
  },
  id: {
    type: [Number, String],
    required: true
  }
})

const emit = defineEmits(['update:modelValue'])

const visible = computed({
  get: () => props.modelValue,
  set: (val) => emit('update:modelValue', val)
})

const currentTemplate = ref('standard')
const printData = ref({})

const loadPrintData = async () => {
  try {
    const endpoint = props.type === 'contract' ? '/print/contract' : '/print/quotation'
    const res = await request.get(endpoint + '/' + props.id, {
      params: { template: currentTemplate.value }
    })
    if (res.code === 200) {
      printData.value = res.data || {}
    }
  } catch (e) {
    console.error('加载打印数据失败', e)
  }
}

watch(() => props.modelValue, (val) => {
  if (val) {
    loadPrintData()
  }
})

watch(currentTemplate, () => {
  if (visible.value) {
    loadPrintData()
  }
})

const handlePrint = () => {
  window.print()
}

const handleExportPdf = () => {
  ElMessage.info('PDF导出功能开发中')
}

import { ElMessage } from 'element-plus'
</script>

<style scoped>
.print-preview-container {
  font-family: "SimSun", "宋体", serif;
}

.template-selector {
  margin-bottom: 16px;
  padding-bottom: 16px;
  border-bottom: 1px solid #ebeef5;
}

.print-area {
  background: #f5f5f5;
  padding: 20px;
  min-height: 600px;
  overflow: auto;
}

.contract-template,
.quotation-template {
  background: #fff;
  padding: 40px;
  max-width: 800px;
  margin: 0 auto;
  box-shadow: 0 2px 12px rgba(0, 0, 0, 0.1);
}

.print-header {
  text-align: center;
  margin-bottom: 30px;
}

.company-name {
  font-size: 18px;
  font-weight: bold;
  margin-bottom: 10px;
}

.doc-title {
  font-size: 28px;
  font-weight: bold;
  letter-spacing: 8px;
}

.contract-info,
.quotation-info {
  display: flex;
  justify-content: space-between;
  margin-bottom: 20px;
  padding-bottom: 10px;
  border-bottom: 1px solid #333;
}

.info-row {
  display: flex;
  align-items: center;
}

.label {
  font-weight: bold;
}

.contract-table {
  width: 100%;
  border-collapse: collapse;
  margin-bottom: 20px;
}

.contract-table td {
  border: 1px solid #333;
  padding: 12px;
  vertical-align: top;
}

.cell-label {
  width: 100px;
  text-align: center;
  font-weight: bold;
  background: #f5f5f5;
}

.contract-body {
  margin-bottom: 30px;
}

.intro {
  text-indent: 2em;
  line-height: 1.8;
}

.article {
  margin: 20px 0;
}

.article h4 {
  margin-bottom: 10px;
}

.article p {
  line-height: 1.8;
  text-indent: 2em;
}

.contract-name {
  text-align: center;
  font-size: 16px;
  margin: 20px 0;
}

.amount {
  font-size: 24px;
  color: #c00;
}

.signature-area {
  display: flex;
  justify-content: space-between;
  margin-top: 50px;
  padding-top: 30px;
}

.signature-box {
  width: 45%;
}

.date {
  margin-top: 20px;
}

.quotation-table {
  width: 100%;
  border-collapse: collapse;
  margin-bottom: 20px;
}

.quotation-table th,
.quotation-table td {
  border: 1px solid #333;
  padding: 8px;
  text-align: center;
}

.quotation-table th {
  background: #f5f5f5;
  font-weight: bold;
}

.quotation-table .money {
  text-align: right;
}

.total-row {
  font-size: 16px;
}

.total-row .money {
  color: #c00;
}

.empty {
  color: #999;
}

.customer-info,
.remark-area {
  margin: 20px 0;
}

.customer-info h4,
.remark-area h4 {
  margin-bottom: 10px;
}

.info-grid {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 10px;
}

.company-info {
  text-align: right;
  font-size: 14px;
  line-height: 1.8;
}

.template-standard {
  font-family: "SimSun", serif;
}

.template-classic {
  font-family: "SimSun", serif;
  letter-spacing: 1px;
}

.template-modern {
  font-family: "Microsoft YaHei", sans-serif;
}

.template-modern .print-header {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: #fff;
  padding: 30px;
  margin: -40px -40px 30px -40px;
}

.template-modern .doc-title {
  font-size: 32px;
}

.template-modern .quotation-table th {
  background: #667eea;
  color: #fff;
}

@media print {
  .template-selector,
  .el-dialog__footer {
    display: none !important;
  }

  .print-area {
    background: #fff;
    padding: 0;
  }

  .contract-template,
  .quotation-template {
    box-shadow: none;
    padding: 20px;
  }
}
</style>
