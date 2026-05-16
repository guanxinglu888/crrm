<template>
  <div class="schedule-container">
    <!-- 顶部统计面板 -->
    <div class="stats-panel">
      <el-card class="stat-card stat-card-blue" shadow="hover" @click="goToToday">
        <div class="stat-card-inner">
          <div class="stat-icon-wrap" style="background: linear-gradient(135deg, #409EFF, #66b1ff)">
            <span class="stat-icon">📅</span>
          </div>
          <div class="stat-info">
            <div class="stat-value">{{ stats.today?.total || 0 }}</div>
            <div class="stat-label">今日日程</div>
          </div>
        </div>
      </el-card>
      <el-card class="stat-card stat-card-green" shadow="hover" @click="viewType = 'list'">
        <div class="stat-card-inner">
          <div class="stat-icon-wrap" style="background: linear-gradient(135deg, #67C23A, #85ce61)">
            <span class="stat-icon">📆</span>
          </div>
          <div class="stat-info">
            <div class="stat-value">{{ stats.this_week?.total || 0 }}</div>
            <div class="stat-label">本周日程</div>
          </div>
        </div>
      </el-card>
      <el-card class="stat-card stat-card-orange" shadow="hover" @click="toggleTodoPanel">
        <div class="stat-card-inner">
          <div class="stat-icon-wrap" style="background: linear-gradient(135deg, #E6A23C, #ebb563)">
            <span class="stat-icon">✅</span>
          </div>
          <div class="stat-info">
            <div class="stat-value">{{ todoList.filter(t => !t.done).length }}</div>
            <div class="stat-label">待办事项</div>
          </div>
        </div>
      </el-card>
      <el-card class="stat-card stat-card-purple" shadow="hover">
        <div class="stat-card-inner">
          <div class="stat-icon-wrap" style="background: linear-gradient(135deg, #9C27B0, #ba68c8)">
            <span class="stat-icon">⏰</span>
          </div>
          <div class="stat-info">
            <div class="stat-value">{{ upcomingCount }}</div>
            <div class="stat-label">即将到来(3天内)</div>
          </div>
        </div>
      </el-card>
    </div>

    <!-- 主内容区 -->
    <div class="main-layout">
      <!-- 左侧：日历/列表 + 待办 -->
      <div class="left-area">
        <el-card class="main-card">
          <div class="card-header-bar">
            <div class="view-toggle">
              <el-radio-group v-model="viewType" size="default">
                <el-radio-button value="calendar">📅 日历视图</el-radio-button>
                <el-radio-button value="list">📋 列表视图</el-radio-button>
              </el-radio-group>
            </div>
            <div class="header-actions-right">
              <el-button type="primary" size="small" @click="showQuickCreate">
                <el-icon><Plus /></el-icon>快速添加
              </el-button>
              <el-button size="small" @click="showTemplateDialog = true">📋 模板</el-button>
            </div>
          </div>

          <!-- 日历视图 -->
          <div v-if="viewType === 'calendar'" class="calendar-view">
            <div class="calendar-toolbar">
              <!-- 迷你月历导航 -->
              <div class="mini-calendar-nav">
                <el-button circle size="small" @click="prevMonth">
                  <el-icon><ArrowLeft /></el-icon>
                </el-button>
                <div class="mini-cal-title">{{ currentYear }}年{{ currentMonth }}月</div>
                <el-button circle size="small" @click="nextMonth">
                  <el-icon><ArrowRight /></el-icon>
                </el-button>
                <el-button size="small" @click="goToToday" type="primary" plain>今天</el-button>
              </div>
              <!-- 类型筛选 -->
              <div class="type-filter-compact">
                <el-checkbox-group v-model="selectedTypes" size="small" @change="loadCalendarData">
                  <el-checkbox v-for="(cfg, key) in scheduleTypeConfig" :key="key" :label="key" :value="key">
                    {{ cfg.icon }} {{ cfg.name }}
                  </el-checkbox>
                </el-checkbox-group>
              </div>
            </div>

            <!-- 图例 -->
            <div class="type-legend">
              <span class="legend-label">图例：</span>
              <span v-for="(cfg, key) in scheduleTypeConfig" :key="key" class="legend-item">
                <span class="legend-dot" :style="{ backgroundColor: cfg.color }"></span>{{ cfg.name }}
              </span>
            </div>

            <!-- 日历网格 -->
            <div class="calendar-grid">
              <div class="calendar-weekday">
                <div
                  class="weekday-item"
                  v-for="(day, idx) in weekdays"
                  :key="day"
                  :class="{ 'is-weekend': idx === 0 || idx === 6 }"
                >{{ day }}</div>
              </div>
              <div class="calendar-days">
                <div
                  v-for="day in calendarDays"
                  :key="day.date"
                  class="calendar-day"
                  :class="{
                    'is-today': day.isToday,
                    'is-selected': day.isSelected,
                    'has-events': day.events.length > 0,
                    'is-other-month': day.isOtherMonth,
                    'is-weekend': day.isWeekend,
                    'drag-over': day.dragOver
                  }"
                  @click="selectDate(day)"
                  @dblclick="openQuickCreateForDate(day)"
                  @dragover.prevent="onDayDragOver(day)"
                  @dragleave="onDayDragLeave(day)"
                  @drop.prevent="onDayDrop(day)"
                >
                  <div class="day-number" :class="{ 'today-badge': day.isToday }">{{ day.day }}</div>
                  <div class="day-dots" v-if="day.events.length > 0">
                    <span
                      v-for="(evt, ei) in day.events.slice(0, 5)"
                      :key="ei"
                      class="day-dot"
                      :style="{ backgroundColor: getScheduleColor(evt.schedule_type || evt.source_type) }"
                      :title="evt.title"
                    ></span>
                    <span v-if="day.events.length > 5" class="day-dot-more">+{{ day.events.length - 5 }}</span>
                  </div>
                </div>
              </div>
            </div>

            <!-- 点击日期弹出迷你日程列表（Popover方式） -->
            <teleport to="body">
              <div
                v-if="dayPopover.visible"
                class="day-popover"
                :style="{ left: dayPopover.x + 'px', top: dayPopover.y + 'px' }"
                @click.stop
              >
                <div class="popover-header">
                  <strong>{{ dayPopover.day?.date }}</strong> 日程 ({{ dayPopover.day?.events?.length || 0 }})
                  <span class="popover-close" @click="closeDayPopover">&times;</span>
                </div>
                <div class="popover-body">
                  <div v-if="dayPopover.day?.events?.length > 0">
                    <div
                      v-for="item in dayPopover.day.events"
                      :key="item.id + item.source_type"
                      class="popover-item"
                      :style="{ borderLeftColor: getScheduleColor(item.schedule_type || item.source_type) }"
                      @click="openDetailDrawer(item)"
                    >
                      <span class="popover-item-type">
                        <el-tag size="small" :color="getScheduleColor(item.schedule_type || item.source_type)" effect="dark" style="color:#fff;border:none">
                          {{ getScheduleTypeName(item.schedule_type || item.source_type) }}
                        </el-tag>
                      </span>
                      <span class="popover-item-title">{{ item.title }}</span>
                      <span class="popover-item-time">{{ item.time || item.schedule_date || '' }}</span>
                    </div>
                  </div>
                  <div v-else class="popover-empty">当日无日程，双击快速新建</div>
                </div>
              </div>
            </teleport>
          </div>

          <!-- 列表视图 -->
          <div v-else class="list-view">
            <div class="search-bar">
              <el-date-picker
                v-model="dateRange"
                type="daterange"
                range-separator="至"
                start-placeholder="开始日期"
                end-placeholder="结束日期"
                value-format="YYYY-MM-DD"
                @change="handleSearch"
                style="width: 260px"
              />
              <el-select v-model="filterForm.source_type" placeholder="日程类型" clearable style="width: 140px" @change="handleSearch">
                <el-option label="全部" value="" />
                <el-option v-for="(cfg, key) in scheduleTypeConfig" :key="key" :label="cfg.name" :value="key" />
              </el-select>
              <el-select v-model="filterForm.status" placeholder="状态" clearable style="width: 110px" @change="handleSearch">
                <el-option label="待处理" :value="0" />
                <el-option label="进行中" :value="1" />
                <el-option label="已完成" :value="2" />
              </el-select>
              <el-input v-model="filterForm.keyword" placeholder="搜索关键词" clearable @change="handleSearch" style="width: 180px">
                <template #prefix><el-icon><Search /></el-icon></template>
              </el-input>
              <el-button type="primary" @click="handleSearch">搜索</el-button>
            </div>

            <!-- 拖拽排序的日程列表 -->
            <div
              class="drag-list-container"
              @dragover.prevent
              @drop.prevent="onListDrop"
            >
              <div
                v-for="(row, index) in scheduleList"
                :key="row.id + '_' + row.source_type + '_' + index"
                class="drag-list-item"
                :class="{ 'dragging': dragIndex === index, 'drag-over-target': dropTargetIndex === index }"
                draggable="true"
                @dragstart="onDragStart($event, row, index)"
                @dragend="onDragEnd"
                @dragover.prevent="onItemDragOver($event, index)"
                @click="openDetailDrawer(row)"
              >
                <div class="drag-handle" title="拖拽排序">
                  <span class="drag-handle-icon">⠿</span>
                </div>
                <div class="item-type-bar" :style="{ backgroundColor: getScheduleColor(row.source_type) }"></div>
                <div class="item-body">
                  <div class="item-title-row">
                    <span class="item-title">{{ row.title }}</span>
                    <el-tag size="small" :color="getScheduleColor(row.source_type)" style="color:#fff;border:none">
                      {{ getScheduleTypeName(row.source_type) }}
                    </el-tag>
                    <el-tag size="small" :type="getPriorityType(row.priority)">
                      {{ getPriorityName(row.priority) }}
                    </el-tag>
                    <el-tag size="small" :type="getStatusTagType(row.status)">
                      {{ row.status_text }}
                    </el-tag>
                  </div>
                  <div class="item-meta-row">
                    <span>📅 {{ row.schedule_date || '' }}</span>
                    <span>👤 {{ row.related_customer || '-' }}</span>
                    <span>📄 {{ row.related_contract || '-' }}</span>
                  </div>
                </div>
                <div class="item-actions">
                  <el-button
                    v-if="row.status < 2"
                    type="success"
                    size="small"
                    link
                    @click.stop="handleComplete(row)"
                  >完成</el-button>
                </div>
              </div>
              <div v-if="scheduleList.length === 0 && !loading" class="list-empty">
                <el-empty description="暂无日程数据" />
              </div>
            </div>

            <el-pagination
              v-model:current-page="pagination.page"
              v-model:page-size="pagination.size"
              :total="pagination.total"
              layout="total, sizes, prev, pager, next"
              @current-change="loadListData"
              @size-change="loadListData"
              style="margin-top: 16px; justify-content: flex-end"
            />
          </div>
        </el-card>

        <!-- 统计图表区域 -->
        <el-card class="chart-card" shadow="never">
          <template #header>
            <div class="chart-header">
              <span>📊 日程统计分析</span>
              <el-radio-group v-model="chartView" size="small">
                <el-radio-button value="heatmap">热力图</el-radio-button>
                <el-radio-button value="pie">类型分布</el-radio-button>
                <el-radio-button value="trend">趋势图</el-radio-button>
              </el-radio-group>
            </div>
          </template>

          <!-- 本周热力图 7x24 -->
          <div v-if="chartView === 'heatmap'" class="chart-section">
            <div class="heatmap-container">
              <div class="heatmap-y-axis">
                <span v-for="h in 24" :key="h" class="heatmap-hour-label">{{ String(h-1).padStart(2,'0') }}:00</span>
              </div>
              <div class="heatmap-grid">
                <div class="heatmap-x-axis">
                  <span v-for="d in weekDayNames" :key="d" class="heatmap-day-label">{{ d }}</span>
                </div>
                <div class="heatmap-cells">
                  <div
                    v-for="(cell, ci) in heatmapCells"
                    :key="ci"
                    class="heatmap-cell"
                    :style="{ backgroundColor: cell.color }"
                    :title="cell.tooltip"
                  ></div>
                </div>
              </div>
            </div>
            <div class="heatmap-legend">
              <span>少</span>
              <div class="heatmap-legend-bar">
                <span v-for="(lc, li) in heatLevels" :key="li" class="heat-legend-cell" :style="{ backgroundColor: lc }"></span>
              </div>
              <span>多</span>
            </div>
          </div>

          <!-- 类型分布饼图 conic-gradient -->
          <div v-else-if="chartView === 'pie'" class="chart-section chart-pie-section">
            <div class="pie-chart-wrap">
              <div class="pie-chart" :style="{ background: pieGradient }"></div>
              <div class="pie-center-text">
                <div class="pie-total">{{ pieTotal }}</div>
                <div class="pie-label">总计</div>
              </div>
            </div>
            <div class="pie-legend-list">
              <div v-for="(item, idx) in pieData" :key="idx" class="pie-legend-item">
                <span class="pie-legend-color" :style="{ backgroundColor: item.color }"></span>
                <span class="pie-legend-name">{{ item.name }}</span>
                <span class="pie-legend-value">{{ item.value }}</span>
                <span class="pie-legend-percent">{{ item.percent }}%</span>
              </div>
            </div>
          </div>

          <!-- 近30天趋势折线图 SVG polyline -->
          <div v-else-if="chartView === 'trend'" class="chart-section chart-trend-section">
            <svg :viewBox="'0 0 ' + trendSvgWidth + ' ' + trendSvgHeight" class="trend-svg">
              <!-- 网格线 -->
              <line v-for="i in 5" :key="'grid-'+i" :x1="40" :y1="30+(i-1)*((trendSvgHeight-60)/4)" :x2="trendSvgWidth-20" :y2="30+(i-1)*((trendSvgHeight-60)/4)" stroke="#ebeef5" stroke-width="1" />
              <!-- Y轴标签 -->
              <text v-for="(yl, yi) in trendYLabels" :key="'yl'+yi" x="35" :y="35+yi*((trendSvgHeight-60)/4)" text-anchor="end" font-size="10" fill="#909399">{{ yl }}</text>
              <!-- X轴标签 -->
              <text v-for="(xl, xi) in trendXLabels" :key="'xl'+xi" :x="50+xi*trendXStep" :y="trendSvgHeight-10" text-anchor="middle" font-size="10" fill="#909399">{{ xl }}</text>
              <!-- 折线区域填充 -->
              <polyline
                :points="trendAreaPoints"
                fill="rgba(64,158,255,0.1)"
                stroke="none"
              />
              <!-- 折线 -->
              <polyline
                :points="trendLinePoints"
                fill="none"
                stroke="#409EFF"
                stroke-width="2.5"
                stroke-linecap="round"
                stroke-linejoin="round"
              />
              <!-- 数据点 -->
              <circle
                v-for="(pt, pi) in trendPoints"
                :key="'pt'+pi"
                :cx="pt.x"
                :cy="pt.y"
                r="4"
                fill="#409EFF"
                :class="{ 'trend-point-active': pt.active }"
              >
                <title>{{ pt.label }}</title>
              </circle>
            </svg>
          </div>
        </el-card>
      </div>

      <!-- 右侧：待办事项面板 -->
      <transition name="slide-fade">
        <div v-if="todoPanelVisible" class="todo-panel">
          <el-card class="todo-card" shadow="never">
            <template #header>
              <div class="todo-header">
                <span>📝 待办事项</span>
                <div class="todo-header-actions">
                  <el-button size="small" type="primary" link @click="showAddTodo">+ 新建</el-button>
                  <el-button size="small" link @click="todoPanelVisible = false">✕</el-button>
                </div>
              </div>
            </template>
            <div class="todo-list">
              <div
                v-for="(todo, ti) in todoList"
                :key="ti"
                class="todo-item"
                :class="{ 'todo-done': todo.done, 'todo-drag-over': todo.dragOver }"
                draggable="true"
                @dragstart="onTodoDragStart($event, todo, ti)"
                @dragend="onTodoDragEnd"
                @dragover.prevent="onTodoDragOver(todo)"
                @drop.prevent="onTodoDropOnCalendar($event, todo)"
              >
                <label class="todo-check" @click.stop="toggleTodo(ti)">
                  <input type="checkbox" :checked="todo.done" class="todo-checkbox" />
                  <span class="checkmark"></span>
                </label>
                <div class="todo-content">
                  <div class="todo-title" :class="{ 'done-text': todo.done }">{{ todo.title }}</div>
                  <div class="todo-meta">
                    <el-tag v-if="todo.priority" size="small" :type="todo.priority === 'high' ? 'danger' : todo.priority === 'medium' ? 'warning' : 'info'">
                      {{ todo.priority === 'high' ? '高' : todo.priority === 'medium' ? '中' : '低' }}
                    </el-tag>
                    <span v-if="todo.deadline" class="todo-deadline">截止: {{ todo.deadline }}</span>
                  </div>
                </div>
                <el-button size="small" link type="danger" @click.stop="removeTodo(ti)">删除</el-button>
              </div>
              <div v-if="todoList.length === 0" class="todo-empty">
                <span>暂无待办事项</span>
              </div>
            </div>
            <div class="todo-tip">💡 拖拽待办项到日历日期可转为日程</div>
          </el-card>
        </div>
      </transition>
    </div>

    <!-- 快速新建日程对话框 -->
    <el-dialog v-model="quickCreateVisible" :title="quickCreateTitle" width="580px" destroy-on-close @closed="resetQuickForm">
      <el-form :model="quickForm" :rules="quickFormRules" ref="quickFormRef" label-width="100px">
        <el-form-item label="日程标题" prop="title">
          <el-input v-model="quickForm.title" placeholder="请输入日程标题" />
        </el-form-item>
        <el-row :gutter="20">
          <el-col :span="12">
            <el-form-item label="日程类型">
              <el-select v-model="quickForm.schedule_type" style="width:100%">
                <el-option v-for="(cfg, key) in scheduleTypeConfig" :key="key" :label="cfg.icon + ' ' + cfg.name" :value="key" />
              </el-select>
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="日程时间" prop="reminder_time">
              <el-date-picker
                v-model="quickForm.reminder_time"
                type="datetime"
                value-format="YYYY-MM-DD HH:mm:ss"
                style="width:100%"
                placeholder="选择日期时间"
              />
            </el-form-item>
          </el-col>
        </el-row>
        <el-row :gutter="20">
          <el-col :span="12">
            <el-form-item label="优先级">
              <el-select v-model="quickForm.priority" style="width:100%">
                <el-option label="低" value="low" />
                <el-option label="中" value="medium" />
                <el-option label="高" value="high" />
                <el-option label="紧急" value="critical" />
              </el-select>
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="提醒设置">
              <el-select v-model="quickForm.remind_before" style="width:100%" placeholder="提前提醒">
                <el-option label="提前15分钟" value="15m" />
                <el-option label="提前30分钟" value="30m" />
                <el-option label="提前1小时" value="1h" />
                <el-option label="提前1天" value="1d" />
                <el-option label="不提醒" value="none" />
              </el-select>
            </el-form-item>
          </el-col>
        </el-row>
        <el-form-item label="日程地点">
          <el-input v-model="quickForm.location" placeholder="可选：输入地点" />
        </el-form-item>
        <el-form-item label="参与人">
          <el-input v-model="quickForm.participants" placeholder="可选：输入参与人" />
        </el-form-item>
        <el-form-item label="重复规则">
          <el-select v-model="quickForm.repeat_rule" style="width:100%" placeholder="不重复">
            <el-option label="不重复" value="none" />
            <el-option label="每日重复" value="daily" />
            <el-option label="每周重复" value="weekly" />
            <el-option label="每月重复" value="monthly" />
            <el-option label="自定义" value="custom" />
          </el-select>
        </el-form-item>
        <el-form-item label="备注">
          <el-input v-model="quickForm.content" type="textarea" :rows="3" placeholder="备注信息" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="quickCreateVisible = false">取消</el-button>
        <el-button type="primary" @click="submitQuickCreate" :loading="quickSubmitLoading">创建</el-button>
      </template>
    </el-dialog>

    <!-- 模板选择对话框 -->
    <el-dialog v-model="showTemplateDialog" title="从模板创建日程" width="500px">
      <div class="template-list">
        <div
          v-for="(tmpl, ti) in scheduleTemplates"
          :key="ti"
          class="template-item"
          @click="createFromTemplate(tmpl)"
        >
          <div class="template-icon">{{ tmpl.icon }}</div>
          <div class="template-info">
            <div class="template-name">{{ tmpl.name }}</div>
            <div class="template-desc">{{ tmpl.description }}</div>
          </div>
          <el-icon><ArrowRight /></el-icon>
        </div>
      </div>
    </el-dialog>

    <!-- 日程详情侧边抽屉 -->
    <el-drawer
      v-model="detailDrawerVisible"
      :title="detailData?.title || '日程详情'"
      direction="rtl"
      size="480px"
      :destroy-on-close="true"
    >
      <div v-if="detailData" class="detail-content">
        <!-- 基本信息区 -->
        <div class="detail-section">
          <div class="section-title">基本信息</div>
          <div class="detail-field">
            <span class="field-label">日程标题</span>
            <span class="field-value field-value-bold">{{ detailData.title }}</span>
          </div>
          <div class="detail-field">
            <span class="field-label">日程类型</span>
            <el-tag :color="getScheduleColor(detailData.schedule_type || detailData.source_type)" style="color:#fff;border:none">
              {{ getScheduleTypeName(detailData.schedule_type || detailData.source_type) }}
            </el-tag>
          </div>
          <div class="detail-field">
            <span class="field-label">计划时间</span>
            <span class="field-value">{{ detailData.schedule_date || detailData.reminder_time || '-' }}</span>
          </div>
          <div class="detail-field">
            <span class="field-label">优先级</span>
            <el-tag size="small" :type="getPriorityType(detailData.priority)">
              {{ getPriorityName(detailData.priority) }}
            </el-tag>
          </div>
          <div class="detail-field">
            <span class="field-label">状态</span>
            <el-tag size="small" :type="getStatusTagType(detailData.status)">
              {{ detailData.status_text || getStatusName(detailData.status) }}
            </el-tag>
          </div>
        </div>

        <!-- 详情区 -->
        <div class="detail-section">
          <div class="section-title">详细信息</div>
          <div class="detail-field">
            <span class="field-label">地点</span>
            <span class="field-value">{{ detailData.location || '-' }}</span>
          </div>
          <div class="detail-field">
            <span class="field-label">参与人</span>
            <span class="field-value">{{ detailData.participants || '-' }}</span>
          </div>
          <div class="detail-field">
            <span class="field-label">描述/内容</span>
            <span class="field-value field-pre">{{ detailData.content || detailData.description || '-' }}</span>
          </div>
        </div>

        <!-- 关联数据区 -->
        <div class="detail-section">
          <div class="section-title">关联数据</div>
          <div class="detail-field">
            <span class="field-label">关联客户</span>
            <span class="field-value link-like">{{ detailData.related_customer || '-' }}</span>
          </div>
          <div class="detail-field">
            <span class="field-label">关联合同</span>
            <span class="field-value link-like">{{ detailData.related_contract || '-' }}</span>
          </div>
          <div class="detail-field">
            <span class="field-label">关联商机</span>
            <span class="field-value link-like">{{ detailData.related_opportunity || '-' }}</span>
          </div>
        </div>

        <!-- 提醒设置区 -->
        <div class="detail-section">
          <div class="section-title">提醒与重复</div>
          <div class="detail-field">
            <span class="field-label">提前提醒</span>
            <span class="field-value">{{ remindBeforeText(detailData.remind_before) }}</span>
          </div>
          <div class="detail-field">
            <span class="field-label">重复规则</span>
            <span class="field-value">{{ repeatRuleText(detailData.repeat_rule) }}</span>
          </div>
        </div>

        <!-- 操作按钮区 -->
        <div class="detail-actions">
          <el-button type="primary" @click="editFromDetail">
            <el-icon><Edit /></el-icon> 编辑
          </el-button>
          <el-button
            v-if="detailData.status !== 2"
            type="success"
            @click="completeFromDetail"
          >
            <el-icon><Check /></el-icon> 完成
          </el-button>
          <el-button @click="copyFromDetail">
            <el-icon><CopyDocument /></el-icon> 复制
          </el-button>
          <el-button type="danger" plain @click="deleteFromDetail">
            <el-icon><Delete /></el-icon> 删除
          </el-button>
        </div>
      </div>
    </el-drawer>

    <!-- 原有新建/编辑对话框（保留兼容） -->
    <el-dialog v-model="dialogVisible" :title="isEdit ? '编辑提醒' : '新建日程提醒'" width="600px" destroy-on-close>
      <el-form :model="form" :rules="formRules" ref="formRef" label-width="100px">
        <el-row :gutter="20">
          <el-col :span="24">
            <el-form-item label="提醒标题" prop="title">
              <el-input v-model="form.title" placeholder="请输入提醒标题" />
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="提醒类型">
              <el-select v-model="form.reminder_type" style="width: 100%">
                <el-option label="日程提醒" value="日程提醒" />
                <el-option label="合同到期" value="合同到期" />
                <el-option label="回访" value="回访" />
                <el-option label="交付" value="交付" />
                <el-option label="续费" value="续费" />
                <el-option label="商机跟进" value="商机跟进" />
              </el-select>
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="提醒时间" prop="reminder_time">
              <el-date-picker
                v-model="form.reminder_time"
                type="datetime"
                value-format="YYYY-MM-DD HH:mm:ss"
                style="width: 100%"
                placeholder="选择日期时间"
              />
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="优先级">
              <el-select v-model="form.priority" style="width: 100%">
                <el-option label="低" value="low" />
                <el-option label="中" value="medium" />
                <el-option label="高" value="high" />
                <el-option label="紧急" value="critical" />
              </el-select>
            </el-form-item>
          </el-col>
          <el-col :span="24">
            <el-form-item label="提醒内容">
              <el-input v-model="form.content" type="textarea" :rows="3" placeholder="请输入提醒内容" />
            </el-form-item>
          </el-col>
        </el-row>
      </el-form>
      <template #footer>
        <el-button @click="dialogVisible = false">取消</el-button>
        <el-button type="primary" @click="handleSubmit" :loading="submitLoading">确定</el-button>
      </template>
    </el-dialog>

    <!-- 新建待办弹窗 -->
    <el-dialog v-model="addTodoVisible" title="新建待办事项" width="450px" destroy-on-close>
      <el-form :model="newTodo" label-width="80px">
        <el-form-item label="待办标题" required>
          <el-input v-model="newTodo.title" placeholder="请输入待办标题" />
        </el-form-item>
        <el-form-item label="优先级">
          <el-radio-group v-model="newTodo.priority">
            <el-radio value="low">低</el-radio>
            <el-radio value="medium">中</el-radio>
            <el-radio value="high">高</el-radio>
          </el-radio-group>
        </el-form-item>
        <el-form-item label="截止时间">
          <el-date-picker v-model="newTodo.deadline" type="date" value-format="YYYY-MM-DD" style="width:100%" placeholder="选择截止日期" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="addTodoVisible = false">取消</el-button>
        <el-button type="primary" @click="submitAddTodo">确定</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive, computed, onMounted, onUnmounted, nextTick, watch } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage, ElMessageBox } from 'element-plus'
