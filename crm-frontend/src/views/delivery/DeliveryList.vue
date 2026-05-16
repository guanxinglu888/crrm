<template>
  <div class="page-container">
    <div class="page-header"><h2>交付项目管理</h2></div>

    <!-- 顶部统计面板 -->
    <div class="stats-panel">
      <el-card shadow="hover" class="stat-card stat-total">
        <div class="stat-icon"><el-icon :size="32"><Document /></el-icon></div>
        <div class="stat-info">
          <div class="stat-value">{{ stats.total }}</div>
          <div class="stat-label">交付项目总数</div>
        </div>
      </el-card>
      <el-card shadow="hover" class="stat-card stat-progress">
        <div class="stat-icon"><el-icon :size="32"><Loading /></el-icon></div>
        <div class="stat-info">
          <div class="stat-value">{{ stats.inProgress }}</div>
          <div class="stat-label">进行中</div>
        </div>
      </el-card>
      <el-card shadow="hover" class="stat-card stat-done">
        <div class="stat-icon"><el-icon :size="32"><CircleCheck /></el-icon></div>
        <div class="stat-info">
          <div class="stat-value">{{ stats.completed }}</div>
          <div class="stat-label">已完成</div>
        </div>
      </el-card>
      <el-card shadow="hover" class="stat-card stat-rate">
        <div class="stat-icon"><el-icon :size="32"><TrendCharts /></el-icon></div>
        <div class="stat-info">
          <div class="stat-value">{{ stats.acceptRate }}<span class="stat-unit">%</span></div>
          <div class="stat-label">验收通过率</div>
        </div>
      </el-card>
    </div>

    <!-- 搜索栏增强 -->
    <div class="search-bar">
      <el-input v-model="keyword" placeholder="搜索交付编号/项目名称" clearable style="width:200px" @keyup.enter="loadList" />
      <el-select v-model="filterManager" placeholder="项目经理" clearable filterable style="width:140px">
        <el-option v-for="m in managerOptions" :key="m.id" :label="m.name" :value="m.id" />
      </el-select>
      <el-select v-model="filterStatus" placeholder="状态" clearable style="width:120px">
        <el-option label="待交付" :value="0" /><el-option label="部分交付" :value="1" /><el-option label="全部交付" :value="2" /><el-option label="已验收" :value="3" />
      </el-select>
      <el-select v-model="filterPriority" placeholder="优先级" clearable style="width:110px">
        <el-option label="高" value="高" /><el-option label="中" value="中" /><el-option label="低" value="低" />
      </el-select>
      <el-date-picker v-model="dateRange" type="daterange" range-separator="至" start-placeholder="计划开始日期" end-placeholder="计划结束日期" value-format="YYYY-MM-DD" style="width:260px" />
      <el-button type="primary" @click="loadList"><el-icon><Search /></el-icon> 搜索</el-button>
      <el-button @click="resetSearch">重置</el-button>
      <el-button type="info" @click="showFieldConfigDialog"><el-icon><Setting /></el-icon> 字段配置</el-button>
      <el-dropdown @command="handleCreateCommand" split-button type="success" @click="openCreateDialog">
        <el-icon><Plus /></el-icon> 新建交付
        <template #dropdown>
          <el-dropdown-menu>
            <el-dropdown-item command="blank">📝 空白创建</el-dropdown-item>
            <el-dropdown-item command="from-contract">📋 从合同创建</el-dropdown-item>
          </el-dropdown-menu>
        </template>
      </el-dropdown>
    </div>

    <!-- 表格增强 + 风险提示 -->
    <el-table :data="deliveryList" v-loading="loading" border stripe :row-class-name="tableRowClassName">
      <!-- 动态渲染字段列 -->
      <template v-for="field in visibleFieldConfigs" :key="field.field_key">
        <!-- 交付编号 - 特殊渲染 -->
        <el-table-column
          v-if="field.field_key === 'delivery_no'"
          :prop="field.field_key"
          :label="field.field_name"
          :width="field.field_width || 150"
          fixed
        >
          <template #default="{row}">
            <span :class="{'risk-delay': isDelayed(row), 'risk-soon': isDueSoon(row)}">{{ row.delivery_no }}</span>
            <el-tag v-if="isDelayed(row)" type="danger" size="small" effect="dark" style="margin-left:4px">已延期{{ delayDays(row) }}天</el-tag>
            <el-tag v-else-if="isDueSoon(row)" type="warning" size="small" effect="dark" style="margin-left:4px">即将到期</el-tag>
          </template>
        </el-table-column>
        <!-- 客户 - 特殊渲染 -->
        <el-table-column
          v-else-if="field.field_key === 'customer_id'"
          :prop="field.field_key"
          :label="field.field_name"
          :width="field.field_width || 130"
          min-width="130"
        >
          <template #default="{row}">{{ getCustomerName(row.customer_id) }}</template>
        </el-table-column>
        <!-- 项目经理 - 特殊渲染 -->
        <el-table-column
          v-else-if="field.field_key === 'manager_name'"
          :prop="field.field_key"
          :label="field.field_name"
          :width="field.field_width || 100"
        >
          <template #default="{row}">{{ row.manager_name || '-' }}</template>
        </el-table-column>
        <!-- 关联合同 - 特殊渲染 -->
        <el-table-column
          v-else-if="field.field_key === 'contract_id'"
          :prop="field.field_key"
          :label="field.field_name"
          :width="field.field_width || 100"
        >
          <template #default="{row}">{{ row.contract_id || '-' }}</template>
        </el-table-column>
        <!-- 优先级 - 特殊渲染 -->
        <el-table-column
          v-else-if="field.field_key === 'priority'"
          :prop="field.field_key"
          :label="field.field_name"
          :width="field.field_width || 80"
        >
          <template #default="{row}">
            <el-tag :type="priorityType(row.priority)" size="small" effect="dark">{{ row.priority || '中' }}</el-tag>
          </template>
        </el-table-column>
        <!-- 进度 - 特殊渲染 -->
        <el-table-column
          v-else-if="field.field_key === 'progress'"
          :prop="field.field_key"
          :label="field.field_name"
          :width="field.field_width || 140"
        >
          <template #default="{row}">
            <el-progress :percentage="row.progress || 0" :stroke-width="10" :color="progressColor(row.progress || 0)" :text-inside="true" />
          </template>
        </el-table-column>
        <!-- 交付状态 - 特殊渲染 -->
        <el-table-column
          v-else-if="field.field_key === 'status'"
          :prop="field.field_key"
          :label="field.field_name"
          :width="field.field_width || 95"
        >
          <template #default="{row}"><el-tag :type="deliveryStatusType(row.status)">{{ deliveryStatusText(row.status) }}</el-tag></template>
        </el-table-column>
        <!-- 验收状态 - 特殊渲染 -->
        <el-table-column
          v-else-if="field.field_key === 'accept_status'"
          :prop="field.field_key"
          :label="field.field_name"
          :width="field.field_width || 95"
        >
          <template #default="{row}"><el-tag :type="acceptStatusType(row.accept_status)">{{ acceptStatusText(row.accept_status) }}</el-tag></template>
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
      <el-table-column label="操作" width="420" fixed="right">
        <template #default="{row}">
          <el-button type="primary" link size="small" @click="viewDetail(row)">详情</el-button>
          <el-button type="success" link size="small" @click="openEditDialog(row)">编辑</el-button>
          <el-button type="warning" link size="small" @click="openDetailDrawer(row, 'gantt')">阶段</el-button>
          <el-button link size="small" @click="openDetailDrawer(row, 'task')">任务</el-button>
          <el-button link size="small" @click="openDetailDrawer(row, 'ship')">发货</el-button>
          <el-button type="danger" link size="small" v-if="row.accept_status===0" @click="openAcceptDialog(row)">验收</el-button>
          <el-button type="info" link size="small" @click="handleDelete(row)">删除</el-button>
        </template>
      </el-table-column>
    </el-table>
    <el-pagination v-model:current-page="page" v-model:page-size="size" :total="total" :page-sizes="[10,20,50,100]" layout="total, sizes, prev, pager, next" @current-change="loadList" @size-change="loadList" />

    <!-- 新建/编辑交付对话框 - 组件化 -->
    <DeliveryFormDialog
      :visible="formVisible"
      :mode="formMode"
      :edit-data="editDataRow"
      :customer-options="customerOptions"
      :contract-options="contractOptions"
      :manager-options="managerOptions"
      @update:visible="formVisible = $event"
      @success="onFormSuccess"
    />

    <!-- R12: 从合同选择创建交付 -->
    <el-dialog v-model="contractSelectVisible" title="📋 选择合同创建交付" width="700px" destroy-on-close>
      <el-alert title="选择一个已签约/执行中的合同，系统将自动带入客户、产品明细等信息" type="info" :closable="false" show-icon style="margin-bottom:16px" />

      <el-table :data="availableContracts" v-loading="contractSelectLoading" border size="small" highlight-current-row @current-change="selectedContract = $event">
        <el-table-column prop="contract_no" label="合同编号" width="140" />
        <el-table-column label="合同名称" min-width="180" show-overflow-tooltip>
          <template #default="{row}">{{ row.contract_name || row.project_name || '-' }}</template>
        </el-table-column>
        <el-table-column label="客户" width="130">
          <template #default="{row}">
            {{ customerOptions.find(c => c.id === row.customer_id)?.company_name || row.customer_id }}
          </template>
        </el-table-column>
        <el-table-column label="金额" width="110" align="right">
          <template #default="{row}">¥{{ Number(row.total_amount || row.amount || 0).toFixed(2) }}</template>
        </el-table-column>
        <el-table-column prop="end_date" label="到期日" width="110" />
        <el-table-column label="产品数" width="80" align="center">
          <template #default="{row}">
            <el-tag size="small">{{ row.items?.length || 0 }}项</el-tag>
          </template>
        </el-table-column>
        <el-table-column label="操作" width="100" align="center">
          <template #default="{row}">
            <el-button type="primary" size="small" @click="createFromContract(row)">创建交付</el-button>
          </template>
        </el-table-column>
      </el-table>

      <el-empty v-if="!contractSelectLoading && availableContracts.length === 0" description="暂无可用的合同" />

      <template #footer>
        <el-button @click="contractSelectVisible = false">取消</el-button>
      </template>
    </el-dialog>

    <!-- ========== 详情抽屉（集成全部子模块）========== -->
    <el-drawer v-model="drawerVisible" :title="'交付项目详情 - '+(detailData?.delivery_no||'')" direction="rtl" size="85%" destroy-on-close>
      <template v-if="detailData">
        <!-- 风险提示卡片 -->
        <el-alert
          v-if="isDelayed(detailData)"
          :title="'⚠️ 项目已延期 ' + (delayDays(detailData) || '') + ' 天，请尽快处理！'"
          type="error"
          show-icon
          :closable="false"
          style="margin-bottom:16px"
        />
        <el-alert
          v-else-if="isDueSoon(detailData)"
          :title="`⏰ 项目即将在 3 天内到期，请注意进度！`"
          type="warning"
          show-icon
          :closable="false"
          style="margin-bottom:16px"
        />

        <!-- 基本信息描述 -->
        <el-descriptions :column="3" border size="small" style="margin-bottom:20px">
          <el-descriptions-item label="交付编号">{{ detailData.delivery_no }}</el-descriptions-item>
          <el-descriptions-item label="项目名称">{{ detailData.project_name || '-' }}</el-descriptions-item>
          <el-descriptions-item label="客户">{{ getCustomerName(detailData.customer_id) }}</el-descriptions-item>
          <el-descriptions-item label="项目经理">{{ detailData.manager_name || '-' }}</el-descriptions-item>
          <el-descriptions-item label="交付类型">{{ detailData.delivery_type }}</el-descriptions-item>
          <el-descriptions-item label="优先级">
            <el-tag :type="priorityType(detailData.priority)" size="small" effect="dark">{{ detailData.priority || '中' }}</el-tag>
          </el-descriptions-item>
          <el-descriptions-item label="计划周期">{{ detailData.plan_start_date || '-' }} ~ {{ detailData.plan_end_date || '-' }}</el-descriptions-item>
          <el-descriptions-item label="整体进度">
            <el-progress :percentage="detailData.progress || 0" :stroke-width="14" :color="progressColor(detailData.progress||0)" :text-inside="true" style="width:180px" />
          </el-descriptions-item>
          <el-descriptions-item label="交付状态"><el-tag :type="deliveryStatusType(detailData.status)">{{ deliveryStatusText(detailData.status) }}</el-tag></el-descriptions-item>
          <el-descriptions-item label="验收状态"><el-tag :type="acceptStatusType(detailData.accept_status)">{{ acceptStatusText(detailData.accept_status) }}</el-tag></el-descriptions-item>
          <el-descriptions-item label="备注" :span="3">{{ detailData.remark || '-' }}</el-descriptions-item>
        </el-descriptions>

        <!-- Tab页签 -->
        <el-tabs v-model="activeTab" type="border-card">

          <!-- Tab1: 交付明细 -->
          <el-tab-pane label="交付明细" name="items">
            <el-table :data="detailData.items || []" border size="small">
              <el-table-column prop="product_name" label="产品名称" min-width="150" />
              <el-table-column prop="quantity" label="数量" width="80" />
              <el-table-column prop="delivered_quantity" label="已交付" width="80" />
              <el-table-column prop="remark" label="备注" />
            </el-table>
            <div v-if="!detailData.items?.length" style="text-align:center;color:#999;padding:30px">暂无交付明细</div>
          </el-tab-pane>

          <!-- Tab2: 阶段甘特图 -->
          <el-tab-pane label="阶段甘特图" name="gantt">
            <div class="gantt-section">
              <div class="gantt-toolbar">
                <el-button type="primary" size="small" @click="openStageDialog(null)">+ 添加阶段</el-button>
                <div class="gantt-legend">
                  <span class="legend-item"><i class="legend-dot dot-pending"></i> 未开始</span>
                  <span class="legend-item"><i class="legend-dot dot-running"></i> 进行中</span>
                  <span class="legend-item"><i class="legend-dot dot-done"></i> 已完成</span>
                  <span class="legend-item"><i class="legend-dot dot-delayed"></i> 延期</span>
                </div>
              </div>
              <div class="gantt-chart" v-if="stageList.length">
                <div class="gantt-header">
                  <div class="gantt-label-col">阶段名称</div>
                  <div class="gantt-timeline-col">
                    <div class="gantt-timeline-grid" :style="{gridTemplateColumns:'repeat('+ganttDaysCount+',1fr)'}">
                      <div v-for="(d,idx) in ganttDateRange" :key="idx" class="gantt-day-label" :class="{'gantt-weekend': isWeekend(d)}">{{ formatGanttDay(d) }}</div>
                    </div>
                  </div>
                </div>
                <div v-for="(stage,idx) in stageList" :key="idx" class="gantt-row" :class="{'gantt-row-hover':hoverStage===idx}" @mouseenter="hoverStage=idx" @mouseleave="hoverStage=-1">
                  <div class="gantt-label-col gantt-stage-name">
                    <span>{{ stage.stage_name }}</span>
                    <div class="stage-actions" v-if="hoverStage===idx">
                      <el-button type="primary" link size="small" @click="openStageDialog(stage)">编辑</el-button>
                      <el-button type="danger" link size="small" @click="deleteStage(stage)">删除</el-button>
                    </div>
                  </div>
                  <div class="gantt-timeline-col">
                    <div class="gantt-timeline-track" :style="{gridTemplateColumns:'repeat('+ganttDaysCount+',1fr)'}">
                      <div v-for="(_,di) in ganttDaysCount" :key="di" class="gantt-cell" :class="{'gantt-cell-weekend': isWeekend(ganttDateRange[di])}" />
                      <div
                        class="gantt-bar"
                        :class="'bar-'+getStageStatusClass(stage)"
                        :style="getBarStyle(stage)"
                        @click="showStageTooltip(stage,$event)"
                      >
                        <div class="gantt-bar-inner">
                          <span class="gantt-bar-text">{{ stage.progress || 0 }}%</span>
                          <div class="gantt-bar-progress" :style="{width:(stage.progress||0)+'%'}"></div>
                        </div>
                      </div>
                    </div>
                  </div>
                </div>
              </div>
              <el-empty v-else description="暂无阶段数据，点击上方按钮添加" />
            </div>
          </el-tab-pane>

          <!-- Tab3: 任务看板 -->
          <el-tab-pane label="任务看板" name="taskboard">
            <div class="kanban-toolbar">
              <el-button type="primary" size="small" @click="openTaskDialog(null)">+ 新增任务</el-button>
            </div>
            <div class="kanban-board">
              <div class="kanban-column" v-for="col in kanbanColumns" :key="col.key">
                <div class="kanban-column-header" :class="'header-'+col.key">
                  <span>{{ col.label }} ({{ taskList.filter(t=>t.status===col.key).length }})</span>
                </div>
                <div class="kanban-cards" @dragover.prevent @drop="onTaskDrop($event,col.key)">
                  <div
                    v-for="task in taskList.filter(t=>t.status===col.key)"
                    :key="task.id"
                    class="kanban-card"
                    :class="'card-priority-'+(task.priority||'中')"
                    draggable="true"
                    @dragstart="onTaskDragStart($event,task)"
                  >
                    <div class="card-title">{{ task.task_name }}</div>
                    <div class="card-meta">
                      <span><el-icon><User /></el-icon> {{ task.assignee || '未分配' }}</span>
                      <span><el-icon><Calendar /></el-icon> {{ task.due_date || '-' }}</span>
                    </div>
                    <div class="card-footer">
                      <el-tag :type="priorityType(task.priority)" size="small" effect="plain">{{ task.priority||'中' }}</el-tag>
                      <div class="card-move-btns">
                        <el-button-group size="small">
                          <el-button :disabled="col.key==='todo'" icon="Back" @click="moveTask(task,'todo')" title="移到待处理" />
                          <el-button :disabled="col.key==='doing'" icon="Right" @click="moveTask(task,'doing')" title="移到进行中" />
                          <el-button :disabled="col.key==='done'" icon="CircleCheck" @click="moveTask(task,'done')" title="移到已完成" />
                        </el-button-group>
                      </div>
                    </div>
                  </div>
                </div>
              </div>
            </div>
          </el-tab-pane>

          <!-- Tab4: 发货记录 -->
          <el-tab-pane label="发货记录" name="shipping">
            <div class="ship-toolbar">
              <el-button type="primary" size="small" @click="openShipDialog(null)">+ 新增发货</el-button>
            </div>
            <el-table :data="shipList" border size="small" v-if="shipList.length">
              <el-table-column prop="tracking_no" label="物流单号" min-width="160">
                <template #default="{row}">
                  <el-link type="primary" :underline="false" @click="trackShipping(row)">{{ row.tracking_no }}</el-link>
                </template>
              </el-table-column>
              <el-table-column prop="recipient" label="收货人" width="100" />
              <el-table-column prop="address" label="收货地址" min-width="180" show-overflow-tooltip />
              <el-table-column prop="ship_date" label="发货时间" width="120" />
              <el-table-column prop="carrier" label="物流公司" width="100" />
              <el-table-column label="状态" width="90">
                <template #default="{row}"><el-tag :type="shipStatusType(row.status)" size="small">{{ shipStatusText(row.status) }}</el-tag></template>
              </el-table-column>
              <el-table-column label="操作" width="130">
                <template #default="{row}">
                  <el-button type="primary" link size="small" @click="trackShipping(row)">追踪</el-button>
                  <el-button type="warning" link size="small" @click="openShipDialog(row)">编辑</el-button>
                  <el-button type="danger" link size="small" @click="deleteShip(row)">删除</el-button>
                </template>
              </el-table-column>
            </el-table>
            <el-empty v-else description="暂无发货记录，点击上方按钮添加" />
          </el-tab-pane>

          <!-- Tab5: 部署进度 -->
          <el-tab-pane label="部署进度" name="deploy">
            <div class="deploy-section">
              <el-steps :active="deployActiveStep" finish-status="success" process-status="process" align-center style="margin-bottom:24px">
                <el-step v-for="(step,idx) in deploySteps" :key="idx" :title="step.name" :description="step.date ? '计划:' + step.date : ''" />
              </el-steps>
              <el-table :data="deploySteps" border size="small">
                <el-table-column prop="name" label="步骤" width="120" />
                <el-table-column prop="plan_date" label="计划完成时间" width="140" />
                <el-table-column prop="actual_date" label="实际完成时间" width="140" />
                <el-table-column prop="owner" label="负责人" width="100" />
                <el-table-column label="状态" width="100">
                  <template #default="{row}">
                    <el-tag :type="deployStepStatusType(row.status)" size="small" effect="dark">
                      {{ deployStepStatusText(row.status) }}
                    </el-tag>
                  </template>
                </el-table-column>
                <el-table-column prop="remark" label="备注" show-overflow-tooltip />
              </el-table>
            </div>
          </el-tab-pane>

          <!-- Tab6: 验收文档 -->
          <el-tab-pane label="验收文档" name="acceptance">
            <div class="accept-section">
              <div class="accept-toolbar">
                <el-upload
                  ref="uploadRef"
                  action="#"
                  :auto-upload="false"
                  :on-change="handleFileChange"
                  :file-list="uploadFileList"
                  multiple
                  :limit="10"
                  accept=".pdf,.doc,.docx,.xls,.xlsx,.png,.jpg,.jpeg"
                >
                  <el-button type="primary" size="small"><el-icon><Upload /></el-icon> 上传文档</el-button>
                  <template #tip><div class="el-upload__tip">支持 pdf/doc/xls/png/jpg 格式，单文件不超过10MB</div></template>
                </el-upload>
                <el-button type="success" size="small" @click="startFullAcceptance" :disabled="detailData.accept_status!==0">发起验收</el-button>
              </div>
              <el-table :data="docList" border size="small" v-if="docList.length" style="margin-top:12px">
                <el-table-column prop="file_name" label="文件名" min-width="200" show-overflow-tooltip />
                <el-table-column prop="file_type" label="类型" width="100" />
                <el-table-column prop="upload_time" label="上传时间" width="170" />
                <el-table-column prop="uploader" label="上传人" width="100" />
                <el-table-column label="操作" width="120">
                  <template #default="{row}">
                    <el-button type="primary" link size="small" @click="previewDoc(row)">预览</el-button>
                    <el-button type="danger" link size="small" @click="deleteDoc(row)">删除</el-button>
                  </template>
                </el-table-column>
              </el-table>
              <el-empty v-else description="暂无验收文档，请上传相关文档后发起验收" />
            </div>
          </el-tab-pane>

        </el-tabs>
      </template>
    </el-drawer>

    <!-- ===== 子对话框 ===== -->

    <!-- 阶段编辑对话框 -->
    <el-dialog v-model="stageDialogVisible" :title="editingStageId?'编辑阶段':'添加阶段'" width="560px" destroy-on-close>
      <el-form :model="stageForm" label-width="110px">
        <el-form-item label="阶段名称"><el-input v-model="stageForm.stage_name" placeholder="如：需求分析、开发测试、部署上线" /></el-form-item>
        <el-row :gutter="16">
          <el-col :span="12">
            <el-form-item label="计划开始"><el-date-picker v-model="stageForm.plan_start" type="date" value-format="YYYY-MM-DD" style="width:100%" /></el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="计划结束"><el-date-picker v-model="stageForm.plan_end" type="date" value-format="YYYY-MM-DD" style="width:100%" /></el-form-item>
          </el-col>
        </el-row>
        <el-row :gutter="16">
          <el-col :span="12">
            <el-form-item label="实际开始"><el-date-picker v-model="stageForm.actual_start" type="date" value-format="YYYY-MM-DD" style="width:100%" placeholder="可选" /></el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="实际结束"><el-date-picker v-model="stageForm.actual_end" type="date" value-format="YYYY-MM-DD" style="width:100%" placeholder="可选" /></el-form-item>
          </el-col>
        </el-row>
        <el-form-item label="负责人"><el-input v-model="stageForm.owner" placeholder="阶段负责人" /></el-form-item>
        <el-form-item label="进度">
          <el-slider v-model="stageForm.progress" :min="0" :max="100" :format-tooltip="v=>v+'%'" />
        </el-form-item>
        <el-form-item label="状态">
          <el-radio-group v-model="stageForm.status">
            <el-radio value="pending">未开始</el-radio>
            <el-radio value="running">进行中</el-radio>
            <el-radio value="done">已完成</el-radio>
          </el-radio-group>
        </el-form-item>
        <el-form-item label="备注"><el-input v-model="stageForm.remark" type="textarea" :rows="2" /></el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="stageDialogVisible=false">取消</el-button>
        <el-button type="primary" @click="saveStage">确定</el-button>
      </template>
    </el-dialog>

    <!-- 任务编辑对话框 -->
    <el-dialog v-model="taskDialogVisible" :title="editingTaskId?'编辑任务':'新增任务'" width="520px" destroy-on-close>
      <el-form :model="taskForm" label-width="90px">
        <el-form-item label="任务名称"><el-input v-model="taskForm.task_name" placeholder="输入任务名称" /></el-form-item>
        <el-form-item label="任务描述"><el-input v-model="taskForm.description" type="textarea" :rows="2" /></el-form-item>
        <el-row :gutter="16">
          <el-col :span="12">
            <el-form-item label="负责人">
              <el-select v-model="taskForm.assignee" filterable allow-create clearable placeholder="选择或输入负责人" style="width:100%">
                <el-option v-for="u in managerOptions" :key="u.id" :label="u.name" :value="u.name" />
              </el-select>
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="截止日期"><el-date-picker v-model="taskForm.due_date" type="date" value-format="YYYY-MM-DD" style="width:100%" /></el-form-item>
          </el-col>
        </el-row>
        <el-form-item label="优先级">
          <el-radio-group v-model="taskForm.priority">
            <el-radio value="高">高</el-radio><el-radio value="中">中</el-radio><el-radio value="低">低</el-radio>
          </el-radio-group>
        </el-form-item>
        <el-form-item label="状态">
          <el-select v-model="taskForm.status" style="width:100%">
            <el-option label="待处理" value="todo" /><el-option label="进行中" value="doing" /><el-option label="已完成" value="done" />
          </el-select>
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="taskDialogVisible=false">取消</el-button>
        <el-button type="primary" @click="saveTask">确定</el-button>
      </template>
    </el-dialog>

    <!-- 发货编辑对话框 -->
    <el-dialog v-model="shipDialogVisible" :title="editingShipId?'编辑发货':'新增发货'" width="560px" destroy-on-close>
      <el-form :model="shipForm" label-width="100px">
        <el-form-item label="物流单号"><el-input v-model="shipForm.tracking_no" placeholder="输入物流追踪单号" /></el-form-item>
        <el-form-item label="物流公司">
          <el-select v-model="shipForm.carrier" style="width:100%" allow-create filterable placeholder="选择或输入">
            <el-option label="顺丰速运" value="顺丰速运" /><el-option label="京东物流" value="京东物流" />
            <el-option label="中通快递" value="中通快递" /><el-option label="圆通速递" value="圆通速递" />
            <el-option label="韵达快递" value="韵达快递" /><el-option label="德邦快递" value="德邦快递" />
            <el-option label="EMS邮政" value="EMS邮政" /><el-option label="自提/自送" value="自提/自送" />
          </el-select>
        </el-form-item>
        <el-form-item label="收货人"><el-input v-model="shipForm.recipient" placeholder="收货人姓名" /></el-form-item>
        <el-form-item label="联系电话"><el-input v-model="shipForm.phone" placeholder="联系电话" /></el-form-item>
        <el-form-item label="收货地址"><el-input v-model="shipForm.address" type="textarea" :rows="2" placeholder="详细收货地址" /></el-form-item>
        <el-form-item label="发货时间"><el-date-picker v-model="shipForm.ship_date" type="datetime" value-format="YYYY-MM-DD HH:mm:ss" style="width:100%" /></el-form-item>
        <el-form-item label="发货内容"><el-input v-model="shipForm.content" type="textarea" :rows="2" placeholder="发货物品说明" /></el-form-item>
        <el-form-item label="状态">
          <el-select v-model="shipForm.status" style="width:100%">
            <el-option label="已发货" value="shipped" /><el-option label="运输中" value="transit" />
            <el-option label="已签收" value="received" /><el-option label="异常" value="exception" />
          </el-select>
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="shipDialogVisible=false">取消</el-button>
        <el-button type="primary" @click="saveShip">确定</el-button>
      </template>
    </el-dialog>

    <!-- 物流追踪弹窗 -->
    <el-dialog v-model="trackVisible" title="物流追踪" width="500px">
      <el-timeline v-if="trackTimeline.length">
        <el-timeline-item v-for="(t,idx) in trackTimeline" :key="idx" :timestamp="t.time" :type="t.type" placement="top">
          {{ t.desc }}
        </el-timeline-item>
      </el-timeline>
      <el-empty v-else description="暂无物流信息" />
    </el-dialog>

    <!-- 完整验收对话框 -->
    <el-dialog v-model="fullAcceptVisible" title="项目验收" width="640px" destroy-on-close>
      <el-form :model="acceptFullForm" label-width="100px">
        <el-divider content-position="left">验收项检查</el-divider>
        <div class="accept-items-list">
          <div v-for="(item,idx) in acceptCheckItems" :key="idx" class="accept-check-item">
            <el-checkbox v-model="item.checked">{{ item.name }}</el-checkbox>
            <el-input v-if="item.checked && item.hasIssue" v-model="item.issue" size="small" placeholder="问题描述" style="width:200px;margin-left:8px" />
            <el-switch v-model="item.hasIssue" active-text="有问题" inactive-text="正常" size="small" style="margin-left:8px" v-if="item.checked" />
          </div>
        </div>
        <el-divider content-position="left">问题记录</el-divider>
        <el-form-item label="问题描述">
          <el-input v-model="acceptFullForm.issues" type="textarea" :rows="3" placeholder="记录验收中发现的问题..." />
        </el-form-item>
        <el-form-item label="整改要求">
          <el-input v-model="acceptFullForm.fix_requirement" type="textarea" :rows="2" placeholder="整改要求与期限..." />
        </el-form-item>
        <el-divider content-position="left">签名确认</el-divider>
        <el-row :gutter="24">
          <el-col :span="12">
            <el-form-item label="甲方确认人"><el-input v-model="acceptFullForm.client_signer" placeholder="甲方代表签字" /></el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="乙方确认人"><el-input v-model="acceptFullForm.vendor_signer" placeholder="乙方代表签字" /></el-form-item>
          </el-col>
        </el-row>
        <el-form-item label="验收结论">
          <el-radio-group v-model="acceptFullForm.result">
            <el-radio :value="1">验收通过</el-radio>
            <el-radio :value="2">有条件通过（需整改）</el-radio>
            <el-radio :value="3">验收不通过</el-radio>
          </el-radio-group>
        </el-form-item>
        <el-form-item label="备注"><el-input v-model="acceptFullForm.remark" type="textarea" :rows="2" /></el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="fullAcceptVisible=false">取消</el-button>
        <el-button type="primary" @click="submitFullAcceptance">提交验收</el-button>
      </template>
    </el-dialog>

    <!-- 原始简单验收对话框（保留兼容） -->
    <el-dialog v-model="acceptVisible" title="交付验收" width="400px">
      <el-form label-width="100px">
        <el-form-item label="交付编号">{{ currentDelivery?.delivery_no }}</el-form-item>
        <el-form-item label="验收结果">
          <el-radio-group v-model="acceptForm.accept_status">
            <el-radio :value="1">验收通过</el-radio>
            <el-radio :value="2">验收未通过</el-radio>
          </el-radio-group>
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="acceptVisible=false">取消</el-button>
        <el-button type="primary" @click="submitAccept">确定</el-button>
      </template>
    </el-dialog>

    <!-- 字段配置对话框 -->
    <el-dialog v-model="fieldConfigVisible" title="交付列表字段显示配置" width="800px" destroy-on-close>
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

    <!-- 明细管理对话框（保留原有功能） -->
    <el-dialog v-model="itemVisible" :title="'交付明细 - '+currentDelivery?.delivery_no" width="700px" destroy-on-close>
      <el-table :data="deliveryItems" border size="small">
        <el-table-column label="产品" min-width="150">
          <template #default="{row}">
            <el-select v-if="row._editing" v-model="row.product_id" filterable placeholder="选择产品" @change="onProductSelect(row)" style="width:100%">
              <el-option v-for="p in productOptions" :key="p.id" :label="p.product_name" :value="p.id" />
            </el-select>
            <span v-else>{{ row.product_name }}</span>
          </template>
        </el-table-column>
        <el-table-column label="数量" width="100">
          <template #default="{row}">
            <el-input-number v-if="row._editing" v-model="row.quantity" :min="1" size="small" style="width:100%" />
            <span v-else>{{ row.quantity }}</span>
          </template>
        </el-table-column>
        <el-table-column label="已交付" width="100">
          <template #default="{row}">
            <el-input-number v-if="row._editing" v-model="row.delivered_quantity" :min="0" size="small" style="width:100%" />
            <span v-else>{{ row.delivered_quantity }}</span>
          </template>
        </el-table-column>
        <el-table-column label="备注" min-width="120">
          <template #default="{row}">
            <el-input v-if="row._editing" v-model="row.remark" size="small" />
            <span v-else>{{ row.remark }}</span>
          </template>
        </el-table-column>
        <el-table-column label="操作" width="120">
          <template #default="{row}">
            <template v-if="row._editing">
              <el-button type="success" link size="small" @click="saveItem(row)">保存</el-button>
              <el-button link size="small" @click="cancelItem(row)">取消</el-button>
            </template>
            <template v-else>
              <el-button type="primary" link size="small" @click="editItem(row)">编辑</el-button>
              <el-button type="danger" link size="small" @click="deleteItem(row)">删除</el-button>
            </template>
          </template>
        </el-table-column>
      </el-table>
      <div style="margin-top:10px">
        <el-button type="primary" size="small" @click="addItem">添加明细</el-button>
      </div>
    </el-dialog>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted } from 'vue'
