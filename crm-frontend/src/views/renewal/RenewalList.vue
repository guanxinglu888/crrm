<template>
  <div class="renewal-list">
    <!-- 续费提醒通知滚动公告条 -->
    <div class="notice-marquee" v-if="expiringSoonList.length > 0">
      <div class="marquee-inner">
        <span class="marquee-icon">⚠️</span>
        <span class="marquee-text">以下客户即将到期：</span>
        <span v-for="(item, idx) in expiringSoonList" :key="idx" class="marquee-item" @click="scrollToCustomer(item)" :class="'urgency-' + getUrgencyLevel(item.days_left)">
          {{ item.customer_name }}({{ item.days_left }}天后)
        </span>
      </div>
    </div>

    <!-- 顶部统计面板：6个el-card，2行3列 -->
    <div class="stats-panel">
      <el-card shadow="hover" class="stat-card stat-total">
        <div class="stat-icon"><el-icon><Document /></el-icon></div>
        <div class="stat-info">
          <div class="stat-value">{{ stats.total }}</div>
          <div class="stat-label">续费总数</div>
        </div>
      </el-card>
      <el-card shadow="hover" class="stat-card stat-expiring">
        <div class="stat-icon"><el-icon><Warning /></el-icon></div>
        <div class="stat-info">
          <div class="stat-value">{{ stats.expiring30 }}</div>
          <div class="stat-label">即将到期(30天内)</div>
        </div>
      </el-card>
      <el-card shadow="hover" class="stat-card stat-renewed">
        <div class="stat-icon"><el-icon><SuccessFilled /></el-icon></div>
        <div class="stat-info">
          <div class="stat-value">{{ stats.renewed }}</div>
          <div class="stat-label">已续费数</div>
        </div>
      </el-card>
      <el-card shadow="hover" class="stat-card stat-lost">
        <div class="stat-icon"><el-icon><CircleCloseFilled /></el-icon></div>
        <div class="stat-info">
          <div class="stat-value">{{ stats.lost }}</div>
          <div class="stat-label">流失数</div>
        </div>
      </el-card>
      <el-card shadow="hover" class="stat-card stat-rate">
        <div class="stat-icon"><el-icon><TrendCharts /></el-icon></div>
        <div class="stat-info">
          <div class="stat-value">{{ stats.renewalRate }}%</div>
          <div class="stat-label">续费率</div>
        </div>
      </el-card>
      <el-card shadow="hover" class="stat-card stat-amount">
        <div class="stat-icon"><el-icon><Money /></el-icon></div>
        <div class="stat-info">
          <div class="stat-value">¥{{ formatAmount(stats.totalAmount) }}</div>
          <div class="stat-label">续费总金额</div>
        </div>
      </el-card>
    </div>

    <!-- 主内容区：左侧表格+时间轴，右侧漏斗 -->
    <div class="main-content">
      <!-- 左侧区域 -->
      <div class="left-area">
        <!-- 搜索栏 + Tab切换 -->
        <div class="search-bar">
          <el-tabs v-model="activeTab" @tab-change="handleTabChange">
            <el-tab-pane label="全部续费" name="all" />
            <el-tab-pane :label="'流失分析(' + stats.lost + ')'" name="lost" />
            <el-tab-pane label="转化漏斗" name="funnel" />
          </el-tabs>
          <div class="search-controls">
            <el-select v-model="searchForm.status" placeholder="状态筛选" clearable style="width: 150px">
              <el-option label="待联系" value="0" /><el-option label="已报价" value="1" /><el-option label="已确认" value="2" /><el-option label="已签约" value="3" /><el-option label="已流失" value="4" />
            </el-select>
            <el-input v-model="searchForm.keyword" placeholder="搜索客户/合同编号" clearable style="width: 200px" @keyup.enter="handleSearch" />
            <el-button type="primary" @click="handleSearch">搜索</el-button>
            <el-button type="success" @click="showCreateDialog">新建续费</el-button>
            <el-button type="warning" @click="showBatchDialog" :disabled="selectedRows.length === 0">批量确认续费 ({{ selectedRows.length }})</el-button>
            <el-button type="info" @click="showFieldConfigDialog"><el-icon><Setting /></el-icon>字段配置</el-button>
          </div>
        </div>

        <!-- 流失分析视图（Tab切换时显示） -->
        <div v-if="activeTab === 'lost'" class="lost-analysis-panel">
          <el-row :gutter="20">
            <el-col :span="12">
              <el-card shadow="never" header="流失原因统计">
                <div class="pie-chart-container">
                  <div class="pie-chart">
                    <div v-for="(item, idx) in lostReasonStats" :key="idx" class="pie-segment" :style="{ background: pieColors[idx], '--percent': item.percent + '%', transform: 'rotate(' + item.startAngle + 'deg)' }"></div>
                    <div class="pie-center"></div>
                  </div>
                  <div class="pie-legend">
                    <div v-for="(item, idx) in lostReasonStats" :key="idx" class="legend-item">
                      <span class="legend-color" :style="{background: pieColors[idx]}"></span>
                      <span>{{ item.label }}: {{ item.count }} ({{ item.percent }}%)</span>
                    </div>
                  </div>
                </div>
              </el-card>
            </el-col>
            <el-col :span="12">
              <el-card shadow="never" header="挽回措施建议">
                <div class="recovery-suggestions">
                  <div v-for="(sug, idx) in recoverySuggestions" :key="idx" class="suggestion-item">
                    <el-tag :type="sug.type" size="small">{{ sug.reason }}</el-tag>
                    <p>{{ sug.suggestion }}</p>
                  </div>
                </div>
              </el-card>
            </el-col>
          </el-row>
        </div>

        <!-- 转化漏斗视图 -->
        <div v-if="activeTab === 'funnel'" class="funnel-panel">
          <el-card shadow="never" header="续费转化漏斗">
            <div class="funnel-container">
              <div v-for="(stage, idx) in funnelStages" :key="idx" class="funnel-stage" :class="'funnel-stage-' + idx" :style="{width: funnelWidths[idx]}">
                <div class="funnel-content">
                  <span class="funnel-name">{{ stage.name }}</span>
                  <span class="funnel-count">{{ stage.count }}</span>
                  <span class="funnel-percent">{{ stage.percent }}%</span>
                </div>
                <div v-if="idx < funnelStages.length - 1" class="funnel-arrow">↓ 转化 {{ stage.conversionRate }}%</div>
              </div>
            </div>
          </el-card>
        </div>

        <!-- 即将到期时间轴（搜索栏下方） -->
        <div v-if="activeTab === 'all'" class="timeline-section">
          <el-divider content-position="left">
            <el-icon><Timer /></el-icon> 即将到期 Top10
          </el-divider>
          <el-timeline>
            <el-timeline-item v-for="(item, idx) in expiringTop10" :key="idx" :timestamp="'到期: ' + item.end_date + ' (剩余' + item.days_left + '天)'"
              :type="getTimelineType(item.days_left)" placement="top" :hollow="item.days_left > 15">
              <div class="timeline-item-content" @click="handleEdit(item)">
                <strong>{{ getCustomerName(item.customer_id) }}</strong>
                <el-tag size="small" :type="getStatusType(item.status)" style="margin-left:8px">{{ getStatusText(item.status) }}</el-tag>
                <span class="timeline-amount">¥{{ Number(item.renewal_amount || 0).toFixed(2) }}</span>
              </div>
            </el-timeline-item>
          </el-timeline>
        </div>

        <!-- 数据表格 -->
        <el-table :data="filteredRenewalList" v-loading="loading" border stripe @selection-change="handleSelectionChange" v-if="activeTab !== 'funnel'" row-class-name="table-row-class">
          <el-table-column type="selection" width="45" fixed="left" />
          <!-- 动态渲染所有字段列 -->
          <template v-for="field in visibleFieldConfigs" :key="field.field_key">
            <!-- 客户名称 - 特殊渲染 -->
            <el-table-column
              v-if="field.field_key === 'customer_name'"
              :prop="field.field_key"
              :label="field.field_name"
              :width="field.field_width || 130"
              min-width="130"
              fixed="left"
            >
              <template #default="{row}">{{ getCustomerName(row.customer_id) }}</template>
            </el-table-column>
            <!-- 原合同 - 特殊渲染 -->
            <el-table-column
              v-else-if="field.field_key === 'contract_no'"
              :prop="field.field_key"
              :label="field.field_name"
              :width="field.field_width || 140"
            >
              <template #default="{row}">{{ getContractNo(row.contract_id) }}</template>
            </el-table-column>
            <!-- 合同金额 - 特殊渲染 -->
            <el-table-column
              v-else-if="field.field_key === 'contract_amount'"
              :prop="field.field_key"
              :label="field.field_name"
              :width="field.field_width || 110"
              align="right"
            >
              <template #default="{ row }">¥{{ Number(row.contract_amount || 0).toFixed(2) }}</template>
            </el-table-column>
            <!-- 续费金额 - 特殊渲染 -->
            <el-table-column
              v-else-if="field.field_key === 'renewal_amount'"
              :prop="field.field_key"
              :label="field.field_name"
              :width="field.field_width || 110"
              align="right"
            >
              <template #default="{ row }">¥{{ Number(row.renewal_amount || 0).toFixed(2) }}</template>
            </el-table-column>
            <!-- 优惠 - 特殊渲染 -->
            <el-table-column
              v-else-if="field.field_key === 'discount_type'"
              :prop="field.field_key"
              :label="field.field_name"
              :width="field.field_width || 100"
              align="center"
            >
              <template #default="{ row }">
                <el-tag v-if="row.discount_type && row.discount_type !== 'none'" size="small" type="warning">{{ getDiscountLabel(row.discount_type) }}</el-tag>
                <span v-else>-</span>
              </template>
            </el-table-column>
            <!-- 优惠后金额 - 特殊渲染 -->
            <el-table-column
              v-else-if="field.field_key === 'discounted_amount'"
              :prop="field.field_key"
              :label="field.field_name"
              :width="field.field_width || 120"
              align="right"
            >
              <template #default="{ row }">¥{{ calculateDiscountedAmount(row).toFixed(2) }}</template>
            </el-table-column>
            <!-- 剩余天数 - 特殊渲染 -->
            <el-table-column
              v-else-if="field.field_key === 'days_left'"
              :prop="field.field_key"
              :label="field.field_name"
              :width="field.field_width || 100"
              align="center"
            >
              <template #default="{ row }">
                <span :class="['days-left', getDaysClass(row)]" :style="getDaysStyle(row)">
                  {{ getDaysLeft(row) }}
                </span>
              </template>
            </el-table-column>
            <!-- 续费状态 - 特殊渲染 -->
            <el-table-column
              v-else-if="field.field_key === 'status'"
              :prop="field.field_key"
              :label="field.field_name"
              :width="field.field_width || 100"
              align="center"
            >
              <template #default="{ row }">
                <el-dropdown trigger="click" @command="(cmd) => handleStatusChange(row, cmd)">
                  <el-tag :type="getDetailStatusType(row.status)" effect="dark" cursor="pointer">
                    {{ getDetailStatusText(row.status) }} <el-icon class="el-icon--right"><ArrowDown /></el-icon>
                  </el-tag>
                  <template #dropdown>
                    <el-dropdown-menu>
                      <el-dropdown-item command="0">待联系</el-dropdown-item>
                      <el-dropdown-item command="1">已报价</el-dropdown-item>
                      <el-dropdown-item command="2">已确认</el-dropdown-item>
                      <el-dropdown-item command="3">已签约</el-dropdown-item>
                      <el-dropdown-item command="4" divided>已流失</el-dropdown-item>
                    </el-dropdown-menu>
                  </template>
                </el-dropdown>
              </template>
            </el-table-column>
            <!-- 自动续费 - 特殊渲染 -->
            <el-table-column
              v-else-if="field.field_key === 'auto_renewal'"
              :prop="field.field_key"
              :label="field.field_name"
              :width="field.field_width || 90"
              align="center"
            >
              <template #default="{ row }">
                <el-switch v-model="row.auto_renewal" active-text="" inactive-text="" size="small"
                  @change="(val) => handleAutoRenewalChange(row, val)"
                  :active-value="1" :inactive-value="0" />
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
          <el-table-column label="操作" width="300" fixed="right">
            <template #default="{ row }">
              <el-button type="primary" link size="small" @click="showDetailDialog(row)">详情</el-button>
              <el-button type="primary" link size="small" @click="handleEdit(row)">编辑</el-button>
              <el-button type="success" link size="small" @click="handleConfirm(row)" v-if="row.status < 3 && row.status !== 4">确认</el-button>
              <el-button type="warning" link size="small" @click="handleToContract(row)" v-if="row.status === 2">转合同</el-button>
              <el-button type="info" link size="small" @click="showLostDialog(row)" v-if="row.status < 3">标记流失</el-button>
              <el-button type="danger" link size="small" @click="handleDelete(row)" v-if="row.status < 3">删除</el-button>
            </template>
          </el-table-column>
        </el-table>

        <!-- 分页 -->
        <el-pagination v-if="activeTab !== 'funnel'" v-model:current-page="pagination.page" v-model:page-size="pagination.size" :total="pagination.total"
          layout="total, sizes, prev, pager, next, jumper" @current-change="loadData" @size-change="loadData"
          style="margin-top: 20px; justify-content: flex-end" />
      </div>
    </div>

    <!-- 新建/编辑续费对话框 -->
    <RenewalFormDialog
      :visible="dialogVisible"
      :mode="isEdit ? 'edit' : 'create'"
      :edit-data="currentEditData"
      :customer-options="customerOptions"
      :contract-options="contractOptions"
      @update:visible="dialogVisible = $event"
      @success="onFormSuccess"
    />

    <!-- 详情对话框 -->
    <el-dialog v-model="detailVisible" title="续费详情" width="700px" destroy-on-close>
      <el-descriptions :column="2" border>
        <el-descriptions-item label="客户">{{ getCustomerName(detailRow?.customer_id) }}</el-descriptions-item>
        <el-descriptions-item label="原合同">{{ getContractNo(detailRow?.contract_id) }}</el-descriptions-item>
        <el-descriptions-item label="续费合同编号">{{ detailRow?.renewal_contract_no || '-' }}</el-descriptions-item>
        <el-descriptions-item label="续费状态">
          <el-tag :type="getDetailStatusType(detailRow?.status)">{{ getDetailStatusText(detailRow?.status) }}</el-tag>
        </el-descriptions-item>
        <el-descriptions-item label="合同金额">¥{{ Number(detailRow?.contract_amount || 0).toFixed(2) }}</el-descriptions-item>
        <el-descriptions-item label="续费金额">¥{{ Number(detailRow?.renewal_amount || 0).toFixed(2) }}</el-descriptions-item>
        <el-descriptions-item label="优惠方案">
          <el-tag v-if="detailRow?.discount_type && detailRow.discount_type !== 'none'" type="warning">{{ getDiscountLabel(detailRow.discount_type) }}</el-tag>
          <span v-else>无</span>
        </el-descriptions-item>
        <el-descriptions-item label="优惠后金额">¥{{ calculateDiscountedAmount(detailRow).toFixed(2) }}</el-descriptions-item>
        <el-descriptions-item label="开始日期">{{ detailRow?.renewal_start_date || '-' }}</el-descriptions-item>
        <el-descriptions-item label="结束日期">{{ detailRow?.renewal_end_date || '-' }}</el-descriptions-item>
        <el-descriptions-item label="剩余天数">
          <span :class="['days-left', getDaysClass(detailRow)]">{{ getDaysLeft(detailRow) }}</span>
        </el-descriptions-item>
        <el-descriptions-item label="自动续费">
          <el-tag :type="detailRow?.auto_renewal === 1 ? 'success' : 'info'" size="small">{{ detailRow?.auto_renewal === 1 ? '已开启' : '未开启' }}</el-tag>
        </el-descriptions-item>
        <el-descriptions-item label="备注" :span="2">{{ detailRow?.remark || '-' }}</el-descriptions-item>
      </el-descriptions>
      <template #footer><el-button @click="detailVisible = false">关闭</el-button></template>
    </el-dialog>

    <!-- 批量续费确认对话框 -->
    <el-dialog v-model="batchDialogVisible" title="批量确认续费" width="650px" destroy-on-close>
      <el-alert type="info" :closable="false" style="margin-bottom: 16px">
        已选择 {{ selectedRows.length }} 条续费记录，将统一设置以下信息
      </el-alert>
      <el-form :model="batchForm" label-width="130px">
        <el-form-item label="续费开始日期">
          <el-date-picker v-model="batchForm.renewal_start_date" type="date" value-format="YYYY-MM-DD" placeholder="选择日期" style="width: 100%" />
        </el-form-item>
        <el-form-item label="续费结束日期">
          <el-date-picker v-model="batchForm.renewal_end_date" type="date" value-format="YYYY-MM-DD" placeholder="选择日期" style="width: 100%" />
        </el-form-item>
        <el-form-item label="优惠方案">
          <el-select v-model="batchForm.discount_type" placeholder="选择优惠" style="width:100%">
            <el-option label="不修改" value="" />
            <el-option label="无优惠" value="none" />
            <el-option label="9折" value="discount_9" />
            <el-option label="8折" value="discount_8" />
            <el-option label="送1月" value="free_1m" />
            <el-option label="送3月" value="free_3m" />
          </el-select>
        </el-form-item>
        <el-form-item label="统一备注">
          <el-input v-model="batchForm.remark" type="textarea" :rows="2" placeholder="批量操作备注（可选）" />
        </el-form-item>
      </el-form>
      <div class="batch-preview">
        <h4>待处理列表：</h4>
        <el-table :data="selectedRows" border size="small" max-height="250">
          <el-table-column label="客户" min-width="120">
            <template #default="{row}">{{ getCustomerName(row.customer_id) }}</template>
          </el-table-column>
          <el-table-column label="续费金额" width="110" align="right">
            <template #default="{ row }">¥{{ Number(row.renewal_amount || 0).toFixed(2) }}</template>
          </el-table-column>
          <el-table-column label="到期日" width="110">
            <template #default="{row}">{{ row.renewal_end_date }}</template>
          </el-table-column>
          <el-table-column label="状态" width="90" align="center">
            <template #default="{ row }">
              <el-tag :type="getDetailStatusType(row.status)" size="small">{{ getDetailStatusText(row.status) }}</el-tag>
            </template>
          </el-table-column>
        </el-table>
      </div>
      <template #footer>
        <el-button @click="batchDialogVisible = false">取消</el-button>
        <el-button type="primary" @click="confirmBatch" :loading="batchLoading">一键批量创建续费合同</el-button>
      </template>
    </el-dialog>

    <!-- 标记流失对话框（保留原有功能+增强） -->
    <el-dialog v-model="lostDialogVisible" title="标记流失" width="500px" destroy-on-close>
      <el-alert type="warning" :closable="false" style="margin-bottom: 16px">
        标记流失后该续费记录将无法再进行转合同操作
      </el-alert>
      <el-form label-width="100px">
        <el-form-item label="客户">
          <el-input :model-value="getCustomerName(currentRow?.customer_id)" disabled />
        </el-form-item>
        <el-form-item label="原合同">
          <el-input :model-value="getContractNo(currentRow?.contract_id)" disabled />
        </el-form-item>
        <el-form-item label="续费金额">
          <el-input :model-value="'¥' + (currentRow?.renewal_amount ? Number(currentRow.renewal_amount).toFixed(2) : '0.00')" disabled />
        </el-form-item>
        <el-form-item label="流失原因" required>
          <el-radio-group v-model="lostForm.lost_reason">
            <el-radio value="价格太高">价格太高</el-radio>
            <el-radio value="产品不满足需求">产品不满足需求</el-radio>
            <el-radio value="服务不满意">服务不满意</el-radio>
            <el-radio value="转向竞争对手">转向竞争对手</el-radio>
            <el-radio value="其他">其他</el-radio>
          </el-radio-group>
        </el-form-item>
        <el-form-item label="流失详细说明" required>
          <el-input v-model="lostForm.lost_note" type="textarea" :rows="4" placeholder="请详细描述流失原因，包括客户反馈、沟通情况等（必填）" />
        </el-form-item>
        <el-form-item label="挽回可能性">
          <el-rate v-model="lostForm.recovery_possibility" :texts="['极低','较低','中等','较高','极高']" show-text />
        </el-form-item>
        <el-form-item label="后续跟进计划">
          <el-input v-model="lostForm.followup_plan" type="textarea" :rows="2" placeholder="是否计划后续跟进？如何尝试挽回？" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="lostDialogVisible = false">取消</el-button>
        <el-button type="info" @click="confirmLost" :loading="lostLoading">确认流失</el-button>
      </template>
    </el-dialog>

    <!-- 字段配置对话框 -->
    <el-dialog v-model="fieldConfigVisible" title="续费列表字段显示配置" width="800px" destroy-on-close>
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
import { ref, reactive, computed, onMounted, watch } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { Document, Warning, SuccessFilled, CircleCloseFilled, TrendCharts, Money, Timer, ArrowDown, Setting, Download, RefreshLeft, ArrowUp } from '@element-plus/icons-vue'
import { getFieldConfigList, updateFieldConfig, batchUpdateFieldOrder, resetFieldConfig } from '@/api/fieldConfig'
import { getCustomerList } from '@/api/customer'
import request from '@/api/request'
import { getRenewalList, updateRenewal, deleteRenewal, renewalToContract } from '@/api/renewal'
import { getContractList } from '@/api/contract'
import RenewalFormDialog from '@/components/renewal/RenewalFormDialog.vue'

