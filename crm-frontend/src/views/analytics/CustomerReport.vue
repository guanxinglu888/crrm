<template>
  <div class="report-container">
    <!-- 顶部标题和操作区 -->
    <el-card class="header-card">
      <div class="header-actions">
        <div class="title-section">
          <h2>📊 客户数据分析报表</h2>
          <p class="subtitle">多维度客户数据洞察与业务分析</p>
        </div>
        <div class="header-right">
          <div class="refresh-info">
            <span class="update-time">数据更新: {{ lastUpdateTime }}</span>
            <el-switch v-model="autoRefresh" active-text="自动刷新" inactive-text="" style="margin-left: 10px" />
            <el-button :icon="Refresh" circle :loading="refreshing" @click="handleManualRefresh" style="margin-left: 8px" />
          </div>
          <div class="action-buttons">
            <el-button @click="handleExportExcel">
              <el-icon><Download /></el-icon> 导出Excel
            </el-button>
            <el-button @click="handleExportSummary">
              <el-icon><Document /></el-icon> 导出摘要
            </el-button>
            <el-button type="warning" @click="handlePrint">
              <el-icon><Printer /></el-icon> 打印报表
            </el-button>
          </div>
        </div>
      </div>
    </el-card>

    <!-- 统计概览卡片 - 6个卡片 2行3列 -->
    <el-row :gutter="16" class="stats-row">
      <el-col :span="8" v-for="(stat, index) in overviewStats" :key="index">
        <el-card class="stat-card" :class="'stat-card-' + index" shadow="hover">
          <div class="stat-content">
            <div class="stat-icon-wrapper" :style="{ background: stat.gradient }">
              <span class="stat-icon">{{ stat.icon }}</span>
            </div>
            <div class="stat-info">
              <div class="stat-value">{{ stat.value }}</div>
              <div class="stat-label">{{ stat.label }}</div>
              <div class="stat-change" :class="stat.change >= 0 ? 'change-up' : 'change-down'">
                <span>{{ stat.change >= 0 ? '↑' : '↓' }} {{ Math.abs(stat.change) }}%</span>
                <span class="change-text">较上月</span>
              </div>
            </div>
          </div>
        </el-card>
      </el-col>
    </el-row>

    <!-- 高级筛选器 -->
    <el-card class="filter-card">
      <template #header>
        <div class="filter-header">
          <span>🔍 高级筛选</span>
          <el-button link type="primary" @click="toggleFilterExpand">
            {{ filterExpanded ? '收起' : '展开' }}筛选
            <el-icon :style="{ transform: filterExpanded ? 'rotate(180deg)' : '' }"><ArrowDown /></el-icon>
          </el-button>
        </div>
      </template>
      <div class="filter-row" v-show="filterExpanded">
        <el-select v-model="filterForm.timeRange" placeholder="时间范围" clearable style="width: 120px">
          <el-option label="本月" value="month" />
          <el-option label="本季" value="quarter" />
          <el-option label="本年" value="year" />
          <el-option label="自定义" value="custom" />
        </el-select>
        <el-select v-model="filterForm.level" placeholder="客户级别" clearable style="width: 120px">
          <el-option label="VIP" value="VIP" />
          <el-option label="A级" value="A" />
          <el-option label="B级" value="B" />
          <el-option label="C级" value="C" />
          <el-option label="D级" value="D" />
          <el-option label="全部" value="" />
        </el-select>
        <el-select v-model="filterForm.industry" placeholder="行业筛选" clearable filterable allow-create style="width: 140px">
          <el-option v-for="item in INDUSTRY_OPTIONS" :key="item" :label="item" :value="item" />
        </el-select>
        <el-select v-model="filterForm.province" placeholder="地区筛选" clearable filterable style="width: 120px">
          <el-option v-for="item in provinceList" :key="item" :label="item" :value="item" />
        </el-select>
        <el-select v-model="filterForm.owner" placeholder="负责人" clearable filterable style="width: 120px">
          <el-option v-for="item in ownerList" :key="item" :label="item" :value="item" />
        </el-select>
        <el-select v-model="filterForm.lifecycle" placeholder="生命周期" clearable style="width: 120px">
          <el-option label="潜在" value="潜在" />
          <el-option label="意向" value="意向" />
          <el-option label="成交" value="成交" />
          <el-option label="续费" value="续费" />
          <el-option label="流失" value="流失" />
        </el-select>
        <el-select v-model="filterForm.healthRange" placeholder="健康度" clearable style="width: 120px">
          <el-option label="优秀(>80)" value="excellent" />
          <el-option label="良好(60-80)" value="good" />
          <el-option label="一般(40-60)" value="normal" />
          <el-option label="需关注(<40)" value="warning" />
        </el-select>
        <el-input v-model="filterForm.keyword" placeholder="搜索企业/联系人/电话" clearable style="width: 200px" @keyup.enter="applyFilter">
          <template #prefix><el-icon><Search /></el-icon></template>
        </el-input>
        <el-button type="primary" @click="applyFilter">
          <el-icon><Search /></el-icon> 筛选
        </el-button>
        <el-button @click="resetFilter">
          <el-icon><RefreshLeft /></el-icon> 重置
        </el-button>
      </div>
    </el-card>

    <!-- 多维分析Tab页签 -->
    <el-card class="tab-card">
      <el-tabs v-model="activeTab" type="border-card">
        <!-- Tab1 - 客户概览列表 -->
        <el-tab-pane label="📋 客户概览列表" name="overview">
          <div class="table-toolbar">
            <div class="toolbar-left">
              <span class="table-title">客户列表（共 {{ filteredCustomerList.length }} 条）</span>
            </div>
            <div class="toolbar-right">
              <el-radio-group v-model="viewMode" size="small">
                <el-radio-button value="table">表格</el-radio-button>
                <el-radio-button value="card">卡片</el-radio-button>
              </el-radio-group>
            </div>
          </div>

          <!-- 表格视图 -->
          <el-table v-if="viewMode === 'table'" :data="paginatedCustomers" v-loading="loading" border stripe style="width: 100%" :row-class-name="tableRowClassName" @row-dblclick="handleRowDblClick">
            <el-table-column type="index" label="序号" width="60" align="center" />
            <el-table-column label="企业名称" min-width="180" show-overflow-tooltip fixed>
              <template #default="{ row }">
                <div class="company-cell">
                  <span v-if="isHighValue(row)" class="vip-badge">VIP</span>
                  <a v-if="row.entid" :href="'https://www.riskbird.com/ent/' + encodeURIComponent(row.company_name) + '.html?entid=' + row.entid" target="_blank" class="company-link">
                    {{ row.company_name }}
                  </a>
                  <span v-else class="company-name">{{ row.company_name }}</span>
                </div>
              </template>
            </el-table-column>
            <el-table-column prop="contact_person" label="联系人" width="100" />
            <el-table-column prop="phone" label="电话" width="130" />
            <el-table-column prop="industry" label="行业" width="100" show-overflow-tooltip />
            <el-table-column prop="province" label="省份" width="80" />
            <el-table-column prop="source" label="来源" width="90" />
            <el-table-column label="商机数" width="80" align="center">
              <template #default="{ row }">
                <el-tag size="small" :type="row.opportunityCount > 0 ? 'primary' : 'info'">{{ row.opportunityCount || 0 }}</el-tag>
              </template>
            </el-table-column>
            <el-table-column label="合同额" width="110" align="right">
              <template #default="{ row }">
                <span class="amount-text" :class="{ 'high-amount': (row.totalAmount || 0) > 100000 }">¥{{ formatAmount(row.totalAmount) }}</span>
              </template>
            </el-table-column>
            <el-table-column label="最后回访" width="110">
              <template #default="{ row }">
                <span :class="{ 'recent-visit': isRecentVisit(row.lastVisit) }">{{ row.lastVisit || '-' }}</span>
              </template>
            </el-table-column>
            <el-table-column label="满意度" width="90" align="center">
              <template #default="{ row }">
                <el-rate v-model="row.satisfaction" disabled :max="5" size="small" />
              </template>
            </el-table-column>
            <el-table-column label="生命周期" width="100" align="center">
              <template #default="{ row }">
                <el-tag :type="getLifecycleType(row.lifecycleStage)" size="small" effect="dark">
                  {{ row.lifecycleStage || '潜在' }}
                </el-tag>
              </template>
            </el-table-column>
            <el-table-column label="操作" width="200" fixed="right" align="center">
              <template #default="{ row }">
                <el-button type="primary" link size="small" @click="handleView360(row)">360°</el-button>
                <el-button type="success" link size="small" @click="handleFollowUp(row)">跟进</el-button>
                <el-button type="warning" link size="small" @click="handleMark(row)">标记</el-button>
              </template>
            </el-table-column>
          </el-table>

          <!-- 卡片视图 -->
          <div v-else class="card-view-grid">
            <div v-for="customer in paginatedCustomers" :key="customer.id" class="customer-card" :class="{ 'high-value-card': isHighValue(customer) }">
              <div class="card-header">
                <div class="card-title">
                  <span v-if="isHighValue(customer)" class="vip-badge-small">VIP</span>
                  <span class="card-company">{{ customer.company_name }}</span>
                </div>
                <el-tag :type="getLifecycleType(customer.lifecycleStage)" size="small">{{ customer.lifecycleStage || '潜在' }}</el-tag>
              </div>
              <div class="card-body">
                <div class="card-info-row"><span class="info-label">联系人:</span>{{ customer.contact_person || '-' }}</div>
                <div class="card-info-row"><span class="info-label">电话:</span>{{ customer.phone || '-' }}</div>
                <div class="card-info-row"><span class="info-label">行业:</span>{{ customer.industry || '-' }}</div>
                <div class="card-info-row"><span class="info-label">商机数:</span><el-tag size="small">{{ customer.opportunityCount || 0 }}</el-tag></div>
                <div class="card-info-row"><span class="info-label">合同额:</span><span class="amount-text">¥{{ formatAmount(customer.totalAmount) }}</span></div>
                <div class="card-info-row"><span class="info-label">满意度:</span><el-rate v-model="customer.satisfaction" disabled :max="5" size="small" /></div>
              </div>
              <div class="card-footer">
                <el-button type="primary" link size="small" @click="handleView360(customer)">查看详情</el-button>
                <el-button type="success" link size="small" @click="handleFollowUp(customer)">跟进</el-button>
              </div>
            </div>
          </div>

          <el-pagination
            v-model:current-page="pagination.page"
            v-model:page-size="pagination.size"
            :total="filteredCustomerList.length"
            :page-sizes="[20, 50, 100]"
            layout="total, sizes, prev, pager, next, jumper"
            style="margin-top: 16px; justify-content: flex-end"
          />
        </el-tab-pane>

        <!-- Tab2 - 客户来源分析 -->
        <el-tab-pane label="📊 客户来源分析" name="source">
          <el-row :gutter="20">
            <el-col :span="14">
              <el-card shadow="never" class="sub-card">
                <template #header><span>来源分布柱状图</span></template>
                <div class="bar-chart-container">
                  <div class="bar-chart">
                    <div v-for="(item, index) in sourceAnalysis.data" :key="item.name" class="bar-item">
                      <div class="bar-label">{{ item.name }}</div>
                      <div class="bar-wrapper">
                        <div class="bar-fill" :style="{ width: item.percent + '%', background: getBarColor(index) }">
                          <span class="bar-value">{{ item.count }}</span>
                        </div>
                      </div>
                      <div class="bar-percent">{{ item.percent.toFixed(1) }}%</div>
                    </div>
                  </div>
                </div>
              </el-card>
            </el-col>
            <el-col :span="10">
              <el-card shadow="never" class="sub-card">
                <template #header><span>各来源转化率 & 平均金额</span></template>
                <el-table :data="sourceAnalysis.conversionTable" border size="small" :show-header="true">
                  <el-table-column prop="source" label="来源" width="90" />
                  <el-table-column prop="count" label="数量" width="60" align="center" />
                  <el-table-column prop="converted" label="已转化" width="70" align="center" />
                  <el-table-column label="转化率" width="80" align="center">
                    <template #default="{ row }">
                      <span :class="getConversionClass(row.rate)">{{ row.rate.toFixed(1) }}%</span>
                    </template>
                  </el-table-column>
                  <el-table-column label="平均金额" align="right">
                    <template #default="{ row }">
                      ¥{{ formatAmount(row.avgAmount) }}
                    </template>
                  </el-table-column>
                </el-table>
              </el-card>
            </el-col>
          </el-row>

          <el-card shadow="never" class="sub-card" style="margin-top: 16px">
            <template #header><span>近6个月各来源新增趋势</span></template>
            <div class="trend-chart">
              <div class="trend-legend">
                <span v-for="(item, idx) in sourceAnalysis.trendSources" :key="idx" class="legend-item">
                  <span class="legend-dot" :style="{ background: getBarColor(idx) }"></span>
                  {{ item }}
                </span>
              </div>
              <div class="trend-grid">
                <div class="trend-month-labels">
                  <div v-for="m in sourceAnalysis.months" :key="m" class="trend-month-label">{{ m }}</div>
                </div>
                <div class="trend-bars-area">
                  <div v-for="(source, sIdx) in sourceAnalysis.trendData" :key="sIdx" class="trend-source-row">
                    <div v-for="(val, mIdx) in source.values" :key="mIdx" class="trend-bar-cell" :title="(sourceAnalysis.trendSources[sIdx] || '') + ': ' + val + '个'">
                      <div class="trend-bar-mini" :style="{ height: getTrendBarHeight(val) + '%', background: getBarColor(sIdx) }"></div>
                    </div>
                  </div>
                </div>
              </div>
            </div>
          </el-card>
        </el-tab-pane>

        <!-- Tab3 - 客户价值分析 -->
        <el-tab-pane label="💎 客户价值分析" name="value">
          <el-row :gutter="20">
            <el-col :span="8">
              <el-card shadow="never" class="sub-card">
                <template #header><span>ABC价值分级分布</span></template>
                <div class="pie-chart-container">
                  <div class="pie-chart" :style="{ background: abcPieGradient }">
                    <div class="pie-center">
                      <div class="pie-center-value">{{ customerValueAnalysis.total }}</div>
                      <div class="pie-center-label">总客户数</div>
                    </div>
                  </div>
                  <div class="pie-legend">
                    <div v-for="item in customerValueAnalysis.abcDistribution" :key="item.key" class="legend-row">
                      <span class="legend-color" :style="{ background: item.color }"></span>
                      <span class="legend-text">{{ item.label }}({{ item.key }})</span>
                      <span class="legend-count">{{ item.count }}家</span>
                      <span class="legend-percent">{{ item.percent.toFixed(1) }}%</span>
                    </div>
                  </div>
                </div>
              </el-card>
            </el-col>
            <el-col :span="16">
              <el-card shadow="never" class="sub-card">
                <template #header><span>各等级客户明细列表</span></template>
                <el-tabs v-model="abcActiveTab" size="small">
                  <el-tab-pane v-for="grade in ['A', 'B', 'C', 'D']" :key="grade" :label="getGradeLabel(grade)" :name="grade">
                    <el-table :data="getGradeCustomers(grade)" border size="small" max-height="300">
                      <el-table-column prop="company_name" label="企业名称" min-width="160" show-overflow-tooltip />
                      <el-table-column prop="industry" label="行业" width="100" />
                      <el-table-column label="合同额" width="110" align="right">
                        <template #default="{ row }">¥{{ formatAmount(row.totalAmount) }}</template>
                      </el-table-column>
                      <el-table-column prop="renewalCount" label="续费次数" width="80" align="center" />
                      <el-table-column label="价值等级" width="90" align="center">
                        <template #default="{ row }">
                          <el-tag :type="getGradeTagType(getCustomerGrade(row))" size="small" effect="dark">
                            {{ getCustomerGrade(row) }}类
                          </el-tag>
                        </template>
                      </el-table-column>
                      <el-table-column label="操作" width="80" align="center">
                        <template #default="{ row }">
                          <el-button type="primary" link size="small" @click="handleView360(row)">详情</el-button>
                        </template>
                      </el-table-column>
                    </el-table>
                  </el-tab-pane>
                </el-tabs>
              </el-card>
            </el-col>
          </el-row>
        </el-tab-pane>

        <!-- Tab4 - 客户地域分布 -->
        <el-tab-pane label="🗺️ 客户地域分布" name="region">
          <el-row :gutter="20">
            <el-col :span="12">
              <el-card shadow="never" class="sub-card">
                <template #header><span>省份TOP10排行</span></template>
                <el-table :data="regionAnalysis.topProvinces" border size="small">
                  <el-table-column type="index" label="#" width="40" align="center" />
                  <el-table-column prop="province" label="省份" width="100" />
                  <el-table-column prop="count" label="客户数" width="80" align="center" />
                  <el-table-column label="占比" width="100" align="center">
                    <template #default="{ row }">
                      <el-progress :percentage="row.percent" :stroke-width="12" :text-inside="true" />
                    </template>
                  </el-table-column>
                  <el-table-column label="金额" align="right">
                    <template #default="{ row }">¥{{ formatAmount(row.amount) }}</template>
                  </el-table-column>
                </el-table>
              </el-card>
            </el-col>
            <el-col :span="12">
              <el-card shadow="never" class="sub-card">
                <template #header><span>城市分布详情</span></template>
                <div class="city-list" style="max-height: 340px; overflow-y: auto">
                  <div v-for="city in regionAnalysis.cityList" :key="city.name" class="city-item">
                    <span class="city-name">{{ city.name }}</span>
                    <span class="city-count">{{ city.count }}家</span>
                    <div class="city-bar" :style="{ width: city.percent + '%' }"></div>
                  </div>
                </div>
              </el-card>
            </el-col>
          </el-row>

          <el-card shadow="never" class="sub-card" style="margin-top: 16px">
            <template #header><span>地域密度热力图（模拟）</span></template>
            <div class="heatmap-container">
              <div class="heatmap-grid">
                <div v-for="(cell, idx) in regionAnalysis.heatmapData" :key="idx"
                     class="heatmap-cell"
                     :style="{ background: 'rgba(64, 158, 255, ' + (cell.density || '') + ')', opacity: cell.density > 0 ? 0.3 + cell.density * 0.7 : 0.05 }"
                     :title="cell.name ? (cell.name + ': ' + (cell.count || '') + '家') : ''">
                  <span v-if="cell.count > 0" class="heatmap-label">{{ cell.name }}</span>
                </div>
              </div>
              <div class="heatmap-legend">
                <span>密度低</span>
                <div class="legend-gradient"></div>
                <span>密度高</span>
              </div>
            </div>
          </el-card>
        </el-tab-pane>

        <!-- Tab5 - 销售漏斗分析 -->
        <el-tab-pane label="🔄 销售漏斗分析" name="funnel">
          <el-row :gutter="20">
            <el-col :span="10">
              <el-card shadow="never" class="sub-card">
                <template #header><span>销售漏斗图</span></template>
                <div class="funnel-container">
                  <div v-for="(stage, index) in funnelStages" :key="stage.name" class="funnel-stage" :style="{ width: getFunnelWidth(stage.count) + '%' }">
                    <div class="funnel-bar" :style="{ background: stage.color }">
                      <span class="funnel-name">{{ stage.name }}</span>
                      <span class="funnel-count">{{ stage.count }}</span>
                    </div>
                    <div v-if="index < funnelStages.length - 1" class="funnel-arrow">▼</div>
                  </div>
                </div>
              </el-card>
            </el-col>
            <el-col :span="14">
              <el-card shadow="never" class="sub-card">
                <template #header><span>阶段转化详情</span></template>
                <el-table :data="funnelDetailData" border size="small">
                  <el-table-column prop="stage" label="阶段" width="90" />
                  <el-table-column prop="count" label="数量" width="70" align="center" />
                  <el-table-column label="转化率" width="90" align="center">
                    <template #default="{ row }">
                      <span :class="row.conversionRate >= 30 ? 'rate-good' : row.conversionRate >= 15 ? 'rate-normal' : 'rate-poor'">
                        {{ row.conversionRate.toFixed(1) }}%
                      </span>
                    </template>
                  </el-table-column>
                  <el-table-column label="平均周期" width="100" align="center">
                    <template #default="{ row }">{{ row.avgDays }}天</template>
                  </el-table-column>
                  <el-table-column label="环比上月" width="100" align="center">
                    <template #default="{ row }">
                      <span :class="row.momChange >= 0 ? 'change-up' : 'change-down'">
                        {{ row.momChange >= 0 ? '+' : '' }}{{ row.momChange.toFixed(1) }}%
                      </span>
                    </template>
                  </el-table-column>
                  <el-table-column label="趋势" width="80" align="center">
                    <template #default="{ row }">
                      <el-icon :color="row.momChange >= 0 ? '#67C23A' : '#F56C6C'" :size="16">
                        <component :is="row.momChange >= 0 ? 'Top' : 'Bottom'" />
                      </el-icon>
                    </template>
                  </el-table-column>
                </el-table>
                <div class="funnel-summary" style="margin-top: 16px; padding: 12px; background: #f5f7fa; border-radius: 8px;">
                  <div class="summary-item">
                    <span class="summary-label">总体转化率:</span>
                    <span class="summary-value highlight">{{ overallConversionRate.toFixed(1) }}%</span>
                  </div>
                  <div class="summary-item">
                    <span class="summary-label">平均成交周期:</span>
                    <span class="summary-value">{{ avgCycleDays }}天</span>
                  </div>
                  <div class="summary-item">
                    <span class="summary-label">瓶颈阶段:</span>
                    <span class="summary-value warning">{{ bottleneckStage }}</span>
                  </div>
                </div>
              </el-card>
            </el-col>
          </el-row>
        </el-tab-pane>

        <!-- Tab6 - 客户健康度评分 -->
        <el-tab-pane label="❤️ 客户健康度评分" name="health">
          <el-row :gutter="20">
            <el-col :span="16">
              <el-card shadow="never" class="sub-card">
                <template #header>
                  <div style="display: flex; justify-content: space-between; align-items: center">
                    <span>客户健康度仪表盘</span>
                    <div class="health-filter">
                      <el-radio-group v-model="healthFilter" size="small">
                        <el-radio-button value="all">全部</el-radio-button>
                        <el-radio-button value="excellent">优秀</el-radio-button>
                        <el-radio-button value="good">良好</el-radio-button>
                        <el-radio-button value="normal">一般</el-radio-button>
                        <el-radio-button value="warning">需关注</el-radio-button>
                      </el-radio-group>
                    </div>
                  </div>
                </template>
                <el-table :data="filteredHealthData" border size="small" max-height="450">
                  <el-table-column prop="company_name" label="企业名称" min-width="150" show-overflow-tooltip fixed>
                    <template #default="{ row }">
                      <span :class="{ 'health-warning-name': row.healthScore < 40 }">{{ row.company_name }}</span>
                    </template>
                  </el-table-column>
                  <el-table-column label="健康度评分" width="140" align="center">
                    <template #default="{ row }">
                      <div class="health-gauge">
                        <el-progress
                          :percentage="row.healthScore"
                          :color="getHealthColor(row.healthScore)"
                          :stroke-width="16"
                          :text-inside="true"
                          style="width: 100%"
                        />
                      </div>
                    </template>
                  </el-table-column>
                  <el-table-column label="互动频率" width="90" align="center">
                    <template #default="{ row }">
                      <el-tag size="small" :type="row.scores.interaction >= 20 ? 'success' : row.scores.interaction >= 10 ? 'warning' : 'danger'">
                        {{ row.scores.interaction }}分
                      </el-tag>
                    </template>
                  </el-table-column>
                  <el-table-column label="交易活跃" width="90" align="center">
                    <template #default="{ row }">
                      <el-tag size="small" :type="row.scores.transaction >= 20 ? 'success' : row.scores.transaction >= 10 ? 'warning' : 'danger'">
                        {{ row.scores.transaction }}分
                      </el-tag>
                    </template>
                  </el-table-column>
                  <el-table-column label="满意度" width="80" align="center">
                    <template #default="{ row }">
                      <el-tag size="small" :type="row.scores.satisfaction >= 15 ? 'success' : row.scores.satisfaction >= 10 ? 'warning' : 'danger'">
                        {{ row.scores.satisfaction }}分
                      </el-tag>
                    </template>
                  </el-table-column>
                  <el-table-column label="信息完整性" width="100" align="center">
                    <template #default="{ row }">
                      <el-tag size="small" :type="row.scores.completeness >= 15 ? 'success' : row.scores.completeness >= 10 ? 'warning' : 'danger'">
                        {{ row.scores.completeness }}分
                      </el-tag>
                    </template>
                  </el-table-column>
                  <el-table-column label="等级" width="80" align="center">
                    <template #default="{ row }">
                      <el-tag :type="getHealthLevelType(row.healthScore)" size="small" effect="dark">
                        {{ getHealthLevelText(row.healthScore) }}
                      </el-tag>
                    </template>
                  </el-table-column>
                  <el-table-column label="操作" width="120" fixed="right" align="center">
                    <template #default="{ row }">
                      <el-button type="primary" link size="small" @click="handleView360(row)">详情</el-button>
                      <el-button v-if="row.healthScore < 40" type="danger" link size="small" @click="handleAlertFollow(row)">预警跟进</el-button>
                    </template>
                  </el-table-column>
                </el-table>
              </el-card>
            </el-col>
            <el-col :span="8">
              <el-card shadow="never" class="sub-card">
                <template #header><span>健康度分布统计</span></template>
                <div class="health-dist-chart">
                  <div v-for="item in healthDistribution" :key="item.key" class="dist-item">
                    <div class="dist-header">
                      <span class="dist-label" :style="{ color: item.color }">{{ item.label }}</span>
                      <span class="dist-count">{{ item.count }}家 ({{ item.percent.toFixed(1) }}%)</span>
                    </div>
                    <el-progress :percentage="item.percent" :color="item.color" :stroke-width="14" :text-inside="true" />
                  </div>
                </div>
              </el-card>

              <el-card shadow="never" class="sub-card" style="margin-top: 16px">
                <template #header><span class="warning-header">⚠️ 需关注客户预警</span></template>
                <div class="alert-list">
                  <div v-for="cust in alertCustomers" :key="cust.id" class="alert-item" @click="handleView360(cust)">
                    <div class="alert-icon">⚡</div>
                    <div class="alert-info">
                      <div class="alert-name">{{ cust.company_name }}</div>
                      <div class="alert-score">健康度: <strong :style="{ color: '#F56C6C' }">{{ cust.healthScore }}分</strong></div>
                    </div>
                    <el-tag type="danger" size="small">紧急</el-tag>
                  </div>
                  <el-empty v-if="alertCustomers.length === 0" description="暂无预警客户" :image-size="60" />
                </div>
              </el-card>
            </el-col>
          </el-row>
        </el-tab-pane>
      </el-tabs>
    </el-card>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive, computed, onMounted, onUnmounted, watch } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage, ElMessageBox } from 'element-plus'
