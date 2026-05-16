<template>
  <div class="opportunity-list">
    <div class="stats-bar">
      <el-row :gutter="16">
        <el-col :span="4">
          <el-card shadow="hover" class="stat-card">
            <el-statistic title="商机总数" :value="stats.total" />
          </el-card>
        </el-col>
        <el-col :span="4">
          <el-card shadow="hover" class="stat-card">
            <el-statistic title="进行中" :value="stats.in_progress" />
          </el-card>
        </el-col>
        <el-col :span="4">
          <el-card shadow="hover" class="stat-card">
            <el-statistic title="已成交" :value="stats.won" />
          </el-card>
        </el-col>
        <el-col :span="4">
          <el-card shadow="hover" class="stat-card">
            <el-statistic title="成交金额" :value="stats.won_amount" :precision="2" prefix="¥" />
          </el-card>
        </el-col>
        <el-col :span="4">
          <el-card shadow="hover" class="stat-card stat-highlight">
            <el-statistic title="平均商机金额" :value="stats.avg_amount" :precision="2" prefix="¥" />
          </el-card>
        </el-col>
        <el-col :span="4">
          <el-card shadow="hover" class="stat-card stat-highlight-blue">
            <el-statistic title="本月新增" :value="stats.month_new" />
            <template #suffix><span style="font-size: 13px; color: #909399;">条</span></template>
          </el-card>
        </el-col>
      </el-row>
    </div>

    <div class="search-bar">
      <el-input v-model="searchForm.keyword" placeholder="搜索商机名称/产品信息" style="width: 300px" clearable @keyup.enter="handleSearch">
        <template #prefix><el-icon><Search /></el-icon></template>
      </el-input>
      <el-select v-model="searchForm.stage" placeholder="阶段" clearable style="width: 150px">
        <el-option label="初步接触" value="初步接触" />
        <el-option label="需求确认" value="需求确认" />
        <el-option label="方案报价" value="方案报价" />
        <el-option label="谈判审核" value="谈判审核" />
        <el-option label="赢单" value="赢单" />
        <el-option label="输单" value="输单" />
      </el-select>
      <el-select v-model="searchForm.status" placeholder="状态" clearable style="width: 120px">
        <el-option label="进行中" :value="0" />
        <el-option label="已成交" :value="1" />
        <el-option label="已关闭" :value="2" />
      </el-select>
      <el-button type="primary" @click="handleSearch"><el-icon><Search /></el-icon>搜索</el-button>
      <el-button type="success" @click="showCreateDialog"><el-icon><Plus /></el-icon>新建商机</el-button>
      <el-dropdown trigger="click" @command="handleBatchCommand">
        <el-button type="warning">
          批量操作<el-icon class="el-icon--right"><ArrowDown /></el-icon>
        </el-button>
        <template #dropdown>
          <el-dropdown-menu>
            <el-dropdown-item command="assign">批量分配</el-dropdown-item>
            <el-dropdown-item command="transfer">批量转移</el-dropdown-item>
            <el-dropdown-item command="export">批量导出</el-dropdown-item>
          </el-dropdown-menu>
        </template>
      </el-dropdown>
      <el-button type="info" @click="showFieldConfigDialog"><el-icon><Setting /></el-icon>字段配置</el-button>
    </div>

    <el-table
      :data="opportunityList"
      v-loading="loading"
      border
      stripe
      style="width: 100%"
      @selection-change="handleSelectionChange"
      :row-class-name="tableRowClassName"
      :cell-class-name="tableCellClassName"
    >
      <el-table-column type="selection" width="50" :selectable="checkSelectable" />
      <!-- 动态渲染所有字段列 -->
      <template v-for="field in visibleFieldConfigs" :key="field.field_key">
        <!-- 商机名称 - 特殊渲染 -->
        <el-table-column
          v-if="field.field_key === 'name'"
          :prop="field.field_key"
          :label="field.field_name"
          :width="field.field_width || 180"
          min-width="180"
          show-overflow-tooltip
        >
          <template #default="{ row }">
            <span :class="{ 'high-amount-text': Number(row.amount) > 100000 }">{{ row.name }}</span>
          </template>
        </el-table-column>
        <!-- 客户 - 特殊渲染 -->
        <el-table-column
          v-else-if="field.field_key === 'customer_id'"
          :prop="field.field_key"
          :label="field.field_name"
          :width="field.field_width || 150"
          min-width="150"
        >
          <template #default="{ row }">{{ getCustomerName(row.customer_id) }}</template>
        </el-table-column>
        <!-- 预计金额 - 特殊渲染 -->
        <el-table-column
          v-else-if="field.field_key === 'amount'"
          :prop="field.field_key"
          :label="field.field_name"
          :width="field.field_width || 120"
        >
          <template #default="{ row }">
            <span :class="{ 'high-amount-text': Number(row.amount) > 100000 }">{{ row.amount ? '¥' + Number(row.amount).toFixed(2) : '-' }}</span>
          </template>
        </el-table-column>
        <!-- 阶段 - 特殊渲染 -->
        <el-table-column
          v-else-if="field.field_key === 'stage'"
          :prop="field.field_key"
          :label="field.field_name"
          :width="field.field_width || 120"
        >
          <template #default="{ row }">
            <el-tag :type="getStageType(row.stage)">{{ row.stage || '-' }}</el-tag>
          </template>
        </el-table-column>
        <!-- 成功率 - 特殊渲染 -->
        <el-table-column
          v-else-if="field.field_key === 'probability'"
          :prop="field.field_key"
          :label="field.field_name"
          :width="field.field_width || 100"
        >
          <template #default="{ row }">{{ row.probability ? row.probability + '%' : '-' }}</template>
        </el-table-column>
        <!-- 预计成交日期 - 特殊渲染 -->
        <el-table-column
          v-else-if="field.field_key === 'expected_close_date'"
          :prop="field.field_key"
          :label="field.field_name"
          :width="field.field_width || 150"
        >
          <template #default="{ row }">
            <template v-if="row.expected_close_date">
              <el-tag v-if="isDateExpired(row.expected_close_date)" type="danger" effect="dark" size="small">
                {{ row.expected_close_date }} (已过期)
              </el-tag>
              <el-tag v-else-if="isDateSoon(row.expected_close_date)" type="warning" effect="dark" size="small">
                {{ row.expected_close_date }} (即将到期)
              </el-tag>
              <span v-else>{{ row.expected_close_date }}</span>
            </template>
            <span v-else>-</span>
          </template>
        </el-table-column>
        <!-- 状态 - 特殊渲染 -->
        <el-table-column
          v-else-if="field.field_key === 'status'"
          :prop="field.field_key"
          :label="field.field_name"
          :width="field.field_width || 100"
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
        >
          <template #default="{ row }">{{ getOwnerName(row.owner_id) }}</template>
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
      <el-table-column label="操作" width="200" fixed="right">
        <template #default="{ row }">
          <el-button type="primary" link @click="showDetailDrawer(row)">详情</el-button>
          <el-button type="primary" link @click="handleEdit(row)">编辑</el-button>
          <el-button type="success" link @click="handleUpdateStatus(row, 1)" v-if="row.status === 0">成交</el-button>
          <el-button type="info" link @click="showCloseDialog(row)" v-if="row.status === 0">关闭</el-button>
          <el-button type="danger" link @click="handleDelete(row)" v-if="row.status === 0">删除</el-button>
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

    <!-- 新建/编辑对话框 - 使用统一商机表单组件 -->
    <OpportunityFormDialog
      :visible="dialogVisible"
      :mode="isEdit ? 'edit' : 'create'"
      :edit-data="editRow"
      @update:visible="dialogVisible = $event"
      @success="onOpportunityFormSuccess"
    />

    <!-- 商机详情侧边抽屉 -->
    <el-drawer
      v-model="detailDrawerVisible"
      title="商机详情"
      size="680px"
      direction="rtl"
      :before-close="handleDrawerClose"
    >
      <div v-loading="detailLoading" class="drawer-content">
        <template v-if="detailData">
          <!-- 基本信息 -->
          <div class="drawer-section">
            <h4 class="section-title"><el-icon><Document /></el-icon> 基本信息</h4>
            <el-descriptions :column="2" border size="small">
              <el-descriptions-item label="商机名称" :span="2">
                <span class="detail-name">{{ detailData.name }}</span>
              </el-descriptions-item>
              <el-descriptions-item label="所属客户">{{ getCustomerName(detailData.customer_id) }}</el-descriptions-item>
              <el-descriptions-item label="负责人">{{ getOwnerName(detailData.owner_id) }}</el-descriptions-item>
              <el-descriptions-item label="预计金额">
                <span class="amount-highlight">¥{{ Number(detailData.amount || 0).toFixed(2) }}</span>
              </el-descriptions-item>
              <el-descriptions-item label="当前阶段">
                <el-tag :type="getStageType(detailData.stage)">{{ detailData.stage || '-' }}</el-tag>
              </el-descriptions-item>
              <el-descriptions-item label="成交概率">
                <el-progress :percentage="Number(detailData.probability || 0)" :stroke-width="8" style="width: 120px" />
              </el-descriptions-item>
              <el-descriptions-item label="预计成交日期">
                <el-tag v-if="detailData.expected_close_date && isDateExpired(detailData.expected_close_date)" type="danger" effect="dark" size="small">
                  {{ detailData.expected_close_date }} (已过期)
                </el-tag>
                <el-tag v-else-if="detailData.expected_close_date && isDateSoon(detailData.expected_close_date)" type="warning" effect="dark" size="small">
                  {{ detailData.expected_close_date }} (即将到期)
                </el-tag>
                <span v-else>{{ detailData.expected_close_date || '-' }}</span>
              </el-descriptions-item>
              <el-descriptions-item label="状态">
                <el-tag :type="getStatusType(detailData.status)">{{ getStatusText(detailData.status) }}</el-tag>
              </el-descriptions-item>
              <el-descriptions-item label="创建时间">{{ detailData.create_time }}</el-descriptions-item>
              <el-descriptions-item label="更新时间">{{ detailData.update_time }}</el-descriptions-item>
              <el-descriptions-item label="产品信息" :span="2">
                <template v-if="detailData.product_ids && detailData.product_ids.length > 0">
                  <el-tag v-for="pid in detailData.product_ids" :key="pid" size="small" style="margin-right: 5px; margin-bottom: 3px;">
                    {{ getProductName(pid) }}
                  </el-tag>
                </template>
                <span v-else>-</span>
              </el-descriptions-item>
              <el-descriptions-item label="备注" :span="2">{{ detailData.remark || '-' }}</el-descriptions-item>
            </el-descriptions>
          </div>

          <!-- 快捷操作区 -->
          <div class="drawer-section drawer-actions">
            <h4 class="section-title"><el-icon><SetUp /></el-icon> 快捷操作</h4>
            <el-space wrap>
              <el-button type="primary" @click="handleAdvanceFromDrawer" v-if="detailData.status === 0 && detailData.stage !== '赢单'">
                <el-icon><Right /></el-icon>推进阶段
              </el-button>
              <el-button type="warning" @click="handleToQuotationFromDrawer" v-if="detailData.status === 0">
                <el-icon><DocumentCopy /></el-icon>转报价单
              </el-button>
              <el-button type="success" @click="handleToContractFromDrawer" v-if="detailData.status === 0">
                <el-icon><FolderAdd /></el-icon>转合同
              </el-button>
              <el-button type="info" @click="showFollowUpDialog(detailData)">
                <el-icon><ChatDotRound /></el-icon>快速跟进
              </el-button>
              <el-button type="danger" plain @click="closeFromDrawer" v-if="detailData.status === 0">
                <el-icon><CircleClose /></el-icon>关闭商机
              </el-button>
            </el-space>
          </div>

          <!-- 竞争信息 -->
          <div class="drawer-section">
            <h4 class="section-title"><el-icon><TrophyBase /></el-icon> 竞争信息</h4>
            <el-descriptions :column="1" border size="small" v-if="detailData.competitor || detailData.our_advantage || detailData.competition_strategy">
              <el-descriptions-item label="竞争对手">
                <el-tag v-for="(comp, idx) in parseCompetitors(detailData.competitor)" :key="idx" size="small" style="margin-right: 5px; margin-bottom: 3px;">
                  {{ comp }}
                </el-tag>
                <span v-if="!detailData.competitor">-</span>
              </el-descriptions-item>
              <el-descriptions-item label="我们的优势">{{ detailData.our_advantage || '-' }}</el-descriptions-item>
              <el-descriptions-item label="竞争策略">{{ detailData.competition_strategy || '-' }}</el-descriptions-item>
            </el-descriptions>
            <el-empty v-else description="暂无竞争信息" :image-size="60" />
          </div>

          <!-- 阶段推进历史 -->
          <div class="drawer-section">
            <h4 class="section-title"><el-icon><Clock /></el-icon> 阶段推进历史</h4>
            <el-timeline v-if="stageHistoryList.length > 0">
              <el-timeline-item
                v-for="(item, index) in stageHistoryList"
                :key="index"
                :timestamp="item.create_time"
                placement="top"
                :type="index === 0 ? 'primary' : 'info'"
                :hollow="index > 0"
              >
                <div class="timeline-content">
                  <el-tag :type="getStageType(item.to_stage)" size="small">{{ item.to_stage }}</el-tag>
                  <span class="timeline-from" v-if="item.from_stage">
                    从 <el-tag size="small" type="info">{{ item.from_stage }}</el-tag> 推进
                  </span>
                  <p v-if="item.remark" class="timeline-remark">{{ item.remark }}</p>
                  <p class="timeline-operator">操作人：{{ item.operator_name || '-' }}</p>
                </div>
              </el-timeline-item>
            </el-timeline>
            <el-empty v-else description="暂无推进记录" :image-size="60" />
          </div>

          <!-- 关联报价单 -->
          <div class="drawer-section">
            <h4 class="section-title"><el-icon><Tickets /></el-icon> 关联报价单（{{ relatedQuotations.length }}）</h4>
            <el-table :data="relatedQuotations" border stripe size="small" v-if="relatedQuotations.length > 0" max-height="200">
              <el-table-column prop="quotation_no" label="报价单号" width="140" show-overflow-tooltip />
              <el-table-column prop="total_amount" label="金额" width="110">
                <template #default="{ row }">¥{{ Number(row.total_amount || 0).toFixed(2) }}</template>
              </el-table-column>
              <el-table-column prop="status" label="状态" width="90">
                <template #default="{ row }">
                  <el-tag :type="getQuotationStatusType(row.status)" size="small">{{ getQuotationStatusText(row.status) }}</el-tag>
                </template>
              </el-table-column>
              <el-table-column prop="create_time" label="创建时间" min-width="150" show-overflow-tooltip />
            </el-table>
            <el-empty v-else description="暂无关联报价单" :image-size="60" />
          </div>

          <!-- 关联合同 -->
          <div class="drawer-section">
            <h4 class="section-title"><el-icon><Memo /></el-icon> 关联合同（{{ relatedContracts.length }}）</h4>
            <el-table :data="relatedContracts" border stripe size="small" v-if="relatedContracts.length > 0" max-height="200">
              <el-table-column prop="contract_name" label="合同名称" min-width="160" show-overflow-tooltip />
              <el-table-column prop="contract_type" label="类型" width="90" />
              <el-table-column prop="status" label="状态" width="90">
                <template #default="{ row }">
                  <el-tag :type="getContractStatusType(row.status)" size="small">{{ getContractStatusText(row.status) }}</el-tag>
                </template>
              </el-table-column>
              <el-table-column prop="sign_date" label="签约日期" width="120" />
            </el-table>
            <el-empty v-else description="暂无关联合同" :image-size="60" />
          </div>

          <!-- 跟进记录 -->
          <div class="drawer-section">
            <h4 class="section-title"><el-icon><ChatDotRound /></el-icon> 跟进记录（{{ followUpRecords.length }}）</h4>
            <el-timeline v-if="followUpRecords.length > 0">
              <el-timeline-item
                v-for="(record, index) in followUpRecords"
                :key="index"
                :timestamp="record.follow_up_time"
                placement="top"
                :type="index === 0 ? 'success' : 'info'"
                :hollow="index > 0"
              >
                <div class="timeline-content">
                  <el-tag size="small" :type="record.follow_up_type === '电话' ? '' : record.follow_up_type === '上门' ? 'success' : record.follow_up_type === '邮件' ? 'warning' : 'info'">
                    {{ record.follow_up_type }}
                  </el-tag>
                  <p>{{ record.content }}</p>
                  <p v-if="record.next_follow_up_time" class="timeline-remark">下次跟进：{{ record.next_follow_up_time }}</p>
                  <p class="timeline-operator">跟进人：{{ record.follower_name || '-' }}</p>
                </div>
              </el-timeline-item>
            </el-timeline>
            <el-empty v-else description="暂无跟进记录" :image-size="60" />
          </div>
        </template>
      </div>
    </el-drawer>

    <!-- 报价单生成对话框 - 使用完整报价表单 -->
    <QuotationFormDialog
      :visible="quotationDialogVisible"
      mode="create"
      :prefill-opportunity="currentOpportunity"
      @update:visible="quotationDialogVisible = $event"
      @success="onQuotationSuccess"
    />

    <!-- 合同生成对话框 - 使用完整合同表单 -->
    <ContractFormDialog
      :visible="contractDialogVisible"
      mode="create"
      :prefill-opportunity="currentOpportunity"
      @update:visible="contractDialogVisible = $event"
      @success="onContractSuccess"
    />

    <!-- 批量分配对话框 -->
    <el-dialog v-model="batchAssignDialogVisible" title="批量分配商机" width="500px" destroy-on-close>
      <el-form :model="batchAssignForm" label-width="100px">
        <el-form-item label="分配给">
          <el-select v-model="batchAssignForm.owner_id" filterable placeholder="选择负责人" style="width: 100%">
            <el-option v-for="u in userOptions" :key="u.id" :label="u.real_name || u.username" :value="u.id" />
          </el-select>
        </el-form-item>
      </el-form>
      <div style="color: #909399; font-size: 12px; margin-top: 10px">
        已选择 {{ selectedRows.length }} 条商机
      </div>
      <template #footer>
        <el-button @click="batchAssignDialogVisible = false">取消</el-button>
        <el-button type="primary" @click="confirmBatchAssign" :loading="batchLoading">确认分配</el-button>
      </template>
    </el-dialog>

    <!-- 批量转移对话框 -->
    <el-dialog v-model="batchTransferDialogVisible" title="批量转移商机" width="500px" destroy-on-close>
      <el-form :model="batchTransferForm" label-width="100px">
        <el-form-item label="转移给">
          <el-select v-model="batchTransferForm.owner_id" filterable placeholder="选择接收人" style="width: 100%">
            <el-option v-for="u in userOptions" :key="u.id" :label="u.real_name || u.username" :value="u.id" />
          </el-select>
        </el-form-item>
        <el-form-item>
          <el-checkbox v-model="batchTransferForm.include_history">同时转移跟进历史</el-checkbox>
        </el-form-item>
      </el-form>
      <div style="color: #909399; font-size: 12px; margin-top: 10px">
        已选择 {{ selectedRows.length }} 条商机
      </div>
      <template #footer>
        <el-button @click="batchTransferDialogVisible = false">取消</el-button>
        <el-button type="warning" @click="confirmBatchTransfer" :loading="batchLoading">确认转移</el-button>
      </template>
    </el-dialog>

    <!-- 关闭商机对话框 -->
    <el-dialog v-model="closeDialogVisible" title="关闭商机" width="450px" destroy-on-close>
      <el-alert type="warning" :closable="false" style="margin-bottom: 16px">
        关闭后该商机将无法再进行推进或转报价/合同操作
      </el-alert>
      <el-form label-width="100px">
        <el-form-item label="关闭原因">
          <el-radio-group v-model="closeForm.close_reason">
            <el-radio value="输单">输单（竞争失败）</el-radio>
            <el-radio value="客户放弃">客户放弃</el-radio>
            <el-radio value="预算取消">预算取消</el-radio>
            <el-radio value="其他">其他</el-radio>
          </el-radio-group>
        </el-form-item>
        <el-form-item label="关闭说明">
          <el-input v-model="closeForm.close_note" type="textarea" :rows="3" placeholder="请输入关闭原因说明（可选）" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="closeDialogVisible = false">取消</el-button>
        <el-button type="info" @click="confirmClose" :loading="closeLoading">确认关闭</el-button>
      </template>
    </el-dialog>

    <!-- 快速跟进对话框 - 使用统一 FollowUpFormDialog 组件 -->
    <FollowUpFormDialog
      :visible="followUpDialogVisible"
      mode="create"
      :quick-mode="true"
      :prefill-customer-id="followUpTarget?.customer_id"
      :prefill-opportunity-id="followUpTarget?.id"
      :customer-options="customerOptions"
      :contract-options="[]"
      @update:visible="followUpDialogVisible = $event"
      @success="handleFollowUpSuccess"
    />

    <!-- 字段配置对话框 -->
    <el-dialog v-model="fieldConfigVisible" title="商机列表字段显示配置" width="800px" destroy-on-close>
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
import { Search, Plus, ArrowDown, Document, TrophyBase, Clock, Tickets, Memo, ChatDotRound, SetUp, Right, DocumentCopy, FolderAdd, CircleClose, Setting, Download, RefreshLeft } from '@element-plus/icons-vue'
import { getCustomerList } from '@/api/customer'
import request from '@/api/request'
import { getOpportunityList, getOpportunityStats, updateOpportunity, deleteOpportunity } from '@/api/opportunity'
import { getFieldConfigList, updateFieldConfig, batchUpdateFieldOrder, resetFieldConfig } from '@/api/fieldConfig'
import { getProductList } from '@/api/product'
import { cleanFormData, cleanSearchParams, fieldTypes } from '@/utils/formCleaner'
import { OPPORTUNITY_STAGE_MAP, LEAD_STATUS_MAP } from '@/constants'
import OpportunityFormDialog from '@/components/opportunity/OpportunityFormDialog.vue'
import QuotationFormDialog from '@/components/quotation/QuotationFormDialog.vue'
import ContractFormDialog from '@/components/contract/ContractFormDialog.vue'
import FollowUpFormDialog from '@/components/followup/FollowUpFormDialog.vue'