const loading = ref(false), dialogVisible = ref(false)
const isEdit = ref(false), currentEditData = ref<any>(null), renewalList = ref([])
const customerOptions = ref([]), contractOptions = ref([])
const currentRow = ref(null), detailRow = ref(null)
const lostDialogVisible = ref(false), lostLoading = ref(false)
const batchDialogVisible = ref(false), batchLoading = ref(false)
const detailVisible = ref(false)
const selectedRows = ref([])
const activeTab = ref('all')

const lostForm = reactive({
  lost_reason: '价格太高',
  lost_note: '',
  recovery_possibility: 1,
  followup_plan: ''
})

const searchForm = reactive({ status: '', keyword: '' })
const pagination = reactive({ page: 1, size: 20, total: 0 })

const batchForm = reactive({
  renewal_start_date: '', renewal_end_date: '',
  discount_type: '', remark: ''
})

const pieColors = ['#F56C6C', '#E6A23C', '#409EFF', '#67C23A', '#909399']

const discountMap = {
  none: { label: '无优惠', rate: 1 },
  discount_9: { label: '9折', rate: 0.9 },
  discount_8: { label: '8折', rate: 0.8 },
  free_1m: { label: '送1月', rate: 1 },
  free_3m: { label: '送3月', rate: 1 },
  custom: { label: '自定义', rate: 1 }
}

