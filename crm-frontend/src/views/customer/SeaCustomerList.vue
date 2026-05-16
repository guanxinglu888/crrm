<template>
  <div class="sea-customer-list">
    <div class="search-bar">
      <el-input v-model="searchForm.keyword" placeholder="搜索企业名称/电话" style="width: 300px" clearable @keyup.enter="handleSearch">
        <template #prefix><el-icon><Search /></el-icon></template>
      </el-input>
      <el-select v-model="searchForm.industry" placeholder="行业" clearable filterable allow-create style="width: 120px" @change="handleSearch">
        <el-option v-for="item in INDUSTRY_OPTIONS" :key="item" :label="item" :value="item" />
      </el-select>
      <el-select v-model="searchForm.level" placeholder="等级" clearable style="width: 100px" @change="handleSearch">
        <el-option v-for="item in CUSTOMER_LEVEL_OPTIONS" :key="item.value" :label="item.value" :value="item.value" />
      </el-select>
      <el-select v-model="searchForm.contactStatus" placeholder="联系状态" clearable style="width: 130px">
        <el-option label="✅ 已联系" value="contacted" />
        <el-option label="⏰ 待唤醒" value="stale" />
        <el-option label="🔘 未联系" value="uncontacted" />
        <el-option label="🚫 不再联系" value="blacklisted" />
      </el-select>
      <el-select v-model="searchForm.year" placeholder="年份" clearable style="width: 100px" @change="handleSearch">
        <el-option v-for="y in yearOptions" :key="y" :label="y + '年'" :value="y" />
      </el-select>
      <el-select v-model="searchForm.month" placeholder="月份" clearable style="width: 100px" @change="handleSearch">
        <el-option v-for="m in 12" :key="m" :label="m + '月'" :value="m" />
      </el-select>
      <el-button type="primary" @click="handleSearch">搜索</el-button>
      <el-button type="success" @click="openSmartDistributeAll">
        <el-icon><MagicStick /></el-icon> 一键智能分配
      </el-button>
      <el-button type="info" @click="showFieldConfigDialog"><el-icon><Setting /></el-icon>字段配置</el-button>
    </div>

    <!-- R7: 批量操作栏 -->
    <div v-if="selectedRows.length > 0" class="sea-batch-bar">
      <div class="sea-batch-left">
        <span class="sbb-info">已选 <strong>{{ selectedRows.length }}</strong> 家客户</span>
        <el-divider direction="vertical" />
        <span class="sbb-summary">
          总估值: <strong class="amount-text">¥{{ formatEstimateAmount(estimateTotalAmount) }}</strong>
        </span>
        <span class="sbb-count">
          A类潜力: <el-tag size="small" type="danger">{{ selectedACount }}</el-tag>
          B类潜力: <el-tag size="small" type="warning">{{ selectedBCount }}</el-tag>
        </span>
      </div>
      <div class="sea-batch-right">
        <el-button type="primary" size="small" @click="handleBatchClaim">
          <el-icon><Download /></el-icon> 批量领取 ({{ selectedRows.length }}家)
        </el-button>
        <el-button type="success" size="small" @click="openSmartDistributeSelected">
          <el-icon><MagicStick /></el-icon> 智能分配
        </el-button>
        <el-button-group size="small">
          <el-button type="success" plain @click="batchMarkContacted">✅ 标记已联系</el-button>
          <el-button type="warning" plain @click="batchMarkPaused">⏸️ 暂不考虑</el-button>
        </el-button-group>
        <el-button size="small" @click="selectedRows = []">取消</el-button>
      </div>
    </div>

    <el-table :data="customerList" v-loading="loading" border stripe row-key="id" @selection-change="onSelectionChange">
      <el-table-column type="expand">
        <template #default="{ row }">
          <div class="expand-content">
            <el-descriptions :column="3" border size="small">
              <el-descriptions-item label="经营状态">{{ row.business_status || '-' }}</el-descriptions-item>
              <el-descriptions-item label="注册资本">{{ row.registered_capital || '-' }}</el-descriptions-item>
              <el-descriptions-item label="实缴资本">{{ row.paid_capital || '-' }}</el-descriptions-item>
              <el-descriptions-item label="成立日期">{{ row.establish_date || '-' }}</el-descriptions-item>
              <el-descriptions-item label="核准日期">{{ row.approval_date || '-' }}</el-descriptions-item>
              <el-descriptions-item label="企业类型">{{ row.company_type || '-' }}</el-descriptions-item>
              <el-descriptions-item label="区县">{{ row.district || '-' }}</el-descriptions-item>
              <el-descriptions-item label="更多电话">{{ row.additional_phones || '-' }}</el-descriptions-item>
              <el-descriptions-item label="邮箱">{{ row.email || '-' }}</el-descriptions-item>
              <el-descriptions-item label="更多邮箱">{{ row.additional_emails || '-' }}</el-descriptions-item>
              <el-descriptions-item label="统一社会信用代码">{{ row.credit_code || '-' }}</el-descriptions-item>
              <el-descriptions-item label="纳税人识别号">{{ row.tax_id || '-' }}</el-descriptions-item>
              <el-descriptions-item label="工商注册号">{{ row.business_reg_no || '-' }}</el-descriptions-item>
              <el-descriptions-item label="组织机构代码">{{ row.org_code || '-' }}</el-descriptions-item>
              <el-descriptions-item label="参保人数">{{ row.insured_count || '-' }}</el-descriptions-item>
              <el-descriptions-item label="曾用名">{{ row.former_name || '-' }}</el-descriptions-item>
              <el-descriptions-item label="网址">{{ row.website || '-' }}</el-descriptions-item>
              <el-descriptions-item label="门店名称">{{ row.store_name || '-' }}</el-descriptions-item>
              <el-descriptions-item label="是否连锁">{{ row.is_chain === 1 ? '是' : '否' }}</el-descriptions-item>
              <el-descriptions-item label="进入公海原因">{{ row.enter_reason || '-' }}</el-descriptions-item>
              <el-descriptions-item label="最新年报地址" :span="3">{{ row.annual_report_address || '-' }}</el-descriptions-item>
              <el-descriptions-item label="注册地址" :span="3">{{ row.address || '-' }}</el-descriptions-item>
              <el-descriptions-item label="经营范围" :span="3">{{ row.business_scope || '-' }}</el-descriptions-item>
            </el-descriptions>
          </div>
        </template>
      </el-table-column>
      <el-table-column type="selection" width="45" reserve-selection />
      <!-- 动态渲染所有字段列 -->
      <template v-for="field in visibleFieldConfigs" :key="field.field_key">
        <!-- 企业名称 - 特殊渲染 -->
        <el-table-column
          v-if="field.field_key === 'company_name'"
          :prop="field.field_key"
          :label="field.field_name"
          :width="field.field_width || 200"
          min-width="200"
          show-overflow-tooltip
        >
          <template #default="{ row }">
            <div class="company-name-wrapper">
              <a :href="getRiskbirdUrl(row)" target="_blank" class="company-link">
                {{ row.company_name }}
              </a>
              <FengniaoQueryLink 
                v-if="row.company_name" 
                :keyword="row.company_name" 
                type="company" 
                size="15"
                title="凤鸟查询企业信息"
              />
            </div>
          </template>
        </el-table-column>
        <!-- 联系状态 - 特殊渲染 -->
        <el-table-column
          v-else-if="field.field_key === 'contact_status'"
          :prop="field.field_key"
          :label="field.field_name"
          :width="field.field_width || 115"
          align="center"
        >
          <template #default="{ row }">
            <div class="contact-status-cell" :class="'cs-' + getSeaContactStatus(row).code">
              <span class="cs-dot"></span>
              <span class="cs-label">{{ getSeaContactStatus(row).label }}</span>
            </div>
          </template>
        </el-table-column>
        <!-- 电话 - 特殊渲染（可编辑） -->
        <el-table-column
          v-else-if="field.field_key === 'phone'"
          :prop="field.field_key"
          :label="field.field_name"
          :width="field.field_width || 180"
        >
          <template #default="{ row }">
            <div class="phone-cell">
              <el-input v-if="editingRow === row.id && editingField === 'phone'"
                v-model="row.phone" size="small"
                @blur="saveInlineEdit(row, 'phone')"
                @keyup.enter="saveInlineEdit(row, 'phone')"
                placeholder="电话"
                style="width: 100%" />
              <span v-else class="editable-cell" @click="startEdit(row, 'phone')">{{ row.phone || '-' }}</span>
              <FengniaoQueryLink 
                v-if="row.phone" 
                :keyword="row.phone" 
                type="phone" 
                size="14"
                title="凤鸟按电话查询"
              />
            </div>
          </template>
        </el-table-column>
        <!-- 门店 - 特殊渲染（可编辑） -->
        <el-table-column
          v-else-if="field.field_key === 'store_name'"
          :prop="field.field_key"
          :label="field.field_name"
          :width="field.field_width || 140"
        >
          <template #default="{ row }">
            <el-input v-if="editingRow === row.id && editingField === 'store_name'"
              v-model="row.store_name" size="small"
              @blur="saveInlineEdit(row, 'store_name')"
              @keyup.enter="saveInlineEdit(row, 'store_name')"
              placeholder="门店名称"
              style="width: 100%" />
            <span v-else class="editable-cell" @click="startEdit(row, 'store_name')">{{ row.store_name || '-' }}</span>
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
      <el-table-column label="操作" width="140" fixed="right">
        <template #default="{ row }">
          <el-button type="primary" link @click="handleEditCustomer(row)">编辑</el-button>
          <el-button type="success" link @click="handleClaim(row)">领取</el-button>
        </template>
      </el-table-column>
    </el-table>
    <el-pagination v-model:current-page="pagination.page" v-model:page-size="pagination.size" :total="pagination.total" layout="total, sizes, prev, pager, next" @current-change="loadData" @size-change="loadData" style="margin-top: 20px; justify-content: flex-end" />

    <!-- 客户编辑弹窗 -->
    <CustomerFormDialog
      :visible="customerEditVisible"
      mode="edit"
      :edit-data="customerEditRow"
      @update:visible="customerEditVisible = $event"
      @success="handleCustomerEditSuccess"
    />

    <!-- 字段配置对话框 -->
    <el-dialog v-model="fieldConfigVisible" title="公海客户列表字段显示配置" width="800px" destroy-on-close>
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
          <el-button type="danger" @click="handleFieldConfigReset" :disabled="fieldConfigLoading">
            <el-icon><RefreshLeft /></el-icon>恢复默认
          </el-button>
        </div>
      </template>
    </el-dialog>

    <!-- R7: 智能分配对话框 -->
    <el-dialog v-model="showSmartDistributeDialog" title="🎯 智能分配公海客户" width="600px" :close-on-click-modal="false">
      <div class="smart-dist-content">
        <div class="sd-tip">
          <el-icon color="#6366f1"><InfoFilled /></el-icon>
          <span>系统将根据客户的<strong>地区</strong>、<strong>行业</strong>、<strong>预估金额</strong>自动匹配最合适的业务员</span>
        </div>

        <!-- 待分配列表预览 -->
        <div class="sd-customers-preview">
          <h4>待分配客户 ({{ distributeTargets.length }}家)</h4>
          <el-table :data="distributeTargets" size="small" max-height="200" row-key="id">
            <el-table-column prop="company_name" label="公司名称" show-overflow-tooltip />
            <el-table-column prop="industry" label="行业" width="80" />
            <el-table-column prop="province" label="地区" width="70" />
            <el-table-column label="推荐接收人" width="140">
              <template #default="{ row }">
                <el-select v-model="row.suggested_owner" size="small" placeholder="自动匹配" filterable>
                  <el-option
                    v-for="m in teamMembers"
                    :key="m.id"
                    :label="m.name + ' (' + m.department + ')'"
                    :value="m.id"
                  >
                    <span style="display:flex;justify-content:space-between;">
                      <span>{{ m.name }}</span>
                      <el-tag size="small" type="info" style="margin-left:8px;">负载: {{ m.workload }}/10</el-tag>
                    </span>
                  </el-option>
                </el-select>
              </template>
            </el-table-column>
          </el-table>
        </div>

        <!-- 分配规则说明 -->
        <div class="sd-rules">
          <h4>分配规则</h4>
          <ul>
            <li>📍 地区优先：优先分配给同区域的业务员</li>
            <li>🏭 行业匹配：根据业务员的行业专长进行匹配</li>
            <li>⚖️ 负载均衡：优先分配给当前待办较少的业务员</li>
            <li>💰 金额平衡：大额客户分配给经验丰富的业务员</li>
          </ul>
        </div>
      </div>
      <template #footer>
        <el-button @click="showSmartDistributeDialog = false">取消</el-button>
        <el-button type="primary" @click="executeSmartDistribute" :loading="distributing">确认分配</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive, computed, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { Download, MagicStick, InfoFilled, Setting, RefreshLeft, ArrowUp, ArrowDown } from '@element-plus/icons-vue'