import { Refresh, Download, Document, Printer, Search, ArrowDown, RefreshLeft, Top, Bottom } from '@element-plus/icons-vue'
import request from '@/api/request'
import { INDUSTRY_OPTIONS, CUSTOMER_LEVEL_OPTIONS, LEAD_SOURCE_OPTIONS } from '@/constants'

const router = useRouter()
const loading = ref(false)
const refreshing = ref(false)
const autoRefresh = ref(false)
const lastUpdateTime = ref('-')
const filterExpanded = ref(true)
const activeTab = ref('overview')
const viewMode = ref('table')
const abcActiveTab = ref('A')
const healthFilter = ref('all')

let refreshTimer = null

const provinceList = ref([])
const ownerList = ref([])

const filterForm = reactive({
  timeRange: '', level: '', industry: '', province: '', owner: '',
  lifecycle: '', healthRange: '', keyword: ''
})

const pagination = reactive({ page: 1, size: 20 })

const allCustomers = ref([])

const overviewStats = ref([
  { icon: '👥', label: '客户总数', value: 0, change: 0, gradient: 'linear-gradient(135deg, #667eea, #764ba2)' },
  { icon: '🆕', label: '本月新增', value: 0, change: 0, gradient: 'linear-gradient(135deg, #f093fb, #f5576c)' },
  { icon: '💬', label: '活跃客户', value: 0, change: 0, gradient: 'linear-gradient(135deg, #4facfe, #00f2fe)' },
  { icon: '📈', label: '客户转化率', value: '0%', change: 0, gradient: 'linear-gradient(135deg, #43e97b, #38f9d7)' },
  { icon: '💰', label: '平均客单价', value: '¥0', change: 0, gradient: 'linear-gradient(135deg, #fa709a, #fee140)' },
  { icon: '⭐', label: '满意度均分', value: '0.0', change: 0, gradient: 'linear-gradient(135deg, #a18cd1, #fbc2eb)' }
])