const getDiscountLabel = (type) => discountMap[type]?.label || type

const calculateDiscountedAmount = (row) => {
  if (!row) return 0
  const amount = Number(row.renewal_amount || 0)
  if (!amount) return 0
  const type = row.discount_type || 'none'
  if (type === 'custom') return amount * ((row.custom_discount || 90) / 100)
  return amount * (discountMap[type]?.rate || 1)
}

const stats = computed(() => {
  const list = renewalList.value
  const total = list.length
  const today = new Date()
  today.setHours(0, 0, 0, 0)
  const expiring30 = list.filter(r => {
    if (!r.renewal_end_date) return false
    const end = new Date(r.renewal_end_date)
    const diff = Math.ceil((end - today) / (1000 * 60 * 60 * 24))
    return diff >= 0 && diff <= 30
  }).length
  const renewed = list.filter(r => r.status >= 3).length
  const lost = list.filter(r => r.status === 4).length
  const completedTotal = list.filter(r => r.status !== undefined).length
  const renewalRate = completedTotal > 0 ? ((renewed / completedTotal) * 100).toFixed(1) : '0.0'
  const totalAmount = list.reduce((sum, r) => sum + (Number(r.renewal_amount) || 0), 0)
  return { total, expiring30, renewed, lost, renewalRate, totalAmount }
})