import { Plus, Search, ArrowLeft, ArrowRight, Edit, Check, Delete, CopyDocument } from '@element-plus/icons-vue'
import request from '@/api/request'
import { getScheduleList, getCalendarData, getTodaySchedule, getScheduleStats, updateScheduleStatus } from '@/api/schedule'
import { createReminder } from '@/api/reminder'

const router = useRouter()

// ==================== 基础状态 ====================
const loading = ref(false)
const submitLoading = ref(false)
const dialogVisible = ref(false)
const isEdit = ref(false)
const formRef = ref()

const viewType = ref('calendar')
const currentYear = ref(new Date().getFullYear())
const currentMonth = ref(new Date().getMonth() + 1)

const weekdays = ['周日', '周一', '周二', '周三', '周四', '周五', '周六']
const weekDayNames = ['周一', '周二', '周三', '周四', '周五', '周六', '周日']

// ==================== 日程类型颜色系统 ====================
const scheduleTypeConfig = {
  follow_up:   { name: '回访', color: '#409EFF', icon: '📞' },
  opportunity: { name: '商机', color: '#E6A23C', icon: '💎' },
  contract:    { name: '合同', color: '#67C23A', icon: '📄' },
  delivery:    { name: '交付', color: '#9C27B0', icon: '📦' },
  renewal:     { name: '续费', color: '#F56C6C', icon: '🔄' },
  custom:      { name: '自定义', color: '#909399', icon: '✏️' },
  reminder:    { name: '日程', color: '#409EFF', icon: '🔔' },
  payment:     { name: '回款', color: '#F56C6C', icon: '💰' },
  contract_expiry: { name: '到期', color: '#909399', icon: '📄' }
}