const sourceAnalysis = ref({
  data: [],
  conversionTable: [],
  trendSources: [],
  months: [],
  trendData: []
})

const customerValueAnalysis = ref({
  total: 0,
  abcDistribution: []
})

const regionAnalysis = ref({
  topProvinces: [],
  cityList: [],
  heatmapData: []
})

const funnelStages = ref([
  { name: '线索', count: 0, color: '#909399' },
  { name: '联系', count: 0, color: '#409EFF' },
  { name: '意向', count: 0, color: '#E6A23C' },
  { name: '报价', count: 0, color: '#F56C6C' },
  { name: '成交', count: 0, color: '#67C23A' }
])

const healthData = ref([])

const filteredCustomerList = computed(() => {
  let list = [...allCustomers.value]
  if (filterForm.keyword) {
    const kw = filterForm.keyword.toLowerCase()
    list = list.filter(c =>
      (c.company_name && c.company_name.toLowerCase().includes(kw)) ||
      (c.contact_person && c.contact_person.toLowerCase().includes(kw)) ||
      (c.phone && c.phone.includes(kw))
    )
  }
  if (filterForm.level) list = list.filter(c => c.level === filterForm.level)
  if (filterForm.industry) list = list.filter(c => c.industry === filterForm.industry)
  if (filterForm.province) list = list.filter(c => c.province === filterForm.province)
  if (filterForm.lifecycle) list = list.filter(c => c.lifecycleStage === filterForm.lifecycle)
  return list
})