const expiringSoonList = computed(() => {
  const today = new Date()
  today.setHours(0, 0, 0, 0)
  return renewalList.value
    .filter(r => {
      if (!r.renewal_end_date || r.status === 4) return false
      const end = new Date(r.renewal_end_date)
      const diff = Math.ceil((end - today) / (1000 * 60 * 60 * 24))
      return diff >= 0 && diff <= 30
    })
    .sort((a, b) => {
      const da = new Date(a.renewal_end_date), db = new Date(b.renewal_end_date)
      return da - db
    })
    .slice(0, 8)
    .map(r => ({
      ...r,
      days_left: Math.ceil((new Date(r.renewal_end_date) - today) / (1000 * 60 * 60 * 24)),
      customer_name: getCustomerName(r.customer_id)
    }))
})

const expiringTop10 = computed(() => {
  const today = new Date()
  today.setHours(0, 0, 0, 0)
  return renewalList.value
    .filter(r => {
      if (!r.renewal_end_date || r.status === 4) return false
      const end = new Date(r.renewal_end_date)
      return end >= today
    })
    .sort((a, b) => new Date(a.renewal_end_date) - new Date(b.renewal_end_date))
    .slice(0, 10)
    .map(r => ({
      ...r,
      days_left: Math.ceil((new Date(r.renewal_end_date) - today) / (1000 * 60 * 60 * 24))
    }))
})

