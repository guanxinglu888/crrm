<template>
  <div class="followup-list">
    <!-- ========== 顶部统计面板 ========== -->
    <el-row :gutter="16" class="stat-panel">
      <el-col :span="6">
        <el-card shadow="hover" class="stat-card">
          <div class="stat-content">
            <div class="stat-icon" style="background: linear-gradient(135deg, #409eff, #66b1ff)"><el-icon><Calendar /></el-icon></div>
            <div class="stat-info"><div class="stat-value">{{ stats.total }}</div><div class="stat-label">回访计划总数</div></div>
          </div>
        </el-card>
      </el-col>
      <el-col :span="6">
        <el-card shadow="hover" class="stat-card">
          <div class="stat-content">
            <div class="stat-icon" style="background: linear-gradient(135deg, #67c23a, #85ce61)"><el-icon><CircleCheck /></el-icon></div>
            <div class="stat-info"><div class="stat-value">{{ stats.completed }}</div><div class="stat-label">已完成数</div></div>
          </div>
        </el-card>
      </el-col>
      <el-col :span="6">
        <el-card shadow="hover" class="stat-card">
          <div class="stat-content">
            <div class="stat-icon" style="background: linear-gradient(135deg, #e6a23c, #f0c78a)"><el-icon><TrendCharts /></el-icon></div>
            <div class="stat-info"><div class="stat-value">{{ stats.completionRate }}%</div><div class="stat-label">完成率</div></div>
          </div>
        </el-card>
      </el-col>
      <el-col :span="6">
        <el-card shadow="hover" class="stat-card">
          <div class="stat-content">
            <div class="stat-icon" style="background: linear-gradient(135deg, #f56c6c, #f89898)"><el-icon><Warning /></el-icon></div>
            <div class="stat-info"><div class="stat-value">{{ stats.thisWeekPending }}</div><div class="stat-label">本周待回访</div></div>
          </div>
        </el-card>
      </el-col>
    </el-row>

    <!-- 满意度分布统计 -->
    <el-row :gutter="16" style="margin-bottom: 20px;">
      <el-col :span="12">
        <el-card shadow="never" class="satisfaction-stat-card">
          <template #header><span>满意度分布</span></template>
          <div class="satisfaction-bars">
            <div v-for="(item, idx) in satisfactionDistribution" :key="idx" class="sat-bar-item">
              <span class="sat-label">{{ item.label }}</span>
              <el-progress :percentage="item.percent" :color="item.color" :stroke-width="14" :show-text="false" />
              <span class="sat-count">{{ item.count }}条</span>
            </div>
          </div>
        </el-card>
      </el-col>
      <el-col :span="12">
        <el-card shadow="never" class="satisfaction-stat-card">
          <template #header><span>问题状态分布</span></template>
          <div class="problem-summary">
            <div v-for="(item, idx) in problemStatusSummary" :key="idx" class="problem-sum-item">
              <el-tag :type="item.type" size="small" effect="dark">{{ item.label }}</el-tag>
              <span class="problem-sum-count">{{ item.count }}</span>
            </div>
            <div v-if="problemStatusSummary.length === 0" style="color:#999;text-align:center;padding:10px;">暂无问题记录</div>
          </div>
        </el-card>
      </el-col>
    </el-row>

    <!-- ========== 搜索栏 + 视图切换 ========== -->
    <div class="search-bar">
      <el-select v-model="searchForm.customer_id" filterable clearable placeholder="选择客户" style="width:200px" @change="handleSearch">
        <el-option v-for="c in customerOptions" :key="c.id" :label="c.company_name" :value="c.id" />
      </el-select>
      <el-select v-model="searchForm.status" placeholder="状态" clearable style="width: 120px">
        <el-option label="待回访" :value="0" /><el-option label="已回访" :value="1" /><el-option label="已解决" :value="2" />
      </el-select>
      <el-select v-model="searchForm.follow_type" placeholder="回访方式" clearable style="width:120px">
        <el-option label="电话" value="电话" /><el-option label="上门" value="上门" /><el-option label="微信" value="微信" /><el-option label="邮件" value="邮件" />
      </el-select>
      <el-radio-group v-model="viewMode" size="default" style="margin-left:auto">
        <el-radio-button value="list">列表视图</el-radio-button>
        <el-radio-button value="calendar">日历视图</el-radio-button>
      </el-radio-group>
      <el-button type="primary" @click="handleSearch">搜索</el-button>
      <el-button type="success" @click="showCreateDialog">新建回访</el-button>
      <el-button type="info" @click="showFieldConfigDialog"><el-icon><Setting /></el-icon> 字段配置</el-button>
    </div>

    <!-- ========== 日历视图 ========== -->
    <div v-if="viewMode === 'calendar'" class="calendar-view">
      <div class="calendar-header">
        <el-button :icon="ArrowLeft" circle size="small" @click="changeWeek(-1)" />
        <span class="calendar-title">{{ calendarWeekRange }}</span>
        <el-button :icon="ArrowRight" circle size="small" @click="changeWeek(1)" />
        <el-button link type="primary" size="small" @click="goToToday">回到今天</el-button>
      </div>
      <div class="week-grid">
        <div class="week-day-header" v-for="day in weekDays" :key="day.date">
          <div class="day-name">{{ day.dayName }}</div>
          <div class="day-num" :class="{ 'is-today': day.isToday, 'is-selected': selectedDate === day.date }" @click="selectDate(day.date)">
            {{ day.dayNum }}
            <span v-if="getDayFollowCount(day.date) > 0" class="day-dot" :class="'dot-' + getDayDotColor(day.date)"></span>
          </div>
        </div>
        <div v-for="day in weekDays" :key="'cell-' + day.date" class="week-cell" :class="{ 'cell-today': day.isToday, 'cell-selected': selectedDate === day.date }" @click="selectDate(day.date)">
          <div class="cell-date-badge">{{ day.month }}/{{ day.dayNum }}</div>
          <div class="cell-items">
            <div v-for="item in getDayItems(day.date)" :key="item.id" class="cell-item" :class="'item-status-' + item.status" @click.stop="showDetailDialog(item)">
              <div class="cell-item-time">{{ formatTimeShort(item.follow_time) }}</div>
              <div class="cell-item-customer">{{ getCustomerName(item.customer_id) }}</div>
              <el-tag size="extra-small" :type="getFollowTypeTagType(item.follow_type)">{{ item.follow_type }}</el-tag>
            </div>
          </div>
          <div v-if="getDayFollowCount(day.date) === 0" class="cell-empty">暂无安排</div>
        </div>
      </div>
    </div>

    <!-- ========== 列表视图 ========== -->
    <el-table v-else :data="followupList" v-loading="loading" border stripe :row-class-name="tableRowClassName" row-key="id">
      <!-- 动态渲染字段列 -->
      <template v-for="field in visibleFieldConfigs" :key="field.field_key">
        <!-- 客户 - 特殊渲染 -->
        <el-table-column
          v-if="field.field_key === 'customer_id'"
          :prop="field.field_key"
          :label="field.field_name"
          :width="field.field_width || 150"
          min-width="150"
        >
          <template #default="{row}">{{ getCustomerName(row.customer_id) }}</template>
        </el-table-column>
        <!-- 回访方式 - 特殊渲染 -->
        <el-table-column
          v-else-if="field.field_key === 'follow_type'"
          :prop="field.field_key"
          :label="field.field_name"
          :width="field.field_width || 90"
        >
          <template #default="{row}">
            <el-tag v-if="row.follow_type" :type="getFollowTypeTagType(row.follow_type)" size="small">{{ row.follow_type }}</el-tag>
            <span v-else>-</span>
          </template>
        </el-table-column>
        <!-- 耗时 - 特殊渲染 -->
        <el-table-column
          v-else-if="field.field_key === 'duration'"
          :prop="field.field_key"
          :label="field.field_name"
          :width="field.field_width || 90"
          align="center"
        >
          <template #default="{row}"><span>{{ row.duration || '-' }}</span></template>
        </el-table-column>
        <!-- 满意度 - 特殊渲染 -->
        <el-table-column
          v-else-if="field.field_key === 'satisfaction'"
          :prop="field.field_key"
          :label="field.field_name"
          :width="field.field_width || 130"
          align="center"
        >
          <template #default="{ row }">
            <span v-if="row.satisfaction" class="star-display" :class="'star-color-' + row.satisfaction">
              <span v-for="n in 5" :key="n" class="star-item">{{ n <= row.satisfaction ? '★' : '☆' }}</span>
            </span>
            <span v-else>-</span>
          </template>
        </el-table-column>
        <!-- 反馈摘要 - 特殊渲染 -->
        <el-table-column
          v-else-if="field.field_key === 'feedback_summary'"
          :prop="field.field_key"
          :label="field.field_name"
          :width="field.field_width || 100"
          align="center"
        >
          <template #default="{ row }">
            <el-tag v-if="row.feedback_summary" :type="getFeedbackTagType(row.feedback_summary)" size="small">{{ row.feedback_summary }}</el-tag>
            <span v-else>-</span>
          </template>
        </el-table-column>
        <!-- 续费意向 - 特殊渲染 -->
        <el-table-column
          v-else-if="field.field_key === 'renewal_intent'"
          :prop="field.field_key"
          :label="field.field_name"
          :width="field.field_width || 90"
        >
          <template #default="{ row }">
            <el-tag v-if="row.renewal_intent" :type="getRenewalIntentType(row.renewal_intent)" size="small">{{ row.renewal_intent }}</el-tag>
            <span v-else>-</span>
          </template>
        </el-table-column>
        <!-- 下次回访 - 特殊渲染 -->
        <el-table-column
          v-else-if="field.field_key === 'next_follow_time'"
          :prop="field.field_key"
          :label="field.field_name"
          :width="field.field_width || 110"
          align="center"
        >
          <template #default="{ row }">
            <span v-if="row.next_follow_time" :class="getNextFollowClass(row.next_follow_time)">{{ formatDateShort(row.next_follow_time) }}</span>
            <span v-else>-</span>
          </template>
        </el-table-column>
        <!-- 回访周期 - 特殊渲染 -->
        <el-table-column
          v-else-if="field.field_key === 'follow_cycle'"
          :prop="field.field_key"
          :label="field.field_name"
          :width="field.field_width || 90"
          align="center"
        >
          <template #default="{ row }"><span>{{ row.follow_cycle || '-' }}</span></template>
        </el-table-column>
        <!-- 状态 - 特殊渲染 -->
        <el-table-column
          v-else-if="field.field_key === 'status'"
          :prop="field.field_key"
          :label="field.field_name"
          :width="field.field_width || 80"
          align="center"
        >
          <template #default="{ row }"><el-tag :type="getStatusType(row.status)" size="small">{{ getStatusText(row.status) }}</el-tag></template>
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
      <el-table-column label="快捷操作" width="160" fixed="right">
        <template #default="{ row }">
          <el-button v-if="row.status === 0" type="success" size="small" plain @click="quickComplete(row)">一键完成</el-button>
          <el-button type="warning" size="small" plain @click="postponeFollow(row)">推迟</el-button>
        </template>
      </el-table-column>
      <el-table-column label="操作" width="240" fixed="right">
        <template #default="{ row }">
          <el-button type="primary" link size="small" @click="showDetailDialog(row)">详情</el-button>
          <el-button type="primary" link size="small" @click="handleEdit(row)">编辑</el-button>
          <el-button type="warning" link size="small" @click="showProblemPanel(row)">问题跟踪</el-button>
          <el-button type="success" link size="small" @click="convertToOpportunity(row)">转商机</el-button>
          <el-button type="danger" link size="small" @click="handleDelete(row)">删除</el-button>
        </template>
      </el-table-column>
    </el-table>

    <el-pagination v-model:current-page="pagination.page" v-model:page-size="pagination.size" :total="pagination.total" layout="total, sizes, prev, pager, next" @current-change="loadData" @size-change="loadData" style="margin-top: 20px; justify-content: flex-end" />

    <!-- ========== 新建/编辑弹窗 ========== -->
    <FollowUpFormDialog
      :visible="dialogVisible"
      :mode="isEdit ? 'edit' : 'create'"
      :edit-data="currentEditData"
      :customer-options="customerOptions"
      :contract-options="contractOptions"
      @update:visible="dialogVisible = $event"
      @success="onFormSuccess"
    />

    <!-- ========== 详情弹窗（含问题跟踪+报告生成） ========== -->
    <el-dialog v-model="detailVisible" title="回访详情" width="850px" destroy-on-close>
      <el-descriptions :column="2" border size="small">
        <el-descriptions-item label="客户">{{ getCustomerName(detailData.customer_id) }}</el-descriptions-item>
        <el-descriptions-item label="回访方式"><el-tag size="small" :type="getFollowTypeTagType(detailData.follow_type)">{{ detailData.follow_type }}</el-tag></el-descriptions-item>
        <el-descriptions-item label="回访时间">{{ detailData.follow_time }}</el-descriptions-item>
        <el-descriptions-item label="耗时">{{ detailData.duration ? detailData.duration + ' 分钟' : '-' }}</el-descriptions-item>
        <el-descriptions-item label="满意度">
          <span v-if="detailData.satisfaction" class="star-display star-color-detail">
            <span v-for="n in 5" :key="n">{{ n <= detailData.satisfaction ? '★' : '☆' }}</span>
            ({{ detailData.satisfaction }}/5)
          </span>
          <span v-else>-</span>
        </el-descriptions-item>
        <el-descriptions-item label="反馈摘要">
          <el-tag v-if="detailData.feedback_summary" :type="getFeedbackTagType(detailData.feedback_summary)" size="small">{{ detailData.feedback_summary }}</el-tag>
          <span v-else>-</span>
        </el-descriptions-item>
        <el-descriptions-item label="续费意向">
          <el-tag v-if="detailData.renewal_intent" :type="getRenewalIntentType(detailData.renewal_intent)" size="small">{{ detailData.renewal_intent }}</el-tag>
          <span v-else>-</span>
        </el-descriptions-item>
        <el-descriptions-item label="状态"><el-tag :type="getStatusType(detailData.status)" size="small">{{ getStatusText(detailData.status) }}</el-tag></el-descriptions-item>
        <el-descriptions-item label="下次回访">{{ detailData.next_follow_time || '-' }}</el-descriptions-item>
        <el-descriptions-item label="回访周期">{{ detailData.follow_cycle || '-' }}</el-descriptions-item>
        <el-descriptions-item label="回访内容" :span="2">{{ detailData.content }}</el-descriptions-item>
        <el-descriptions-item label="客户反馈" :span="2">{{ detailData.feedback || '-' }}</el-descriptions-item>
        <el-descriptions-item label="存在问题" :span="2"><span :style="detailData.problem ? 'color:#f56c6c':''">{{ detailData.problem || '无' }}</span></el-descriptions-item>
        <el-descriptions-item label="新需求" :span="2">{{ detailData.new_requirement || '无' }}</el-descriptions-item>
      </el-descriptions>

      <!-- 问题跟踪区域 -->
      <el-divider content-position="left"><el-icon><Document /></el-icon> 问题跟踪</el-divider>
      <div class="problem-section">
        <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:12px">
          <span style="font-size:13px;color:#606266">共 {{ currentProblems.length }} 个问题</span>
          <el-button type="primary" size="small" plain icon="Plus" @click="addProblem">新增问题</el-button>
        </div>
        <el-table :data="currentProblems" border size="small" empty-text="暂无问题记录">
          <el-table-column prop="description" label="问题描述" min-width="200" show-overflow-tooltip />
          <el-table-column label="严重程度" width="100" align="center">
            <template #default="{row}">
              <el-tag :type="getSeverityType(row.severity)" size="small">{{ row.severity || '中' }}</el-tag>
            </template>
          </el-table-column>
          <el-table-column label="状态" width="100" align="center">
            <template #default="{row}">
              <el-dropdown trigger="click" @command="(cmd) => changeProblemStatus(row, cmd)">
                <el-tag :type="getProblemStatusType(row.status)" size="small" style="cursor:pointer">{{ row.status || '待处理' }} <el-icon class="el-icon--right"><ArrowDown /></el-icon></el-tag>
                <template #dropdown>
                  <el-dropdown-menu>
                    <el-dropdown-item command="待处理">待处理</el-dropdown-item>
                    <el-dropdown-item command="处理中">处理中</el-dropdown-item>
                    <el-dropdown-item command="已解决">已解决</el-dropdown-item>
                  </el-dropdown-menu>
                </template>
              </el-dropdown>
            </template>
          </el-table-column>
          <el-table-column prop="assignee" label="责任人" width="100" align="center" />
          <el-table-column label="操作" width="80" align="center">
            <template #default="{row,$index}">
              <el-button type="danger" link size="small" @click="removeProblem($index)">删除</el-button>
            </template>
          </el-table-column>
        </el-table>

        <!-- 新增问题表单（内联） -->
        <div v-if="showAddProblemForm" class="add-problem-form">
          <el-form :model="newProblem" label-width="80px" size="small">
            <el-row :gutter="12">
              <el-col :span="10">
                <el-form-item label="描述"><el-input v-model="newProblem.description" placeholder="问题描述" /></el-form-item>
              </el-col>
              <el-col :span="6">
                <el-form-item label="严重程度">
                  <el-select v-model="newProblem.severity" style="width:100%"><el-option label="高" value="高" /><el-option label="中" value="中" /><el-option label="低" value="低" /></el-select>
                </el-form-item>
              </el-col>
              <el-col :span="6">
                <el-form-item label="责任人"><el-input v-model="newProblem.assignee" placeholder="责任人" /></el-form-item>
              </el-col>
              <el-col :span="2" style="display:flex;align-items:center;gap:4px">
                <el-button type="primary" size="small" @click="confirmAddProblem">确定</el-button>
                <el-button size="small" @click="showAddProblemForm = false">取消</el-button>
              </el-col>
            </el-row>
          </el-form>
        </div>
      </div>

      <template #footer>
        <el-button @click="detailVisible = false">关闭</el-button>
        <el-button type="warning" @click="generateReport">生成报告</el-button>
        <!-- R12: 续费意向→一键转续费 -->
        <el-button
          v-if="detailData.renewal_intent && detailData.renewal_intent !== '无意向'"
          type="success"
          @click="convertToRenewal"
        >
          🔄 转续费（{{ detailData.renewal_intent }}意向）
        </el-button>
      </template>
    </el-dialog>

    <!-- ========== 一键完成弹窗 ========== -->
    <el-dialog v-model="quickCompleteVisible" title="快速完成回访" width="500px" destroy-on-close>
      <el-form :model="quickForm" label-width="100px">
        <el-alert title="请填写本次回访的满意度评价" type="info" :closable="false" show-icon style="margin-bottom:16px" />
        <el-form-item label="满意度">
          <el-rate v-model="quickForm.satisfaction" :max="5" show-text :texts="['很差','较差','一般','满意','非常满意']" />
        </el-form-item>
        <el-form-item label="反馈摘要">
          <el-select v-model="quickForm.feedback_summary" style="width:100%">
            <el-option label="非常满意" value="非常满意" /><el-option label="满意" value="满意" /><el-option label="一般" value="一般" /><el-option label="不满意" value="不满意" /><el-option label="需改进" value="需改进" />
          </el-select>
        </el-form-item>
        <el-form-item label="备注说明">
          <el-input v-model="quickForm.feedback" type="textarea" :rows="2" placeholder="可选填补充信息" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="quickCompleteVisible = false">取消</el-button>
        <el-button type="success" @click="confirmQuickComplete" :loading="submitLoading">确认完成</el-button>
      </template>
    </el-dialog>

    <!-- ========== 推迟回访弹窗 ========== -->
    <el-dialog v-model="postponeVisible" title="推迟回访" width="450px" destroy-on-close>
      <el-form :model="postponeForm" label-width="100px">
        <el-form-item label="当前计划">
          <span>{{ postponeRow?.next_follow_time || '未设置' }}</span>
        </el-form-item>
        <el-form-item label="新回访日期" required>
          <el-date-picker v-model="postponeForm.new_date" type="date" value-format="YYYY-MM-DD" placeholder="选择新日期" style="width:100%" />
        </el-form-item>
        <el-form-item label="推迟原因">
          <el-select v-model="postponeForm.reason" style="width:100%">
            <el-option label="客户不在" value="客户不在" /><el-option label="客户忙" value="客户忙" /><el-option label="临时有事" value="临时有事" /><el-option label="需要准备材料" value="需要准备材料" /><el-option label="其他原因" value="其他原因" />
          </el-select>
        </el-form-item>
        <el-form-item label="备注">
          <el-input v-model="postponeForm.remark" type="textarea" :rows="2" placeholder="补充说明" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="postponeVisible = false">取消</el-button>
        <el-button type="warning" @click="confirmPostpone" :loading="submitLoading">确认推迟</el-button>
      </template>
    </el-dialog>

    <!-- 字段配置对话框 -->
    <el-dialog v-model="fieldConfigVisible" title="回访列表字段显示配置" width="800px" destroy-on-close>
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

    <!-- ========== 回访报告预览弹窗 ========== -->
    <el-dialog v-model="reportVisible" title="回访报告预览" width="800px" destroy-on-close>
      <div id="reportContent" class="report-content">
        <h2 class="report-title">客户回访分析报告</h2>
        <p class="report-subtitle">生成时间：{{ new Date().toLocaleString('zh-CN') }}</p>

        <el-divider />

        <h3>一、客户基本信息</h3>
        <table class="report-table">
          <tr><td class="report-td-label">客户名称</td><td>{{ getCustomerName(reportData.customer_id) }}</td><td class="report-td-label">回访方式</td><td>{{ reportData.follow_type }}</td></tr>
          <tr><td class="report-td-label">回访时间</td><td>{{ reportData.follow_time }}</td><td class="report-td-label">满意度</td><td>{{ reportData.satisfaction ? '★'.repeat(reportData.satisfaction) + '(' + (reportData.satisfaction || '') + '/5)' : '未评分' }}</td></tr>
          <tr><td class="report-td-label">反馈摘要</td><td>{{ reportData.feedback_summary || '-' }}</td><td class="report-td-label">续费意向</td><td>{{ reportData.renewal_intent || '-' }}</td></tr>
          <tr><td class="report-td-label">回访周期</td><td colspan="3">{{ reportData.follow_cycle || '-' }}</td></tr>
        </table>

        <h3>二、回访内容摘要</h3>
        <p class="report-text">{{ reportData.content || '无' }}</p>

        <h3>三、客户反馈</h3>
        <p class="report-text">{{ reportData.feedback || '无' }}</p>

        <h3>四、问题清单</h3>
        <div v-if="currentProblems.length > 0">
          <table class="report-table report-table-full">
            <thead><tr><th>问题描述</th><th>严重程度</th><th>状态</th><th>责任人</th></tr></thead>
            <tbody>
              <tr v-for="(p, idx) in currentProblems" :key="idx">
                <td>{{ p.description }}</td><td>{{ p.severity || '中' }}</td><td>{{ p.status || '待处理' }}</td><td>{{ p.assignee || '-' }}</td>
              </tr>
            </tbody>
          </table>
        </div>
        <p v-else class="report-text">本次回访未发现问题。</p>

        <h3>五、新需求</h3>
        <p class="report-text">{{ reportData.new_requirement || '无新需求' }}</p>

        <h3>六、建议措施</h3>
        <ul class="report-suggestions">
          <li v-if="reportData.satisfaction && reportData.satisfaction <= 2">建议尽快安排专项跟进，提升客户满意度</li>
          <li v-if="reportData.renewal_intent === '强烈'">客户续费意愿强，可提前准备续约方案</li>
          <li v-if="reportData.renewal_intent === '较弱' || reportData.renewal_intent === '无意向'">需深入沟通了解客户顾虑，制定挽回策略</li>
          <li v-if="currentProblems.some(p => p.severity === '高')">存在高风险问题，需优先处理并上报</li>
          <li v-if="!currentProblems.some(p => p.status === '已解决') && currentProblems.length > 0">请持续跟踪问题解决进度</li>
          <li>按{{ reportData.follow_cycle || '常规' }}周期安排下一次回访</li>
        </ul>

        <el-divider />
        <p style="text-align:right;color:#999;font-size:12px">—— CRM回访管理系统自动生成 ——</p>
      </div>
      <template #footer>
        <el-button @click="printReport"><el-icon><Printer /></el-icon> 打印</el-button>
        <el-button type="primary" @click="exportReport"><el-icon><Download /></el-icon> 导出报告</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive, computed, onMounted, watch } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { Calendar, CircleCheck, TrendCharts, Warning, ArrowLeft, ArrowRight, Document, ArrowDown, Printer, Download, Setting, RefreshLeft, ArrowUp } from '@element-plus/icons-vue'