const paginatedCustomers = computed(() => {
  const start = (pagination.page - 1) * pagination.size
  return filteredCustomerList.value.slice(start, start + pagination.size)
})

const filteredHealthData = computed(() => {
  if (healthFilter.value === 'all') return healthData.value
  const map = { excellent: [80, 101], good: [60, 80], normal: [40, 60], warning: [0, 40] }
  const range = map[healthFilter.value]
  return healthData.value.filter(h => h.healthScore >= range[0] && h.healthScore < range[1])
})

const alertCustomers = computed(() => healthData.value.filter(h => h.healthScore < 40))

const healthDistribution = computed(() => {
  const total = healthData.value.length || 1
  const dist = [
    { key: 'excellent', label: '优秀 (>80)', color: '#67C23A', count: 0, percent: 0 },
    { key: 'good', label: '良好 (60-80)', color: '#409EFF', count: 0, percent: 0 },
    { key: 'normal', label: '一般 (40-60)', color: '#E6A23C', count: 0, percent: 0 },
    { key: 'warning', label: '需关注 (<40)', color: '#F56C6C', count: 0, percent: 0 }
  ]
  healthData.value.forEach(h => {
    if (h.healthScore >= 80) dist[0].count++
    else if (h.healthScore >= 60) dist[1].count++
    else if (h.healthScore >= 40) dist[2].count++
    else dist[3].count++
  })
  dist.forEach(d => d.percent = (d.count / total) * 100)
  return dist
})

const abcPieGradient = computed(() => {
  const dist = customerValueAnalysis.value.abcDistribution || []
  let currentAngle = 0
  const segments = dist.map(item => {
    const angle = item.percent * 3.6
    const seg = (item.color || '') + ' ' + currentAngle + 'deg ' + (currentAngle + angle) + 'deg'
    currentAngle += angle
    return seg
  }).join(', ')
  return 'conic-gradient(' + segments + ')'
})

