<template>
  <div class="customer-list">
    <div class="search-bar">
      <el-input v-model="searchForm.keyword" placeholder="搜索客户名称/电话/信用代码" style="width: 300px" @keyup.enter="handleSearch" clearable>
        <template #prefix><el-icon><Search /></el-icon></template>
      </el-input>
      <el-select v-model="searchForm.industry" placeholder="行业" clearable filterable allow-create style="width: 120px">
        <el-option v-for="item in INDUSTRY_OPTIONS" :key="item" :label="item" :value="item" />
      </el-select>
      <el-select v-model="searchForm.level" placeholder="等级" clearable style="width: 100px">
        <el-option v-for="item in CUSTOMER_LEVEL_OPTIONS" :key="item.value" :label="item.value" :value="item.value" />
      </el-select>
      <el-select v-model="searchForm.contactStatus" placeholder="联系状态" clearable style="width: 130px">
        <el-option label="✅ 已联系" value="contacted" />
        <el-option label="⏰ 待唤醒" value="stale" />
        <el-option label="🔘 未联系" value="uncontacted" />
        <el-option label="🚫 不再联系" value="blacklisted" />
      </el-select>
      <el-button type="primary" @click="handleSearch"><el-icon><Search /></el-icon>搜索</el-button>
      <el-divider direction="vertical" />
      <el-tooltip content="基于紧迫度×客户等级×商机阶段智能排序" placement="top">
        <el-select v-model="smartSortMode" placeholder="智能排序" clearable size="default" style="width: 120px" @change="handleSmartSort">
          <el-option label="🔴 紧急优先" value="urgency_desc" />
          <el-option label="🟢 建议优先" value="suggested_asc" />
          <el-option label="📊 A级优先" value="level_a_first" />
          <el-option label="⏰ 久未跟进" value="stale_first" />
        </el-select>
      </el-tooltip>
      <el-button @click="showImportDialog"><el-icon><Upload /></el-icon>导入</el-button>
      <el-button type="primary" @click="showCreateDialog"><el-icon><Plus /></el-icon>新建</el-button>
      <el-button type="success" @click="handleExport" :disabled="customerList.length === 0"><el-icon><Download /></el-icon>导出</el-button>
      <el-button type="warning" @click="showMergeDialog" :disabled="selectedRows.length !== 2"><el-icon><Connection /></el-icon>合并客户</el-button>
      <el-button type="info" @click="showFieldConfigDialog"><el-icon><Setting /></el-icon>字段配置</el-button>
      <div class="contact-stats-bar" v-if="customerList.length > 0">
        <span class="stat-chip cs-contacted" @click="searchForm.contactStatus = 'contacted'; handleSearch()">✅ {{ contactStats.contacted }}</span>
        <span class="stat-chip cs-stale" @click="searchForm.contactStatus = 'stale'; handleSearch()">⏰ {{ contactStats.stale }}</span>
        <span class="stat-chip cs-uncontacted" @click="searchForm.contactStatus = 'uncontacted'; handleSearch()">🔘 {{ contactStats.uncontacted }}</span>
        <span class="stat-chip cs-blacklisted" @click="searchForm.contactStatus = 'blacklisted'; handleSearch()">🚫 {{ contactStats.blacklisted }}</span>
        <span class="stat-divider">|</span>
        <span class="stat-total">共 {{ customerList.length }} 家</span>
      </div>
    </div>

    <el-table :data="customerList" v-loading="loading" border stripe row-key="id" style="width: 100%" @selection-change="handleSelectionChange">
      <el-table-column type="selection" width="45" :check-selectable="(row) => row.status === 1" />
      <el-table-column type="expand">
        <template #default="{ row }">
          <div class="expand-content">
            <el-descriptions :column="3" border size="small">
              <el-descriptions-item label="经营状态">{{ row.business_status || '-' }}</el-descriptions-item>
              <el-descriptions-item label="注册资本">{{ row.registered_capital || '-' }}</el-descriptions-item>
              <el-descriptions-item label="实缴资本">{{ row.paid_capital || '-' }}</el-descriptions-item>
              <el-descriptions-item label="成立日期">{{ row.establish_date || '-' }}</el-descriptions-item>
              <el-descriptions-item label="企业类型">{{ row.company_type || '-' }}</el-descriptions-item>
              <el-descriptions-item label="区县">{{ row.district || '-' }}</el-descriptions-item>
              <el-descriptions-item label="更多电话">{{ row.additional_phones || '-' }}</el-descriptions-item>
              <el-descriptions-item label="邮箱">{{ row.email || '-' }}</el-descriptions-item>
              <el-descriptions-item label="统一社会信用代码">{{ row.credit_code || '-' }}</el-descriptions-item>
              <el-descriptions-item label="纳税人识别号">{{ row.tax_id || '-' }}</el-descriptions-item>
              <el-descriptions-item label="工商注册号">{{ row.business_reg_no || '-' }}</el-descriptions-item>
              <el-descriptions-item label="组织机构代码">{{ row.org_code || '-' }}</el-descriptions-item>
              <el-descriptions-item label="参保人数">{{ row.insured_count || '-' }}</el-descriptions-item>
              <el-descriptions-item label="曾用名">{{ row.former_name || '-' }}</el-descriptions-item>
              <el-descriptions-item label="网址">{{ row.website || '-' }}</el-descriptions-item>
              <el-descriptions-item label="注册地址" :span="3">{{ row.address || '-' }}</el-descriptions-item>
              <el-descriptions-item label="经营范围" :span="3">{{ row.business_scope || '-' }}</el-descriptions-item>
            </el-descriptions>
          </div>
        </template>
      </el-table-column>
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
          :width="field.field_width || 120"
          align="center"
        >
          <template #default="{ row }">
            <div class="contact-status-cell" :class="'cs-' + getContactStatus(row).code">
              <span class="cs-dot"></span>
              <span class="cs-label">{{ getContactStatus(row).label }}</span>
              <el-dropdown v-if="getContactStatus(row).code !== 'uncontacted'" trigger="click" @command="(cmd) => handleContactStatusChange(row, cmd)">
                <el-icon class="cs-more"><MoreFilled /></el-icon>
                <template #dropdown>
                  <el-dropdown-menu>
                    <el-dropdown-item command="contacted">✅ 标记已联系</el-dropdown-item>
                    <el-dropdown-item command="paused">⏸️ 暂不联系(30天)</el-dropdown-item>
                    <el-dropdown-item command="blacklisted">🚫 标记不再联系</el-dropdown-item>
                    <el-dropdown-item divided command="reset">🔄 重置状态</el-dropdown-item>
                  </el-dropdown-menu>
                </template>
              </el-dropdown>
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
        <!-- 连锁 - 特殊渲染 -->
        <el-table-column
          v-else-if="field.field_key === 'is_chain'"
          :prop="field.field_key"
          :label="field.field_name"
          :width="field.field_width || 70"
          align="center"
        >
          <template #default="{ row }">
            <el-tag v-if="row.is_chain === 1" type="warning" size="small">是</el-tag>
            <span v-else>-</span>
          </template>
        </el-table-column>
        <!-- 智能建议 - 特殊渲染 -->
        <el-table-column
          v-else-if="field.field_key === '_smartScore' && smartSortMode"
          :prop="field.field_key"
          :label="field.field_name"
          :width="field.field_width || 120"
        >
          <template #default="{ row }">
            <div v-if="row._smartScore !== undefined" class="smart-sort-cell">
              <el-progress
                :percentage="Math.min(row._smartScore, 100)"
                :color="getSmartScoreColor(row._smartScore)"
                :stroke-width="6"
                :show-text="false"
                style="margin-bottom:2px"
              />
              <span class="smart-score-text" :style="{ color: getSmartScoreColor(row._smartScore) }">{{ row._smartScore }}</span>
              <el-tooltip v-if="row._smartReason" :content="row._smartReason" placement="top">
                <el-icon class="smart-reason-icon"><InfoFilled /></el-icon>
              </el-tooltip>
            </div>
          </template>
        </el-table-column>
        <!-- 最后跟进 - 特殊渲染 -->
        <el-table-column
          v-else-if="field.field_key === 'last_follow_time'"
          :prop="field.field_key"
          :label="field.field_name"
          :width="field.field_width || 130"
        >
          <template #default="{ row }">
            <div v-if="row.last_follow_time" class="follow-time-cell">
              <span :class="getFollowAlertClass(row.last_follow_time)">{{ formatFollowTime(row.last_follow_time) }}</span>
              <el-tag v-if="getContactStatus(row).code === 'stale'" size="small" type="warning" round>{{ getDaysSinceLastFollow(row) }}天</el-tag>
            </div>
            <el-tag v-else :type="getContactStatus(row).code === 'uncontacted' ? 'danger' : 'info'" size="small" round>
              {{ getContactStatus(row).code === 'uncontacted' ? '🔘 从未联系' : '待跟进' }}
            </el-tag>
          </template>
        </el-table-column>
        <!-- 来源 - 特殊渲染 -->
        <el-table-column
          v-else-if="field.field_key === 'source'"
          :prop="field.field_key"
          :label="field.field_name"
          :width="field.field_width || 90"
        />
        <!-- 普通字段 - 默认渲染 -->
        <el-table-column
          v-else
          :prop="field.field_key"
          :label="field.field_name"
          :width="field.field_width || 120"
          show-overflow-tooltip
        />
      </template>
      <el-table-column label="操作" width="160" fixed="right">
        <template #default="{ row }">
          <el-button type="primary" link size="small" @click="$router.push('/customer/'+row.id)">详情</el-button>
          <el-button type="info" link size="small" @click="handleEdit(row)">编辑</el-button>
          <el-dropdown trigger="click" @command="(cmd) => handleRowCommand(cmd, row)">
            <el-button type="info" link size="small">更多<el-icon class="el-icon--right"><ArrowDown /></el-icon></el-button>
            <template #dropdown>
              <el-dropdown-menu>
                <el-dropdown-item command="release">释放到公海</el-dropdown-item>
                <el-dropdown-item command="delete">删除</el-dropdown-item>
              </el-dropdown-menu>
            </template>
          </el-dropdown>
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

    <!-- 新建/编辑对话框 -->
    <!-- 客户表单对话框 -->
    <CustomerFormDialog
      :visible="dialogVisible"
      :mode="isEdit ? 'edit' : 'create'"
      :edit-data="editingData"
      @update:visible="dialogVisible = $event"
      @success="handleSuccess"
    />

    <!-- 导入对话框 -->
    <el-dialog v-model="importVisible" title="导入客户" width="500px">
      <el-upload 
        ref="uploadRef"
        drag 
        :http-request="handleCustomUpload"
        :before-upload="beforeImportUpload"
        :show-file-list="false"
        accept=".xlsx,.xls" 
      >
        <el-icon class="el-icon--upload"><upload-filled /></el-icon>
        <div class="el-upload__text">将文件拖到此处，或<em>点击上传</em></div>
        <template #tip><div class="el-upload__tip">支持爱企查导出模板(.xlsx/.xls)</div></template>
      </el-upload>
      <template #footer>
        <el-button @click="importVisible = false">关闭</el-button>
      </template>
    </el-dialog>

    <!-- 合并客户对话框 -->
    <el-dialog v-model="mergeDialogVisible" title="合并客户" width="600px" destroy-on-close>
      <el-alert type="warning" :closable="false" style="margin-bottom: 16px">
        合并后将保留主客户信息，从客户的关联数据（商机、合同等）将转移到主客户下
      </el-alert>
      <el-form label-width="100px">
        <el-form-item label="主客户">
          <el-input :model-value="selectedRows[0]?.company_name" disabled />
        </el-form-item>
        <el-form-item label="从客户">
          <el-input :model-value="selectedRows[1]?.company_name" disabled />
        </el-form-item>
        <el-form-item label="合并说明">
          <el-input v-model="mergeForm.remark" type="textarea" :rows="3" placeholder="请输入合并原因（可选）" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="mergeDialogVisible = false">取消</el-button>
        <el-button type="warning" @click="confirmMerge" :loading="mergeLoading">确认合并</el-button>
      </template>
    </el-dialog>

    <!-- 字段配置对话框 -->
    <el-dialog v-model="fieldConfigVisible" title="客户列表字段显示配置" width="800px" destroy-on-close>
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
import { ref, reactive, onMounted, computed } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { getCustomerList, updateCustomer, deleteCustomer, releaseCustomer, importCustomer } from '@/api/customer'
import { getFieldConfigList, updateFieldConfig, batchUpdateFieldOrder, resetFieldConfig } from '@/api/fieldConfig'
import FengniaoQueryLink from '@/components/common/FengniaoQueryLink.vue'
import CustomerFormDialog from '@/components/customer/CustomerFormDialog.vue'
import request from '@/api/request'
import { useUserStore } from '@/store/user'
import { cleanFormData, cleanSearchParams, fieldTypes } from '@/utils/formCleaner'
import { INDUSTRY_OPTIONS, CUSTOMER_LEVEL_OPTIONS } from '@/constants'
import { exportCustomers } from '@/utils/exportExcel'
import { useSmartReminder } from '@/composables/useSmartReminder'
import { Search, Upload, Download, Plus, Connection, MoreFilled, InfoFilled, UploadFilled, Setting, RefreshLeft, ArrowUp, ArrowDown } from '@element-plus/icons-vue'