import request from '@/api/request'
import { getCustomerList } from '@/api/customer'
import { getFieldConfigList, updateFieldConfig, batchUpdateFieldOrder, resetFieldConfig } from '@/api/fieldConfig'
import { getContractList } from '@/api/contract'
import { deleteFollowUp, updateFollowUp } from '@/api/followup'
import { FOLLOW_UP_STATUS_MAP, FOLLOW_UP_TYPE_OPTIONS } from '@/constants'
import FollowUpFormDialog from '@/components/followup/FollowUpFormDialog.vue'

const loading = ref(false), dialogVisible = ref(false), isEdit = ref(false)
const currentEditData = ref<any>(null)
const followupList = ref([]), customerOptions = ref([]), contractOptions = ref([])
const searchForm = reactive({ customer_id: null, status: '', follow_type: '' })
const pagination = reactive({ page: 1, size: 20, total: 0 })
const viewMode = ref('list')
const detailVisible = ref(false), detailData = ref({})
const quickCompleteVisible = ref(false), quickCompleteRow = ref(null), quickForm = reactive({ satisfaction: 3, feedback_summary: '一般', feedback: '' })
const postponeVisible = ref(false), postponeRow = ref(null), postponeForm = reactive({ new_date: '', reason: '', remark: '' })
const reportVisible = ref(false), reportData = ref({})
const currentProblems = ref([])
const showAddProblemForm = ref(false), newProblem = reactive({ description: '', severity: '中', assignee: '', status: '待处理' })
const selectedDate = ref('')
const calendarWeekStart = ref(getMonday(new Date()))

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
const MODULE_TYPE = 'follow_up'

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
      link.download = 'follow_up_field_config_' + new Date().toISOString().slice(0, 10) + '.json'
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

