<template>
  <div class="dashboard">
    <div class="page-header">
      <div>
        <h1 class="page-title">工作台</h1>
        <p class="page-desc">欢迎回来，{{ userStore.userInfo.real_name || '用户' }}</p>
      </div>
      <div class="header-actions">
        <NotificationCenter />
        <el-tag v-if="userStore.userInfo.role === 'admin' || userStore.userInfo.role === 'sales_manager'" type="success" effect="dark" size="large">管理员视图</el-tag>
        <el-tag v-else type="primary" effect="dark" size="large">销售视图</el-tag>
      </div>
    </div>

    <!-- R4: 全局Loading + 骨架屏（消除白屏闪烁） -->
    <div v-if="isInitializing" class="dashboard-loading-wrapper">
      <el-skeleton :rows="5" animated class="skeleton-stat-grid">
        <template #template>
          <div class="skeleton-grid">
            <el-skeleton-item v-for="i in 4" :key="i" variant="h3" class="skeleton-stat-card" />
          </div>
        </template>
      </el-skeleton>
      <el-skeleton :rows="8" animated class="skeleton-content" />
    </div>

    <!-- 网络错误提示条 -->
    <transition name="el-fade-in">
      <el-alert v-if="loadError && !isInitializing" :type="errorType" closable @close="clearError"
        show-icon style="margin-bottom: 16px;">
        <template #title>{{ errorTitle }}</template>
        <div class="error-alert-content">
          <span class="error-alert-msg">{{ errorMessage }}</span>
          <el-button type="primary" size="small" @click="retryAllLoads">重新加载</el-button>
        </div>
      </el-alert>
    </transition>

    <!-- 正常内容区域（数据加载完成后显示） -->
    <div v-if="!isInitializing">

    <!-- 统计卡片 -->
    <div class="stat-grid">
      <div class="stat-card" style="--accent: #6366f1">
        <div class="stat-icon-wrap" aria-hidden="true"><el-icon :size="24"><User /></el-icon></div>
        <div class="stat-body">
          <div class="stat-label">客户总数</div>
          <div class="stat-value">{{ stats.totalCustomers }}</div>
          <div class="stat-trend">本月新增 <strong>{{ stats.newCustomersMonth }}</strong></div>
        </div>
      </div>
      <div class="stat-card" style="--accent: #f59e0b">
        <div class="stat-icon-wrap" aria-hidden="true"><el-icon :size="24"><UserFilled /></el-icon></div>
        <div class="stat-body">
          <div class="stat-label">公海客户</div>
          <div class="stat-value">{{ stats.seaCustomers }}</div>
          <div class="stat-trend">可领取客户</div>
        </div>
      </div>
      <div class="stat-card" style="--accent: #10b981">
        <div class="stat-icon-wrap" aria-hidden="true"><el-icon :size="24"><Notebook /></el-icon></div>
        <div class="stat-body">
          <div class="stat-label">本月合同</div>
          <div class="stat-value">{{ stats.monthContracts }}</div>
          <div class="stat-trend">总额 ¥{{ formatNum(stats.totalContractAmount) }}</div>
        </div>
      </div>
      <div class="stat-card" style="--accent: #ef4444">
        <div class="stat-icon-wrap"><el-icon :size="24"><Money /></el-icon></div>
        <div class="stat-body">
          <div class="stat-label">本月回款</div>
          <div class="stat-value">¥{{ formatNum(stats.monthPayment) }}</div>
          <div class="stat-trend">赢单 {{ stats.wonOpportunities }}</div>
        </div>
      </div>
    </div>

    <!-- R10: 团队周报快速生成（独立全宽板块） -->
    <div class="weekly-report-section">
      <TeamWeeklyReport
        :compact="true"
        @member-click="handleMemberClick"
        @export="handleWeeklyExport"
      />
    </div>

    <!-- 管理员/老板视图：团队概览 -->
    <div v-if="isAdmin && teamOverview" class="team-overview">
      <div class="content-card">
        <div class="card-header">
          <span class="card-title">团队概览</span>
          <span class="card-subtitle">{{ currentMonth }}月</span>
        </div>
        <div class="team-stats-grid">
          <div class="team-stat-item">
            <div class="team-stat-value">{{ teamOverview.team_size }}</div>
            <div class="team-stat-label">团队人数</div>
          </div>
          <div class="team-stat-item">
            <div class="team-stat-value">{{ teamOverview.new_customers_month }}</div>
            <div class="team-stat-label">本月新增客户</div>
          </div>
          <div class="team-stat-item">
            <div class="team-stat-value">¥{{ formatNum(teamOverview.month_contract_amount) }}</div>
            <div class="team-stat-label">本月合同额</div>
          </div>
          <div class="team-stat-item">
            <div class="team-stat-value">¥{{ formatNum(teamOverview.month_payments) }}</div>
            <div class="team-stat-label">本月回款</div>
          </div>
          <div class="team-stat-item highlight">
            <div class="team-stat-value" :style="{color: teamOverview.completion_rate >= 80 ? '#10b981' : '#f59e0b'}">{{ teamOverview.completion_rate }}%</div>
            <div class="team-stat-label">目标完成率</div>
          </div>
        </div>

        <!-- R8: 增强版销售排行入口 -->
        <div v-if="teamOverview.sales_ranking?.length" class="ranking-enhanced-entry">
          <div class="re-header">
            <span class="card-title">🏆 团队业绩排行</span>
            <el-button type="primary" size="small" @click="$router.push('/sales-ranking')">
              完整排行分析 →
            </el-button>
          </div>

          <!-- 保留精简TOP3展示 -->
          <div v-if="teamOverview.sales_ranking?.length" class="top3-preview">
            <div v-for="(item, index) in teamOverview.sales_ranking.slice(0, 3)" :key="index" class="top3-item">
              <div class="top3-rank" :class="'rank-' + (index + 1)">{{ index + 1 }}</div>
              <div class="top3-info">
                <span class="top3-name">{{ item.name }}</span>
                <span class="top3-amount">¥{{ formatNum(item.contract_amount) }}</span>
              </div>
              <div class="top3-bar-wrap">
                <div class="top3-bar" :style="{ width: Math.min(item.completion_rate, 100) + '%' }"></div>
              </div>
              <span class="top3-pct">{{ item.completion_rate }}%</span>
            </div>
          </div>
        </div>
      </div>
    </div>

    <div class="content-grid">
      <!-- 快捷入口 -->
      <div class="content-card">
        <div class="card-header">
          <span class="card-title">快捷入口</span>
        </div>
        <div class="quick-grid">
          <button type="button" class="quick-item" @click="$router.push('/customer')" aria-label="客户管理">
            <div class="quick-icon" style="background: #eef2ff; color: #6366f1"><el-icon :size="20"><User /></el-icon></div>
            <span>客户管理</span>
          </button>
          <button type="button" class="quick-item" @click="$router.push('/lead')" aria-label="线索管理">
            <div class="quick-icon" style="background: #fef3c7; color: #d97706"><el-icon :size="20"><Connection /></el-icon></div>
            <span>线索管理</span>
          </button>
          <button type="button" class="quick-item" @click="$router.push('/opportunity')" aria-label="商机管理">
            <div class="quick-icon" style="background: #ecfdf5; color: #059669"><el-icon :size="20"><TrendCharts /></el-icon></div>
            <span>商机管理</span>
          </button>
          <button type="button" class="quick-item" @click="$router.push('/contract')" aria-label="合同管理">
            <div class="quick-icon" style="background: #fef2f2; color: #dc2626"><el-icon :size="20"><Notebook /></el-icon></div>
            <span>合同管理</span>
          </button>
          <button type="button" class="quick-item" @click="$router.push('/follow-up')" aria-label="客户回访">
            <div class="quick-icon" style="background: #f0fdf4; color: #16a34a"><el-icon :size="20"><Phone /></el-icon></div>
            <span>客户回访</span>
          </button>
          <button type="button" class="quick-item" @click="$router.push('/reminder')" aria-label="日程提醒">
            <div class="quick-icon" style="background: #fefce8; color: #ca8a04"><el-icon :size="20"><Bell /></el-icon></div>
            <span>日程提醒</span>
          </button>
        </div>
      </div>

      <!-- 智能待办 -->
      <div class="content-card">
        <div class="card-header">
          <span class="card-title">智能待办</span>
          <el-badge :value="todoCount" v-if="todoCount > 0" />
          <el-button text type="primary" size="small" @click="$router.push('/reminder')">查看全部</el-button>
        </div>
        <div class="todo-list" v-loading="todoLoading">
          <div v-if="todos.length === 0" class="empty-state">
            <el-icon :size="32" color="#d1d5db"><CircleCheck /></el-icon>
            <p>暂无待办事项</p>
          </div>
          <button v-for="item in todos" :key="item.id" type="button" class="todo-item" @click="handleTodoClick(item)" :aria-label="'待办: ' + item.title">
            <div class="todo-dot" :class="item.priority"></div>
            <div class="todo-content">
              <div class="todo-title">
                <el-tag size="small" effect="plain" class="todo-type">{{ item.type_label }}</el-tag>
                <span class="todo-text">{{ item.title }}</span>
              </div>
              <div class="todo-desc" v-if="item.content">{{ item.content }}</div>
            </div>
            <div class="todo-time" v-if="item.time">{{ item.time }}</div>
          </button>
        </div>
      </div>
    </div>

    <!-- 客户跟进预警 -->
    <div class="content-card follow-alert-card" v-if="!isAdmin">
      <div class="card-header">
        <span class="card-title">
          <el-icon color="#f59e0b"><Warning /></el-icon>
          客户跟进预警
        </span>
        <el-button text type="primary" size="small" @click="$router.push('/customer')">查看全部</el-button>
      </div>
      <div v-if="followAlerts.length === 0" class="empty-state">
        <el-icon :size="32" color="#d1d5db"><CircleCheck /></el-icon>
        <p>暂无跟进预警，继续保持！</p>
      </div>
      <div v-else class="alert-list">
        <div v-for="item in followAlerts.slice(0, 5)" :key="item.id" class="alert-item">
          <div class="alert-info">
            <span class="alert-name">{{ item.company_name }}</span>
            <el-tag size="small" :type="getAlertType(item.no_follow_days)">{{ item.no_follow_days }}天未跟进</el-tag>
          </div>
          <el-button type="primary" link size="small" @click="quickFollow(item)">立即跟进</el-button>
        </div>
      </div>
    </div>
    </div> <!-- End: 正常内容区域 -->

    <!-- R6: 管理员专属面板 -->
    <div v-if="isAdmin">
      <!-- 管理员：系统健康监控 -->
      <div class="system-health-panel">
        <div class="content-card">
          <div class="card-header">
            <span class="card-title">🖥️ 系统健康监控</span>
            <div class="health-header-actions">
              <el-switch
                v-model="healthAutoRefresh"
                active-text="自动"
                inactive-text=""
                size="small"
                style="--el-switch-on-color: #10b981; margin-right: 8px;"
                @change="toggleHealthAutoRefresh"
                aria-label="系统健康监控自动刷新开关"
              />
              <el-select v-model="healthRefreshInterval" size="small" style="width: 80px" :disabled="!healthAutoRefresh" @change="startHealthTimer" aria-label="刷新间隔选择">
                <el-option label="30s" :value="30" />
                <el-option label="60s" :value="60" />
                <el-option label="5min" :value="300" />
              </el-select>
              <el-button text type="primary" size="small" @click="refreshHealthData">🔄 刷新</el-button>
            </div>
          </div>
          <div class="health-grid">
            <div class="health-item" :class="healthStatus.onlineUsers.status">
              <div class="health-icon"><el-icon :size="20"><UserFilled /></el-icon></div>
              <div class="health-body">
                <div class="health-value">{{ healthData.onlineUsers }}</div>
                <div class="health-label">在线用户</div>
              </div>
              <div class="health-indicator" :class="healthStatus.onlineUsers.status"></div>
            </div>
            <div class="health-item" :class="healthStatus.apiResponse.status">
              <div class="health-icon"><el-icon :size="20"><Timer /></el-icon></div>
              <div class="health-body">
                <div class="health-value">{{ healthData.apiResponse }}ms</div>
                <div class="health-label">API响应时间</div>
              </div>
              <div class="health-indicator" :class="healthStatus.apiResponse.status"></div>
            </div>
            <div class="health-item" :class="healthStatus.database.status">
              <div class="health-icon"><el-icon :size="20"><Coin /></el-icon></div>
              <div class="health-body">
                <div class="health-value">{{ healthData.database }}</div>
                <div class="health-label">数据库状态</div>
              </div>
              <div class="health-indicator" :class="healthStatus.database.status"></div>
            </div>
            <div class="health-item" :class="healthStatus.diskSpace.status">
              <div class="health-icon"><el-icon :size="20"><FolderOpened /></el-icon></div>
              <div class="health-body">
                <div class="health-value">{{ healthData.diskSpace }}%</div>
                <div class="health-label">磁盘使用率</div>
              </div>
              <div class="health-indicator" :class="healthStatus.diskSpace.status"></div>
            </div>
            <div class="health-item" :class="healthStatus.errorRate.status">
              <div class="health-icon"><el-icon :size="20"><Warning /></el-icon></div>
              <div class="health-body">
                <div class="health-value">{{ healthData.errorRate }}%</div>
                <div class="health-label">错误率</div>
              </div>
              <div class="health-indicator" :class="healthStatus.errorRate.status"></div>
            </div>
          </div>
        </div>
      </div>

      <!-- 管理员：操作日志速览 -->
      <div class="content-card admin-log-card">
        <div class="card-header">
          <span class="card-title">📋 最近系统活动</span>
          <el-button text type="primary" size="small" @click="$router.push('/system/log')">查看全部</el-button>
        </div>
        <div v-if="recentLogs.length === 0" class="empty-state">
          <el-icon :size="32" color="#d1d5db"><Document /></el-icon>
          <p>暂无最近活动</p>
        </div>
        <div v-else class="log-list">
          <div v-for="(log, idx) in recentLogs.slice(0, 8)" :key="idx" class="log-item">
            <div class="log-dot" :class="log.type || 'info'"></div>
            <div class="log-content">
              <span class="log-text">{{ log.action || log.description || '系统操作' }}</span>
              <span class="log-user" v-if="log.user_name">— {{ log.user_name }}</span>
            </div>
            <span class="log-time">{{ formatLogTime(log.created_at || log.timestamp || '') }}</span>
          </div>
        </div>
      </div>
    </div>

    <!-- R6: 经理专属面板 -->
    <div v-else-if="isManager && !isAdmin">
      <!-- R8: 团队工作负载热力图 -->
      <TeamWorkloadPanel
        :loading="teamLoading"
        :show-trend="true"
        @member-click="handleMemberClick"
        @reassign="handleReassign"
      />

      <!-- R10: 任务指派对话框 -->
      <el-dialog v-model="reassignDialogVisible" title="🔄 工作负载调配" width="650px" destroy-on-close>
        <div v-loading="reassignLoading">
          <!-- 被调配成员信息 -->
          <div class="reassign-member-info" v-if="reassignTargetMember">
            <el-tag type="warning" size="large">被调配成员：{{ reassignTargetMember.real_name || reassignTargetMember.name || '成员' + reassignTargetMember.user_id }}</el-tag>
            <span class="reassign-hint">当前待办/进行中项目将显示在下方列表</span>
          </div>

          <!-- 可转移的项目列表 -->
          <div class="reassign-section">
            <div class="section-label">📋 选择要转移的项目：</div>
            <el-checkbox-group v-model="reassignSelectedItems" v-if="reassignSourceItems.length > 0">
              <div v-for="item in reassignSourceItems" :key="item.id" class="reassign-item">
                <el-checkbox :label="item" :value="item">
                  <span class="item-name">{{ item.name || item.title || item.company_name || '项目 #' + item.id }}</span>
                  <el-tag size="small" :type="item.status === 'pending' ? 'warning' : 'primary'">{{ item.status === 'pending' ? '待办' : '进行中' }}</el-tag>
                </el-checkbox>
              </div>
            </el-checkbox-group>
            <el-empty v-else description="暂无可转移的项目" :image-size="60" />
          </div>

          <!-- 目标成员选择器 -->
          <div class="reassign-section">
            <div class="section-label">👤 选择目标成员：</div>
            <el-select
              v-model="reassignSelectedTarget"
              placeholder="请选择接收任务的成员"
              style="width: 100%"
              filterable
            >
              <el-option
                v-for="member in reassignTargetMembers"
                :key="member.user_id"
                :label="member.real_name || member.name"
                :value="member.user_id"
              >
                <span>{{ member.real_name || member.name }}</span>
                <span style="color: #909399; font-size: 12px; margin-left: 8px;">(当前{{ member.item_count || 0 }}项)</span>
              </el-option>
            </el-select>
          </div>

          <!-- 调配原因输入框 -->
          <div class="reassign-section">
            <div class="section-label">📝 调配原因（选填）：</div>
            <el-input
              v-model="reassignReason"
              type="textarea"
              :rows="2"
              placeholder="请输入调配原因，便于后续追踪..."
              maxlength="200"
              show-word-limit
            />
          </div>
        </div>

        <template #footer>
          <el-button @click="closeReassignDialog">取消</el-button>
          <el-button
            type="primary"
            @click="confirmReassign"
            :loading="reassignLoading"
            :disabled="!reassignSelectedTarget || reassignSelectedItems.length === 0"
          >
            确认调配
          </el-button>
        </template>
      </el-dialog>

      <!-- 经理：审批队列预览 -->
      <div class="content-card manager-approval-card">
        <div class="card-header">
          <span class="card-title">⚡ 待我审批</span>
          <el-badge :value="pendingApprovalCount" v-if="pendingApprovalCount > 0" />
          <el-button text type="primary" size="small" @click="$router.push('/approval')">处理审批</el-button>
        </div>
        <div v-if="pendingApprovals.length === 0" class="empty-state">
          <el-icon :size="32" color="#d1d5db"><CircleCheck /></el-icon>
          <p>暂无待审批事项 ✨</p>
        </div>
        <div v-else class="approval-list">
          <!-- R10: 批量操作栏 -->
          <div v-if="selectedApprovals.length > 0" class="approval-batch-bar">
            <span class="batch-info">已选 <strong>{{ selectedApprovals.length }}</strong> 项</span>
            <el-button-group size="small">
              <el-button type="success" @click="batchApproveSelected">✓ 全部通过</el-button>
              <el-button type="danger" @click="batchRejectSelected">✗ 全部驳回</el-button>
            </el-button-group>
            <el-button size="small" @click="selectedApprovals = []">取消</el-button>
          </div>

          <div v-for="item in pendingApprovals.slice(0, 5)" :key="item.id" class="approval-item" :class="{ 'is-selected': selectedApprovals.includes(item) }">
            <el-checkbox
              :model-value="selectedApprovals.includes(item)"
              @change="(val: boolean) => toggleApprovalSelection(item, val)"
              class="approval-checkbox"
              aria-label="选择此审批项"
            />
            <div class="approval-info">
              <el-tag size="small" :type="getApprovalType(item.type)">{{ item.type_label || item.type }}</el-tag>
              <span class="approval-title">{{ item.title || item.subject || '审批项' }}</span>
            </div>
            <div class="approval-meta">
              <span class="approval-applicant">{{ item.applicant_name || item.creator_name || '申请人' }}</span>
              <el-button-group size="small">
                <el-button type="success" @click="quickApprove(item)">✓ 通过</el-button>
                <el-button type="danger" @click="quickReject(item)">✗ 驳回</el-button>
              </el-button-group>
            </div>
          </div>
        </div>
      </div>

      <!-- 经理：团队目标进度 -->
      <div class="content-card manager-goal-card">
        <div class="card-header">
          <span class="card-title">🎯 团队目标追踪</span>
          <span class="card-subtitle">{{ currentMonth }}月</span>
        </div>
        <div class="goal-progress-list">
          <div v-for="goal in teamGoals" :key="goal.name" class="goal-item">
            <div class="goal-header">
              <span class="goal-name">{{ goal.label }}</span>
              <span class="goal-value"><strong>{{ goal.current }}</strong> / {{ goal.target }} {{ goal.unit }}</span>
            </div>
            <el-progress
              :percentage="goal.percent"
              :color="goal.percent >= 80 ? '#10b981' : goal.percent >= 50 ? '#f59e0b' : '#ef4444'"
              :stroke-width="8"
              style="margin-top:8px;"
            />
          </div>
        </div>
      </div>

      <!-- 经理：风险预警 -->
      <div class="content-card manager-risk-card" v-if="teamRisks.length > 0">
        <div class="card-header">
          <span class="card-title">⚠️ 团队风险预警</span>
        </div>
        <div class="risk-list">
          <div v-for="(risk, idx) in teamRisks.slice(0, 4)" :key="idx" class="risk-item" :class="risk.level">
            <div class="risk-icon">{{ risk.level === 'high' ? '🔴' : risk.level === 'medium' ? '🟡' : '🟢' }}</div>
            <div class="risk-body">
              <div class="risk-title">{{ risk.title }}</div>
              <div class="risk-desc">{{ risk.description }}</div>
            </div>
            <el-button v-if="risk.action_url" type="primary" link size="small" @click="$router.push(risk.action_url)">查看</el-button>
          </div>
        </div>
      </div>

      <!-- R12: 续费预警 -->
      <el-card class="content-card renewal-alert-card" v-if="renewalAlerts.length > 0">
        <template #header><span>⏰ 续费预警</span></template>
        <div class="renewal-alert-items">
          <div v-for="(item, idx) in renewalAlerts.slice(0, 4)" :key="idx" class="renewal-alert-item">
            <span class="ra-name">{{ item.name }}</span>
            <el-tag :type="item.days <= 15 ? 'danger' : item.days <= 30 ? 'warning' : 'info'" size="small">
              {{ item.days }}天后到期
            </el-tag>
          </div>
        </div>
      </el-card>
    </div>

    <!-- R6: 业务员专属面板 -->
    <div v-else>
      <!-- R8: 今日工作台（智能待办排序） -->
      <TodayWorkbench
        :compact="true"
        :max-items="5"
        :show-calendar="false"
        @item-click="handleTodoClick"
        @item-complete="handleTodoComplete"
        @quick-action="handleQuickAction"
      />

      <!-- 业务员：个人KPI卡片 -->
      <div class="personal-kpi-section">
        <div class="kpi-grid">
          <div class="kpi-card kpi-primary">
            <div class="kpi-header">
              <span class="kpi-label">今日活动</span>
              <el-tag size="small" effect="plain" :type="kpi.todayActivities >= 10 ? 'success' : 'warning'">{{ kpi.todayActivities >= 10 ? '达标' : '加油' }}</el-tag>
            </div>
            <div class="kpi-value">{{ kpi.todayActivities }}</div>
            <div class="kpi-sub">目标: 10次/天 | 电话{{ kpi.todayCalls }} 回访{{ kpi.todayVisits }}</div>
            <div class="kpi-bar-wrap">
              <div class="kpi-bar" :style="{width: Math.min(kpi.todayActivities / 10 * 100, 100) + '%'}"></div>
            </div>
          </div>
          <div class="kpi-card">
            <div class="kpi-header">
              <span class="kpi-label">本月业绩</span>
              <el-tag size="small" effect="plain" :type="kpi.monthProgress >= 100 ? 'success' : 'primary'">{{ kpi.monthProgress }}%</el-tag>
            </div>
            <div class="kpi-value">¥{{ formatNum(kpi.monthAmount) }}</div>
            <div class="kpi-sub">目标 ¥{{ formatNum(kpi.monthTarget) }} | 剩余 {{ daysLeftInMonth }} 天</div>
            <el-progress
              :percentage="Math.min(kpi.monthProgress, 100)"
              :color="kpi.monthProgress >= 100 ? '#10b981' : '#6366f1'"
              :stroke-width="6"
              style="margin-top:8px;"
            />
          </div>
          <div class="kpi-card">
            <div class="kpi-header">
              <span class="kpi-label">商机漏斗</span>
            </div>
            <div class="funnel-mini">
              <div class="funnel-row" v-for="stage in kpi.funnelStages" :key="stage.name">
                <span class="funnel-name">{{ stage.label }}</span>
                <span class="funnel-count">{{ stage.count }}</span>
                <div class="funnel-bar-wrap">
                  <div class="funnel-bar" :style="{width: stage.percent + '%', background: stage.color}"></div>
                </div>
              </div>
            </div>
          </div>
          <div class="kpi-card">
            <div class="kpi-header">
              <span class="kpi-label">待办任务</span>
              <el-badge :value="kpi.pendingTasks" v-if="kpi.pendingTasks > 0" />
            </div>
            <div class="task-brief-list">
              <div v-if="kpi.upcomingTasks.length === 0" class="empty-state kpi-empty">
                <p class="kpi-empty-text">✅ 今日暂无待办</p>
              </div>
              <div v-for="task in kpi.upcomingTasks.slice(0, 3)" :key="task.id" class="task-brief-item">
                <div class="task-dot" :class="task.priority"></div>
                <span class="task-text">{{ task.title }}</span>
                <span class="task-time">{{ task.time }}</span>
              </div>
            </div>
          </div>
        </div>
      </div>

      <!-- 业务员：快捷操作 -->
      <div class="content-card sales-quick-actions">
        <div class="card-header">
          <span class="card-title">⚡ 快捷操作</span>
        </div>
        <div class="action-buttons">
          <el-button type="primary" @click="$router.push('/lead?action=new')">
            <el-icon><Plus /></el-icon> 新建线索
          </el-button>
          <el-button type="success" @click="$router.push('/customer')">
            <el-icon><User /></el-icon> 领取公海客户
          </el-button>
          <el-button type="warning" @click="$router.push('/follow-up')">
            <el-icon><Phone /></el-icon> 记录回访
          </el-button>
          <el-button @click="$router.push('/opportunity?action=new')">
            <el-icon><Plus /></el-icon> 新建商机
          </el-button>
          <el-button type="info" @click="$router.push('/reminder')">
            <el-icon><Bell /></el-icon> 设置提醒
          </el-button>
        </div>
      </div>

      <!-- 业务员：近期联系客户 -->
      <div class="content-card recent-customers-card">
        <div class="card-header">
          <span class="card-title">👥 近期联系客户</span>
          <el-button text type="primary" size="small" @click="$router.push('/customer')">全部客户</el-button>
        </div>
        <div v-if="recentCustomers.length === 0" class="empty-state">
          <p>暂无客户记录，快去领取公海客户吧！</p>
        </div>
        <div v-else class="recent-customer-list">
          <button v-for="cust in recentCustomers.slice(0, 6)" :key="cust.id" type="button" class="recent-customer-item" @click="$router.push('/customer/' + cust.id)" :aria-label="'查看客户: ' + (cust.company_name || cust.name || '')">
            <div class="cust-avatar">{{ (cust.company_name || cust.name || '?').charAt(0) }}</div>
            <div class="cust-info">
              <div class="cust-name">{{ cust.company_name || cust.name }}</div>
              <div class="cust-contact">{{ cust.contact_name || cust.phone || '' }}</div>
            </div>
            <div class="cust-last-contact">
              <span class="last-time">{{ formatRelativeTime(cust.last_contact_time || cust.updated_at || '') }}</span>
            </div>
          </button>
        </div>
      </div>

      <!-- R8: 个人转化漏斗 -->
      <div v-if="isSalesperson || isManager" class="content-card funnel-integration-card">
        <div class="card-header">
          <span class="card-title">🔄 {{ isSalesperson ? '我的' : '团队' }}转化漏斗</span>
          <el-button text type="primary" size="small" @click="$router.push('/performance')">
            详细分析 →
          </el-button>
        </div>
        <PersonalFunnel
          :compact="true"
          :show-stuck-details="!isManager"
          @stage-click="handleFunnelStageClick"
        />
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted, onUnmounted, computed } from 'vue'
import { useRouter } from 'vue-router'
import request from '@/api/request'
import { useUserStore } from '@/store/user'
import { ElMessage, ElMessageBox } from 'element-plus'
import {
  User,
  UserFilled,
  Notebook,
  Money,
  Connection,
  TrendCharts,
  Phone,
  Bell,
  Warning,
  CircleCheck,
  Document,
  Plus,
  Timer,
  Coin,
  FolderOpened
} from '@element-plus/icons-vue'
import NotificationCenter from '@/components/common/NotificationCenter.vue'
import TodayWorkbench from '@/components/common/TodayWorkbench.vue'
import PersonalFunnel from '@/components/common/PersonalFunnel.vue'
import TeamWorkloadPanel from '@/components/common/TeamWorkloadPanel.vue'
import TeamWeeklyReport from '@/components/common/TeamWeeklyReport.vue'

