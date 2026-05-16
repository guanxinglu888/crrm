<template>
  <div class="page-container">
    <!-- R7: 客户360°全景卡片 -->
    <Customer360Card
      :customer="customer360Data"
      :loading="detailLoading"
      :showActions="true"
      @follow="handleQuickFollow"
      @call="handleQuickCall"
      @edit="handleEditCustomer"
      @to-quotation="navigateToModule('quotation')"
      @to-contract="navigateToModule('contract')"
      @to-opportunity="navigateToModule('opportunity')"
      @to-followup="navigateToModule('followup')"
      @to-sea="handleReturnToSea"
      @merge="handleMergeCustomer"
    />
    <!-- R10: 已移除冗余profile-card，统一使用上方Customer360Card -->

    <!-- R14: 下一步操作智能推荐卡片 -->
    <NextStepCard
      v-if="customer?.id"
      entity-type="customer"
      :entity-id="customer.id"
      :status="customer.status"
      @action="handleNextStepAction"
    />

    <!-- R12: 交付与续费快速状态 + R13: 联系状态 -->
    <div class="delivery-renewal-summary-row">
      <div class="summary-mini-card delivery-card" @click="$router.push('/delivery?keyword=' + encodeURIComponent(customer?.company_name || ''))">
        <div class="smc-icon">🚚</div>
        <div class="smc-body">
          <div class="smc-label">最近交付</div>
          <div class="smc-value" :class="deliveryStatusClass">{{ deliverySummary.status || '无' }}</div>
        </div>
      </div>
      <div class="summary-mini-card renewal-card" @click="$router.push('/renewal?keyword=' + encodeURIComponent(customer?.company_name || ''))">
        <div class="smc-icon">🔄</div>
        <div class="smc-body">
          <div class="smc-label">续费状态</div>
          <div class="smc-value" :class="renewalStatusClass">{{ renewalSummary.text || '无' }}</div>
        </div>
      </div>
      <div class="summary-mini-card followup-card" @click="scrollToFollowTab">
        <div class="smc-icon">📞</div>
        <div class="smc-body">
          <div class="smc-label">最近回访</div>
          <div class="smc-value">{{ followupSummary.date || '从未' }}</div>
        </div>
      </div>
      <!-- R13: 联系状态卡片 -->
      <div class="summary-mini-card" :class="'contact-status-' + currentContactStatus.code" @click="showContactStatusMenu">
        <div class="smc-icon">{{ currentContactStatus.icon }}</div>
        <div class="smc-body">
          <div class="smc-label">联系状态</div>
          <div class="smc-value">{{ currentContactStatus.label }}</div>
        </div>
      </div>
    </div>

    <!-- ===== 客户概览统计（4个卡片） ===== -->
    <div class="overview-cards">
      <el-card class="overview-card" shadow="hover">
        <div class="ov-header">
          <span class="ov-icon ov-icon-opp"><el-icon><TrendCharts /></el-icon></span>
          <span class="ov-title">商机概览</span>
        </div>
        <div class="ov-body">
          <div class="ov-big-num">{{ stats.opportunityCount }}<span class="ov-unit">个</span></div>
          <div class="ov-sub">总金额 ¥{{ formatMoney(stats.opportunityAmount) }}</div>
          <div class="ov-detail">
            进行中 <b>{{ stats.oppActiveCount }}</b> / 赢单 <b>{{ stats.oppWonCount }}</b>
          </div>
        </div>
      </el-card>

      <el-card class="overview-card" shadow="hover">
        <div class="ov-header">
          <span class="ov-icon ov-icon-contract"><el-icon><Notebook /></el-icon></span>
          <span class="ov-title">合同概览</span>
        </div>
        <div class="ov-body">
          <div class="ov-big-num">{{ stats.contractCount }}<span class="ov-unit">份</span></div>
          <div class="ov-sub">总金额 ¥{{ formatMoney(stats.contractAmount) }}</div>
          <div class="ov-detail">
            执行中 <b>{{ stats.contractActiveCount }}</b> / 已完成 <b>{{ stats.contractDoneCount }}</b>
          </div>
        </div>
      </el-card>

      <el-card class="overview-card" shadow="hover">
        <div class="ov-header">
          <span class="ov-icon ov-icon-follow"><el-icon><ChatLineSquare /></el-icon></span>
          <span class="ov-title">回访概览</span>
        </div>
        <div class="ov-body">
          <div class="ov-big-num">{{ stats.followupCount }}<span class="ov-unit">次</span></div>
          <div class="ov-sub">满意度均分 <b>{{ stats.avgSatisfaction }}星</b></div>
          <div class="ov-detail">
            问题回访 <b style="color:#f56c6c">{{ stats.problemFollowupCount }}</b>
          </div>
        </div>
      </el-card>

      <el-card class="overview-card" shadow="hover">
        <div class="ov-header">
          <span class="ov-icon ov-icon-renewal"><el-icon><Refresh /></el-icon></span>
          <span class="ov-title">续费概览</span>
        </div>
        <div class="ov-body">
          <div class="ov-big-num">{{ stats.renewalCount }}<span class="ov-unit">次</span></div>
          <div class="ov-sub">续费总额 ¥{{ formatMoney(stats.renewalAmount) }}</div>
          <div class="ov-detail">
            续费率 <b>{{ stats.renewalRate }}%</b>
          </div>
        </div>
      </el-card>
    </div>

    <!-- ===== Tab页签区域 ===== -->
    <el-card class="tab-card" style="margin-top:10px">
      <el-tabs v-model="activeTab" @tab-change="onTabChange">
        <!-- Tab1 - 基本信息 -->
        <el-tab-pane label="基本信息" name="basic">
          <el-descriptions :column="2" border title="客户详细信息" size="default">
            <el-descriptions-item label="企业名称">
              <span>{{ customer?.company_name || '-' }}</span>
              <a v-if="customer?.entid" :href="'https://www.riskbird.com/ent/' + encodeURIComponent(customer.company_name) + '.html?entid=' + customer.entid" target="_blank" class="flybird-link">
                <el-icon title="跳转到飞鸟查看详情"><TopRight /></el-icon>
              </a>
              <el-tooltip v-else content="该客户尚未关联飞鸟ID，可在列表页点击企业名称跳转关联" placement="top">
                <el-icon><Warning /></el-icon>
              </el-tooltip>
            </el-descriptions-item>
            <el-descriptions-item label="经营状态">{{ customer?.business_status || '-' }}</el-descriptions-item>
            <el-descriptions-item label="法定代表人">{{ customer?.legal_person || '-' }}</el-descriptions-item>
            <el-descriptions-item label="注册资本">{{ customer?.registered_capital || '-' }}</el-descriptions-item>
            <el-descriptions-item label="联系电话">
              <span>{{ customer?.phone || '-' }}</span>
              <el-button v-if="customer?.phone" link type="primary" size="small" @click="copyText(customer.phone, '电话')" style="margin-left:4px">
                <el-icon><CopyDocument /></el-icon>
              </el-button>
            </el-descriptions-item>
            <el-descriptions-item label="邮箱">
              <span>{{ customer?.email || '-' }}</span>
              <el-button v-if="customer?.email" link type="primary" size="small" @click="copyText(customer.email, '邮箱')" style="margin-left:4px">
                <el-icon><CopyDocument /></el-icon>
              </el-button>
            </el-descriptions-item>
            <el-descriptions-item label="行业">{{ customer?.industry || '-' }}</el-descriptions-item>
            <el-descriptions-item label="来源">{{ customer?.source || '-' }}</el-descriptions-item>
            <el-descriptions-item label="介绍人">
              <span v-if="customer?.introducer">{{ customer.introducer }}</span>
              <el-tag v-else type="info" size="small">未填写</el-tag>
              <span v-if="customer?.introducer_relation" style="margin-left: 8px; color: #909399;">({{ customer.introducer_relation }})</span>
            </el-descriptions-item>
            <el-descriptions-item label="省份">{{ customer?.province || '-' }}</el-descriptions-item>
            <el-descriptions-item label="城市">{{ customer?.city || '-' }}</el-descriptions-item>
            <el-descriptions-item label="区县">{{ customer?.district || '-' }}</el-descriptions-item>
            <el-descriptions-item label="等级">
              <el-tag :type="getLevelType(customer?.level)" size="small">{{ customer?.level || '-' }}</el-tag>
            </el-descriptions-item>
            <el-descriptions-item label="最后跟进时间">
              <span v-if="customer?.last_follow_time">{{ customer.last_follow_time }}</span>
              <el-tag v-else type="danger" size="small">未跟进</el-tag>
            </el-descriptions-item>
            <el-descriptions-item label="统一社会信用代码" :span="2">{{ customer?.credit_code || '-' }}</el-descriptions-item>
            <el-descriptions-item label="地址" :span="2">
              <span>{{ customer?.address || '-' }}</span>
              <el-button v-if="customer?.address" link type="primary" size="small" title="地图定位" style="margin-left:4px" @click="openMap(customer.address)">
                <el-icon><Location /></el-icon>
              </el-button>
            </el-descriptions-item>
            <el-descriptions-item label="经营范围" :span="2">{{ customer?.business_scope || '-' }}</el-descriptions-item>
          </el-descriptions>
        </el-tab-pane>

        <!-- Tab2 - 商机机会 -->
        <el-tab-pane label="商机机会" name="opportunity">
          <div class="tab-summary-bar">
            <div class="summary-left">
              <span class="summary-item">进行中 <b class="text-primary">{{ stats.oppActiveCount }}</b> 个</span>
              <span class="summary-divider">|</span>
              <span class="summary-item">赢单 <b class="text-success">{{ stats.oppWonCount }}</b> 个</span>
              <span class="summary-divider">|</span>
              <span class="summary-item">总金额 <b class="text-warning">¥{{ formatMoney(stats.opportunityAmount) }}</b></span>
            </div>
            <div class="summary-right">
              <el-button type="primary" size="small" @click="createOpportunity"><el-icon><Plus /></el-icon> 新建商机</el-button>
            </div>
          </div>
          <el-table :data="opportunities" border size="small" v-loading="tabLoading" :row-class-name="opportunityRowClass">
            <el-table-column prop="name" label="商机名称" min-width="150" show-overflow-tooltip />
            <el-table-column label="预计金额" width="120" align="right">
              <template #default="{row}">¥{{ row.amount ? Number(row.amount).toFixed(2) : '-' }}</template>
            </el-table-column>
            <el-table-column prop="stage" label="阶段" width="120">
              <template #default="{row}">
                <div class="stage-cell">
                  <el-tag :type="OPPORTUNITY_STAGE_MAP[row.stage]?.type || 'info'" size="small">{{ row.stage || '-' }}</el-tag>
                  <div class="stage-progress">
                    <div class="stage-bar">
                      <div class="stage-fill" :style="{width: getStagePercent(row.stage) + '%'}"></div>
                    </div>
                  </div>
                </div>
              </template>
            </el-table-column>
            <el-table-column prop="probability" label="成功率" width="80">
              <template #default="{row}">{{ row.probability ? row.probability + '%' : '-' }}</template>
            </el-table-column>
            <el-table-column prop="expected_close_date" label="预计成交" width="110" />
            <el-table-column prop="status" label="状态" width="80">
              <template #default="{row}">
                <el-tag :type="row.status === 1 ? 'success' : row.status === 2 ? 'info' : 'warning'" size="small">
                  {{ {0:'进行中',1:'已成交',2:'已关闭'}[row.status] || '-' }}
                </el-tag>
              </template>
            </el-table-column>
            <el-table-column prop="create_time" label="创建时间" width="160" />
            <el-table-column label="操作" width="200" fixed="right">
              <template #default="{row}">
                <el-button type="primary" link size="small" @click="handleEditOpportunity(row)">编辑</el-button>
                <el-button v-if="row.status === 0" type="success" link size="small" @click="handleWinOpportunity(row)">成交</el-button>
                <el-button v-if="row.status === 0" type="warning" link size="small" @click="handleCloseOpportunity(row)">关闭</el-button>
                <el-button type="danger" link size="small" @click="handleDeleteOpportunity(row)">删除</el-button>
              </template>
            </el-table-column>
          </el-table>
          <div v-if="!opportunities.length" class="empty-tip">暂无商机</div>
        </el-tab-pane>

        <!-- Tab3 - 合同信息 -->
        <el-tab-pane label="合同信息" name="contract">
          <div class="tab-summary-bar">
            <div class="summary-left">
              <span class="summary-item">执行中 <b class="text-primary">{{ stats.contractActiveCount }}</b> 个</span>
              <span class="summary-divider">|</span>
              <span class="summary-item">已完成 <b class="text-success">{{ stats.contractDoneCount }}</b> 个</span>
              <span class="summary-divider">|</span>
              <span class="summary-item">总金额 <b class="text-warning">¥{{ formatMoney(stats.contractAmount) }}</b></span>
              <span class="summary-divider">|</span>
              <span class="summary-item">回款率 <b class="text-primary">{{ stats.paymentRate }}%</b></span>
            </div>
            <div class="summary-right">
              <el-button type="primary" size="small" @click="createContract"><el-icon><Plus /></el-icon> 新建合同</el-button>
            </div>
          </div>
          <el-table :data="contracts" border size="small" v-loading="tabLoading" :row-class-name="contractRowClass">
            <el-table-column prop="contract_no" label="合同编号" width="150" />
            <el-table-column prop="contract_name" label="合同名称" min-width="150" show-overflow-tooltip />
            <el-table-column label="金额" width="120" align="right">
              <template #default="{row}">¥{{ row.total_amount ? Number(row.total_amount).toFixed(2) : '-' }}</template>
            </el-table-column>
            <el-table-column label="已付" width="100" align="right">
              <template #default="{row}">¥{{ row.paid_amount ? Number(row.paid_amount).toFixed(2) : '-' }}</template>
            </el-table-column>
            <el-table-column label="回款进度" width="140">
              <template #default="{row}">
                <div class="payment-cell">
                  <el-progress
                    :percentage="getPaymentPercent(row)"
                    :status="getPaymentPercent(row) >= 100 ? 'success' : ''"
                    :stroke-width="8"
                    :show-text="false"
                  />
                  <span class="payment-text">{{ getPaymentPercent(row) }}%</span>
                  <div class="ring-progress" :title="'回款进度' + getPaymentPercent(row) + '%'">
                    <svg viewBox="0 0 36 36" class="ring-svg">
                      <circle cx="18" cy="18" r="15.9" fill="none" stroke="#e8e8e8" stroke-width="3" />
                      <circle cx="18" cy="18" r="15.9" fill="none" stroke="#409EFF" stroke-width="3"
                        :stroke-dasharray="getPaymentPercent(row) + ' 100'"
                        stroke-linecap="round"
                        transform="rotate(-90 18 18)"
                      />
                    </svg>
                    <span class="ring-text">{{ getPaymentPercent(row) }}%</span>
                  </div>
                </div>
              </template>
            </el-table-column>
            <el-table-column label="状态" width="90">
              <template #default="{row}">
                <el-tag :type="CONTRACT_STATUS_MAP[row.status]?.type || 'info'" size="small">
                  {{ CONTRACT_STATUS_MAP[row.status]?.label || '-' }}
                </el-tag>
              </template>
            </el-table-column>
            <el-table-column prop="end_date" label="到期日期" width="110" />
            <el-table-column label="操作" width="120" fixed="right">
              <template #default="{row}">
                <el-button type="primary" link size="small" @click="handleEditContract(row)">编辑</el-button>
                <el-button type="danger" link size="small" @click="handleDeleteContract(row)">删除</el-button>
              </template>
            </el-table-column>
          </el-table>
          <div v-if="!contracts.length" class="empty-tip">暂无合同</div>
        </el-tab-pane>

        <!-- Tab4 - 回访记录 -->
        <el-tab-pane label="回访记录" name="followup">
          <div class="tab-summary-bar">
            <div class="summary-left">
              <span class="summary-item">总回访 <b class="text-primary">{{ stats.followupCount }}</b> 次</span>
              <span class="summary-divider">|</span>
              <span class="summary-item">满意度均分 <b class="text-warning">{{ renderStars(stats.avgSatisfaction) }}</b></span>
              <span class="summary-divider">|</span>
              <span class="summary-item">问题回访 <b style="color:#f56c6c">{{ stats.problemFollowupCount }}</b> 次</span>
            </div>
            <div class="summary-right">
              <el-button type="primary" size="small" @click="openFollowDialog"><el-icon><Plus /></el-icon> 新建回访</el-button>
            </div>
          </div>
          <el-table :data="followups" border size="small" v-loading="tabLoading" :row-class-name="followupRowClass">
            <el-table-column prop="follow_type" label="回访类型" width="100">
              <template #default="{row}">
                <el-tag size="small" :type="getFollowTypeTagType(row.follow_type)">{{ row.follow_type || '-' }}</el-tag>
              </template>
            </el-table-column>
            <el-table-column prop="follow_time" label="回访时间" width="160" />
            <el-table-column prop="content" label="回访内容" min-width="200" show-overflow-tooltip />
            <el-table-column prop="feedback" label="客户反馈" min-width="150" show-overflow-tooltip />
            <el-table-column label="满意度" width="130">
              <template #default="{row}">
                <span class="star-display">{{ renderStars(row.satisfaction) }}</span>
                <span class="star-num" v-if="row.satisfaction">({{ row.satisfaction }}/5)</span>
              </template>
            </el-table-column>
            <el-table-column prop="operator_name" label="操作人" width="90" />
            <el-table-column label="操作" width="120" fixed="right">
              <template #default="{row}">
                <el-button type="primary" link size="small" @click="handleEditFollowup(row)">编辑</el-button>
                <el-button type="danger" link size="small" @click="handleDeleteFollowup(row)">删除</el-button>
              </template>
            </el-table-column>
          </el-table>
          <div v-if="!followups.length" class="empty-tip">暂无回访记录</div>
        </el-tab-pane>

        <!-- Tab5 - 报价信息 -->
        <el-tab-pane label="报价信息" name="quotation">
          <div class="tab-actions">
            <el-button type="primary" size="small" @click="createQuotation"><el-icon><Plus /></el-icon> 新建报价</el-button>
          </div>
          <el-table :data="quotations" border size="small" v-loading="tabLoading">
            <el-table-column prop="quotation_no" label="报价单号" width="150" />
            <el-table-column label="金额" width="120" align="right">
              <template #default="{row}">¥{{ row.total_amount ? Number(row.total_amount).toFixed(2) : '-' }}</template>
            </el-table-column>
            <el-table-column label="状态" width="100">
              <template #default="{row}">
                <el-tag :type="{0:'info',1:'primary',2:'success',3:'danger',4:'warning'}[row.status] || 'info'" size="small">
                  {{ {0:'草稿',1:'已发送',2:'已接受',3:'已拒绝',4:'已过期'}[row.status] || '-' }}
                </el-tag>
              </template>
            </el-table-column>
            <el-table-column prop="valid_until" label="有效期至" width="110" />
            <el-table-column prop="create_time" label="创建时间" width="160" />
            <el-table-column label="操作" width="120" fixed="right">
              <template #default="{row}">
                <el-button type="primary" link size="small" @click="handleEditQuotation(row)">编辑</el-button>
                <el-button type="danger" link size="small" @click="handleDeleteQuotation(row)">删除</el-button>
              </template>
            </el-table-column>
          </el-table>
          <div v-if="!quotations.length" class="empty-tip">暂无报价</div>
        </el-tab-pane>

        <!-- Tab6 - 交互时间线 -->
        <el-tab-pane label="交互时间线" name="timeline">
          <div class="timeline-container">
            <el-timeline v-if="timelineData.length">
              <el-timeline-item
                v-for="(item, idx) in timelineData"
                :key="idx"
                :timestamp="item.time"
                placement="top"
                :type="timelineTypeMap[item.type]?.color || 'primary'"
                :icon="timelineTypeMap[item.type]?.icon"
                :hollow="timelineTypeMap[item.type]?.hollow"
              >
                <div class="tl-content">
                  <div class="tl-type-tag">
                    <el-tag :type="timelineTypeMap[item.type]?.tagType || 'info'" size="small" effect="plain">
                      {{ item.typeLabel }}
                    </el-tag>
                  </div>
                  <div class="tl-summary">{{ item.summary }}</div>
                  <div class="tl-operator" v-if="item.operator">操作人：{{ item.operator }}</div>
                </div>
              </el-timeline-item>
            </el-timeline>
            <div v-else class="empty-tip">暂无交互记录</div>
          </div>
        </el-tab-pane>

        <!-- Tab7 - 统计图表 -->
        <el-tab-pane label="统计图表" name="charts">
          <div class="charts-area">
            <div class="chart-row">
              <el-card class="chart-card" shadow="never">
                <template #header><span>月度交互频率（近6个月）</span></template>
                <div class="bar-chart">
                  <div class="bar-chart-y">
                    <span v-for="n in 5" :key="n" class="y-label">{{ 5-n+1 }}</span>
                  </div>
                  <div class="bar-chart-bars">
                    <div v-for="(m, i) in monthlyChart.months" :key="i" class="bar-col">
                      <div class="bar-wrapper">
                        <div class="bar-fill" :style="{height: monthlyBarHeight(monthlyChart.values[i])}"></div>
                      </div>
                      <span class="x-label">{{ m }}</span>
                    </div>
                  </div>
                </div>
              </el-card>

              <el-card class="chart-card" shadow="never">
                <template #header><span>商机阶段分布</span></template>
                <div class="pie-chart-wrap">
                  <div class="pie-circle" :style="{background: pieGradient}"></div>
                  <div class="pie-legend">
                    <div v-for="(p, i) in stagePieData" :key="i" class="pie-legend-item">
                      <span class="pie-color-dot" :style="{background: STAGE_COLORS[i]}"></span>
                      <span>{{ p.label }} ({{ p.count }})</span>
                    </div>
                    <div v-if="!stagePieData.length" class="empty-small">暂无数据</div>
                  </div>
                </div>
              </el-card>
            </div>

            <div class="chart-row">
              <el-card class="chart-card chart-full" shadow="never">
                <template #header><span>合同金额趋势</span></template>
                <div class="line-chart-wrap">
                  <svg viewBox="0 0 600 200" preserveAspectRatio="none" class="line-svg">
                    <polyline
                      :points="trendPolylinePoints"
                      fill="none"
                      stroke="#409EFF"
                      stroke-width="2"
                    />
                    <polygon
                      :points="trendPolygonPoints"
                      fill="rgba(64,158,255,0.1)"
                    />
                  </svg>
                  <div class="trend-x-labels">
                    <span v-for="(l, i) in trendLabels" :key="i">{{ l }}</span>
                  </div>
                </div>
              </el-card>
            </div>
          </div>
        </el-tab-pane>
      </el-tabs>
    </el-card>

    <!-- ===== 快速跟进悬浮按钮 ===== -->
    <div class="float-follow-btn" @click="openFollowDialog" title="快速跟进">
      <el-icon><EditPen /></el-icon>
      <span>快速跟进</span>
    </div>

    <QuotationFormDialog
      :visible="quotationDialogVisible"
      :mode="quotationEditData && quotationEditData.id ? 'edit' : 'create'"
      :edit-data="quotationEditData"
      @update:visible="quotationDialogVisible = $event"
      @success="handleQuotationSuccess"
    />

    <FollowUpFormDialog
      :visible="followDialogVisible"
      mode="create"
      :quick-mode="true"
      :prefill-customer-id="Number(route.params.id)"
      :customer-options="[customer]"
      :contract-options="[]"
      @update:visible="followDialogVisible = $event"
      @success="handleFollowSuccess"
    />

    <ContractFormDialog
      :visible="contractDialogVisible"
      :mode="contractEditData?.id ? 'edit' : 'create'"
      :edit-id="contractEditData?.id"
      :edit-data="contractEditData"
      @update:visible="contractDialogVisible = $event"
      @success="handleContractSuccess"
    />

    <OpportunityFormDialog
      :visible="opportunityDialogVisible"
      :mode="isOpportunityEdit ? 'edit' : 'create'"
      :edit-data="opportunityEditData"
      :prefill-customer="isOpportunityEdit ? null : customer"
      @update:visible="opportunityDialogVisible = $event"
      @success="handleOpportunitySuccess"
    />

    <CustomerFormDialog
      :visible="customerDialogVisible"
      mode="edit"
      :edit-data="customer"
      @update:visible="customerDialogVisible = $event"
      @success="handleCustomerSuccess"
    />
  </div>