import request from '@/api/request'
import { getCustomerList } from '@/api/customer'
import { getContractList } from '@/api/contract'
import { getProductList } from '@/api/product'
import {
  getDeliveryList, getDeliveryDetail, createDelivery, deleteDelivery,
  getDeliveryItems, createDeliveryItem, updateDeliveryItem, deleteDeliveryItem,
  acceptDelivery
} from '@/api/delivery'
import { ElMessage, ElMessageBox } from 'element-plus'
import { getFieldConfigList, updateFieldConfig, batchUpdateFieldOrder, resetFieldConfig } from '@/api/fieldConfig'
import DeliveryFormDialog from '@/components/delivery/DeliveryFormDialog.vue'
import {
  Document, Loading, CircleCheck, TrendCharts, Search, Plus,
  User, Calendar, Upload, Back, Right as RightIcon, Setting, RefreshLeft,
  ArrowUp, ArrowDown, Download, Delete
} from '@element-plus/icons-vue'

const loading = ref(false)
const deliveryList = ref([])
const total = ref(0)
const page = ref(1)
const size = ref(20)
const keyword = ref('')
const filterManager = ref(null)
const filterStatus = ref(null)
const filterPriority = ref('')
const dateRange = ref(null)
const customerOptions = ref([])
const contractOptions = ref([])
const productOptions = ref([])
const managerOptions = ref([])