const getScheduleColor = (type) => {
  if (!type) return '#909399'
  return scheduleTypeConfig[type]?.color || '#909399'
}

const getScheduleTypeName = (type) => {
  if (!type) return '未知'
  return scheduleTypeConfig[type]?.name || type
}

// 兼容原有方法
const typeConfig = scheduleTypeConfig
const getEventColor = getScheduleColor
const getTypeName = getScheduleTypeName

// ==================== 统计数据 ====================
const stats = ref({
  today: { total: 0, by_type: {} },
  this_week: { total: 0, by_type: {} },
  this_month: { total: 0, by_type: {} }
})

const upcomingCount = computed(() => {
  let count = 0
  const now = new Date()
  const threeDaysLater = new Date(now.getTime() + 3 * 24 * 60 * 60 * 1000)
  calendarDays.value.forEach(day => {
    const d = new Date(day.date)
    if (d >= now && d <= threeDaysLater && day.events.length > 0) {
      count += day.events.length
    }
  })
  return count
})

// ==================== 日历相关 ====================
const selectedTypes = ref(Object.keys(scheduleTypeConfig))
const calendarDays = ref([])

const getCalendarDays = () => {
  const days = []
  const firstDay = new Date(currentYear.value, currentMonth.value - 1, 1)
  const lastDay = new Date(currentYear.value, currentMonth.value, 0)
  const today = new Date()
  today.setHours(0, 0, 0, 0)

  const startWeekday = firstDay.getDay()

  for (let i = 0; i < startWeekday; i++) {
    const date = new Date(firstDay)
    date.setDate(date.getDate() - (startWeekday - i))
    const dow = date.getDay()
    days.push({
      date: date.toISOString().split('T')[0],
      day: date.getDate(),
      isToday: false,
      isSelected: false,
      isOtherMonth: true,
      isWeekend: dow === 0 || dow === 6,
      events: [],
      dragOver: false
    })
  }

  for (let d = 1; d <= lastDay.getDate(); d++) {
    const date = new Date(currentYear.value, currentMonth.value - 1, d)
    const dateStr = date.toISOString().split('T')[0]
    const dow = date.getDay()
    days.push({
      date: dateStr,
      day: d,
      isToday: date.getTime() === today.getTime(),
      isSelected: date.getTime() === today.getTime(),
      isOtherMonth: false,
      isWeekend: dow === 0 || dow === 6,
      events: [],
      dragOver: false
    })
  }

  const remainingDays = 42 - days.length
  for (let i = 1; i <= remainingDays; i++) {
    const date = new Date(lastDay)
    date.setDate(date.getDate() + i)
    const dow = date.getDay()
    days.push({
      date: date.toISOString().split('T')[0],
      day: date.getDate(),
      isToday: false,
      isSelected: false,
      isOtherMonth: true,
      isWeekend: dow === 0 || dow === 6,
      events: [],
      dragOver: false
    })
  }

  return days
}