const { analyzeCustomer, batchAnalyze } = useSmartReminder()
const userStore = useUserStore()

const loading = ref(false)
const dialogVisible = ref(false)
const importVisible = ref(false)
const isEdit = ref(false)
const uploadRef = ref()
const customerList = ref([])
const selectedRows = ref([])
const editingRow = ref(null)
const editingField = ref('')
const editingData = ref<any>(null)

const mergeDialogVisible = ref(false)
const mergeLoading = ref(false)
const mergeForm = reactive({ remark: '' })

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

const searchForm = reactive({ keyword: '', industry: '', level: '', contactStatus: '' })
const smartSortMode = ref('')
const smartSortScores = ref(new Map())
const pagination = reactive({ page: 1, size: 20, total: 0 })

// R13: 联系状态常量
const CONTACT_STATUS_MAP = {
  contacted: { label: '已联系', color: '#67C23A', bg: '#f0f9eb', code: 'contacted' },
  stale: { label: '待唤醒', color: '#E6A23C', bg: '#fdf6ec', code: 'stale' },
  uncontacted: { label: '未联系', color: '#909399', bg: '#f4f4f5', code: 'uncontacted' },
  blacklisted: { label: '不再联系', color: '#F56C6C', bg: '#fef0f0', code: 'blacklisted' }
}