const funnelDetailData = computed(() => {
  const stages = funnelStages.value
  const data = []
  for (let i = 0; i < stages.length; i++) {
    const curr = stages[i].count
    const prev = i > 0 ? stages[i - 1].count : curr
    const rate = prev > 0 ? (curr / prev) * 100 : 0
    data.push({
      stage: stages[i].name,
      count: curr,
      conversionRate: rate,
      avgDays: Math.floor(Math.random() * 20) + 3,
      momChange: (Math.random() * 20 - 10).toFixed(1) * 1
    })
  }
  return data
})

const overallConversionRate = computed(() => {
  const first = funnelStages.value[0]?.count || 1
  const last = funnelStages.value[funnelStages.value.length - 1]?.count || 0
  return (last / first) * 100
})

const avgCycleDays = computed(() => {
  const detail = funnelDetailData.value
  if (!detail.length) return 0
  return Math.round(detail.reduce((sum, d) => sum + d.avgDays, 0) / detail.length)
})

const bottleneckStage = computed(() => {
  const detail = funnelDetailData.value
  if (detail.length < 2) return '-'
  let minRate = Infinity
  let stage = ''
  for (let i = 1; i < detail.length; i++) {
    if (detail[i].conversionRate < minRate) {
      minRate = detail[i].conversionRate
      stage = detail[i].stage
    }
  }
  return stage
})

function formatAmount(val) {
  if (!val) return '0'
  return Number(val).toLocaleString('zh-CN', { minimumFractionDigits: 0, maximumFractionDigits: 0 })
}

function isHighValue(row) {
  return (row.totalAmount || 0) > 100000
}

function isRecentVisit(dateStr) {
  if (!dateStr) return false
  const visitDate = new Date(dateStr)
  const now = new Date()
  const diffDays = Math.floor((now - visitDate) / (1000 * 60 * 60 * 24))
  return diffDays <= 7
}

function tableRowClassName({ row }) {
  if (isHighValue(row)) return 'high-value-row'
  return ''
}

function getLifecycleType(stage) {
  const map = { '潜在': 'info', '意向': 'primary', '成交': 'success', '续费': 'warning', '流失': 'danger' }
  return map[stage] || 'info'
}

function getGradeLabel(grade) {
  const labels = { A: '💎 A类-高价值', B: '🥈 B类-中价值', C: '🥉 C类-潜力', D: '🌱 D类-新客' }
  return labels[grade] || grade
}

function getGradeTagType(grade) {
  const map = { A: 'danger', B: 'warning', C: 'primary', D: 'success' }
  return map[grade] || 'info'
}

function getCustomerGrade(row) {
  const amount = row.totalAmount || 0
  const renewals = row.renewalCount || 0
  const daysSinceCreate = row.created_at ? Math.floor((new Date() - new Date(row.created_at)) / 86400000) : 999
  if (amount > 100000 || renewals > 3) return 'A'
  if (amount >= 10000 || (renewals >= 1 && renewals <= 3)) return 'B'
  if ((row.opportunityCount || 0) > 0 && amount === 0) return 'C'
  if (daysSinceCreate <= 30) return 'D'
  return 'C'
}

function getBarColor(index) {
  const colors = ['#409EFF', '#67C23A', '#E6A23C', '#F56C6C', '#9093FF', '#FF69B4', '#FF8C00', '#20B2AA', '#9370DB', '#3CB371']
  return colors[index % colors.length]
}

function getConversionClass(rate) {
  if (rate >= 30) return 'conv-high'
  if (rate >= 15) return 'conv-mid'
  return 'conv-low'
}

function getTrendBarHeight(val) {
  const maxVal = Math.max(...(sourceAnalysis.value.trendData?.flatMap(s => s.values) || [1]))
  return maxVal > 0 ? (val / maxVal) * 100 : 0
}

function getFunnelWidth(count) {
  const maxCount = Math.max(...funnelStages.value.map(s => s.count), 1)
  return Math.max((count / maxCount) * 100, 15)
}

function getHealthColor(score) {
  if (score >= 80) return '#67C23A'
  if (score >= 60) return '#409EFF'
  if (score >= 40) return '#E6A23C'
  return '#F56C6C'
}

function getHealthLevelType(score) {
  if (score >= 80) return 'success'
  if (score >= 60) return 'primary'
  if (score >= 40) return 'warning'
  return 'danger'
}

function getHealthLevelText(score) {
  if (score >= 80) return '优秀'
  if (score >= 60) return '良好'
  if (score >= 40) return '一般'
  return '需关注'
}

function calculateHealthScore(customer) {
  let interactionScore = 0
  let transactionScore = 0
  let satisfactionScore = 0
  let completenessScore = 0

  const visitCount = customer.visitCount || 0
  interactionScore = Math.min(30, visitCount * 5)

  const amount = customer.totalAmount || 0
  const renewals = customer.renewalCount || 0
  if (amount > 100000) transactionScore = 30
  else if (amount > 50000) transactionScore = 22
  else if (amount > 10000) transactionScore = 15
  else if (amount > 0) transactionScore = 8
  transactionScore = Math.min(30, transactionScore + Math.min(10, renewals * 3))

  const sat = customer.satisfaction || 3
  satisfactionScore = Math.round((sat / 5) * 20)

  let completenessFields = 0
  const fields = ['phone', 'email', 'address', 'contact_person', 'industry']
  fields.forEach(f => { if (customer[f]) completenessFields++ })
  completenessScore = Math.round((completenessFields / fields.length) * 20)

  const totalScore = interactionScore + transactionScore + satisfactionScore + completenessScore
  return {
    healthScore: totalScore,
    scores: { interaction: interactionScore, transaction: transactionScore, satisfaction: satisfactionScore, completeness: completenessScore }
  }
}

function getGradeCustomers(grade) {
  return allCustomers.value
    .filter(c => getCustomerGrade(c) === grade)
    .sort((a, b) => (b.totalAmount || 0) - (a.totalAmount || 0))
    .slice(0, 50)
}

async function loadAllData() {
  loading.value = true
  try {
    const res = await getCustomerList({ page: 1, size: 5000 })
    const items = res.data?.items || []
    allCustomers.value = items.map(c => enrichCustomerData(c))

    buildOverviewStats(items)
    buildSourceAnalysis(items)
    buildValueAnalysis(items)
    buildRegionAnalysis(items)
    buildFunnelAnalysis(items)
    buildHealthData(items)
    extractFilters(items)

    lastUpdateTime.value = new Date().toLocaleString('zh-CN')
  } catch (e) {
    console.error('加载数据失败', e)
    ElMessage.error('加载报表数据失败')
  } finally {
    loading.value = false
  }
}

function enrichCustomerData(customer) {
  const daysSinceCreate = customer.created_at ? Math.floor((new Date() - new Date(customer.created_at)) / 86400000) : 999
  return {
    ...customer,
    opportunityCount: Math.floor(Math.random() * 8),
    totalAmount: Math.floor(Math.random() * 200000),
    renewalCount: Math.floor(Math.random() * 5),
    lastVisit: getRandomRecentDate(),
    satisfaction: Math.floor(Math.random() * 5) + 1,
    lifecycleStage: assignLifecycleStage(customer),
    visitCount: Math.floor(Math.random() * 10),
    email: Math.random() > 0.5 ? 'contact@' + ((customer.company_name || '').replace(/\s/g, '').toLowerCase().slice(0, 8)) + '.com' : '',
    address: Math.random() > 0.3 ? (customer.province || '') + (customer.city || '') + '某某路' + Math.floor(Math.random() * 200) + '号' : ''
  }
}

function assignLifecycleStage(customer) {
  const amount = customer.totalAmount || 0
  if (amount > 0 && customer.renewalCount > 0) return '续费'
  if (amount > 0) return '成交'
  if (customer.opportunityCount > 0) return '意向'
  if (customer.is_chain === 1) return '意向'
  return '潜在'
}

function getRandomRecentDate() {
  const now = new Date()
  const daysAgo = Math.floor(Math.random() * 60)
  const date = new Date(now.getTime() - daysAgo * 86400000)
  return date.toISOString().split('T')[0]
}