const loading = ref(false)
const customerOptions = ref([])
const competitorOptions = ref([])
const productOptions = ref([])
const getCustomerName = (id) => {
  const c = customerOptions.value.find(x => x.id === id)
  return c ? c.company_name : (id || '-')
}
const getProductName = (id) => {
  const p = productOptions.value.find(x => x.id === id)
  return p ? p.name : ''
}
const loadCustomers = async () => {
  try {
    const res = await getCustomerList({params: {page:1, size:500, status:1}})
    customerOptions.value = res.data?.items || []
  } catch(e) { /* 客户列表加载失败 */ }
}
const loadProducts = async () => {
  try {
    const res = await getProductList({ page: 1, size: 500, status: 1 })
    productOptions.value = res.data?.items || []
  } catch(e) { /* 产品列表加载失败 */ }
}
const loadCompetitors = async () => {
  try {
    const res = await request.get('/competitor/list', { params: { page: 1, size: 500 } })
    competitorOptions.value = res.data?.items || []
  } catch(e) { /* 竞争对手列表加载失败 */ }
}
const dialogVisible = ref(false)
const isEdit = ref(false)
const editRow = ref(null)
const opportunityList = ref([])
const stats = reactive({ total: 0, in_progress: 0, won: 0, lost: 0, total_amount: 0, won_amount: 0, avg_amount: 0, month_new: 0 })