// R13: 本地覆盖的状态存储（用于手动标记的黑名单/暂不联系等）
const manualContactStatus = ref(new Map())

// R13: 计算客户的联系状态
function getContactStatus(row) {
  const manual = manualContactStatus.value.get(row.id)
  if (manual === 'blacklisted') return CONTACT_STATUS_MAP.blacklisted
  if (manual === 'paused') return { ...CONTACT_STATUS_MAP.stale, label: '冷却中' }

  if (!row.last_follow_time && !row.last_contact_time) {
    return CONTACT_STATUS_MAP.uncontacted
  }

  const lastTime = new Date(row.last_follow_time || row.last_contact_time)
  const now = new Date()
  const daysDiff = Math.floor((now - lastTime) / (1000 * 60 * 60 * 24))

  if (daysDiff <= 7) return CONTACT_STATUS_MAP.contacted
  if (daysDiff <= 30) return { ...CONTACT_STATUS_MAP.stale, label: daysDiff + '天前' }
  return { ...CONTACT_STATUS_MAP.stale, label: '长期失联' }
}

// R13: 快捷更改联系状态
async function handleContactStatusChange(row, cmd) {
  if (cmd === 'reset') {
    manualContactStatus.value.delete(row.id)
    ElMessage.info('已重置 ' + row.company_name + ' 的联系状态')
    return
  }

  if (cmd === 'blacklisted') {
    try {
      await ElMessageBox.confirm(
        '确定将「' + row.company_name + '」标记为"不再联系"吗？\n\n标记后该客户将在列表中以红色高亮显示，不会被智能推荐。',
        '确认不再联系',
        { type: 'warning', confirmButtonText: '确认标记', cancelButtonText: '取消' }
      )
      manualContactStatus.value.set(row.id, 'blacklisted')

      try {
        await request.put('/customer/' + row.id, { remark: '[系统] ' + new Date().toLocaleDateString() + ' 标记为不再联系\n' + (row.remark || '') })
      } catch (e) { /* 非阻塞 */ }

      ElMessage.warning('已将「' + row.company_name + '」标记为不再联系')
    } catch (e) { /* cancel */ }
  } else if (cmd === 'paused') {
    manualContactStatus.value.set(row.id, 'paused')
    ElMessage.info('已将「' + row.company_name + '」设为暂不联系（冷却期）')
  } else if (cmd === 'contacted') {
    manualContactStatus.value.delete(row.id)
    ElMessage.success('已更新「' + row.company_name + '」为已联系状态')
  }
}