const formVisible = ref(false)
const formMode = ref<'create' | 'edit'>('create')
const editDataRow = ref<any>(null)

// R12: 从合同创建交付相关变量
const selectedContract = ref(null)
const contractSelectVisible = ref(false)
const contractSelectLoading = ref(false)
const availableContracts = ref([])

const detailVisible = ref(false)
const detailData = ref(null)

const itemVisible = ref(false)
const currentDelivery = ref(null)
const deliveryItems = ref([])

const acceptVisible = ref(false)
const acceptForm = ref({accept_status:1})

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
const MODULE_TYPE = 'delivery'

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
      link.download = 'delivery_field_config_' + new Date().toISOString().slice(0, 10) + '.json'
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
      console.error('重置失败:', error)
      ElMessage.error('重置失败')
    }
  }
}

const deliveryStatusText = (s) => ({0:'待交付',1:'部分交付',2:'全部交付',3:'已验收'}[s]||'未知')
const deliveryStatusType = (s) => ({0:'info',1:'warning',2:'success',3:''}[s]||'info')
const acceptStatusText = (s) => ({0:'未验收',1:'已通过',2:'未通过'}[s]||'未知')
const acceptStatusType = (s) => ({0:'info',1:'success',2:'danger'}[s]||'info')
const priorityType = (p) => ({'高':'danger','中':'warning','低':'info','':undefined}[p]||'info')