</template>

<script setup lang="ts">
import { ref, reactive, computed, onMounted, watch, nextTick } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import request from '@/api/request'
import { getOpportunityList, updateOpportunity, deleteOpportunity } from '@/api/opportunity'
import { getContractList, deleteContract } from '@/api/contract'
import { getQuotationList, deleteQuotation } from '@/api/quotation'
import { getRenewalList } from '@/api/renewal'
import { getFollowUpList } from '@/api/followup'
import { ElMessage, ElMessageBox } from 'element-plus'
import {
  CONTRACT_STATUS_MAP, CUSTOMER_LEVEL_OPTIONS,
  OPPORTUNITY_STAGE_MAP, FOLLOW_UP_TYPE_OPTIONS
} from '@/constants'
import {
  Phone, TrendCharts, Document, Notebook, Plus, Edit,
  RefreshRight, Connection, PhoneFilled, ChatDotRound,
  CopyDocument, Location, TopRight, Warning, ChatLineSquare,
  Refresh, EditPen
} from '@element-plus/icons-vue'
import QuotationFormDialog from '@/components/quotation/QuotationFormDialog.vue'
import FollowUpFormDialog from '@/components/followup/FollowUpFormDialog.vue'
import ContractFormDialog from '@/components/contract/ContractFormDialog.vue'
import OpportunityFormDialog from '@/components/opportunity/OpportunityFormDialog.vue'
import CustomerFormDialog from '@/components/customer/CustomerFormDialog.vue'
import Customer360Card from '@/components/common/Customer360Card.vue'
import NextStepCard from '@/components/common/NextStepCard.vue'