function onOpportunityFormSuccess() {
  loadData()
  loadStats()
}

const searchForm = reactive({ keyword: '', stage: '', status: '' })
const pagination = reactive({ page: 1, size: 20, total: 0 })

const getStageType = (stage) => {
  if (!stage) return 'info'
  if (stage === '初步接触') return ''
  return OPPORTUNITY_STAGE_MAP[stage]?.type || 'info'
}

const getStatusType = (status) => {
  const map = { 0: 'warning', 1: 'success', 2: 'info' }
  return map[status] || 'info'
}

const getStatusText = (status) => {
  const map = { 0: '进行中', 1: '已成交', 2: '已关闭' }
  return map[status] || '未知'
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

// 当前模块类型
const MODULE_TYPE = 'opportunity'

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
    console.error('保存顺序失败:', error)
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
      link.download = 'opportunity_field_config_' + new Date().toISOString().slice(0, 10) + '.json'
      link.click()
      ElMessage.success('导出成功')
    } else {
      ElMessage.error(res.message || '导出失败')
    }
  } catch (error) {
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
      console.error('重置失败:', error)
      ElMessage.error('重置失败')
    }
  }
}

const loadData = async () => {
  loading.value = true
  try {
    const params = cleanSearchParams({ ...searchForm, page: pagination.page, size: pagination.size })
    const res = await getOpportunityList(params)
    opportunityList.value = res.data.items
    pagination.total = res.data.total
  } catch (e) { ElMessage.error('加载失败') }
  finally { loading.value = false }
}