// ==================== 统计数据计算 ====================
const stats = computed(() => {
  const total = followupList.value.length
  const completed = followupList.value.filter(item => item.status >= 1).length
  const rate = total > 0 ? Math.round((completed / total) * 100) : 0
  const now = new Date()
  const weekEnd = new Date(now)
  weekEnd.setDate(now.getDate() + (7 - now.getDay()))
  const thisWeekPending = followupList.value.filter(item => {
    if (item.status !== 0 || !item.follow_time) return false
    const d = new Date(item.follow_time)
    return d >= now && d <= weekEnd
  }).length
  return { total, completed, completionRate: rate, thisWeekPending }
})

// 满意度分布
const satisfactionDistribution = computed(() => {
  const dist = [
    { label: '⭐⭐⭐⭐⭐ 非常满意(5)', key: 5, count: 0, percent: 0, color: '#f56c6c' },
    { label: '⭐⭐⭐⭐ 满意(4)', key: 4, count: 0, percent: 0, color: '#e6a23c' },
    { label: '⭐⭐⭐ 一般(3)', key: 3, count: 0, percent: 0, color: '#409eff' },
    { label: '⭐⭐ 较差(2)', key: 2, count: 0, percent: 0, color: '#909399' },
    { label: '⭐ 很差(1)', key: 1, count: 0, percent: 0, color: '#c0c4cc' }
  ]
  const rated = followupList.value.filter(f => f.satisfaction)
  dist.forEach(d => { d.count = rated.filter(f => f.satisfaction === d.key).length })
  const maxCount = Math.max(...dist.map(d => d.count), 1)
  dist.forEach(d => { d.percent = Math.round((d.count / maxCount) * 100) })
  return dist
})