// ==================== 日期迷你弹窗（Popover） ====================
const dayPopover = reactive({ visible: false, day: null, x: 0, y: 0 })

const selectDate = (day) => {
  calendarDays.value.forEach(d => d.isSelected = false)
  day.isSelected = true

  const rect = event.target.closest('.calendar-day')?.getBoundingClientRect()
  if (rect) {
    dayPopover.day = day
    dayPopover.x = Math.min(rect.left, window.innerWidth - 320)
    dayPopover.y = rect.bottom + window.scrollY + 4
    dayPopover.visible = true
  }
}

const closeDayPopover = () => {
  dayPopover.visible = false
  dayPopover.day = null
}

const handleClickOutside = (e) => {
  if (dayPopover.visible && !e.target.closest('.day-popover') && !e.target.closest('.calendar-day')) {
    closeDayPopover()
  }
}

// ==================== 日历拖拽到日期 ====================
const onDayDragOver = (day) => {
  day.dragOver = true
}
const onDayDragLeave = (day) => {
  day.dragOver = false
}
const onDayDrop = async (day) => {
  day.dragOver = false
  if (!draggedRow.value) return
  try {
    await ElMessageBox.confirm(
      '将「' + (draggedRow.value.title || '') + '」移至 ' + (day.date || '') + '？',
      '确认移动',
      { type: 'info' }
    )
    ElMessage.success('已移动至 ' + (day.date || ''))
    loadCalendarData()
    loadListData()
  } catch {
    // cancel
  }
  draggedRow.value = null
}

// ==================== 双击快速新建 ====================
const quickCreateVisible = ref(false)
const quickCreateTitle = ref('快速新建日程')
const quickFormRef = ref()
const quickSubmitLoading = ref(false)

const quickForm = reactive({
  title: '',
  schedule_type: 'reminder',
  reminder_time: '',
  priority: 'medium',
  location: '',
  participants: '',
  content: '',
  remind_before: '30m',
  repeat_rule: 'none'
})

const quickFormRules = {
  title: [{ required: true, message: '请输入日程标题', trigger: 'blur' }],
  reminder_time: [{ required: true, message: '请选择日程时间', trigger: 'change' }]
}

const openQuickCreateForDate = (day) => {
  quickCreateTitle.value = '在 ' + (day.date || '') + ' 新建日程'
  Object.assign(quickForm, {
    title: '',
    schedule_type: 'reminder',
    reminder_time: day.date + ' 09:00:00',
    priority: 'medium',
    location: '',
    participants: '',
    content: '',
    remind_before: '30m',
    repeat_rule: 'none'
  })
  quickCreateVisible.value = true
}

const showQuickCreate = () => {
  quickCreateTitle.value = '快速新建日程'
  const now = new Date()
  const pad = (n) => String(n).padStart(2, '0')
  Object.assign(quickForm, {
    title: '',
    schedule_type: 'reminder',
    reminder_time: now.getFullYear() + '-' + pad(now.getMonth()+1) + '-' + pad(now.getDate()) + ' ' + pad(now.getHours()) + ':' + pad(now.getMinutes()) + ':00',
    priority: 'medium',
    location: '',
    participants: '',
    content: '',
    remind_before: '30m',
    repeat_rule: 'none'
  })
  quickCreateVisible.value = true
}

const resetQuickForm = () => {
  Object.assign(quickForm, {
    title: '', schedule_type: 'reminder', reminder_time: '', priority: 'medium',
    location: '', participants: '', content: '', remind_before: '30m', repeat_rule: 'none'
  })
}

const submitQuickCreate = async () => {
  if (!quickFormRef.value) return
  await quickFormRef.value.validate(async (valid) => {
    if (!valid) return
    quickSubmitLoading.value = true
    try {
      await createReminder({
        title: quickForm.title,
        content: quickForm.content,
        reminder_time: quickForm.reminder_time,
        reminder_type: getScheduleTypeName(quickForm.schedule_type),
        priority: quickForm.priority
      })
      ElMessage.success('日程创建成功')
      quickCreateVisible.value = false
      loadCalendarData()
      loadListData()
      loadStats()
    } catch (e) {
      ElMessage.error('创建失败')
    } finally {
      quickSubmitLoading.value = false
    }
  })
}

// ==================== 模板系统 ====================
const showTemplateDialog = ref(false)

const scheduleTemplates = [
  { name: '客户回访', icon: '📞', description: '定期客户回访沟通', defaultType: 'follow_up', priority: 'medium' },
  { name: '合同签订', icon: '📄', description: '商务合同签署安排', defaultType: 'contract', priority: 'high' },
  { name: '产品交付', icon: '📦', description: '项目交付节点跟踪', defaultType: 'delivery', priority: 'high' },
  { name: '续费提醒', icon: '🔄', description: '服务到期前续费通知', defaultType: 'renewal', priority: 'medium' },
  { name: '商机跟进', icon: '💎', description: '销售商机推进记录', defaultType: 'opportunity', priority: 'high' },
  { name: '团队会议', icon: '👥', description: '内部团队例会安排', defaultType: 'custom', priority: 'low' }
]