const loadStats = async () => {
  try {
    const res = await getOpportunityStats()
    Object.assign(stats, res.data)
  } catch (e) {}
}

const handleSearch = () => { pagination.page = 1; loadData() }

const showCreateDialog = () => {
  isEdit.value = false
  editRow.value = null
  dialogVisible.value = true
}

const handleEdit = (row) => {
  isEdit.value = true
  editRow.value = row
  dialogVisible.value = true
}

const handleUpdateStatus = async (row, status) => {
  try {
    const action = status === 1 ? '成交' : '关闭'
    await ElMessageBox.confirm('确定将该商机标记为' + action + '吗?', '提示', { type: 'warning' })
    await updateOpportunity(row.id, { status })
    ElMessage.success('更新成功')
    loadData()
    loadStats()
  } catch (e) {
    if (e !== 'cancel') ElMessage.error('更新失败')
  }
}

const handleDelete = async (row) => {
  try {
    await ElMessageBox.confirm('确定删除该商机吗?', '提示', { type: 'warning' })
    await deleteOpportunity(row.id)
    ElMessage.success('删除成功')
    loadData()
    loadStats()
  } catch (e) { if (e !== 'cancel') ElMessage.error('删除失败') }
}

const handleAdvance = async (row) => {
  try {
    const currentStage = row.stage || '初步接触'
    const stageMap = { '初步接触': '需求确认', '需求确认': '方案报价', '方案报价': '谈判审核', '谈判审核': '赢单' }
    const nextStage = stageMap[currentStage]
    await ElMessageBox.confirm('确定将商机【' + row.name + '】从【' + currentStage + '】推进到【' + nextStage + '】吗?', '推进阶段', { type: 'info' })
    const res = await request.post('/opportunity/' + row.id + '/advance')
    ElMessage.success(res.message || '推进成功')
    loadData()
    loadStats()
  } catch (e) {
    if (e !== 'cancel') ElMessage.error('推进失败: ' + (e.response?.data?.detail || e.message || '未知错误'))
  }
}