// 问题状态汇总
const problemStatusSummary = computed(() => {
  const allProblems = []
  followupList.value.forEach(f => {
    if (f._problems && Array.isArray(f._problems)) allProblems.push(...f._problems)
  })
  if (allProblems.length === 0) return []
  const summary = [
    { label: '全部', count: allProblems.length, type: 'info' },
    { label: '待处理', count: allProblems.filter(p => p.status === '待处理').length, type: 'danger' },
    { label: '处理中', count: allProblems.filter(p => p.status === '处理中').length, type: 'warning' },
    { label: '已解决', count: allProblems.filter(p => p.status === '已解决').length, type: 'success' }
  ]
  return summary
})

// ==================== 日历相关 ====================
function getMonday(date) {
  const d = new Date(date)
  const day = d.getDay()
  const diff = d.getDate() - day + (day === 0 ? -6 : 1)
  d.setDate(diff)
  d.setHours(0, 0, 0, 0)
  return d
}

const weekDays = computed(() => {
  const days = []
  const start = new Date(calendarWeekStart.value)
  const todayStr = formatDateISO(new Date())
  for (let i = 0; i < 7; i++) {
    const d = new Date(start)
    d.setDate(start.getDate() + i)
    const dateStr = formatDateISO(d)
    days.push({
      date: dateStr,
      dayName: ['周日', '周一', '周二', '周三', '周四', '周五', '周六'][d.getDay()],
      dayNum: d.getDate(),
      month: d.getMonth() + 1,
      isToday: dateStr === todayStr
    })
  }
  return days
})