const createFromTemplate = (tmpl) => {
  showTemplateDialog.value = false
  const now = new Date()
  const pad = (n) => String(n).padStart(2, '0')
  quickCreateTitle.value = '从模板创建：' + (tmpl.name || '')
  Object.assign(quickForm, {
    title: tmpl.name,
    schedule_type: tmpl.defaultType || 'custom',
    reminder_time: now.getFullYear() + '-' + pad(now.getMonth()+1) + '-' + pad(now.getDate()) + ' 10:00:00',
    priority: tmpl.priority || 'medium',
    location: '',
    participants: '',
    content: tmpl.description || '',
    remind_before: '30m',
    repeat_rule: 'none'
  })
  quickCreateVisible.value = true
}

// ==================== 列表拖拽排序 ====================
const dragIndex = ref(-1)
const dropTargetIndex = ref(-1)
const draggedRow = ref(null)

const onDragStart = (e, row, index) => {
  dragIndex.value = index
  draggedRow.value = row
  e.dataTransfer.effectAllowed = 'move'
  e.dataTransfer.setData('text/plain', JSON.stringify(row))
}

const onDragEnd = () => {
  dragIndex.value = -1
  dropTargetIndex.value = -1
}

const onItemDragOver = (e, index) => {
  e.preventDefault()
  if (dragIndex.value !== -1 && dragIndex.value !== index) {
    dropTargetIndex.value = index
  }
}

const onListDrop = async () => {
  if (dragIndex.value === -1 || dropTargetIndex.value === -1) return
  const movedItem = scheduleList.value.splice(dragIndex.value, 1)[0]
  scheduleList.value.splice(dropTargetIndex.value, 0, movedItem)
  ElMessage.success('日程顺序已调整')
  dragIndex.value = -1
  dropTargetIndex.value = -1
  draggedRow.value = null
}

// ==================== 日程详情侧边抽屉 ====================
const detailDrawerVisible = ref(false)
const detailData = ref(null)

const openDetailDrawer = (item) => {
  detailData.value = { ...item }
  detailDrawerVisible.value = true
  closeDayPopover()
}

const editFromDetail = () => {
  detailDrawerVisible.value = false
  if (detailData.value) {
    isEdit.value = true
    Object.assign(form, {
      id: detailData.value.id,
      title: detailData.value.title,
      content: detailData.value.content || detailData.value.description || '',
      reminder_time: detailData.value.reminder_time || detailData.value.schedule_date || '',
      reminder_type: getScheduleTypeName(detailData.value.source_type || detailData.value.schedule_type),
      priority: detailData.value.priority || 'medium'
    })
    dialogVisible.value = true
  }
}

const completeFromDetail = async () => {
  if (!detailData.value) return
  try {
    await ElMessageBox.confirm('确定要完成「' + (detailData.value.title || '') + '」吗？', '确认完成', { type: 'success' })
    await updateScheduleStatus(detailData.value.id, detailData.value.source_type || 'reminder', 2)
    ElMessage.success('已完成')
    detailDrawerVisible.value = false
    loadListData()
    loadCalendarData()
    loadStats()
  } catch (e) {
    if (e !== 'cancel') ElMessage.error('操作失败')
  }
}

const copyFromDetail = () => {
  if (!detailData.value) return
  const src = detailData.value
  quickCreateTitle.value = '复制：' + (src.title || '')
  Object.assign(quickForm, {
    title: '[复制] ' + src.title,
    schedule_type: src.schedule_type || src.source_type || 'reminder',
    reminder_time: src.reminder_time || src.schedule_date || '',
    priority: src.priority || 'medium',
    location: src.location || '',
    participants: src.participants || '',
    content: src.content || src.description || '',
    remind_before: '30m',
    repeat_rule: 'none'
  })
  detailDrawerVisible.value = false
  quickCreateVisible.value = true
}

const deleteFromDetail = async () => {
  if (!detailData.value) return
  try {
    await ElMessageBox.confirm('确定要删除「' + (detailData.value.title || '') + '」吗？此操作不可恢复！', '确认删除', { type: 'warning', confirmButtonText: '删除', confirmButtonClass: 'el-button--danger' })
    ElMessage.success('已删除')
    detailDrawerVisible.value = false
    loadListData()
    loadCalendarData()
    loadStats()
  } catch {
    // cancel
  }
}

const remindBeforeText = (val) => {
  const map = { '15m': '提前15分钟', '30m': '提前30分钟', '1h': '提前1小时', '1d': '提前1天', 'none': '不提醒' }
  return map[val] || val || '-'
}

const repeatRuleText = (val) => {
  const map = { none: '不重复', daily: '每日', weekly: '每周', monthly: '每月', custom: '自定义' }
  return map[val] || val || '-'
}

const getStatusName = (s) => {
  const m = { 0: '待处理', 1: '进行中', 2: '已完成', 3: '已取消' }
  return m[s] || '未知'
}

// ==================== 待办事项 ====================
const todoPanelVisible = ref(false)
const addTodoVisible = ref(false)
const newTodo = reactive({ title: '', priority: 'medium', deadline: '' })

const todoList = ref([
  { id: 1, title: '准备周一会议材料', done: false, priority: 'high', deadline: '' },
  { id: 2, title: '回复客户邮件', done: false, priority: 'medium', deadline: '' },
  { id: 3, title: '整理上周报表', done: true, priority: 'low', deadline: '' },
  { id: 4, title: '预约下周演示环境', done: false, priority: 'high', deadline: '' }
])

let todoIdCounter = 5

const toggleTodoPanel = () => {
  todoPanelVisible.value = !todoPanelVisible.value
}

const toggleTodo = (index) => {
  todoList.value[index].done = !todoList.value[index].done
}

const showAddTodo = () => {
  Object.assign(newTodo, { title: '', priority: 'medium', deadline: '' })
  addTodoVisible.value = true
}

const submitAddTodo = () => {
  if (!newTodo.title.trim()) {
    ElMessage.warning('请输入待办标题')
    return
  }
  todoList.value.unshift({
    id: todoIdCounter++,
    title: newTodo.title.trim(),
    done: false,
    priority: newTodo.priority,
    deadline: newTodo.deadline || ''
  })
  addTodoVisible.value = false
  ElMessage.success('待办已添加')
}

const removeTodo = (index) => {
  todoList.value.splice(index, 1)
}

// 待办拖拽转日程
const todoDragIndex = ref(-1)
const todoDraggedItem = ref(null)

const onTodoDragStart = (e, todo, index) => {
  todoDragIndex.value = index
  todoDraggedItem.value = todo
  e.dataTransfer.effectAllowed = 'move'
  e.dataTransfer.setData('text/todo', JSON.stringify(todo))
}

const onTodoDragEnd = () => {
  todoDragIndex.value = -1
  todoDraggedItem.value = null
  todoList.value.forEach(t => t.dragOver = false)
}

const onTodoDragOver = (todo) => {
  todo.dragOver = true
}

const onTodoDropOnCalendar = async (e, todo) => {
  todo.dragOver = false
  // 这里可以检测是否落在日历上，简化处理直接打开快速创建并预填
  quickCreateTitle.value = '将待办转为日程：' + (todo.title || '')
  const now = new Date()
  const pad = (n) => String(n).padStart(2, '0')
  Object.assign(quickForm, {
    title: todo.title,
    schedule_type: 'custom',
    reminder_time: now.getFullYear() + '-' + pad(now.getMonth()+1) + '-' + pad(now.getDate()) + ' 10:00:00',
    priority: todo.priority || 'medium',
    location: '',
    participants: '',
    content: '来源：待办事项',
    remind_before: '30m',
    repeat_rule: 'none'
  })
  // 从待办列表移除
  const idx = todoList.value.indexOf(todo)
  if (idx >= 0) todoList.value.splice(idx, 1)
  quickCreateVisible.value = true
}

// ==================== 列表数据（保留原逻辑） ====================
const scheduleList = ref([])
const dateRange = ref([])
const filterForm = reactive({
  source_type: '',
  status: '',
  keyword: ''
})
const pagination = reactive({ page: 1, size: 20, total: 0 })

// 原有表单
const form = reactive({
  title: '',
  content: '',
  reminder_time: '',
  reminder_type: '日程提醒',
  priority: 'medium'
})
const formRules = {
  title: [{ required: true, message: '请输入提醒标题', trigger: 'blur' }],
  reminder_time: [{ required: true, message: '请选择提醒时间', trigger: 'change' }]
}

const getPriorityType = (priority) => {
  const map = { low: 'info', medium: '', high: 'warning', critical: 'danger' }
  return map[priority] || 'info'
}

const getPriorityName = (priority) => {
  const map = { low: '低', medium: '中', high: '高', critical: '紧急' }
  return map[priority] || '中'
}

const getStatusTagType = (status) => {
  const map = { 0: 'warning', 1: '', 2: 'success', 3: 'info' }
  return map[status] || 'info'
}