const showCloseDialog = (row) => {
  currentCloseRow.value = row
  closeForm.close_reason = '输单'
  closeForm.close_note = ''
  closeDialogVisible.value = true
}

const confirmClose = async () => {
  closeLoading.value = true
  try {
    await updateOpportunity(currentCloseRow.value.id, {
      status: 2,
      close_reason: closeForm.close_reason,
      close_note: closeForm.close_note
    })
    ElMessage.success('商机已关闭')
    closeDialogVisible.value = false
    loadData()
    loadStats()
  } catch (e) { ElMessage.error('关闭失败: ' + (e.response?.data?.detail || e.message || '未知错误')) }
  finally { closeLoading.value = false }
}

const selectedRows = ref([])
const userOptions = ref([])
const quotationDialogVisible = ref(false)
const contractDialogVisible = ref(false)
const batchAssignDialogVisible = ref(false)
const batchTransferDialogVisible = ref(false)
const batchLoading = ref(false)
const currentOpportunity = ref(null)

function onQuotationSuccess() { quotationDialogVisible.value = false }
function onContractSuccess() { contractDialogVisible.value = false }

const batchAssignForm = reactive({ owner_id: null })
const batchTransferForm = reactive({ owner_id: null, include_history: false })

const closeDialogVisible = ref(false)
const closeLoading = ref(false)
const currentCloseRow = ref(null)
const closeForm = reactive({
  close_reason: '输单',
  close_note: ''
})