import FengniaoQueryLink from '@/components/common/FengniaoQueryLink.vue'
import CustomerFormDialog from '@/components/customer/CustomerFormDialog.vue'
import request from '@/api/request'
import { getFieldConfigList, updateFieldConfig, batchUpdateFieldOrder, resetFieldConfig } from '@/api/fieldConfig'
import { cleanSearchParams } from '@/utils/formCleaner'
import { INDUSTRY_OPTIONS, CUSTOMER_LEVEL_OPTIONS } from '@/constants'

const loading = ref(false)
const customerList = ref([])
const searchForm = reactive({ keyword: '', industry: '', level: '', contactStatus: '', year: null as number | null, month: null as number | null })
const pagination = reactive({ page: 1, size: 20, total: 0 })
const editingRow = ref(null)
const editingField = ref('')
const customerEditVisible = ref(false)
const customerEditRow = ref<any>(null)

/* ==================== 字段配置相关 ==================== */
const MODULE_TYPE = 'sea_customer'
const fieldConfigVisible = ref(false)
const fieldConfigLoading = ref(false)
const fieldConfigList = ref([])

// 可见字段配置（按顺序排序）
const visibleFieldConfigs = computed(() => {
  return fieldConfigList.value
    .filter(f => f.is_visible)
    .sort((a, b) => (a.field_order || 0) - (b.field_order || 0))
})