const route = useRoute()
const router = useRouter()
const loading = ref(false)
const tabLoading = ref(false)
const customer = ref(null)
const activeTab = ref('basic')
const opportunities = ref([])
const contracts = ref([])
const followups = ref([])
const quotations = ref([])

const followDialogVisible = ref(false)
const quotationDialogVisible = ref(false)
const contractDialogVisible = ref(false)
const opportunityDialogVisible = ref(false)
const customerDialogVisible = ref(false)
const quotationEditData = ref(null)
const contractEditData = ref(null)
const opportunityEditData = ref(null)
const isOpportunityEdit = ref(false)

const STAGE_COLORS = ['#409EFF', '#E6A23C', '#F56C6C', '#67C23A', '#909399']
const STAGE_ORDER = ['需求确认', '方案报价', '谈判审核', '赢单', '输单']

const timelineTypeMap = {
  '回访':   { color: '', tagType: 'warning', icon: undefined, hollow: false },
  '商机':   { color: 'primary', tagType: 'primary', icon: undefined, hollow: false },
  '合同':   { color: 'success', tagType: 'success', icon: undefined, hollow: false },
  '报价':   { color: 'warning', tagType: 'warning', icon: undefined, hollow: false }
}

const getLevelType = (level) => {
  const map = { A: 'danger', B: 'warning', C: 'success', D: 'info' }
  return map[level] || 'info'
}