const router = useRouter()
const userStore = useUserStore()
const isAdmin = computed(() => ['admin', 'sales_manager'].includes(userStore.userInfo.role))
const currentMonth = new Date().getMonth() + 1

interface TeamOverviewData {
  team_size: number
  new_customers_month: number
  month_contract_amount: number
  month_payments: number
  completion_rate: number
  sales_ranking: Array<{ name: string; contract_amount: number; completion_rate: number }>
}

interface TodoItem {
  id: string | number
  title: string
  content?: string
  priority: 'high' | 'medium' | 'low'
  type_label: string
  type: string
  time?: string
  related_type?: string
  related_id?: string | number
}

interface FollowAlert {
  id: string | number
  company_name: string
  no_follow_days: number
}

interface LogItem {
  type?: string
  action?: string
  description?: string
  user_name?: string
  created_at?: string
  timestamp?: string
}

interface ApprovalItem {
  id: string | number
  type: string
  type_label?: string
  title?: string
  subject?: string
  applicant_name?: string
  creator_name?: string
}

interface TeamRisk {
  level: 'high' | 'medium' | 'low'
  title: string
  description: string
  action_url?: string
}

interface RenewalAlert {
  id?: string | number
  name: string
  days: number
}

interface KpiTask {
  id: string | number
  title: string
  priority: 'high' | 'medium' | 'low'
  time: string
}