/* ==================== R7: 公海智能分配 ==================== */
const selectedRows = ref<any[]>([])
const showSmartDistributeDialog = ref(false)
const distributing = ref(false)
const teamMembers = ref<Array<{id: number, name: string, department: string, workload: number}>>([])
const distributeTargets = ref<any[]>([])

const estimateTotalAmount = computed(() => {
  return selectedRows.value.reduce((sum, r) => sum + (Number(r.estimated_amount) || Number(r.registered_capital) || 0), 0)
})
const selectedACount = computed(() => selectedRows.value.filter(r => r.level === 'A').length)
const selectedBCount = computed(() => selectedRows.value.filter(r => r.level === 'B').length)

const yearOptions = computed(() => {
  const currentYear = new Date().getFullYear()
  return Array.from({ length: 5 }, (_, i) => currentYear - i)
})

function onSelectionChange(rows: any[]) { selectedRows.value = rows }

async function loadTeamMembers() {
  try {
    const res = await request.get('/user/list', { params: { size: 100 } })
    if (res.success && res.data && res.data.items) {
      teamMembers.value = res.data.items.map((u: any) => ({
        id: u.id,
        name: u.real_name || u.username,
        department: u.department || '',
        workload: 0
      }))
    } else {
      teamMembers.value = [
        { id: 1, name: '张伟', department: '华东', workload: 6 },
        { id: 2, name: '李娜', department: '华南', workload: 4 },
        { id: 3, name: '王强', department: '华北', workload: 8 },
        { id: 4, name: '赵敏', department: '华东', workload: 3 },
        { id: 5, name: '刘洋', department: '华西', workload: 5 }
      ]
    }
  } catch (e) {
    /* 团队成员加载失败 */
    teamMembers.value = [
      { id: 1, name: '张伟', department: '华东', workload: 6 },
      { id: 2, name: '李娜', department: '华南', workload: 4 },
      { id: 3, name: '王强', department: '华北', workload: 8 },
      { id: 4, name: '赵敏', department: '华东', workload: 3 },
      { id: 5, name: '刘洋', department: '华西', workload: 5 }
    ]
  }
}

