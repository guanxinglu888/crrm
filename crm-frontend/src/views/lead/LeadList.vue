<template>
  <div class="lead-list">
    <!-- 顶部统计卡片 -->
    <el-row :gutter="16" class="stats-row">
      <el-col :span="6">
        <el-card shadow="hover" class="stat-card stat-total">
          <div class="stat-content">
            <div class="stat-icon"><el-icon :size="32"><Document /></el-icon></div>
            <div class="stat-info">
              <div class="stat-value">{{ stats.total ?? '-' }}</div>
              <div class="stat-label">线索总数</div>
            </div>
          </div>
        </el-card>
      </el-col>
      <el-col :span="6">
        <el-card shadow="hover" class="stat-card stat-today">
          <div class="stat-content">
            <div class="stat-icon"><el-icon :size="32"><Plus /></el-icon></div>
            <div class="stat-info">
              <div class="stat-value">{{ stats.todayNew ?? '-' }}</div>
              <div class="stat-label">今日新增</div>
            </div>
          </div>
        </el-card>
      </el-col>
      <el-col :span="6">
        <el-card shadow="hover" class="stat-card stat-contacted">
          <div class="stat-content">
            <div class="stat-icon"><el-icon :size="32"><Phone /></el-icon></div>
            <div class="stat-info">
              <div class="stat-value">{{ stats.contacted ?? '-' }}</div>
              <div class="stat-label">已联系数</div>
            </div>
          </div>
        </el-card>
      </el-col>
      <el-col :span="6">
        <el-card shadow="hover" class="stat-card stat-pending">
          <div class="stat-content">
            <div class="stat-icon"><el-icon :size="32"><Bell /></el-icon></div>
            <div class="stat-info">
              <div class="stat-value">{{ stats.pendingFollowUp ?? '-' }}</div>
              <div class="stat-label">待跟进数</div>
            </div>
          </div>
        </el-card>
      </el-col>
    </el-row>

    <!-- 搜索栏 + 来源分析 + 批量操作 -->
    <div class="search-bar">
      <div class="search-left">
        <el-input v-model="searchForm.keyword" placeholder="搜索企业名称/联系人/电话" style="width: 280px" clearable @keyup.enter="handleSearch">
          <template #prefix><el-icon><Search /></el-icon></template>
        </el-input>
        <el-select v-model="searchForm.source" placeholder="来源" clearable style="width: 120px">
          <el-option label="网络推广" value="网络推广" />
          <el-option label="电话咨询" value="电话咨询" />
          <el-option label="客户介绍" value="客户介绍" />
          <el-option label="展会活动" value="展会活动" />
          <el-option label="自主开发" value="自主开发" />
        </el-select>
        <el-select v-model="searchForm.level" placeholder="等级" clearable style="width: 100px">
          <el-option label="A" value="A" />
          <el-option label="B" value="B" />
          <el-option label="C" value="C" />
          <el-option label="D" value="D" />
        </el-select>
        <el-select v-model="searchForm.status" placeholder="状态" clearable style="width: 120px">
          <el-option label="新建" :value="0" />
          <el-option label="已联系" :value="1" />
          <el-option label="已转化" :value="2" />
          <el-option label="无效" :value="3" />
        </el-select>
        <el-button type="primary" @click="handleSearch"><el-icon><Search /></el-icon>搜索</el-button>
        <el-button type="success" @click="showCreateDialog"><el-icon><Plus /></el-icon>新建线索</el-button>
        <el-button type="info" @click="showFieldConfigDialog"><el-icon><Setting /></el-icon>字段配置</el-button>
      </div>
    </div>

    <!-- 来源分析标签 + 批量操作工具栏 -->
    <div class="toolbar-row">
      <div class="source-tags" v-if="sourceStats.length > 0">
        <span class="source-label">来源分布：</span>
        <el-tag
          v-for="item in sourceStats"
          :key="item.source"
          :type="searchForm.source === item.source ? '' : 'info'"
          :effect="searchForm.source === item.source ? 'dark' : 'plain'"
          class="source-tag"
          @click="filterBySource(item.source)"
          clickable
        >
          {{ item.source }} ({{ item.count }})
        </el-tag>
        <el-tag type="warning" effect="plain" class="source-tag" @click="clearSourceFilter" v-if="searchForm.source">清除筛选</el-tag>
      </div>
      <div class="batch-actions">
        <el-button type="primary" plain :disabled="selectedRows.length === 0" @click="batchConvert">
          <el-icon><RefreshRight /></el-icon>批量转化 ({{ selectedRows.length }})
        </el-button>
        <el-button type="warning" plain :disabled="selectedRows.length === 0" @click="showBatchAssignDialog">
          <el-icon><User /></el-icon>批量分配 ({{ selectedRows.length }})
        </el-button>
        <el-button type="success" plain :disabled="selectedRows.length === 0" @click="batchExport">
          <el-icon><Download /></el-icon>批量导出 ({{ selectedRows.length }})
        </el-button>
      </div>
    </div>

    <!-- 数据表格 -->
    <el-table
      ref="tableRef"
      :data="leadList"
      v-loading="loading"
      border
      stripe
      style="width: 100%"
      @selection-change="handleSelectionChange"
      :row-class-name="rowClassName"
    >
      <el-table-column type="selection" width="50" fixed="left" />
      <!-- 动态渲染所有字段列 -->
      <template v-for="field in visibleFieldConfigs" :key="field.field_key">
        <!-- 企业名称 - 特殊渲染 -->
        <el-table-column
          v-if="field.field_key === 'company_name'"
          :prop="field.field_key"
          :label="field.field_name"
          :width="field.field_width || 180"
          min-width="180"
          show-overflow-tooltip
        >
          <template #default="{ row }">
            <a class="company-link" @click="showDetailDialog(row)">
              {{ row.company_name }}
            </a>
          </template>
        </el-table-column>
        <!-- 等级 - 特殊渲染 -->
        <el-table-column
          v-else-if="field.field_key === 'level'"
          :prop="field.field_key"
          :label="field.field_name"
          :width="field.field_width || 70"
        >
          <template #default="{ row }">
            <el-tag :type="getLevelType(row.level)" size="small">{{ row.level || '-' }}</el-tag>
          </template>
        </el-table-column>
        <!-- 状态 - 特殊渲染 -->
        <el-table-column
          v-else-if="field.field_key === 'status'"
          :prop="field.field_key"
          :label="field.field_name"
          :width="field.field_width || 90"
        >
          <template #default="{ row }">
            <el-tag :type="getStatusType(row.status)">{{ getStatusText(row.status) }}</el-tag>
          </template>
        </el-table-column>
        <!-- 负责人 - 特殊渲染 -->
        <el-table-column
          v-else-if="field.field_key === 'owner_id'"
          :prop="field.field_key"
          :label="field.field_name"
          :width="field.field_width || 100"
          show-overflow-tooltip
        >
          <template #default="{ row }">
            <span>{{ getOwnerName(row.owner_id) }}</span>
          </template>
        </el-table-column>
        <!-- 最后联系 - 特殊渲染 -->
        <el-table-column
          v-else-if="field.field_key === 'last_contact_time'"
          :prop="field.field_key"
          :label="field.field_name"
          :width="field.field_width || 160"
        >
          <template #default="{ row }">
            <span :class="{ 'overdue-text': isOverdue(row.last_contact_time) }">
              {{ row.last_contact_time || '从未联系' }}
            </span>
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
      <el-table-column label="操作" width="340" fixed="right">
        <template #default="{ row }">
          <el-button type="primary" link @click="handleEdit(row)">编辑</el-button>
          <el-button type="primary" link @click="showFollowUpDialog(row)" v-if="row.status === 0 || row.status === 1">跟进</el-button>
          <el-button type="warning" link @click="showAssignDialog(row)" v-if="row.status === 0 || row.status === 1">分配</el-button>
          <el-button type="success" link @click="handleConvert(row)" v-if="row.status === 0 || row.status === 1">转化</el-button>
          <el-button type="info" link @click="showInvalidDialog(row)" v-if="row.status === 0 || row.status === 1">标记无效</el-button>
          <el-button type="danger" link @click="handleDelete(row)" v-if="row.status === 0 || row.status === 1">删除</el-button>
        </template>
      </el-table-column>
    </el-table>

    <el-pagination
      v-model:current-page="pagination.page"
      v-model:page-size="pagination.size"
      :total="pagination.total"
      :page-sizes="[20, 50, 100]"
      layout="total, sizes, prev, pager, next, jumper"
      @current-change="loadData"
      @size-change="loadData"
      style="margin-top: 20px; justify-content: flex-end"
    />

    <!-- 新建/编辑弹窗 -->
    <LeadFormDialog
      :visible="dialogVisible"
      :mode="isEdit ? 'edit' : 'create'"
      :edit-data="currentEditData"
      @update:visible="dialogVisible = $event"
      @success="onFormSuccess"
    />

    <!-- 分配弹窗 -->
    <el-dialog v-model="assignDialogVisible" title="分配线索" width="400px" destroy-on-close>
      <el-form label-width="80px">
        <el-form-item label="线索">
          <el-input :model-value="currentRow?.company_name" disabled />
        </el-form-item>
        <el-form-item label="分配给">
          <el-select v-model="assignForm.owner_id" filterable placeholder="选择销售人员" style="width: 100%">
            <el-option v-for="u in userOptions" :key="u.id" :label="u.real_name || u.username" :value="u.id" />
          </el-select>
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="assignDialogVisible = false">取消</el-button>
        <el-button type="primary" @click="confirmAssign" :loading="assignLoading">确认分配</el-button>
      </template>
    </el-dialog>

    <!-- 批量分配弹窗 -->
    <el-dialog v-model="batchAssignDialogVisible" title="批量分配线索" width="400px" destroy-on-close>
      <el-alert type="info" :closable="false" style="margin-bottom: 16px">
        已选择 {{ selectedRows.length }} 条线索进行批量分配
      </el-alert>
      <el-form label-width="80px">
        <el-form-item label="分配给">
          <el-select v-model="batchAssignForm.owner_id" filterable placeholder="选择销售人员" style="width: 100%">
            <el-option v-for="u in userOptions" :key="u.id" :label="u.real_name || u.username" :value="u.id" />
          </el-select>
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="batchAssignDialogVisible = false">取消</el-button>
        <el-button type="primary" @click="confirmBatchAssign" :loading="batchAssignLoading">确认批量分配</el-button>
      </template>
    </el-dialog>

    <!-- 标记无效弹窗 -->
    <el-dialog v-model="invalidDialogVisible" title="标记无效" width="450px" destroy-on-close>
      <el-alert type="warning" :closable="false" style="margin-bottom: 16px">
        标记无效后该线索将无法再进行转化操作
      </el-alert>
      <el-form label-width="100px">
        <el-form-item label="无效原因">
          <el-radio-group v-model="invalidForm.invalid_reason">
            <el-radio value="号码错误">号码错误</el-radio>
            <el-radio value="客户无意向">客户无意向</el-radio>
            <el-radio value="重复线索">重复线索</el-radio>
            <el-radio value="其他">其他</el-radio>
          </el-radio-group>
        </el-form-item>
        <el-form-item label="备注说明">
          <el-input v-model="invalidForm.remark" type="textarea" :rows="3" placeholder="请输入无效原因说明（可选）" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="invalidDialogVisible = false">取消</el-button>
        <el-button type="info" @click="confirmInvalid" :loading="invalidLoading">确认标记</el-button>
      </template>
    </el-dialog>

    <!-- 快速跟进备注弹窗 -->
    <FollowUpFormDialog
      :visible="followUpDialogVisible"
      mode="create"
      :quick-mode="true"
      :prefill-customer-id="currentRow?.customer_id"
      :customer-options="currentRow ? [currentRow] : []"
      :contract-options="[]"
      @update:visible="followUpDialogVisible = $event"
      @success="handleFollowUpSuccess"
    />

    <!-- 字段配置对话框 -->
    <el-dialog v-model="fieldConfigVisible" title="线索列表字段显示配置" width="800px" destroy-on-close>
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

    <!-- 线索详情弹窗 -->
    <el-dialog v-model="detailDialogVisible" title="线索详情" width="720px" destroy-on-close>
      <div class="detail-header">
        <h3>{{ detailRow?.company_name }}</h3>
        <el-tag :type="getStatusType(detailRow?.status)" size="large">{{ getStatusText(detailRow?.status) }}</el-tag>
      </div>
      <el-tabs v-model="detailActiveTab">
        <el-tab-pane label="基本信息" name="basic">
          <el-descriptions :column="2" border size="default">
            <el-descriptions-item label="企业名称">{{ detailRow?.company_name }}</el-descriptions-item>
            <el-descriptions-item label="联系人">{{ detailRow?.contact_person }}</el-descriptions-item>
            <el-descriptions-item label="电话">{{ detailRow?.phone }}</el-descriptions-item>
            <el-descriptions-item label="邮箱">{{ detailRow?.email }}</el-descriptions-item>
            <el-descriptions-item label="职位">{{ detailRow?.position }}</el-descriptions-item>
            <el-descriptions-item label="来源">{{ detailRow?.source }}</el-descriptions-item>
            <el-descriptions-item label="等级">
              <el-tag :type="getLevelType(detailRow?.level)" size="small">{{ detailRow?.level || '-' }}</el-tag>
            </el-descriptions-item>
            <el-descriptions-item label="负责人">{{ getOwnerName(detailRow?.owner_id) }}</el-descriptions-item>
            <el-descriptions-item label="行业">{{ detailRow?.industry }}</el-descriptions-item>
            <el-descriptions-item label="省份/城市">{{ detailRow?.province }} / {{ detailRow?.city }}</el-descriptions-item>
            <el-descriptions-item label="地址" :span="2">{{ detailRow?.address || '-' }}</el-descriptions-item>
            <el-descriptions-item label="备注" :span="2">{{ detailRow?.remark || '-' }}</el-descriptions-item>
          </el-descriptions>
        </el-tab-pane>
        <el-tab-pane label="操作日志" name="log">
          <el-timeline>
            <el-timeline-item timestamp="创建时间" placement="top" type="primary" :hollow="false">
              <el-card shadow="never">
                <p>线索由系统创建</p>
                <p class="log-time">{{ detailRow?.create_time }}</p>
              </el-card>
            </el-timeline-item>
            <el-timeline-item
              v-if="detailRow?.update_time && detailRow?.update_time !== detailRow?.create_time"
              timestamp="更新时间"
              placement="top"
              type="warning"
            >
              <el-card shadow="never">
                <p>线索信息被更新</p>
                <p class="log-time">{{ detailRow?.update_time }}</p>
              </el-card>
            </el-timeline-item>
            <el-timeline-item
              v-if="detailRow?.status >= 1"
              timestamp="联系记录"
              placement="top"
              type="success"
            >
              <el-card shadow="never">
                <p>{{ detailRow?.status === 1 ? '已联系' : detailRow?.status === 2 ? '已转化为客户' : '已标记为无效' }}</p>
                <p v-if="detailRow?.last_contact_time" class="log-time">最后联系：{{ detailRow?.last_contact_time }}</p>
              </el-card>
            </el-timeline-item>
            <el-timeline-item
              v-if="detailRow?.owner_id"
              timestamp="分配记录"
              placement="top"
              type=""
            >
              <el-card shadow="never">
                <p>已分配给：{{ getOwnerName(detailRow?.owner_id) }}</p>
              </el-card>
            </el-timeline-item>
            <el-timeline-item
              v-if="detailRow?.invalid_reason"
              timestamp="无效原因"
              placement="top"
              type="danger"
            >
              <el-card shadow="never">
                <p>{{ detailRow?.invalid_reason }}</p>
                <p v-if="detailRow?.remark" class="log-remark">{{ detailRow?.remark }}</p>
              </el-card>
            </el-timeline-item>
          </el-timeline>
        </el-tab-pane>
      </el-tabs>
      <template #footer>
        <el-button type="success" @click="handleConvert(detailRow)" v-if="detailRow?.status === 0 || detailRow?.status === 1">
          <el-icon><RefreshRight /></el-icon>转化客户
        </el-button>
        <el-button type="warning" @click="showAssignDialog(detailRow); detailDialogVisible = false" v-if="detailRow?.status === 0 || detailRow?.status === 1">
          <el-icon><User /></el-icon>分配
        </el-button>
        <el-button type="info" @click="showInvalidDialog(detailRow); detailDialogVisible = false" v-if="detailRow?.status === 0 || detailRow?.status === 1">
          标记无效
        </el-button>
        <el-button @click="detailDialogVisible = false">关闭</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive, onMounted, computed } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { Search, Plus, Document, Phone, Bell, RefreshRight, User, Download, Setting, RefreshLeft, ArrowUp, ArrowDown } from '@element-plus/icons-vue'