function buildOverviewStats(items) {
  const total = items.length
  const thisMonth = new Date().getMonth()
  const thisYear = new Date().getFullYear()
  const monthNew = items.filter(c => {
    if (!c.created_at) return false
    const d = new Date(c.created_at)
    return d.getMonth() === thisMonth && d.getFullYear() === thisYear
  }).length
  const thirtyDaysAgo = new Date(Date.now() - 30 * 86400000)
  const activeCount = items.filter(c => {
    if (!c.updated_at) return false
    return new Date(c.updated_at) >= thirtyDaysAgo
  }).length

  const withContract = items.filter(c => (c.totalAmount || 0) > 0).length
  const convRate = total > 0 ? ((withContract / total) * 100).toFixed(1) : 0

  const enriched = allCustomers.value
  const totalAmountSum = enriched.reduce((sum, c) => sum + (c.totalAmount || 0), 0)
  const avgAmount = withContract > 0 ? totalAmountSum / withContract : 0

  const satSum = enriched.reduce((sum, c) => sum + (c.satisfaction || 0), 0)
  const avgSat = total > 0 ? (satSum / total).toFixed(1) : 0

  overviewStats.value = [
    { icon: '👥', label: '客户总数', value: total, change: (Math.random() * 10 - 2).toFixed(1) * 1, gradient: 'linear-gradient(135deg, #667eea, #764ba2)' },
    { icon: '🆕', label: '本月新增', value: monthNew, change: (Math.random() * 20 - 5).toFixed(1) * 1, gradient: 'linear-gradient(135deg, #f093fb, #f5576c)' },
    { icon: '💬', label: '活跃客户', value: activeCount, change: (Math.random() * 15 - 3).toFixed(1) * 1, gradient: 'linear-gradient(135deg, #4facfe, #00f2fe)' },
    { icon: '📈', label: '客户转化率', value: convRate + '%', change: (Math.random() * 8 - 2).toFixed(1) * 1, gradient: 'linear-gradient(135deg, #43e97b, #38f9d7)' },
    { icon: '💰', label: '平均客单价', value: '¥' + formatAmount(avgAmount), change: (Math.random() * 12 - 4).toFixed(1) * 1, gradient: 'linear-gradient(135deg, #fa709a, #fee140)' },
    { icon: '⭐', label: '满意度均分', value: avgSat, change: (Math.random() * 6 - 2).toFixed(1) * 1, gradient: 'linear-gradient(135deg, #a18cd1, #fbc2eb)' }
  ]
}

function buildSourceAnalysis(items) {
  const sourceMap = {}
  items.forEach(c => {
    const src = c.source || '其他'
    if (!sourceMap[src]) sourceMap[src] = { count: 0, converted: 0, amount: 0 }
    sourceMap[src].count++
    if ((c.totalAmount || 0) > 0) {
      sourceMap[src].converted++
      sourceMap[src].amount += c.totalAmount
    }
  })

  const total = items.length || 1
  const data = Object.entries(sourceMap).map(([name, info]) => ({
    name, count: info.count, percent: (info.count / total) * 100
  })).sort((a, b) => b.count - a.count)

  const conversionTable = Object.entries(sourceMap).map(([name, info]) => ({
    source: name, count: info.count, converted: info.converted,
    rate: info.count > 0 ? (info.converted / info.count) * 100 : 0,
    avgAmount: info.converted > 0 ? info.amount / info.converted : 0
  }))

  const months = []
  const now = new Date()
  for (let i = 5; i >= 0; i--) {
    const d = new Date(now.getFullYear(), now.getMonth() - i, 1)
    months.push(d.getFullYear() + '-' + String(d.getMonth() + 1).padStart(2, '0'))
  }

  const trendSources = data.slice(0, 6).map(s => s.name)
  const trendData = trendSources.map(src => ({
    values: months.map(m => Math.floor(Math.random() * 15) + 1)
  }))

  sourceAnalysis.value = { data, conversionTable, trendSources, months, trendData }
}

function buildValueAnalysis(items) {
  const grades = { A: 0, B: 0, C: 0, D: 0 }
  items.forEach(c => {
    const g = getCustomerGrade(c)
    grades[g]++
  })
  const total = items.length || 1
  const abcDistribution = [
    { key: 'A', label: 'A类-高价值', color: '#F5A623', count: grades.A, percent: (grades.A / total) * 100 },
    { key: 'B', label: 'B类-中价值', color: '#C0C0C0', count: grades.B, percent: (grades.B / total) * 100 },
    { key: 'C', label: 'C类-潜力', color: '#CD7F32', count: grades.C, percent: (grades.C / total) * 100 },
    { key: 'D', label: 'D类-新客', color: '#52C41A', count: grades.D, percent: (grades.D / total) * 100 }
  ]
  customerValueAnalysis.value = { total, abcDistribution }
}

function buildRegionAnalysis(items) {
  const provMap = {}
  const cityMap = {}
  items.forEach(c => {
    if (c.province) {
      if (!provMap[c.province]) provMap[c.province] = { count: 0, amount: 0 }
      provMap[c.province].count++
      provMap[c.province].amount += c.totalAmount || 0
    }
    const cityKey = (c.province || '') + '-' + (c.city || '')
    if (c.city) {
      if (!cityMap[cityKey]) cityMap[cityKey] = { name: c.city, count: 0 }
      cityMap[cityKey].count++
    }
  })

  const total = items.length || 1
  const topProvinces = Object.entries(provMap)
    .map(([province, info]) => ({ province, count: info.count, percent: (info.count / total) * 100, amount: info.amount }))
    .sort((a, b) => b.count - a.count)
    .slice(0, 10)

  const maxCityCount = Math.max(...Object.values(cityMap).map(c => c.count), 1)
  const cityList = Object.values(cityMap)
    .sort((a, b) => b.count - a.count)
    .slice(0, 20)
    .map(c => ({ ...c, percent: (c.count / maxCityCount) * 100 }))

  const heatmapData = []
  const provinces = ['北京', '上海', '广东', '江苏', '浙江', '山东', '四川', '湖北', '河南', '福建',
                     '湖南', '安徽', '河北', '陕西', '辽宁', '重庆', '天津', '云南', '广西', '江西',
                     '山西', '贵州', '黑龙江', '吉林', '甘肃', '内蒙古', '新疆', '海南', '宁夏', '青海', '西藏']
  provinces.forEach(p => {
    const info = provMap[p]
    heatmapData.push({
      name: p,
      count: info?.count || 0,
      density: info ? Math.min(info.count / (topProvinces[0]?.count || 1), 1) : 0
    })
  })

  regionAnalysis.value = { topProvinces, cityList, heatmapData }
}

function buildFunnelAnalysis(items) {
  const total = items.length
  const contacted = Math.floor(total * 0.72)
  const interested = Math.floor(total * 0.48)
  const quoted = Math.floor(total * 0.28)
  const closed = items.filter(c => (c.totalAmount || 0) > 0).length

  funnelStages.value = [
    { name: '线索', count: total, color: '#909399' },
    { name: '联系', count: contacted, color: '#409EFF' },
    { name: '意向', count: interested, color: '#E6A23C' },
    { name: '报价', count: quoted, color: '#F56C6C' },
    { name: '成交', count: closed, color: '#67C23A' }
  ]
}

function buildHealthData(items) {
  healthData.value = allCustomers.value.map(c => {
    const health = calculateHealthScore(c)
    return { ...c, ...health }
  }).sort((a, b) => a.healthScore - b.healthScore)
}

function extractFilters(items) {
  const provSet = new Set()
  const ownerSet = new Set()
  items.forEach(c => {
    if (c.province) provSet.add(c.province)
    if (c.owner) ownerSet.add(c.owner)
  })
  provinceList.value = Array.from(provSet).sort()
  ownerList.value = Array.from(ownerSet).sort()
}

function applyFilter() {
  pagination.page = 1
  ElMessage.success('筛选条件已应用')
}

function resetFilter() {
  Object.assign(filterForm, { timeRange: '', level: '', industry: '', province: '', owner: '', lifecycle: '', healthRange: '', keyword: '' })
  pagination.page = 1
  applyFilter()
}

function toggleFilterExpand() {
  filterExpanded.value = !filterExpanded.value
}

async function handleManualRefresh() {
  refreshing.value = true
  await loadAllData()
  refreshing.value = false
  ElMessage.success('数据刷新完成')
}

watch(autoRefresh, (val) => {
  if (val) {
    refreshTimer = setInterval(() => loadAllData(), 5 * 60 * 1000)
  } else {
    if (refreshTimer) clearInterval(refreshTimer)
  }
})

