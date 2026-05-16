<template>
  <div class="quotation-container">
    <el-row :gutter="16" class="stats-panel">
      <el-col :span="6">
        <el-card shadow="hover" class="stat-card">
          <div class="stat-content">
            <div class="stat-icon" style="background: linear-gradient(135deg, #667eea 0%, #764ba2 100%)">
              <el-icon :size="28"><Document /></el-icon>
            </div>
            <div class="stat-info">
              <div class="stat-value">{{ stats.total }}</div>
              <div class="stat-label">报价总数</div>
            </div>
          </div>
        </el-card>
      </el-col>
      <el-col :span="6">
        <el-card shadow="hover" class="stat-card">
          <div class="stat-content">
            <div class="stat-icon" style="background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%)">
              <el-icon :size="28"><Money /></el-icon>
            </div>
            <div class="stat-info">
              <div class="stat-value">¥{{ formatAmount(stats.totalAmount) }}</div>
              <div class="stat-label">总金额</div>
            </div>
          </div>
        </el-card>
      </el-col>
      <el-col :span="6">
        <el-card shadow="hover" class="stat-card">
          <div class="stat-content">
            <div class="stat-icon" style="background: linear-gradient(135deg, #4facfe 0%, #00f2fe 100%)">
              <el-icon :size="28"><SuccessFilled /></el-icon>
            </div>
            <div class="stat-info">
              <div class="stat-value">{{ stats.acceptRate }}%</div>
              <div class="stat-label">已接受率</div>
            </div>
          </div>
        </el-card>
      </el-col>
      <el-col :span="6">
        <el-card shadow="hover" class="stat-card">
          <div class="stat-content">
            <div class="stat-icon" style="background: linear-gradient(135deg, #43e97b 0%, #38f9d7 100%)">
              <el-icon :size="28"><DataLine /></el-icon>
            </div>
            <div class="stat-info">
              <div class="stat-value">{{ stats.avgDiscount }}%</div>
              <div class="stat-label">平均折扣</div>
            </div>
          </div>
        </el-card>
      </el-col>
    </el-row>

    <el-card style="margin-top: 16px">
      <template #header>
        <div class="card-header">
          <span>报价管理</span>
          <div class="header-actions">
            <el-button type="info" @click="showFieldConfigDialog"><el-icon><Setting /></el-icon>字段配置</el-button>
            <el-button type="success" @click="handleExportExcel">导出Excel</el-button>
            <el-button type="primary" @click="openCreateDialog">新建报价</el-button>
          </div>
        </div>
      </template>

      <el-form :inline="true" class="search-form">
        <el-form-item label="客户名称">
          <el-input v-model="searchForm.keyword" placeholder="请输入客户名称" clearable />
        </el-form-item>
        <el-form-item label="状态">
          <el-select v-model="searchForm.status" placeholder="全部" clearable>
            <el-option label="全部" value="" />
            <el-option label="草稿" :value="0" />
            <el-option label="已发送" :value="1" />
            <el-option label="已接受" :value="2" />
            <el-option label="已拒绝" :value="3" />
            <el-option label="已过期" :value="4" />
          </el-select>
        </el-form-item>
        <el-form-item>
          <el-button type="primary" @click="fetchQuotations">搜索</el-button>
          <el-button @click="resetSearch">重置</el-button>
        </el-form-item>
      </el-form>

      <el-table
        :data="quotations"
        v-loading="loading"
        style="width: 100%"
        :row-class-name="tableRowClassName"
        @selection-change="handleSelectionChange"
      >
        <el-table-column type="selection" width="50" />
        <!-- 动态渲染所有字段列 -->
        <template v-for="field in visibleFieldConfigs" :key="field.field_key">
          <!-- 报价单号 -->
          <el-table-column
            v-if="field.field_key === 'quotation_no'"
            :prop="field.field_key"
            :label="field.field_name"
            :width="field.field_width || 150"
          />
          <!-- 客户名称 -->
          <el-table-column
            v-else-if="field.field_key === 'customer_name'"
            :prop="field.field_key"
            :label="field.field_name"
            :width="field.field_width || 180"
          />
          <!-- 商机来源 -->
          <el-table-column
            v-else-if="field.field_key === 'opportunity_name'"
            :prop="field.field_key"
            :label="field.field_name"
            :width="field.field_width || 140"
          >
            <template #default="scope">
              {{ scope.row.opportunity_name || '-' }}
            </template>
          </el-table-column>
          <!-- 总金额 -->
          <el-table-column
            v-else-if="field.field_key === 'total_amount'"
            :prop="field.field_key"
            :label="field.field_name"
            :width="field.field_width || 120"
          >
            <template #default="scope">¥{{ formatAmount(scope.row.total_amount) }}</template>
          </el-table-column>
          <!-- 最终金额 -->
          <el-table-column
            v-else-if="field.field_key === 'final_amount'"
            :prop="field.field_key"
            :label="field.field_name"
            :width="field.field_width || 120"
          >
            <template #default="scope">¥{{ formatAmount(scope.row.final_amount) }}</template>
          </el-table-column>
          <!-- 利润 -->
          <el-table-column
            v-else-if="field.field_key === 'profit'"
            :label="field.field_name"
            :width="field.field_width || 120"
          >
            <template #default="scope">
              <span class="profit-text">¥{{ formatAmount(calculateProfit(scope.row)) }}</span>
            </template>
          </el-table-column>
          <!-- 利润率 -->
          <el-table-column
            v-else-if="field.field_key === 'profit_rate'"
            :label="field.field_name"
            :width="field.field_width || 100"
          >
            <template #default="scope">
              <el-tag :type="getProfitRateType(scope.row)" size="small" effect="dark">
                {{ calculateProfitRate(scope.row) }}%
              </el-tag>
            </template>
          </el-table-column>
          <!-- 有效期至 -->
          <el-table-column
            v-else-if="field.field_key === 'valid_until'"
            :prop="field.field_key"
            :label="field.field_name"
            :width="field.field_width || 120"
          />
          <!-- 状态 -->
          <el-table-column
            v-else-if="field.field_key === 'status'"
            :prop="field.field_key"
            :label="field.field_name"
            :width="field.field_width || 100"
          >
            <template #default="scope">
              <el-tag :type="statusTypeMap[normalizeStatus(scope.row.status)]">{{ statusMap[normalizeStatus(scope.row.status)] }}</el-tag>
            </template>
          </el-table-column>
          <!-- 创建人 -->
          <el-table-column
            v-else-if="field.field_key === 'creator_name'"
            :prop="field.field_key"
            :label="field.field_name"
            :width="field.field_width || 100"
          >
            <template #default="scope">
              {{ scope.row.creator_name || '-' }}
            </template>
          </el-table-column>
          <!-- 创建时间 -->
          <el-table-column
            v-else-if="field.field_key === 'create_time'"
            :prop="field.field_key"
            :label="field.field_name"
            :width="field.field_width || 170"
          />
          <!-- 折扣 -->
          <el-table-column
            v-else-if="field.field_key === 'discount'"
            :prop="field.field_key"
            :label="field.field_name"
            :width="field.field_width || 100"
          >
            <template #default="scope">
              {{ ((scope.row.discount || 1) * 100).toFixed(0) }}%
            </template>
          </el-table-column>
          <!-- 普通字段 - 默认渲染 -->
          <el-table-column
            v-else
            :prop="field.field_key"
            :label="field.field_name"
            :width="field.field_width || 120"
            show-overflow-tooltip
          />
        </template>
        <el-table-column label="操作" width="380" fixed="right">
          <template #default="scope">
            <el-button size="small" @click="viewDetail(scope.row)">详情</el-button>
            <el-button size="small" type="info" @click="handleCopy(scope.row)">复制</el-button>
            <el-button size="small" type="primary" @click="handlePrint(scope.row)">打印</el-button>
            <el-button size="small" type="primary" @click="sendQuotation(scope.row)" v-if="scope.row.status === 0">发送</el-button>
            <el-button size="small" type="warning" @click="submitApproval(scope.row)" v-if="scope.row.status === 0 && scope.row.final_amount > 50000">提交审批</el-button>
            <el-button size="small" type="success" @click="acceptQuotation(scope.row)" v-if="scope.row.status === 1">接受</el-button>
            <el-button size="small" type="danger" @click="rejectQuotation(scope.row)" v-if="scope.row.status === 1">拒绝</el-button>
            <el-button size="small" type="danger" @click="deleteQuotation(scope.row)" v-if="scope.row.status === 0">删除</el-button>
          </template>
        </el-table-column>
      </el-table>

      <el-pagination
        class="pagination"
        @current-change="handlePageChange"
        :current-page="currentPage"
        :page-size="pageSize"
        layout="total, prev, pager, next"
        :total="total"
      />
    </el-card>

    <el-dialog v-model="detailVisible" title="报价详情" width="900px" destroy-on-close>
      <template v-if="detailData">
        <el-descriptions :column="3" border>
          <el-descriptions-item label="报价单号">{{ detailData.quotation_no }}</el-descriptions-item>
          <el-descriptions-item label="客户">{{ detailData.customer_name || '-' }}</el-descriptions-item>
          <el-descriptions-item label="状态"><el-tag :type="statusTypeMap[detailData.status]">{{ statusMap[detailData.status] }}</el-tag></el-descriptions-item>
          <el-descriptions-item label="总金额">¥{{ formatAmount(detailData.total_amount) }}</el-descriptions-item>
          <el-descriptions-item label="折扣">{{ (detailData.discount || 1) * 100 }}%</el-descriptions-item>
          <el-descriptions-item label="最终金额">¥{{ formatAmount(detailData.final_amount) }}</el-descriptions-item>
          <el-descriptions-item label="有效期至">{{ detailData.valid_until }}</el-descriptions-item>
          <el-descriptions-item label="创建时间">{{ detailData.create_time }}</el-descriptions-item>
          <el-descriptions-item label="创建人">{{ detailData.creator_name || '-' }}</el-descriptions-item>
          <el-descriptions-item label="商机来源" :span="3">{{ detailData.opportunity_name || '-' }}</el-descriptions-item>
          <el-descriptions-item label="备注" :span="3">{{ detailData.remark || '-' }}</el-descriptions-item>
        </el-descriptions>

        <el-divider content-position="left">利润分析</el-divider>
        <el-row :gutter="16" class="profit-analysis">
          <el-col :span="8">
            <el-statistic title="总成本" :value="calculateCost(detailData)" prefix="¥" :precision="2" />
          </el-col>
          <el-col :span="8">
            <el-statistic title="实际利润" :value="calculateProfit(detailData)" prefix="¥" :precision="2">
              <template #suffix>
                <span class="profit-suffix" :style="{ color: getProfitColor(detailData) }">
                  ({{ calculateProfitRate(detailData) }}%)
                </span>
              </template>
            </el-statistic>
          </el-col>
          <el-col :span="8">
            <el-progress
              :percentage="parseFloat(calculateProfitRate(detailData))"
              :color="getProfitProgressColor(detailData)"
              :stroke-width="20"
              :text-inside="true"
            >
              <span>利润率 {{ calculateProfitRate(detailData) }}%</span>
            </el-progress>
          </el-col>
        </el-row>

        <h4 style="margin:16px 0 8px">产品明细</h4>
        <el-table :data="detailData.items || []" border size="small">
          <el-table-column prop="product_name" label="产品" min-width="150" />
          <el-table-column prop="specification" label="规格" width="100" />
          <el-table-column prop="quantity" label="数量" width="80" />
          <el-table-column label="单价" width="100" align="right">
            <template #default="{row}">¥{{ formatAmount(row.unit_price) }}</template>
          </el-table-column>
          <el-table-column label="成本价" width="100" align="right">
            <template #default="{row}"><span class="cost-price-text">¥{{ formatAmount(row.cost_price || 0) }}</span></template>
          </el-table-column>
          <el-table-column label="小计" width="120" align="right">
            <template #default="{row}">¥{{ formatAmount(row.subtotal) }}</template>
          </el-table-column>
          <el-table-column label="行利润" width="110" align="right">
            <template #default="{row}">
              <span :class="(row.quantity || 0) * (row.unit_price || 0) - (row.quantity || 0) * (row.cost_price || 0) >= 0 ? 'profit-positive' : 'profit-negative'">
                ¥{{ formatAmount((row.quantity || 0) * (row.unit_price || 0) - (row.quantity || 0) * (row.cost_price || 0)) }}
              </span>
            </template>
          </el-table-column>
          <el-table-column prop="remark" label="备注" />
        </el-table>

        <el-divider content-position="left">版本历史</el-divider>
        <el-collapse v-model="versionCollapse">
          <el-collapse-item title="修改记录" name="history">
            <el-timeline>
              <el-timeline-item
                v-for="(log, index) in versionLogs"
                :key="index"
                :timestamp="log.time"
                placement="top"
                :type="getLogType(log.action)"
              >
                <div class="version-log">
                  <strong>{{ log.operator }}</strong> - {{ log.action }}
                  <p v-if="log.detail">{{ log.detail }}</p>
                </div>
              </el-timeline-item>
              <el-timeline-item v-if="versionLogs.length === 0" timestamp="-" placement="top">
                <el-empty description="暂无版本历史记录，请联系管理员开启版本追踪功能" :image-size="60" />
              </el-timeline-item>
            </el-timeline>
          </el-collapse-item>
        </el-collapse>
      </template>
    </el-dialog>

    <!-- 新建/编辑报价对话框 - 使用统一组件 -->
    <QuotationFormDialog
      :visible="showCreateDialog"
      :mode="editingId ? 'edit' : 'create'"
      :edit-data="editingData"
      @update:visible="showCreateDialog = $event"
      @success="handleQuotationSuccess"
    />

    <!-- 字段配置对话框 -->
    <el-dialog v-model="fieldConfigVisible" title="报价列表字段显示配置" width="800px" destroy-on-close>
      <div class="field-config-desc">
        <el-alert type="info" :closable="false" show-icon>
          <template #title>
            勾选需要显示的字段，拖动可调整显示顺序
          </template>
        </el-alert>
      </div>

      <el-table
        :data="fieldConfigList"
        v-loading="fieldConfigLoading"
        row-key="id"
        border
        stripe
        style="margin-top: 16px"
        @row-click="handleFieldConfigRowClick"
      >
        <el-table-column type="index" width="50" label="序号" />
        <el-table-column prop="field_name" label="字段名称" width="150" />
        <el-table-column prop="field_key" label="字段标识" width="150">
          <template #default="{ row }">
            <el-tag size="small" type="info">{{ row.field_key }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="field_type" label="类型" width="80">
          <template #default="{ row }">
            <el-tag size="small" :type="getFieldTypeTag(row.field_type)">
              {{ getFieldTypeLabel(row.field_type) }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="is_visible" label="显示" width="80" align="center">
          <template #default="{ row }">
            <el-switch v-model="row.is_visible" @change="(val) => handleFieldConfigVisibleChange(row, val)" />
          </template>
        </el-table-column>
        <el-table-column prop="field_width" label="列宽" width="180" align="center">
          <template #default="{ row }">
            <div style="display: flex; align-items: center; justify-content: center;">
              <el-input
                v-model="row.field_width"
                size="small"
                style="width: 110px;"
                @blur="handleFieldConfigWidthChange(row)"
                @keyup.enter="handleFieldConfigWidthChange(row)"
              >
                <template #append>px</template>
              </el-input>
            </div>
          </template>
        </el-table-column>
        <el-table-column prop="field_order" label="顺序" width="80" align="center">
          <template #default="{ row }">
            <span>{{ row.field_order }}</span>
          </template>
        </el-table-column>
        <el-table-column label="操作" width="120" align="center" fixed="right">
          <template #default="{ $index }">
            <el-button-group>
              <el-button size="small" @click.stop="moveFieldConfigUp($index)" :disabled="$index === 0">
                <el-icon><ArrowUp /></el-icon>
              </el-button>
              <el-button size="small" @click.stop="moveFieldConfigDown($index)" :disabled="$index === fieldConfigList.length - 1">
                <el-icon><ArrowDown /></el-icon>
              </el-button>
            </el-button-group>
          </template>
        </el-table-column>
      </el-table>

      <template #footer>
        <div class="dialog-footer">
          <el-button @click="fieldConfigVisible = false">关闭</el-button>
          <el-button type="primary" @click="handleFieldConfigExport">
            <el-icon><Download /></el-icon>导出配置
          </el-button>
          <el-button type="danger" @click="handleFieldConfigReset" :disabled="fieldConfigLoading">
            <el-icon><RefreshLeft /></el-icon>恢复默认
          </el-button>
        </div>
      </template>
    </el-dialog>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted, computed } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { Document, Money, SuccessFilled, DataLine, Setting, Download, RefreshLeft, ArrowUp, ArrowDown } from '@element-plus/icons-vue'
import request from '@/api/request'
import {
  getQuotationList,
  getQuotationDetail,
  deleteQuotation as deleteQuotationApi,
  sendQuotation as sendQuotationApi,
  acceptQuotation as acceptQuotationApi,
  rejectQuotation as rejectQuotationApi
} from '@/api/quotation'
import QuotationFormDialog from '@/components/quotation/QuotationFormDialog.vue'
import { getFieldConfigList, updateFieldConfig, batchUpdateFieldOrder, resetFieldConfig } from '@/api/fieldConfig'
import { cleanSearchParams } from '@/utils/formCleaner'

const quotations = ref([])
const loading = ref(false)
const currentPage = ref(1)
const pageSize = ref(20)
const total = ref(0)
const showCreateDialog = ref(false)
const editingId = ref(null)
const editingData = ref(null)

const searchForm = ref({ keyword: '', status: '' })

const selectedRows = ref([])
const versionCollapse = ref(['history'])
const versionLogs = ref([])

const stats = ref({
  total: 0,
  totalAmount: 0,
  acceptRate: 0,
  avgDiscount: 100
})

const statusMap: Record<number | string, string> = {
  0: '草稿', 1: '已发送', 2: '已接受', 3: '已拒绝', 4: '已过期',
  'draft': '草稿', 'sent': '已发送', 'confirmed': '已接受', 'rejected': '已拒绝', 'expired': '已过期'
}
const statusTypeMap: Record<number | string, string> = {
  0: '', 1: 'primary', 2: 'success', 3: 'danger', 4: 'info',
  'draft': '', 'sent': 'primary', 'confirmed': 'success', 'rejected': 'danger', 'expired': 'info'
}

// 标准化状态值（将字符串转为数字，兼容新旧数据）
const normalizeStatus = (status: number | string): number => {
  const strMap: Record<string, number> = { 'draft': 0, 'sent': 1, 'confirmed': 2, 'rejected': 3, 'expired': 4 }
  if (typeof status === 'string') return strMap[status] ?? 0
  return status
}

// ============ 字段配置相关 ============
const fieldConfigVisible = ref(false)
const fieldConfigLoading = ref(false)
const fieldConfigList = ref([])

// 可见字段配置（按顺序排序）
const visibleFieldConfigs = computed(() => {
  return fieldConfigList.value
    .filter(f => f.is_visible)
    .sort((a, b) => (a.field_order || 0) - (b.field_order || 0))
})

const formatAmount = (amount) => {
  if (!amount && amount !== 0) return '0.00'
  return parseFloat(amount).toLocaleString('zh-CN', { minimumFractionDigits: 2, maximumFractionDigits: 2 })
}

const isExpired = (row) => {
  if (!row.valid_until) return false
  const today = new Date()
  today.setHours(0, 0, 0, 0)
  const validDate = new Date(row.valid_until)
  return validDate < today && row.status !== 2 && row.status !== 3
}

const tableRowClassName = ({ row }) => {
  if (isExpired(row)) {
    return 'expired-row'
  }
  return ''
}

const handleSelectionChange = (rows) => {
  selectedRows.value = rows
}

const calculateRealProfit = (row) => {
  const items = row.items || []
  if (items.length === 0) return { profit: 0, cost: 0, rate: 0 }

  let totalSales = 0, totalCost = 0
  items.forEach(item => {
    totalSales += (item.quantity || 0) * (item.unit_price || 0)
    totalCost += (item.quantity || 0) * (item.cost_price || 0)
  })

  const finalAmount = totalSales * (row.discount || 1)
  const finalCost = totalCost * (row.discount || 1)
  const profit = finalAmount - finalCost
  const rate = finalAmount > 0 ? (profit / finalAmount * 100) : 0

  return { profit, cost: finalCost, rate }
}

const calculateProfit = (row) => calculateRealProfit(row).profit
const calculateProfitRate = (row) => calculateRealProfit(row).rate.toFixed(1)
const calculateCost = (row) => calculateRealProfit(row).cost

const getProfitRateType = (row) => {
  const rate = parseFloat(calculateProfitRate(row))
  if (rate >= 30) return 'success'
  if (rate >= 15) return 'warning'
  if (rate > 0) return 'danger'
  return 'info'
}

const getProfitColor = (row) => {
  const rate = parseFloat(calculateProfitRate(row))
  if (rate >= 30) return '#67c23a'
  if (rate >= 15) return '#e6a23c'
  return '#f56c6c'
}

const getProfitProgressColor = (row) => {
  const rate = parseFloat(calculateProfitRate(row))
  if (rate >= 30) return '#67c23a'
  if (rate >= 15) return '#e6a23c'
  return '#f56c6c'
}

const fetchQuotations = async () => {
  loading.value = true
  try {
    const params = cleanSearchParams({ page: currentPage.value, size: pageSize.value, ...searchForm.value })
    const res = await getQuotationList(params)
    quotations.value = res.data?.items || []
    total.value = res.data?.total || 0
    calculateStats()
  } catch (error) {
    ElMessage.error('获取报价列表失败')
  } finally { loading.value = false }
}

const calculateStats = () => {
  const list = quotations.value
  stats.value.total = total.value

  const totalAmount = list.reduce((sum, item) => sum + (item.final_amount || 0), 0)
  stats.value.totalAmount = totalAmount

  const acceptedCount = list.filter(item => item.status === 2).length
  stats.value.acceptRate = list.length > 0 ? ((acceptedCount / list.length) * 100).toFixed(1) : 0

  const avgDiscount = list.length > 0
    ? (list.reduce((sum, item) => sum + ((item.discount || 1) * 100), 0) / list.length).toFixed(1)
    : 100
  stats.value.avgDiscount = avgDiscount
}

// 打开新建报价对话框
const openCreateDialog = () => {
  editingId.value = null
  editingData.value = null
  showCreateDialog.value = true
}

// 报价表单成功回调
const handleQuotationSuccess = () => {
  showCreateDialog.value = false
  editingId.value = null
  editingData.value = null
  fetchQuotations()
}

const sendQuotation = async (row) => {
  try {
    await sendQuotationApi(row.id)
    ElMessage.success('报价已发送')
    fetchQuotations()
  } catch (error) {
    ElMessage.error('发送报价失败')
  }
}

const deleteQuotation = async (row) => {
  try {
    await ElMessageBox.confirm('确定删除该报价吗？', '提示', { type: 'warning' })
    await deleteQuotationApi(row.id)
    ElMessage.success('报价已删除')
    fetchQuotations()
  } catch (error) {
    if (error !== 'cancel') ElMessage.error('删除报价失败')
  }
}

const detailVisible = ref(false)
const detailData = ref(null)

const viewDetail = async (row) => {
  try {
    const res = await getQuotationDetail(row.id)
    detailData.value = res.data
    versionLogs.value = []
    try {
      const logRes = await request.get('/quotation/' + row.id + '/versions')
      versionLogs.value = logRes.data || []
    } catch (e) {
      /* 暂无版本历史API支持 */
    }
    detailVisible.value = true
  } catch(e) { ElMessage.error('加载详情失败') }
}

const acceptQuotation = async (row) => {
  try {
    await ElMessageBox.confirm('确定接受该报价? 接受后将自动创建合同', '提示', {type:'success'})
    await acceptQuotationApi(row.id)
    ElMessage.success('报价已接受，已自动创建合同')
    fetchQuotations()
  } catch(e) { if (e !== 'cancel') ElMessage.error(e.response?.data?.detail || '操作失败') }
}

const rejectQuotation = async (row) => {
  try {
    await ElMessageBox.confirm('确定拒绝该报价?', '提示', {type:'warning'})
    await rejectQuotationApi(row.id)
    ElMessage.success('报价已拒绝')
    fetchQuotations()
  } catch(e) { if (e !== 'cancel') ElMessage.error(e.response?.data?.detail || '操作失败') }
}

const handleCopy = async (row) => {
  try {
    const res = await getQuotationDetail(row.id)
    const sourceData = res.data

    editingId.value = null
    editingData.value = {
      ...sourceData,
      id: null,
      quotation_no: '',
      remark: '复制自：' + sourceData.quotation_no
    }

    showCreateDialog.value = true
    ElMessage.info('已复制报价 ' + sourceData.quotation_no + '，请修改后保存为新报价')
  } catch (e) {
    ElMessage.error('复制报价失败')
  }
}

const handleExportExcel = async () => {
  let exportData = []

  if (selectedRows.value.length > 0) {
    exportData = selectedRows.value
  } else {
    exportData = quotations.value
  }

  if (exportData.length === 0) {
    ElMessage.warning('没有可导出的数据')
    return
  }

  const headers = ['报价单号', '客户名称', '总金额', '折扣', '最终金额', '状态', '有效期至']
  const rows = exportData.map(item => [
    item.quotation_no,
    item.customer_name,
    item.total_amount,
    ((item.discount || 1) * 100).toFixed(0) + '%',
    item.final_amount,
    statusMap[item.status],
    item.valid_until
  ])

  let csvContent = '\uFEFF' + headers.join(',') + '\n'
  rows.forEach(row => {
    csvContent += row.map(cell => '"' + (cell || '') + '"').join(',') + '\n'
  })

  const blob = new Blob([csvContent], { type: 'text/csv;charset=utf-8;' })
  const link = document.createElement('a')
  const url = URL.createObjectURL(blob)
  link.setAttribute('href', url)
  link.setAttribute('download', '报价单_' + new Date().toISOString().slice(0,10) + '.csv')
  link.style.visibility = 'hidden'
  document.body.appendChild(link)
  link.click()
  document.body.removeChild(link)

  ElMessage.success('成功导出 ' + exportData.length + ' 条报价数据')
}

const submitApproval = async (row) => {
  try {
    await ElMessageBox.confirm(
      '当前报价金额 ¥' + formatAmount(row.final_amount) + ' 超过 50,000 元，大额报价需审批后才能发送。确定提交审批吗？',
      '提交审批',
      { type: 'warning', confirmButtonText: '确定提交', cancelButtonText: '取消' }
    )

    await request.post('/quotation/' + row.id + '/submit-approval', {
      amount: row.final_amount,
      reason: '大额报价需审批'
    })

    ElMessage.success('已提交审批请求，请等待审批结果')
    fetchQuotations()
  } catch (e) {
    if (e !== 'cancel') {
      ElMessage.error(e.response?.data?.detail || '提交审批失败')
    }
  }
}

const handlePrint = (row) => {
  const printWindow = window.open('', '_blank')
  printWindow.document.write(`
    <html>
      <head><title>打印报价单 - ${row.quotation_no}</title></head>
      <body style="font-family: SimSun, serif; padding: 40px;">
        <h2 style="text-align:center;">报价单</h2>
        <table style="width:100%;border-collapse:collapse;margin-bottom:20px;">
          <tr><td style="padding:8px;border:1px solid #ddd;"><strong>报价单号：</strong>${row.quotation_no}</td></tr>
          <tr><td style="padding:8px;border:1px solid #ddd;"><strong>客户：</strong>${row.customer_name}</td></tr>
          <tr><td style="padding:8px;border:1px solid #ddd;"><strong>总金额：</strong>¥${formatAmount(row.total_amount)}</td></tr>
          <tr><td style="padding:8px;border:1px solid #ddd;"><strong>最终金额：</strong>¥${formatAmount(row.final_amount)}</td></tr>
          <tr><td style="padding:8px;border:1px solid #ddd;"><strong>有效期至：</strong>${row.valid_until}</td></tr>
          <tr><td style="padding:8px;border:1px solid #ddd;"><strong>状态：</strong>${statusMap[row.status]}</td></tr>
        </table>
        <script>window.print();window.close();<\/script>
      </body>
    </html>
  `)
  printWindow.document.close()
}

const resetSearch = () => {
  searchForm.value = { keyword: '', status: '' }
  currentPage.value = 1
  fetchQuotations()
}

const getLogType = (action) => {
  if (action.includes('创建')) return 'primary'
  if (action.includes('编辑') || action.includes('修改')) return 'warning'
  if (action.includes('审批')) return 'success'
  if (action.includes('删除')) return 'danger'
  return ''
}

const handlePageChange = (page) => {
  currentPage.value = page
  fetchQuotations()
}

function getRowProfitClass(row) {
  const profit = Number(row.row_profit || 0)
  return profit >= 0 ? 'profit-positive' : 'profit-negative'
}

function getRateTagType(rate) {
  const r = parseFloat(rate)
  if (r >= 30) return 'success'
  if (r >= 15) return 'warning'
  if (r > 0) return 'danger'
  return 'info'
}

// ============ 字段配置方法 ============

// 获取字段类型标签
function getFieldTypeTag(type: string) {
  const tagMap: Record<string, string> = {
    'string': '',
    'text': 'info',
    'number': 'success',
    'select': 'warning',
    'date': 'danger',
    'boolean': 'info'
  }
  return tagMap[type] || ''
}

// 获取字段类型标签文字
function getFieldTypeLabel(type: string) {
  const labelMap: Record<string, string> = {
    'string': '文本',
    'text': '长文本',
    'number': '数字',
    'select': '下拉选择',
    'date': '日期',
    'boolean': '布尔值'
  }
  return labelMap[type] || type
}

// 当前模块类型
const MODULE_TYPE = 'quotation'

// 获取字段列表
async function fetchFieldConfigList() {
  fieldConfigLoading.value = true
  try {
    const res = await getFieldConfigList(MODULE_TYPE)
    if (res.code === 200) {
      fieldConfigList.value = res.data.list.map((item: any) => ({
        ...item,
        editing: false,
        originalData: { ...item }
      }))
    } else {
      ElMessage.error(res.message || '获取字段列表失败')
    }
  } catch (error: any) {
    if (error.name === 'CanceledError' || error.message === 'canceled') {
      return
    }
    /* 获取字段列表失败 */
    ElMessage.error('获取字段列表失败')
  } finally {
    fieldConfigLoading.value = false
  }
}

// 显示字段配置对话框
function showFieldConfigDialog() {
  fieldConfigVisible.value = true
  fetchFieldConfigList()
}

// 可见性切换
async function handleFieldConfigVisibleChange(row: any, val: boolean) {
  try {
    const res = await updateFieldConfig(row.id, {
      is_visible: val
    })
    if (res.code !== 200) {
      row.is_visible = !val
      ElMessage.error(res.message || '更新失败')
    } else {
      await fetchFieldConfigList()
    }
  } catch (error) {
    row.is_visible = !val
    ElMessage.error('更新失败')
  }
}

// 上移字段
async function moveFieldConfigUp(index: number) {
  if (index === 0) return
  const list = fieldConfigList.value
  // 交换顺序值
  const tempOrder = list[index].field_order
  list[index].field_order = list[index - 1].field_order
  list[index - 1].field_order = tempOrder
  // 交换位置
  const temp = list[index]
  list[index] = list[index - 1]
  list[index - 1] = temp
  // 保存到后端
  await saveFieldConfigOrder()
}

// 下移字段
async function moveFieldConfigDown(index: number) {
  if (index === fieldConfigList.value.length - 1) return
  const list = fieldConfigList.value
  // 交换顺序值
  const tempOrder = list[index].field_order
  list[index].field_order = list[index + 1].field_order
  list[index + 1].field_order = tempOrder
  // 交换位置
  const temp = list[index]
  list[index] = list[index + 1]
  list[index + 1] = temp
  // 保存到后端
  await saveFieldConfigOrder()
}

// 保存字段顺序
async function saveFieldConfigOrder() {
  try {
    const orderList = fieldConfigList.value.map((item, index) => ({
      id: item.id,
      field_order: index + 1
    }))
    const res = await batchUpdateFieldOrder(orderList)
    if (res.code === 200) {
      ElMessage.success('顺序更新成功')
    } else {
      ElMessage.error(res.message || '顺序更新失败')
      // 重新加载
      await fetchFieldConfigList()
    }
  } catch (error) {
    /* 保存顺序失败 */
    ElMessage.error('保存顺序失败')
    // 重新加载
    await fetchFieldConfigList()
  }
}

// 行点击事件（防止与按钮冲突）
function handleFieldConfigRowClick(row: any) {
  // 可以在这里添加行点击逻辑，如编辑字段
}

// 列宽修改
async function handleFieldConfigWidthChange(row: any) {
  try {
    // 确保列宽是数字
    let width = parseInt(row.field_width)
    if (isNaN(width) || width < 50) {
      width = 120
      row.field_width = width
    }
    const res = await updateFieldConfig(row.id, {
      field_width: width
    })
    if (res.code === 200) {
      ElMessage.success('列宽更新成功')
      // 刷新列表以应用新列宽
      await fetchFieldConfigList()
    } else {
      ElMessage.error(res.message || '列宽更新失败')
      // 重新加载
      await fetchFieldConfigList()
    }
  } catch (error) {
    /* 列宽更新失败 */
    ElMessage.error('列宽更新失败')
    // 重新加载
    await fetchFieldConfigList()
  }
}

// 导出配置
async function handleFieldConfigExport() {
  try {
    const res = await request.get('/customer-field-config/export/json')
    if (res.code === 200) {
      const blob = new Blob([JSON.stringify(res.data, null, 2)], { type: 'application/json' })
      const link = document.createElement('a')
      link.href = URL.createObjectURL(blob)
      link.download = 'quotation_field_config_' + new Date().toISOString().slice(0, 10) + '.json'
      link.click()
      ElMessage.success('导出成功')
    } else {
      ElMessage.error(res.message || '导出失败')
    }
  } catch (error) {
    /* 导出失败 */
    ElMessage.error('导出失败')
  }
}

// 重置默认
async function handleFieldConfigReset() {
  try {
    await ElMessageBox.confirm(
      '确定恢复默认字段显示配置吗？',
      '确认重置',
      { type: 'warning' }
    )

    const res = await resetFieldConfig(MODULE_TYPE)
    if (res.code === 200) {
      ElMessage.success('重置成功')
      fetchFieldConfigList()
    } else {
      ElMessage.error(res.message || '重置失败')
    }
  } catch (error) {
    if (error !== 'cancel') {
      /* 重置失败 */
      ElMessage.error('重置失败')
    }
  }
}

onMounted(() => {
  fetchQuotations()
  fetchFieldConfigList()
})
</script>

<style scoped>
.quotation-container { padding: 12px; }
.card-header { display: flex; justify-content: space-between; align-items: center; }
.header-actions { display: flex; gap: 8px; }
.search-form { margin-bottom: 12px; }
.pagination { margin-top: 12px; display: flex; justify-content: flex-end; }

.stats-panel { margin-bottom: 8px; }
.stat-card { margin-bottom: 0; }
.stat-content { display: flex; align-items: center; gap: 12px; }
.stat-icon {
  width: 44px; height: 44px;
  border-radius: 10px;
  display: flex;
  align-items: center;
  justify-content: center;
  color: white;
  flex-shrink: 0;
}
.stat-info { flex: 1; }
.stat-value { font-size: 20px; font-weight: bold; color: #303133; line-height: 1.2; }
.stat-label { font-size: 12px; color: #909399; margin-top: 2px; }

.profit-analysis { background: #fafafa; padding: 16px; border-radius: 8px; margin: 16px 0; }
.profit-text { font-weight: 600; color: #67c23a; }
.profit-suffix { font-size: 14px; margin-left: 8px; }

.version-log p { margin: 4px 0 0; color: #909399; font-size: 13px; }

:deep(.expired-row) {
  background-color: #fef0f0 !important;
}
:deep(.expired-row:hover > td) {
  background-color: #fde2e2 !important;
}

.cost-summary-panel {
  background: linear-gradient(135deg, #f8fafc, #f1f5f9);
  border: 1px solid #e2e8f0;
  border-radius: 10px;
  padding: 14px 18px;
  margin-top: 12px;
}
.summary-row { display: flex; gap: 24px; flex-wrap: wrap; }
.summary-item { display: flex; flex-direction: column; gap: 4px; }
.summary-label { font-size: 12px; color: #6b7280; }
.summary-value { font-size: 18px; font-weight: 700; }
.summary-value.sales { color: #6366f1; }
.summary-value.cost { color: #6b7280; }
.summary-value.profit { color: #10b981; }
.summary-value.loss { color: #ef4444; }
.discount-row { border-top: 1px dashed #cbd5e1; padding-top: 10px; margin-top: 10px; }
.discount-info { font-size: 13px; color: #475569; width: 100%; text-align: center; }
.text-success { color: #10b981; font-weight: 600; }
.text-danger { color: #ef4444; font-weight: 600; }
.cost-price-text { color: #6b7280; font-size: 13px; }
.profit-positive { color: #10b981; font-weight: 600; }
.profit-negative { color: #ef4444; font-weight: 600; }

/* 字段配置对话框样式 */
.field-config-desc {
  margin-bottom: 10px;
}
.dialog-footer {
  display: flex;
  justify-content: flex-end;
  gap: 10px;
}

/* 报价产品明细样式 */
.product-items-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 12px;
  padding: 8px 12px;
  background-color: #f5f7fa;
  border-radius: 6px;
}

.summary-item.highlight {
  background: linear-gradient(135deg, #409eff 0%, #66b1ff 100%);
  color: white;
  padding: 12px 20px;
  border-radius: 8px;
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

/* 表单提示文字 */
.form-tip {
  font-size: 12px;
  color: #909399;
  margin-top: 4px;
  line-height: 1.4;
}
</style>