const progressColor = (p) => {
  if (p >= 80) return '#67C23A'
  if (p >= 50) return '#E6A23C'
  if (p >= 20) return '#409EFF'
  return '#909399'
}

const stats = computed(() => {
  const list = deliveryList.value
  const total = list.length
  const inProgress = list.filter(r => [0,1,2].includes(r.status)).length
  const completed = list.filter(r => r.status === 3).length
  const accepted = list.filter(r => r.accept_status === 1).length
  const rate = total > 0 ? Math.round((accepted / total) * 100) : 0
  return { total, inProgress, completed, acceptRate: rate }
})

const isDelayed = (row) => {
  if (!row.plan_end_date) return false
  const today = new Date()
  today.setHours(0,0,0,0)
  const planEnd = new Date(row.plan_end_date)
  planEnd.setHours(0,0,0,0)
  return today > planEnd && ![2,3].includes(row.status)
}

const isDueSoon = (row) => {
  if (!row.plan_end_date || isDelayed(row)) return false
  const today = new Date()
  today.setHours(0,0,0,0)
  const planEnd = new Date(row.plan_end_date)
  planEnd.setHours(0,0,0,0)
  const diff = Math.ceil((planEnd - today) / (1000*60*60*24))
  return diff >= 0 && diff <= 3 && ![2,3].includes(row.status)
}