const formatMoney = (val) => {
  if (!val && val !== 0) return '0.00'
  return Number(val).toLocaleString('zh-CN', { minimumFractionDigits: 2, maximumFractionDigits: 2 })
}

const copyText = async (text, label) => {
  try {
    await navigator.clipboard.writeText(text)
    ElMessage.success(label + '已复制到剪贴板')
  } catch {
    const ta = document.createElement('textarea')
    ta.value = text
    document.body.appendChild(ta)
    ta.select()
    document.execCommand('copy')
    document.body.removeChild(ta)
    ElMessage.success(label + '已复制到剪贴板')
  }
}

const openMap = (address) => {
  window.open('https://uri.amap.com/search?keyword=' + encodeURIComponent(address), '_blank')
}

const getPaymentPercent = (row) => {
  if (!row.total_amount || row.total_amount === 0) return 0
  return Math.min(Math.round((row.paid_amount || 0) / row.total_amount * 100), 100)
}

const getStagePercent = (stage) => {
  const idx = STAGE_ORDER.indexOf(stage)
  if (idx === -1) return 0
  return ((idx + 1) / STAGE_ORDER.length) * 100
}

const opportunityRowClass = ({ row }) => {
  if (row.amount && Number(row.amount) > 100000) return 'highlight-big-amount'
  return ''
}

const contractRowClass = ({ row }) => {
  if (row.end_date && new Date(row.end_date) < new Date()) return 'expired-row'
  return ''
}

const followupRowClass = ({ row }) => {
  if (row.satisfaction && row.satisfaction <= 2) return 'problem-followup'
  return ''
}

const getFollowTypeTagType = (type) => {
  const m = { '电话': 'primary', '上门': 'success', '邮件': 'warning', '微信': 'success', '其他': 'info' }
  return m[type] || 'info'
}

const renderStars = (num) => {
  if (!num) return '-'
  return '⭐'.repeat(Math.min(Math.max(num, 0), 5))
}