const lostReasonStats = computed(() => {
  const reasonMap = {}
  renewalList.value.filter(r => r.status === 4 && r.lost_reason).forEach(r => {
    reasonMap[r.lost_reason] = (reasonMap[r.lost_reason] || 0) + 1
  })
  const entries = Object.entries(reasonMap)
  const total = entries.reduce((s, [, c]) => s + c, 0) || 1
  let startAngle = 0
  return entries.map(([label, count], idx) => {
    const percent = ((count / total) * 100).toFixed(1)
    const angleSpan = (count / total) * 360
    const result = { label, count: String(count), percent: parseFloat(percent), startAngle, spanAngle: angleSpan }
    startAngle += angleSpan
    return result
  }).sort((a, b) => b.count - a.count)
})

const recoverySuggestions = computed(() => {
  const sug = []
  const reasons = lostReasonStats.value
  if (reasons.find(r => r.label.includes('价格'))) {
    sug.push({ reason: '价格因素', suggestion: '可考虑提供老客户专属折扣、阶梯定价或增值服务包来提升性价比感知。建议对价格敏感客户提供季度/年度付款优惠。', type: 'danger' })
  }
  if (reasons.find(r => r.label.includes('产品') || r.label.includes('需求'))) {
    sug.push({ reason: '产品需求', suggestion: '收集具体功能缺口清单，评估开发优先级。可提供定制化解决方案或推荐替代功能组合。建立产品需求反馈通道。', type: 'warning' })
  }
  if (reasons.find(r => r.label.includes('服务'))) {
    sug.push({ reason: '服务问题', suggestion: '优化客服响应时效，建立VIP客户专属服务通道。定期回访了解使用情况，主动发现并解决问题。', type: 'warning' })
  }
  if (reasons.find(r => r.label.includes('竞争'))) {
    sug.push({ reason: '竞品因素', suggestion: '深入调研竞品优势点，提炼自身差异化价值。准备竞品对比材料，强化品牌信任度和转换成本壁垒。', type: 'danger' })
  }
  if (sug.length === 0) {
    sug.push({ reason: '通用建议', suggestion: '定期与客户保持沟通，提前60天启动续费洽谈。关注客户业务变化，及时调整服务策略。建立客户健康度评分体系。', type: 'info' })
  }
  return sug
})

const funnelStages = computed(() => {
  const list = renewalList.value
  const stages = [
    { name: '全部续费', count: list.length },
    { name: '已联系', count: list.filter(r => r.status >= 1).length },
    { name: '报价中', count: list.filter(r => r.status >= 1 && r.status < 3).length },
    { name: '已确认', count: list.filter(r => r.status === 2).length },
    { name: '已签约', count: list.filter(r => r.status >= 3).length }
  ]
  const total = stages[0].count || 1
  return stages.map((s, idx) => {
    const percent = ((s.count / total) * 100).toFixed(1)
    const prevCount = idx > 0 ? stages[idx - 1].count : s.count
    const conversionRate = prevCount > 0 ? ((s.count / prevCount) * 100).toFixed(1) : '0.0'
    return { ...s, percent: parseFloat(percent), conversionRate: parseFloat(conversionRate) }
  })
})