const calendarWeekRange = computed(() => {
  const s = calendarWeekStart.value
  const e = new Date(s)
  e.setDate(s.getDate() + 6)
  return s.getFullYear() + '年' + (s.getMonth()+1) + '月' + s.getDate() + '日 - ' + e.getFullYear() + '年' + (e.getMonth()+1) + '月' + e.getDate() + '日'
})

function changeWeek(offset) {
  const d = new Date(calendarWeekStart.value)
  d.setDate(d.getDate() + offset * 7)
  calendarWeekStart.value = d
}
function goToToday() { calendarWeekStart.value = getMonday(new Date()) }
function selectDate(date) { selectedDate.value = date }

function getDayFollowCount(dateStr) {
  return followupList.value.filter(f => f.follow_time && f.follow_time.startsWith(dateStr)).length
}

function getDayDotColor(dateStr) {
  const items = followupList.value.filter(f => f.follow_time && f.follow_time.startsWith(dateStr))
  if (items.some(f => f.status === 0)) return 'pending'
  if (items.some(f => f.status === 1)) return 'done'
  return 'mixed'
}

function getDayItems(dateStr) {
  return followupList.value.filter(f => f.follow_time && f.follow_time.startsWith(dateStr)).slice(0, 4)
}

function formatTimeShort(timeStr) {
  if (!timeStr) return ''
  return timeStr.substring(11, 16)
}