// R13: 统计各状态数量
const contactStats = computed(() => {
  const stats = { contacted: 0, stale: 0, uncontacted: 0, blacklisted: 0 }
  customerList.value.forEach(row => {
    const s = getContactStatus(row).code
    if (s in stats) stats[s]++
  })
  return stats
})

function getDaysSinceLastFollow(row) {
  if (!row.last_follow_time) return 999
  return Math.floor((Date.now() - new Date(row.last_follow_time).getTime()) / 86400000)
}

const getLevelType = (level) => {
  const map = { A: 'danger', B: 'warning', C: 'success', D: 'info' }
  return map[level] || 'info'
}

const startEdit = (row, field) => {
  editingRow.value = row.id
  editingField.value = field
}

const saveInlineEdit = async (row, field) => {
  editingRow.value = null
  editingField.value = ''
  try {
    const updateData = { id: row.id, [field]: row[field] }
    await updateCustomer(row.id, updateData)
    ElMessage.success('保存成功')
  } catch (e) {
    ElMessage.error('保存失败')
    loadData()
  }
}

const getRiskbirdUrl = (row) => {
  const name = row.company_name || ''
  if (!name) return ''
  const timestamp = Date.now()
  return 'https://www.riskbird.com/search/company?keyword=' + encodeURIComponent(name) + '&timestamp=' + timestamp
}