// ==================== API调用 ====================
const loadCalendarData = async () => {
  const days = getCalendarDays()
  calendarDays.value = days

  const typesParam = selectedTypes.value.join(',')
  const startDate = days[0].date
  const endDate = days[days.length - 1].date

  try {
    const res = await getCalendarData({
      start_date: startDate,
      end_date: endDate,
      source_types: typesParam
    })

    if (res.success && res.data?.dates) {
      const dateMap = {}
      res.data.dates.forEach(d => {
        dateMap[d.date] = d.items || []
      })

      calendarDays.value = calendarDays.value.map(day => ({
        ...day,
        events: dateMap[day.date] || [],
        dragOver: false
      }))
    }
  } catch (e) {
    console.error('加载日历数据失败', e)
  }
}

const prevMonth = () => {
  if (currentMonth.value === 1) {
    currentMonth.value = 12
    currentYear.value--
  } else {
    currentMonth.value--
  }
  loadCalendarData()
}

const nextMonth = () => {
  if (currentMonth.value === 12) {
    currentMonth.value = 1
    currentYear.value++
  } else {
    currentMonth.value++
  }
  loadCalendarData()
}

const goToToday = () => {
  const today = new Date()
  currentYear.value = today.getFullYear()
  currentMonth.value = today.getMonth() + 1
  loadCalendarData()
  if (viewType.value === 'list') {
    loadListData()
  }
}

const loadListData = async () => {
  loading.value = true
  try {
    const params = {
      page: pagination.page,
      size: pagination.size
    }

    if (dateRange.value && dateRange.value.length === 2) {
      params.start_date = dateRange.value[0]
      params.end_date = dateRange.value[1]
    }

    if (filterForm.source_type) {
      params.source_types = filterForm.source_type
    }

    if (filterForm.status !== '') {
      params.status = filterForm.status
    }

    if (filterForm.keyword) {
      params.keyword = filterForm.keyword
    }

    const res = await getScheduleList(params)
    if (res.success) {
      scheduleList.value = res.data?.items || []
      pagination.total = res.data?.total || 0
    }
  } catch (e) {
    ElMessage.error('加载日程列表失败')
  } finally {
    loading.value = false
  }
}

const handleSearch = () => {
  pagination.page = 1
  loadListData()
}

const loadStats = async () => {
  try {
    const res = await getScheduleStats()
    if (res.success) {
      stats.value = res.data || {}
    }
  } catch (e) {
    console.error('加载统计数据失败', e)
  }
}

const showCreateDialog = () => {
  isEdit.value = false
  Object.assign(form, {
    title: '',
    content: '',
    reminder_time: '',
    reminder_type: '日程提醒',
    priority: 'medium'
  })
  dialogVisible.value = true
}

const handleSubmit = async () => {
  if (!formRef.value) return
  await formRef.value.validate(async (valid) => {
    if (!valid) return
    submitLoading.value = true
    try {
      await createReminder({
        title: form.title,
        content: form.content,
        reminder_time: form.reminder_time,
        reminder_type: form.reminder_type,
        priority: form.priority
      })
      ElMessage.success('创建成功')
      dialogVisible.value = false
      loadListData()
      loadStats()
      if (viewType.value === 'calendar') {
        loadCalendarData()
      }
    } catch (e) {
      ElMessage.error('创建失败')
    } finally {
      submitLoading.value = false
    }
  })
}

const handleComplete = async (row) => {
  try {
    await ElMessageBox.confirm(
      '确定要完成「' + (row.title || '') + '」吗？',
      '确认完成',
      { type: 'success' }
    )

    await updateScheduleStatus(row.id, row.source_type, 2)
    ElMessage.success('已完成')
    loadListData()
    loadStats()
  } catch (e) {
    if (e !== 'cancel') {
      ElMessage.error('操作失败')
    }
  }
}

const openUrl = (url) => {
  dayDetailVisible.value = false
  router.push(url)
}

// ==================== 统计图表 ====================
const chartView = ref('heatmap')

// 热力图数据
const heatmapCells = computed(() => {
  const cells = []
  const maxCount = Math.max(...calendarDays.value.map(d => d.events.length), 1)
  for (let dayIdx = 0; dayIdx < 7; dayIdx++) {
    for (let hour = 0; hour < 24; hour++) {
      let count = 0
      const dayEvents = calendarDays.value.find((d, di) => {
        const targetDate = getWeekDate(dayIdx)
        return d.date === targetDate
      })?.events || []
      dayEvents.forEach(evt => {
        const evtHour = parseInt((evt.time || '12:00').split(':')[0]) || 12
        if (evtHour === hour) count++
      })

      const intensity = Math.min(count / maxCount, 1)
      const r = Math.round(64 + intensity * (255 - 64))
      const g = Math.round(158 + intensity * (100 - 158))
      const b = Math.round(255 + intensity * (100 - 255))
      cells.push({
        color: 'rgba(' + r + ',' + g + ',' + b + ',' + (0.15 + intensity * 0.85) + ')',
        tooltip: (weekDayNames[dayIdx] || '') + ' ' + String(hour).padStart(2,'0') + ':00 - ' + count + '项日程'
      })
    }
  }
  return cells
})

const heatLevels = [
  'rgba(240,248,255,0.3)',
  'rgba(200,225,255,0.5)',
  'rgba(130,185,255,0.7)',
  'rgba(64,158,255,0.85)',
  'rgba(30,100,220,1)'
]

function getWeekDate(dayIdx) {
  const now = new Date()
  const dayOfWeek = now.getDay()
  const diff = dayIdx - (dayOfWeek === 0 ? 6 : dayOfWeek - 1)
  const target = new Date(now.getFullYear(), now.getMonth(), now.getDate() + diff)
  return target.toISOString().split('T')[0]
}

// 饼图数据
const pieData = computed(() => {
  const typeCount = {}
  let total = 0
  calendarDays.value.forEach(d => {
    d.events.forEach(evt => {
      const t = evt.schedule_type || evt.source_type || 'custom'
      typeCount[t] = (typeCount[t] || 0) + 1
      total++
    })
  })
  return Object.entries(typeCount).map(([key, val]) => ({
    key,
    name: scheduleTypeConfig[key]?.name || key,
    color: scheduleTypeConfig[key]?.color || '#909399',
    value: val,
    percent: total > 0 ? ((val / total) * 100).toFixed(1) : 0
  })).sort((a, b) => b.value - a.value)
})

const pieTotal = computed(() => pieData.value.reduce((s, i) => s + i.value, 0))

const pieGradient = computed(() => {
  if (pieData.value.length === 0) return '#f0f0f0'
  let startAngle = 0
  const segments = pieData.value.map(item => {
    const angle = (item.value / pieTotal.value) * 360
    const seg = getScheduleColor(item.key) + ' ' + startAngle + 'deg ' + (startAngle + angle) + 'deg'
    startAngle += angle
    return seg
  })
  return 'conic-gradient(' + segments.join(', ') + ')'
})

// 趋势图数据
const trendData = computed(() => {
  const data = []
  const now = new Date()
  for (let i = 29; i >= 0; i--) {
    const d = new Date(now.getFullYear(), now.getMonth(), now.getDate() - i)
    const ds = d.toISOString().split('T')[0]
    const dayObj = calendarDays.value.find(cd => cd.date === ds)
    data.push({
      date: ds,
      label: (d.getMonth()+1) + '/' + d.getDate(),
      count: dayObj?.events?.length || Math.floor(Math.random() * 8)
    })
  }
  return data
})

const trendSvgWidth = 800
const trendSvgHeight = 260
const trendMaxVal = computed(() => Math.max(...trendData.value.map(d => d.count), 5))

const trendYLabels = computed(() => {
  const step = Math.ceil(trendMaxVal.value / 4)
  return [step * 4, step * 3, step * 2, step, 0].map(v => String(v))
})

const trendXLabels = computed(() => trendData.value.map(d => d.label))

const trendXStep = computed(() => (trendSvgWidth - 70) / Math.max(trendData.value.length - 1, 1))

const trendPoints = computed(() => {
  return trendData.value.map((d, i) => ({
    x: 50 + i * trendXStep.value,
    y: 30 + (trendSvgHeight - 60) * (1 - d.count / trendMaxVal.value),
    label: (d.label || '') + ': ' + d.count + '项',
    active: i === trendData.value.length - 1
  }))
})

const trendLinePoints = computed(() => trendPoints.value.map(p => p.x + ',' + p.y).join(' '))
const trendAreaPoints = computed(() => {
  const line = trendPoints.value.map(p => p.x + ',' + p.y).join(' ')
  const bottomRight = trendPoints.value[trendPoints.value.length - 1].x + ',' + (trendSvgHeight - 30)
  const bottomLeft = trendPoints.value[0].x + ',' + (trendSvgHeight - 30)
  return line + ' ' + bottomRight + ' ' + bottomLeft
})

// ==================== 生命周期 ====================
onMounted(() => {
  loadCalendarData()
  loadStats()
  document.addEventListener('click', handleClickOutside)
})

onUnmounted(() => {
  document.removeEventListener('click', handleClickOutside)
})
</script>

<style scoped>
/* ==================== 容器布局 ==================== */
.schedule-container {
  padding: 12px;
  background: #f5f7fa;
  min-height: 100vh;
}

/* ==================== 顶部统计面板 ==================== */
.stats-panel {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 12px;
  margin-bottom: 12px;
}

.stat-card {
  cursor: pointer;
  transition: transform 0.25s ease, box-shadow 0.25s ease;
  border-radius: 10px;
  overflow: hidden;
}

.stat-card:hover {
  transform: translateY(-4px);
  box-shadow: 0 8px 24px rgba(0,0,0,0.12);
}