// ==================== 工具函数 ====================
const getStatusType = (status) => FOLLOW_UP_STATUS_MAP[status]?.type || ''
const getStatusText = (status) => FOLLOW_UP_STATUS_MAP[status]?.label || '未知'

const getCustomerName = (id) => {
  const c = customerOptions.value.find(x => x.id === id)
  return c ? c.company_name : (id || '-')
}
const getContractNo = (id) => {
  const c = contractOptions.value.find(x => x.id === id)
  return c ? c.contract_no : (id || '-')
}
const getRenewalIntentType = (intent) => ({ '强烈': 'success', '一般': '', '较弱': 'warning', '无意向': 'danger' }[intent] || 'info')
const getFollowTypeTagType = (type) => ({ '电话': '', '上门': 'success', '微信': 'warning', '邮件': 'info' }[type] || '')
const getFeedbackTagType = (fb) => ({ '非常满意': 'success', '满意': '', '一般': 'warning', '不满意': 'danger', '需改进': 'info' }[fb] || '')
const getSeverityType = (sev) => ({ '高': 'danger', '中': 'warning', '低': 'info' }[sev] || 'info')
const getProblemStatusType = (st) => ({ '待处理': 'danger', '处理中': 'warning', '已解决': 'success' }[st] || 'info')

function tableRowClassName({ row }) {
  if (row.problem) return 'row-has-problem'
  return ''
}

function getNextFollowClass(dateStr) {
  if (!dateStr) return ''
  const today = new Date()
  today.setHours(0, 0, 0, 0)
  const target = new Date(dateStr)
  target.setHours(0, 0, 0, 0)
  const diffDays = Math.ceil((target - today) / (1000 * 60 * 60 * 24))
  if (diffDays < 0) return 'next-follow-overdue'
  if (diffDays <= 2) return 'next-follow-soon'
  return ''
}

function formatDateShort(dateStr) {
  if (!dateStr) return ''
  return dateStr.substring(5)
}

function formatDateISO(date) {
  const y = date.getFullYear()
  const m = String(date.getMonth() + 1).padStart(2, '0')
  const d = String(date.getDate()).padStart(2, '0')
  return y + '-' + m + '-' + d
}

// ==================== 数据加载 ====================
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
    if (searchForm.customer_id) params.customer_id = searchForm.customer_id
    if (searchForm.status !== '' && searchForm.status !== null) params.status = searchForm.status
    if (searchForm.follow_type) params.follow_type = searchForm.follow_type
    const res = await getFollowUpList(params)
    const items = res.data.items || []
    // 为每条数据初始化问题列表（本地模拟）
    items.forEach(item => {
      if (!item._problems) item._problems = []
    })
    followupList.value = items
    pagination.total = res.data.total
  } catch (e) { ElMessage.error('加载失败') }
  finally { loading.value = false }
}

const handleSearch = () => { pagination.page = 1; loadData() }

// ==================== 新建/编辑 ====================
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

const handleDelete = async (row) => {
  try {
    await ElMessageBox.confirm('确定删除该回访记录吗?', '提示', { type: 'warning' })
    await deleteFollowUp(row.id)
    ElMessage.success('删除成功')
    loadData()
  } catch (e) { if (e !== 'cancel') ElMessage.error('删除失败') }
}

// ==================== 详情弹窗 ====================
const showDetailDialog = (row) => {
  detailData.value = { ...row }
  currentProblems.value = row._problems ? [...row._problems] : []
  detailVisible.value = true
}

// ==================== 问题跟踪 ====================
const showProblemPanel = (row) => {
  detailData.value = { ...row }
  currentProblems.value = row._problems ? [...row._problems] : []
  detailVisible.value = true
}

function addProblem() {
  Object.assign(newProblem, { description: '', severity: '中', assignee: '', status: '待处理' })
  showAddProblemForm.value = true
}

function confirmAddProblem() {
  if (!newProblem.description.trim()) {
    ElMessage.warning('请输入问题描述')
    return
  }
  currentProblems.value.push({ ...newProblem, id: Date.now() })
  // 同步到原数据
  const idx = followupList.value.findIndex(f => f.id === detailData.value.id)
  if (idx >= 0) followupList.value[idx]._problems = [...currentProblems.value]
  showAddProblemForm.value = false
  ElMessage.success('问题已添加')
}

function removeProblem(index) {
  currentProblems.value.splice(index, 1)
  const fi = followupList.value.findIndex(f => f.id === detailData.value.id)
  if (fi >= 0) followupList.value[fi]._problems = [...currentProblems.value]
}

function changeProblemStatus(row, cmd) {
  row.status = cmd
  const fi = followupList.value.findIndex(f => f.id === detailData.value.id)
  if (fi >= 0) followupList.value[fi]._problems = [...currentProblems.value]
  ElMessage.success('问题状态已更新为「' + (cmd || '') + '」')
}