const loadData = async () => {
  loading.value = true
  try {
    const params = cleanSearchParams({ ...searchForm, page: pagination.page, size: pagination.size })
    const res = await getCustomerList(params)
    customerList.value = res.data?.items || []
    pagination.total = res.data?.total || 0
  } catch (e) {
    ElMessage.error('加载客户列表失败')
  }
  finally { loading.value = false }
}

const handleSearch = () => { pagination.page = 1; loadData() }

async function handleSmartSort() {
  if (!smartSortMode.value) {
    loadData()
    return
  }

  loading.value = true
  try {
    const params = cleanSearchParams({ ...searchForm, page: 1, size: pagination.size })
    const res = await getCustomerList(params)
    let items = res.data?.items || []

    const scored = items.map(customer => {
      const ctx = {
        customer_id: customer.id,
        customer_name: customer.company_name,
        level: customer.level,
        last_follow_time: customer.last_follow_time || customer.last_contact_time || customer.updated_at,
        opportunity_stage: '',
        expected_close_date: '',
        amount: 0,
        created_at: customer.created_at,
        days_since_last_follow: 0,
        has_pending_tasks: false,
        is_important: customer.level === 'A'
      }
      const result = analyzeCustomer(ctx)
      return { ...customer, _smartScore: result.urgency_score, _smartReason: result.suggested_action }
    })

    if (smartSortMode.value === 'urgency_desc') {
      scored.sort((a, b) => b._smartScore - a._smartScore)
    } else if (smartSortMode.value === 'suggested_asc') {
      scored.sort((a, b) => a._smartScore - b._smartScore)
    } else if (smartSortMode.value === 'level_a_first') {
      const levelOrder = { A: 0, B: 1, C: 2, D: 3 }
      scored.sort((a, b) => (levelOrder[a.level] ?? 99) - (levelOrder[b.level] ?? 99))
    } else if (smartSortMode.value === 'stale_first') {
      scored.sort((a, b) => {
        const timeA = a.last_follow_time ? new Date(a.last_follow_time).getTime() : 0
        const timeB = b.last_follow_time ? new Date(b.last_follow_time).getTime() : 0
        return timeA - timeB
      })
    }

    customerList.value = scored
    pagination.total = res.data?.total || 0
  } catch (e) {
    ElMessage.error('智能排序失败')
  } finally {
    loading.value = false
  }
}