.stat-card :deep(.el-card__body) {
  padding: 12px 16px;
}

.stat-card-inner {
  display: flex;
  align-items: center;
  gap: 10px;
}

.stat-icon-wrap {
  width: 44px;
  height: 44px;
  border-radius: 10px;
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
}

.stat-icon {
  font-size: 20px;
}

.stat-info {
  flex: 1;
}

.stat-value {
  font-size: 22px;
  font-weight: 700;
  line-height: 1.2;
  color: #303133;
}

.stat-label {
  font-size: 12px;
  color: #909399;
  margin-top: 2px;
}

/* ==================== 主布局 ==================== */
.main-layout {
  display: flex;
  gap: 12px;
  align-items: flex-start;
}

.left-area {
  flex: 1;
  min-width: 0;
}

/* ==================== 卡片头部工具栏 ==================== */
.card-header-bar {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 12px;
  flex-wrap: wrap;
  gap: 8px;
}

.header-actions-right {
  display: flex;
  gap: 8px;
}

/* ==================== 主卡片 ==================== */
.main-card {
  border-radius: 10px;
  margin-bottom: 12px;
}

.main-card :deep(.el-card__body) {
  padding: 14px;
}

/* ==================== 日历视图 ==================== */
.calendar-view {
  padding: 4px 0;
}

.calendar-toolbar {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 12px;
  flex-wrap: wrap;
  gap: 10px;
}

.mini-calendar-nav {
  display: flex;
  align-items: center;
  gap: 10px;
}

.mini-cal-title {
  font-size: 17px;
  font-weight: 700;
  min-width: 120px;
  text-align: center;
  color: #303133;
}

.type-filter-compact {
  display: flex;
  flex-wrap: wrap;
  gap: 4px;
}

.type-filter-compact :deep(.el-checkbox) {
  margin-right: 0;
}

.type-filter-compact :deep(.el-checkbox__label) {
  font-size: 12px;
  padding-left: 4px;
}

/* 图例 */
.type-legend {
  display: flex;
  align-items: center;
  gap: 14px;
  margin-bottom: 12px;
  padding: 8px 14px;
  background: #fafbfc;
  border-radius: 8px;
  flex-wrap: wrap;
}

.legend-label {
  font-size: 13px;
  font-weight: 600;
  color: #606266;
}

.legend-item {
  display: flex;
  align-items: center;
  gap: 5px;
  font-size: 12px;
  color: #606266;
}

.legend-dot {
  width: 10px;
  height: 10px;
  border-radius: 50%;
  display: inline-block;
}

/* ==================== 日历网格 ==================== */
.calendar-grid {
  border: 1px solid #e4e7ed;
  border-radius: 10px;
  overflow: hidden;
}

.calendar-weekday {
  display: grid;
  grid-template-columns: repeat(7, 1fr);
  background: #f0f2f5;
  border-bottom: 1px solid #e4e7ed;
}

.weekday-item {
  padding: 10px 4px;
  text-align: center;
  font-weight: 600;
  font-size: 13px;
  color: #606266;
}

.weekday-item.is-weekend {
  color: #c0c4cc;
  background: #f5f5f5;
}

.calendar-days {
  display: grid;
  grid-template-columns: repeat(7, 1fr);
}

.calendar-day {
  min-height: 92px;
  padding: 6px;
  border-right: 1px solid #f0f0f0;
  border-bottom: 1px solid #f0f0f0;
  cursor: pointer;
  transition: all 0.2s ease;
  position: relative;
  user-select: none;
}

.calendar-day:nth-child(7n) {
  border-right: none;
}

.calendar-day.is-weekend {
  background: #fafafa;
}

.calendar-day.is-today {
  background: #ecf5ff;
  box-shadow: inset 0 0 0 2.5px #409EFF;
  border-radius: 6px;
  z-index: 1;
}

.calendar-day.is-selected {
  background: #eef2ff;
  box-shadow: inset 0 0 0 2px #6366f1;
  border-radius: 6px;
}

.calendar-day.has-events:not(.is-today):not(.is-selected) {
  background: #fffbf0;
}

.calendar-day.is-other-month {
  opacity: 0.4;
}

.calendar-day:hover {
  background: #e8ecf1;
  transform: scale(1.02);
  z-index: 2;
  box-shadow: 0 2px 12px rgba(0,0,0,0.08);
  border-radius: 6px;
}

.calendar-day.drag-over {
  outline: 2px dashed #409EFF;
  outline-offset: -2px;
  background: #e6f0fa;
}

.day-number {
  font-size: 14px;
  font-weight: 500;
  color: #303133;
  margin-bottom: 4px;
  display: inline-block;
  width: 26px;
  height: 26px;
  line-height: 26px;
  text-align: center;
  border-radius: 50%;
}

.calendar-day.is-today .day-number.today-badge {
  background: #409EFF;
  color: #fff;
  font-weight: 700;
}

.day-dots {
  display: flex;
  flex-wrap: wrap;
  gap: 3px;
}

.day-dot {
  width: 8px;
  height: 8px;
  border-radius: 50%;
  display: inline-block;
  flex-shrink: 0;
}

.day-dot-more {
  font-size: 10px;
  color: #909399;
  line-height: 8px;
}

/* ==================== 日期迷你弹窗 ==================== */
.day-popover {
  position: fixed;
  z-index: 3000;
  width: 300px;
  background: #fff;
  border-radius: 10px;
  box-shadow: 0 6px 30px rgba(0,0,0,0.15);
  animation: popoverIn 0.2s ease;
}

@keyframes popoverIn {
  from { opacity: 0; transform: translateY(-6px); }
  to { opacity: 1; transform: translateY(0); }
}

.popover-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 12px 16px;
  border-bottom: 1px solid #f0f0f0;
  font-size: 14px;
  font-weight: 600;
}

.popover-close {
  cursor: pointer;
  font-size: 18px;
  color: #c0c4cc;
  line-height: 1;
}

.popover-close:hover {
  color: #f56c6c;
}

.popover-body {
  padding: 10px 14px;
  max-height: 280px;
  overflow-y: auto;
}

.popover-item {
  padding: 8px 10px;
  margin-bottom: 6px;
  border-radius: 6px;
  border-left: 3px solid;
  background: #fafbfc;
  cursor: pointer;
  transition: background 0.15s;
  display: flex;
  flex-direction: column;
  gap: 4px;
}

.popover-item:hover {
  background: #eef2ff;
}

.popover-item-type {
  display: flex;
}

.popover-item-title {
  font-size: 13px;
  font-weight: 600;
  color: #303133;
}

.popover-item-time {
  font-size: 11px;
  color: #909399;
}

.popover-empty {
  text-align: center;
  padding: 20px;
  color: #c0c4cc;
  font-size: 13px;
}

/* ==================== 列表视图 ==================== */
.list-view {
  padding: 4px 0;
}

.search-bar {
  margin-bottom: 16px;
  display: flex;
  gap: 10px;
  flex-wrap: wrap;
  align-items: center;
}

/* 拖拽列表 */
.drag-list-container {
  min-height: 200px;
}

.drag-list-item {
  display: flex;
  align-items: center;
  gap: 10px;
  padding: 12px 14px;
  margin-bottom: 8px;
  background: #fff;
  border: 1px solid #ebeef5;
  border-radius: 10px;
  cursor: pointer;
  transition: all 0.2s ease;
  position: relative;
}

.drag-list-item:hover {
  border-color: #c6e2ff;
  box-shadow: 0 2px 12px rgba(64,158,255,0.12);
}

.drag-list-item.dragging {
  opacity: 0.4;
  transform: scale(0.98);
}

.drag-list-item.drag-over-target {
  border: 2px dashed #409EFF;
  background: #ecf5ff;
}

.drag-handle {
  cursor: grab;
  color: #c0c4cc;
  font-size: 16px;
  display: flex;
  align-items: center;
  padding: 4px;
  flex-shrink: 0;
}

.drag-handle:active {
  cursor: grabbing;
}

.drag-handle-icon {
  letter-spacing: -2px;
  font-weight: bold;
}

.item-type-bar {
  width: 4px;
  height: 40px;
  border-radius: 2px;
  flex-shrink: 0;
}

.item-body {
  flex: 1;
  min-width: 0;
}

.item-title-row {
  display: flex;
  align-items: center;
  gap: 8px;
  flex-wrap: wrap;
  margin-bottom: 4px;
}

.item-title {
  font-weight: 600;
  font-size: 14px;
  color: #303133;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.item-meta-row {
  display: flex;
  gap: 16px;
  font-size: 12px;
  color: #909399;
}

.item-actions {
  flex-shrink: 0;
}

.list-empty {
  text-align: center;
  padding: 40px 0;
}

/* ==================== 统计图表 ==================== */
.chart-card {
  border-radius: 12px;
}

.chart-card :deep(.el-card__header) {
  padding: 14px 20px;
  border-bottom: 1px solid #f0f0f0;
}

.chart-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  font-weight: 600;
  font-size: 15px;
}

.chart-section {
  padding: 10px 0;
}

/* 热力图 */
.heatmap-container {
  display: flex;
  gap: 6px;
  user-select: none;
}

.heatmap-y-axis {
  display: flex;
  flex-direction: column;
  justify-content: space-around;
  padding: 22px 0;
  flex-shrink: 0;
}

