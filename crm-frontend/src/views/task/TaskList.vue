<template>
  <div class="task-container">
    <!-- 通知提醒横幅 -->
    <transition name="el-fade-in">
      <div v-if="overdueTasks.length > 0" class="alert-banner alert-danger">
        <el-icon><WarningFilled /></el-icon>
        <span>⚠️ 有 {{ overdueTasks.length }} 个任务已逾期，请尽快处理！</span>
        <el-button type="danger" link size="small" @click="filterOverdue">查看逾期任务</el-button>
      </div>
    </transition>
    <transition name="el-fade-in">
      <div v-if="dueTodayTasks.length > 0 && overdueTasks.length === 0" class="alert-banner alert-warning">
        <el-icon><Clock /></el-icon>
        <span>📅 今日有 {{ dueTodayTasks.length }} 个任务到期</span>
        <el-button type="warning" link size="small" @click="filterDueToday">查看</el-button>
      </div>
    </transition>

    <!-- 头部区域 -->
    <el-card class="header-card">
      <div class="header-actions">
        <div class="title-section">
          <h2>📋 任务管理</h2>
          <p class="subtitle">管理日常工作事项，支持指派、提醒、签到和位置记录</p>
        </div>
        <div class="action-buttons">
          <el-dropdown @command="handleQuickCreate" trigger="click">
            <el-button type="primary">
              <el-icon><Plus /></el-icon> 快速创建 <el-icon class="el-icon--right"><ArrowDown /></el-icon>
            </el-button>
            <template #dropdown>
              <el-dropdown-menu>
                <el-dropdown-item command="normal">📝 普通任务</el-dropdown-item>
                <el-dropdown-item command="follow">👤 跟进任务（关联客户）</el-dropdown-item>
                <el-dropdown-item command="delivery">📦 交付任务（关联项目）</el-dropdown-item>
                <el-dropdown-item command="visit">🔄 回访任务（自动记录）</el-dropdown-item>
              </el-dropdown-menu>
            </template>
          </el-dropdown>
          <el-button type="success" @click="showCreateDialog">
            <el-icon><Plus /></el-icon> 新建任务
          </el-button>
          <el-button type="info" @click="showFieldConfigDialog">
            <el-icon><Setting /></el-icon> 字段配置
          </el-button>
        </div>
      </div>
    </el-card>

    <!-- 统计面板 - 4个卡片 -->
    <el-row :gutter="16" class="stats-row">
      <el-col :span="6">
        <el-card class="stat-card stat-total" shadow="hover">
          <div class="stat-content">
            <div class="stat-icon"><el-icon :size="36"><Document /></el-icon></div>
            <div class="stat-info">
              <div class="stat-value">{{ stats.total }}</div>
              <div class="stat-label">任务总数</div>
            </div>
          </div>
        </el-card>
      </el-col>
      <el-col :span="6">
        <el-card class="stat-card stat-progress" shadow="hover">
          <div class="stat-content">
            <div class="stat-icon"><el-icon :size="36"><Loading /></el-icon></div>
            <div class="stat-info">
              <div class="stat-value">{{ stats.in_progress }}</div>
              <div class="stat-label">进行中</div>
            </div>
          </div>
        </el-card>
      </el-col>
      <el-col :span="6">
        <el-card class="stat-card stat-completed" shadow="hover">
          <div class="stat-content">
            <div class="stat-icon"><el-icon :size="36"><CircleCheck /></el-icon></div>
            <div class="stat-info">
              <div class="stat-value">{{ stats.completed }}</div>
              <div class="stat-label">已完成</div>
              <el-progress :percentage="completionRate" :stroke-width="6" :show-text="false" style="margin-top: 8px;" />
              <span class="rate-text">完成率 {{ completionRate }}%</span>
            </div>
          </div>
        </el-card>
      </el-col>
      <el-col :span="6">
        <el-card class="stat-card stat-overdue" shadow="hover" :class="{ 'blink': stats.overdue > 0 }">
          <div class="stat-content">
            <div class="stat-icon"><el-icon :size="36"><WarningFilled /></el-icon></div>
            <div class="stat-info">
              <div class="stat-value overdue-value">{{ stats.overdue }}</div>
              <div class="stat-label">已逾期</div>
            </div>
          </div>
        </el-card>
      </el-col>
    </el-row>

    <!-- 筛选区域 -->
    <el-card class="filter-card">
      <div class="filter-row">
        <el-input v-model="searchForm.keyword" placeholder="搜索任务标题/内容" style="width: 200px" clearable @keyup.enter="handleSearch">
          <template #prefix><el-icon><Search /></el-icon></template>
        </el-input>
        <el-select v-model="searchForm.status" placeholder="状态" clearable style="width: 110px">
          <el-option label="待办" :value="0" />
          <el-option label="进行中" :value="1" />
          <el-option label="已完成" :value="2" />
          <el-option label="已取消" :value="3" />
        </el-select>
        <el-select v-model="searchForm.priority" placeholder="优先级" clearable style="width: 100px">
          <el-option label="高" value="high" />
          <el-option label="中" value="medium" />
          <el-option label="低" value="low" />
        </el-select>
        <el-select v-model="searchForm.owner_id" placeholder="负责人" clearable filterable style="width: 120px">
          <el-option v-for="u in userOptions" :key="u.id" :label="u.real_name || u.username" :value="u.id" />
        </el-select>
        <el-select v-model="searchForm.task_type" placeholder="类型" clearable style="width: 110px">
          <el-option label="普通" value="normal" />
          <el-option label="电话" value="call" />
          <el-option label="会议" value="meeting" />
          <el-option label="拜访" value="visit" />
        </el-select>
        <el-select v-model="searchForm.due_range" placeholder="截止日期" clearable style="width: 120px">
          <el-option label="今天" value="today" />
          <el-option label="本周" value="week" />
          <el-option label="本月" value="month" />
          <el-option label="已逾期" value="overdue" />
        </el-select>
        <el-select v-model="searchForm.related_module" placeholder="关联模块" clearable style="width: 120px">
          <el-option label="客户" value="customer" />
          <el-option label="商机" value="opportunity" />
          <el-option label="合同" value="contract" />
          <el-option label="交付项目" value="project" />
        </el-select>
        <el-button type="primary" @click="handleSearch"><el-icon><Search /></el-icon>搜索</el-button>
        <el-button @click="resetSearch"><el-icon><Refresh /></el-icon>重置</el-button>
      </div>
    </el-card>

    <!-- 视图切换 + 批量操作工具栏 -->
    <el-card class="toolbar-card">
      <div class="toolbar-row">
        <div class="toolbar-left">
          <el-radio-group v-model="viewMode" size="default" @change="handleViewChange">
            <el-radio-button value="list"><el-icon><List /></el-icon> 列表</el-radio-button>
            <el-radio-button value="board"><el-icon><Grid /></el-icon> 看板</el-radio-button>
            <el-radio-button value="gantt"><el-icon><DataLine /></el-icon> 甘特图</el-radio-button>
          </el-radio-group>
          <span v-if="selectedRows.length > 0" class="batch-info">
            已选 {{ selectedRows.length }} 项
          </span>
        </div>
        <div class="toolbar-right">
          <el-button v-if="selectedRows.length > 0" type="success" size="small" @click="batchComplete">批量完成</el-button>
          <el-button v-if="selectedRows.length > 0" type="primary" size="small" @click="batchAssign">批量分配</el-button>
          <el-button v-if="selectedRows.length > 0" type="warning" size="small" @click="batchSetPriority">设置优先级</el-button>
          <el-button v-if="selectedRows.length > 0" type="info" size="small" @click="exportSelectedCSV">导出CSV</el-button>
          <el-button v-if="selectedRows.length > 0" type="danger" size="small" @click="batchDelete">批量删除</el-button>
        </div>
      </div>
    </el-card>

    <!-- ========== 列表视图 ========== -->
    <el-card v-show="viewMode === 'list'" class="table-card">
      <el-table
        ref="tableRef"
        :data="taskList"
        v-loading="loading"
        border
        stripe
        @selection-change="handleSelectionChange"
        :row-class-name="tableRowClassName"
      >
        <el-table-column type="selection" width="50" />
        <!-- 动态渲染所有字段列 -->
        <template v-for="field in visibleFieldConfigs" :key="field.field_key">
          <!-- 优先级 - 特殊渲染 -->
          <el-table-column
            v-if="field.field_key === 'priority'"
            :prop="field.field_key"
            :label="field.field_name"
            :width="field.field_width || 90"
            align="center"
          >
            <template #default="{ row }">
              <el-tag :type="getPriorityType(row.priority)" size="small" effect="dark">
                {{ getPriorityText(row.priority) }}
              </el-tag>
            </template>
          </el-table-column>
          <!-- 任务标题 - 特殊渲染 -->
          <el-table-column
            v-else-if="field.field_key === 'title'"
            :prop="field.field_key"
            :label="field.field_name"
            :width="field.field_width || 200"
            min-width="200"
            show-overflow-tooltip
          >
            <template #default="{ row }">
              <span :class="{ 'high-priority-row': row.priority === 'high' }">{{ row.title }}</span>
            </template>
          </el-table-column>
          <!-- 类型 - 特殊渲染 -->
          <el-table-column
            v-else-if="field.field_key === 'task_type'"
            :prop="field.field_key"
            :label="field.field_name"
            :width="field.field_width || 80"
          >
            <template #default="{ row }">
              <el-tag size="small" type="info">{{ getTypeText(row.task_type) }}</el-tag>
            </template>
          </el-table-column>
          <!-- 负责人 - 特殊渲染 -->
          <el-table-column
            v-else-if="field.field_key === 'owner_name'"
            :prop="field.field_key"
            :label="field.field_name"
            :width="field.field_width || 100"
          >
            <template #default="{ row }">
              {{ row.owner_name || '-' }}
            </template>
          </el-table-column>
          <!-- 进度 - 特殊渲染 -->
          <el-table-column
            v-else-if="field.field_key === 'progress'"
            :prop="field.field_key"
            :label="field.field_name"
            :width="field.field_width || 120"
            align="center"
          >
            <template #default="{ row }">
              <el-progress :percentage="row.progress || 0" :stroke-width="8" :status="getProgressStatus(row)" />
            </template>
          </el-table-column>
          <!-- 子任务 - 特殊渲染 -->
          <el-table-column
            v-else-if="field.field_key === 'sub_task_count'"
            :prop="field.field_key"
            :label="field.field_name"
            :width="field.field_width || 90"
            align="center"
          >
            <template #default="{ row }">
              <el-badge :value="row.sub_task_count || 0" :max="99" type="primary" v-if="row.sub_task_count">
                <el-button link type="primary" size="small" @click="showSubTasks(row)">子任务</el-button>
              </el-badge>
              <span v-else style="color:#c0c4cc">无</span>
            </template>
          </el-table-column>
          <!-- 截止日期 - 特殊渲染 -->
          <el-table-column
            v-else-if="field.field_key === 'due_date'"
            :prop="field.field_key"
            :label="field.field_name"
            :width="field.field_width || 160"
          >
            <template #default="{ row }">
              <span v-if="row.due_date" :class="getDueDateClass(row)">
                {{ formatDate(row.due_date) }}
              </span>
              <span v-else>-</span>
            </template>
          </el-table-column>
          <!-- 状态 - 特殊渲染 -->
          <el-table-column
            v-else-if="field.field_key === 'status'"
            :prop="field.field_key"
            :label="field.field_name"
            :width="field.field_width || 100"
            align="center"
          >
            <template #default="{ row }">
              <el-tag :type="getStatusType(row.status)" size="small">
                {{ getStatusText(row.status) }}
              </el-tag>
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
        <el-table-column label="操作" width="280" fixed="right" align="center">
          <template #default="{ row }">
            <el-button type="primary" link size="small" @click="showDetail(row)">详情</el-button>
            <el-button type="success" link size="small" @click="handleCheckIn(row)" v-if="row.task_type === 'visit' && row.status !== 2">签到</el-button>
            <el-button type="warning" link size="small" @click="handleComplete(row)" v-if="row.status !== 2">完成</el-button>
            <el-button type="primary" link size="small" @click="showEditDialog(row)">编辑</el-button>
            <el-button type="danger" link size="small" @click="handleDelete(row)">删除</el-button>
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
    </el-card>

    <!-- ========== 看板视图 ========== -->
    <div v-show="viewMode === 'board'" class="board-view">
      <el-row :gutter="16">
        <el-col :span="8">
          <div class="board-column board-pending">
            <div class="column-header">
              <span class="column-title">📋 待处理</span>
              <el-badge :value="pendingTasks.length" type="info" />
            </div>
            <div class="column-body">
              <div
                v-for="task in pendingTasks"
                :key="task.id"
                class="task-card"
                :class="{ 'card-overdue': isOverdue(task), 'card-high': task.priority === 'high' }"
                @click="showDetail(task)"
              >
                <div class="card-title">{{ task.title }}</div>
                <div class="card-tags">
                  <el-tag :type="getPriorityType(task.priority)" size="small" effect="dark">{{ getPriorityText(task.priority) }}</el-tag>
                  <el-tag size="small" type="info">{{ getTypeText(task.task_type) }}</el-tag>
                </div>
                <div class="card-meta">
                  <span><el-icon><User /></el-icon> {{ task.owner_name || '未分配' }}</span>
                  <span :class="{ 'text-danger': isOverdue(task) }">
                    <el-icon><Calendar /></el-icon> {{ task.due_date ? formatDateShort(task.due_date) : '-' }}
                  </span>
                </div>
                <div class="card-actions">
                  <el-button size="small" type="primary" circle @click.stop="moveTaskStatus(task, 1)" title="开始处理">
                    <el-icon><Right /></el-icon>
                  </el-button>
                  <el-button size="small" type="success" circle @click.stop="handleComplete(task)" title="直接完成">
                    <el-icon><Select /></el-icon>
                  </el-button>
                </div>
              </div>
              <el-empty v-if="pendingTasks.length === 0" description="暂无待处理任务" :image-size="60" />
            </div>
          </div>
        </el-col>
        <el-col :span="8">
          <div class="board-column board-doing">
            <div class="column-header">
              <span class="column-title">🚀 进行中</span>
              <el-badge :value="doingTasks.length" type="warning" />
            </div>
            <div class="column-body">
              <div
                v-for="task in doingTasks"
                :key="task.id"
                class="task-card"
                :class="{ 'card-overdue': isOverdue(task), 'card-high': task.priority === 'high' }"
                @click="showDetail(task)"
              >
                <div class="card-title">{{ task.title }}</div>
                <div class="card-tags">
                  <el-tag :type="getPriorityType(task.priority)" size="small" effect="dark">{{ getPriorityText(task.priority) }}</el-tag>
                  <el-tag size="small" type="info">{{ getTypeText(task.task_type) }}</el-tag>
                </div>
                <div class="card-progress">
                  <el-progress :percentage="task.progress || 30" :stroke-width="6" :show-text="false" style="margin: 6px 0;" />
                </div>
                <div class="card-meta">
                  <span><el-icon><User /></el-icon> {{ task.owner_name || '未分配' }}</span>
                  <span :class="{ 'text-danger': isOverdue(task) }">
                    <el-icon><Calendar /></el-icon> {{ task.due_date ? formatDateShort(task.due_date) : '-' }}
                  </span>
                </div>
                <div class="card-actions">
                  <el-button size="small" type="warning" circle @click.stop="moveTaskStatus(task, 0)" title="退回待处理">
                    <el-icon><Back /></el-icon>
                  </el-button>
                  <el-button size="small" type="success" circle @click.stop="handleComplete(task)" title="完成">
                    <el-icon><Select /></el-icon>
                  </el-button>
                </div>
              </div>
              <el-empty v-if="doingTasks.length === 0" description="暂无进行中任务" :image-size="60" />
            </div>
          </div>
        </el-col>
        <el-col :span="8">
          <div class="board-column board-done">
            <div class="column-header">
              <span class="column-title">✅ 已完成</span>
              <el-badge :value="doneTasks.length" type="success" />
            </div>
            <div class="column-body">
              <div
                v-for="task in doneTasks"
                :key="task.id"
                class="task-card card-done"
                @click="showDetail(task)"
              >
                <div class="card-title">{{ task.title }}</div>
                <div class="card-tags">
                  <el-tag :type="getPriorityType(task.priority)" size="small" effect="dark">{{ getPriorityText(task.priority) }}</el-tag>
                </div>
                <div class="card-meta">
                  <span><el-icon><User /></el-icon> {{ task.owner_name || '-' }}</span>
                  <span><el-icon><CircleCheck /></el-icon> {{ task.completed_date ? formatDateShort(task.completed_date) : '-' }}</span>
                </div>
              </div>
              <el-empty v-if="doneTasks.length === 0" description="暂无已完成任务" :image-size="60" />
            </div>
          </div>
        </el-col>
      </el-row>
    </div>

    <!-- ========== 甘特图视图 ========== -->
    <el-card v-show="viewMode === 'gantt'" class="gantt-card">
      <div class="gantt-header">
        <h3>📊 任务甘特图</h3>
        <div class="gantt-controls">
          <el-radio-group v-model="ganttRange" size="small">
            <el-radio-button value="week">本周</el-radio-button>
            <el-radio-button value="month">本月</el-radio-button>
            <el-radio-button value="custom">自定义</el-radio-button>
          </el-radio-group>
          <el-date-picker
            v-if="ganttRange === 'custom'"
            v-model="ganttDateRange"
            type="daterange"
            range-separator="至"
            start-placeholder="开始日期"
            end-placeholder="结束日期"
            value-format="YYYY-MM-DD"
            size="small"
            style="margin-left: 10px; width: 260px;"
          />
        </div>
      </div>
      <div class="gantt-container" ref="ganttContainer">
        <div class="gantt-grid">
          <!-- 时间轴头部 -->
          <div class="gantt-time-header">
            <div class="gantt-task-label-header">任务名称</div>
            <div class="gantt-timeline-header">
              <div v-for="(day, idx) in ganttDays" :key="idx" class="gantt-day-header" :class="{ 'is-weekend': day.isWeekend, 'is-today': day.isToday }">
                {{ day.label }}
              </div>
            </div>
          </div>
          <!-- 任务条 -->
          <div v-for="task in ganttTasks" :key="task.id" class="gantt-row">
            <div class="gantt-task-label" :title="task.title">
              <el-tag :type="getPriorityType(task.priority)" size="small">{{ getPriorityText(task.priority) }}</el-tag>
              <span class="task-name-ellipsis">{{ task.title }}</span>
            </div>
            <div class="gantt-bars">
              <div v-for="(day, idx) in ganttDays" :key="idx" class="gantt-cell" :class="{ 'is-weekend': day.isWeekend, 'is-today': day.isToday }">
                <div
                  v-if="isTaskInRange(task, day.date)"
                  class="gantt-bar"
                  :class="getGanttBarClass(task)"
                  :style="getGanttBarStyle(task, day.date)"
                  :title="task.title + ' (' + formatDateShort(task.start_date || task.create_time) + ' ~ ' + formatDateShort(task.due_date) + ')'"
                  @click="showDetail(task)"
                ></div>
              </div>
            </div>
          </div>
          <el-empty v-if="ganttTasks.length === 0" description="暂无数据" :image-size="80" />
        </div>
      </div>
      <div class="gantt-legend">
        <span class="legend-item"><i class="legend-dot dot-pending"></i> 未开始</span>
        <span class="legend-item"><i class="legend-dot dot-doing"></i> 进行中</span>
        <span class="legend-item"><i class="legend-dot dot-done"></i> 已完成</span>
        <span class="legend-item"><i class="legend-dot dot-overdue"></i> 已逾期</span>
      </div>
    </el-card>

    <!-- ========== 新建/编辑任务弹窗 ========== -->
    <el-dialog v-model="formVisible" :title="formDialogTitle" width="700px" destroy-on-close>
      <el-form :model="form" :rules="formRules" ref="formRef" label-width="100px">
        <el-form-item label="任务标题" prop="title">
          <el-input v-model="form.title" placeholder="请输入任务标题" />
        </el-form-item>
        <el-form-item label="任务描述">
          <el-input v-model="form.content" type="textarea" :rows="3" placeholder="请输入任务详细描述" />
        </el-form-item>
        <el-row :gutter="20">
          <el-col :span="12">
            <el-form-item label="任务类型">
              <el-select v-model="form.task_type" style="width: 100%">
                <el-option label="普通任务" value="normal" />
                <el-option label="电话联系" value="call" />
                <el-option label="会议" value="meeting" />
                <el-option label="拜访" value="visit" />
                <el-option label="其他" value="other" />
              </el-select>
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="优先级">
              <el-select v-model="form.priority" style="width: 100%">
                <el-option label="高" value="high" />
                <el-option label="中" value="medium" />
                <el-option label="低" value="low" />
              </el-select>
            </el-form-item>
          </el-col>
        </el-row>
        <el-row :gutter="20">
          <el-col :span="12">
            <el-form-item label="负责人">
              <el-select v-model="form.owner_id" filterable placeholder="选择负责人" style="width: 100%">
                <el-option v-for="u in userOptions" :key="u.id" :label="u.real_name || u.username" :value="u.id" />
              </el-select>
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="状态">
              <el-select v-model="form.status" style="width: 100%">
                <el-option label="待办" :value="0" />
                <el-option label="进行中" :value="1" />
                <el-option label="已完成" :value="2" />
                <el-option label="已取消" :value="3" />
              </el-select>
            </el-form-item>
          </el-col>
        </el-row>
        <el-row :gutter="20">
          <el-col :span="12">
            <el-form-item label="开始日期">
              <el-date-picker v-model="form.start_date" type="date" value-format="YYYY-MM-DD" style="width: 100%" placeholder="选择开始日期" />
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="截止日期">
              <el-date-picker v-model="form.due_date" type="datetime" value-format="YYYY-MM-DD HH:mm:ss" style="width: 100%" placeholder="选择截止时间" />
            </el-form-item>
          </el-col>
        </el-row>
        <el-row :gutter="20">
          <el-col :span="12">
            <el-form-item label="预计工时">
              <el-input-number v-model="form.estimated_hours" :min="0" :precision="1" style="width: 100%" placeholder="小时" />
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="实际工时">
              <el-input-number v-model="form.actual_hours" :min="0" :precision="1" style="width: 100%" placeholder="小时" />
            </el-form-item>
          </el-col>
        </el-row>
        <el-row :gutter="20">
          <el-col :span="12">
            <el-form-item label="地点">
              <el-input v-model="form.location" placeholder="任务地点" />
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="进度">
              <el-slider v-model="form.progress" :max="100" :format-tooltip="(val) => val + '%'" style="width: 100%" />
            </el-form-item>
          </el-col>
        </el-row>
        <el-form-item label="关联客户">
          <el-input v-model="form.customer_name" placeholder="输入或选择关联客户" readonly>
            <template #append><el-button icon="Search" /></template>
          </el-input>
        </el-form-item>
        <el-form-item label="提醒设置">
          <el-switch v-model="form.reminder_enabled" :active-value="1" :inactive-value="0" />
          <span style="margin-left: 10px; color: #909399; font-size: 12px">
            {{ form.reminder_enabled ? '提前 ' + form.reminder_minutes + ' 分钟提醒' : '已关闭提醒' }}
          </span>
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="formVisible = false">取消</el-button>
        <el-button type="primary" @click="handleSubmit" :loading="submitLoading">确定</el-button>
      </template>
    </el-dialog>

    <!-- ========== 任务详情增强弹窗 ========== -->
    <el-dialog v-model="detailVisible" title="任务详情" width="800px" destroy-on-close top="5vh">
      <template v-if="currentTask">
        <el-tabs v-model="detailTab" type="border-card">
          <!-- 基本信息 Tab -->
          <el-tab-pane label="基本信息" name="basic">
            <el-descriptions :column="2" border>
              <el-descriptions-item label="任务标题" :span="2">
                <strong>{{ currentTask.title }}</strong>
              </el-descriptions-item>
              <el-descriptions-item label="任务描述" :span="2">
                <div class="desc-content">{{ currentTask.content || '暂无描述' }}</div>
              </el-descriptions-item>
              <el-descriptions-item label="优先级">
                <el-tag :type="getPriorityType(currentTask.priority)" size="small" effect="dark">
                  {{ getPriorityText(currentTask.priority) }}
                </el-tag>
              </el-descriptions-item>
              <el-descriptions-item label="状态">
                <el-tag :type="getStatusType(currentTask.status)" size="small">
                  {{ getStatusText(currentTask.status) }}
                </el-tag>
              </el-descriptions-item>
              <el-descriptions-item label="类型">
                <el-tag size="small" type="info">{{ getTypeText(currentTask.task_type) }}</el-tag>
              </el-descriptions-item>
              <el-descriptions-item label="负责人">{{ currentTask.owner_name || '-' }}</el-descriptions-item>
              <el-descriptions-item label="创建人">{{ currentTask.creator_name || '-' }}</el-descriptions-item>
              <el-descriptions-item label="进度">
                <el-progress :percentage="currentTask.progress || 0" :stroke-width="10" style="width: 150px;" />
              </el-descriptions-item>
              <el-descriptions-item label="地点">{{ currentTask.location || '-' }}</el-descriptions-item>
              <el-descriptions-item label="完成时间">{{ currentTask.completed_date ? formatDate(currentTask.completed_date) : '-' }}</el-descriptions-item>
              <el-descriptions-item label="完成备注" :span="2">{{ currentTask.completion_note || '-' }}</el-descriptions-item>
              <el-descriptions-item label="执行结果" :span="2">{{ currentTask.result || '-' }}</el-descriptions-item>
            </el-descriptions>
          </el-tab-pane>

          <!-- 时间信息 Tab -->
          <el-tab-pane label="时间信息" name="time">
            <el-descriptions :column="2" border>
              <el-descriptions-item label="开始日期">{{ currentTask.start_date || '-' }}</el-descriptions-item>
              <el-descriptions-item label="截止日期">
                <span :class="{ 'text-danger': isOverdue(currentTask) && currentTask.status !== 2 }">
                  {{ currentTask.due_date ? formatDate(currentTask.due_date) : '-' }}
                </span>
              </el-descriptions-item>
              <el-descriptions-item label="预计工时">{{ currentTask.estimated_hours ? currentTask.estimated_hours + ' 小时' : '-' }}</el-descriptions-item>
              <el-descriptions-item label="实际工时">{{ currentTask.actual_hours ? currentTask.actual_hours + ' 小时' : '-' }}</el-descriptions-item>
              <el-descriptions-item label="创建时间">{{ currentTask.create_time ? formatDate(currentTask.create_time) : '-' }}</el-descriptions-item>
              <el-descriptions-item label="更新时间">{{ currentTask.update_time ? formatDate(currentTask.update_time) : '-' }}</el-descriptions-item>
            </el-descriptions>
            <div v-if="currentTask.reminder_enabled" style="margin-top: 15px;">
              <el-alert :title="'提醒已开启：提前 ' + (currentTask.reminder_minutes || 30) + ' 分钟'" type="info" :closable="false" show-icon />
            </div>
          </el-tab-pane>

          <!-- 关联信息 Tab -->
          <el-tab-pane label="关联信息" name="related">
            <el-descriptions :column="2" border>
              <el-descriptions-item label="关联客户">
                <el-link v-if="currentTask.customer_name" type="primary">{{ currentTask.customer_name }}</el-link>
                <span v-else>-</span>
              </el-descriptions-item>
              <el-descriptions-item label="关联商机">
                <el-link v-if="currentTask.opportunity_name" type="primary">{{ currentTask.opportunity_name }}</el-link>
                <span v-else>-</span>
              </el-descriptions-item>
              <el-descriptions-item label="关联合同">
                <el-link v-if="currentTask.contract_name" type="primary">{{ currentTask.contract_name }}</el-link>
                <span v-else>-</span>
              </el-descriptions-item>
              <el-descriptions-item label="关联项目">
                <el-link v-if="currentTask.project_name" type="primary">{{ currentTask.project_name }}</el-link>
                <span v-else>-</span>
              </el-descriptions-item>
            </el-descriptions>
          </el-tab-pane>

          <!-- 子任务 Tab -->
          <el-tab-pane label="子任务" name="subtasks">
            <div class="subtask-toolbar">
              <el-input v-model="newSubTaskTitle" placeholder="输入子任务标题" size="small" style="width: 250px;" @keyup.enter="addSubTask" clearable />
              <el-button type="primary" size="small" @click="addSubTask" :disabled="!newSubTaskTitle.trim()">添加子任务</el-button>
            </div>
            <el-table :data="currentTask.sub_tasks || []" border size="small" style="margin-top: 10px;" empty-text="暂无子任务">
              <el-table-column prop="title" label="子任务标题" min-width="180" />
              <el-table-column label="状态" width="90" align="center">
                <template #default="{ row }">
                  <el-tag :type="row.status === 1 ? 'success' : 'info'" size="small">{{ row.status === 1 ? '已完成' : '待办' }}</el-tag>
                </template>
              </el-table-column>
              <el-table-column label="操作" width="140" align="center">
                <template #default="{ row }">
                  <el-button v-if="row.status !== 1" type="success" link size="small" @click="toggleSubTask(row)">完成</el-button>
                  <el-button type="danger" link size="small" @click="deleteSubTask(row)">删除</el-button>
                </template>
              </el-table-column>
            </el-table>
          </el-tab-pane>

          <!-- 操作日志 Tab -->
          <el-tab-pane label="操作日志" name="logs">
            <el-timeline>
              <el-timeline-item
                v-for="log in (currentTask.operation_logs || [])"
                :key="log.id"
                :timestamp="formatDate(log.create_time)"
                :type="log.type === 'complete' ? 'success' : log.type === 'create' ? 'primary' : log.type === 'delete' ? 'danger' : 'warning'"
                placement="top"
              >
                <el-card shadow="never" class="log-card">
                  <p><strong>{{ log.action }}</strong></p>
                  <p style="color: #909399; font-size: 12px;">{{ log.detail }}</p>
                  <p style="color: #c0c4cc; font-size: 12px;">操作人：{{ log.operator_name || '-' }}</p>
                </el-card>
              </el-timeline-item>
            </el-timeline>
            <el-empty v-if="!currentTask.operation_logs?.length" description="暂无操作日志" :image-size="60" />
          </el-tab-pane>

          <!-- 评论区域 Tab -->
          <el-tab-pane label="评论" name="comments">
            <div class="comment-list">
              <div v-for="comment in (currentTask.comments || [])" :key="comment.id" class="comment-item">
                <div class="comment-header">
                  <strong>{{ comment.user_name || '匿名' }}</strong>
                  <span class="comment-time">{{ formatDate(comment.create_time) }}</span>
                </div>
                <div class="comment-content">{{ comment.content }}</div>
              </div>
              <el-empty v-if="!currentTask.comments?.length" description="暂无评论，快来发表第一条评论吧" :image-size="60" />
            </div>
            <div class="comment-input-area">
              <el-input v-model="commentContent" type="textarea" :rows="3" placeholder="写下你的评论..." />
              <el-button type="primary" @click="submitComment" style="margin-top: 10px;" :disabled="!commentContent.trim()">发表评论</el-button>
            </div>
          </el-tab-pane>

          <!-- 原跟进记录 Tab -->
          <el-tab-pane label="跟进记录" name="follows">
            <div v-if="currentTask.follow_records?.length">
              <el-timeline>
                <el-timeline-item v-for="record in currentTask.follow_records" :key="record.id" :timestamp="formatDate(record.create_time)" placement="top">
                  <el-card shadow="never">
                    <p>{{ record.content }}</p>
                    <span style="color: #909399; font-size: 12px">{{ record.follower_name }}</span>
                  </el-card>
                </el-timeline-item>
              </el-timeline>
            </div>
            <el-empty v-else description="暂无跟进记录" :image-size="60" />
            <div style="margin-top: 15px;" v-if="currentTask.status !== 2">
              <el-input v-model="followContent" type="textarea" :rows="3" placeholder="请输入跟进内容" />
              <el-button type="primary" @click="addFollowRecord" style="margin-top: 10px;" :disabled="!followContent.trim()">提交跟进</el-button>
            </div>
          </el-tab-pane>
        </el-tabs>
      </template>
      <template #footer>
        <el-button @click="detailVisible = false">关闭</el-button>
        <el-button v-if="currentTask && currentTask.status !== 2" type="success" @click="handleComplete(currentTask); detailVisible = false">完成任务</el-button>
        <el-button type="primary" @click="showEditDialog(currentTask); detailVisible = false">编辑</el-button>
      </template>
    </el-dialog>

    <!-- 签到弹窗 -->
    <el-dialog v-model="checkInVisible" title="任务签到" width="500px" destroy-on-close>
      <el-form :model="checkInForm" label-width="100px">
        <el-form-item label="当前位置">
          <el-input v-model="checkInForm.location" placeholder="自动获取位置" readonly />
        </el-form-item>
        <el-form-item label="经度">
          <el-input v-model="checkInForm.longitude" placeholder="自动获取" readonly />
        </el-form-item>
        <el-form-item label="纬度">
          <el-input v-model="checkInForm.latitude" placeholder="自动获取" readonly />
        </el-form-item>
        <el-form-item label="签到照片">
          <el-upload action="#" :auto-upload="false" :show-file-list="false" :on-change="handlePhotoChange">
            <el-button type="primary">上传照片</el-button>
          </el-upload>
          <div v-if="checkInForm.photo" style="margin-top: 10px">
            <img :src="checkInForm.photo" style="max-width: 200px; max-height: 200px" />
          </div>
        </el-form-item>
        <el-form-item label="备注">
          <el-input v-model="checkInForm.note" type="textarea" :rows="2" placeholder="签到备注" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="checkInVisible = false">取消</el-button>
        <el-button type="primary" @click="confirmCheckIn">确认签到</el-button>
      </template>
    </el-dialog>

    <!-- 批量分配弹窗 -->
    <el-dialog v-model="assignDialogVisible" title="批量分配负责人" width="450px" destroy-on-close>
      <el-select v-model="batchOwnerId" filterable placeholder="选择负责人" style="width: 100%">
        <el-option v-for="u in userOptions" :key="u.id" :label="u.real_name || u.username" :value="u.id" />
      </el-select>
      <template #footer>
        <el-button @click="assignDialogVisible = false">取消</el-button>
        <el-button type="primary" @click="confirmBatchAssign" :disabled="!batchOwnerId">确认分配</el-button>
      </template>
    </el-dialog>

    <!-- 批量优先级弹窗 -->
    <el-dialog v-model="priorityDialogVisible" title="批量设置优先级" width="400px" destroy-on-close>
      <el-radio-group v-model="batchPriority" size="large">
        <el-radio value="high" border><el-tag type="danger" effect="dark">高优先级</el-tag></el-radio>
        <el-radio value="medium" border><el-tag type="warning" effect="dark">中优先级</el-tag></el-radio>
        <el-radio value="low" border><el-tag type="info" effect="dark">低优先级</el-tag></el-radio>
      </el-radio-group>
      <template #footer>
        <el-button @click="priorityDialogVisible = false">取消</el-button>
        <el-button type="primary" @click="confirmBatchPriority" :disabled="!batchPriority">确认设置</el-button>
      </template>
    </el-dialog>

    <!-- 子任务列表弹窗 -->
    <el-dialog v-model="subTaskDialogVisible" title="子任务列表" width="600px" destroy-on-close>
      <el-table :data="subTaskList" border size="small">
        <el-table-column prop="title" label="子任务标题" min-width="200" />
        <el-table-column label="状态" width="100" align="center">
          <template #default="{ row }">
            <el-tag :type="row.status === 1 ? 'success' : 'info'" size="small">{{ row.status === 1 ? '已完成' : '待办' }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="assignee_name" label="负责人" width="120" />
        <el-table-column label="截止日期" width="160">
          <template #default="{ row }">{{ row.due_date ? formatDate(row.due_date) : '-' }}</template>
        </el-table-column>
      </el-table>
    </el-dialog>

    <!-- 字段配置对话框 -->
    <el-dialog v-model="fieldConfigVisible" title="任务列表字段显示配置" width="800px" destroy-on-close>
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
import { ref, reactive, computed, onMounted, watch, nextTick } from 'vue'
import { ElMessage, ElMessageBox, ElNotification } from 'element-plus'
import {
  Plus, Search, Refresh, ArrowDown, Document, Loading, CircleCheck,
  WarningFilled, Clock, List, Grid, DataLine, User, Calendar, Right,
  Back, Select, Setting, Download, RefreshLeft, ArrowUp
} from '@element-plus/icons-vue'
import { getFieldConfigList, updateFieldConfig, batchUpdateFieldOrder, resetFieldConfig } from '@/api/fieldConfig'
import request from '@/api/request'

const loading = ref(false)
const submitLoading = ref(false)
const formVisible = ref(false)
const detailVisible = ref(false)
const checkInVisible = ref(false)
const assignDialogVisible = ref(false)
const priorityDialogVisible = ref(false)
const subTaskDialogVisible = ref(false)
const isEdit = ref(false)
const formRef = ref()
const tableRef = ref()
const ganttContainer = ref()
const taskList = ref([])
const userOptions = ref([])
const currentTask = ref(null)
const followContent = ref('')
const commentContent = ref('')
const newSubTaskTitle = ref('')
const subTaskList = ref([])
const viewMode = ref('list')
const detailTab = ref('basic')
const selectedRows = ref([])
const batchOwnerId = ref(null)
const batchPriority = ref('')
const ganttRange = ref('week')
const ganttDateRange = ref([])

const stats = reactive({
  total: 0,
  pending: 0,
  in_progress: 0,
  completed: 0,
  due_today: 0,
  overdue: 0
})

const searchForm = reactive({
  keyword: '',
  status: null,
  priority: '',
  task_type: '',
  owner_id: null,
  due_range: '',
  related_module: ''
})

const pagination = reactive({ page: 1, size: 20, total: 0 })

const form = reactive({
  id: null,
  title: '',
  content: '',
  task_type: 'normal',
  priority: 'medium',
  owner_id: null,
  status: 0,
  due_date: '',
  start_date: '',
  location: '',
  reminder_enabled: 1,
  reminder_minutes: 30,
  estimated_hours: null,
  actual_hours: null,
  progress: 0,
  customer_name: ''
})

const formRules = {
  title: [{ required: true, message: '请输入任务标题', trigger: 'blur' }]
}

const checkInForm = reactive({
  location: '',
  latitude: '',
  longitude: '',
  photo: '',
  note: ''
})

const completionRate = computed(() => {
  if (stats.total === 0) return 0
  return Math.round((stats.completed / stats.total) * 100)
})

const overdueTasks = computed(() => {
  const now = new Date()
  return taskList.value.filter(t => t.status !== 2 && t.status !== 3 && t.due_date && new Date(t.due_date) < now)
})

const dueTodayTasks = computed(() => {
  const today = new Date()
  today.setHours(0, 0, 0, 0)
  const tomorrow = new Date(today)
  tomorrow.setDate(tomorrow.getDate() + 1)
  return taskList.value.filter(t =>
    t.status !== 2 &&
    t.status !== 3 &&
    t.due_date &&
    new Date(t.due_date) >= today &&
    new Date(t.due_date) < tomorrow
  )
})

const pendingTasks = computed(() => taskList.value.filter(t => t.status === 0))
const doingTasks = computed(() => taskList.value.filter(t => t.status === 1))
const doneTasks = computed(() => taskList.value.filter(t => t.status === 2))

const formDialogTitle = computed(() => {
  if (quickCreateType.value === 'follow') return '新建跟进任务'
  if (quickCreateType.value === 'delivery') return '新建交付任务'
  if (quickCreateType.value === 'visit') return '新建回访任务'
  return isEdit.value ? '编辑任务' : '新建任务'
})

const quickCreateType = ref('')

const ganttDays = computed(() => {
  const days = []
  const now = new Date()
  let startDate, endDate

  if (ganttRange.value === 'week') {
    const dayOfWeek = now.getDay() || 7
    startDate = new Date(now)
    startDate.setDate(now.getDate() - dayOfWeek + 1)
    startDate.setHours(0, 0, 0, 0)
    endDate = new Date(startDate)
    endDate.setDate(startDate.getDate() + 6)
  } else if (ganttRange.value === 'month') {
    startDate = new Date(now.getFullYear(), now.getMonth(), 1)
    endDate = new Date(now.getFullYear(), now.getMonth() + 1, 0)
  } else if (ganttRange.value === 'custom' && ganttDateRange.value?.length === 2) {
    startDate = new Date(ganttDateRange.value[0])
    endDate = new Date(ganttDateRange.value[1])
  } else {
    startDate = new Date(now)
    startDate.setDate(now.getDate() - 3)
    endDate = new Date(now)
    endDate.setDate(now.getDate() + 4)
  }

  const current = new Date(startDate)
  while (current <= endDate) {
    const d = new Date(current)
    days.push({
      date: d.toISOString().slice(0, 10),
      label: (d.getMonth() + 1) + '/' + d.getDate(),
      isWeekend: d.getDay() === 0 || d.getDay() === 6,
      isToday: d.toDateString() === now.toDateString()
    })
    current.setDate(current.getDate() + 1)
  }
  return days
})

const ganttTasks = computed(() => {
  return taskList.value.filter(t => t.due_date || t.start_date).slice(0, 20)
})

const getPriorityType = (priority) => {
  const map = { high: 'danger', medium: 'warning', low: 'info' }
  return map[priority] || 'info'
}

const getPriorityText = (priority) => {
  const map = { high: '高', medium: '中', low: '低' }
  return map[priority] || priority
}

const getTypeText = (type) => {
  const map = { normal: '普通', call: '电话', meeting: '会议', visit: '拜访', other: '其他' }
  return map[type] || type
}

const getStatusType = (status) => {
  const map = { 0: 'info', 1: 'warning', 2: 'success', 3: '' }
  return map[status] || 'info'
}

const getStatusText = (status) => {
  const map = { 0: '待办', 1: '进行中', 2: '已完成', 3: '已取消' }
  return map[status] || '未知'
}

const formatDate = (dateStr) => {
  if (!dateStr) return '-'
  const d = new Date(dateStr)
  return d.toLocaleString('zh-CN')
}

const formatDateShort = (dateStr) => {
  if (!dateStr) return '-'
  const d = new Date(dateStr)
  return (d.getMonth() + 1) + '/' + d.getDate() + ' ' + String(d.getHours()).padStart(2, '0') + ':' + String(d.getMinutes()).padStart(2, '0')
}

const getDueDateClass = (row) => {
  if (row.status === 2) return ''
  if (!row.due_date) return ''
  const dueDate = new Date(row.due_date)
  const now = new Date()
  if (dueDate < now) return 'overdue-text'
  const diffDays = Math.ceil((dueDate - now) / (1000 * 60 * 60 * 24))
  if (diffDays <= 1) return 'urgent-text'
  return ''
}

const isOverdue = (task) => {
  if (!task || task.status === 2 || task.status === 3 || !task.due_date) return false
  return new Date(task.due_date) < new Date()
}

const getProgressStatus = (row) => {
  if (row.status === 2) return 'success'
  if (isOverdue(row)) return 'exception'
  return null
}

const tableRowClassName = ({ row }) => {
  if (isOverdue(row)) return 'overdue-row'
  if (row.priority === 'high') return 'high-priority-bg'
  return ''
}

const handleSelectionChange = (rows) => {
  selectedRows.value = rows
}

const handleViewChange = () => {}

const filterOverdue = () => {
  searchForm.due_range = 'overdue'
  handleSearch()
}

const filterDueToday = () => {
  searchForm.due_range = 'today'
  handleSearch()
}

const loadUsers = async () => {
  try {
    const res = await request.get('/user/list')
    userOptions.value = res.data?.items || []
  } catch (e) { console.error(e) }
}

const loadData = async () => {
  loading.value = true
  try {
    const params = {
      page: pagination.page,
      size: pagination.size,
      ...Object.fromEntries(Object.entries(searchForm).filter(([_, v]) => v !== '' && v !== null && v !== undefined))
    }
    const res = await request.get('/task/list', { params })
    taskList.value = res.data?.items || []
    pagination.total = res.data?.total || 0
  } catch (e) { ElMessage.error('加载失败') }
  finally { loading.value = false }
}

const loadStats = async () => {
  try {
    const res = await request.get('/task/stats')
    Object.assign(stats, res.data || {})
  } catch (e) { console.error(e) }
}

const handleSearch = () => {
  pagination.page = 1
  loadData()
}

const resetSearch = () => {
  Object.assign(searchForm, {
    keyword: '', status: null, priority: '', task_type: '',
    owner_id: null, due_range: '', related_module: ''
  })
  handleSearch()
}

const showCreateDialog = () => {
  isEdit.value = false
  quickCreateType.value = ''
  resetForm()
  formVisible.value = true
}

const resetForm = () => {
  Object.assign(form, {
    id: null, title: '', content: '', task_type: 'normal',
    priority: 'medium', owner_id: null, status: 0, due_date: '',
    start_date: '', location: '', reminder_enabled: 1,
    reminder_minutes: 30, estimated_hours: null, actual_hours: null,
    progress: 0, customer_name: ''
  })
}

const handleQuickCreate = (command) => {
  quickCreateType.value = command
  isEdit.value = false
  resetForm()
  if (command === 'follow') {
    form.task_type = 'call'
    form.content = '【跟进任务】请及时联系客户了解最新需求进展...'
  } else if (command === 'delivery') {
    form.task_type = 'normal'
    form.content = '【交付任务】按计划推进交付工作，确保按时交付...'
  } else if (command === 'visit') {
    form.task_type = 'visit'
    form.content = '【回访任务】对客户进行定期回访，收集反馈意见...'
  }
  formVisible.value = true
}

const showEditDialog = (row) => {
  isEdit.value = true
  quickCreateType.value = ''
  Object.assign(form, {
    id: row.id,
    title: row.title,
    content: row.content,
    task_type: row.task_type,
    priority: row.priority,
    owner_id: row.owner_id,
    status: row.status,
    due_date: row.due_date,
    start_date: row.start_date || '',
    location: row.location,
    reminder_enabled: row.reminder_enabled,
    reminder_minutes: row.reminder_minutes || 30,
    estimated_hours: row.estimated_hours || null,
    actual_hours: row.actual_hours || null,
    progress: row.progress || 0,
    customer_name: row.customer_name || ''
  })
  formVisible.value = true
}

const handleSubmit = async () => {
  if (!formRef.value) return
  await formRef.value.validate(async (valid) => {
    if (!valid) return
    submitLoading.value = true
    try {
      const data = { ...form }
      if (isEdit.value) {
        await request.put('/task/' + form.id, data)
        ElMessage.success('更新成功')
      } else {
        await request.post('/task/', data)
        ElMessage.success('创建成功')
        showAssignNotification(data)
      }
      formVisible.value = false
      loadData()
      loadStats()
    } catch (e) { ElMessage.error(isEdit.value ? '更新失败' : '创建失败') }
    finally { submitLoading.value = false }
  })
}

const showAssignNotification = (data) => {
  if (data.owner_id) {
    const user = userOptions.value.find(u => u.id === data.owner_id)
    ElNotification({
      title: '新任务分配',
      message: '任务「' + data.title + '」已分配给 ' + (user?.real_name || user?.username || '负责人'),
      type: 'info',
      duration: 5000,
      position: 'top-right'
    })
  }
}

const showDetail = async (row) => {
  try {
    const res = await request.get('/task/' + row.id)
    currentTask.value = res.data
    followContent.value = ''
    commentContent.value = ''
    newSubTaskTitle.value = ''
    detailTab.value = 'basic'
    detailVisible.value = true
  } catch (e) { ElMessage.error('加载详情失败') }
}

const handleComplete = async (row) => {
  try {
    await ElMessageBox.confirm('确定完成任务吗?', '提示', { type: 'warning' })
    await request.post('/task/' + row.id + '/complete')
    ElMessage.success('任务已完成')
    loadData()
    loadStats()
  } catch (e) { if (e !== 'cancel') ElMessage.error('操作失败') }
}

const handleDelete = async (row) => {
  try {
    await ElMessageBox.confirm('确定删除该任务吗? 删除后不可恢复!', '提示', { type: 'warning' })
    await request.delete('/task/' + row.id)
    ElMessage.success('删除成功')
    loadData()
    loadStats()
  } catch (e) { if (e !== 'cancel') ElMessage.error('删除失败') }
}

const moveTaskStatus = async (task, newStatus) => {
  try {
    await request.put('/task/' + task.id, { status: newStatus })
    ElMessage.success(newStatus === 1 ? '任务已开始' : '任务已退回待处理')
    loadData()
    loadStats()
  } catch (e) { ElMessage.error('状态更新失败') }
}

const handleCheckIn = (row) => {
  currentTask.value = row
  Object.assign(checkInForm, { location: row.location || '', latitude: '', longitude: '', photo: '', note: '' })
  checkInVisible.value = true
  if (navigator.geolocation) {
    navigator.geolocation.getCurrentPosition(
      (position) => {
        checkInForm.latitude = position.coords.latitude.toString()
        checkInForm.longitude = position.coords.longitude.toString()
      },
      () => { ElMessage.warning('无法获取位置') }
    )
  }
}

const handlePhotoChange = (file) => {
  const reader = new FileReader()
  reader.onload = (e) => { checkInForm.photo = e.target.result }
  reader.readAsDataURL(file.raw)
}

const confirmCheckIn = async () => {
  try {
    await request.post('/task/' + currentTask.value.id + '/checkin', {
      latitude: checkInForm.latitude,
      longitude: checkInForm.longitude,
      photo: checkInForm.photo
    })
    if (checkInForm.note) {
      await request.post('/task/' + currentTask.value.id + '/follow', {
        content: checkInForm.note,
        follow_type: 'note'
      })
    }
    ElMessage.success('签到成功')
    checkInVisible.value = false
    loadData()
  } catch (e) { ElMessage.error('签到失败') }
}

const addFollowRecord = async () => {
  if (!followContent.value.trim()) return
  try {
    await request.post('/task/' + currentTask.value.id + '/follow', {
      content: followContent.value,
      follow_type: 'note'
    })
    ElMessage.success('跟进记录已添加')
    followContent.value = ''
    showDetail(currentTask.value)
  } catch (e) { ElMessage.error('添加失败') }
}

const submitComment = async () => {
  if (!commentContent.value.trim() || !currentTask.value) return
  try {
    await request.post('/task/' + currentTask.value.id + '/comment', {
      content: commentContent.value
    })
    ElMessage.success('评论发表成功')
    commentContent.value = ''
    showDetail(currentTask.value)
  } catch (e) { ElMessage.error('评论发表失败') }
}

const addSubTask = async () => {
  if (!newSubTaskTitle.value.trim() || !currentTask.value) return
  try {
    await request.post('/task/' + currentTask.value.id + '/subtask', {
      title: newSubTaskTitle.value
    })
    ElMessage.success('子任务添加成功')
    newSubTaskTitle.value = ''
    showDetail(currentTask.value)
  } catch (e) { ElMessage.error('添加子任务失败') }
}

const toggleSubTask = async (row) => {
  try {
    await request.put('/task/subtask/' + row.id, { status: row.status === 1 ? 0 : 1 })
    ElMessage.success(row.status === 1 ? '已重新打开' : '已完成')
    showDetail(currentTask.value)
  } catch (e) { ElMessage.error('操作失败') }
}

const deleteSubTask = async (row) => {
  try {
    await ElMessageBox.confirm('确定删除该子任务吗?', '提示', { type: 'warning' })
    await request.delete('/task/subtask/' + row.id)
    ElMessage.success('删除成功')
    showDetail(currentTask.value)
  } catch (e) { if (e !== 'cancel') ElMessage.error('删除失败') }
}

const showSubTasks = async (row) => {
  try {
    const res = await request.get('/task/' + row.id + '/subtasks')
    subTaskList.value = res.data || []
    subTaskDialogVisible.value = true
  } catch (e) { ElMessage.error('加载子任务失败') }
}

const batchComplete = async () => {
  try {
    await ElMessageBox.confirm('确定将选中的 ' + selectedRows.value.length + ' 个任务标记为完成吗?', '批量完成', { type: 'warning' })
    const ids = selectedRows.value.map(r => r.id)
    await request.post('/task/batch-complete', { ids })
    ElMessage.success('成功完成 ' + ids.length + ' 个任务')
    selectedRows.value = []
    loadData()
    loadStats()
  } catch (e) { if (e !== 'cancel') ElMessage.error('批量操作失败') }
}

const batchDelete = async () => {
  try {
    await ElMessageBox.confirm('确定删除选中的 ' + selectedRows.value.length + ' 个任务吗? 此操作不可恢复!', '批量删除', { type: 'error' })
    const ids = selectedRows.value.map(r => r.id)
    await request.post('/task/batch-delete', { ids })
    ElMessage.success('成功删除 ' + ids.length + ' 个任务')
    selectedRows.value = []
    loadData()
    loadStats()
  } catch (e) { if (e !== 'cancel') ElMessage.error('批量删除失败') }
}

const batchAssign = () => {
  batchOwnerId.value = null
  assignDialogVisible.value = true
}

const confirmBatchAssign = async () => {
  try {
    const ids = selectedRows.value.map(r => r.id)
    await request.post('/task/batch-assign', { ids, owner_id: batchOwnerId.value })
    const user = userOptions.value.find(u => u.id === batchOwnerId.value)
    ElMessage.success('已将 ' + ids.length + ' 个任务分配给 ' + (user?.real_name || user?.username))
    assignDialogVisible.value = false
    selectedRows.value = []
    loadData()
  } catch (e) { ElMessage.error('批量分配失败') }
}

const batchSetPriority = () => {
  batchPriority.value = ''
  priorityDialogVisible.value = true
}

const confirmBatchPriority = async () => {
  try {
    const ids = selectedRows.value.map(r => r.id)
    await request.post('/task/batch-priority', { ids, priority: batchPriority.value })
    ElMessage.success('已将 ' + ids.length + ' 个任务设置为' + getPriorityText(batchPriority.value) + '优先级')
    priorityDialogVisible.value = false
    selectedRows.value = []
    loadData()
  } catch (e) { ElMessage.error('批量设置失败') }
}

const exportSelectedCSV = () => {
  if (selectedRows.value.length === 0) {
    ElMessage.warning('请先选择要导出的任务')
    return
  }
  const headers = ['任务标题', '类型', '优先级', '负责人', '状态', '截止日期']
  const rows = selectedRows.value.map(r => [
    r.title,
    getTypeText(r.task_type),
    getPriorityText(r.priority),
    r.owner_name || '',
    getStatusText(r.status),
    r.due_date ? formatDate(r.due_date) : ''
  ])
  let csv = '\uFEFF' + headers.join(',') + '\n'
  rows.forEach(row => {
    csv += row.map(cell => '"' + (cell || '').replace(/"/g, '""') + '"').join(',') + '\n'
  })
  const blob = new Blob([csv], { type: 'text/csv;charset=utf-8;' })
  const link = document.createElement('a')
  link.href = URL.createObjectURL(blob)
  link.download = '任务导出_' + new Date().toLocaleDateString('zh-CN').replace(/\//g, '-') + '.csv'
  link.click()
  URL.revokeObjectURL(link.href)
  ElMessage.success('已导出 ' + selectedRows.value.length + ' 条任务数据')
}

const isTaskInRange = (task, dateStr) => {
  const start = task.start_date ? new Date(task.start_date) : new Date(task.create_time)
  const end = new Date(task.due_date)
  const target = new Date(dateStr)
  start.setHours(0, 0, 0, 0)
  end.setHours(23, 59, 59, 999)
  target.setHours(12, 0, 0, 0)
  return target >= start && target <= end
}

const getGanttBarClass = (task) => {
  if (task.status === 2) return 'bar-done'
  if (isOverdue(task)) return 'bar-overdue'
  if (task.status === 1) return 'bar-doing'
  return 'bar-pending'
}

const getGanttBarStyle = (task, dateStr) => {
  const start = task.start_date ? new Date(task.start_date) : new Date(task.create_time)
  const end = new Date(task.due_date)
  const target = new Date(dateStr)
  const totalDays = Math.max(1, Math.ceil((end - start) / (1000 * 60 * 60 * 24)) + 1)
  const widthPercent = Math.min(100, Math.max(40, (100 / totalDays) * 100))
  return { width: widthPercent + '%' }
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
const MODULE_TYPE = 'ticket'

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
    console.error('列宽更新失败:', error)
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
      link.download = 'ticket_field_config_' + new Date().toISOString().slice(0, 10) + '.json'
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

onMounted(() => { loadUsers(); loadData(); loadStats(); fetchFieldConfigList() })
</script>

<style scoped>
.task-container {
  padding: 12px;
  background-color: #f5f7fa;
  min-height: 100vh;
}

/* ====== 通知横幅 ====== */
.alert-banner {
  padding: 8px 12px;
  margin-bottom: 10px;
  border-radius: 6px;
  display: flex;
  align-items: center;
  gap: 8px;
  font-size: 13px;
}
.alert-warning {
  background-color: #fdf6ec;
  border: 1px solid #faecd8;
  color: #e6a23c;
}
.alert-danger {
  background-color: #fef0f0;
  border: 1px solid #fde2e2;
  color: #f56c6c;
}

/* ====== 头部卡片 ====== */
.header-card { margin-bottom: 12px; }
.header-actions {
  display: flex;
  justify-content: space-between;
  align-items: center;
}
.title-section h2 {
  margin: 0 0 3px 0;
  font-size: 18px;
  color: #303133;
}
.subtitle { margin: 0; color: #909399; font-size: 12px; }
.action-buttons { display: flex; gap: 8px; }

/* ====== 统计面板 ====== */
.stats-row { margin-bottom: 12px; }
.stat-card { cursor: transition; transition: all 0.3s ease; }
.stat-card:hover { transform: translateY(-4px); box-shadow: 0 8px 24px rgba(0,0,0,0.12); }
.stat-content {
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 8px 0;
}
.stat-icon { opacity: 0.85; }
.stat-info { flex: 1; }
.stat-value { font-size: 24px; font-weight: 700; line-height: 1.2; }
.stat-label { font-size: 12px; opacity: 0.75; margin-top: 2px; }
.rate-text { font-size: 11px; color: #67c23a; margin-top: 2px; }

.stat-total .stat-icon { color: #409eff; }
.stat-total { border-left: 4px solid #409eff; }
.stat-progress .stat-icon { color: #e6a23c; }
.stat-progress { border-left: 4px solid #e6a23c; }
.stat-completed .stat-icon { color: #67c23a; }
.stat-completed { border-left: 4px solid #67c23a; }
.stat-overdue .stat-icon { color: #f56c6c; }
.stat-overdue { border-left: 4px solid #f56c6c; }

.overdue-value { color: #f56c6c; animation: blink-red 1.5s infinite; }
@keyframes blink-red {
  0%, 100% { opacity: 1; }
  50% { opacity: 0.4; }
}
.stat-card.blink { animation: pulse-border 2s infinite; }
@keyframes pulse-border {
  0%, 100% { box-shadow: 0 0 0 0 rgba(245, 108, 108, 0.4); }
  50% { box-shadow: 0 0 0 8px rgba(245, 108, 108, 0); }
}

/* ====== 筛选区 ====== */
.filter-card { margin-bottom: 16px; }
.filter-row {
  display: flex;
  gap: 10px;
  flex-wrap: wrap;
  align-items: center;
}

/* ====== 工具栏 ====== */
.toolbar-card { margin-bottom: 16px; }
.toolbar-row {
  display: flex;
  justify-content: space-between;
  align-items: center;
}
.toolbar-left { display: flex; align-items: center; gap: 16px; }
.toolbar-right { display: flex; gap: 8px; }
.batch-info { color: #409eff; font-weight: 600; font-size: 14px; }

/* ====== 表格增强 ====== */
.table-card { margin-bottom: 16px; }
.overdue-text { color: #f56c6c; font-weight: bold; }
.urgent-text { color: #e6a23c; font-weight: bold; }
.text-danger { color: #f56c6c; font-weight: bold; }
.high-priority-row { font-weight: 600; }
:deep(.overdue-row) { background-color: #fef0f0 !important; }
:deep(.high-priority-bg) { background-color: #fdf6ec !important; }

/* ====== 看板视图 ====== */
.board-view { margin-bottom: 16px; }
.board-column {
  background: #f5f7fa;
  border-radius: 10px;
  padding: 14px;
  min-height: 500px;
}
.column-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 14px;
  padding-bottom: 10px;
  border-bottom: 2px solid #e4e7ed;
}
.column-title { font-size: 16px; font-weight: 600; }
.column-body { min-height: 400px; }

.board-pending { border-top: 4px solid #909399; }
.board-doing { border-top: 4px solid #e6a23c; }
.board-done { border-top: 4px solid #67c23a; }

.task-card {
  background: white;
  border-radius: 8px;
  padding: 14px;
  margin-bottom: 10px;
  cursor: pointer;
  transition: all 0.25s ease;
  border: 1px solid #ebeef5;
  box-shadow: 0 2px 6px rgba(0,0,0,0.04);
}
.task-card:hover {
  transform: translateY(-2px);
  box-shadow: 0 6px 16px rgba(0,0,0,0.1);
  border-color: #409eff;
}
.card-overdue { border-left: 4px solid #f56c6c; }
.card-high { border-left: 4px solid #f56c6c; }
.card-done { opacity: 0.75; }
.card-title {
  font-size: 14px;
  font-weight: 600;
  margin-bottom: 8px;
  line-height: 1.4;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}
.card-tags { display: flex; gap: 6px; margin-bottom: 8px; flex-wrap: wrap; }
.card-meta {
  display: flex;
  justify-content: space-between;
  font-size: 12px;
  color: #909399;
  margin-top: 8px;
  align-items: center;
}
.card-actions {
  display: flex;
  justify-content: flex-end;
  gap: 6px;
  margin-top: 10px;
  padding-top: 8px;
  border-top: 1px solid #f0f0f0;
}

/* ====== 甘特图 ====== */
.gantt-card { margin-bottom: 16px; }
.gantt-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 16px;
}
.gantt-header h3 { margin: 0; font-size: 18px; }
.gantt-controls { display: flex; align-items: center; gap: 10px; }
.gantt-container { overflow-x: auto; }
.gantt-grid { min-width: 100%; }

.gantt-time-header {
  display: flex;
  border-bottom: 2px solid #dcdfe6;
  position: sticky;
  top: 0;
  background: white;
  z-index: 2;
}
.gantt-task-label-header {
  width: 220px;
  min-width: 220px;
  padding: 8px 12px;
  font-weight: 600;
  font-size: 13px;
  color: #606266;
  border-right: 1px solid #ebeef5;
  background: #fafafa;
}
.gantt-timeline-header {
  display: flex;
  flex: 1;
}
.gantt-day-header {
  flex: 1;
  min-width: 48px;
  text-align: center;
  padding: 8px 4px;
  font-size: 12px;
  font-weight: 500;
  color: #606266;
  border-right: 1px solid #ebeef5;
}
.gantt-day-header.is-weekend { background: #fafafa; color: #c0c4cc; }
.gantt-day-header.is-today { background: #ecf5ff; color: #409eff; font-weight: 700; }

.gantt-row {
  display: flex;
  border-bottom: 1px solid #ebeef5;
  align-items: center;
  min-height: 44px;
}
.gantt-row:hover { background-color: #f5f7fa; }
.gantt-task-label {
  width: 220px;
  min-width: 220px;
  padding: 8px 12px;
  font-size: 13px;
  border-right: 1px solid #ebeef5;
  display: flex;
  align-items: center;
  gap: 8px;
  background: #fafafa;
}
.task-name-ellipsis {
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
  flex: 1;
}
.gantt-bars {
  display: flex;
  flex: 1;
}
.gantt-cell {
  flex: 1;
  min-width: 48px;
  height: 44px;
  border-right: 1px solid #f0f0f0;
  position: relative;
  display: flex;
  align-items: center;
  justify-content: center;
}
.gantt-cell.is-weekend { background: #fafafa; }
.gantt-cell.is-today { background: #ecf5ff; }

.gantt-bar {
  height: 24px;
  border-radius: 4px;
  cursor: pointer;
  transition: all 0.2s;
  z-index: 1;
}
.gantt-bar:hover { transform: scaleY(1.2); box-shadow: 0 2px 8px rgba(0,0,0,0.2); }
.bar-pending { background: #dcdfe6; }
.bar-doing { background: #409eff; }
.bar-done { background: #67c23a; }
.bar-overdue { background: #f56c6c; animation: bar-pulse 2s infinite; }
@keyframes bar-pulse {
  0%, 100% { opacity: 1; }
  50% { opacity: 0.65; }
}

.gantt-legend {
  display: flex;
  gap: 24px;
  justify-content: center;
  margin-top: 14px;
  padding-top: 12px;
  border-top: 1px solid #ebeef5;
}
.legend-item { display: flex; align-items: center; gap: 6px; font-size: 13px; color: #606266; }
.legend-dot {
  display: inline-block;
  width: 12px;
  height: 12px;
  border-radius: 3px;
}
.dot-pending { background: #dcdfe6; }
.dot-doing { background: #409eff; }
.dot-done { background: #67c23a; }
.dot-overdue { background: #f56c6c; }

/* ====== 详情弹窗 ====== */
.desc-content { white-space: pre-wrap; line-height: 1.6; color: #606266; }
.subtask-toolbar { display: flex; gap: 10px; align-items: center; }
.log-card { padding: 8px 14px; }
.log-card p { margin: 4px 0; }

.comment-list { max-height: 300px; overflow-y: auto; margin-bottom: 15px; }
.comment-item {
  padding: 12px;
  border-bottom: 1px solid #ebeef5;
}
.comment-header {
  display: flex;
  justify-content: space-between;
  margin-bottom: 6px;
}
.comment-time { color: #c0c4cc; font-size: 12px; }
.comment-content { color: #606266; line-height: 1.6; font-size: 14px; }
.comment-input-area { border-top: 1px solid #ebeef5; padding-top: 15px; }

/* ====== 字段配置对话框样式 ====== */
.field-config-desc { margin-bottom: 10px; }
.dialog-footer { display: flex; justify-content: flex-end; gap: 10px; }
</style>