const funnelWidths = ['100%', '85%', '68%', '50%', '35%']

const filteredRenewalList = computed(() => {
  let list = [...renewalList.value]
  if (activeTab.value === 'lost') {
    list = list.filter(r => r.status === 4)
  }
  if (searchForm.keyword) {
    const kw = searchForm.keyword.toLowerCase()
    list = list.filter(r => {
      const cname = getCustomerName(r.customer_id).toLowerCase()
      const cno = (r.renewal_contract_no || '').toLowerCase()
      return cname.includes(kw) || cno.includes(kw)
    })
  }
  if (searchForm.status !== '' && searchForm.status !== null) {
    list = list.filter(r => String(r.status) === String(searchForm.status))
  }
  return list
})

const formatAmount = (val) => {
  return Number(val || 0).toLocaleString('zh-CN', { minimumFractionDigits: 2, maximumFractionDigits: 2 })
}

const getStatusType = (status) => {
  const map = { 0: '', 1: 'warning', 2: '', 3: 'success', 4: 'danger', 5: 'info' }
  return map[status] || 'info'
}

const getStatusText = (status) => {
  const map = { 0: '待续费', 1: '续费中', 2: '进行中', 3: '已完成', 4: '已流失' }
  return map[status] || '未知'
}

const getDetailStatusType = (status) => {
  const map = { 0: 'info', 1: 'warning', 2: '', 3: 'success', 4: 'danger' }
  return map[status] || 'info'
}

const getDetailStatusText = (status) => {
  const map = { 0: '待联系', 1: '已报价', 2: '已确认', 3: '已签约', 4: '已流失' }
  return map[status] || '未知'
}

const getCustomerName = (id) => {
  const c = customerOptions.value.find(x => x.id === id)
  return c ? c.company_name : (id || '-')
}

const getContractNo = (id) => {
  const c = contractOptions.value.find(x => x.id === id)
  return c ? c.contract_no : (id || '-')
}

const getDaysLeft = (row) => {
  if (!row || !row.renewal_end_date) return '-'
  const today = new Date()
  today.setHours(0, 0, 0, 0)
  const end = new Date(row.renewal_end_date)
  const diff = Math.ceil((end - today) / (1000 * 60 * 60 * 24))
  if (diff > 0) return diff + '天'
  if (diff === 0) return '今天'
  return '已过期' + Math.abs(diff) + '天'
}

const getDaysClass = (row) => {
  if (!row || !row.renewal_end_date) return ''
  const today = new Date()
  today.setHours(0, 0, 0, 0)
  const end = new Date(row.renewal_end_date)
  const diff = Math.ceil((end - today) / (1000 * 60 * 60 * 24))
  if (diff < 0) return 'days-overdue'
  if (diff <= 7) return 'days-critical'
  if (diff <= 15) return 'days-warning'
  if (diff <= 30) return 'days-caution'
  return ''
}

const getDaysStyle = (row) => {
  if (!row || !row.renewal_end_date) return {}
  const today = new Date()
  today.setHours(0, 0, 0, 0)
  const end = new Date(row.renewal_end_date)
  const diff = Math.ceil((end - today) / (1000 * 60 * 60 * 24))
  if (diff < 0) return { animation: 'blink-red 1s infinite' }
  return {}
}

const getUrgencyLevel = (days) => {
  if (days <= 7) return 'critical'
  if (days <= 15) return 'warning'
  return 'normal'
}

const getTimelineType = (days) => {
  if (days <= 7) return 'danger'
  if (days <= 15) return 'warning'
  return 'primary'
}

const scrollToCustomer = (item) => {
  const row = renewalList.value.find(r => r.id === item.id)
  if (row) handleEdit(row)
}

const loadOptions = async () => {
  try {
    const [cRes, ctRes] = await Promise.all([
      getCustomerList({ page: 1, size: 500, status: 1 }),
      getContractList({ page: 1, size: 500 })
    ])
    customerOptions.value = cRes.data?.items || []
    contractOptions.value = ctRes.data?.items || []
  } catch (e) { console.error(e) }
}

const loadData = async () => {
  loading.value = true
  try {
    const params = { page: pagination.page, size: pagination.size }
    if (searchForm.status !== '' && searchForm.status !== null) params.status = searchForm.status
    const res = await getRenewalList(params)
    renewalList.value = (res.data.items || []).map(item => ({
      ...item,
      auto_renewal: item.auto_renewal ?? 0,
      discount_type: item.discount_type || 'none',
      custom_discount: item.custom_discount || 90,
      reminder_days_ahead: item.reminder_days_ahead ?? 7,
      contract_amount: item.contract_amount || 0
    }))
    pagination.total = res.data.total
  } catch (e) { ElMessage.error('加载失败') }
  finally { loading.value = false }
}

const handleSearch = () => { pagination.page = 1; loadData() }

const handleTabChange = (tab) => {
  activeTab.value = tab
  if (tab === 'lost') {
    searchForm.status = '4'
  } else if (tab === 'all') {
    searchForm.status = ''
  }
}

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
}

const showDetailDialog = (row) => {
  detailRow.value = row
  detailVisible.value = true
}

const handleDelete = async (row) => {
  try {
    await ElMessageBox.confirm('确定删除该续费记录吗?', '提示', { type: 'warning' })
    await deleteRenewal(row.id)
    ElMessage.success('删除成功')
    loadData()
  } catch (e) { if (e !== 'cancel') ElMessage.error('删除失败') }
}