const stats = computed(() => {
  const oppList = opportunities.value || []
  const conList = contracts.value || []
  const folList = followups.value || []

  const opportunityCount = oppList.length
  const opportunityAmount = oppList.reduce((s, o) => s + (Number(o.amount) || 0), 0)
  const oppActiveCount = oppList.filter(o => o.status === 0).length
  const oppWonCount = oppList.filter(o => o.status === 1).length

  const contractCount = conList.length
  const contractAmount = conList.reduce((s, c) => s + (Number(c.total_amount) || 0), 0)
  const contractActiveCount = conList.filter(c => c.status === 1).length
  const contractDoneCount = conList.filter(c => c.status === 2).length
  let totalPaid = 0
  let totalContractAmt = 0
  conList.forEach(c => {
    totalPaid += (Number(c.paid_amount) || 0)
    totalContractAmt += (Number(c.total_amount) || 0)
  })
  const paymentRate = totalContractAmt > 0 ? Math.round(totalPaid / totalContractAmt * 100) : 0

  const followupCount = folList.length
  const satisfactionSum = folList.reduce((s, f) => s + (Number(f.satisfaction) || 0), 0)
  const avgSatisfaction = folList.length > 0 ? (satisfactionSum / folList.length).toFixed(1) : '0.0'
  const problemFollowupCount = folList.filter(f => f.satisfaction && f.satisfaction <= 2).length

  return {
    opportunityCount, opportunityAmount, oppActiveCount, oppWonCount,
    contractCount, contractAmount, contractActiveCount, contractDoneCount, paymentRate,
    followupCount, avgSatisfaction, problemFollowupCount,
    renewalCount: 0, renewalAmount: 0, renewalRate: 0
  }
})

/* ==================== R7: Customer360Card 集成 ==================== */

const detailLoading = computed(() => loading.value)

// 将现有 customer 数据转换为 360Card 所需格式
const customer360Data = computed(() => {
  if (!customer.value) return null
  const c = customer.value
  return {
    id: c.id,
    company_name: c.company_name || c.name,
    name: c.name || c.company_name,
    contact_name: c.contact_name,
    phone: c.phone,
    email: c.email,
    level: c.level,
    industry: c.industry,
    source: c.source,
    province: c.province,
    city: c.city,
    address: c.address,
    business_status: c.business_status,
    registered_capital: c.registered_capital,
    owner_name: c.owner_name || c.owner,
    created_at: c.created_at,
    updated_at: c.updated_at,
    last_follow_time: c.last_follow_time || c.last_contact_time,
    remark: c.remark,
    opportunity_count: c.opportunity_count,
    contract_count: c.contract_count,
    contract_amount: c.contract_amount || c.total_amount,
    unpaid_amount: c.unpaid_amount,
    followup_count: c.followup_count,
    renewal_count: c.renewal_count
  }
})

// 360Card 事件处理
function handleQuickFollow() {
  openFollowDialog()
}

function handleQuickCall() {
  if (customer.value?.phone) {
    window.open('tel:' + customer.value.phone)
  } else {
    ElMessage.warning('该客户暂无电话号码')
  }
}

function handleEditCustomer() {
  handleEdit()
}

function navigateToModule(module) {
  const customerId = customer.value?.id
  if (!customerId) return

  const paths = {
    quotation: '/quotation',
    contract: '/contract',
    opportunity: '/opportunity',
    followup: '/follow-up'
  }
  router.push({
    path: paths[module] || '/',
    query: {
      customer_id: customerId,
      customer_name: customer.value.company_name || customer.value.name,
      action: 'create'
    }
  })
}

function handleReturnToSea() {
  ElMessageBox.confirm(
    '确定要将「' + (customer.value?.company_name || customer.value?.name || '') + '」转入公海吗？转入后其他业务员可以领取。',
    '转入公海确认',
    { type: 'warning', confirmButtonText: '确定转入', cancelButtonText: '取消' }
  ).then(async () => {
    try {
      await request.put('/customer/' + customer.value!.id + '/return-to-sea')
      ElMessage.success('已转入公海')
      router.back()
    } catch (e) {
      ElMessage.error('操作失败')
    }
  }).catch(() => {})
}

function handleMergeCustomer() {
  ElMessage.info('请在客户列表中选择两个客户进行合并')
  router.push({ path: '/customer', query: { action: 'merge', targetId: customer.value?.id } })
}
/* ==================== R7: Customer360Card 集成结束 ==================== */

// R12: 交付/续费/回访摘要
const deliverySummary = ref({ status: '-', count: 0 })
const renewalSummary = ref({ text: '-', daysLeft: 999 })
const followupSummary = ref({ date: '-', count: 0 })

// R13: 联系状态
const currentContactStatus = computed(() => {
  const c = customer.value
  if (!c) return { label: '加载中', code: 'uncontacted', icon: '⏳' }
  
  if (c.last_follow_time) {
    const days = Math.floor((Date.now() - new Date(c.last_follow_time).getTime()) / 86400000)
    if (days <= 7) return { label: '已联系', code: 'contacted', icon: '✅' }
    if (days <= 30) return { label: days + '天前', code: 'stale', icon: '⏰' }
    return { label: '长期失联', code: 'stale', icon: '⚠️' }
  }
  
  // 检查创建时间
  if (c.created_at) {
    const daysSinceCreated = Math.floor((Date.now() - new Date(c.created_at).getTime()) / 86400000)
    if (daysSinceCreated <= 3) return { label: '新客户', code: 'uncontacted', icon: '🆕' }
  }
  
  return { label: '未联系', code: 'uncontacted', icon: '🔘' }
})

async function showContactStatusMenu() {
  try {
    const { value } = await ElMessageBox.prompt(
      '修改「' + (customer.value?.company_name) + '」的联系状态',
      '联系状态管理',
      {
        confirmButtonText: '确认',
        cancelButtonText: '取消',
        inputValue: currentContactStatus.value.label,
        inputPlaceholder: '或输入备注说明'
      }
    )
    
    if (value) {
      ElMessage.success('联系状态已更新: ' + value)
    }
  } catch(e) {} // cancel
}

const deliveryStatusClass = computed(() => {
  const s = deliverySummary.value.status
  if (s === '已验收') return 'text-success'
  if (s === '部分交付') return 'text-warning'
  if (s === '进行中') return 'text-primary'
  return 'text-muted'
})

const renewalStatusClass = computed(() => {
  const d = renewalSummary.value.daysLeft
  if (d <= 0) return 'text-danger'
  if (d <= 30) return 'text-warning'
  if (d <= 90) return 'text-primary'
  return 'text-success'
})

function scrollToFollowTab() {
  const tabsEl = document.querySelector('.el-tabs__header .el-tabs__nav')
  if (tabsEl) {
    const followTab = Array.from(tabsEl.querySelectorAll('.el-tabs__item')).find(el => el.textContent?.includes('回访'))
    if (followTab) followTab.click()
  }
}

const loadRelatedSummaries = async () => {
  const id = route.params.id
  if (!id) return
  try {
    const [delRes, renRes, folRes] = await Promise.allSettled([
      getDeliveryList({ page: 1, size: 5, customer_id: id }),
      getRenewalList({ page: 1, size: 5, customer_id: id }),
      getFollowUpList({ page: 1, size: 3, customer_id: id })
    ])
    if (delRes.status === 'fulfilled') {
      const list = delRes.value.data?.items || []
      deliverySummary.value = {
        status: list.length > 0 ? (list[0].status === 3 ? '已验收' : list[0].status === 2 ? '全部交付' : list[0].status === 1 ? '部分交付' : '进行中') : '无',
        count: list.length
      }
    }
    if (renRes.status === 'fulfilled') {
      const list = renRes.value.data?.items || []
      const active = list.find(r => r.status < 3 && r.status !== 4)
      if (active) {
        const days = active.renewal_end_date ? Math.ceil((new Date(active.renewal_end_date) - new Date()) / 86400000) : 999
        renewalSummary.value = { text: days <= 0 ? '已过期' : days + '天后', daysLeft: days }
      } else {
        renewalSummary.value = { text: list.some(r => r.status === 4) ? '已流失' : '无', daysLeft: 999 }
      }
    }
    if (folRes.status === 'fulfilled') {
      const list = folRes.value.data?.items || []
      followupSummary.value = {
        date: list.length > 0 ? (list[0].follow_time || '').substring(5, 10) : '从未',
        count: list.length
      }
    }
  } catch (e) { /* 静默 */ }
}