interface RecentCustomer {
  id: string | number
  company_name?: string
  name?: string
  contact_name?: string
  phone?: string
  last_contact_time?: string
  updated_at?: string
}

/* ==================== R4: 全局Loading + 网络错误处理系统 ==================== */
const isInitializing = ref(true)
const loadError = ref<{title: string, msg: string, type: string} | null>(null)
const errorMessage = ref('')
const errorTitle = ref('')
const errorType = ref<'error' | 'warning'>('error')
const loadedModules = ref(0)
const totalModules = ref(6)

const isOnline = navigator.onLine
window.addEventListener('online', () => {
  if (loadError.value) retryAllLoads()
})
window.addEventListener('offline', () => {
  setNetworkError('网络连接已断开', '请检查您的网络连接后点击"重新加载"按钮')
})

function setNetworkError(title: string, msg: string, type: 'error' | 'warning' = 'error') {
  loadError.value = { title, msg, type }
  errorTitle.value = title
  errorMessage.value = msg
  errorType.value = type
}

function clearError() {
  loadError.value = null
  errorMessage.value = ''
  errorTitle.value = ''
}

async function safeLoad(loaderName: string, loaderFn: () => Promise<any>) {
  try {
    await loaderFn()
  } catch (e: any) {
    console.error('[' + loaderName + '] 加载失败:', e)
    
    if (!navigator.onLine) {
      setNetworkError('🌐 网络不可用', '无法连接服务器，请检查网络后重试', 'warning')
    } else if (e?.response?.status === 401) {
      setNetworkError('⚠️ 登录已过期', '您的登录已过期，请重新登录', 'warning')
    } else if (e?.response?.status === 403) {
      setNetworkError('🔒 权限不足', '您没有权限查看此数据', 'warning')
    } else if (e?.response?.status >= 500) {
      setNetworkError('🔴 服务器内部错误', '服务器暂时不可用 (' + e.response.status + ')，请稍后重试')
    } else if (e.code === 'ECONNABORTED' || e.message?.includes('timeout')) {
      setNetworkError('⏰ 请求超时', '服务器响应超时，请检查网络或稍后重试', 'warning')
    } else {
      setNetworkError('⚠️ 数据加载异常', e.message || '未知错误，请尝试刷新页面')
    }
  } finally {
    loadedModules.value++
    checkAllLoaded()
  }
}

