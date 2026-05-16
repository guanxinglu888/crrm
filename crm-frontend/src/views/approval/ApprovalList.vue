<template>
  <div class="approval-container">
    <!-- 新审批到达通知条 -->
    <transition name="slide-down">
      <div v-if="showNotice" class="notice-bar" @click="showNotice = false">
        <el-icon class="notice-icon"><Bell /></el-icon>
        <span>您有 {{ stats.pending }} 条新的待审批申请</span>
        <el-icon class="notice-close"><Close /></el-icon>
      </div>
    </transition>

    <!-- 顶部统计面板 -->
    <div class="stats-panel">
      <el-card class="stat-card pending-card" shadow="hover" @click="activeTab = 'pending'">
        <div class="stat-content">
          <div class="stat-info">
            <div class="stat-value pulse-text">{{ stats.pending }}</div>
            <div class="stat-label">待审批</div>
          </div>
          <div class="stat-icon pending-icon">
            <el-icon :size="32"><Clock /></el-icon>
          </div>
        </div>
        <div class="stat-footer">需要您处理</div>
      </el-card>

      <el-card class="stat-card approved-card" shadow="hover" @click="activeTab = 'approved'">
        <div class="stat-content">
          <div class="stat-info">
            <div class="stat-value">{{ stats.approved }}</div>
            <div class="stat-label">已通过</div>
          </div>
          <div class="stat-icon approved-icon">
            <el-icon :size="32"><CircleCheck /></el-icon>
          </div>
        </div>
        <div class="stat-footer">本月通过数</div>
      </el-card>

      <el-card class="stat-card rejected-card" shadow="hover" @click="activeTab = 'rejected'">
        <div class="stat-content">
          <div class="stat-info">
            <div class="stat-value">{{ stats.rejected }}</div>
            <div class="stat-label">已驳回</div>
          </div>
          <div class="stat-icon rejected-icon">
            <el-icon :size="32"><CircleClose /></el-icon>
          </div>
        </div>
        <div class="stat-footer">本月驳回数</div>
      </el-card>

      <el-card class="stat-card mine-card" shadow="hover" @click="activeTab = 'mine'">
        <div class="stat-content">
          <div class="stat-info">
            <div class="stat-value">{{ stats.mine }}</div>
            <div class="stat-label">我发起的</div>
          </div>
          <div class="stat-icon mine-icon">
            <el-icon :size="32"><Document /></el-icon>
          </div>
        </div>
        <div class="stat-footer">进行中的申请</div>
      </el-card>
    </div>

    <!-- 主内容区 -->
    <el-card class="main-card" shadow="never">
      <!-- 工具栏 -->
      <template #header>
        <div class="toolbar">
          <div class="toolbar-left">
            <span class="page-title">审批管理中心</span>
            <el-badge :value="stats.pending" :hidden="stats.pending === 0" class="pending-badge">
              <el-button type="primary" plain size="small" @click="activeTab = 'pending'">
                <el-icon><Bell /></el-icon>
                待处理
              </el-button>
            </el-badge>
          </div>
          <div class="toolbar-right">
            <el-dropdown trigger="click" @command="handleNewRequest">
              <el-button type="primary">
                <el-icon><Plus /></el-icon>
                新建申请
                <el-icon class="el-icon--right"><ArrowDown /></el-icon>
              </el-button>
              <template #dropdown>
                <el-dropdown-menu>
                  <el-dropdown-item command="contract">
                    <el-icon><Document /></el-icon>
                    合同审批申请
                  </el-dropdown-item>
                  <el-dropdown-item command="quotation">
                    <el-icon><Tickets /></el-icon>
                    报价审批申请
                  </el-dropdown-item>
                  <el-dropdown-item command="payment">
                    <el-icon><Wallet /></el-icon>
                    付款审批申请
                  </el-dropdown-item>
                  <el-dropdown-item command="general">
                    <el-icon><EditPen /></el-icon>
                    通用审批申请
                  </el-dropdown-item>
                </el-dropdown-menu>
              </template>
            </el-dropdown>
            <el-button @click="refreshData" :loading="loading">
              <el-icon><Refresh /></el-icon>
              刷新
            </el-button>
          </div>
        </div>
      </template>

      <!-- Tab页签 -->
      <el-tabs v-model="activeTab" @tab-change="handleTabChange">
        <el-tab-pane name="pending">
          <template #label>
            <span class="tab-label">
              待我审批
              <el-badge v-if="stats.pending > 0" :value="stats.pending" class="tab-badge" />
            </span>
          </template>
        </el-tab-pane>
        <el-tab-pane label="我发起的" name="mine" />
        <el-tab-pane label="已审批" name="processed" />
        <el-tab-pane v-if="isAdmin" label="全部" name="all" />
      </el-tabs>

      <!-- 搜索和筛选 -->
      <div class="filter-bar">
        <el-input
          v-model="searchKeyword"
          placeholder="搜索编号/申请人/标题"
          clearable
          style="width: 240px"
          @keyup.enter="handleSearch"
        >
          <template #prefix>
            <el-icon><Search /></el-icon>
          </template>
        </el-input>
        <el-select v-model="filterType" placeholder="审批类型" clearable style="width: 140px" @change="handleSearch">
          <el-option label="合同审批" value="contract" />
          <el-option label="报价审批" value="quotation" />
          <el-option label="付款审批" value="payment" />
          <el-option label="请假审批" value="leave" />
          <el-option label="报销审批" value="reimburse" />
          <el-option label="通用审批" value="general" />
        </el-select>
        <el-select v-model="filterUrgency" placeholder="紧急程度" clearable style="width: 120px" @change="handleSearch">
          <el-option label="普通" value="normal" />
          <el-option label="重要" value="important" />
          <el-option label="紧急" value="urgent" />
        </el-select>
        <el-button type="primary" @click="handleSearch">搜索</el-button>
        <el-button @click="resetFilter">重置</el-button>
      </div>

      <!-- R6: 增强版批量操作栏 -->
      <div v-if="selectedRows.length > 0" class="batch-bar-enhanced">
        <div class="batch-bar-left">
          <span class="batch-info">已选 <strong>{{ selectedRows.length }}</strong> 项</span>
          <el-divider direction="vertical" />
          <div class="batch-summary">
            <span class="batch-sum-item" v-if="selectedTotalAmount > 0">
              总金额: <strong class="sum-amount">¥{{ formatAmount(selectedTotalAmount) }}</strong>
            </span>
            <span class="batch-sum-item">
              紧急: <el-tag size="small" type="danger" effect="plain">{{ selectedUrgentCount }}</el-tag>
            </span>
            <span class="batch-sum-item">
              普通: <el-tag size="small" effect="plain">{{ selectedNormalCount }}</el-tag>
            </span>
          </div>
        </div>
        <div class="batch-bar-right">
          <el-dropdown trigger="click" @command="handleBatchCommand">
            <el-button type="success" size="small">
              <el-icon><Select /></el-icon>
              批量通过
              <el-icon class="el-icon--right"><ArrowDown /></el-icon>
            </el-button>
            <template #dropdown>
              <el-dropdown-menu>
                <el-dropdown-item command="approve-all">全部通过 ({{ selectedRows.length }}项)</el-dropdown-item>
                <el-dropdown-item command="approve-urgent" :disabled="selectedUrgentCount === 0">仅紧急项 ({{ selectedUrgentCount }}项)</el-dropdown-item>
                <el-dropdown-item command="approve-normal" :disabled="selectedNormalCount === 0">仅普通项 ({{ selectedNormalCount }}项)</el-dropdown-item>
              </el-dropdown-menu>
            </template>
          </el-dropdown>
          <el-dropdown trigger="click" @command="handleBatchRejectCommand">
            <el-button type="danger" size="small">
              <el-icon><CloseBold /></el-icon>
              批量驳回
              <el-icon class="el-icon--right"><ArrowDown /></el-icon>
            </el-button>
            <template #dropdown>
              <el-dropdown-menu>
                <el-dropdown-item command="reject-all">全部驳回 ({{ selectedRows.length }}项)</el-dropdown-item>
                <el-dropdown-item command="reject-with-reason" :disabled="selectedRows.length === 0">带原因驳回...</el-dropdown-item>
              </el-dropdown-menu>
            </template>
          </el-dropdown>
          <el-button size="small" @click="selectedRows = []">取消选择</el-button>
        </div>
      </div>

      <!-- 审批列表 -->
      <el-table
        ref="tableRef"
        :data="tableData"
        v-loading="loading"
        stripe
        border
        style="width: 100%"
        @selection-change="handleSelectionChange"
        @row-click="handleRowClick"
      >
        <el-table-column v-if="activeTab === 'pending'" type="selection" width="45" align="center" />
        <el-table-column prop="id" label="编号" width="80" align="center">
          <template #default="{ row }">
            <span class="id-link" @click.stop="openDrawer(row)">#{{ row.id }}</span>
          </template>
        </el-table-column>
        <el-table-column prop="applicant_name" label="申请人" width="100" />
        <el-table-column prop="request_type" label="类型" width="110" align="center">
          <template #default="{ row }">
            <el-tag :type="getTypeTagType(row.request_type)" effect="dark" size="small">
              {{ getTypeLabel(row.request_type) }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="title" label="标题" min-width="180" show-overflow-tooltip />
        <el-table-column prop="amount" label="金额" width="120" align="right">
          <template #default="{ row }">
            <span v-if="row.amount" class="amount-text">¥{{ formatAmount(row.amount) }}</span>
            <span v-else class="text-muted">-</span>
          </template>
        </el-table-column>
        <el-table-column prop="create_time" label="申请时间" width="160" sortable />
        <el-table-column label="当前节点" width="150">
          <template #default="{ row }">
            <span class="node-text">{{ row.current_node || '-' }}</span>
          </template>
        </el-table-column>
        <el-table-column prop="urgency" label="紧急程度" width="100" align="center">
          <template #default="{ row }">
            <el-tag
              :type="getUrgencyType(row.urgency)"
              :class="{ 'urgent-flash': row.urgency === 'urgent' }"
              size="small"
            >
              {{ getUrgencyLabel(row.urgency) }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="status" label="状态" width="100" align="center">
          <template #default="{ row }">
            <el-tag :type="getStatusType(row.status)" effect="dark" size="small">
              {{ getStatusLabel(row.status) }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column label="超时提醒" width="90" align="center">
          <template #default="{ row }">
            <el-tag v-if="isOverdue(row)" type="warning" size="small" effect="dark">
              超时
            </el-tag>
            <span v-else class="text-muted">-</span>
          </template>
        </el-table-column>
        <el-table-column label="操作" width="220" fixed="right" align="center">
          <template #default="{ row }">
            <div class="action-btns">
              <el-tooltip content="查看详情" placement="top">
                <el-button type="primary" link size="small" @click.stop="openDrawer(row)">
                  <el-icon><View /></el-icon>
                </el-button>
              </el-tooltip>
              <template v-if="activeTab === 'pending' && row.status === 0">
                <el-tooltip content="快速通过" placement="top">
                  <el-button type="success" link size="small" @click.stop="quickApprove(row)">
                    <el-icon><CircleCheck /></el-icon>
                  </el-button>
                </el-tooltip>
                <el-tooltip content="快速驳回" placement="top">
                  <el-button type="danger" link size="small" @click.stop="quickReject(row)">
                    <el-icon><CircleClose /></el-icon>
                  </el-button>
                </el-tooltip>
              </template>
              <template v-if="activeTab === 'mine' && row.status === 0">
                <el-button type="warning" link size="small" @click.stop="withdrawRequest(row)">撤回</el-button>
              </template>
            </div>
          </template>
        </el-table-column>
      </el-table>

      <!-- 分页 -->
      <div class="pagination-wrap">
        <el-pagination
          v-model:current-page="currentPage"
          v-model:page-size="pageSize"
          :page-sizes="[10, 20, 50, 100]"
          :total="total"
          layout="total, sizes, prev, pager, next, jumper"
          background
          @size-change="handleSizeChange"
          @current-change="handlePageChange"
        />
      </div>
    </el-card>

    <!-- 统计图表区域 -->
    <div class="chart-panel">
      <el-row :gutter="16">
        <el-col :span="12">
          <el-card shadow="hover" class="chart-card">
            <template #header>
              <div class="chart-header">
                <span>近7天审批趋势</span>
                <span class="chart-subtitle">单位：件</span>
              </div>
            </template>
            <div class="bar-chart">
              <div class="bar-chart-inner">
                <div v-for="(item, index) in trendData" :key="index" class="bar-item">
                  <div class="bar-wrapper">
                    <div
                      class="bar-fill"
                      :style="{ height: getBarHeight(item.value) + '%' }"
                    >
                      <span class="bar-value">{{ item.value }}</span>
                    </div>
                  </div>
                  <span class="bar-label">{{ item.label }}</span>
                </div>
              </div>
            </div>
          </el-card>
        </el-col>
        <el-col :span="12">
          <el-card shadow="hover" class="chart-card">
            <template #header>
              <div class="chart-header">
                <span>审批类型分布</span>
              </div>
            </template>
            <div class="pie-chart-area">
              <div class="pie-chart" :style="{ background: pieGradient }"></div>
              <div class="pie-legend">
                <div v-for="(item, index) in typeDistribution" :key="index" class="legend-item">
                  <span class="legend-color" :style="{ background: chartColors[index] }"></span>
                  <span class="legend-label">{{ item.label }}</span>
                  <span class="legend-value">{{ item.value }}件</span>
                </div>
              </div>
            </div>
          </el-card>
        </el-col>
      </el-row>
      <el-row :gutter="16" style="margin-top: 16px;">
        <el-col :span="12">
          <el-card shadow="hover" class="chart-card">
            <template #header>
              <span>平均审批时长</span>
            </template>
            <div class="stat-display">
              <div class="stat-big-num">{{ avgDuration }}<span class="stat-unit">小时</span></div>
              <div class="stat-desc">较上月 <span :class="durationTrend > 0 ? 'trend-up' : 'trend-down'">
                {{ durationTrend > 0 ? '+' : '' }}{{ durationTrend }}%
              </span></div>
            </div>
          </el-card>
        </el-col>
        <el-col :span="12">
          <el-card shadow="hover" class="chart-card">
            <template #header>
              <span>个人审批效率评分</span>
            </template>
            <div class="efficiency-score">
              <el-progress
                type="dashboard"
                :percentage="efficiencyScore"
                :color="scoreColor"
                :width="120"
              >
                <template #default="{ percentage }">
                  <span class="score-text">{{ percentage }}分</span>
                </template>
              </el-progress>
              <div class="score-level">{{ scoreLevel }}</div>
            </div>
          </el-card>
        </el-col>
      </el-row>
    </div>

    <!-- 审批详情侧边抽屉 -->
    <el-drawer
      v-model="drawerVisible"
      :title="'审批详情 #' + (detailData?.id || '')"
      direction="rtl"
      size="640px"
      destroy-on-close
    >
      <template v-if="detailData">
        <!-- 基本信息 -->
        <div class="drawer-section">
          <h4 class="section-title">基本信息</h4>
          <el-descriptions :column="2" border size="small">
            <el-descriptions-item label="申请人">{{ detailData.applicant_name }}</el-descriptions-item>
            <el-descriptions-item label="部门">{{ detailData.department || '-' }}</el-descriptions-item>
            <el-descriptions-item label="审批类型">
              <el-tag :type="getTypeTagType(detailData.request_type)" effect="dark" size="small">
                {{ getTypeLabel(detailData.request_type) }}
              </el-tag>
            </el-descriptions-item>
            <el-descriptions-item label="金额">
              <span v-if="detailData.amount" class="amount-highlight">¥{{ formatAmount(detailData.amount) }}</span>
              <span v-else>-</span>
            </el-descriptions-item>
            <el-descriptions-item label="申请时间">{{ detailData.create_time }}</el-descriptions-item>
            <el-descriptions-item label="状态">
              <el-tag :type="getStatusType(detailData.status)" effect="dark" size="small">
                {{ getStatusLabel(detailData.status) }}
              </el-tag>
            </el-descriptions-item>
            <el-descriptions-item label="紧急程度">
              <el-tag :type="getUrgencyType(detailData.urgency)" size="small">
                {{ getUrgencyLabel(detailData.urgency) }}
              </el-tag>
            </el-descriptions-item>
            <el-descriptions-item label="当前节点">{{ detailData.current_node || '-' }}</el-descriptions-item>
          </el-descriptions>
        </div>

        <!-- 审批内容区（根据类型动态显示） -->
        <div class="drawer-section">
          <h4 class="section-title">审批内容</h4>
          <div v-if="detailData.request_type === 'contract'" class="content-block">
            <div class="content-item">
              <span class="content-label">合同名称：</span>
              <span>{{ detailData.content?.contract_name || detailData.title }}</span>
            </div>
            <div class="content-item">
              <span class="content-label">合同对方：</span>
              <span>{{ detailData.content?.counterparty || '-' }}</span>
            </div>
            <div class="content-item">
              <span class="content-label">合同金额：</span>
              <span class="amount-highlight">¥{{ formatAmount(detailData.content?.contract_amount || detailData.amount) }}</span>
            </div>
            <div class="content-item">
              <span class="content-label">合同期限：</span>
              <span>{{ detailData.content?.start_date || '' }} ~ {{ detailData.content?.end_date || '' }}</span>
            </div>
            <div class="content-item full-width">
              <span class="content-label">条款摘要：</span>
              <p class="content-text">{{ detailData.content?.terms_summary || '暂无' }}</p>
            </div>
          </div>
          <div v-else-if="detailData.request_type === 'quotation'" class="content-block">
            <div class="content-item">
              <span class="content-label">客户名称：</span>
              <span>{{ detailData.content?.customer_name || '-' }}</span>
            </div>
            <div class="content-item">
              <span class="content-label">报价金额：</span>
              <span class="amount-highlight">¥{{ formatAmount(detailData.content?.quote_amount || detailData.amount) }}</span>
            </div>
            <div class="content-item">
              <span class="content-label">成本估算：</span>
              <span>¥{{ formatAmount(detailData.content?.cost_estimate || 0) }}</span>
            </div>
            <div class="content-item">
              <span class="content-label">预计利润率：</span>
              <span :class="getProfitClass(detailData.content?.profit_rate)">
                {{ detailData.content?.profit_rate || 0 }}%
              </span>
            </div>
            <div class="content-item full-width">
              <span class="content-label">利润分析：</span>
              <p class="content-text">{{ detailData.content?.profit_analysis || '暂无' }}</p>
            </div>
          </div>
          <div v-else-if="detailData.request_type === 'payment'" class="content-block">
            <div class="content-item">
              <span class="content-label">付款金额：</span>
              <span class="amount-highlight">¥{{ formatAmount(detailData.amount) }}</span>
            </div>
            <div class="content-item">
              <span class="content-label">收款方：</span>
              <span>{{ detailData.content?.payee || '-' }}</span>
            </div>
            <div class="content-item">
              <span class="content-label">关联合同：</span>
              <span>{{ detailData.content?.related_contract || '-' }}</span>
            </div>
            <div class="content-item">
              <span class="content-label">付款方式：</span>
              <span>{{ detailData.content?.payment_method || '-' }}</span>
            </div>
            <div class="content-item">
              <span class="content-label">计划付款日期：</span>
              <span>{{ detailData.content?.payment_date || '-' }}</span>
            </div>
          </div>
          <div v-else class="content-block">
            <div class="content-item full-width">
              <span class="content-label">申请事由：</span>
              <p class="content-text">{{ detailData.content?.reason || detailData.remark || '暂无' }}</p>
            </div>
          </div>

          <!-- 附件列表 -->
          <div v-if="detailData.attachments && detailData.attachments.length > 0" class="attachment-list">
            <h5 class="sub-title">相关附件</h5>
            <div v-for="(file, idx) in detailData.attachments" :key="idx" class="attachment-item">
              <el-icon><Paperclip /></el-icon>
              <span class="file-name">{{ file.name }}</span>
              <span class="file-size">{{ formatFileSize(file.size) }}</span>
            </div>
          </div>
        </div>

        <!-- R6: 上下文关联信息面板 -->
        <div v-if="detailData && showContextPanel" class="drawer-section context-panel">
          <div class="context-header">
            <h4 class="section-title">📎 关联信息</h4>
            <el-button text size="small" @click="showContextPanel = false">收起</el-button>
          </div>

          <!-- 关联客户摘要 -->
          <div v-if="contextData.customer" class="context-card">
            <div class="context-card-header">
              <el-icon color="#6366f1"><User /></el-icon>
              <span class="context-card-title">关联客户</span>
              <el-button type="primary" link size="small" @click="$router.push('/customer/' + contextData.customer.id)">查看详情 →</el-button>
            </div>
            <div class="context-card-body">
              <div class="context-info-grid">
                <div class="context-info-item">
                  <span class="ctx-label">公司名称</span>
                  <span class="ctx-value">{{ contextData.customer.company_name || contextData.customer.name || '-' }}</span>
                </div>
                <div class="context-info-item">
                  <span class="ctx-label">联系人</span>
                  <span class="ctx-value">{{ contextData.customer.contact_name || '-' }}</span>
                </div>
                <div class="context-info-item">
                  <span class="ctx-label">联系电话</span>
                  <span class="ctx-value">{{ contextData.customer.phone || '-' }}</span>
                </div>
                <div class="context-info-item">
                  <span class="ctx-label">客户等级</span>
                  <el-tag size="small" :type="getCustomerLevelType(contextData.customer.level)">{{ contextData.customer.level || '普通' }}</el-tag>
                </div>
              </div>
              <!-- 客户统计 -->
              <div class="customer-mini-stats">
                <div class="mini-stat"><span class="ms-label">商机数</span><strong>{{ contextData.customer.opportunity_count || 0 }}</strong></div>
                <div class="mini-stat"><span class="ms-label">合同数</span><strong>{{ contextData.customer.contract_count || 0 }}</strong></div>
                <div class="mini-stat"><span class="ms-label">总金额</span><strong>¥{{ formatAmount(contextData.customer.total_amount || 0) }}</strong></div>
                <div class="mini-stat"><span class="ms-label">未回款</span><strong>¥{{ formatAmount(contextData.customer.unpaid_amount || 0) }}</strong></div>
              </div>
            </div>
          </div>

          <!-- 关联合同/报价摘要 -->
          <div v-if="contextData.relatedContract" class="context-card">
            <div class="context-card-header">
              <el-icon color="#10b981"><Notebook /></el-icon>
              <span class="context-card-title">关联合同</span>
              <el-button type="primary" link size="small" @click="$router.push('/contract/' + contextData.relatedContract.id)">查看详情 →</el-button>
            </div>
            <div class="context-card-body">
              <div class="context-info-grid">
                <div class="context-info-item">
                  <span class="ctx-label">合同名称</span>
                  <span class="ctx-value">{{ contextData.relatedContract.name || contextData.relatedContract.title || '-' }}</span>
                </div>
                <div class="context-info-item">
                  <span class="ctx-label">合同金额</span>
                  <span class="ctx-value amount-text">¥{{ formatAmount(contextData.relatedContract.amount) }}</span>
                </div>
                <div class="context-info-item">
                  <span class="ctx-label">签约日期</span>
                  <span class="ctx-value">{{ contextData.relatedContract.sign_date || '-' }}</span>
                </div>
                <div class="context-info-item">
                  <span class="ctx-label">合同状态</span>
                  <el-tag size="small" :type="getContractStatusType(contextData.relatedContract.status)">{{ contextData.relatedContract.status || '-' }}</el-tag>
                </div>
              </div>
            </div>
          </div>

          <!-- 历史同类审批参考 -->
          <div v-if="similarApprovals.length > 0" class="context-card">
            <div class="context-card-header">
              <el-icon color="#f59e0b"><Clock /></el-icon>
              <span class="context-card-title">历史同类审批</span>
              <el-tag size="small" type="info">近30天 {{ similarApprovals.length }} 条</el-tag>
            </div>
            <div class="similar-list">
              <div v-for="(item, idx) in similarApprovals.slice(0, 3)" :key="idx" class="similar-item">
                <div class="similar-main">
                  <el-tag size="small" :type="item.status === 2 ? 'success' : item.status === 3 ? 'danger' : 'info'">{{ item.status === 2 ? '通过' : item.status === 3 ? '驳回' : '处理中' }}</el-tag>
                  <span class="similar-title">#{{ item.id }} {{ item.title }}</span>
                </div>
                <div class="similar-meta">
                  <span>{{ item.applicant_name }}</span>
                  <span>{{ formatDate(item.create_time) }}</span>
                  <span v-if="item.amount">¥{{ formatAmount(item.amount) }}</span>
                </div>
              </div>
            </div>
          </div>

          <!-- 风险提示 -->
          <div v-if="approvalRisks.length > 0" class="context-card risk-context-card">
            <div class="context-card-header">
              <el-icon color="#ef4444"><Warning /></el-icon>
              <span class="context-card-title">⚠️ 风险提示</span>
            </div>
            <div class="risk-tips-list">
              <div v-for="(risk, idx) in approvalRisks" :key="idx" class="risk-tip-item" :class="risk.level">
                <span class="risk-tip-dot"></span>
                <span class="risk-tip-text">{{ risk.message }}</span>
              </div>
            </div>
          </div>
        </div>

        <!-- 审批流程图 -->
        <div class="drawer-section">
          <h4 class="section-title">审批流程</h4>
          <el-steps
            direction="vertical"
            :active="currentStepIndex"
            finish-status="success"
            process-status="process"
            align-center
          >
            <el-step
              v-for="(node, index) in (detailData.nodes || [])"
              :key="index"
              :title="node.node_name"
              :description="getNodeDescription(node)"
            >
              <template #icon>
                <div :class="getStepIconClass(node, index)">
                  <el-icon v-if="node.status === 1"><Select /></el-icon>
                  <el-icon v-else-if="node.status === 2"><CloseBold /></el-icon>
                  <el-icon v-else-if="index === currentStepIndex" class="step-current-icon"><Clock /></el-icon>
                  <span v-else class="step-wait-num">{{ index + 1 }}</span>
                </div>
              </template>
            </el-step>
          </el-steps>
        </div>

        <!-- 审批操作区（仅待审批且是当前节点时显示） -->
        <div v-if="canApprove" class="drawer-section action-section">
          <h4 class="section-title">审批操作</h4>
          <div class="action-form">
            <el-form :model="approveForm" label-position="top" size="default">
              <el-form-item label="审批意见">
                <el-input
                  v-model="approveForm.comment"
                  type="textarea"
                  :rows="3"
                  placeholder="请输入审批意见（选填）"
                />
              </el-form-item>
            </el-form>
            <!-- R6: 快捷回复模板 -->
            <div v-if="canApprove" class="reply-template-section">
              <div class="template-trigger" @click="showTemplatePicker = !showTemplatePicker">
                <el-icon><ChatDotRound /></el-icon>
                <span>快捷回复模板</span>
                <el-icon :class="{ 'template-arrow-open': showTemplatePicker }"><ArrowDown /></el-icon>
              </div>
              <transition name="el-zoom-in-top">
                <div v-show="showTemplatePicker" class="template-picker">
                  <div class="template-tabs">
                    <span
                      v-for="cat in templateCategories"
                      :key="cat.key"
                      class="template-tab"
                      :class="{ active: activeTemplateCat === cat.key }"
                      @click="activeTemplateCat = cat.key"
                    >{{ cat.label }}</span>
                  </div>
                  <div class="template-list">
                    <div
                      v-for="tpl in filteredTemplates"
                      :key="tpl.id"
                      class="template-item"
                      @click="applyTemplate(tpl)"
                    >
                      <span class="tpl-name">{{ tpl.name }}</span>
                      <span class="tpl-preview">{{ tpl.content.substring(0, 40) }}...</span>
                    </div>
                  </div>
                  <div class="template-footer">
                    <el-button text size="small" @click="showCustomTemplate = true">+ 自定义模板</el-button>
                  </div>
                </div>
              </transition>
            </div>
            <div class="action-buttons">
              <el-button type="success" @click="submitApprove" :loading="approving">
                <el-icon><CircleCheck /></el-icon>
                通过
              </el-button>
              <el-button type="danger" @click="showRejectDialog = true">
                <el-icon><CircleClose /></el-icon>
                驳回
              </el-button>
              <el-button type="warning" @click="showTransferDialog = true">
                <el-icon><Promotion /></el-icon>
                转交
              </el-button>
              <el-button type="info" @click="showAddSignDialog = true">
                <el-icon><Plus /></el-icon>
                加签
              </el-button>
            </div>
          </div>
        </div>
      </template>
    </el-drawer>

    <!-- 驳回原因对话框 -->
    <el-dialog v-model="showRejectDialog" title="驳回审批" width="480px" destroy-on-close>
      <el-form :model="rejectForm" label-position="top">
        <el-form-item label="驳回原因">
          <el-select v-model="rejectForm.reason" placeholder="选择或输入驳回原因" filterable allow-create>
            <el-option label="资料不完整" value="资料不完整" />
            <el-option label="金额超出预算" value="金额超出预算" />
            <el-option label="不符合公司政策" value="不符合公司政策" />
            <el-option label="流程不规范" value="流程不规范" />
            <el-option label="其他原因" value="其他原因" />
          </el-select>
        </el-form-item>
        <el-form-item label="详细说明">
          <el-input v-model="rejectForm.detail" type="textarea" :rows="3" placeholder="请详细说明驳回原因" />
        </el-form-item>
        <!-- R6: 驳回快捷原因模板 -->
        <div class="reply-template-section">
          <div class="template-trigger" @click="showRejectTemplatePicker = !showRejectTemplatePicker">
            <el-icon><ChatDotRound /></el-icon>
            <span>常用驳回理由</span>
            <el-icon :class="{ 'template-arrow-open': showRejectTemplatePicker }"><ArrowDown /></el-icon>
          </div>
          <transition name="el-zoom-in-top">
            <div v-show="showRejectTemplatePicker" class="template-picker reject-picker">
              <div v-for="rt in rejectTemplates" :key="rt.value" class="template-item" @click="applyRejectTemplate(rt)">
                <span class="tpl-name">{{ rt.label }}</span>
                <span class="tpl-preview">{{ rt.detail?.substring(0, 35) || '点击应用' }}</span>
              </div>
            </div>
          </transition>
        </div>
      </el-form>
      <template #footer>
        <el-button @click="showRejectDialog = false">取消</el-button>
        <el-button type="danger" @click="submitReject" :loading="approving">确认驳回</el-button>
      </template>
    </el-dialog>

    <!-- 转交对话框 -->
    <el-dialog v-model="showTransferDialog" title="转交审批" width="420px" destroy-on-close>
      <el-form label-position="top">
        <el-form-item label="选择转交人">
          <el-select v-model="transferUserId" placeholder="请选择转交人" filterable style="width: 100%">
            <el-option
              v-for="user in userList"
              :key="user.id"
              :label="user.real_name || user.username"
              :value="user.id"
            >
              <span>{{ user.real_name || user.username }}</span>
              <span style="color: #999; float: right; font-size: 12px;">{{ user.department || '' }}</span>
            </el-option>
          </el-select>
        </el-form-item>
        <el-form-item label="转交说明">
          <el-input v-model="transferRemark" type="textarea" :rows="2" placeholder="请输入转交说明" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="showTransferDialog = false">取消</el-button>
        <el-button type="warning" @click="submitTransfer" :loading="approving">确认转交</el-button>
      </template>
    </el-dialog>

    <!-- 加签对话框 -->
    <el-dialog v-model="showAddSignDialog" title="加签审批" width="460px" destroy-on-close>
      <el-form label-position="top">
        <el-form-item label="加签类型">
          <el-radio-group v-model="addSignType">
            <el-radio value="and">会签（需所有人同意）</el-radio>
            <el-radio value="or">或签（任一人同意即可）</el-radio>
          </el-radio-group>
        </el-form-item>
        <el-form-item label="选择加签人">
          <el-select v-model="addSignUserIds" multiple filterable placeholder="请选择加签人" style="width: 100%">
            <el-option
              v-for="user in userList"
              :key="user.id"
              :label="user.real_name || user.username"
              :value="user.id"
            />
          </el-select>
        </el-form-item>
        <el-form-item label="加签说明">
          <el-input v-model="addSignRemark" type="textarea" :rows="2" placeholder="请输入加签说明" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="showAddSignDialog = false">取消</el-button>
        <el-button type="info" @click="submitAddSign" :loading="approving">确认加签</el-button>
      </template>
    </el-dialog>

    <!-- 新建申请对话框 -->
    <el-dialog v-model="showCreateDialog" :title="createDialogTitle" width="640px" destroy-on-close>
      <el-form :model="createForm" :rules="createRules" ref="createFormRef" label-width="110px">
        <el-form-item label="申请标题" prop="title">
          <el-input v-model="createForm.title" placeholder="请输入申请标题" />
        </el-form-item>
        <el-form-item label="紧急程度">
          <el-radio-group v-model="createForm.urgency">
            <el-radio value="normal">普通</el-radio>
            <el-radio value="important">重要</el-radio>
            <el-radio value="urgent">紧急</el-radio>
          </el-radio-group>
        </el-form-item>
        <el-form-item v-if="createForm.type === 'contract'" label="合同对方">
          <el-input v-model="createForm.counterparty" placeholder="请输入合同对方名称" />
        </el-form-item>
        <el-form-item v-if="createForm.type === 'contract' || createForm.type === 'quotation' || createForm.type === 'payment'" label="金额">
          <el-input-number v-model="createForm.amount" :min="0" :precision="2" controls-position="right" style="width: 100%" />
        </el-form-item>
        <el-form-item v-if="createForm.type === 'quotation'" label="客户名称">
          <el-input v-model="createForm.customer_name" placeholder="请输入客户名称" />
        </el-form-item>
        <el-form-item v-if="createForm.type === 'payment'" label="收款方">
          <el-input v-model="createForm.payee" placeholder="请输入收款方" />
        </el-form-item>
        <el-form-item label="申请事由" prop="content">
          <el-input v-model="createForm.content" type="textarea" :rows="4" placeholder="请详细描述申请事由" />
        </el-form-item>
        <el-form-item label="附件上传">
          <el-upload
            action="#"
            auto-upload="false"
            :on-change="handleFileChange"
            :file-list="uploadFileList"
            multiple
          >
            <el-button type="primary" plain>选择文件</el-button>
            <template #tip>
              <div class="el-upload__tip">支持上传多个文件，单文件不超过10MB</div>
            </template>
          </el-upload>
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="showCreateDialog = false">取消</el-button>
        <el-button type="primary" @click="submitCreate" :loading="creating">提交申请</el-button>
      </template>
    </el-dialog>

    <!-- 快速审批确认框 -->
    <el-dialog v-model="showQuickConfirm" :title="quickActionTitle" width="400px" destroy-on-close>
      <p style="margin-bottom: 16px;">确定要{{ quickActionType === 'approve' ? '通过' : '驳回' }}该审批吗？</p>
      <el-input v-model="quickComment" type="textarea" :rows="2" placeholder="可填写审批意见（选填）" />
      <template #footer>
        <el-button @click="showQuickConfirm = false">取消</el-button>
        <el-button :type="quickActionType === 'approve' ? 'success' : 'danger'" @click="confirmQuickAction" :loading="approving">
          确认{{ quickActionType === 'approve' ? '通过' : '驳回' }}
        </el-button>
      </template>
    </el-dialog>

    <!-- R6: 批量进度弹窗 -->
    <el-dialog v-model="showBatchProgress" title="批量操作进度" width="480px" :close-on-click-modal="false">
      <div class="batch-progress-content">
        <el-progress :percentage="batchProgress.percent" :status="batchProgress.isComplete ? 'success' : ''" :stroke-width="10" />
        <div class="batch-progress-stats">
          <div class="bp-stat">
            <span class="bp-num">{{ batchProgress.completed }}</span>
            <span class="bp-label">已完成</span>
          </div>
          <div class="bp-stat">
            <span class="bp-num">{{ batchProgress.failed }}</span>
            <span class="bp-label">失败</span>
          </div>
          <div class="bp-stat">
            <span class="bp-num">{{ batchProgress.total }}</span>
            <span class="bp-label">总计</span>
          </div>
        </div>
        <div v-if="batchProgress.errors.length > 0" class="batch-error-list">
          <div v-for="(err, idx) in batchProgress.errors.slice(0, 5)" :key="idx" class="batch-error-item">
            <span>#{{ err.id }}</span>: {{ err.message }}
          </div>
        </div>
      </div>
      <template #footer>
        <el-button v-if="!batchProgress.isComplete" disabled>处理中...</el-button>
        <el-button v-else type="primary" @click="showBatchProgress = false">完成</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive, computed, onMounted, onUnmounted, watch, nextTick } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import {
  Bell, Close, Clock, CircleCheck, CircleClose, Document,
  Plus, ArrowDown, Refresh, Search, View, Select as SelectIcon,
  CloseBold, Tickets, Wallet, EditPen, Promotion, Paperclip,
  User, Notebook, Warning, ChatDotRound
} from '@element-plus/icons-vue'
import request from '@/api/request'

const activeTab = ref('pending')
const loading = ref(false)
const tableData = ref([])
const currentPage = ref(1)
const pageSize = ref(10)
const total = ref(0)
const searchKeyword = ref('')
const filterType = ref('')
const filterUrgency = ref('')
const selectedRows = ref([])
const tableRef = ref(null)
const isAdmin = ref(false)

const showNotice = ref(false)
const drawerVisible = ref(false)
const detailData = ref(null)
const approving = ref(false)
const creating = ref(false)
const showRejectDialog = ref(false)
const showTransferDialog = ref(false)
const showAddSignDialog = ref(false)
const showCreateDialog = ref(false)
const showQuickConfirm = ref(false)
const quickActionType = ref('')
const quickActionRow = ref(null)
const quickComment = ref('')
const createFormRef = ref(null)
const userList = ref([])

const stats = reactive({
  pending: 0,
  approved: 0,
  rejected: 0,
  mine: 0
})

const approveForm = reactive({
  comment: ''
})

const rejectForm = reactive({
  reason: '',
  detail: ''
})

const transferUserId = ref(null)
const transferRemark = ref('')
const addSignType = ref('and')
const addSignUserIds = ref([])
const addSignRemark = ref('')

const createForm = reactive({
  title: '',
  type: '',
  urgency: 'normal',
  amount: null,
  content: '',
  counterparty: '',
  customer_name: '',
  payee: ''
})

const uploadFileList = ref([])

/* ==================== R6: 上下文面板 ==================== */
const showContextPanel = ref(true)
const contextData = ref({
  customer: null,
  relatedContract: null,
  relatedQuotation: null
})
const similarApprovals = ref([])
const approvalRisks = ref([])

/* ==================== R6: 批量操作增强 ==================== */
const showBatchProgress = ref(false)
const batchProgress = reactive({
  percent: 0,
  completed: 0,
  failed: 0,
  total: 0,
  isComplete: false,
  errors: [] as Array<{id: number, message: string}>
})

const selectedTotalAmount = computed(() => {
  return selectedRows.value.reduce((sum, r) => sum + (Number(r.amount) || 0), 0)
})
const selectedUrgentCount = computed(() => {
  return selectedRows.value.filter(r => r.urgency === 'urgent').length
})
const selectedNormalCount = computed(() => {
  return selectedRows.value.filter(r => r.urgency !== 'urgent').length
})

/* ==================== R6: 快捷回复模板 ==================== */
const showTemplatePicker = ref(false)
const showRejectTemplatePicker = ref(false)
const activeTemplateCat = ref('approve')
const showCustomTemplate = ref(false)

const templateCategories = [
  { key: 'approve', label: '通过' },
  { key: 'reject', label: '驳回' },
  { key: 'transfer', label: '转交' },
  { key: 'common', label: '通用' }
]

const replyTemplates = [
  { id: 1, category: 'approve', name: '标准通过', content: '已审核，同意申请。' },
  { id: 2, category: 'approve', name: '确认无误', content: '资料核对无误，批准通过。' },
  { id: 3, category: 'approve', name: '加急通过', content: '情况紧急，已优先处理并通过。' },
  { id: 4, category: 'approve', name: '金额正常', content: '金额在公司预算范围内，予以批准。' },
  { id: 5, category: 'reject', name: '资料不全', content: '请补充完整相关资料后重新提交。' },
  { id: 6, category: 'reject', name: '超预算', content: '申请金额超出当前预算范围，请调整后重新提交。' },
  { id: 7, category: 'reject', name: '流程问题', content: '审批流程不规范，请按标准流程重新发起。' },
  { id: 8, category: 'transfer', name: '专业转交', content: '此事项需专业人员审核，已转交相关负责人。' },
  { id: 9, category: 'transfer', name: '上级审核', content: '需上级领导进一步审核，已转交。' },
  { id: 10, category: 'common', name: '待补充', content: '请补充以下信息：\n1. \n2. \n3. ' },
  { id: 11, category: 'common', name: '已阅', content: '已阅悉，请继续推进。' },
  { id: 12, category: 'common', name: '需要讨论', content: '建议召开会议讨论后再做决定。' }
]

const filteredTemplates = computed(() => {
  return replyTemplates.filter(t => t.category === activeTemplateCat.value)
})

const rejectTemplates = [
  { value: 'incomplete', label: '资料不完整', detail: '提交的资料不齐全，缺少必要文件，请补全后重新提交。' },
  { value: 'over_budget', label: '金额超出预算', detail: '申请金额超出部门/项目预算上限，建议调整金额或申请预算追加。' },
  { value: 'policy_violation', label: '不符合公司政策', detail: '该申请内容与公司现行政策/规定不符，请参照相关政策调整。' },
  { value: 'process_error', label: '流程不规范', detail: '未按照标准审批流程提交，或缺少必要的前置审批环节。' },
  { value: 'duplicate', label: '重复申请', detail: '检测到存在相似/重复的申请记录，请确认是否为同一事项。' },
  { value: 'info_mismatch', label: '信息不一致', detail: '申请中的信息与系统记录存在出入，请核实并更正。' }
]

const createRules = {
  title: [{ required: true, message: '请输入申请标题', trigger: 'blur' }],
  content: [{ required: true, message: '请输入申请事由', trigger: 'blur' }]
}

let noticeTimer = null

const typeMap = {
  contract: '合同审批',
  quotation: '报价审批',
  payment: '付款审批',
  leave: '请假审批',
  reimburse: '报销审批',
  general: '通用审批'
}

const statusMap = {
  0: '待审批',
  1: '进行中',
  2: '已通过',
  3: '已驳回',
  4: '已撤回'
}

const urgencyMap = {
  normal: '普通',
  important: '重要',
  urgent: '紧急'
}

function getTypeLabel(type) {
  return typeMap[type] || type || '-'
}

function getTypeTagType(type) {
  const map = {
    contract: '',
    quotation: 'success',
    payment: 'warning',
    leave: 'info',
    reimburse: '',
    general: 'info'
  }
  return map[type] || ''
}

function getStatusLabel(status) {
  return statusMap[status] || '-'
}

function getStatusType(status) {
  const map = { 0: '', 1: 'warning', 2: 'success', 3: 'danger', 4: 'info' }
  return map[status] || 'info'
}

function getUrgencyLabel(urgency) {
  return urgencyMap[urgency] || '普通'
}

function getUrgencyType(urgency) {
  const map = { normal: 'info', important: 'warning', urgent: 'danger' }
  return map[urgency] || 'info'
}

function formatAmount(amount) {
  if (!amount && amount !== 0) return '0.00'
  return Number(amount).toLocaleString('zh-CN', { minimumFractionDigits: 2, maximumFractionDigits: 2 })
}

function formatFileSize(size) {
  if (!size) return '0B'
  const units = ['B', 'KB', 'MB', 'GB']
  let i = 0
  while (size >= 1024 && i < units.length - 1) {
    size /= 1024
    i++
  }
  return size.toFixed(i === 0 ? 0 : 1) + units[i]
}

function isOverdue(row) {
  if (!row.create_time || row.status !== 0) return false
  const createTime = new Date(row.create_time).getTime()
  const now = Date.now()
  return (now - createTime) > 24 * 60 * 60 * 1000
}

function getProfitClass(rate) {
  if (!rate && rate !== 0) return ''
  if (rate >= 20) return 'profit-high'
  if (rate >= 10) return 'profit-mid'
  return 'profit-low'
}

const currentStepIndex = computed(() => {
  if (!detailData.value?.nodes) return 0
  const nodes = detailData.value.nodes
  for (let i = 0; i < nodes.length; i++) {
    if (nodes[i].status === 0) return i
  }
  return nodes.length - 1
})

const canApprove = computed(() => {
  if (!detailData.value) return false
  return activeTab.value === 'pending' && detailData.value.status === 0
})

const quickActionTitle = computed(() => {
  return quickActionType.value === 'approve' ? '快速通过' : '快速驳回'
})

const createDialogTitle = computed(() => {
  const titles = {
    contract: '新建合同审批申请',
    quotation: '新建报价审批申请',
    payment: '新建付款审批申请',
    general: '新建通用审批申请'
  }
  return titles[createForm.type] || '新建审批申请'
})

function getNodeDescription(node) {
  const parts = []
  if (node.approver_name) parts.push('审批人：' + node.approver_name)
  if (node.approve_time) parts.push('时间：' + node.approve_time)
  if (node.comment) parts.push('意见：' + node.comment)
  return parts.join('\n')
}

function getStepIconClass(node, index) {
  if (node.status === 1) return 'step-icon step-done'
  if (node.status === 2) return 'step-icon step-rejected'
  if (index === currentStepIndex.value) return 'step-icon step-current'
  return 'step-icon step-wait'
}

const trendData = ref([
  { label: '周一', value: 12 },
  { label: '周二', value: 19 },
  { label: '周三', value: 8 },
  { label: '周四', value: 25 },
  { label: '周五', value: 16 },
  { label: '周六', value: 5 },
  { label: '周日', value: 3 }
])

const typeDistribution = ref([
  { label: '合同审批', value: 35 },
  { label: '报价审批', value: 28 },
  { label: '付款审批', value: 18 },
  { label: '请假审批', value: 12 },
  { label: '报销审批', value: 7 }
])

const chartColors = ['#409EFF', '#67C23A', '#E6A23C', '#F56C6C', '#909399']

const totalDistValue = computed(() => {
  return typeDistribution.value.reduce((sum, item) => sum + item.value, 0)
})

const pieGradient = computed(() => {
  let currentAngle = 0
  const segments = typeDistribution.value.map((item, index) => {
    const percent = (item.value / totalDistValue.value) * 100
    const color = chartColors[index % chartColors.length]
    const segment = color + ' ' + currentAngle + '% ' + (currentAngle + percent) + '%'
    currentAngle += percent
    return segment
  })
  return 'conic-gradient(' + segments.join(', ') + ')'
})

function getBarHeight(value) {
  const maxVal = Math.max(...trendData.value.map(d => d.value), 1)
  return Math.max((value / maxVal) * 85, 5)
}

const avgDuration = ref(8.5)
const durationTrend = ref(-12)
const efficiencyScore = ref(86)

const scoreColor = computed(() => {
  if (efficiencyScore.value >= 90) return '#67C23A'
  if (efficiencyScore.value >= 70) return '#E6A23C'
  return '#F56C6C'
})

const scoreLevel = computed(() => {
  if (efficiencyScore.value >= 90) return '优秀'
  if (efficiencyScore.value >= 70) return '良好'
  if (efficiencyScore.value >= 60) return '合格'
  return '需提升'
})

async function fetchStats() {
  try {
    const res = await request.get('/approval/stats')
    if (res.data) {
      Object.assign(stats, res.data)
    }
  } catch (e) {
    stats.pending = 7
    stats.approved = 42
    stats.rejected = 5
    stats.mine = 12
  }
}

async function fetchTableData() {
  loading.value = true
  try {
    const params = {
      page: currentPage.value,
      size: pageSize.value,
      keyword: searchKeyword.value,
      type: filterType.value,
      urgency: filterUrgency.value
    }
    let url = '/approval/list'
    if (activeTab.value === 'pending') url = '/approval/pending'
    else if (activeTab.value === 'mine') url = '/approval/my-requests'
    else if (activeTab.value === 'processed') url = '/approval/processed'
    else if (activeTab.value === 'all') url = '/approval/all'

    const res = await request.get(url, { params })
    tableData.value = res.data?.items || res.data || []
    total.value = res.data?.total || tableData.value.length || 0
  } catch (e) {
    console.error('获取列表数据失败:', e)
    tableData.value = []
    total.value = 0
  } finally {
    loading.value = false
  }
}

async function fetchUsers() {
  try {
    const res = await request.get('/user/list')
    userList.value = res.data?.items || res.data || []
  } catch (e) {
    console.error('获取用户列表失败:', e)
    userList.value = []
  }
}

function handleTabChange(tab) {
  currentPage.value = 1
  selectedRows.value = []
  fetchTableData()
}

function handleSearch() {
  currentPage.value = 1
  fetchTableData()
}

function resetFilter() {
  searchKeyword.value = ''
  filterType.value = ''
  filterUrgency.value = ''
  currentPage.value = 1
  fetchTableData()
}

function handleSizeChange(val) {
  pageSize.value = val
  currentPage.value = 1
  fetchTableData()
}

function handlePageChange(val) {
  currentPage.value = val
  fetchTableData()
}

function handleSelectionChange(rows) {
  selectedRows.value = rows
}

function handleRowClick(row) {
  openDrawer(row)
}

function refreshData() {
  fetchStats()
  fetchTableData()
}

function openDrawer(row) {
  detailData.value = row
  approveForm.comment = ''
  showContextPanel.value = true
  drawerVisible.value = true
  loadContextData(row)
}

// R6: 上下文数据加载
async function loadContextData(detail) {
  if (!detail) return
  contextData.value = { customer: null, relatedContract: null, relatedQuotation: null }
  similarApprovals.value = []
  approvalRisks.value = []

  try {
    const res = await request.get('/approval/' + detail.id + '/context')
    if (res.code === 200 && res.data) {
      contextData.value.customer = res.data.customer || null
      contextData.value.relatedContract = res.data.contract || null
      contextData.value.relatedQuotation = res.data.quotation || null
      similarApprovals.value = res.data.similar_approvals || []

      const risks = []
      if (res.data.risks) risks.push(...res.data.risks)
      if (detail.amount && Number(detail.amount) > 100000) {
        risks.push({ level: 'medium', message: '金额较大（¥' + formatAmount(detail.amount) + '），请注意核实' })
      }
      if (detail.urgency === 'urgent') {
        risks.push({ level: 'high', message: '标记为紧急审批，建议优先处理' })
      }
      const createTime = new Date(detail.create_time).getTime()
      if (Date.now() - createTime > 48 * 3600000) {
        risks.push({ level: 'warning', message: '申请已超过48小时未处理' })
      }
      approvalRisks.value = risks
    }
  } catch (e) {
    /* 上下文数据加载失败 */
  }
}

// R6: 辅助函数
function getCustomerLevelType(level) {
  const map: Record<string, string> = { 'A': 'danger', 'B': 'warning', 'C': '', 'D': 'info' }
  return map[level] || 'info'
}

function getContractStatusType(status) {
  const map: Record<string, string> = { 'active': 'success', 'pending': 'warning', 'expired': 'info', 'terminated': 'danger' }
  return map[status] || 'info'
}

function formatDate(dateStr) {
  if (!dateStr) return ''
  const d = new Date(dateStr)
  return (d.getMonth() + 1) + '/' + d.getDate() + ' ' + String(d.getHours()).padStart(2,'0') + ':' + String(d.getMinutes()).padStart(2,'0')
}

// R6: 模板操作
function applyTemplate(tpl) {
  approveForm.comment = tpl.content
  showTemplatePicker.value = false
}

function applyRejectTemplate(rt) {
  rejectForm.reason = rt.label
  rejectForm.detail = rt.detail || ''
  showRejectTemplatePicker.value = false
}

// R6: 增强批量操作
async function handleBatchCommand(command) {
  if (command === 'approve-all') {
    await batchApprove()
  } else if (command === 'approve-urgent') {
    const urgentRows = selectedRows.value.filter(r => r.urgency === 'urgent')
    await executeBatchApprove(urgentRows)
  } else if (command === 'approve-normal') {
    const normalRows = selectedRows.value.filter(r => r.urgency !== 'urgent')
    await executeBatchApprove(normalRows)
  }
}

async function handleBatchRejectCommand(command) {
  if (command === 'reject-all') {
    await batchReject()
  } else if (command === 'reject-with-reason') {
    showRejectDialog.value = true
  }
}

async function executeBatchApprove(rows) {
  if (rows.length === 0) return
  try {
    await ElMessageBox.confirm('确定要批量通过 ' + rows.length + ' 条审批吗？', '批量通过确认', { type: 'warning' })
  } catch { return }

  initBatchProgress(rows.length)
  showBatchProgress.value = true

  for (let i = 0; i < rows.length; i++) {
    try {
      await request.post('/approval/approve/' + rows[i].id, { comment: '批量通过' })
      batchProgress.completed++
    } catch (e: any) {
      batchProgress.failed++
      batchProgress.errors.push({ id: rows[i].id, message: e.message || '操作失败' })
    }
    batchProgress.percent = Math.round(((batchProgress.completed + batchProgress.failed) / batchProgress.total) * 100)
  }

  batchProgress.isComplete = true
  selectedRows.value = []
  fetchTableData()
  fetchStats()
}

function initBatchProgress(total) {
  batchProgress.percent = 0
  batchProgress.completed = 0
  batchProgress.failed = 0
  batchProgress.total = total
  batchProgress.isComplete = false
  batchProgress.errors = []
}

async function submitApprove() {
  if (!detailData.value) return
  approving.value = true
  try {
    await request.post('/approval/approve/' + detailData.value.id, {
      comment: approveForm.comment
    })
    ElMessage.success('审批已通过')
    drawerVisible.value = false
    fetchTableData()
    fetchStats()
  } catch (e) {
    ElMessage.error(e.message || '审批操作失败')
  } finally {
    approving.value = false
  }
}

async function submitReject() {
  if (!detailData.value) return
  if (!rejectForm.reason) {
    ElMessage.warning('请选择或输入驳回原因')
    return
  }
  approving.value = true
  try {
    await request.post('/approval/reject/' + detailData.value.id, {
      reason: rejectForm.reason,
      detail: rejectForm.detail
    })
    ElMessage.success('审批已驳回')
    showRejectDialog.value = false
    drawerVisible.value = false
    fetchTableData()
    fetchStats()
  } catch (e) {
    ElMessage.error(e.message || '驳回操作失败')
  } finally {
    approving.value = false
  }
}

async function submitTransfer() {
  if (!detailData.value || !transferUserId.value) {
    ElMessage.warning('请选择转交人')
    return
  }
  approving.value = true
  try {
    await request.post('/approval/transfer/' + detailData.value.id, {
      target_user_id: transferUserId.value,
      remark: transferRemark.value
    })
    ElMessage.success('已成功转交')
    showTransferDialog.value = false
    drawerVisible.value = false
    fetchTableData()
  } catch (e) {
    ElMessage.error(e.message || '转交操作失败')
  } finally {
    approving.value = false
  }
}

async function submitAddSign() {
  if (!detailData.value || addSignUserIds.value.length === 0) {
    ElMessage.warning('请选择加签人')
    return
  }
  approving.value = true
  try {
    await request.post('/approval/add-sign/' + detailData.value.id, {
      user_ids: addSignUserIds.value,
      sign_type: addSignType.value,
      remark: addSignRemark.value
    })
    ElMessage.success('加签请求已提交')
    showAddSignDialog.value = false
    addSignUserIds.value = []
    addSignRemark.value = ''
  } catch (e) {
    ElMessage.error(e.message || '加签操作失败')
  } finally {
    approving.value = false
  }
}

function handleNewRequest(type) {
  createForm.type = type
  createForm.title = ''
  createForm.content = ''
  createForm.amount = null
  createForm.urgency = 'normal'
  createForm.counterparty = ''
  createForm.customer_name = ''
  createForm.payee = ''
  uploadFileList.value = []
  showCreateDialog.value = true
}

function handleFileChange(file) {
  uploadFileList.value.push(file)
}

async function submitCreate() {
  if (!createFormRef.value) return
  try {
    await createFormRef.value.validate()
  } catch (e) {
    return
  }
  creating.value = true
  try {
    const payload = {
      title: createForm.title,
      request_type: createForm.type,
      content: createForm.content,
      urgency: createForm.urgency,
      ...createForm.amount !== null ? { amount: createForm.amount } : {},
      ...(createForm.type === 'contract' && createForm.counterparty ? { counterparty: createForm.counterparty } : {}),
      ...(createForm.type === 'quotation' && createForm.customer_name ? { customer_name: createForm.customer_name } : {}),
      ...(createForm.type === 'payment' && createForm.payee ? { payee: createForm.payee } : {})
    }
    await request.post('/approval/request', payload)
    ElMessage.success('审批申请已提交')
    showCreateDialog.value = false
    fetchTableData()
    fetchStats()
  } catch (e) {
    ElMessage.error(e.message || '提交申请失败')
  } finally {
    creating.value = false
  }
}

function quickApprove(row) {
  quickActionType.value = 'approve'
  quickActionRow.value = row
  quickComment.value = ''
  showQuickConfirm.value = true
}

function quickReject(row) {
  quickActionType.value = 'reject'
  quickActionRow.value = row
  quickComment.value = ''
  showQuickConfirm.value = true
}

async function confirmQuickAction() {
  if (!quickActionRow.value) return
  approving.value = true
  try {
    const url = quickActionType.value === 'approve'
      ? '/approval/approve/' + quickActionRow.value.id
      : '/approval/reject/' + quickActionRow.value.id
    const payload = quickActionType.value === 'approve'
      ? { comment: quickComment.value }
      : { reason: '快速驳回', detail: quickComment.value }

    await request.post(url, payload)
    ElMessage.success(quickActionType.value === 'approve' ? '已快速通过' : '已快速驳回')
    showQuickConfirm.value = false
    fetchTableData()
    fetchStats()
  } catch (e) {
    ElMessage.error(e.message || '操作失败')
  } finally {
    approving.value = false
  }
}

async function batchApprove() {
  if (selectedRows.value.length === 0) return
  try {
    await ElMessageBox.confirm(
      '确定要批量通过 ' + selectedRows.value.length + ' 条审批记录吗？',
      '批量通过确认',
      { type: 'warning', confirmButtonText: '确定', cancelButtonText: '取消' }
    )
    const ids = selectedRows.value.map(r => r.id)
    await request.post('/approval/batch-approve', { ids })
    ElMessage.success('已批量通过 ' + ids.length + ' 条记录')
    selectedRows.value = []
    fetchTableData()
    fetchStats()
  } catch (e) {
    if (e !== 'cancel') ElMessage.error(e.message || '批量操作失败')
  }
}

async function batchReject() {
  if (selectedRows.value.length === 0) return
  try {
    await ElMessageBox.confirm(
      '确定要批量驳回 ' + selectedRows.value.length + ' 条审批记录吗？',
      '批量驳回确认',
      { type: 'warning', confirmButtonText: '确定', cancelButtonText: '取消' }
    )
    const ids = selectedRows.value.map(r => r.id)
    await request.post('/approval/batch-reject', { ids })
    ElMessage.success('已批量驳回 ' + ids.length + ' 条记录')
    selectedRows.value = []
    fetchTableData()
    fetchStats()
  } catch (e) {
    if (e !== 'cancel') ElMessage.error(e.message || '批量操作失败')
  }
}

async function withdrawRequest(row) {
  try {
    await ElMessageBox.confirm('确定撤回该审批申请吗？撤回后不可恢复。', '撤回确认', { type: 'warning' })
    await request.post('/approval/request/' + row.id + '/withdraw')
    ElMessage.success('审批申请已撤回')
    fetchTableData()
    fetchStats()
  } catch (e) {
    if (e !== 'cancel') ElMessage.error(e.response?.data?.detail || e.message || '撤回失败')
  }
}

function checkNewApproval() {
  if (stats.pending > 0 && !showNotice.value) {
    showNotice.value = true
    if (noticeTimer) clearTimeout(noticeTimer)
    noticeTimer = setTimeout(() => {
      showNotice.value = false
    }, 3000)
  }
}

watch(activeTab, () => {
  nextTick(() => {
    if (tableRef.value) tableRef.value.clearSelection()
  })
})

onMounted(async () => {
  await Promise.all([
    fetchStats(),
    fetchUsers()
  ])
  fetchTableData()
  setTimeout(checkNewApproval, 1500)
})

onUnmounted(() => {
  if (noticeTimer) clearTimeout(noticeTimer)
})
</script>

<style scoped>
.approval-container {
  padding: 12px;
  background: #f5f7fa;
  min-height: calc(100vh - 84px);
}

/* ===== 通知条 ===== */
.notice-bar {
  position: fixed;
  top: 0;
  left: 50%;
  transform: translateX(-50%);
  z-index: 3000;
  background: linear-gradient(135deg, #67c23a, #4dbb2a);
  color: #fff;
  padding: 8px 20px;
  border-radius: 0 0 8px 8px;
  display: flex;
  align-items: center;
  gap: 8px;
  cursor: pointer;
  box-shadow: 0 4px 12px rgba(103, 194, 58, 0.4);
  font-size: 13px;
}
.notice-icon {
  animation: bell-shake 0.6s ease infinite;
}
.notice-close {
  margin-left: auto;
  opacity: 0.8;
}
@keyframes bell-shake {
  0%, 100% { transform: rotate(0); }
  15% { transform: rotate(15deg); }
  30% { transform: rotate(-10deg); }
  45% { transform: rotate(8deg); }
  60% { transform: rotate(-5deg); }
  75% { transform: rotate(3deg); }
}
.slide-down-enter-active,
.slide-down-leave-active {
  transition: all 0.35s ease;
}
.slide-down-enter-from {
  opacity: 0;
  transform: translateX(-50%) translateY(-100%);
}
.slide-down-leave-to {
  opacity: 0;
  transform: translateX(-50%) translateY(-100%);
}

/* ===== 统计面板 ===== */
.stats-panel {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 12px;
  margin-bottom: 12px;
}
.stat-card {
  cursor: pointer;
  transition: all 0.3s ease;
  border: none;
  border-radius: 10px;
  overflow: hidden;
}
.stat-card:hover {
  transform: translateY(-4px);
  box-shadow: 0 8px 24px rgba(0, 0, 0, 0.12);
}
.stat-content {
  display: flex;
  justify-content: space-between;
  align-items: center;
}
.stat-value {
  font-size: 28px;
  font-weight: 700;
  line-height: 1.2;
  color: #303133;
}
.stat-label {
  font-size: 12px;
  color: #909399;
  margin-top: 2px;
}
.stat-icon {
  width: 48px;
  height: 48px;
  border-radius: 12px;
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
}
.stat-footer {
  margin-top: 8px;
  padding-top: 8px;
  border-top: 1px solid #f0f0f0;
  font-size: 11px;
  color: #b0b0b0;
}

/* 待审批卡片 - 红色高亮+脉冲 */
.pending-card .stat-value {
  color: #f56c6c;
}
.pulse-text {
  animation: pulse-red 2s ease-in-out infinite;
}
@keyframes pulse-red {
  0%, 100% { opacity: 1; transform: scale(1); }
  50% { opacity: 0.75; transform: scale(1.06); }
}
.pending-icon {
  background: rgba(245, 108, 108, 0.12);
  color: #f56c6c;
}

/* 已通过卡片 */
.approved-card .stat-value {
  color: #67c23a;
}
.approved-icon {
  background: rgba(103, 194, 58, 0.12);
  color: #67c23a;
}

/* 已驳回卡片 */
.rejected-card .stat-value {
  color: #e6a23c;
}
.rejected-icon {
  background: rgba(230, 162, 60, 0.12);
  color: #e6a23c;
}

/* 我发起的卡片 */
.mine-card .stat-value {
  color: #409eff;
}
.mine-icon {
  background: rgba(64, 158, 255, 0.12);
  color: #409eff;
}

/* ===== 主卡片 ===== */
.main-card {
  border-radius: 10px;
  margin-bottom: 12px;
}
.main-card :deep(.el-card__header) {
  padding: 12px 16px;
  border-bottom: 1px solid #f0f0f0;
}
.main-card :deep(.el-card__body) {
  padding: 0 16px 16px;
}

.toolbar {
  display: flex;
  justify-content: space-between;
  align-items: center;
}
.toolbar-left {
  display: flex;
  align-items: center;
  gap: 10px;
}
.page-title {
  font-size: 16px;
  font-weight: 600;
  color: #303133;
}
.toolbar-right {
  display: flex;
  gap: 8px;
}
.pending-badge :deep(.el-badge__content) {
  top: -2px;
}

.tab-label {
  display: inline-flex;
  align-items: center;
  gap: 6px;
}
.tab-badge {
  margin-left: 4px;
}
.tab-badge :deep(.el-badge__content) {
  font-size: 11px;
}

/* ===== 筛选栏 ===== */
.filter-bar {
  display: flex;
  align-items: center;
  gap: 10px;
  padding: 14px 0;
  flex-wrap: wrap;
  border-bottom: 1px solid #f5f5f5;
  margin-bottom: 4px;
}

/* ===== 批量操作栏 ===== */
.batch-bar {
  display: flex;
  align-items: center;
  gap: 10px;
  padding: 10px 14px;
  background: #ecf5ff;
  border-radius: 8px;
  margin-bottom: 12px;
  font-size: 13px;
}
.batch-info {
  color: #409eff;
  font-weight: 500;
  margin-right: 8px;
}

/* ===== 表格样式 ===== */
.id-link {
  color: #409eff;
  cursor: pointer;
  font-weight: 500;
}
.id-link:hover {
  text-decoration: underline;
}
.amount-text {
  color: #e6a23c;
  font-weight: 500;
  font-family: 'Courier New', monospace;
}
.amount-highlight {
  color: #f56c6c;
  font-weight: 600;
  font-size: 15px;
  font-family: 'Courier New', monospace;
}
.text-muted {
  color: #c0c4cc;
}
.node-text {
  font-size: 13px;
  color: #606266;
}
.action-btns {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 4px;
}

/* 紧急闪烁 */
.urgent-flash {
  animation: urgent-blink 1s ease-in-out infinite;
}
@keyframes urgent-blink {
  0%, 100% { opacity: 1; }
  50% { opacity: 0.5; }
}

.pagination-wrap {
  display: flex;
  justify-content: flex-end;
  padding-top: 16px;
}

/* ===== 图表面板 ===== */
.chart-panel {
  margin-bottom: 16px;
}
.chart-card {
  border-radius: 12px;
  height: 100%;
}
.chart-card :deep(.el-card__body) {
  padding: 16px 20px;
}
.chart-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}
.chart-subtitle {
  font-size: 12px;
  color: #909399;
}

/* CSS柱状图 */
.bar-chart {
  padding: 10px 0;
}
.bar-chart-inner {
  display: flex;
  align-items: flex-end;
  justify-content: space-around;
  height: 200px;
  gap: 8px;
}
.bar-item {
  display: flex;
  flex-direction: column;
  align-items: center;
  flex: 1;
  max-width: 60px;
}
.bar-wrapper {
  flex: 1;
  width: 100%;
  display: flex;
  align-items: flex-end;
  justify-content: center;
}
.bar-fill {
  width: 70%;
  min-height: 4px;
  background: linear-gradient(180deg, #409eff, #66b1ff);
  border-radius: 4px 4px 0 0;
  display: flex;
  align-items: flex-start;
  justify-content: center;
  padding-top: 4px;
  transition: height 0.5s ease;
}
.bar-value {
  font-size: 11px;
  color: #fff;
  font-weight: 600;
}
.bar-label {
  margin-top: 8px;
  font-size: 12px;
  color: #909399;
}

/* CSS饼图 conic-gradient */
.pie-chart-area {
  display: flex;
  align-items: center;
  gap: 28px;
  padding: 10px 0;
}
.pie-chart {
  width: 150px;
  height: 150px;
  border-radius: 50%;
  flex-shrink: 0;
  position: relative;
}
.pie-chart::after {
  content: '';
  position: absolute;
  top: 50%;
  left: 50%;
  transform: translate(-50%, -50%);
  width: 70px;
  height: 70px;
  background: #fff;
  border-radius: 50%;
}
.pie-legend {
  flex: 1;
}
.legend-item {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 5px 0;
  font-size: 13px;
}
.legend-color {
  width: 12px;
  height: 12px;
  border-radius: 3px;
  flex-shrink: 0;
}
.legend-label {
  flex: 1;
  color: #606266;
}
.legend-value {
  color: #909399;
  font-weight: 500;
}

/* 统计大数字展示 */
.stat-display {
  text-align: center;
  padding: 20px 0;
}
.stat-big-num {
  font-size: 48px;
  font-weight: 700;
  color: #303133;
}
.stat-unit {
  font-size: 18px;
  color: #909399;
  font-weight: 400;
  margin-left: 4px;
}
.stat-desc {
  margin-top: 8px;
  font-size: 14px;
  color: #909399;
}
.trend-up {
  color: #f56c6c;
  font-weight: 500;
}
.trend-down {
  color: #67c23a;
  font-weight: 500;
}

/* 效率评分 */
.efficiency-score {
  text-align: center;
  padding: 10px 0;
}
.score-text {
  font-size: 22px;
  font-weight: 700;
  color: #303133;
}
.score-level {
  margin-top: 8px;
  font-size: 14px;
  color: #909399;
}

/* ===== 抽屉样式 ===== */
.drawer-section {
  margin-bottom: 24px;
  padding-bottom: 20px;
  border-bottom: 1px solid #f0f0f0;
}
.drawer-section:last-child {
  border-bottom: none;
}
.section-title {
  font-size: 15px;
  font-weight: 600;
  color: #303133;
  margin-bottom: 14px;
  padding-left: 10px;
  border-left: 3px solid #409eff;
}

/* 内容区 */
.content-block {
  background: #fafafa;
  border-radius: 8px;
  padding: 14px 16px;
}
.content-item {
  display: flex;
  align-items: baseline;
  margin-bottom: 10px;
  font-size: 14px;
}
.content-item.full-width {
  flex-direction: column;
}
.content-label {
  color: #909399;
  white-space: nowrap;
  margin-right: 8px;
  flex-shrink: 0;
  min-width: 80px;
}
.content-text {
  margin: 4px 0 0;
  color: #606266;
  line-height: 1.6;
  white-space: pre-wrap;
}
.profit-high {
  color: #67c23a;
  font-weight: 600;
}
.profit-mid {
  color: #e6a23c;
  font-weight: 500;
}
.profit-low {
  color: #f56c6c;
}

/* 附件列表 */
.attachment-list {
  margin-top: 14px;
}
.sub-title {
  font-size: 13px;
  color: #606266;
  margin-bottom: 8px;
}
.attachment-item {
  display: flex;
  align-items: center;
  gap: 6px;
  padding: 6px 10px;
  background: #f5f7fa;
  border-radius: 4px;
  margin-bottom: 6px;
  font-size: 13px;
}
.file-name {
  color: #409eff;
  cursor: pointer;
}
.file-name:hover {
  text-decoration: underline;
}
.file-size {
  color: #c0c4cc;
  margin-left: auto;
}

/* 步骤条图标 */
.step-icon {
  width: 28px;
  height: 28px;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 13px;
  font-weight: 600;
}
.step-done {
  background: #67c23a;
  color: #fff;
}
.step-rejected {
  background: #f56c6c;
  color: #fff;
}
.step-current {
  background: #409eff;
  color: #fff;
  animation: current-pulse 1.5s ease-in-out infinite;
  box-shadow: 0 0 0 4px rgba(64, 158, 255, 0.2);
}
@keyframes current-pulse {
  0%, 100% { box-shadow: 0 0 0 4px rgba(64, 158, 255, 0.2); }
  50% { box-shadow: 0 0 0 8px rgba(64, 158, 255, 0.08); }
}
.step-wait {
  background: #dcdfe6;
  color: #909399;
}
.step-wait-num {
  font-size: 12px;
}
.step-current-icon {
  animation: spin-slow 3s linear infinite;
}
@keyframes spin-slow {
  from { transform: rotate(0deg); }
  to { transform: rotate(360deg); }
}

/* 操作区 */
.action-section {
  background: #fafcff;
  border-radius: 8px;
  padding: 16px !important;
  margin: 0 -20px;
  padding-left: 20px !important;
  padding-right: 20px !important;
}
.action-form .action-buttons {
  display: flex;
  gap: 10px;
  flex-wrap: wrap;
  margin-top: 8px;
}
.action-buttons .el-button {
  flex: 1;
  min-width: 100px;
}

/* 响应式适配 */
@media (max-width: 1200px) {
  .stats-panel {
    grid-template-columns: repeat(2, 1fr);
  }
}
@media (max-width: 768px) {
  .stats-panel {
    grid-template-columns: 1fr;
  }
  .toolbar {
    flex-direction: column;
    gap: 12px;
    align-items: flex-start;
  }
  .filter-bar {
    flex-direction: column;
    align-items: stretch;
  }
  .filter-bar .el-select,
  .filter-bar .el-input {
    width: 100% !important;
  }
}

/* ==================== R6: 智能审批增强样式 ==================== */

/* ---- 上下文面板 ---- */
.context-panel {
  background: linear-gradient(135deg, #f8faff 0%, #fafbff 100%);
  border-radius: 10px;
  padding: 16px !important;
}
.context-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 14px;
}
.context-card {
  background: #fff;
  border-radius: 8px;
  padding: 14px;
  margin-bottom: 12px;
  border: 1px solid #ede9fe;
  transition: box-shadow 0.2s;
}
.context-card:hover {
  box-shadow: 0 2px 12px rgba(99,102,241,0.06);
}
.context-card:last-child {
  margin-bottom: 0;
}
.context-card-header {
  display: flex;
  align-items: center;
  gap: 6px;
  margin-bottom: 10px;
  padding-bottom: 8px;
  border-bottom: 1px solid #f3f4f6;
}
.context-card-title {
  font-size: 13px;
  font-weight: 600;
  color: #374151;
  flex: 1;
}
.context-card-body {
}
.context-info-grid {
  display: grid;
  grid-template-columns: repeat(2, 1fr);
  gap: 8px 16px;
}
.context-info-item {
  display: flex;
  flex-direction: column;
  gap: 2px;
}
.ctx-label {
  font-size: 11px;
  color: #9ca3af;
}
.ctx-value {
  font-size: 13px;
  color: #374151;
  font-weight: 500;
}

.customer-mini-stats {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 8px;
  margin-top: 12px;
  padding-top: 12px;
  border-top: 1px dashed #e5e7eb;
}
.mini-stat {
  text-align: center;
  padding: 6px;
  background: #f9fafb;
  border-radius: 6px;
}
.ms-label {
  display: block;
  font-size: 11px;
  color: #9ca3af;
}
.mini-stat strong {
  display: block;
  font-size: 15px;
  color: #1a1a2e;
  margin-top: 2px;
}

.similar-list {
  display: flex;
  flex-direction: column;
  gap: 8px;
}
.similar-item {
  padding: 8px 10px;
  background: #fafbfc;
  border-radius: 6px;
  border: 1px solid #f0f0f5;
}
.similar-main {
  display: flex;
  align-items: center;
  gap: 8px;
  margin-bottom: 4px;
}
.similar-title {
  font-size: 13px;
  color: #374151;
  font-weight: 500;
}
.similar-meta {
  display: flex;
  gap: 12px;
  font-size: 11px;
  color: #9ca3af;
}

.risk-context-card {
  border-color: #fecaca !important;
  background: #fffbeb !important;
}
.risk-tips-list {
  display: flex;
  flex-direction: column;
  gap: 6px;
}
.risk-tip-item {
  display: flex;
  align-items: flex-start;
  gap: 8px;
  padding: 6px 10px;
  border-radius: 6px;
  font-size: 13px;
}
.risk-tip-item.high { background: #fef2f2; }
.risk-tip-item.medium { background: #fffbeb; }
.risk-tip-item.warning { background: #f0fdf4; }
.risk-tip-dot {
  width: 6px;
  height: 6px;
  border-radius: 50%;
  flex-shrink: 0;
  margin-top: 6px;
}
.risk-tip-item.high .risk-tip-dot { background: #ef4444; }
.risk-tip-item.medium .risk-tip-dot { background: #f59e0b; }
.risk-tip-item.warning .risk-tip-dot { background: #10b981; }
.risk-tip-text {
  color: #374151;
  line-height: 1.5;
}

/* ---- 增强批量操作栏 ---- */
.batch-bar-enhanced {
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: 12px;
  padding: 12px 16px;
  background: linear-gradient(135deg, #ecf5ff, #e8f0fe);
  border: 1px solid #b3d8ff;
  border-radius: 10px;
  margin-bottom: 12px;
  flex-wrap: wrap;
}
.batch-bar-left {
  display: flex;
  align-items: center;
  gap: 10px;
  flex-wrap: wrap;
}
.batch-bar-right {
  display: flex;
  align-items: center;
  gap: 8px;
  flex-shrink: 0;
}
.batch-summary {
  display: flex;
  align-items: center;
  gap: 10px;
}
.batch-sum-item {
  font-size: 12px;
  color: #606266;
  display: flex;
  align-items: center;
  gap: 4px;
}
.sum-amount {
  color: #e6a23c;
  font-weight: 700;
  font-family: 'Courier New', monospace;
}

.batch-progress-content {
  padding: 10px 0;
}
.batch-progress-stats {
  display: flex;
  justify-content: center;
  gap: 32px;
  margin: 20px 0;
}
.bp-stat {
  text-align: center;
}
.bp-num {
  display: block;
  font-size: 28px;
  font-weight: 700;
  color: #303133;
}
.bp-label {
  font-size: 12px;
  color: #909399;
  margin-top: 4px;
}
.batch-error-list {
  max-height: 120px;
  overflow-y: auto;
  margin-top: 12px;
  padding: 10px;
  background: #fef2f2;
  border-radius: 6px;
}
.batch-error-item {
  font-size: 12px;
  color: #dc2626;
  padding: 3px 0;
  border-bottom: 1px dashed #fecaca;
}
.batch-error-item:last-child {
  border-bottom: none;
}

/* ---- 快捷回复模板 ---- */
.reply-template-section {
  margin-top: 10px;
  position: relative;
}
.template-trigger {
  display: flex;
  align-items: center;
  gap: 6px;
  padding: 6px 12px;
  background: #f5f7fa;
  border-radius: 6px;
  cursor: pointer;
  font-size: 12px;
  color: #606266;
  transition: all 0.2s;
  user-select: none;
}
.template-trigger:hover {
  background: #ebeef5;
  color: #409eff;
}
.template-arrow-open {
  transform: rotate(180deg);
  transition: transform 0.25s;
}
.template-picker {
  position: absolute;
  top: 100%;
  left: 0;
  right: 0;
  z-index: 100;
  background: #fff;
  border: 1px solid #e4e7ed;
  border-radius: 8px;
  box-shadow: 0 6px 20px rgba(0,0,0,0.1);
  padding: 10px;
  margin-top: 4px;
}
.reject-picker {
  padding: 6px;
}
.template-tabs {
  display: flex;
  gap: 4px;
  margin-bottom: 10px;
  border-bottom: 1px solid #f0f0f0;
  padding-bottom: 8px;
}
.template-tab {
  padding: 4px 12px;
  font-size: 12px;
  cursor: pointer;
  border-radius: 4px;
  color: #909399;
  transition: all 0.2s;
}
.template-tab:hover { color: #409eff; }
.template-tab.active {
  background: #ecf5ff;
  color: #409eff;
  font-weight: 500;
}
.template-list {
  display: flex;
  flex-direction: column;
  gap: 4px;
  max-height: 200px;
  overflow-y: auto;
}
.template-item {
  display: flex;
  flex-direction: column;
  gap: 2px;
  padding: 8px 10px;
  border-radius: 6px;
  cursor: pointer;
  transition: background 0.15s;
}
.template-item:hover { background: #f5f7fa; }
.tpl-name {
  font-size: 13px;
  color: #303133;
  font-weight: 500;
}
.tpl-preview {
  font-size: 11px;
  color: #9ca3af;
  line-height: 1.3;
}
.template-footer {
  margin-top: 8px;
  padding-top: 8px;
  border-top: 1px solid #f0f0f0;
  text-align: center;
}

@media (max-width: 768px) {
  .batch-bar-enhanced {
    flex-direction: column;
    align-items: stretch;
  }
  .batch-bar-right {
    justify-content: stretch;
  }
  .batch-bar-right .el-button {
    flex: 1;
  }
  .context-info-grid {
    grid-template-columns: 1fr;
  }
  .customer-mini-stats {
    grid-template-columns: repeat(2, 1fr);
  }
}
</style>