import request from '@/api/request'
import { getLeadList, updateLead, deleteLead, convertLead } from '@/api/lead'
import { getFieldConfigList, updateFieldConfig, batchUpdateFieldOrder, resetFieldConfig } from '@/api/fieldConfig'
import { cleanSearchParams } from '@/utils/formCleaner'
import { exportToExcel } from '@/utils/exportExcel'
import { LEAD_STATUS_MAP } from '@/constants'
import LeadFormDialog from '@/components/lead/LeadFormDialog.vue'
import FollowUpFormDialog from '@/components/followup/FollowUpFormDialog.vue'

const loading = ref(false)
const dialogVisible = ref(false)
const isEdit = ref(false)
const currentEditData = ref<any>(null)
const tableRef = ref()
const leadList = ref([])
const userOptions = ref([])
const currentRow = ref(null)
const detailRow = ref(null)
const selectedRows = ref([])

const assignDialogVisible = ref(false)
const assignLoading = ref(false)
const assignForm = reactive({ owner_id: null })

const batchAssignDialogVisible = ref(false)
const batchAssignLoading = ref(false)
const batchAssignForm = reactive({ owner_id: null })

const invalidDialogVisible = ref(false)
const invalidLoading = ref(false)
const invalidForm = reactive({ invalid_reason: '客户无意向', remark: '' })