const delayDays = (row) => {
  if (!row.plan_end_date) return 0
  const today = new Date()
  today.setHours(0,0,0,0)
  const planEnd = new Date(row.plan_end_date)
  planEnd.setHours(0,0,0,0)
  return Math.max(0, Math.ceil((today - planEnd) / (1000*60*60*24)))
}

const tableRowClassName = ({row}) => {
  if (isDelayed(row)) return 'row-delayed'
  if (isDueSoon(row)) return 'row-soon'
  return ''
}

const getCustomerName = (id) => {
  const c = customerOptions.value.find(x => x.id === id)
  return c ? c.company_name : (id || '-')
}

const loadOptions = async () => {
  try {
    const [cRes, ctRes, pRes, mRes] = await Promise.all([
      getCustomerList({page:1,size:500,status:1}),
      getContractList({page:1,size:500}),
      getProductList({page:1,size:500}),
      request.get('/user/list', {params:{page:1,size:500,role:'manager'}}).catch(() => ({data:{items:[]}}))
    ])
    customerOptions.value = cRes.data?.items || []
    contractOptions.value = ctRes.data?.items || []
    productOptions.value = pRes.data?.items || []
    managerOptions.value = mRes.data?.items || [
      {id:1,name:'张三'}, {id:2,name:'李四'}, {id:3,name:'王五'},
      {id:4,name:'赵六'}, {id:5,name:'钱七'}
    ]
  } catch(e) { console.error('加载选项失败:', e) }
}

const loadList = async () => {
  loading.value = true
  try {
    const params = {page:page.value, size:size.value}
    if (keyword.value) params.keyword = keyword.value
    if (filterManager.value !== null && filterManager.value !== '') params.manager_id = filterManager.value
    if (filterStatus.value !== null && filterStatus.value !== '') params.status = filterStatus.value
    if (filterPriority.value) params.priority = filterPriority.value
    if (dateRange.value?.length === 2) {
      params.plan_start_from = dateRange.value[0]
      params.plan_start_to = dateRange.value[1]
    }
    const res = await getDeliveryList(params)
    deliveryList.value = res.data?.items || []
    total.value = res.data?.total || 0
  } catch(e) { ElMessage.error('加载失败') }
  finally { loading.value = false }
}

const resetSearch = () => {
  keyword.value = ''
  filterManager.value = null
  filterStatus.value = null
  filterPriority.value = ''
  dateRange.value = null
  loadList()
}

const openCreateDialog = () => {
  formMode.value = 'create'
  editDataRow.value = null
  formVisible.value = true
}

// R12: 创建命令分发
function handleCreateCommand(cmd) {
  if (cmd === 'blank') {
    openCreateDialog()
  } else if (cmd === 'from-contract') {
    showContractSelectDialog()
  }
}

// R12: 从合同选择对话框
function showContractSelectDialog() {
  contractSelectVisible.value = true
  loadAvailableContracts()
}

async function loadAvailableContracts() {
  contractSelectLoading.value = true
  try {
    const res = await getContractList({ page: 1, size: 50, status: 'active' })
    availableContracts.value = (res.data?.items || []).filter(c =>
      c.status === '执行中' || c.status === 'active' || !['已完成','已终止','已作废'].includes(c.status)
    )
  } catch (e) {
    availableContracts.value = []
  } finally {
    contractSelectLoading.value = false
  }
}

async function createFromContract(contract) {
  try {
    const deliveryPayload = {
      project_name: (contract.contract_name || '项目') + ' - 交付实施',
      customer_id: contract.customer_id,
      manager_id: null,
      contract_id: contract.id,
      priority: '高',
      delivery_type: guessDeliveryType(contract),
      plan_start_date: new Date().toISOString().slice(0, 10),
      plan_end_date: calculatePlanEndDate(contract),
      remark: '【从合同 ' + (contract.contract_no || contract.id) + ' 创建】\n合同金额: ¥' + (contract.total_amount || contract.amount || 0)
    }

    const res = await createDelivery(deliveryPayload)
    const deliveryId = res.data?.id

    if (deliveryId && contract.items && contract.items.length > 0) {
      for (const item of contract.items) {
        await createDeliveryItem(deliveryId, {
          delivery_id: deliveryId,
          product_id: item.product_id,
          product_name: item.product_name,
          quantity: item.quantity || 1,
          delivered_quantity: 0,
          remark: `来自合同明细`
        }).catch(() => {})
      }
    }

    ElMessage.success('✅ 交付项目已创建！' + (contract.items?.length ? '已导入 ' + contract.items.length + ' 条产品明细' : ''))
    contractSelectVisible.value = false
    formVisible.value = false
    loadList()

    if (deliveryId) {
      viewDetail({ id: deliveryId, ...deliveryPayload })
    }
  } catch (e) {
    ElMessage.error('创建交付失败: ' + (e.response?.data?.detail || e.message))
  }
}

// R12: 根据合同信息推测交付类型
function guessDeliveryType(contract) {
  const name = (contract.contract_name || '').toLowerCase()
  const type = (contract.delivery_type || '').toLowerCase()
  if (type.includes('硬件') || name.includes('设备') || name.includes('服务器')) return '硬件交付'
  if (type.includes('服务') || name.includes('咨询') || name.includes('培训')) return '服务实施'
  if (name.includes('软件') || name.includes('系统') || name.includes('平台')) return '软件部署'
  return '混合交付'
}

// R12: 计算计划结束日期（默认合同周期+30天缓冲）
function calculatePlanEndDate(contract) {
  if (contract.end_date) {
    const end = new Date(contract.end_date)
    end.setDate(end.getDate() + 30)
    return end.toISOString().slice(0, 10)
  }
  const d = new Date()
  d.setMonth(d.getMonth() + 3)
  return d.toISOString().slice(0, 10)
}

const openEditDialog = (row) => {
  formMode.value = 'edit'
  editDataRow.value = row
  formVisible.value = true
}

const onFormSuccess = () => {
  loadList()
}

const handleDelete = async (row) => {
  try {
    await ElMessageBox.confirm('确定删除该交付记录?', '提示', {type:'warning'})
    await deleteDelivery(row.id)
    ElMessage.success('删除成功')
    loadList()
  } catch(e) { if (e !== 'cancel') ElMessage.error('删除失败') }
}

// ========== 详情抽屉 ==========
const drawerVisible = ref(false)
const activeTab = ref('items')

const viewDetail = async (row) => {
  try {
    const res = await getDeliveryDetail(row.id)
    detailData.value = res.data
    activeTab.value = 'items'
    drawerVisible.value = true
    initSubModules(row.id)
  } catch(e) { ElMessage.error('加载详情失败') }
}