const getOwnerName = (ownerId) => {
  const user = userOptions.value.find(u => u.id === ownerId)
  return user ? (user.real_name || user.username) : '-'
}

const handleSelectionChange = (rows) => { selectedRows.value = rows }
const checkSelectable = (row) => row.status === 0

const loadUsers = async () => {
  try {
    const res = await request.get('/user/list')
    userOptions.value = res.data?.items || []
  } catch (e) { /* 用户列表加载失败 */ }
}

const handleToQuotation = (row) => {
  currentOpportunity.value = row
  quotationDialogVisible.value = true
}

const handleToContract = (row) => {
  currentOpportunity.value = row
  contractDialogVisible.value = true
}

const handleBatchCommand = (command) => {
  if (selectedRows.value.length === 0) {
    ElMessage.warning('请先选择商机')
    return
  }
  if (command === 'export') {
    handleBatchExport()
  } else if (command === 'assign') {
    batchAssignDialogVisible.value = true
  } else if (command === 'transfer') {
    loadUsers()
    batchTransferDialogVisible.value = true
  }
}

const confirmBatchAssign = async () => {
  if (!batchAssignForm.owner_id) {
    ElMessage.warning('请选择负责人')
    return
  }
  batchLoading.value = true
  try {
    const ids = selectedRows.value.map(r => r.id)
    await request.post('/opportunity/batch-assign', { ids, owner_id: batchAssignForm.owner_id })
    ElMessage.success('批量分配成功')
    batchAssignDialogVisible.value = false
    loadData()
  } catch (e) { ElMessage.error('分配失败') }
  finally { batchLoading.value = false }
}