const followUpDialogVisible = ref(false)

const detailDialogVisible = ref(false)
const detailActiveTab = ref('basic')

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

// 当前模块类型
const MODULE_TYPE = 'lead'

const searchForm = reactive({ keyword: '', source: '', level: '', status: '' })
const pagination = reactive({ page: 1, size: 20, total: 0 })

const stats = reactive({ total: null, todayNew: null, contacted: null, pendingFollowUp: null })
const sourceStats = ref([])

const getLevelType = (level) => {
  const map = { A: 'danger', B: 'warning', C: 'success', D: 'info' }
  return map[level] || 'info'
}

const getStatusType = (status) => LEAD_STATUS_MAP[status]?.type || 'info'
const getStatusText = (status) => LEAD_STATUS_MAP[status]?.label || '未知'

const getOwnerName = (ownerId) => {
  if (!ownerId) return '-'
  const user = userOptions.value.find(u => u.id === ownerId)
  return user ? (user.real_name || user.username) : '用户' + ownerId
}

const loadStats = async () => {
  try {
    const res = await request.get('/lead/stats')
    Object.assign(stats, res.data)
  } catch (e) { console.error(e) }
}

const loadSourceStats = async () => {
  try {
    const res = await request.get('/lead/source-stats')
    sourceStats.value = res.data || []
  } catch (e) { console.error(e) }
}