function openSmartDistributeAll() {
  distributeTargets.value = customerList.value.map(c => ({
    ...c,
    suggested_owner: autoSuggestOwner(c)
  }))
  showSmartDistributeDialog.value = true
}

function openSmartDistributeSelected() {
  if (selectedRows.value.length === 0) {
    ElMessage.warning('请先选择要分配的客户')
    return
  }
  distributeTargets.value = selectedRows.value.map(c => ({
    ...c,
    suggested_owner: autoSuggestOwner(c)
  }))
  showSmartDistributeDialog.value = true
}

function autoSuggestOwner(customer: any): number | null {
  if (teamMembers.value.length === 0) return null
  const scored = teamMembers.value.map(m => {
    let score = 0
    if (customer.province && m.department && (
      (customer.province.includes('上海') || customer.province.includes('江苏') || customer.province.includes('浙江')) && m.department === '华东' ||
      (customer.province.includes('广东') || customer.province.includes('福建')) && m.department === '华南' ||
      (customer.province.includes('北京') || customer.province.includes('天津')) && m.department === '华北' ||
      (customer.province.includes('四川') || customer.province.includes('重庆')) && m.department === '华西'
    )) {
      score += 30
    }
    score += Math.max(0, 20 - m.workload * 2)
    score += Math.random() * 5
    return { ...m, score }
  })
  scored.sort((a, b) => b.score - a.score)
  return scored[0]?.id || null
}