const timelineData = computed(() => {
  const items = []

  ;(followups.value || []).forEach(f => {
    items.push({
      time: f.follow_time || f.create_time || '',
      type: '回访',
      typeLabel: '回访',
      summary: '[' + (f.follow_type || '-') + '] ' + (f.content || ''),
      operator: f.operator_name || f.create_user || ''
    })
  })

  ;(opportunities.value || []).forEach(o => {
    items.push({
      time: o.create_time || '',
      type: '商机',
      typeLabel: '商机',
      summary: (o.name || '') + ' (' + (o.stage || '-') + ') 预计¥' + (o.amount || 0),
      operator: o.owner_name || o.create_user || ''
    })
  })

  ;(contracts.value || []).forEach(c => {
    items.push({
      time: c.create_time || '',
      type: '合同',
      typeLabel: '合同',
      summary: (c.contract_name || c.contract_no || '') + ' ¥' + (c.total_amount || 0),
      operator: c.create_user || ''
    })
  })

  ;(quotations.value || []).forEach(q => {
    items.push({
      time: q.create_time || '',
      type: '报价',
      typeLabel: '报价',
      summary: '报价单 ' + (q.quotation_no || '') + ' ¥' + (q.total_amount || 0),
      operator: q.create_user || ''
    })
  })

  items.sort((a, b) => {
    const ta = a.time ? new Date(a.time).getTime() : 0
    const tb = b.time ? new Date(b.time).getTime() : 0
    return tb - ta
  })

  return items
})

const monthlyChart = computed(() => {
  const now = new Date()
  const months = []
  for (let i = 5; i >= 0; i--) {
    const d = new Date(now.getFullYear(), now.getMonth() - i, 1)
    months.push(d.getFullYear() + '-' + String(d.getMonth()+1).padStart(2,'0'))
  }

  const values = [0, 0, 0, 0, 0, 0]
  const allItems = [...(followups.value||[]), ...(opportunities.value||[]), ...(contracts.value||[])]
  allItems.forEach(item => {
    const t = item.follow_time || item.create_time || ''
    if (!t) return
    const d = new Date(t)
    const key = d.getFullYear() + '-' + String(d.getMonth()+1).padStart(2,'0')
    const idx = months.indexOf(key)
    if (idx !== -1) values[idx]++
  })

  return { months, values }
})

const monthlyBarHeight = (val) => {
  const maxVal = Math.max(...monthlyChart.value.values, 1)
  return (val / maxVal * 100) + '%'
}

const stagePieData = computed(() => {
  const map = {}
  ;(opportunities.value || []).forEach(o => {
    const s = o.stage || '未知'
    map[s] = (map[s] || 0) + 1
  })
  return Object.entries(map).map(([label, count]) => ({ label, count }))
})

const pieGradient = computed(() => {
  if (!stagePieData.value.length) return 'conic-gradient(#e8e8e8 0%, #e8e8e8 100%)'
  const total = stagePieData.value.reduce((s, p) => s + p.count, 0)
  let current = 0
  const stops = stagePieData.value.map((p, i) => {
    const start = current
    current += (p.count / total) * 100
    return STAGE_COLORS[i % STAGE_COLORS.length] + ' ' + start + '% ' + current + '%'
  })
  return 'conic-gradient(' + stops.join(', ') + ')'
})

const trendLabels = computed(() => monthlyChart.value.months.slice(-6))

const trendPolylinePoints = computed(() => {
  const amounts = monthlyChart.value.months.map(m => {
    let sum = 0
    ;(contracts.value || []).forEach(c => {
      const ct = c.create_time || ''
      if (ct.startsWith(m)) sum += (Number(c.total_amount) || 0)
    })
    return sum
  })
  const maxV = Math.max(...amounts, 1)
  const w = 600, h = 200, pad = 20
  const stepX = (w - pad * 2) / Math.max(amounts.length - 1, 1)
  return amounts.map((v, i) => {
    const x = pad + i * stepX
    const y = h - pad - (v / maxV) * (h - pad * 2)
    return x + ',' + y
  }).join(' ')
})

const trendPolygonPoints = computed(() => {
  const pts = trendPolylinePoints.value
  if (!pts) return ''
  const w = 600, h = 200
  const firstY = h - 20
  const lastIdx = pts.lastIndexOf(',')
  const lastCommaAfter = pts.indexOf(',', lastIdx + 1) === -1 ? pts.length : lastIdx
  const parts = pts.split(' ')
  const firstX = parts[0]?.split(',')[0] || 20
  const lastPart = parts[parts.length - 1]
  const lastX = lastPart?.split(',')[0] || (w - 20)
  return pts + ' ' + lastX + ',' + firstY + ' ' + firstX + ',' + firstY
})

const loadCustomer = async () => {
  loading.value = true
  try {
    const res = await getCustomerDetail(route.params.id)
    customer.value = res.data
  } catch(e) { ElMessage.error('加载客户信息失败') }
  finally { loading.value = false }
}

const loadTabData = async () => {
  tabLoading.value = true
  const id = route.params.id
  try {
    if (activeTab.value === 'opportunity') {
      const res = await getOpportunityList({page:1, size:100, customer_id: id})
      opportunities.value = res.data?.items || []
    } else if (activeTab.value === 'contract') {
      const res = await getContractList({page:1, size:100, customer_id: id})
      contracts.value = res.data?.items || []
    } else if (activeTab.value === 'followup') {
      const res = await getFollowUpList({params: {page:1, size:100, customer_id: id}})
      followups.value = res.data?.items || []
    } else if (activeTab.value === 'quotation') {
      const res = await getQuotationList({page:1, size:100, customer_id: id})
      quotations.value = res.data?.items || []
    }
  } catch(e) {
    if (e.name !== 'CanceledError' && e.message !== 'canceled' && e.code !== 'ERR_CANCELED') {
      console.error(e)
    }
  }
  finally { tabLoading.value = false }
}

const onTabChange = () => {
  loadTabData()
}

const quickFollow = () => {
  router.push({
    path: '/follow-up',
    query: { customer_id: route.params.id, customer_name: customer.value?.company_name }
  })
}

const createOpportunity = () => {
  opportunityDialogVisible.value = true
}

const createQuotation = () => {
  quotationEditData.value = {
    customer_id: customer.value?.id,
    contact_person: customer.value?.contact_person,
    contact_phone: customer.value?.phone,
    contact_email: customer.value?.email
  }
  quotationDialogVisible.value = true
}

const createContract = () => {
  contractEditData.value = {
    customer_id: customer.value?.id,
    contact_person: customer.value?.contact_person,
    contact_phone: customer.value?.phone
  }
  contractDialogVisible.value = true
}

const handleQuotationSuccess = () => {
  quotationDialogVisible.value = false
  quotationEditData.value = null
  activeTab.value = 'quotation'
  loadTabData()
}

const handleEditQuotation = (row) => {
  quotationEditData.value = { ...row }
  quotationDialogVisible.value = true
}

const handleDeleteQuotation = async (row) => {
  try {
    await ElMessageBox.confirm('确定删除该报价单吗？此操作不可恢复！', '警告', { type: 'error' })
    await deleteQuotation(row.id)
    ElMessage.success('删除成功')
    loadTabData()
  } catch (e) {
    if (e !== 'cancel') ElMessage.error('删除失败')
  }
}

const handleContractSuccess = () => {
  contractDialogVisible.value = false
  contractEditData.value = null
  activeTab.value = 'contract'
  loadTabData()
}