const handleToContract = async (row) => {
  try {
    await ElMessageBox.confirm('确定将此续费转为新合同?', '提示', { type: 'success' })
    const res = await renewalToContract(row.id)
    ElMessage.success('续费转合同成功！合同编号: ' + (res.data?.contract_no || ''))
    loadData()
  } catch (e) { if (e !== 'cancel') ElMessage.error(e.response?.data?.detail || '操作失败') }
}

const handleConfirm = async (row) => {
  try {
    await ElMessageBox.confirm('确定确认「' + getCustomerName(row.customer_id) + '」的续费?', '确认续费', { type: 'info' })
    const newStatus = row.status < 2 ? 2 : 3
    await updateRenewal(row.id, { status: newStatus })
    ElMessage.success('续费状态已更新')
    loadData()
  } catch (e) { if (e !== 'cancel') ElMessage.error('操作失败') }
}

const handleStatusChange = async (row, cmd) => {
  try {
    if (cmd === '4') {
      showLostDialog(row)
      return
    }
    await updateRenewal(row.id, { status: parseInt(cmd) })
    ElMessage.success('状态已更新')
    loadData()
  } catch (e) { ElMessage.error('状态更新失败') }
}

const handleSelectionChange = (rows) => { selectedRows.value = rows }

const showBatchDialog = () => {
  Object.assign(batchForm, { renewal_start_date: '', renewal_end_date: '', discount_type: '', remark: '' })
  batchDialogVisible.value = true
}

const confirmBatch = async () => {
  batchLoading.value = true
  try {
    const ids = selectedRows.value.map(r => r.id)
    const payload = {
      ids,
      ...(batchForm.renewal_start_date && { renewal_start_date: batchForm.renewal_start_date }),
      ...(batchForm.renewal_end_date && { renewal_end_date: batchForm.renewal_end_date }),
      ...(batchForm.discount_type && { discount_type: batchForm.discount_type }),
      ...(batchForm.remark && { remark: '[批量]' + batchForm.remark })
    }
    await request.post('/renewal/batch-confirm', payload)
    ElMessage.success('成功批量处理 ' + ids.length + ' 条续费记录')
    batchDialogVisible.value = false
    selectedRows.value = []
    loadData()
  } catch (e) { ElMessage.error('批量操作失败: ' + (e.response?.data?.detail || e.message)) }
  finally { batchLoading.value = false }
}

const handleAutoRenewalChange = async (row, val) => {
  try {
    await updateRenewal(row.id, { auto_renewal: val ? 1 : 0 })
    ElMessage.success(val ? '已开启自动续费' : '已关闭自动续费')
  } catch (e) {
    row.auto_renewal = val ? 0 : 1
    ElMessage.error('设置失败')
  }
}

const showLostDialog = (row) => {
  currentRow.value = row
  Object.assign(lostForm, { lost_reason: '价格太高', lost_note: '', recovery_possibility: 1, followup_plan: '' })
  lostDialogVisible.value = true
}