const showCreateDialog = () => {
  isEdit.value = false
  smartSortMode.value = ''
  editingData.value = null
  dialogVisible.value = true
}

const handleEdit = (row) => {
  isEdit.value = true
  editingData.value = row
  dialogVisible.value = true
}

const handleSuccess = () => {
  loadData()
}

const handleDelete = async (row) => {
  try {
    await ElMessageBox.confirm('确定删除客户"' + row.company_name + '"吗？', '提示', { type: 'warning' })
    await deleteCustomer(row.id)
    ElMessage.success('删除成功')
    loadData()
  } catch (e) {
    if (e !== 'cancel') ElMessage.error('删除失败')
  }
}

const handleRelease = async (row) => {
  try {
    await ElMessageBox.confirm('确定释放客户"' + row.company_name + '"到公海吗？', '提示', { type: 'warning' })
    await releaseCustomer(row.id)
    ElMessage.success('已释放到公海')
    loadData()
  } catch (e) {
    if (e !== 'cancel') ElMessage.error('释放失败')
  }
}

const handleRowCommand = (cmd, row) => {
  if (cmd === 'release') handleRelease(row)
  else if (cmd === 'delete') handleDelete(row)
}

const handleSelectionChange = (rows) => {
  selectedRows.value = rows
}

const showMergeDialog = () => {
  if (selectedRows.value.length !== 2) {
    ElMessage.warning('请选择2个客户进行合并')
    return
  }
  mergeForm.remark = ''
  mergeDialogVisible.value = true
}

const confirmMerge = async () => {
  const [primary, secondary] = selectedRows.value
  try {
    await ElMessageBox.confirm(
      '确定将"' + secondary.company_name + '"合并到"' + primary.company_name + '"吗？\n\n合并后从客户将被删除，其关联数据将转移到主客户。',
      '确认合并',
      { type: 'warning', confirmButtonText: '确认合并', cancelButtonText: '取消' }
    )
    mergeLoading.value = true
    await request.post('/customer/merge', {
      primary_id: primary.id,
      secondary_id: secondary.id,
      remark: mergeForm.remark
    })
    ElMessage.success('客户合并成功')
    mergeDialogVisible.value = false
    selectedRows.value = []
    loadData()
  } catch (e) {
    if (e !== 'cancel') ElMessage.error('合并失败: ' + (e.response?.data?.detail || e.message || '未知错误'))
  } finally {
    mergeLoading.value = false
  }
}

const formatFollowTime = (time) => {
  if (!time) return '-'
  const date = new Date(time)
  const now = new Date()
  const diff = now - date
  const days = Math.floor(diff / (1000 * 60 * 60 * 24))
  if (days === 0) return '今天'
  if (days === 1) return '昨天'
  if (days < 7) return days + '天前'
  if (days < 30) return Math.floor(days / 7) + '周前'
  return Math.floor(days / 30) + '月前'
}

const getFollowAlertClass = (time) => {
  if (!time) return 'follow-alert-danger'
  const date = new Date(time)
  const now = new Date()
  const days = Math.floor((now - date) / (1000 * 60 * 60 * 24))
  if (days > 14) return 'follow-alert-danger'
  if (days > 7) return 'follow-alert-warning'
  return 'follow-alert-normal'
}

const showImportDialog = () => { importVisible.value = true }

const handleExport = () => {
  if (customerList.value.length === 0) {
    ElMessage.warning('没有数据可导出')
    return
  }
  exportCustomers(customerList.value)
  ElMessage.success('导出成功')
}

const beforeImportUpload = (file) => {
  const isExcel = file.type === 'application/vnd.ms-excel' || 
                  file.type === 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
  if (!isExcel) {
    ElMessage.error('只能上传Excel文件!')
    return false
  }
  const token = localStorage.getItem('token')
  if (!token) {
    ElMessage.error('请先登录')
    return false
  }
  return true
}