// ==================== 一键完成 ====================
function quickComplete(row) {
  quickCompleteRow.value = row
  Object.assign(quickForm, { satisfaction: 3, feedback_summary: '一般', feedback: '' })
  quickCompleteVisible.value = true
}

async function confirmQuickComplete() {
  submitLoading.value = true
  try {
    await updateFollowUp(quickCompleteRow.value.id, {
      status: 1,
      satisfaction: quickForm.satisfaction,
      feedback_summary: quickForm.feedback_summary,
      feedback: quickForm.feedback
    })
    ElMessage.success('回访已完成')
    quickCompleteVisible.value = false
    loadData()
  } catch (e) { ElMessage.error('操作失败') }
  finally { submitLoading.value = false }
}

// ==================== 推迟回访 ====================
function postponeFollow(row) {
  postponeRow.value = row
  Object.assign(postponeForm, { new_date: '', reason: '', remark: '' })
  postponeVisible.value = true
}

async function confirmPostpone() {
  if (!postponeForm.new_date) {
    ElMessage.warning('请选择新的回访日期')
    return
  }
  submitLoading.value = true
  try {
    await updateFollowUp(postponeRow.value.id, {
      next_follow_time: postponeForm.new_date,
      _postpone_reason: postponeForm.reason,
      _postpone_remark: postponeForm.remark
    })
    ElMessage.success('回访已推迟')
    postponeVisible.value = false
    loadData()
  } catch (e) { ElMessage.error('操作失败') }
  finally { submitLoading.value = false }
}

// ==================== 转商机 ====================
async function convertToOpportunity(row) {
  try {
    await ElMessageBox.confirm('确定将此回访转为商机吗？\n客户：' + getCustomerName(row.customer_id), '转商机确认', { type: 'info' })
    ElMessage.info('商机转换功能开发中...')
  } catch (e) { /* cancel */ }
}

// ==================== 报告生成 ====================
function generateReport() {
  reportData.value = { ...detailData.value }
  reportVisible.value = true
}

// R12: 一键转续费
async function convertToRenewal() {
  if (!detailData.value.customer_id) {
    ElMessage.warning('缺少客户信息，无法转续费')
    return
  }
  
  try {
    const res = await request.post('/renewal/', {
      customer_id: detailData.value.customer_id,
      contract_id: detailData.value.contract_id,
      renewal_type: '合同续费',
      renewal_amount: 0,
      status: '待审核',
      remark: '来自回访记录(' + (detailData.value.follow_time || '') + ')的续费意向：' + (detailData.value.renewal_intent || '')
    })
    
    if (res.code === 200 || res.code === 0) {
      ElMessage.success('已成功创建续费记录')
      detailVisible.value = false
      router.push('/renewal')
    } else {
      ElMessage.error(res.message || '创建续费记录失败')
    }
  } catch (error) {
    /* 转续费失败 */
    ElMessage.error('转续费失败：' + (error.message || '网络错误'))
  }
}

function printReport() {
  const content = document.getElementById('reportContent').innerHTML
  const printWindow = window.open('', '_blank')
  printWindow.document.write(`
    <html><head><title>回访报告</title>
    <style>
      body{font-family:'Microsoft YaHei','PingFang SC',sans-serif;padding:40px;color:#333;}
      h2{text-align:center;margin-bottom:5px;} .report-subtitle{text-align:center;color:#999;margin-bottom:30px;}
      h3{border-left:4px solid #409eff;padding-left:10px;margin-top:25px;}
      .report-table{width:100%;border-collapse:collapse;margin:10px 0;}
      .report-table td,.report-table th{border:1px solid #ebeef5;padding:8px 12px;font-size:13px;}
      .report-td-label{background:#f5f7fa;width:120px;font-weight:bold;}
      .report-text{line-height:1.8;padding:8px 0;font-size:14px;}
      .report-suggestions{padding-left:20px;line-height:2;}
      .report-suggestions li{font-size:14px;}
      hr{border:none;border-top:1px solid #ebeef5;margin:20px 0;}
    </style></head><body>${content}</body></html>
  `)
  printWindow.document.close()
  printWindow.print()
}

function exportReport() {
  const data = reportData.value
  let text = '客户回访分析报告\n'
  text += '生成时间：' + new Date().toLocaleString('zh-CN') + '\n'
  text += '='.repeat(50) + '\n\n'
  text += '一、客户基本信息\n'
  text += '  客户名称：' + getCustomerName(data.customer_id) + '\n'
  text += '  回访方式：' + (data.follow_type || '') + '\n'
  text += '  回访时间：' + (data.follow_time || '') + '\n'
  text += '  满意度：' + (data.satisfaction ? '★'.repeat(data.satisfaction) + '(' + data.satisfaction + '/5)' : '未评分') + '\n'
  text += '  反馈摘要：' + (data.feedback_summary || '-') + '\n'
  text += '  续费意向：' + (data.renewal_intent || '-') + '\n\n'
  text += '二、回访内容\n  ' + (data.content || '无') + '\n\n'
  text += '三、客户反馈\n  ' + (data.feedback || '无') + '\n\n'
  if (currentProblems.value.length > 0) {
    text += '四、问题清单\n'
    currentProblems.value.forEach((p, i) => {
      text += '  ' + (i + 1) + '. [' + (p.severity || '') + '/' + (p.status || '') + '] ' + (p.description || '') + ' - 责任人:' + (p.assignee || '-') + '\n'
    })
    text += '\n'
  }
  text += '五、新需求\n  ' + (data.new_requirement || '无新需求') + '\n'
  text += '\n' + '='.repeat(50) + '\nCRM回访管理系统自动生成\n'

  const blob = new Blob([text], { type: 'text/plain;charset=utf-8' })
  const url = URL.createObjectURL(blob)
  const a = document.createElement('a')
  a.href = url
  a.download = '回访报告_' + getCustomerName(data.customer_id) + '_' + formatDateISO(new Date()) + '.txt'
  a.click()
  URL.revokeObjectURL(url)
  ElMessage.success('报告已导出')
}

onMounted(() => { loadOptions(); loadData(); fetchFieldConfigList() })
</script>