function checkAllLoaded() {
  if (loadedModules.value >= totalModules.value && isInitializing.value) {
    setTimeout(() => {
      isInitializing.value = false
    }, 300)
  }
}

async function retryAllLoads() {
  clearError()
  loadedModules.value = 0
  isInitializing.value = true

  await Promise.allSettled([
    loadDashboard(),
    loadSeaCustomers(),
    loadMonthPayment(),
    loadTodos(),
    loadTeamOverview(),
    loadFollowAlerts(),
    loadSystemHealth(),
    loadRecentLogs(),
    loadPendingApprovals(),
    loadTeamGoals(),
    loadTeamRisks(),
    loadPersonalKPI(),
    loadRecentCustomers()
  ])
}

const stats = ref({
  totalCustomers: 0, seaCustomers: 0, newCustomersMonth: 0,
  monthContracts: 0, totalContractAmount: 0, monthPayment: 0, wonOpportunities: 0
})

const todos = ref<TodoItem[]>([])
const todoLoading = ref(false)
const todoCount = computed(() => todos.value.filter(t => t.priority === 'high').length)

const teamOverview = ref<TeamOverviewData | null>(null)
const followAlerts = ref<FollowAlert[]>([])

/* ==================== R6: 三角色自适应 ==================== */
const isManager = computed(() => userStore.userInfo.role === 'sales_manager')
const isSalesperson = computed(() => !isAdmin.value && !isManager.value)

const healthData = ref({
  onlineUsers: '--',
  apiResponse: '--',
  database: '正常',
  diskSpace: '--',
  errorRate: '--'
})
const healthStatus = ref({
  onlineUsers: { status: 'loading', label: '检测中...' },
  apiResponse: { status: 'loading', label: '检测中...' },
  database: { status: 'loading', label: '检测中...' },
  diskSpace: { status: 'loading', label: '检测中...' },
  errorRate: { status: 'loading', label: '检测中...' }
})
const recentLogs = ref<LogItem[]>([])

const healthAutoRefresh = ref(false)
const healthRefreshInterval = ref(30)
let healthTimer: ReturnType<typeof setInterval> | null = null

const pendingApprovals = ref<ApprovalItem[]>([])
const pendingApprovalCount = computed(() => pendingApprovals.value.length)

const teamGoals = ref([
  { name: 'revenue', label: '合同金额', current: 0, target: 0, unit: '万元', percent: 0 },
  { name: 'new_customers', label: '新客户数', current: 0, target: 0, unit: '家', percent: 0 },
  { name: 'payment', label: '回款额', current: 0, target: 0, unit: '万元', percent: 0 }
])
const teamRisks = ref<TeamRisk[]>([])

const renewalAlerts = ref<RenewalAlert[]>([])
const loadRenewalAlerts = async () => {
  try {
    const res = await getRenewalList({ days: 90, limit: 6 }).catch(() => ({ data: { items: [] } }))
    const items = res.data?.items || []
    renewalAlerts.value = items.map((c: any) => ({
      id: c.id,
      name: c.customer_name || c.contract_name || '未知合同',
      days: Math.ceil((new Date(String(c.end_date || c.expiry_date || '')).getTime() - new Date().getTime()) / (1000*60*60*24))
    })).filter((a: any) => a.days >= 0 && !isNaN(a.days)).sort((a: any, b: any) => a.days - b.days)
  } catch (e) {
    // 续费预警加载失败不影响主功能
  }
}

const kpi = ref({
  todayActivities: 0,
  todayCalls: 0,
  todayVisits: 0,
  monthAmount: 0,
  monthTarget: 0,
  monthProgress: 0,
  pendingTasks: 0,
  funnelStages: [
    { name: 'initial', label: '初步接洽', count: 0, percent: 0, color: '#94a3b8' },
    { name: 'qualified', label: '资格确认', count: 0, percent: 0, color: '#6366f1' },
    { name: 'proposal', label: '方案报价', count: 0, percent: 0, color: '#f59e0b' },
    { name: 'negotiation', label: '商务谈判', count: 0, percent: 0, color: '#ef4444' },
    { name: 'won', label: '赢单成交', count: 0, percent: 0, color: '#10b981' }
  ],
  upcomingTasks: [] as KpiTask[]
})
const recentCustomers = ref<RecentCustomer[]>([])
const daysLeftInMonth = computed(() => {
  const now = new Date()
  const lastDay = new Date(now.getFullYear(), now.getMonth() + 1, 0).getDate()
  return lastDay - now.getDate()
})

/* ==================== R10: 任务指派相关状态 ==================== */
const reassignDialogVisible = ref(false)
const reassignLoading = ref(false)
const reassignTargetMember = ref<{ real_name?: string; name?: string; user_id: number } | null>(null)
const reassignSourceItems = ref<any[]>([])
const reassignSelectedItems = ref<any[]>([])
const reassignTargetMembers = ref<Array<{ user_id: number | string; real_name?: string; name?: string; item_count?: number; status?: string }>>([])
const reassignSelectedTarget = ref<string | number>('')
const reassignReason = ref('')