const loadData = async () => {
  loading.value = true
  try {
    const params = cleanSearchParams({ ...searchForm, page: pagination.page, size: pagination.size })
    const res = await getLeadList(params)
    leadList.value = res.data?.items || []
    pagination.total = res.data?.total || 0
  } catch (e) {
    ElMessage.error('加载失败')
  } finally {
    loading.value = false
  }
}

const handleSearch = () => { pagination.page = 1; loadData() }

const showCreateDialog = () => {
  isEdit.value = false
  currentEditData.value = null
  dialogVisible.value = true
}

const handleEdit = (row) => {
  isEdit.value = true
  currentEditData.value = row
  dialogVisible.value = true
}

const onFormSuccess = () => {
  loadData()
  loadStats()
  loadSourceStats()
}

const handleConvert = async (row) => {
  try {
    await ElMessageBox.confirm('确定将该线索转化为客户吗?', '提示', { type: 'warning' })
    await convertLead(row.id)
    ElMessage.success('转化成功')
    loadData()
    loadStats()
  } catch (e) {
    if (e !== 'cancel') ElMessage.error('转化失败')
  }
}

const handleDelete = async (row) => {
  try {
    await ElMessageBox.confirm('确定删除该线索吗?', '提示', { type: 'warning' })
    await deleteLead(row.id)
    ElMessage.success('删除成功')
    loadData()
    loadStats()
    loadSourceStats()
  } catch (e) {
    if (e !== 'cancel') ElMessage.error('删除失败')
  }
}