const handleEditContract = (row) => {
  contractEditData.value = { ...row }
  contractDialogVisible.value = true
}

const handleDeleteContract = async (row) => {
  try {
    await ElMessageBox.confirm('确定删除该合同吗？此操作不可恢复！', '警告', { type: 'error' })
    await deleteContract(row.id)
    ElMessage.success('删除成功')
    loadTabData()
  } catch (e) {
    if (e !== 'cancel') ElMessage.error('删除失败')
  }
}

const handleOpportunitySuccess = () => {
  opportunityDialogVisible.value = false
  opportunityEditData.value = null
  isOpportunityEdit.value = false
  activeTab.value = 'opportunity'
  loadTabData()
}

const handleEditOpportunity = (row) => {
  isOpportunityEdit.value = true
  opportunityEditData.value = { ...row }
  opportunityDialogVisible.value = true
}

const handleWinOpportunity = async (row) => {
  try {
    await ElMessageBox.confirm('确定将该商机标记为已成交吗？', '提示', { type: 'warning' })
    await updateOpportunity(row.id, { status: 1 })
    ElMessage.success('已标记为成交')
    loadTabData()
  } catch (e) {
    if (e !== 'cancel') ElMessage.error('操作失败')
  }
}

const handleCloseOpportunity = async (row) => {
  try {
    await ElMessageBox.confirm('确定关闭该商机吗？', '提示', { type: 'warning' })
    await updateOpportunity(row.id, { status: 2 })
    ElMessage.success('商机已关闭')
    loadTabData()
  } catch (e) {
    if (e !== 'cancel') ElMessage.error('操作失败')
  }
}

const handleDeleteOpportunity = async (row) => {
  try {
    await ElMessageBox.confirm('确定删除该商机吗？此操作不可恢复！', '警告', { type: 'error' })
    await deleteOpportunity(row.id)
    ElMessage.success('删除成功')
    loadTabData()
  } catch (e) {
    if (e !== 'cancel') ElMessage.error('删除失败')
  }
}

const handleEditFollowup = (row) => {
  ElMessage.info('编辑回访：可在此处打开编辑对话框')
}

const handleDeleteFollowup = async (row) => {
  try {
    await ElMessageBox.confirm('确定删除该回访记录吗？此操作不可恢复！', '警告', { type: 'error' })
    await deleteFollowUp(row.id)
    ElMessage.success('删除成功')
    loadTabData()
  } catch (e) {
    if (e !== 'cancel') ElMessage.error('删除失败')
  }
}

const handleEdit = () => {
  customerDialogVisible.value = true
}

const handleCustomerSuccess = () => {
  customerDialogVisible.value = false
  loadCustomer()
}

const handleToSea = () => {
  ElMessage.warning('转公海：将客户转入公海池')
}

const handleMerge = () => {
  ElMessage.info('合并客户：选择要合并的目标客户')
}

const handleCall = () => {
  const phone = customer.value?.phone
  if (phone) {
    ElMessage.success('正在拨打：' + phone)
  } else {
    ElMessage.warning('该客户未登记电话号码')
  }
}

const handleWechat = () => {
  ElMessage.success('正在打开微信与「' + (customer.value?.company_name || '该客户') + '」对话...')
}

const openFollowDialog = () => {
  followDialogVisible.value = true
}

const handleFollowSuccess = async () => {
  followDialogVisible.value = false
  activeTab.value = 'followup'
  await loadTabData()
}

function handleNextStepAction(action: string, data?: any) {
  console.log('下一步操作:', action, data)
  if (action === 'follow') {
    openFollowDialog()
  } else if (action === 'call' && customer.value?.phone) {
    handleQuickCall()
  }
}

watch(activeTab, loadTabData)
onMounted(() => { loadCustomer(); loadTabData(); loadRelatedSummaries() })
</script>

<style scoped>
.page-container { padding: 10px !important; padding-bottom: 80px !important; }