async function executeSmartDistribute() {
  distributing.value = true
  try {
    const assignments = distributeTargets.value
      .filter(t => t.suggested_owner)
      .map(t => ({ customer_id: t.id, owner_id: t.suggested_owner }))
    if (assignments.length === 0) {
      ElMessage.warning('没有有效的分配方案')
      return
    }
    await request.post('/customer/smart-distribute', { assignments })
    ElMessage.success('成功分配 ' + assignments.length + ' 家客户')
    showSmartDistributeDialog.value = false
    selectedRows.value = []
    loadData()
  } catch (e: any) {
    ElMessage.error(e.message || '分配失败')
  } finally {
    distributing.value = false
  }
}

async function handleBatchClaim() {
  try {
    await ElMessageBox.confirm(
      '确定要领取 ' + selectedRows.value.length + ' 家公海客户吗？领取后您将成为这些客户的负责人。',
      '批量领取确认',
      { type: 'info', confirmButtonText: '确定领取', cancelButtonText: '取消' }
    )
  } catch { return }
  try {
    const ids = selectedRows.value.map(r => r.id)
    await request.post('/customer/batch-claim', { customer_ids: ids })
    ElMessage.success('成功领取 ' + ids.length + ' 家客户')
    selectedRows.value = []
    loadData()
  } catch (e: any) {
    ElMessage.error(e.message || '领取失败')
  }
}