/* ==================== R10: 审批批量选择 ==================== */
const selectedApprovals = ref<ApprovalItem[]>([])

function toggleApprovalSelection(item: any, val: boolean) {
  if (val) {
    if (!selectedApprovals.value.includes(item)) {
      selectedApprovals.value.push(item)
    }
  } else {
    selectedApprovals.value = selectedApprovals.value.filter(i => i !== item)
  }
}

async function batchApproveSelected() {
  try {
    await ElMessageBox.confirm(
      '确定将选中的 ' + selectedApprovals.value.length + ' 项审批全部通过吗？',
      '批量通过确认',
      { confirmButtonText: '确定', cancelButtonText: '取消', type: 'success' }
    )
    
    for (const item of selectedApprovals.value) {
      await request.put('/approval/' + item.id + '/approve')
    }
    ElMessage.success('已批量通过 ' + selectedApprovals.value.length + ' 项审批')
    selectedApprovals.value = []
    loadPendingApprovals()
  } catch (e: any) {
    if (e !== 'cancel') {
      console.error('[批量通过] 失败:', e)
      ElMessage.error('批量操作失败')
    }
  }
}

async function batchRejectSelected() {
  try {
    await ElMessageBox.confirm(
      '确定将选中的 ' + selectedApprovals.value.length + ' 项审批全部驳回吗？',
      '批量驳回确认',
      { confirmButtonText: '确定', cancelButtonText: '取消', type: 'warning' }
    )
    
    for (const item of selectedApprovals.value) {
      await request.put('/approval/' + item.id + '/reject')
    }
    ElMessage.success('已批量驳回 ' + selectedApprovals.value.length + ' 项审批')
    selectedApprovals.value = []
    loadPendingApprovals()
  } catch (e: any) {
    if (e !== 'cancel') {
      console.error('[批量驳回] 失败:', e)
      ElMessage.error('批量操作失败')
    }
  }
}

const formatNum = (n: any) => {
  if (!n) return '0'
  return Number(n).toLocaleString('zh-CN', { minimumFractionDigits: 0, maximumFractionDigits: 2 })
}

const getAlertType = (days: number) => {
  if (days > 14) return 'danger'
  if (days > 7) return 'warning'
  return 'info'
}

const loadDashboard = async () => {
  await safeLoad('仪表盘数据', async () => {
    const res = await request.get('/analytics/dashboard')
    if (res.code === 200 && res.data) {
      const d = res.data
      stats.value.totalCustomers = d.customers?.total || 0
      stats.value.newCustomersMonth = d.customers?.new_this_month || 0
      stats.value.wonOpportunities = d.opportunities?.won || 0
      stats.value.monthContracts = d.contracts?.total || 0
      stats.value.totalContractAmount = d.contracts?.total_amount || 0
    }
  })
}

const loadSeaCustomers = async () => {
  await safeLoad('公海客户数', async () => {
    const res = await request.get('/sea-customer/list', { params: { page: 1, size: 1 } })
    if (res.code === 200 && res.data) stats.value.seaCustomers = res.data.total || 0
  })
}

const loadMonthPayment = async () => {
  await safeLoad('本月回款', async () => {
    const now = new Date()
    const month = now.getFullYear() + '-' + String(now.getMonth() + 1).padStart(2, '0')
    const res = await request.get('/performance/list', { params: { month, page: 1, size: 100 } })
    if (res.code === 200 && res.data?.items) {
      stats.value.monthPayment = res.data.items.reduce((sum: number, i: any) => sum + Number(i.paid_amount || 0), 0)
    }
  })
}

const loadTodos = async () => {
  todoLoading.value = true
  try {
    const res = await request.get('/dashboard/todo')
    if (res.code === 200) todos.value = res.data || []
  } catch (e: any) {
    console.error('[待办事项] 加载失败:', e)
    if (!navigator.onLine) setNetworkError('🌐 网络不可用', '待办列表加载失败，请检查网络', 'warning')
  } finally {
    todoLoading.value = false
    loadedModules.value++
    checkAllLoaded()
  }
}

const loadTeamOverview = async () => {
  if (!isAdmin.value) { loadedModules.value++; checkAllLoaded(); return }
  await safeLoad('团队概览', async () => {
    const res = await request.get('/dashboard/team-overview')
    if (res.code === 200) teamOverview.value = res.data
  })
}

const loadFollowAlerts = async () => {
  if (isAdmin.value) { loadedModules.value++; checkAllLoaded(); return }
  await safeLoad('跟进预警', async () => {
    const res = await request.get('/dashboard/customer-follow-alert', { params: { days: 7 } })
    if (res.code === 200) followAlerts.value = res.data || []
  })
}

const loadSystemHealth = async () => {
  if (!isAdmin.value) { loadedModules.value++; checkAllLoaded(); return }
  await safeLoad('系统健康', async () => {
    const res = await request.get('/system/health')
    if (res.code === 200 && res.data) {
      const d = res.data
      healthData.value.onlineUsers = d.online_users ?? '--'
      healthData.value.apiResponse = d.avg_response_time ?? '--'
      healthData.value.database = d.db_status || '正常'
      healthData.value.diskSpace = d.disk_usage != null ? d.disk_usage : '--'
      healthData.value.errorRate = d.error_rate != null ? d.error_rate : '--'

      healthStatus.value.onlineUsers = { status: d.online_users > 0 ? 'healthy' : 'warning', label: d.online_users > 0 ? '正常' : '无在线用户' }
      healthStatus.value.apiResponse = { status: (d.avg_response_time || 0) < 500 ? 'healthy' : (d.avg_response_time || 0) < 2000 ? 'warning' : 'danger', label: (d.avg_response_time || 0) < 500 ? '正常' : '较慢' }
      healthStatus.value.database = { status: d.db_status === 'normal' || d.db_status === '正常' ? 'healthy' : 'warning', label: d.db_status || '未知' }
      healthStatus.value.diskSpace = { status: (d.disk_usage || 0) < 80 ? 'healthy' : (d.disk_usage || 0) < 95 ? 'warning' : 'danger', label: (d.disk_usage || 0) < 80 ? '充足' : '紧张' }
      healthStatus.value.errorRate = { status: (d.error_rate || 0) < 1 ? 'healthy' : (d.error_rate || 0) < 5 ? 'warning' : 'danger', label: (d.error_rate || 0) < 1 ? '正常' : '偏高' }
    }
  })
}

const loadRecentLogs = async () => {
  if (!isAdmin.value) { loadedModules.value++; checkAllLoaded(); return }
  try {
    const res = await request.get('/operation-log/list', { params: { page: 1, size: 8 } })
    if (res.code === 200 && res.data?.items) recentLogs.value = res.data.items
  } catch (e) {
    /* 系统日志加载失败 */
  } finally {
    loadedModules.value++
    checkAllLoaded()
  }
}

const loadPendingApprovals = async () => {
  if (!isManager.value) { loadedModules.value++; checkAllLoaded(); return }
  try {
    const res = await request.get('/approval/list', { params: { status: 'pending', page: 1, size: 5 } })
    if (res.code === 200 && res.data?.items) pendingApprovals.value = res.data.items
  } catch (e) {
    // 审批队列加载失败不影响主功能
  } finally {
    loadedModules.value++
    checkAllLoaded()
  }
}

const loadTeamGoals = async () => {
  if (!isManager.value) { loadedModules.value++; checkAllLoaded(); return }
  try {
    const res = await request.get('/dashboard/team-goals')
    if (res.code === 200 && res.data) {
      const goals = res.data
      if (goals.revenue) Object.assign(teamGoals.value[0], { current: goals.revenue.current || 0, target: goals.revenue.target || 0, percent: goals.revenue.percent || 0 })
      if (goals.new_customers) Object.assign(teamGoals.value[1], { current: goals.new_customers.current || 0, target: goals.new_customers.target || 0, percent: goals.new_customers.percent || 0 })
      if (goals.payment) Object.assign(teamGoals.value[2], { current: goals.payment.current || 0, target: goals.payment.target || 0, percent: goals.payment.percent || 0 })
    }
  } catch (e) {
    // 团队目标加载失败不影响主功能
  } finally {
    loadedModules.value++
    checkAllLoaded()
  }
}

const loadTeamRisks = async () => {
  if (!isManager.value) { loadedModules.value++; checkAllLoaded(); return }
  try {
    const res = await request.get('/dashboard/team-risks')
    if (res.code === 200 && Array.isArray(res.data)) teamRisks.value = res.data
  } catch (e) {
    /* 团队风险加载失败 */
  } finally {
    loadedModules.value++
    checkAllLoaded()
  }
}

const loadPersonalKPI = async () => {
  if (!isSalesperson.value) { loadedModules.value++; checkAllLoaded(); return }
  await safeLoad('个人KPI', async () => {
    const res = await request.get('/dashboard/personal-kpi')
    if (res.code === 200 && res.data) {
      const d = res.data
      kpi.value.todayActivities = d.today_activities || 0
      kpi.value.todayCalls = d.today_calls || 0
      kpi.value.todayVisits = d.today_visits || 0
      kpi.value.monthAmount = d.month_amount || 0
      kpi.value.monthTarget = d.month_target || 0
      kpi.value.monthProgress = d.month_progress || 0
      kpi.value.pendingTasks = d.pending_tasks || 0
      if (d.funnel_stages) kpi.value.funnelStages = d.funnel_stages
      if (d.upcoming_tasks) kpi.value.upcomingTasks = d.upcoming_tasks
    }
  })
}