const confirmBatchTransfer = async () => {
  if (!batchTransferForm.owner_id) {
    ElMessage.warning('请选择接收人')
    return
  }
  batchLoading.value = true
  try {
    const ids = selectedRows.value.map(r => r.id)
    await request.post('/opportunity/batch-transfer', {
      ids,
      new_owner_id: batchTransferForm.owner_id,
      include_history: batchTransferForm.include_history
    })
    ElMessage.success('批量转移成功')
    batchTransferDialogVisible.value = false
    loadData()
  } catch (e) { ElMessage.error('转移失败') }
  finally { batchLoading.value = false }
}

const handleBatchExport = () => {
  const data = selectedRows.value.map(r => ({
    '商机名称': r.name,
    '客户': getCustomerName(r.customer_id),
    '预计金额': r.amount,
    '阶段': r.stage,
    '成功率': r.probability ? r.probability + '%' : '-',
    '预计成交日期': r.expected_close_date,
    '状态': getStatusText(r.status)
  }))
  import('@/utils/exportExcel').then(({ default: exportExcel }) => {
    exportExcel(data, '商机列表')
  }).catch(() => {
    ElMessage.error('导出功能不可用')
  })
}

// ==================== 预计成交日期预警 ====================
const isDateExpired = (dateStr) => {
  if (!dateStr) return false
  const target = new Date(dateStr)
  const today = new Date()
  today.setHours(0, 0, 0, 0)
  return target < today
}

const isDateSoon = (dateStr) => {
  if (!dateStr) return false
  const target = new Date(dateStr)
  const today = new Date()
  today.setHours(0, 0, 0, 0)
  const diffDays = Math.ceil((target - today) / (1000 * 60 * 60 * 24))
  return diffDays >= 0 && diffDays <= 7
}

// ==================== 表格行样式 ====================
const tableRowClassName = ({ row }) => {
  if (row.create_time) {
    const createDate = new Date(row.create_time)
    const now = new Date()
    const diffDays = Math.floor((now - createDate) / (1000 * 60 * 60 * 24))
    if (diffDays > 30 && row.status === 0) {
      return 'stale-row-warning'
    }
  }
  return ''
}

const tableCellClassName = ({ row, columnIndex }) => {
  if (columnIndex === 3 && Number(row.amount) > 100000) {
    return 'high-amount-cell'
  }
  return ''
}

// ==================== 商机详情抽屉 ====================
const detailDrawerVisible = ref(false)
const detailLoading = ref(false)
const detailData = ref(null)
const stageHistoryList = ref([])
const relatedQuotations = ref([])
const relatedContracts = ref([])
const followUpRecords = ref([])

const showDetailDrawer = async (row) => {
  const detailRow = { ...row }
  if (detailRow.product_info) {
    detailRow.product_ids = detailRow.product_info.split(',').map(s => parseInt(s.trim())).filter(id => !isNaN(id))
  } else {
    detailRow.product_ids = []
  }
  detailData.value = detailRow
  detailDrawerVisible.value = true
  detailLoading.value = true
  try {
    const [historyRes, quotationRes, contractRes, followRes] = await Promise.allSettled([
      request.get('/opportunity/' + row.id + '/stage-history'),
      request.get(`/quotation/list`, { params: { opportunity_id: row.id, page: 1, size: 20 } }),
      request.get(`/contract/list`, { params: { opportunity_id: row.id, page: 1, size: 20 } }),
      request.get(`/follow-up/list`, { params: { opportunity_id: row.id, page: 1, size: 20 } })
    ])
    stageHistoryList.value = historyRes.status === 'fulfilled' ? (historyRes.value.data?.items || []) : []
    relatedQuotations.value = quotationRes.status === 'fulfilled' ? (quotationRes.value.data?.items || []) : []
    relatedContracts.value = contractRes.status === 'fulfilled' ? (contractRes.value.data?.items || []) : []
    followUpRecords.value = followRes.status === 'fulfilled' ? (followRes.value.data?.items || []) : []
  } catch (e) {
    console.error('加载详情数据失败:', e)
  } finally {
    detailLoading.value = false
  }
}