const loadUsers = async () => {
  try {
    const res = await request.get('/user/list')
    userOptions.value = res.data?.items || []
  } catch (e) { console.error(e) }
}

const showAssignDialog = (row) => {
  currentRow.value = row
  assignForm.owner_id = null
  loadUsers()
  assignDialogVisible.value = true
}

const confirmAssign = async () => {
  if (!assignForm.owner_id) {
    ElMessage.warning('请选择分配对象')
    return
  }
  assignLoading.value = true
  try {
    await updateLead(currentRow.value.id, { owner_id: assignForm.owner_id, status: 1 })
    ElMessage.success('分配成功')
    assignDialogVisible.value = false
    loadData()
    loadStats()
  } catch (e) { ElMessage.error('分配失败') }
  finally { assignLoading.value = false }
}

const showInvalidDialog = (row) => {
  currentRow.value = row
  invalidForm.invalid_reason = '客户无意向'
  invalidForm.remark = ''
  invalidDialogVisible.value = true
}

const confirmInvalid = async () => {
  invalidLoading.value = true
  try {
    await updateLead(currentRow.value.id, {
      status: 3,
      invalid_reason: invalidForm.invalid_reason,
      remark: invalidForm.remark || '无效原因：' + invalidForm.invalid_reason
    })
    ElMessage.success('已标记为无效')
    invalidDialogVisible.value = false
    loadData()
    loadStats()
  } catch (e) { ElMessage.error('标记失败') }
  finally { invalidLoading.value = false }
}