const loadRecentCustomers = async () => {
  if (!isSalesperson.value) { loadedModules.value++; checkAllLoaded(); return }
  try {
    const res = await getCustomerList({ page: 1, size: 6, sort_by: 'updated_at', order: 'desc' })
    if (res.code === 200 && res.data?.items) recentCustomers.value = res.data.items
  } catch (e) {
    // 近期客户加载失败不影响主功能
  } finally {
    loadedModules.value++
    checkAllLoaded()
  }
}

const handleTodoClick = (item: any) => {
  if (item.related_type === 'customer' && item.related_id) {
    router.push('/customer/' + item.related_id)
  } else if (item.related_type === 'opportunity' && item.related_id) {
    router.push('/opportunity')
  } else if (item.related_type === 'contract' && item.related_id) {
    router.push('/contract')
  } else if (item.type === 'reminder') {
    router.push('/reminder')
  }
}

const quickFollow = (item: any) => {
  router.push({
    path: '/follow-up',
    query: { customer_id: item.id }
  })
}

const refreshHealthData = () => {
  loadSystemHealth()
  loadRecentLogs()
}

function toggleHealthAutoRefresh() {
  healthAutoRefresh.value = !healthAutoRefresh.value
  if (healthAutoRefresh.value) {
    startHealthTimer()
    ElMessage.success('已开启自动刷新（每' + healthRefreshInterval.value + '秒）')
  } else {
    stopHealthTimer()
    ElMessage.info('已关闭自动刷新')
  }
}

function startHealthTimer() {
  stopHealthTimer()
  healthTimer = setInterval(() => {
    loadSystemHealth()
    loadRecentLogs()
  }, healthRefreshInterval.value * 1000)
}

function stopHealthTimer() {
  if (healthTimer) {
    clearInterval(healthTimer)
    healthTimer = null
  }
}

const getApprovalType = (type: string) => {
  const map: Record<string, string> = { contract: 'warning', quotation: 'primary', discount: 'success', payment: 'info' }
  return map[type] || 'info'
}

const quickApprove = async (item: any) => {
  try {
    await request.put('/approval/' + item.id + '/approve')
    ElMessage.success('已通过审批')
    loadPendingApprovals()
  } catch (e) {
    ElMessage.error('操作失败')
  }
}

const quickReject = async (item: any) => {
  try {
    await request.put('/approval/' + item.id + '/reject')
    ElMessage.success('已驳回审批')
    loadPendingApprovals()
  } catch (e) {
    ElMessage.error('操作失败')
  }
}

const formatLogTime = (timeStr: string) => {
  if (!timeStr) return ''
  const d = new Date(timeStr)
  const now = new Date()
  const diff = now.getTime() - d.getTime()
  if (diff < 60000) return '刚刚'
  if (diff < 3600000) return Math.floor(diff / 60000) + '分钟前'
  if (diff < 86400000) return Math.floor(diff / 3600000) + '小时前'
  return (d.getMonth() + 1) + '/' + d.getDate() + ' ' + String(d.getHours()).padStart(2,'0') + ':' + String(d.getMinutes()).padStart(2,'0')
}

const formatRelativeTime = (timeStr: string) => {
  if (!timeStr) return ''
  const d = new Date(timeStr)
  const now = new Date()
  const diff = now.getTime() - d.getTime()
  if (diff < 3600000) return Math.floor(diff / 60000) + '分钟前'
  if (diff < 86400000) return Math.floor(diff / 3600000) + '小时前'
  if (diff < 604800000) return Math.floor(diff / 86400000) + '天前'
  return (d.getMonth() + 1) + '月' + d.getDate() + '日'
}

const teamLoading = ref(false)

function handleTodoComplete(id: any) {
  ElMessage.success('待办已标记完成')
}

function handleQuickAction(action: string) {
  const actionMap: Record<string, string> = {
    'new-customer': '/sea',
    'add-task': '/schedule'
  }
  const target = actionMap[action]
  if (target) router.push(target)
}

function handleMemberClick(member: any) {
  router.push({ path: '/customer', query: { owner_id: member.user_id } })
}

function handleReassign(memberId: number) {
  openReassignDialog(memberId)
}

async function openReassignDialog(memberId: number) {
  reassignDialogVisible.value = true
  reassignSelectedItems.value = []
  reassignSelectedTarget.value = ''
  reassignReason.value = ''
  await loadReassignData(memberId)
}

async function loadReassignData(memberId: number) {
  reassignLoading.value = true
  try {
    const [workloadRes, membersRes] = await Promise.all([
      request.get('/team/member-workload', { params: { user_id: memberId } }),
      request.get('/team/members')
    ])

    if (workloadRes.code === 200 && workloadRes.data) {
      reassignSourceItems.value = workloadRes.data.items || []
      reassignTargetMember.value = workloadRes.data.member || { user_id: memberId }
    }

    if (membersRes.code === 200 && membersRes.data) {
      const allMembers = Array.isArray(membersRes.data) ? membersRes.data : (membersRes.data.members || [])
      reassignTargetMembers.value = allMembers.filter((m: any) =>
        m.user_id !== memberId && m.status !== 'overloaded'
      )
    }
  } catch (e: any) {
    console.error('[任务指派] 加载数据失败:', e)
    ElMessage.error('加载调配数据失败，请重试')
  } finally {
    reassignLoading.value = false
  }
}

async function confirmReassign() {
  if (!reassignSelectedTarget.value) {
    ElMessage.warning('请选择目标成员')
    return
  }
  if (reassignSelectedItems.value.length === 0) {
    ElMessage.warning('请选择要转移的项目')
    return
  }

  try {
    await ElMessageBox.confirm(
      '确定将 ' + reassignSelectedItems.value.length + ' 个项目转移给选定的成员吗？',
      '确认调配',
      { confirmButtonText: '确定', cancelButtonText: '取消', type: 'warning' }
    )

    reassignLoading.value = true
    const res = await request.post('/team/reassign', {
      from_user_id: reassignTargetMember.value?.user_id,
      to_user_ids: [Number(reassignSelectedTarget.value)],
      item_ids: reassignSelectedItems.value.map((item: any) => item.id),
      reason: reassignReason.value
    })

    if (res.code === 200) {
      ElMessage.success('任务调配成功')
      NotificationCenter.notify({
        title: '任务调配通知',
        message: '您收到了 ' + reassignSelectedItems.value.length + ' 个新的待办任务',
        type: 'info',
        to_user_id: Number(reassignSelectedTarget.value)
      })
      closeReassignDialog()
      teamLoading.value = true
      setTimeout(() => { teamLoading.value = false }, 500)
    } else {
      ElMessage.error(res.message || '调配失败')
    }
  } catch (e: any) {
    if (e !== 'cancel') {
      console.error('[任务指派] 调配失败:', e)
      ElMessage.error(e.response?.data?.message || '调配操作失败')
    }
  } finally {
    reassignLoading.value = false
  }
}

function closeReassignDialog() {
  reassignDialogVisible.value = false
  reassignTargetMember.value = null
  reassignSourceItems.value = []
  reassignTargetMembers.value = []
  reassignSelectedItems.value = []
  reassignSelectedTarget.value = ''
  reassignReason.value = ''
}

function handleFunnelStageClick(stage: any) {
  const stageRouteMap: Record<string, string> = {
    lead: '/lead', opportunity: '/opportunity', quotation: '/quotation', contract: '/contract', payment: '/payment'
  }
  router.push(stageRouteMap[stage.key] || '/performance')
}

function handleWeeklyExport() {
  ElMessage.info('周报导出功能已触发，请查看下载文件')
}

onUnmounted(() => {
  stopHealthTimer()
})

onMounted(() => {
  totalModules.value = isAdmin.value ? 12 : (isManager.value ? 11 : 10)
  loadDashboard()
  loadSeaCustomers()
  loadMonthPayment()
  loadTodos()
  loadTeamOverview()
  loadFollowAlerts()
  loadSystemHealth()
  loadRecentLogs()
  loadPendingApprovals()
  loadTeamGoals()
  loadTeamRisks()
  loadRenewalAlerts()
  loadPersonalKPI()
  loadRecentCustomers()
})
</script>

<style scoped>
.dashboard { max-width: 1400px; }