const handleDrawerClose = (done) => { done() }

const parseCompetitors = (competitorStr) => {
  if (!competitorStr) return []
  return competitorStr.split(/[,，]/).map(s => s.trim()).filter(Boolean)
}

const getQuotationStatusType = (status) => {
  const map = { 0: 'info', 1: 'primary', 2: 'success', 3: 'danger', 4: 'warning' }
  return map[status] || 'info'
}

const getQuotationStatusText = (status) => {
  const map = { 0: '草稿', 1: '已发送', 2: '已接受', 3: '已拒绝', 4: '已过期' }
  return map[status] || '未知'
}

const getContractStatusType = (status) => {
  const map = { 0: 'info', 1: 'primary', 2: 'success', 3: 'danger' }
  return map[status] || 'info'
}

const getContractStatusText = (status) => {
  const map = { 0: '草稿', 1: '执行中', 2: '已完成', 3: '已终止' }
  return map[status] || '未知'
}

const handleAdvanceFromDrawer = () => {
  if (detailData.value) {
    handleAdvance(detailData.value)
  }
}

const handleToQuotationFromDrawer = () => {
  if (detailData.value) {
    handleToQuotation(detailData.value)
  }
}

const handleToContractFromDrawer = () => {
  if (detailData.value) {
    handleToContract(detailData.value)
  }
}

const closeFromDrawer = () => {
  if (detailData.value) {
    showCloseDialog(detailData.value)
  }
}

// ==================== 快捷跟进 ====================
const followUpDialogVisible = ref(false)
const followUpTarget = ref(null)

const showFollowUpDialog = (row) => {
  followUpTarget.value = row
  followUpDialogVisible.value = true
}

const handleFollowUpSuccess = () => {
  followUpDialogVisible.value = false
  if (detailDrawerVisible.value && detailData.value?.id === followUpTarget.value?.id) {
    showDetailDrawer(detailData.value)
  }
}

onMounted(() => { loadCustomers(); loadCompetitors(); loadProducts(); loadData(); loadStats(); loadUsers(); fetchFieldConfigList() })
</script>

<style scoped>
.stats-bar { margin-bottom: 12px; }
.search-bar { margin-bottom: 12px; display: flex; gap: 8px; flex-wrap: wrap; align-items: center; }

.stat-card { text-align: center; }
:deep(.stat-card .el-card__body) { padding: 10px; }
:deep(.stat-card .el-statistic__head) { font-size: 12px; }
:deep(.stat-card .el-statistic__content) { font-size: 18px; }
.stat-highlight { border-left: 4px solid #E6A23C; }
.stat-highlight-blue { border-left: 4 solid #409EFF; }

.drawer-content { padding: 0 10px; }
.drawer-section { margin-bottom: 28px; }
.section-title {
  font-size: 15px;
  font-weight: 600;
  color: #303133;
  margin-bottom: 14px;
  padding-bottom: 8px;
  border-bottom: 1px solid #EBEEF5;
  display: flex;
  align-items: center;
  gap: 6px;
}
.detail-name { font-size: 16px; font-weight: 600; color: #303133; }
.amount-highlight { font-size: 18px; font-weight: 700; color: #E6A23C; }

.timeline-content p { margin: 4px 0; color: #606266; font-size: 13px; }
.timeline-from { margin-left: 8px; color: #909399; font-size: 13px; }
.timeline-remark { color: #909399; font-size: 12px; }
.timeline-operator { color: #C0C4CC; font-size: 12px; }

.drawer-actions { background: #FAFAFA; padding: 14px; border-radius: 8px; border: 1px dashed #DCDFE6; }

.high-amount-text { font-weight: 700; color: #E6A23C; }
.high-amount-cell { font-weight: 700; }

:deep(.stale-row-warning) { background-color: #FDF6EC !important; }
:deep(.stale-row-warning:hover > td) { background-color: #FAEBD7 !important; }

.form-tip {
  color: #909399;
  font-size: 12px;
  line-height: 1.5;
  margin-top: 4px;
  padding-left: 2px;
}

:deep(.el-tabs--border-card) {
  box-shadow: 0 1px 4px rgba(0, 0, 0, 0.08);
}

:deep(.el-tabs__header) {
  background-color: #f5f7fa;
}

:deep(.el-tab-pane) {
  padding: 20px 10px;
}
</style>