const confirmLost = async () => {
  if (!lostForm.lost_note || !lostForm.lost_note.trim()) {
    ElMessage.warning('请填写流失详细说明')
    return
  }
  lostLoading.value = true
  try {
    await updateRenewal(currentRow.value.id, {
      status: 4,
      lost_reason: lostForm.lost_reason,
      remark: '【流失原因】' + lostForm.lost_reason + '\n【详细说明】' + lostForm.lost_note + '\n【挽回可能性】' + lostForm.recovery_possibility + '/5\n【跟进计划】' + (lostForm.followup_plan || '无')
    })
    ElMessage.success('已标记为流失')
    lostDialogVisible.value = false
    loadData()
  } catch (e) { ElMessage.error('标记失败: ' + (e.response?.data?.detail || e.message || '未知错误')) }
  finally { lostLoading.value = false }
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
const MODULE_TYPE = 'renewal'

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
      link.download = 'renewal_field_config_' + new Date().toISOString().slice(0, 10) + '.json'
      link.click()
      ElMessage.success('导出成功')
    } else {
      ElMessage.error(res.message || '导出失败')
    }
  } catch (error) {
    console.error('导出失败:', error)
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

onMounted(() => { loadOptions(); loadData(); fetchFieldConfigList() })
</script>

<style scoped>
.renewal-list { padding: 12px; }

/* ====== 滚动公告条 ====== */
.notice-marquee {
  background: linear-gradient(135deg, #fff3e0 0%, #ffe0b2 100%);
  border: 1px solid #ffcc80;
  border-radius: 8px;
  padding: 8px 14px;
  margin-bottom: 12px;
  overflow: hidden;
}
.marquee-inner {
  display: flex;
  align-items: center;
  white-space: nowrap;
  animation: marquee-scroll 20s linear infinite;
}
.marquee-icon { font-size: 16px; margin-right: 6px; flex-shrink: 0; }
.marquee-text { font-weight: 600; color: #e65100; flex-shrink: 0; margin-right: 10px; }
.marquee-item {
  cursor: pointer;
  padding: 2px 8px;
  margin-right: 14px;
  border-radius: 12px;
  font-size: 12px;
  transition: all 0.2s;
  flex-shrink: 0;
}
.marquee-item:hover { transform: scale(1.05); }
.urgency-critical { background: #fee; color: #f56c6c; font-weight: bold; }
.urgency-warning { background: #fdf6ec; color: #e6a23c; }
.urgency-normal { background: #ecf5ff; color: #409eff; }
@keyframes marquee-scroll {
  0% { transform: translateX(0); }
  100% { transform: translateX(-50%); }
}

/* ====== 统计面板 ====== */
.stats-panel {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 12px;
  margin-bottom: 12px;
}
.stat-card {
  display: flex;
  align-items: center;
  padding: 10px 14px;
  border-radius: 8px;
  transition: all 0.3s;
}
.stat-card:hover { transform: translateY(-3px); box-shadow: 0 6px 20px rgba(0,0,0,0.1); }
.stat-icon {
  width: 44px; height: 44px;
  border-radius: 10px;
  display: flex; align-items: center; justify-content: center;
  font-size: 20px; color: #fff;
  flex-shrink: 0; margin-right: 12px;
}
.stat-info { flex: 1; }
.stat-value { font-size: 22px; font-weight: 700; line-height: 1.2; color: #303133; }
.stat-label { font-size: 12px; color: #909399; margin-top: 2px; }
.stat-total .stat-icon { background: linear-gradient(135deg, #667eea, #764ba2); }
.stat-expiring .stat-icon { background: linear-gradient(135deg, #f093fb, #f5576c); }
.stat-renewed .stat-icon { background: linear-gradient(135deg, #4facfe, #00f2fe); }
.stat-lost .stat-icon { background: linear-gradient(135deg, #fa709a, #fee140); }
.stat-rate .stat-icon { background: linear-gradient(135deg, #43e97b, #38f9d7); }
.stat-amount .stat-icon { background: linear-gradient(135deg, #fa709a, #fee140); }

/* ====== 主内容布局 ====== */
.main-content { display: flex; gap: 12px; }
.left-area { flex: 1; min-width: 0; }

/* ====== 搜索栏 ====== */
.search-bar { margin-bottom: 12px; }
.search-bar .el-tabs { margin-bottom: 10px; }
.search-controls { display: flex; gap: 8px; flex-wrap: wrap; align-items: center; }

/* ====== 时间轴 ====== */
.timeline-section { margin-bottom: 12px; padding: 10px; background: #fafafa; border-radius: 6px; }
.timeline-item-content { cursor: pointer; }
.timeline-item-content:hover { color: #409eff; }
.timeline-amount { float: right; color: #67c23a; font-weight: 600; }

/* ====== 流失分析面板 ====== */
.lost-analysis-panel { margin-bottom: 12px; }
.pie-chart-container { display: flex; gap: 20px; align-items: center; justify-content: center; padding: 8px 0; }
.pie-chart {
  width: 150px; height: 150px; border-radius: 50%;
  position: relative; overflow: hidden;
  background: conic-gradient(
    #F56C6C 0deg, #E6A23C 72deg, #409EFF 144deg, #67C23A 216deg, #909399 288deg, #F56C6C 360deg
  );
}
.pie-center {
  position: absolute; top: 50%; left: 50%;
  transform: translate(-50%, -50%);
  width: 70px; height: 70px; border-radius: 50%; background: #fff;
}
.pie-legend { display: flex; flex-direction: column; gap: 6px; }
.legend-item { display: flex; align-items: center; gap: 6px; font-size: 12px; }
.legend-color { width: 12px; height: 12px; border-radius: 3px; flex-shrink: 0; }

/* ====== 挽回建议 ====== */
.recovery-suggestions { display: flex; flex-direction: column; gap: 10px; }
.suggestion-item p { margin: 4px 0 0; font-size: 12px; color: #606266; line-height: 1.6; }

/* ====== 漏斗图 ====== */
.funnel-panel { margin-bottom: 12px; }
.funnel-container { display: flex; flex-direction: column; align-items: center; gap: 3px; padding: 12px 0; }
.funnel-stage {
  text-align: center;
  padding: 10px 16px;
  color: #fff;
  font-weight: 600;
  position: relative;
  transition: all 0.3s;
  clip-path: polygon(3% 0%, 97% 0%, 100% 100%, 0% 100%);
  max-width: 500px;
  margin: 0 auto;
}
.funnel-stage:hover { transform: scaleX(1.02); filter: brightness(1.1); }
.funnel-stage-0 { background: linear-gradient(135deg, #667eea, #764ba2); }
.funnel-stage-1 { background: linear-gradient(135deg, #36d1dc, #5b86e5); }
.funnel-stage-2 { background: linear-gradient(135deg, #f093fb, #f5576c); }
.funnel-stage-3 { background: linear-gradient(135deg, #4facfe, #00f2fe); }
.funnel-stage-4 { background: linear-gradient(135deg, #43e97b, #38f9d7); }
.funnel-content { display: flex; justify-content: space-around; align-items: center; width: 100%; gap: 12px; }
.funnel-name { font-size: 13px; }
.funnel-count { font-size: 18px; font-weight: 800; }
.funnel-percent { font-size: 12px; opacity: 0.9; }
.funnel-arrow { font-size: 11px; color: #909399; margin-top: 2px; }

/* ====== 表格增强 ====== */
.days-left { font-weight: 600; font-size: 13px; }
.days-critical { color: #f56c6c; }
.days-warning { color: #e6a23c; }
.days-caution { color: #409eff; }
.days-overdue { color: #f56c6c; font-weight: 700; }
@keyframes blink-red {
  0%, 100% { opacity: 1; }
  50% { opacity: 0.3; }
}

/* ====== 批量对话框 ====== */
.batch-preview { margin-top: 16px; }
.batch-preview h4 { margin-bottom: 8px; color: #606266; }

/* ====== 字段配置对话框样式 ====== */
.field-config-desc { margin-bottom: 10px; }
.dialog-footer { display: flex; justify-content: flex-end; gap: 10px; }

/* ====== 响应式 ====== */
@media (max-width: 1200px) {
  .stats-panel { grid-template-columns: repeat(2, 1fr); }
}
@media (max-width: 768px) {
  .stats-panel { grid-template-columns: 1fr; }
  .search-controls { flex-direction: column; align-items: stretch; }
}
</style>