<style scoped>
.followup-list { padding: 12px; }
.stat-panel { margin-bottom: 12px; }
.stat-card { cursor: default; }
.stat-card :deep(.el-card__body) { padding: 12px; }
.stat-content { display: flex; align-items: center; gap: 10px; }
.stat-icon { width: 44px; height: 44px; border-radius: 10px; display: flex; align-items: center; justify-content: center; color: #fff; font-size: 20px; flex-shrink: 0; }
.stat-info { flex: 1; }
.stat-value { font-size: 22px; font-weight: 700; color: #303133; line-height: 1.2; }
.stat-label { font-size: 12px; color: #909399; margin-top: 2px; }

.satisfaction-stat-card { margin-top: 0; }
.satisfaction-stat-card :deep(.el-card__header) { padding: 8px 12px; font-size: 13px; font-weight: 600; }
.satisfaction-bars { display: flex; flex-direction: column; gap: 8px; }
.sat-bar-item { display: flex; align-items: center; gap: 8px; }
.sat-label { width: 140px; font-size: 12px; flex-shrink: 0; }
.sat-bar-item .el-progress { flex: 1; }
.sat-count { width: 50px; text-align: right; font-size: 12px; color: #606266; }

.problem-summary { display: flex; gap: 12px; flex-wrap: wrap; padding: 2px 0; }
.problem-sum-item { display: flex; align-items: center; gap: 4px; }
.problem-sum-count { font-size: 14px; font-weight: 600; color: #303133; }

.search-bar { margin-bottom: 16px; display: flex; gap: 8px; align-items: center; flex-wrap: wrap; }

/* ===== 日历视图样式 ===== */
.calendar-view { background: #fff; border-radius: 8px; padding: 16px; box-shadow: 0 1px 4px rgba(0,0,0,.08); }
.calendar-header { display: flex; align-items: center; justify-content: center; gap: 16px; margin-bottom: 16px; }
.calendar-title { font-size: 16px; font-weight: 600; color: #303133; }
.week-grid { display: grid; grid-template-columns: repeat(7, 1fr); gap: 1px; background: #ebeef5; border: 1px solid #ebeef5; border-radius: 4px; overflow: hidden; }
.week-day-header { background: #f5f7fa; padding: 10px 4px; text-align: center; }
.day-name { font-size: 12px; color: #909399; margin-bottom: 4px; }
.day-num { position: relative; display: inline-block; width: 32px; height: 32px; line-height: 32px; border-radius: 50%; font-size: 14px; font-weight: 600; cursor: pointer; transition: all .2s; }
.day-num:hover { background: #ecf5ff; }
.day-num.is-today { background: #409eff; color: #fff; }
.day-num.is-selected { box-shadow: 0 0 0 2px #409eff; }
.day-dot { position: absolute; bottom: -2px; left: 50%; transform: translateX(-50%); width: 6px; height: 6px; border-radius: 50%; }
.dot-pending { background: #f56c6c; }
.dot-done { background: #67c23a; }
.dot-mixed { background: #e6a23c; }

.week-cell { background: #fff; min-height: 120px; padding: 6px; cursor: pointer; transition: background .15s; }
.week-cell:hover { background: #fafafa; }
.week-cell.cell-today { background: #ecf5ff; }
.week-cell.cell-selected { background: #e8f4fd; outline: 2px solid #409eff; outline-offset: -1px; z-index: 1; }
.cell-date-badge { font-size: 11px; color: #c0c4cc; margin-bottom: 4px; }
.cell-items { display: flex; flex-direction: column; gap: 3px; }
.cell-item { padding: 4px 6px; border-radius: 4px; font-size: 12px; background: #f5f7fa; border-left: 3px solid #dcdfe6; }
.cell-item.item-status-0 { border-left-color: #f56c6c; }
.cell-item.item-status-1 { border-left-color: #67c23a; }
.cell-item.item-status-2 { border-left-color: #409eff; }
.cell-item-time { color: #909399; font-size: 11px; }
.cell-item-customer { color: #303133; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
.cell-empty { text-align: center; color: #c0c4cc; font-size: 12px; padding-top: 30px; }

/* ===== 表格行样式 ===== */
:deep(.row-has-problem) { background-color: #fef0f0 !important; }
:deep(.el-table__body tr:hover.row-has-problem > td) { background-color: #fde2e2 !important; }

/* ===== 满意度星级展示 ===== */
.star-display { letter-spacing: 1px; font-size: 16px; }
.star-item { margin-right: 1px; }
.star-color-1, .star-color-2 { color: #f56c6c; }
.star-color-3 { color: #e6a23c; }
.star-color-4 { color: #67c23a; }
.star-color-5 { color: #409eff; }
.star-color-detail { font-size: 18px; }

/* ===== 下次回访提醒颜色 ===== */
.next-follow-overdue { color: #f56c6c; font-weight: 700; }
.next-follow-soon { color: #e6a23c; font-weight: 600; }

/* ===== 问题跟踪区域 ===== */
.problem-section { margin-top: 4px; }
.add-problem-form { background: #fafbfc; border: 1px dashed #dcdfe6; border-radius: 6px; padding: 14px; margin-top: 10px; }

/* ===== 报告样式 ===== */
.report-content { max-height: 60vh; overflow-y: auto; padding: 0 10px; }
.report-title { text-align: center; color: #303133; margin-bottom: 4px; }
.report-subtitle { text-align: center; color: #999; font-size: 13px; margin-bottom: 20px; }
.report-content h3 { border-left: 4px solid #409eff; padding-left: 10px; margin-top: 22px; font-size: 15px; color: #303133; }
.report-table { width: 100%; border-collapse: collapse; margin: 8px 0; }
.report-table td, .report-table th { border: 1px solid #ebeef5; padding: 8px 12px; font-size: 13px; }
.report-td-label { background: #f5f7fa; width: 110px; font-weight: 600; }
.report-table-full th { background: #fafafa; }
.report-text { line-height: 1.8; padding: 6px 0; font-size: 14px; color: #606266; }
.report-suggestions { padding-left: 20px; line-height: 2.2; }
.report-suggestions li { font-size: 14px; color: #606266; }
</style>