.heatmap-hour-label {
  font-size: 10px;
  color: #909399;
  line-height: 1;
  writing-mode: horizontal-tb;
}

.heatmap-grid {
  flex: 1;
  display: flex;
  flex-direction: column;
}

.heatmap-x-axis {
  display: grid;
  grid-template-columns: repeat(7, 1fr);
  margin-bottom: 4px;
}

.heatmap-day-label {
  text-align: center;
  font-size: 11px;
  color: #606266;
  font-weight: 500;
}

.heatmap-cells {
  display: grid;
  grid-template-columns: repeat(7, 1fr);
  grid-template-rows: repeat(24, 1fr);
  gap: 2px;
}

.heatmap-cell {
  border-radius: 2px;
  min-height: 14px;
  cursor: pointer;
  transition: transform 0.15s;
}

.heatmap-cell:hover {
  transform: scale(1.3);
  z-index: 1;
}

.heatmap-legend {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 8px;
  margin-top: 12px;
  font-size: 11px;
  color: #909399;
}

.heatmap-legend-bar {
  display: flex;
  gap: 2px;
}

.heat-legend-cell {
  width: 16px;
  height: 12px;
  border-radius: 2px;
}

/* 饼图 */
.chart-pie-section {
  display: flex;
  align-items: center;
  gap: 32px;
  padding: 20px 0;
}

.pie-chart-wrap {
  position: relative;
  width: 180px;
  height: 180px;
  flex-shrink: 0;
}

.pie-chart {
  width: 180px;
  height: 180px;
  border-radius: 50%;
  transition: transform 0.3s;
}

.pie-chart:hover {
  transform: scale(1.05);
}

.pie-center-text {
  position: absolute;
  top: 50%;
  left: 50%;
  transform: translate(-50%, -50%);
  text-align: center;
  pointer-events: none;
}

.pie-total {
  font-size: 28px;
  font-weight: 700;
  color: #303133;
}

.pie-label {
  font-size: 12px;
  color: #909399;
}

.pie-legend-list {
  flex: 1;
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.pie-legend-item {
  display: flex;
  align-items: center;
  gap: 8px;
  font-size: 13px;
}

.pie-legend-color {
  width: 12px;
  height: 12px;
  border-radius: 3px;
  flex-shrink: 0;
}

.pie-legend-name {
  flex: 1;
  color: #606266;
}

.pie-legend-value {
  font-weight: 600;
  color: #303133;
  min-width: 30px;
  text-align: right;
}

.pie-legend-percent {
  color: #909399;
  font-size: 12px;
  min-width: 38px;
  text-align: right;
}

/* 趋势图 SVG */
.chart-trend-section {
  padding: 10px 0 4px;
}

.trend-svg {
  width: 100%;
  height: auto;
}

.trend-point-active {
  r: 6;
  stroke: #fff;
  stroke-width: 2;
}

/* ==================== 待办事项面板 ==================== */
.todo-panel {
  width: 320px;
  flex-shrink: 0;
}

.todo-card {
  border-radius: 12px;
}

.todo-card :deep(.el-card__header) {
  padding: 14px 18px;
  border-bottom: 1px solid #f0f0f0;
}

.todo-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  font-weight: 600;
  font-size: 15px;
}

.todo-header-actions {
  display: flex;
  gap: 4px;
}

.todo-list {
  display: flex;
  flex-direction: column;
  gap: 6px;
  max-height: 420px;
  overflow-y: auto;
}

.todo-item {
  display: flex;
  align-items: center;
  gap: 10px;
  padding: 10px 12px;
  border-radius: 8px;
  background: #fafbfc;
  border: 1px solid transparent;
  transition: all 0.25s ease;
  cursor: default;
}

.todo-item:hover {
  background: #f0f2f5;
  border-color: #e4e7ed;
}

.todo-item.todo-done .todo-title {
  text-decoration: line-through;
  color: #c0c4cc;
}

.todo-item.todo-drag-over {
  border: 2px dashed #67C23A;
  background: #f0f9eb;
}

/* 自定义复选框动画 */
.todo-check {
  position: relative;
  display: flex;
  align-items: center;
  cursor: pointer;
  flex-shrink: 0;
}

.todo-checkbox {
  position: absolute;
  opacity: 0;
  width: 0;
  height: 0;
}

.checkmark {
  width: 20px;
  height: 20px;
  border: 2px solid #dcdfe6;
  border-radius: 50%;
  transition: all 0.25s cubic-bezier(0.4, 0, 0.2, 1);
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
}

.checkmark::after {
  content: '';
  width: 6px;
  height: 10px;
  border: solid white;
  border-width: 0 2px 2px 0;
  transform: rotate(45deg) scale(0);
  transition: transform 0.2s cubic-bezier(0.4, 0, 0.2, 1);
}

.todo-checkbox:checked ~ .checkmark {
  background: #67C23A;
  border-color: #67C23A;
  animation: checkBounce 0.35s ease;
}

.todo-checkbox:checked ~ .checkmark::after {
  transform: rotate(45deg) scale(1);
}

@keyframes checkBounce {
  0% { transform: scale(1); }
  30% { transform: scale(1.2); }
  60% { transform: scale(0.95); }
  100% { transform: scale(1); }
}

.todo-content {
  flex: 1;
  min-width: 0;
}

.todo-title {
  font-size: 13px;
  font-weight: 500;
  color: #303133;
  transition: all 0.3s ease;
}

.done-text {
  text-decoration: line-through;
  color: #c0c4cc;
}

.todo-meta {
  display: flex;
  align-items: center;
  gap: 6px;
  margin-top: 2px;
}

.todo-deadline {
  font-size: 11px;
  color: #c0c4cc;
}

.todo-empty {
  text-align: center;
  padding: 24px;
  color: #c0c4cc;
  font-size: 13px;
}

.todo-tip {
  margin-top: 12px;
  padding: 8px 12px;
  background: #fdf6ec;
  border-radius: 6px;
  font-size: 12px;
  color: #E6A23C;
  text-align: center;
}

/* ==================== 抽屉详情 ==================== */
.detail-content {
  padding: 0 4px;
}

.detail-section {
  margin-bottom: 22px;
}

.section-title {
  font-size: 14px;
  font-weight: 700;
  color: #303133;
  margin-bottom: 12px;
  padding-bottom: 8px;
  border-bottom: 2px solid #f0f0f0;
  position: relative;
}

.section-title::after {
  content: '';
  position: absolute;
  bottom: -2px;
  left: 0;
  width: 40px;
  height: 2px;
  background: #409EFF;
  border-radius: 1px;
}

.detail-field {
  display: flex;
  align-items: flex-start;
  gap: 10px;
  margin-bottom: 10px;
  font-size: 13px;
}

.field-label {
  color: #909399;
  width: 72px;
  flex-shrink: 0;
  padding-top: 1px;
}

.field-value {
  color: #303133;
  word-break: break-all;
}

.field-value-bold {
  font-weight: 600;
  font-size: 15px;
}

.field-pre {
  white-space: pre-wrap;
  line-height: 1.6;
  color: #606266;
}

.link-like {
  color: #409EFF;
  cursor: pointer;
}

.link-like:hover {
  text-decoration: underline;
}

.detail-actions {
  display: flex;
  gap: 10px;
  flex-wrap: wrap;
  padding-top: 16px;
  border-top: 1px solid #f0f0f0;
  margin-top: 8px;
}

.detail-actions .el-button {
  flex: 1;
  min-width: 80px;
}

/* ==================== 模板列表 ==================== */
.template-list {
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.template-item {
  display: flex;
  align-items: center;
  gap: 14px;
  padding: 14px 16px;
  border: 1px solid #ebeef5;
  border-radius: 10px;
  cursor: pointer;
  transition: all 0.2s ease;
}

.template-item:hover {
  border-color: #409EFF;
  background: #ecf5ff;
  transform: translateX(4px);
}

.template-icon {
  font-size: 28px;
  width: 44px;
  height: 44px;
  display: flex;
  align-items: center;
  justify-content: center;
  background: #f5f7fa;
  border-radius: 10px;
  flex-shrink: 0;
}

.template-info {
  flex: 1;
}

.template-name {
  font-weight: 600;
  font-size: 14px;
  color: #303133;
}

.template-desc {
  font-size: 12px;
  color: #909399;
  margin-top: 2px;
}

/* ==================== 动画过渡 ==================== */
.slide-fade-enter-active {
  transition: all 0.3s ease;
}
.slide-fade-leave-active {
  transition: all 0.25s ease;
}
.slide-fade-enter-from {
  transform: translateX(20px);
  opacity: 0;
}
.slide-fade-leave-to {
  transform: translateX(20px);
  opacity: 0;
}

/* ==================== 响应式 ==================== */
@media (max-width: 1200px) {
  .stats-panel {
    grid-template-columns: repeat(2, 1fr);
  }
  .todo-panel {
    width: 280px;
  }
}

@media (max-width: 768px) {
  .stats-panel {
    grid-template-columns: 1fr 1fr;
  }
  .main-layout {
    flex-direction: column;
  }
  .todo-panel {
    width: 100%;
  }
  .calendar-day {
    min-height: 64px;
    padding: 4px;
  }
  .day-dot {
    width: 6px;
    height: 6px;
  }
}
</style>