const openDetailDrawer = async (row, tab) => {
  try {
    const res = await getDeliveryDetail(row.id)
    detailData.value = res.data
    activeTab.value = tab
    drawerVisible.value = true
    initSubModules(row.id)
  } catch(e) { ElMessage.error('加载详情失败') }
}

// ========== 子模块数据初始化 ==========
const stageList = ref([])
const taskList = ref([])
const shipList = ref([])
const docList = ref([])
const uploadFileList = ref([])
const uploadRef = ref(null)
let _currentDeliveryId = null

const initSubModules = async (deliveryId) => {
  _currentDeliveryId = deliveryId
  try {
    const [sRes, tRes, shRes, dRes] = await Promise.all([
      request.get('/delivery/' + deliveryId + '/stages').catch(() => ({data:[]})),
      request.get('/delivery/' + deliveryId + '/tasks').catch(() => ({data:[]})),
      request.get('/delivery/' + deliveryId + '/shippings').catch(() => ({data:[]})),
      request.get('/delivery/' + deliveryId + '/docs').catch(() => ({data:[]}))
    ])
    stageList.value = sRes.data || []
    taskList.value = (tRes.data || []).map(t => ({...t, status: t.status || 'todo'}))
    shipList.value = shRes.data || []
    docList.value = dRes.data || []
  } catch(e) { console.error('子模块加载失败:', e) }
}

// ========== 甘特图模块 ==========
const hoverStage = ref(-1)
const ganttDaysCount = computed(() => {
  if (!stageList.value.length) return 30
  let minD = '', maxD = ''
  stageList.value.forEach(s => {
    const ps = s.plan_start || detailData.value?.plan_start_date || new Date().toISOString().slice(0,10)
    const pe = s.plan_end || detailData.value?.plan_end_date || ''
    if (!minD || ps < minD) minD = ps
    if (!maxD || pe > maxD) maxD = pe
  })
  if (!minD || !maxD) return 30
  const start = new Date(minD)
  const end = new Date(maxD)
  end.setDate(end.getDate() + 7)
  const days = Math.ceil((end - start) / (1000*60*60*24))
  return Math.max(days, 30)
})

const ganttDateRange = computed(() => {
  if (!stageList.value.length) return []
  let minD = ''
  stageList.value.forEach(s => {
    const ps = s.plan_start || detailData.value?.plan_start_date || new Date().toISOString().slice(0,10)
    if (!minD || ps < minD) minD = ps
  })
  const base = minD ? new Date(minD) : new Date()
  base.setDate(base.getDate() - 7)
  const arr = []
  for (let i = 0; i < ganttDaysCount.value; i++) {
    const d = new Date(base)
    d.setDate(d.getDate() + i)
    arr.push(d.toISOString().slice(0,10))
  }
  return arr
})

const isWeekend = (dateStr) => {
  const d = new Date(dateStr)
  const day = d.getDay()
  return day === 0 || day === 6
}

const formatGanttDay = (dateStr) => {
  const d = new Date(dateStr)
  return d.getDate()
}

const getStageStatusClass = (stage) => {
  if (stage.status === 'done') return 'done'
  if (stage.status === 'running') return 'running'
  if (stage.status === 'pending') return 'pending'
  if (isStageDelayed(stage)) return 'delayed'
  return 'pending'
}

const isStageDelayed = (stage) => {
  if (!stage.plan_end || stage.status === 'done') return false
  const today = new Date()
  today.setHours(0,0,0,0)
  const pe = new Date(stage.plan_end)
  pe.setHours(0,0,0,0)
  return today > pe
}

const getBarStyle = (stage) => {
  if (!stage.plan_start || !ganttDateRange.value.length) return {}
  const baseDate = ganttDateRange.value[0]
  const startDate = new Date(stage.plan_start)
  let endDate = stage.plan_end ? new Date(stage.plan_end) : new Date(startDate)
  endDate.setDate(endDate.getDate() + 1)
  const startOffset = Math.max(0, Math.floor((startDate - new Date(baseDate)) / (1000*60*60*24)))
  const duration = Math.max(1, Math.ceil((endDate - startDate) / (1000*60*60*24)))
  const totalDays = ganttDaysCount.value
  const leftPct = (startOffset / totalDays) * 100
  const widthPct = (duration / totalDays) * 100
  return {
    left: leftPct + '%',
    width: Math.min(widthPct, 98 - leftPct) + '%'
  }
}

const showStageTooltip = (stage, e) => {
  ElMessage.info((stage.stage_name || '') + ': 计划' + (stage.plan_start||'-') + '~' + (stage.plan_end||'-') + ' | 实际' + (stage.actual_start||'-') + '~' + (stage.actual_end||'-') + ' | 进度' + (stage.progress||0) + '% | ' + (stage.owner||'-'))
}

// 阶段CRUD
const stageDialogVisible = ref(false)
const editingStageId = ref(null)
const stageForm = ref({
  stage_name:'', plan_start:'', plan_end:'',
  actual_start:'', actual_end:'', owner:'', progress:0, status:'pending', remark:''
})

const openStageDialog = (stage) => {
  if (stage) {
    editingStageId.value = stage.id
    stageForm.value = {...stage}
  } else {
    editingStageId.value = null
    stageForm.value = {
      stage_name:'', plan_start: detailData.value?.plan_start_date || '',
      plan_end: detailData.value?.plan_end_date || '',
      actual_start:'', actual_end:'', owner:'', progress:0, status:'pending', remark:''
    }
  }
  stageDialogVisible.value = true
}

const saveStage = async () => {
  try {
    const payload = {...stageForm.value, delivery_id: _currentDeliveryId}
    if (editingStageId.value) {
      await request.put('/delivery/stage/' + editingStageId.value, payload)
      ElMessage.success('阶段更新成功')
    } else {
      const res = await request.post('/delivery/' + _currentDeliveryId + '/stage', payload)
      if (res.data?.id) payload.id = res.data.id
      ElMessage.success('阶段创建成功')
    }
    stageDialogVisible.value = false
    if (!_currentDeliveryId) return
    const sRes = await request.get('/delivery/' + _currentDeliveryId + '/stages').catch(() => ({data:[]}))
    stageList.value = sRes.data || []
  } catch(e) { ElMessage.error(e.response?.data?.detail || '保存失败') }
}

const deleteStage = async (stage) => {
  try {
    await ElMessageBox.confirm('确定删除阶段"' + (stage.stage_name || '') + '"?', '提示', {type:'warning'})
    await request.delete('/delivery/stage/' + stage.id)
    ElMessage.success('删除成功')
    stageList.value = stageList.value.filter(s => s.id !== stage.id)
  } catch(e) { if (e !== 'cancel') ElMessage.error('删除失败') }
}

// ========== 任务看板模块 ==========
const kanbanColumns = [
  { key: 'todo', label: '待处理' },
  { key: 'doing', label: '进行中' },
  { key: 'done', label: '已完成' }
]

let dragTask = null

const onTaskDragStart = (e, task) => {
  dragTask = task
  e.dataTransfer.effectAllowed = 'move'
}

const onTaskDrop = (e, targetStatus) => {
  e.preventDefault()
  if (!dragTask || dragTask.status === targetStatus) { dragTask = null; return }
  moveTask(dragTask, targetStatus)
  dragTask = null
}

const moveTask = async (task, newStatus) => {
  if (task.status === newStatus) return
  const oldStatus = task.status
  task.status = newStatus
  try {
    await request.put('/delivery/task/' + task.id, {status: newStatus})
    ElMessage.success('任务"' + (task.task_name || '') + '"已移至' + (kanbanColumns.find(c=>c.key===newStatus)?.label||newStatus))
  } catch(e) {
    task.status = oldStatus
    ElMessage.error('状态更新失败')
  }
}

const taskDialogVisible = ref(false)
const editingTaskId = ref(null)
const taskForm = ref({
  task_name:'', description:'', assignee:'', due_date:'', priority:'中', status:'todo'
})

const openTaskDialog = (task) => {
  if (task) {
    editingTaskId.value = task.id
    taskForm.value = {...task}
  } else {
    editingTaskId.value = null
    taskForm.value = {task_name:'', description:'', assignee:'', due_date:'', priority:'中', status:'todo'}
  }
  taskDialogVisible.value = true
}

const saveTask = async () => {
  try {
    const payload = {...taskForm.value, delivery_id: _currentDeliveryId}
    if (editingTaskId.value) {
      await request.put('/delivery/task/' + editingTaskId.value, payload)
      ElMessage.success('任务更新成功')
    } else {
      const res = await request.post('/delivery/' + _currentDeliveryId + '/task', payload)
      if (res.data?.id) payload.id = res.data.id
      else payload.id = Date.now()
      ElMessage.success('任务创建成功')
    }
    taskDialogVisible.value = false
    const tRes = await request.get('/delivery/' + _currentDeliveryId + '/tasks').catch(() => ({data:[]}))
    taskList.value = (tRes.data || []).map(t => ({...t, status: t.status || 'todo'}))
  } catch(e) { ElMessage.error(e.response?.data?.detail || '保存失败') }
}