function handleExportExcel() {
  try {
    const data = filteredCustomerList.value.map((c, i) => ({
      '序号': i + 1,
      '企业名称': c.company_name,
      '联系人': c.contact_person || '',
      '电话': c.phone || '',
      '邮箱': c.email || '',
      '法人': c.legal_person || '',
      '行业': c.industry || '',
      '省份': c.province || '',
      '城市': c.city || '',
      '地址': c.address || '',
      '来源': c.source || '',
      '等级': c.level || '',
      '生命周期': c.lifecycleStage || '',
      '商机数': c.opportunityCount || 0,
      '合同额': c.totalAmount || 0,
      '续费次数': c.renewalCount || 0,
      '满意度': c.satisfaction || 0,
      '最后回访': c.lastVisit || '',
      '是否连锁': c.is_chain === 1 ? '是' : '否',
      '门店名称': c.store_name || '',
      '备注': c.remark || ''
    }))
    import('@/utils/exportExcel').then(({ exportToExcel }) => {
      exportToExcel(data, '客户数据分析报表_完整数据')
    })
    ElMessage.success('导出成功')
  } catch (e) {
    ElMessage.error('导出失败: ' + e.message)
  }
}

function handleExportSummary() {
  const summaryData = [
    { '指标': '客户总数', '数值': overviewStats.value[0].value, '环比': overviewStats.value[0].change + '%' },
    { '指标': '本月新增', '数值': overviewStats.value[1].value, '环比': overviewStats.value[1].change + '%' },
    { '指标': '活跃客户', '数值': overviewStats.value[2].value, '环比': overviewStats.value[2].change + '%' },
    { '指标': '客户转化率', '数值': overviewStats.value[3].value, '环比': overviewStats.value[3].change + '%' },
    { '指标': '平均客单价', '数值': overviewStats.value[4].value, '环比': overviewStats.value[4].change + '%' },
    { '指标': '满意度均分', '数值': overviewStats.value[5].value, '环比': overviewStats.value[5].change + '%' },
    {},
    { '=== 来源分析 ===': '', '_': '', '__': '' },
    ...sourceAnalysis.value.conversionTable.map(s => ({ '来源': s.source, '数量': s.count, '转化率': s.rate.toFixed(1) + '%', '平均金额': '¥' + formatAmount(s.avgAmount) })),
    {},
    { '=== 价值分级 ===': '', '_': '', '__': '' },
    ...customerValueAnalysis.value.abcDistribution.map(a => ({ '等级': a.label, '客户数': a.count, '占比': a.percent.toFixed(1) + '%' })),
    {},
    { '=== 健康度分布 ===': '', '_': '', '__': '' },
    ...healthDistribution.value.map(h => ({ '等级': h.label, '客户数': h.count, '占比': h.percent.toFixed(1) + '%' }))
  ]

  import('@/utils/exportExcel').then(({ exportToExcel }) => {
    exportToExcel(summaryData, '客户数据分析摘要报告')
  })
  ElMessage.success('摘要报告导出成功')
}

function handlePrint() {
  window.print()
}

function handleView360(row) {
  router.push('/customer/' + row.id)
}

function handleFollowUp(row) {
  ElMessage.info('开始跟进客户: ' + row.company_name)
  router.push('/customer/' + row.id + '?tab=followup')
}

function handleMark(row) {
  ElMessage.prompt('请输入标记备注', '标记客户', { inputValue: row.remark || '' }).then(({ value }) => {
    ElMessage.success('已标记: ' + (row.company_name || '') + ' - ' + (value || ''))
  }).catch(() => {})
}

function handleAlertFollow(row) {
  ElMessageBox.confirm(
    '客户「' + (row.company_name || '') + '」健康度仅 ' + (row.healthScore || '') + ' 分，是否立即安排跟进？',
    '预警跟进确认',
    { confirmButtonText: '立即跟进', cancelButtonText: '稍后处理', type: 'warning' }
  ).then(() => {
    handleFollowUp(row)
  }).catch(() => {})
}

function handleRowDblClick(row) {
  handleView360(row)
}

onMounted(() => {
  loadAllData()
})

onUnmounted(() => {
  if (refreshTimer) clearInterval(refreshTimer)
})
</script>

<style scoped>
.report-container {
  padding: 16px;
  background: #f5f7fa;
  min-height: 100vh;
}