.page-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 10px;
}
.page-title { font-size: 18px; font-weight: 700; color: #1a1a2e; margin: 0 0 2px; }
.page-desc { font-size: 12px; color: #8c8ca1; margin: 0; }
.header-actions { display: flex; gap: 8px; }

.stat-grid {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 8px;
  margin-bottom: 10px;
}
.stat-card {
  background: #fff;
  border-radius: 6px;
  padding: 10px 12px;
  display: flex;
  align-items: flex-start;
  gap: 10px;
  transition: transform 0.2s, box-shadow 0.2s;
  border: 1px solid #f0f0f5;
}
.stat-card:hover {
  transform: translateY(-1px);
  box-shadow: 0 4px 12px rgba(0,0,0,0.06);
}
.stat-icon-wrap {
  width: 32px;
  height: 32px;
  border-radius: 6px;
  background: color-mix(in srgb, var(--accent) 10%, transparent);
  color: var(--accent);
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
}
.stat-body { flex: 1; }
.stat-label { font-size: 11px; color: #8c8ca1; margin-bottom: 2px; }
.stat-value { font-size: 18px; font-weight: 700; color: #1a1a2e; line-height: 1.2; }
.stat-trend { font-size: 10px; color: #a0a0b8; margin-top: 2px; }
.stat-trend strong { color: var(--accent); }

.weekly-report-section { margin-bottom: 10px; }

.team-overview { margin-bottom: 10px; }
.team-stats-grid {
  display: grid;
  grid-template-columns: repeat(5, 1fr);
  gap: 8px;
  margin-bottom: 10px;
}
.team-stat-item {
  text-align: center;
  padding: 8px 6px;
  background: #fafbfc;
  border-radius: 6px;
}
.team-stat-item.highlight {
  background: #eef2ff;
}
.team-stat-value {
  font-size: 16px;
  font-weight: 700;
  color: #1a1a2e;
  margin-bottom: 2px;
}
.team-stat-label {
  font-size: 10px;
  color: #8c8ca1;
}

.ranking-enhanced-entry { margin-bottom: 10px; }
.re-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 8px;
}
.top3-preview { display: flex; flex-direction: column; gap: 6px; }
.top3-item {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 8px;
  background: #fafbff;
  border-radius: 6px;
  transition: background-color 0.2s;
}
.top3-item:hover { background: #f0f0f5; }
.top3-rank {
  width: 20px;
  height: 20px;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 11px;
  font-weight: 800;
  color: #fff;
  flex-shrink: 0;
}
.rank-1 { background: linear-gradient(135deg, #f59e0b, #d97706); }
.rank-2 { background: linear-gradient(135deg, #9ca3af, #6b7280); }
.rank-3 { background: linear-gradient(135deg, #cd9248, #a16207); }
.top3-info { flex: 1; min-width: 0; display: flex; justify-content: space-between; align-items: center; }
.top3-name { font-size: 12px; font-weight: 600; color: #374151; }
.top3-amount { font-size: 11px; color: #6366f1; font-weight: 600; }
.top3-bar-wrap { flex: 1; max-width: 100px; height: 5px; background: #e5e7eb; border-radius: 3px; overflow: hidden; margin: 0 8px; }
.top3-bar { height: 100%; background: linear-gradient(90deg, #6366f1, #818cf8); border-radius: 3px; transition: width 0.5s ease; }
.top3-pct { font-size: 10px; font-weight: 700; color: #374151; min-width: 32px; text-align: right; }

.content-grid {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 10px;
  margin-bottom: 10px;
}
.content-card {
  background: #fff;
  border-radius: 6px;
  padding: 12px;
  border: 1px solid #f0f0f5;
}
.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 10px;
}
.card-title { font-size: 13px; font-weight: 600; color: #1a1a2e; display: flex; align-items: center; gap: 6px; }
.card-subtitle { font-size: 11px; color: #8c8ca1; }

.quick-grid {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 8px;
}
.quick-item {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 4px;
  padding: 10px 6px;
  border-radius: 6px;
  cursor: pointer;
  transition: background-color 0.2s, transform 0.2s;
  font-size: 12px;
  color: #606266;
  border: none;
  background: transparent;
  font: inherit;
}
.quick-item:hover { background: #f8f9fc; transform: translateY(-1px); }
.quick-icon {
  width: 34px;
  height: 34px;
  border-radius: 8px;
  display: flex;
  align-items: center;
  justify-content: center;
}

.todo-list { max-height: 220px; overflow-y: auto; }
.todo-item {
  display: flex;
  align-items: flex-start;
  gap: 6px;
  padding: 6px 0;
  border-bottom: 1px solid #f5f5fa;
  cursor: pointer;
  transition: background-color 0.2s;
  border: none;
  background: transparent;
  width: 100%;
  font: inherit;
  color: inherit;
  text-align: left;
}
.todo-item:hover { background: #f8f9fc; margin: 0 -10px; padding-left: 10px; padding-right: 10px; border-radius: 6px; }
.todo-item:last-child { border-bottom: none; }
.todo-dot {
  width: 5px;
  height: 5px;
  border-radius: 50%;
  margin-top: 4px;
  flex-shrink: 0;
}
.todo-dot.high { background: #ef4444; }
.todo-dot.medium { background: #f59e0b; }
.todo-dot.low { background: #10b981; }
.todo-content { flex: 1; min-width: 0; }
.todo-title {
  display: flex;
  align-items: center;
  gap: 6px;
  margin-bottom: 2px;
}
.todo-type { flex-shrink: 0; }
.todo-text { font-size: 12px; color: #303133; font-weight: 500; }
.todo-desc { font-size: 10px; color: #8c8ca1; line-height: 1.4; }
.todo-time {
  font-size: 10px;
  color: #a0a0b8;
  flex-shrink: 0;
  white-space: nowrap;
}

.empty-state {
  text-align: center;
  padding: 16px 0;
  color: #c0c4cc;
}
.empty-state p { margin: 4px 0 0; font-size: 12px; }
.kpi-empty { padding: 8px 0; }
.kpi-empty-text { font-size: 12px; color: #10b981; margin: 0; }

.error-alert-content { display: flex; align-items: center; gap: 10px; }
.error-alert-msg { font-size: 12px; }

.follow-alert-card { margin-bottom: 10px; }
.alert-list { display: flex; flex-direction: column; gap: 6px; }
.alert-item {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 6px 8px;
  background: #fffbeb;
  border: 1px solid #fde68a;
  border-radius: 6px;
}
.alert-info {
  display: flex;
  align-items: center;
  gap: 6px;
}
.alert-name {
  font-size: 12px;
  font-weight: 500;
  color: #1a1a2e;
}

@media (max-width: 1024px) {
  .stat-grid { grid-template-columns: repeat(2, 1fr); }
  .content-grid { grid-template-columns: 1fr; }
  .team-stats-grid { grid-template-columns: repeat(3, 1fr); }
}

.dashboard-loading-wrapper {
  padding: 20px;
}
.skeleton-stat-grid {
  margin-bottom: 16px;
}
.skeleton-grid {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 16px;
}
.skeleton-stat-card {
  height: 100px;
  border-radius: 12px;
}
.skeleton-content {
  margin-top: 20px;
  border-radius: 12px;
}
@media (max-width: 768px) {
  .skeleton-grid {
    grid-template-columns: repeat(2, 1fr);
  }
}

.system-health-panel { margin-bottom: 10px; }
.health-header-actions { display: flex; align-items: center; gap: 4px; }
.health-grid {
  display: grid;
  grid-template-columns: repeat(5, 1fr);
  gap: 8px;
}
.health-item {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 10px;
  border-radius: 6px;
  background: #fafbfc;
  border: 1px solid #f0f0f5;
  transition: box-shadow 0.25s ease, transform 0.25s ease, background-color 0.25s ease;
  position: relative;
  overflow: hidden;
}
.health-item:hover { box-shadow: 0 2px 8px rgba(0,0,0,0.06); transform: translateY(-1px); }
.health-item.healthy { border-left: 3px solid #10b981; }
.health-item.warning { border-left: 3px solid #f59e0b; background: #fffbeb; }
.health-item.danger { border-left: 3px solid #ef4444; background: #fef2f2; }
.health-item.loading { border-left: 3px solid #909399; }

.health-icon {
  width: 28px;
  height: 28px;
  border-radius: 6px;
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
  font-size: 12px;
}
.health-item.healthy .health-icon { background: #ecfdf5; color: #10b981; }
.health-item.warning .health-icon { background: #fef3c7; color: #f59e0b; }
.health-item.danger .health-icon { background: #fee2e2; color: #ef4444; }
.health-item.loading .health-icon { background: #f3f4f6; color: #909399; }

.health-body { flex: 1; min-width: 0; }
.health-value { font-size: 14px; font-weight: 700; color: #1a1a2e; line-height: 1.2; }
.health-label { font-size: 9px; color: #8c8ca1; margin-top: 2px; }

.health-indicator {
  width: 5px;
  height: 5px;
  border-radius: 50%;
  flex-shrink: 0;
  animation: pulse-health 2s infinite;
}
.health-indicator.healthy { background: #10b981; }
.health-indicator.warning { background: #f59e0b; }
.health-indicator.danger { background: #ef4444; animation: pulse-health-danger 1s infinite; }
@keyframes pulse-health {
  0%, 100% { opacity: 1; }
  50% { opacity: 0.4; }
}
@keyframes pulse-health-danger {
  0%, 100% { opacity: 1; transform: scale(1); }
  50% { opacity: 0.7; transform: scale(1.3); }
}

.admin-log-card { margin-bottom: 10px; }
.log-list { display: flex; flex-direction: column; gap: 4px; max-height: 200px; overflow-y: auto; }
.log-item {
  display: flex;
  align-items: center;
  gap: 6px;
  padding: 5px 6px;
  border-radius: 4px;
  transition: background 0.15s;
  font-size: 11px;
}
.log-item:hover { background: #f8f9fc; }
.log-dot {
  width: 4px;
  height: 4px;
  border-radius: 50%;
  flex-shrink: 0;
}
.log-dot.create { background: #10b981; }
.log-dot.update { background: #6366f1; }
.log-dot.delete { background: #ef4444; }
.log-dot.login { background: #f59e0b; }
.log-dot.info { background: #909399; }
.log-content { flex: 1; min-width: 0; }
.log-text { color: #374151; }
.log-user { color: #8c8ca1; font-size: 10px; }
.log-time { color: #a0a0b8; font-size: 10px; flex-shrink: 0; white-space: nowrap; }

.manager-approval-card { margin-bottom: 10px; border-left: 3px solid #6366f1; }
.approval-list { display: flex; flex-direction: column; gap: 6px; }
.approval-item {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 8px;
  background: #fafbff;
  border: 1px solid #ede9fe;
  border-radius: 6px;
  transition: box-shadow 0.2s, background-color 0.2s;
}
.approval-item:hover { box-shadow: 0 2px 8px rgba(99,102,241,0.08); }
.approval-info { display: flex; align-items: center; gap: 6px; flex: 1; min-width: 0; }
.approval-title { font-size: 12px; font-weight: 500; color: #303133; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
.approval-meta {
  display: flex;
  align-items: center;
  gap: 8px;
  flex-shrink: 0;
}
.approval-applicant { font-size: 10px; color: #8c8ca1; }

.approval-batch-bar {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 6px 10px;
  background: linear-gradient(135deg, #ede9fe, #ddd6fe);
  border: 1px solid #c4b5fd;
  border-radius: 6px;
  margin-bottom: 8px;
  animation: slideDown 0.25s ease;
}
.approval-batch-bar .batch-info { font-size: 12px; color: #374151; }
.approval-batch-bar strong { color: #6366f1; font-size: 13px; }
.approval-item.is-selected { background-color: #f5f3ff; border-left: 3px solid #6366f1; }
.approval-checkbox { margin-right: 6px; flex-shrink: 0; }

.manager-goal-card { margin-bottom: 10px; }
.goal-progress-list { display: flex; flex-direction: column; gap: 8px; }
.goal-item { padding: 8px; background: #fafbfc; border-radius: 6px; }
.goal-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 4px;
}
.goal-name { font-size: 11px; font-weight: 600; color: #374151; }
.goal-value { font-size: 10px; color: #6b7280; }

.manager-risk-card { margin-bottom: 10px; border-left: 3px solid #ef4444; }
.risk-list { display: flex; flex-direction: column; gap: 6px; }
.risk-item {
  display: flex;
  align-items: flex-start;
  gap: 6px;
  padding: 6px 8px;
  border-radius: 6px;
  border: 1px solid #f0f0f5;
}
.risk-item.high { background: #fef2f2; border-color: #fecaca; }
.risk-item.medium { background: #fffbeb; border-color: #fde68a; }
.risk-item.low { background: #ecfdf5; border-color: #a7f3d0; }
.risk-icon { font-size: 12px; flex-shrink: 0; margin-top: 2px; }
.risk-body { flex: 1; min-width: 0; }
.risk-title { font-size: 11px; font-weight: 600; color: #1a1a2e; }
.risk-desc { font-size: 10px; color: #8c8ca1; margin-top: 2px; }

.personal-kpi-section { margin-bottom: 10px; }
.kpi-grid {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 8px;
}
.kpi-card {
  background: #fff;
  border-radius: 6px;
  padding: 10px;
  border: 1px solid #f0f0f5;
  transition: transform 0.2s, box-shadow 0.2s;
}
.kpi-card:hover { transform: translateY(-1px); box-shadow: 0 4px 12px rgba(0,0,0,0.06); }
.kpi-card.kpi-primary {
  background: linear-gradient(135deg, #6366f1 0%, #8b5cf6 100%);
  color: #fff;
  border: none;
}
.kpi-card.kpi-primary .kpi-label { color: rgba(255,255,255,0.85); }
.kpi-card.kpi-primary .kpi-value { color: #fff; font-size: 22px; }
.kpi-card.kpi-primary .kpi-sub { color: rgba(255,255,255,0.7); font-size: 10px; }
.kpi-card.kpi-primary .kpi-bar { background: rgba(255,255,255,0.4); }

.kpi-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 6px;
}
.kpi-label { font-size: 10px; color: #8c8ca1; font-weight: 600; }
.kpi-value { font-size: 18px; font-weight: 700; color: #1a1a2e; line-height: 1.2; }
.kpi-sub { font-size: 9px; color: #a0a0b8; margin-top: 3px; }

.kpi-bar-wrap {
  height: 3px;
  background: rgba(255,255,255,0.2);
  border-radius: 2px;
  margin-top: 6px;
  overflow: hidden;
}
.kpi-bar {
  height: 100%;
  background: rgba(255,255,255,0.6);
  border-radius: 2px;
  transition: width 0.6s ease;
}

.funnel-mini { display: flex; flex-direction: column; gap: 4px; }
.funnel-row {
  display: flex;
  align-items: center;
  gap: 4px;
  font-size: 10px;
}
.funnel-name { width: 48px; color: #606266; flex-shrink: 0; font-size: 9px; }
.funnel-count { width: 20px; font-weight: 700; color: #1a1a2e; text-align: right; flex-shrink: 0; }
.funnel-bar-wrap { flex: 1; height: 8px; background: #f3f4f6; border-radius: 3px; overflow: hidden; }
.funnel-bar { height: 100%; border-radius: 3px; min-width: 2px; transition: width 0.5s ease; }

.task-brief-list { display: flex; flex-direction: column; gap: 4px; }
.task-brief-item {
  display: flex;
  align-items: center;
  gap: 4px;
  padding: 3px 0;
  font-size: 11px;
}
.task-dot {
  width: 4px;
  height: 4px;
  border-radius: 50%;
  flex-shrink: 0;
}
.task-dot.high { background: #ef4444; }
.task-dot.medium { background: #f59e0b; }
.task-dot.low { background: #10b981; }
.task-text { flex: 1; color: #374151; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
.task-time { color: #a0a0b8; flex-shrink: 0; }

.sales-quick-actions { margin-bottom: 10px; }
.action-buttons { display: flex; flex-wrap: wrap; gap: 6px; }
.action-buttons .el-button { min-height: 32px; padding: 0 12px; font-size: 12px; }

.recent-customers-card { margin-bottom: 10px; }
.recent-customer-list { display: grid; grid-template-columns: repeat(2, 1fr); gap: 6px; }
.recent-customer-item {
  display: flex;
  align-items: center;
  gap: 6px;
  padding: 6px;
  border-radius: 6px;
  cursor: pointer;
  transition: background-color 0.2s, border-color 0.2s;
  border: 1px solid #f0f0f5;
}
.recent-customer-item:hover { background: #f8f9fc; border-color: #6366f1; }
.cust-avatar {
  width: 28px;
  height: 28px;
  border-radius: 6px;
  background: linear-gradient(135deg, #6366f1, #8b5cf6);
  color: #fff;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 12px;
  font-weight: 700;
  flex-shrink: 0;
}
.cust-info { flex: 1; min-width: 0; }
.cust-name { font-size: 11px; font-weight: 600; color: #1a1a2e; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
.cust-contact { font-size: 9px; color: #8c8ca1; margin-top: 2px; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
.cust-last-contact { flex-shrink: 0; }
.last-time { font-size: 9px; color: #a0a0b8; }

@media (max-width: 1024px) and (min-width: 769px) {
  .stat-grid { grid-template-columns: repeat(2, 1fr); }
  .content-grid { grid-template-columns: 1fr; }
  .kpi-grid { grid-template-columns: repeat(2, 1fr); }
  .team-stats-grid { grid-template-columns: repeat(3, 1fr); }
  .health-grid { grid-template-columns: repeat(3, 1fr); }
}

@media (max-width: 1200px) {
  .kpi-grid { grid-template-columns: repeat(2, 1fr); }
  .health-grid { grid-template-columns: repeat(3, 1fr); }
}
@media (max-width: 768px) {
  .kpi-grid { grid-template-columns: 1fr; }
  .health-grid { grid-template-columns: repeat(2, 1fr); }
  .recent-customer-list { grid-template-columns: 1fr; }
  .action-buttons { flex-direction: column; }
  .action-buttons .el-button { width: 100%; }
}

.funnel-integration-card { margin-bottom: 10px; }

.renewal-alert-card { margin-bottom: 10px; border-left: 3px solid #f57c00; }
.renewal-alert-items { display: flex; flex-direction: column; gap: 6px; }
.renewal-alert-item {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 6px 8px;
  background: #fff8e1;
  border: 1px solid #ffe082;
  border-radius: 6px;
}
.ra-name { font-size: 12px; font-weight: 500; color: #1a1a2e; }

.reassign-member-info {
  display: flex;
  flex-direction: column;
  gap: 4px;
  margin-bottom: 10px;
}
.reassign-hint {
  font-size: 10px;
  color: #909399;
}
.reassign-section {
  margin-bottom: 10px;
}
.section-label {
  font-size: 11px;
  font-weight: 600;
  color: #303133;
  margin-bottom: 4px;
}
.reassign-item {
  display: flex;
  align-items: center;
  gap: 6px;
  padding: 4px 0;
}
.item-name {
  font-size: 12px;
  color: #303133;
  flex: 1;
}

@keyframes slideDown {
  from {
    opacity: 0;
    transform: translateY(-10px);
  }
  to {
    opacity: 1;
    transform: translateY(0);
  }
}

@media (prefers-reduced-motion: reduce) {
  .health-indicator,
  .health-indicator.danger,
  .top3-bar,
  .kpi-bar,
  .funnel-bar {
    animation: none !important;
    transition: none !important;
  }
}

.stat-value,
.team-stat-value,
.kpi-value,
.health-value,
.top3-amount,
.top3-pct,
.funnel-count {
  font-variant-numeric: tabular-nums;
}
</style>