// ========== 发货记录模块 ==========
const shipDialogVisible = ref(false)
const editingShipId = ref(null)
const shipForm = ref({
  tracking_no:'', carrier:'', recipient:'', phone:'', address:'',
  ship_date:new Date().toISOString().replace('T',' ').slice(0,19), content:'', status:'shipped'
})

const shipStatusText = (s) => ({shipped:'已发货', transit:'运输中', received:'已签收', exception:'异常'}[s]||'未知')
const shipStatusType = (s) => ({shipped:'info', transit:'warning', received:'success', exception:'danger'}[s]||'info')

const openShipDialog = (ship) => {
  if (ship) {
    editingShipId.value = ship.id
    shipForm.value = {...ship}
  } else {
    editingShipId.value = null
    shipForm.value = {
      tracking_no:'', carrier:'', recipient:'', phone:'', address:'',
      ship_date:new Date().toISOString().replace('T',' ').slice(0,19), content:'', status:'shipped'
    }
  }
  shipDialogVisible.value = true
}

const saveShip = async () => {
  try {
    const payload = {...shipForm.value, delivery_id: _currentDeliveryId}
    if (editingShipId.value) {
      await request.put('/delivery/shipping/' + editingShipId.value, payload)
      ElMessage.success('发货记录更新成功')
    } else {
      const res = await request.post('/delivery/' + _currentDeliveryId + '/shipping', payload)
      if (res.data?.id) payload.id = res.data.id
      ElMessage.success('发货记录创建成功')
    }
    shipDialogVisible.value = false
    const shRes = await request.get('/delivery/' + _currentDeliveryId + '/shippings').catch(() => ({data:[]}))
    shipList.value = shRes.data || []
  } catch(e) { ElMessage.error(e.response?.data?.detail || '保存失败') }
}

const deleteShip = async (ship) => {
  try {
    await ElMessageBox.confirm('确定删除该发货记录?', '提示', {type:'warning'})
    await request.delete('/delivery/shipping/' + ship.id)
    ElMessage.success('删除成功')
    shipList.value = shipList.value.filter(s => s.id !== ship.id)
  } catch(e) { if (e !== 'cancel') ElMessage.error('删除失败') }
}

const trackVisible = ref(false)
const trackTimeline = ref([])

const trackShipping = (ship) => {
  trackTimeline.value = generateMockTrack(ship)
  trackVisible.value = true
}

const generateMockTrack = (ship) => {
  const timeline = [{time: ship.ship_date || '-', desc: (ship.carrier||'') + ' 已揽件', type:'primary'}]
  if (ship.status === 'transit' || ['received','exception'].includes(ship.status)) {
    timeline.push({time: addDays(ship.ship_date,1), desc: '包裹正在运输途中...', type:'warning'})
  }
  if (ship.status === 'received') {
    timeline.push({time: addDays(ship.ship_date,2), desc: '已由 ' + (ship.recipient||'收货人') + ' 签收', type:'success'})
  }
  if (ship.status === 'exception') {
    timeline.push({time: addDays(ship.ship_date,2), desc: '配送异常，请联系客服', type:'danger'})
  }
  return timeline
}

const addDays = (dateStr, n) => {
  if (!dateStr) return '-'
  const d = new Date(dateStr)
  d.setDate(d.getDate() + n)
  return d.toISOString().replace('T',' ').slice(0,19)
}

// ========== 部署进度模块 ==========
const deploySteps = ref([
  {name:'环境准备', plan_date:'', actual_date:'', owner:'', status:'pending', remark:''},
  {name:'安装部署', plan_date:'', actual_date:'', owner:'', status:'pending', remark:''},
  {name:'配置调试', plan_date:'', actual_date:'', owner:'', status:'pending', remark:''},
  {name:'用户培训', plan_date:'', actual_date:'', owner:'', status:'pending', remark:''},
  {name:'上线验收', plan_date:'', actual_date:'', owner:'', status:'pending', remark:''}
])

const deployActiveStep = computed(() => {
  const steps = deploySteps.value
  for (let i = 0; i < steps.length; i++) {
    if (steps[i].status !== 'done') return i
  }
  return steps.length
})

const deployStepStatusText = (s) => ({pending:'未开始', running:'进行中', done:'已完成', delayed:'延期'}[s]||'未知')
const deployStepStatusType = (s) => ({pending:'info', running:'primary', done:'success', delayed:'danger'}[s]||'info')

// ========== 验收文档模块 ==========
const handleFileChange = (file) => {
  uploadFileList.value.push(file)
  ElMessage.info('文件"' + (file.name || '') + '"已选择，等待提交')
}

const previewDoc = (doc) => {
  ElMessage.info('预览文档: ' + (doc.file_name || '') + '（实际项目中此处打开预览窗口或下载链接）')
}

const deleteDoc = async (doc) => {
  try {
    await ElMessageBox.confirm('确定删除文档"' + (doc.file_name || '') + '"?', '提示', {type:'warning'})
    await request.delete('/delivery/doc/' + doc.id)
    docList.value = docList.value.filter(d => d.id !== doc.id)
    ElMessage.success('删除成功')
  } catch(e) { if (e !== 'cancel') ElMessage.error('删除失败') }
}

// 完整验收流程
const fullAcceptVisible = ref(false)
const acceptFullForm = ref({
  issues:'', fix_requirement:'', client_signer:'', vendor_signer:'', result:1, remark:''
})

const acceptCheckItems = ref([
  {name:'功能完整性验证', checked:false, hasIssue:false, issue:''},
  {name:'性能指标达标', checked:false, hasIssue:false, issue:''},
  {name:'安全合规检查', checked:false, hasIssue:false, issue:''},
  {name:'用户培训完成', checked:false, hasIssue:false, issue:''},
  {name:'文档资料齐全', checked:false, hasIssue:false, issue:''},
  {name:'运维交接完成', checked:false, hasIssue:false, issue:''}
])

const startFullAcceptance = () => {
  acceptCheckItems.value.forEach(i => { i.checked = false; i.hasIssue = false; i.issue = '' })
  acceptFullForm.value = {issues:'', fix_requirement:'', client_signer:'', vendor_signer:'', result:1, remark:''}
  fullAcceptVisible.value = true
}

const submitFullAcceptance = async () => {
  try {
    const unchecked = acceptCheckItems.value.filter(i => !i.checked)
    if (unchecked.length > 0 && acceptFullForm.value.result === 1) {
      ElMessage.warning('存在未勾选的验收项，无法直接通过验收')
      return
    }
    const payload = {
      ...acceptFullForm.value,
      check_items: acceptCheckItems.value.map(i => ({
        name:i.name, checked:i.checked, has_issue:i.hasIssue, issue:i.issue
      }))
    }
    await request.post('/delivery/' + _currentDeliveryId + '/full_accept', payload)
    ElMessage.success('验收信息已提交')
    fullAcceptVisible.value = false
    loadList()
    if (_currentDeliveryId) {
      const res = await request.get('/delivery/' + _currentDeliveryId).catch(()=>null)
      if (res?.data) detailData.value = res.data
    }
  } catch(e) { ElMessage.error(e.response?.data?.detail || '提交失败') }
}

// ========== 原有明细管理 ==========
const openItemDialog = async (row) => {
  currentDelivery.value = row
  try {
    const res = await getDeliveryItems(row.id)
    deliveryItems.value = (res.data || []).map(i => ({...i, _editing:false, _original:{...i}}))
    itemVisible.value = true
  } catch(e) { ElMessage.error('加载明细失败') }
}

const onProductSelect = (row) => {
  const p = productOptions.value.find(x => x.id === row.product_id)
  if (p) row.product_name = p.product_name
}

const addItem = () => {
  deliveryItems.value.push({id:null, _editing:true, _isNew:true, product_id:null, product_name:'', quantity:1, delivered_quantity:0, remark:''})
}

const editItem = (row) => {
  row._original = {...row}
  row._editing = true
}

const cancelItem = (row) => {
  if (row._isNew) {
    deliveryItems.value = deliveryItems.value.filter(i => i !== row)
  } else {
    Object.assign(row, row._original)
    row._editing = false
  }
}

const saveItem = async (row) => {
  try {
    if (row._isNew || !row.id) {
      const res = await createDeliveryItem(currentDelivery.value.id, {
        delivery_id: currentDelivery.value.id,
        product_id: row.product_id,
        product_name: row.product_name,
        quantity: row.quantity,
        delivered_quantity: row.delivered_quantity,
        remark: row.remark
      })
      row.id = res.data?.id
      row._isNew = false
    } else {
      await updateDeliveryItem(row.id, {
        product_id: row.product_id,
        product_name: row.product_name,
        quantity: row.quantity,
        delivered_quantity: row.delivered_quantity,
        remark: row.remark
      })
    }
    row._editing = false
    ElMessage.success('保存成功')
  } catch(e) { ElMessage.error('保存失败') }
}

const deleteItem = async (row) => {
  try {
    await ElMessageBox.confirm('确定删除该明细?', '提示', {type:'warning'})
    if (row.id) await deleteDeliveryItem(row.id)
    deliveryItems.value = deliveryItems.value.filter(i => i !== row)
    ElMessage.success('删除成功')
  } catch(e) { if (e !== 'cancel') ElMessage.error('删除失败') }
}