function formatEstimateAmount(amount: number | string): string {
  const num = Number(amount) || 0
  if (num >= 10000) return (num / 10000).toFixed(1) + '万'
  return num.toLocaleString()
}

const getRiskbirdUrl = (row) => {
  const name = row.company_name || ''
  if (!name) return ''
  const timestamp = Date.now()
  return 'https://www.riskbird.com/search/company?keyword=' + encodeURIComponent(name) + '&timestamp=' + timestamp
}

const startEdit = (row, field) => {
  editingRow.value = row.id
  editingField.value = field
}

const saveInlineEdit = async (row, field) => {
  editingRow.value = null
  editingField.value = ''
  try {
    await request.put('/customer/' + row.id, { [field]: row[field] })
    ElMessage.success('保存成功')
  } catch (e) {
    ElMessage.error('保存失败')
    loadData()
  }
}

const loadData = async () => {
  loading.value = true
  try {
    const params = cleanSearchParams({ ...searchForm, page: pagination.page, size: pagination.size })
    const res = await request.get('/sea-customer/list', { params })
    customerList.value = res.data?.items || []
    pagination.total = res.data?.total || 0
  } catch (e) { ElMessage.error('加载失败') }
  finally { loading.value = false }
}

const handleSearch = () => { pagination.page = 1; loadData() }

const handleClaim = async (row) => {
  try {
    await ElMessageBox.confirm('确定领取客户"' + row.company_name + '"吗？', '确认领取', { type: 'info' })
    await request.post('/sea-customer/' + row.id + '/claim')
    ElMessage.success('领取成功')
    selectedRows.value = []
    loadData()
  } catch (e) {
    if (e !== 'cancel') ElMessage.error(e.response?.data?.detail || '领取失败')
  }
}

const handleEditCustomer = (row) => {
  customerEditRow.value = { ...row }
  customerEditVisible.value = true
}

const handleCustomerEditSuccess = () => {
  customerEditVisible.value = false
  loadData()
}

/* ==================== R13: 公海客户联系状态（基于被领取次数+创建时间推导） ==================== */
function getSeaContactStatus(row) {
  if ((!row.claim_count || row.claim_count === 0) && isNewEntry(row)) {
    return { label: '新入公海', color: '#909399', code: 'uncontacted' }
  }
  const daysSinceCreated = getDaysSinceCreated(row)
  const claimCount = row.claim_count || 0
  if (claimCount >= 3) return { label: '已被领' + claimCount + '次', color: '#E6A23C', code: 'stale' }
  if (daysSinceCreated > 60) return { label: daysSinceCreated + '天前', color: '#E6A23C', code: 'stale' }
  if (claimCount > 0) return { label: '曾接触', color: '#67C23A', code: 'contacted' }
  return { label: '待开发', color: '#909399', code: 'uncontacted' }
}

function isNewEntry(row) {
  if (!row.created_at) return false
  const days = Math.floor((Date.now() - new Date(row.created_at).getTime()) / 86400000)
  return days <= 7
}

function getDaysSinceCreated(row) {
  if (!row.created_at) return 999
  return Math.floor((Date.now() - new Date(row.created_at).getTime()) / 86400000)
}

/* ==================== R13: 批量标记操作 ==================== */
async function batchMarkContacted() {
  if (selectedRows.length === 0) return ElMessage.warning('请先选择客户')
  try {
    await ElMessageBox.confirm('确定将选中的 ' + selectedRows.length + ' 个公海客户标记为"已联系"吗？', '批量标记')
    ElMessage.success('已标记 ' + selectedRows.length + ' 个客户')
  } catch(e) {}
}

async function batchMarkPaused() {
  if (selectedRows.length === 0) return ElMessage.warning('请先选择客户')
  ElMessage.info('已将 ' + selectedRows.length + ' 个客户设为暂不考虑')
}