/* R12: 交付/续费/回访摘要 + R13: 联系状态 */
.delivery-renewal-summary-row {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 6px;
  margin-bottom: 8px !important;
}
.summary-mini-card {
  display: flex;
  align-items: center;
  gap: 6px;
  padding: 6px 10px !important;
  background: #fafbfc;
  border: 1px solid #ebeef5;
  border-radius: 6px;
  cursor: pointer;
  transition: all 0.2s;
}
.summary-mini-card:hover { border-color: #409eff; box-shadow: 0 2px 8px rgba(64,158,255,.15); transform: translateY(-1px); }
.smc-icon { font-size: 18px !important; flex-shrink: 0; }
.smc-body { display: flex; flex-direction: column; gap: 0px; }
.smc-label { font-size: 11px !important; color: #909399; }
.smc-value { font-size: 12px !important; font-weight: 600; color: #303133; }
.text-primary { color: #409EFF !important; }
.text-success { color: #67C23A !important; }
.text-warning { color: #E6A23C !important; }
.text-danger { color: #F56C6C !important; }
.text-muted { color: #909399 !important; }
/* R13: 联系状态卡片颜色 */
.contact-status-contacted { background: #f0f9eb !important; border-color: #c2e7b0 !important; }
.contact-status-stale { background: #fdf6ec !important; border-color: #f5dab1 !important; }
.contact-status-uncontacted { background: #f4f4f5 !important; border-color: #dcdfe6 !important; }
@media (max-width: 720px) {
  .delivery-renewal-summary-row { grid-template-columns: 1fr; }
}

/* ===== 客户画像卡片 ===== */
.profile-card { margin-bottom: 16px; }
.profile-main { display: flex; align-items: center; gap: 24px; flex-wrap: wrap; }
.profile-left { display: flex; align-items: center; gap: 14px; min-width: 220px; }
.company-logo {
  width: 60px; height: 60px; border-radius: 50%;
  background: linear-gradient(135deg, #409EFF, #66b1ff);
  display: flex; align-items: center; justify-content: center;
  flex-shrink: 0;
}
.logo-text { color: #fff; font-size: 24px; font-weight: bold; }
.company-info { display: flex; flex-direction: column; gap: 4px; }
.company-name-row { display: flex; align-items: center; gap: 8px; }
.company-name-row h2 { margin: 0; font-size: 18px; }
.company-sub { color: #909399; font-size: 13px; }

/* 核心数据 */
.profile-center { flex: 1; min-width: 280px; }
.stat-grid { display: grid; grid-template-columns: repeat(4, 1fr); gap: 12px; }
.stat-item { text-align: center; padding: 8px 4px; background: #f8f9fc; border-radius: 8px; }
.stat-value { font-size: 14px; font-weight: 600; color: #303133; margin-bottom: 2px; word-break: break-all; }
.stat-label { font-size: 12px; color: #909399; }

/* 操作按钮组 */
.profile-right { min-width: 240px; }
.action-group { display: flex; gap: 6px; flex-wrap: wrap; justify-content: flex-end; }

/* 标签云 */
.tag-cloud-row { margin-top: 14px; padding-top: 14px; border-top: 1px solid #ebeef5; display: flex; gap: 8px; flex-wrap: wrap; }
.cloud-tag { border-radius: 12px; }
.industry-tag { background-color: #ecf5ff; color: #409EFF; border-color: #d9ecff; }

/* ===== 概览统计卡片 ===== */
.overview-cards { display: grid; grid-template-columns: repeat(4, 1fr); gap: 8px !important; margin-bottom: 0px; }
.overview-card { transition: transform .2s; cursor: default; }
.overview-card:hover { transform: translateY(-2px); }
.ov-header { display: flex; align-items: center; gap: 6px; margin-bottom: 4px !important; }
.ov-icon { width: 24px !important; height: 24px !important; border-radius: 6px; display: flex; align-items: center; justify-content: center; color: #fff; font-size: 12px !important; }
.ov-icon-opp { background: linear-gradient(135deg, #409EFF, #66b1ff); }
.ov-icon-contract { background: linear-gradient(135deg, #67C23A, #85ce61); }
.ov-icon-follow { background: linear-gradient(135deg, #E6A23C, #ebb563); }
.ov-icon-renewal { background: linear-gradient(135deg, #F56C6C, #f78989); }
.ov-title { font-size: 11px !important; color: #606266; font-weight: 500; }
.ov-body { padding: 2px 0 !important; }
.ov-big-num { font-size: 20px !important; font-weight: 700; color: #303133; line-height: 1.2; }
.ov-unit { font-size: 11px !important; color: #909399; font-weight: normal; margin-left: 2px; }
.ov-sub { font-size: 11px !important; color: #606266; margin-top: 2px !important; }
.ov-detail { font-size: 10px !important; color: #909399; margin-top: 2px !important; }
.ov-detail b { color: #303133; }

/* ===== Tab相关 ===== */
.tab-card { overflow: visible; }
.tab-actions { margin-bottom: 12px; display: flex; justify-content: flex-end; }
.tab-summary-bar {
  display: flex; justify-content: space-between; align-items: center;
  margin-bottom: 14px; padding: 10px 14px; background: #fafbfc; border-radius: 8px;
  flex-wrap: wrap; gap: 8px;
}
.summary-left { display: flex; align-items: center; gap: 6px; flex-wrap: wrap; }
.summary-item { font-size: 13px; color: #606266; white-space: nowrap; }
.summary-divider { color: #dcdfe6; margin: 0 2px; }
.summary-item b { font-weight: 600; }
.text-primary { color: #409EFF !important; }
.text-success { color: #67C23A !important; }
.text-warning { color: #E6A23C !important; }
.empty-tip { text-align: center; color: #999; padding: 24px; }

.flybird-link {
  margin-left: 8px; color: #409EFF; text-decoration: none; display: inline-flex; align-items: center;
}
.flybird-link:hover { color: #66b1ff; }

/* 商机阶段进度条 */
.stage-cell { display: flex; flex-direction: column; gap: 4px; }
.stage-progress { width: 100%; }
.stage-bar { height: 6px; background: #ebeef5; border-radius: 3px; overflow: hidden; }
.stage-fill { height: 100%; background: linear-gradient(90deg, #409EFF, #66b1ff); border-radius: 3px; transition: width .3s; }
.highlight-big-amount { background-color: #fffbe6 !important; font-weight: 700; }

/* 合同环形进度条 & 到期标橙 */
.payment-cell { display: flex; align-items: center; gap: 8px; }
.ring-progress { position: relative; width: 34px; height: 34px; flex-shrink: 0; }
.ring-svg { width: 100%; height: 100%; transform: rotate(-90deg); }
.ring-text {
  position: absolute; top: 50%; left: 50%; transform: translate(-50%, -50%);
  font-size: 9px; color: #606266; font-weight: 600;
}
.payment-text { font-size: 11px; color: #909399; min-width: 30px; }
.expired-row { background-color: #fdf6ec !important; }
.expired-row td { color: #E6A23C !important; }

/* 回访星级 & 问题标记 */
.star-display { letter-spacing: 1px; }
.star-num { color: #909399; font-size: 12px; margin-left: 4px; }
.problem-followup { background-color: #fef0f0 !important; }

/* ===== 时间线 ===== */
.timeline-container { padding: 8px 4px; max-height: 500px; overflow-y: auto; }
.tl-content { padding: 4px 0; }
.tl-type-tag { margin-bottom: 4px; }
.tl-summary { font-size: 14px; color: #303133; line-height: 1.5; }
.tl-operator { font-size: 12px; color: #909399; margin-top: 4px; }

/* ===== 统计图表 ===== */
.charts-area { padding: 4px 0; }
.chart-row { display: grid; grid-template-columns: 1fr 1fr; gap: 16px; margin-bottom: 16px; }
.chart-card { min-height: 260px; }
.chart-full { grid-column: 1 / -1; }

.bar-chart { display: flex; height: 180px; padding: 0 8px; }
.bar-chart-y { display: flex; flex-direction: column; justify-content: space-between; padding-right: 8px; width: 24px; }
.y-label { font-size: 11px; color: #909399; text-align: right; line-height: 1; }
.bar-chart-bars { flex: 1; display: flex; align-items: flex-end; gap: 8px; }
.bar-col { flex: 1; display: flex; flex-direction: column; align-items: center; height: 100%; justify-content: flex-end; }
.bar-wrapper { width: 100%; height: 140px; display: flex; align-items: flex-end; }
.bar-fill { width: 70%; background: linear-gradient(180deg, #409EFF, #79bbff); border-radius: 4px 4px 0 0; min-height: 4px; transition: height .3s; }
.x-label { font-size: 11px; color: #909399; margin-top: 6px; }

.pie-chart-wrap { display: flex; align-items: center; gap: 24px; justify-content: center; padding: 12px 0; }
.pie-circle { width: 130px; height: 130px; border-radius: 50%; flex-shrink: 0; }
.pie-legend { display: flex; flex-direction: column; gap: 8px; }
.pie-legend-item { display: flex; align-items: center; gap: 8px; font-size: 13px; }
.pie-color-dot { width: 12px; height: 12px; border-radius: 3px; flex-shrink: 0; }
.empty-small { color: #999; font-size: 13px; }

.line-chart-wrap { padding: 10px 0; }
.line-svg { width: 100%; height: 200px; }
.trend-x-labels { display: flex; justify-content: space-around; margin-top: 4px; }
.trend-x-labels span { font-size: 11px; color: #909399; }

/* ===== 悬浮跟进按钮 ===== */
.float-follow-btn {
  position: fixed; right: 32px; bottom: 32px; z-index: 999;
  display: flex; align-items: center; gap: 6px;
  padding: 12px 20px; border-radius: 24px;
  background: linear-gradient(135deg, #409EFF, #337ecc);
  color: #fff; font-size: 14px; font-weight: 500;
  cursor: pointer; box-shadow: 0 4px 16px rgba(64,158,255,.35);
  transition: all .25s; user-select: none;
}
.float-follow-btn:hover {
  transform: translateY(-2px);
  box-shadow: 0 6px 22px rgba(64,158,255,.45);
}
.float-follow-btn:active { transform: scale(.96); }

@media (max-width: 1100px) {
  .overview-cards { grid-template-columns: repeat(2, 1fr); }
  .profile-main { flex-direction: column; align-items: flex-start; }
  .profile-right { width: 100%; }
  .profile-center { width: 100%; }
  .stat-grid { grid-template-columns: repeat(4, 1fr); }
}
@media (max-width: 720px) {
  .page-container { padding: 12px; padding-bottom: 80px; }
  .overview-cards { grid-template-columns: 1fr; gap: 12px; }
  .ov-big-num { font-size: 22px; }
  .chart-row { grid-template-columns: 1fr; }

  /* 悬浮按钮移动端适配 */
  .float-follow-btn {
    bottom: 16px; right: 16px;
    padding: 10px 16px;
    font-size: 13px;
  }

  /* Tab内表格横向滚动 */
  .el-table { font-size: 12px; }
  .tab-summary-bar { flex-direction: column; gap: 8px; align-items: flex-start; }

  /* 描述列表适配 */
  .el-descriptions { font-size: 13px; }
  .el-descriptions__label { width: 80px !important; }
}
</style>