const openAcceptDialog = (row) => {
  currentDelivery.value = row
  acceptForm.value = {accept_status:1}
  acceptVisible.value = true
}

const submitAccept = async () => {
  try {
    await acceptDelivery(currentDelivery.value.id, acceptForm.value)
    ElMessage.success('验收操作成功')
    // R12: 简单验收通过后也触发回访
    try {
      await createFollowUp({
        customer_id: currentDelivery.value?.customer_id,
        contract_id: currentDelivery.value?.contract_id,
        follow_type: '电话',
        content: `[系统自动] 交付项目已通过验收，请跟进客户使用情况`,
        follow_time: new Date(Date.now() + 3 * 24 * 60 * 60 * 1000).toISOString().replace('T', ' ').slice(0, 19),
        next_follow_time: new Date(Date.now() + 14 * 24 * 60 * 60 * 1000).toISOString().slice(0, 10),
        satisfaction: null, feedback_summary: '', renewal_intent: '',
        problem: '', new_requirement: '', duration: 30, follow_cycle: '1个月',
        _source_type: 'delivery_accept_simple',
        _source_id: currentDelivery.value?.id
      })
    } catch (e) { /* 自动创建回访失败 */ }
    acceptVisible.value = false
    loadList()
  } catch(e) { ElMessage.error(e.response?.data?.detail || '操作失败') }
}

onMounted(() => { loadOptions(); loadList(); fetchFieldConfigList() })
</script>

<style scoped>
.page-container { padding: 12px; background:#f5f7fa; min-height:100vh; }
.page-header { margin-bottom: 12px; }
.page-header h2 { margin: 0; font-size: 18px; color:#303133; }

/* 统计面板 */
.stats-panel { display:flex; gap:12px; margin-bottom:12px; flex-wrap:wrap; }
.stat-card { flex:1; min-width:180px; display:flex; align-items:center; padding:0 14px; cursor:default; transition:all .3s; border-radius:8px; overflow:hidden; }
.stat-card:hover { transform:translateY(-3px); box-shadow:0 6px 16px rgba(0,0,0,.12); }
.stat-card .stat-icon { margin-right:12px; display:flex; align-items:center; justify-content:center; width:44px; height:44px; border-radius:10px; color:#fff; font-size:20px; }
.stat-card .stat-info { flex:1; }
.stat-value { font-size:22px; font-weight:700; line-height:1.2; color:#303133; }
.stat-unit { font-size:14px; font-weight:400; color:#909399; margin-left:2px; }
.stat-label { font-size:12px; color:#909399; margin-top:2px; }
.stat-total .stat-icon { background:linear-gradient(135deg,#667eea,#764ba2); }
.stat-progress .stat-icon { background:linear-gradient(135deg,#f093fb,#f5576c); }
.stat-done .stat-icon { background:linear-gradient(135deg,#4facfe,#00f2fe); }
.stat-rate .stat-icon { background:linear-gradient(135deg,#43e97b,#38f9d7); }

/* 搜索栏 */
.search-bar { display:flex; gap:8px; margin-bottom:12px; flex-wrap:wrap; align-items:center; background:#fff; padding:12px; border-radius:8px; box-shadow:0 2px 8px rgba(0,0,0,.06); }

/* 风险样式 */
.risk-delay { color:#F56C6C; font-weight:600; }
.risk-soon { color:#E6A23C; font-weight:600; }
:deep(.row-delayed) { background-color:#fef0f0 !important; }
:deep(.row-soon) { background-color:#fdf6ec !important; }

/* 看板 */
.kanban-toolbar { margin-bottom:10px; }
.kanban-board { display:flex; gap:10px; min-height:280px; }
.kanban-column { flex:1; display:flex; flex-direction:column; background:#f5f7fa; border-radius:8px; overflow:hidden; min-width:220px; }
.kanban-column-header { padding:8px 12px; font-weight:600; font-size:13px; color:#fff; text-align:center; }
.header-todo { background:#909399; }
.header-doing { background:#409EFF; }
.header-done { background:#67C23A; }
.kanban-cards { flex:1; padding:8px; overflow-y:auto; display:flex; flex-direction:column; gap:6px; min-height:180px; }
.kanban-card { background:#fff; border-radius:6px; padding:10px; box-shadow:0 1px 4px rgba(0,0,0,.08); cursor:grab; transition:all .2s; border-left:3px solid transparent; }
.kanban-card:hover { box-shadow:0 3px 10px rgba(0,0,0,.14); }
.card-priority-高 { border-left-color:#F56C6C; }
.card-priority-中 { border-left-color:#E6A23C; }
.card-priority-低 { border-left-color:#67C23A; }
.card-title { font-weight:600; font-size:13px; margin-bottom:6px; color:#303133; word-break:break-all; }
.card-meta { display:flex; gap:10px; font-size:11px; color:#909399; margin-bottom:6px; flex-wrap:wrap; align-items:center; }
.card-footer { display:flex; justify-content:space-between; align-items:center; }
.card-move-btns { display:flex; gap:2px; }

/* 甘特图 */
.gantt-section { padding:3px 0; }
.gantt-toolbar { display:flex; justify-content:space-between; align-items:center; margin-bottom:10px; }
.gantt-legend { display:flex; gap:12px; font-size:11px; color:#606266; }
.legend-item { display:flex; align-items:center; gap:3px; }
.legend-dot { display:inline-block; width:10px; height:10px; border-radius:3px; }
.dot-pending { background:#DCDFE6; }
.dot-running { background:#409EFF; }
.dot-done { background:#67C23A; }
.dot-delayed { background:#F56C6C; }
.gantt-chart { border:1px solid #EBEEF5; border-radius:6px; overflow-x:auto; }
.gantt-header { display:flex; border-bottom:1px solid #EBEEF5; position:sticky;top:0;background:#fff;z-index:2; }
.gantt-row { display:flex; border-bottom:1px solid#EBEEF5; transition:background .15s; min-height:42px; }
.gantt-row-hover { background:#ecf5ff; }
.gantt-label-col { width:140px; min-width:140px; flex-shrink:0; padding:6px 8px; border-right:1px solid #EBEEF5; display:flex; align-items:center; font-size:12px; position:relative; }
.gantt-stage-name { flex-direction:column; align-items:flex-start; justify-content:center; }
.stage-actions { position:absolute; right:4px; top:50%; transform:translateY(-50%); display:flex; gap:2px; opacity:0; transition:opacity .2s; }
.gantt-stage-name:hover .stage-actions { opacity:1; }
.gantt-timeline-col { flex:1; min-width:360px; position:relative; }
.gantt-timeline-grid { display:grid; border-bottom:1px solid #EBEEF5; }
.gantt-day-label { text-align:center; font-size:10px; color:#909399; padding:3px 0; border-right:1px solid #F0F0F0; }
.gantt-weekend { background:#fafafa; color:#C0C4CC; }
.gantt-timeline-track { display:grid; position:relative; height:100%; min-height:38px; }
.gantt-cell { border-right:1px solid #F0F0F0; min-height:38px; }
.gantt-cell-weekend { background:#fafafa; }
.gantt-bar { position:absolute; top:5px; height:28px; border-radius:4px; z-index:1; cursor:pointer; transition:transform .15s; min-width:18px; }
.gantt-bar:hover { transform:scaleY(1.15); z-index:10; }
.gantt-bar-inner { width:100%; height:100%; border-radius:4px; position:relative; overflow:hidden; display:flex; align-items:center; justify-content:center; }
.gantt-bar-text { position:relative; z-index:2; font-size:10px; color:#fff; font-weight:600; text-shadow:0 1px 2px rgba(0,0,0,.3); pointer-events:none; }
.gantt-bar-progress { position:absolute; left:0; bottom:0; right:0; height:100%; background:rgba(255,255,255,.25); z-index:1; pointer-events:none; }
.bar-pending { background:#DCDFE6; }
.bar-running { background:linear-gradient(135deg,#409EFF,#79bbff); animation:gantt-pulse 2s infinite; }
.bar-done { background:linear-gradient(135deg,#67C23A,#95d475); }
.bar-delayed { background:linear-gradient(135deg,#F56C6C,#fab6b6); animation:gantt-flash 1.5s infinite; }

@keyframes gantt-pulse {
  0%,100% { box-shadow:0 0 0 0 rgba(64,158,255,.35); }
  50% { box-shadow:0 0 0 6px rgba(64,158,255,0); }
}
@keyframes gantt-flash {
  0%,100% { opacity:1; }
  50% { opacity:.65; }
}

/* 发货 & 部署 & 验收 */
.ship-toolbar, .accept-toolbar { margin-bottom:10px; display:flex; gap:8px; flex-wrap:wrap; align-items:center; }
.deploy-section { padding:6px 0; }
.accept-section { padding:6px 0; }
.accept-items-list { display:flex; flex-direction:column; gap:8px; }
.accept-check-item { display:flex; align-items:center; padding:5px 0; border-bottom:1px dashed #EBEEF5; }
</style>