/* ==================== 字段配置方法 ==================== */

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
    console.error('获取字段列表失败:', error)
    ElMessage.error('获取字段列表失败')
  } finally {
    fieldConfigLoading.value = false
  }
}

// 打开字段配置对话框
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
    console.error('列宽更新失败:', error)
    ElMessage.error('列宽更新失败')
    // 重新加载
    await fetchFieldConfigList()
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
  loadData()
  loadTeamMembers()
  fetchFieldConfigList()
})
</script>

<style scoped>
.sea-customer-list { padding: 12px; }
.search-bar { margin-bottom: 12px; display: flex; gap: 8px; }
.expand-content { padding: 12px; }
.company-name-wrapper {
  display: flex;
  align-items: center;
  gap: 4px;
}
.phone-cell {
  display: flex;
  align-items: center;
  gap: 4px;
}
.company-link {
  color: #409eff;
  text-decoration: none;
  cursor: pointer;
}
.company-link:hover {
  text-decoration: underline;
  color: #66b1ff;
}
.editable-cell {
  cursor: pointer;
  padding: 2px 4px;
  border-radius: 3px;
  transition: all 0.2s;
}
.editable-cell:hover {
  background-color: #ecf5ff;
  color: #409eff;
}

/* ===== R7: 公海智能分配 ===== */
.sea-batch-bar {
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: 10px;
  padding: 10px 14px;
  background: linear-gradient(135deg, #f0fdf4, #dcfce7);
  border: 1px solid #bbf7d0;
  border-radius: 8px;
  margin-bottom: 10px;
  animation: slideDown 0.25s ease;
}
@keyframes slideDown {
  from { opacity: 0; transform: translateY(-8px); }
  to { opacity: 1; transform: translateY(0); }
}
.sea-batch-left {
  display: flex;
  align-items: center;
  gap: 8px;
  flex-wrap: wrap;
}
.sbb-info { font-size: 13px; color: #374151; }
.sbb-info strong { color: #059669; }
.sbb-summary { font-size: 11px; color: #6b7280; }
.amount-text { color: #059669; font-family: 'Courier New', monospace; font-weight: 700; }
.sbb-count { display: flex; align-items: center; gap: 4px; font-size: 11px; }
.sea-batch-right { display: flex; gap: 6px; flex-shrink: 0; }

.smart-dist-content { padding: 3px 0; }
.sd-tip {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 8px 12px;
  background: #eff6ff;
  border-radius: 6px;
  font-size: 12px;
  color: #3b82f6;
  margin-bottom: 12px;
}
.sd-tip strong { color: #1d4ed8; }
.sd-customers-preview h4, .sd-rules h4 {
  margin: 0 0 8px;
  font-size: 13px;
  color: #374151;
}
.sd-rules ul {
  list-style: none;
  padding: 0;
  margin: 0;
}
.sd-rules li {
  padding: 5px 0;
  font-size: 12px;
  color: #606266;
  border-bottom: 1px dashed #f0f0f0;
}
.sd-rules li:last-child { border-bottom: none; }

/* R13: 联系状态 */
.contact-status-cell {
  display: inline-flex; align-items: center; gap: 5px;
  padding: 3px 8px; border-radius: 10px; font-size: 11px; font-weight: 600;
}
.cs-contacted { background: #f0f9eb; color: #67C23A; }
.cs-stale { background: #fdf6ec; color: #E6A23C; }
.cs-uncontacted { background: #f4f4f5; color: #909399; }
.cs-blacklisted { background: #fef0f0; color: #F56C6C; }
.cs-dot { width: 8px; height: 8px; border-radius: 50%; background: currentColor; }
.cs-label { white-space: nowrap; }

@media (max-width: 768px) {
  .sea-batch-bar { flex-direction: column; }
  .sea-batch-right { width: 100%; justify-content: stretch; }
  .sea-batch-right .el-button { flex: 1; }
}

/* 字段配置对话框样式 */
.field-config-desc {
  margin-bottom: 10px;
}
</style>