const handleSelectionChange = (rows) => {
  selectedRows.value = rows
}

const batchConvert = async () => {
  if (selectedRows.value.length === 0) return
  try {
    await ElMessageBox.confirm('确定将选中的 ' + selectedRows.value.length + ' 条线索全部转化为客户吗?', '批量转化', { type: 'warning' })
    const ids = selectedRows.value.map(r => r.id)
    await request.post('/lead/batch-convert', { ids })
    ElMessage.success('成功转化 ' + ids.length + ' 条线索')
    tableRef.value.clearSelection()
    loadData()
    loadStats()
  } catch (e) {
    if (e !== 'cancel') ElMessage.error('批量转化失败')
  }
}

const showBatchAssignDialog = () => {
  if (selectedRows.value.length === 0) return
  batchAssignForm.owner_id = null
  loadUsers()
  batchAssignDialogVisible.value = true
}

const confirmBatchAssign = async () => {
  if (!batchAssignForm.owner_id) {
    ElMessage.warning('请选择分配对象')
    return
  }
  batchAssignLoading.value = true
  try {
    const ids = selectedRows.value.map(r => r.id)
    await request.post('/lead/batch-assign', { ids, owner_id: batchAssignForm.owner_id })
    ElMessage.success('成功分配 ' + ids.length + ' 条线索')
    batchAssignDialogVisible.value = false
    tableRef.value.clearSelection()
    loadData()
    loadStats()
  } catch (e) { ElMessage.error('批量分配失败') }
  finally { batchAssignLoading.value = false }
}

const batchExport = () => {
  if (selectedRows.value.length === 0) return
  const columns = [
    { key: 'company_name', label: '企业名称' },
    { key: 'contact_person', label: '联系人' },
    { key: 'phone', label: '电话' },
    { key: 'email', label: '邮箱' },
    { key: 'position', label: '职位' },
    { key: 'source', label: '来源' },
    { key: 'level', label: '等级' },
    { key: 'status', label: '状态', formatter: v => LEAD_STATUS_MAP[v]?.label || '未知' },
    { key: 'industry', label: '行业' },
    { key: 'province', label: '省份' },
    { key: 'city', label: '城市' },
    { key: 'create_time', label: '创建时间' }
  ]
  const success = exportToExcel(selectedRows.value, columns, '线索列表')
  if (success) {
    ElMessage.success('已导出 ' + selectedRows.value.length + ' 条数据')
  }
}

const showFollowUpDialog = (row) => {
  currentRow.value = row
  followUpDialogVisible.value = true
}

const handleFollowUpSuccess = () => {
  followUpDialogVisible.value = false
  loadData()
}

const showDetailDialog = (row) => {
  detailRow.value = row
  detailActiveTab.value = 'basic'
  loadUsers()
  detailDialogVisible.value = true
}

const filterBySource = (source) => {
  searchForm.source = source
  pagination.page = 1
  loadData()
}

const clearSourceFilter = () => {
  searchForm.source = ''
  pagination.page = 1
  loadData()
}

const isOverdue = (lastContactTime) => {
  if (!lastContactTime) return true
  const now = Date.now()
  const last = new Date(lastContactTime).getTime()
  const diffDays = (now - last) / (1000 * 60 * 60 * 24)
  return diffDays > 3
}