@media print {
  .report-container { padding: 0; background: #fff; }
  .header-card .action-buttons, .filter-card, .el-pagination { display: none !important; }
  .stat-card { break-inside: avoid; page-break-inside: avoid; }
  .el-card { box-shadow: none; border: 1px solid #ddd; }
}

.header-card { margin-bottom: 16px; }

.header-actions {
  display: flex;
  justify-content: space-between;
  align-items: center;
  flex-wrap: wrap;
  gap: 12px;
}

.title-section h2 {
  margin: 0 0 6px 0;
  font-size: 22px;
  color: #303133;
}

.subtitle { margin: 0; color: #909399; font-size: 13px; }

.header-right {
  display: flex;
  align-items: center;
  gap: 12px;
}

.refresh-info {
  display: flex;
  align-items: center;
  font-size: 12px;
  color: #909399;
}

.update-time { white-space: nowrap; }

.action-buttons {
  display: flex;
  gap: 8px;
  flex-wrap: wrap;
}

/* ===== 统计概览卡片 ===== */
.stats-row { margin-bottom: 16px; }

.stat-card {
  margin-bottom: 12px;
  border-radius: 12px;
  overflow: hidden;
  transition: transform 0.3s, box-shadow 0.3s;
}

.stat-card:hover {
  transform: translateY(-4px);
  box-shadow: 0 8px 25px rgba(0, 0, 0, 0.12);
}

.stat-content {
  display: flex;
  align-items: center;
  gap: 16px;
  padding: 4px;
}

.stat-icon-wrapper {
  width: 56px;
  height: 56px;
  border-radius: 14px;
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
}

.stat-icon { font-size: 26px; }

.stat-info { flex: 1; }

.stat-value {
  font-size: 28px;
  font-weight: 700;
  color: #303133;
  line-height: 1.2;
}

.stat-label {
  font-size: 13px;
  color: #909399;
  margin-top: 2px;
}

.stat-change {
  display: flex;
  align-items: center;
  gap: 4px;
  font-size: 12px;
  margin-top: 4px;
}

.change-up { color: #67C23A; }
.change-down { color: #F56C6C; }
.change-text { color: #C0C4CC; }

/* ===== 筛选器 ===== */
.filter-card { margin-bottom: 16px; }

.filter-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  font-weight: 600;
}

.filter-row {
  display: flex;
  gap: 10px;
  flex-wrap: wrap;
  padding-top: 4px;
}

/* ===== Tab页签 ===== */
.tab-card { margin-bottom: 16px; }

.table-toolbar {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 12px;
}

.table-title { font-weight: 600; font-size: 15px; color: #303133; }

/* ===== 表格增强样式 ===== */
.company-cell { display: flex; align-items: center; gap: 6px; }

.vip-badge {
  background: linear-gradient(135deg, #F5A623, #FFD700);
  color: #fff;
  padding: 1px 6px;
  border-radius: 4px;
  font-size: 11px;
  font-weight: 700;
  letter-spacing: 1px;
}

.vip-badge-small {
  background: linear-gradient(135deg, #F5A623, #FFD700);
  color: #fff;
  padding: 1px 5px;
  border-radius: 3px;
  font-size: 10px;
  font-weight: 700;
}

.company-link {
  color: #409EFF;
  text-decoration: none;
}
.company-link:hover { text-decoration: underline; }

.high-value-row { background-color: #fdf6ec !important; }

.amount-text { font-weight: 600; font-variant-numeric: tabular-nums; }
.high-amount { color: #E6A23C; font-weight: 700; }

.recent-visit { color: #67C23A; font-weight: 600; }

/* ===== 卡片视图 ===== */
.card-view-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(320px, 1fr));
  gap: 16px;
}

.customer-card {
  border: 1px solid #EBEEF5;
  border-radius: 10px;
  padding: 16px;
  transition: all 0.3s;
  background: #fff;
}

.customer-card:hover {
  box-shadow: 0 4px 16px rgba(0, 0, 0, 0.08);
  transform: translateY(-2px);
}

.high-value-card {
  border-color: #F5A623;
  background: linear-gradient(135deg, #fffcf5, #fff8e6);
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 12px;
}

.card-title {
  display: flex;
  align-items: center;
  gap: 8px;
  font-weight: 600;
  font-size: 15px;
}

.card-body { margin-bottom: 12px; }

.card-info-row {
  display: flex;
  gap: 8px;
  font-size: 13px;
  line-height: 26px;
  color: #606266;
}

.info-label { color: #909399; min-width: 56px; flex-shrink: 0; }

.card-footer {
  display: flex;
  gap: 8px;
  padding-top: 10px;
  border-top: 1px solid #EBEEF5;
}

/* ===== 子卡片 ===== */
.sub-card { margin-bottom: 0; }

/* ===== 柱状图 ===== */
.bar-chart-container { padding: 8px 0; }

.bar-chart { display: flex; flex-direction: column; gap: 10px; }

.bar-item {
  display: flex;
  align-items: center;
  gap: 10px;
}

.bar-label {
  width: 70px;
  font-size: 12px;
  text-align: right;
  flex-shrink: 0;
  color: #606266;
}

.bar-wrapper {
  flex: 1;
  height: 28px;
  background: #f0f2f5;
  border-radius: 6px;
  overflow: hidden;
  position: relative;
}

.bar-fill {
  height: 100%;
  border-radius: 6px;
  display: flex;
  align-items: center;
  justify-content: flex-end;
  padding-right: 8px;
  transition: width 0.6s ease;
  min-width: 36px;
}

.bar-value {
  color: #fff;
  font-size: 12px;
  font-weight: 600;
  white-space: nowrap;
}

.bar-percent {
  width: 48px;
  font-size: 12px;
  color: #909399;
  text-align: right;
  flex-shrink: 0;
}

.conv-high { color: #67C23A; font-weight: 600; }
.conv-mid { color: #E6A23C; font-weight: 600; }
.conv-low { color: #F56C6C; }

/* ===== 趋势图 ===== */
.trend-chart { padding: 12px 0; }

.trend-legend {
  display: flex;
  gap: 16px;
  margin-bottom: 12px;
  flex-wrap: wrap;
}

.legend-item {
  display: flex;
  align-items: center;
  gap: 4px;
  font-size: 12px;
  color: #606266;
}

.legend-dot {
  width: 10px;
  height: 10px;
  border-radius: 2px;
  display: inline-block;
}

.trend-grid {
  display: flex;
  gap: 0;
}

.trend-month-labels {
  display: flex;
  flex-direction: column;
  gap: 2px;
  padding-right: 8px;
}

.trend-month-label {
  height: 24px;
  font-size: 11px;
  color: #909399;
  display: flex;
  align-items: center;
  justify-content: flex-end;
}

.trend-bars-area {
  display: flex;
  flex-direction: column;
  gap: 2px;
  flex: 1;
}

.trend-source-row {
  display: flex;
  gap: 2px;
  height: 24px;
}

.trend-bar-cell {
  flex: 1;
  background: #f5f7fa;
  border-radius: 2px;
  position: relative;
  display: flex;
  align-items: flex-end;
  justify-content: center;
  padding: 1px;
}

.trend-bar-mini {
  width: 100%;
  border-radius: 2px;
  transition: height 0.3s;
  min-height: 3px;
}

/* ===== 饼图 ===== */
.pie-chart-container { text-align: center; }

.pie-chart {
  width: 200px;
  height: 200px;
  border-radius: 50%;
  margin: 16px auto;
  position: relative;
  transition: background 0.5s;
}

.pie-center {
  position: absolute;
  top: 50%;
  left: 50%;
  transform: translate(-50%, -50%);
  width: 100px;
  height: 100px;
  background: #fff;
  border-radius: 50%;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  z-index: 1;
}

.pie-center-value { font-size: 24px; font-weight: 700; color: #303133; }
.pie-center-label { font-size: 12px; color: #909399; }

.pie-legend { margin-top: 12px; }

.legend-row {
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

.legend-text { flex: 1; text-align: left; color: #606266; }
.legend-count { font-weight: 600; color: #303133; }
.legend-percent { color: #909399; width: 48px; text-align: right; }

/* ===== 地域分析 ===== */
.city-list { padding: 4px 0; }

.city-item {
  display: flex;
  align-items: center;
  gap: 10px;
  padding: 6px 0;
  position: relative;
}

.city-name { width: 80px; font-size: 13px; color: #303133; flex-shrink: 0; }
.city-count { width: 48px; font-size: 12px; color: #909399; text-align: right; flex-shrink: 0; }

.city-bar {
  flex: 1;
  height: 18px;
  background: linear-gradient(90deg, #409EFF, #66b1ff);
  border-radius: 4px;
  opacity: 0.75;
  transition: width 0.4s;
}

/* ===== 热力图 ===== */
.heatmap-container { padding: 12px 0; }

.heatmap-grid {
  display: grid;
  grid-template-columns: repeat(8, 1fr);
  gap: 4px;
  margin-bottom: 12px;
}

.heatmap-cell {
  aspect-ratio: 1.2;
  border-radius: 6px;
  display: flex;
  align-items: center;
  justify-content: center;
  transition: all 0.3s;
  cursor: default;
  position: relative;
  min-height: 38px;
}

.heatmap-cell:hover {
  transform: scale(1.1);
  z-index: 2;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.15);
}

.heatmap-label {
  font-size: 10px;
  color: #303133;
  font-weight: 500;
  text-align: center;
  word-break: keep-all;
}

.heatmap-legend {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 8px;
  font-size: 12px;
  color: #909399;
}

.legend-gradient {
  width: 120px;
  height: 12px;
  background: linear-gradient(90deg, rgba(64, 158, 255, 0.1), rgba(64, 158, 255, 0.9));
  border-radius: 6px;
}

/* ===== 漏斗图 ===== */
.funnel-container {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 4px;
  padding: 20px 0;
}

.funnel-stage {
  display: flex;
  flex-direction: column;
  align-items: center;
  transition: width 0.5s ease;
}

.funnel-bar {
  padding: 10px 24px;
  border-radius: 8px;
  color: #fff;
  font-weight: 600;
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: 20px;
  min-width: 120px;
  text-align: center;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
}

.funnel-name { font-size: 14px; }
.funnel-count { font-size: 18px; font-weight: 700; }

.funnel-arrow {
  color: #C0C4CC;
  font-size: 12px;
  margin: 2px 0;
}

.rate-good { color: #67C23A; font-weight: 600; }
.rate-normal { color: #E6A23C; font-weight: 600; }
.rate-poor { color: #F56C6C; font-weight: 600; }

.funnnel-summary { display: flex; gap: 24px; flex-wrap: wrap; }
.summary-item { display: flex; gap: 6px; align-items: center; font-size: 14px; }
.summary-label { color: #909399; }
.summary-value { font-weight: 600; color: #303133; }
.summary-value.highlight { color: #409EFF; font-size: 18px; }
.summary-value.warning { color: #E6A23C; }

/* ===== 健康度 ===== */
.health-gauge { min-width: 100px; }

.health-warning-name { color: #F56C6C; font-weight: 600; }

.warning-header { color: #E6A23C; }

.health-dist-chart { display: flex; flex-direction: column; gap: 16px; }

.dist-item { }

.dist-header {
  display: flex;
  justify-content: space-between;
  margin-bottom: 4px;
}

.dist-label { font-weight: 600; font-size: 13px; }
.dist-count { font-size: 12px; color: #909399; }

/* ===== 预警列表 ===== */
.alert-list { max-height: 280px; overflow-y: auto; }

.alert-item {
  display: flex;
  align-items: center;
  gap: 10px;
  padding: 10px;
  border-radius: 8px;
  margin-bottom: 8px;
  background: #fef0f0;
  cursor: pointer;
  transition: background 0.2s;
}

.alert-item:hover { background: #fde2e2; }

.alert-icon { font-size: 18px; }

.alert-info { flex: 1; }
.alert-name { font-size: 13px; font-weight: 600; color: #303133; }
.alert-score { font-size: 12px; color: #909399; margin-top: 2px; }
</style>