const handleCustomUpload = async ({ file }) => {
  const formData = new FormData()
  formData.append('file', file)

  try {
    const res = await request.post('/excel/import/customers', formData, {
      headers: { 'Content-Type': 'multipart/form-data' }
    })

    importVisible.value = false
    if (res.code === 200) {
      ElMessage.success('导入成功' + res.data.success_count + '条，失败' + res.data.fail_count + '条')
      if (res.data.errors && res.data.errors.length > 0) {
        let errorMsg = res.data.errors.map(e => '第' + e.row + '行: ' + e.error).join('\n')
        ElMessageBox.alert(errorMsg, '导入失败详情', { type: 'warning' })
      }
    } else {
      ElMessage.error(res.message || '导入失败')
    }
    loadData()
  } catch (error) {
    /* 上传错误 */
    ElMessage.error('导入失败，请重试')
  }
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
const MODULE_TYPE = 'customer'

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
      link.download = 'customer_field_config_' + new Date().toISOString().slice(0, 10) + '.json'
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
  fetchFieldConfigList()
})
</script>

<style scoped>
.customer-list { padding: 8px; }
.expand-content { padding: 10px; }
.search-bar { margin-bottom: 12px; display: flex; gap: 8px; flex-wrap: wrap; align-items: center; }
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
.follow-alert-danger { color: #f56c6c; font-weight: 600; }
.follow-alert-warning { color: #e6a23c; font-weight: 500; }
.follow-alert-normal { color: #67c23a; }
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
.smart-sort-cell { display: flex; align-items: center; gap: 4px; }
.smart-score-text { font-size: 12px; font-weight: 700; min-width: 24px; text-align: right; }
.smart-reason-icon { cursor: help; color: #909399; font-size: 14px; }

/* R13: 联系状态样式 */
.contact-status-cell {
  display: inline-flex;
  align-items: center;
  gap: 5px;
  padding: 4px 10px;
  border-radius: 12px;
  font-size: 12px;
  font-weight: 600;
  transition: all 0.2s;
}
.cs-contacted { background: #f0f9eb; color: #67C23A; }
.cs-stale { background: #fdf6ec; color: #E6A23C; }
.cs-uncontacted { background: #f4f4f5; color: #909399; }
.cs-blacklisted { background: #fef0f0; color: #F56C6C; animation: pulse-red 2s infinite; }

@keyframes pulse-red {
  0%, 100% { opacity: 1; }
  50% { opacity: 0.6; }
}

.cs-dot {
  width: 8px; height: 8px; border-radius: 50%;
  background: currentColor;
  flex-shrink: 0;
}
.cs-label { white-space: nowrap; }
.cs-more { cursor: pointer; font-size: 12px; opacity: 0.5; transition: opacity 0.2s; }
.cs-more:hover { opacity: 1; }

.follow-time-cell { display: flex; align-items: center; gap: 4px; flex-wrap: wrap; }

/* 联系状态统计条 */
.contact-stats-bar {
  display: flex;
  align-items: center;
  gap: 6px;
  padding: 6px 10px;
  margin-top: 8px;
  background: #fafbfc;
  border-radius: 6px;
  font-size: 12px;
}
.stat-chip {
  padding: 2px 8px;
  border-radius: 10px;
  cursor: pointer;
  font-weight: 600;
  transition: transform 0.15s;
  font-size: 11px;
}
.stat-chip:hover { transform: scale(1.08); }
.cs-contacted { background: #e8ffe0; color: #52c41a; }
.cs-stale { background: #fff7e6; color: #faad14; }
.cs-uncontacted { background: #f5f5f5; color: #8c8c8c; }
.cs-blacklisted { background: #fff1f0; color: #ff4d4f; }
.stat-divider { color: #d9d9d9; margin: 0 4px; }
.stat-total { color: #595959; font-weight: normal; margin-left: auto; }

/* 字段配置对话框样式 */
.field-config-header {
  display: flex;
  gap: 10px;
  margin-bottom: 10px;
}
.slider-value {
  margin-left: 10px;
  color: #606266;
}

/* 列宽输入框样式 */
.width-input {
  width: 110px !important;
}
.width-input :deep(.el-input__inner) {
  width: 100% !important;
  padding: 0 8px;
  text-align: center;
}

/* ==================== 移动端适配 ==================== */
@media (max-width: 768px) {
  .customer-list { padding: 8px; }
  .search-bar { flex-direction: column; }
  .search-bar .el-input,
  .search-bar .el-select,
  .search-bar .el-button { width: 100% !important; margin-bottom: 8px; }
  .editable-cell { padding: 8px 4px; font-size: 14px; }
}
</style>