const rowClassName = ({ row }) => {
  if (!row.last_contact_time && row.status !== 2 && row.status !== 3) return 'row-overdue-danger'
  if (row.last_contact_time) {
    const now = Date.now()
    const last = new Date(row.last_contact_time).getTime()
    const diffDays = (now - last) / (1000 * 60 * 60 * 24)
    if (diffDays > 7) return 'row-overdue-danger'
    if (diffDays > 3) return 'row-overdue-warning'
  }
  return ''
}

// ============ 字段配置方法 ============

// 获取字段类型标签
function getFieldTypeTag(type) {
  const tagMap = {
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
function getFieldTypeLabel(type) {
  const labelMap = {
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
      fieldConfigList.value = res.data.list.map((item) => ({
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

// 显示字段配置对话框
function showFieldConfigDialog() {
  fieldConfigVisible.value = true
  fetchFieldConfigList()
}

// 可见性切换
async function handleFieldConfigVisibleChange(row, val) {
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
async function moveFieldConfigUp(index) {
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
async function moveFieldConfigDown(index) {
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
      await fetchFieldConfigList()
    }
  } catch (error) {
    /* 保存顺序失败 */
    ElMessage.error('保存顺序失败')
    await fetchFieldConfigList()
  }
}

// 行点击事件（防止与按钮冲突）
function handleFieldConfigRowClick(row) {
  // 可以在这里添加行点击逻辑，如编辑字段
}

// 列宽修改
async function handleFieldConfigWidthChange(row) {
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
      await fetchFieldConfigList()
    } else {
      ElMessage.error(res.message || '列宽更新失败')
      await fetchFieldConfigList()
    }
  } catch (error) {
    console.error('列宽更新失败:', error)
    ElMessage.error('列宽更新失败')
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
      link.download = 'lead_field_config_' + new Date().toISOString().slice(0, 10) + '.json'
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
  loadData()
  loadStats()
  loadSourceStats()
  fetchFieldConfigList()
})
</script>

<style scoped>
.lead-list { padding: 4px; }

.stats-row { margin-bottom: 12px; }

.stat-card { cursor: default; transition: transform 0.2s; }
.stat-card:hover { transform: translateY(-1px); }

:deep(.stat-card .el-card__body) { padding: 10px 14px; }
.stat-content { display: flex; align-items: center; gap: 12px; }
.stat-icon { display: flex; align-items: center; justify-content: center; width: 44px; height: 44px; border-radius: 8px; color: #fff; }
.stat-total .stat-icon { background: linear-gradient(135deg, #409eff, #66b1ff); }
.stat-today .stat-icon { background: linear-gradient(135deg, #67c23a, #95d475); }
.stat-contacted .stat-icon { background: linear-gradient(135deg, #e6a23c, #eebe77); }
.stat-pending .stat-icon { background: linear-gradient(135deg, #f56c6c, #f89898); }

.stat-info { flex: 1; }
.stat-value { font-size: 22px; font-weight: 700; line-height: 1.2; color: #303133; }
.stat-label { font-size: 12px; color: #909399; margin-top: 2px; }

.search-bar { margin-bottom: 10px; display: flex; gap: 8px; flex-wrap: wrap; align-items: center; }
.search-left { display: flex; gap: 8px; flex-wrap: wrap; align-items: center; }

.toolbar-row {
  margin-bottom: 10px;
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: 10px;
  flex-wrap: wrap;
}

.source-tags { display: flex; align-items: center; gap: 8px; flex-wrap: wrap; }
.source-label { font-size: 13px; color: #606266; white-space: nowrap; }
.source-tag { cursor: pointer; transition: all 0.2s; }
.source-tag:hover { opacity: 0.8; transform: scale(1.05); }

.batch-actions { display: flex; gap: 8px; flex-wrap: wrap; }

.company-link {
  color: #409eff;
  text-decoration: none;
  cursor: pointer;
}
.company-link:hover {
  text-decoration: underline;
  color: #66b1ff;
}

.detail-header { display: flex; align-items: center; gap: 12px; margin-bottom: 20px; }
.detail-header h3 { margin: 0; font-size: 18px; color: #303133; }

.log-time { color: #909399; font-size: 12px; margin: 4px 0 0 0; }
.log-remark { color: #f56c6c; font-size: 13px; margin: 4px 0 0 0; }

.overdue-text { color: #e6a23c; font-weight: 600; }

:deep(.row-overdue-warning) { background-color: #fdf6ec !important; }
:deep(.row-overdue-danger) { background-color: #fef0f0 !important; }
</style>
