<template>
  <div class="page-container">
    <el-card>
      <template #header>
        <div class="card-header">
          <span>📊 客户生命周期分析</span>
          <el-radio-group v-model="viewMode" size="small">
            <el-radio-button value="funnel">漏斗视图</el-radio-button>
            <el-radio-button value="health">健康度</el-radio-button>
          </el-radio-group>
        </div>
      </template>

      <!-- 漏斗视图 -->
      <div v-if="viewMode === 'funnel'">
        <!-- KPI统计卡片 -->
        <div class="kpi-row">
          <el-card class="kpi-card" shadow="hover">
            <div class="kpi-value">{{ funnelData.total_customers || 0 }}</div>
            <div class="kpi-label">总客户数</div>
          </el-card>
          <el-card class="kpi-card" shadow="hover">
            <div class="kpi-value blue">{{ funnelData.new_leads_this_month || 0 }}</div>
            <div class="kpi-label">本月新线索</div>
          </el-card>
          <el-card class="kpi-card" shadow="hover">
            <div class="kpi-value green">{{ funnelData.active_opportunities || 0 }}</div>
            <div class="kpi-label">活跃商机</div>
          </el-card>
          <el-card class="kpi-card" shadow="hover">
            <div class="kpi-value orange">{{ funnelData.contracts_this_month || 0 }}</div>
            <div class="kpi-label">本月签约</div>
          </el-card>
          <el-card class="kpi-card" shadow="hover">
            <div class="kpi-value purple">{{ funnelData.followups_this_month || 0 }}</div>
            <div class="kpi-label">本月回访</div>
          </el-card>
        </div>

        <!-- 转化率指标 -->
        <div class="metrics-row">
          <el-descriptions :column="3" border size="small">
            <el-descriptions-item label="线索→商机转化率">
              <span :class="getRateClass(funnelData.metrics?.conversion_rate)">{{ funnelData.metrics?.conversion_rate || 0 }}%</span>
            </el-descriptions-item>
            <el-descriptions-item label="活跃合同数">
              <strong>{{ funnelData.active_contracts || 0 }}份</strong>
            </el-descriptions-item>
            <el-descriptions-item label="平均成交周期">
              {{ funnelData.metrics?.sales_cycle_days || '-' }}天
            </el-descriptions-item>
          </el-descriptions>
        </div>

        <!-- 销售漏斗图 -->
        <div class="funnel-container">
          <h3>销售漏斗</h3>
          <div class="funnel-chart">
            <div
              v-for="(stage, index) in funnelStages"
              :key="stage.key"
              class="funnel-stage"
              :style="{ width: getFunnelWidth(stage.count) + '%' }"
            >
              <div class="stage-header">
                <span class="stage-name">{{ stage.label }}</span>
                <span class="stage-count">{{ stage.count }}</span>
              </div>
            </div>
          </div>
        </div>
      </div>

      <!-- 健康度视图 -->
      <div v-else>
        <div class="health-stats">
          <el-alert
            title="客户健康度评分说明"
            type="info"
            :closable="false"
            show-icon
            style="margin-bottom: 16px;"
          >
            <template #default>
              A级(≥80): 健康 | B级(60-79): 亚健康 | C级(40-59): 需关注 | D级(<40): 高风险
            </template>
          </el-alert>
        </div>

        <el-table :data="healthList" v-loading="loading" border stripe>
          <el-table-column prop="company_name" label="客户名称" min-width="180" />
          <el-table-column label="健康评分" width="120">
            <template #default="{ row }">
              <el-progress
                :percentage="row.score"
                :color="getHealthColor(row.score)"
                :stroke-width="12"
                style="width: 100%;"
              />
            </template>
          </el-table-column>
          <el-table-column prop="grade" label="等级" width="80" align="center">
            <template #default="{ row }">
              <el-tag :type="getGradeTag(row.grade)" effect="dark" size="small">{{ row.grade }}</el-tag>
            </template>
          </el-table-column>
          <el-table-column prop="health" label="状态" width="100" align="center">
            <template #default="{ row }">
              <el-tag :type="row.grade === 'A' ? 'success' : row.grade === 'B' ? 'warning' : 'danger'" size="small">
                {{ row.health }}
              </el-tag>
            </template>
          </el-table-column>
          <el-table-column prop="last_contact" label="最后联系" width="120" />
          <el-table-column label="操作" width="150" fixed="right">
            <template #default="{ row }">
              <el-button link type="primary" size="small" @click="viewTimeline(row)">时间线</el-button>
              <el-button link type="primary" size="small" @click="$router.push('/customer/' + row.id)">详情</el-button>
            </template>
          </el-table-column>
        </el-table>

        <div class="pagination-wrapper" style="margin-top: 16px;">
          <el-pagination
            v-model:current-page="page"
            v-model:page-size="size"
            :total="total"
            layout="total, sizes, prev, pager, next"
            @change="loadHealthData"
          />
        </div>
      </div>

      <!-- 时间线弹窗 -->
      <el-dialog v-model="timelineVisible" title="客户时间线" width="700px">
        <el-timeline v-if="timelineData.length > 0">
          <el-timeline-item
            v-for="(item, index) in timelineData"
            :key="index"
            :timestamp="item.time"
            placement="top"
            :type="getTimelineType(item.type)"
          >
            <el-card shadow="hover" size="small">
              <h4>{{ item.title }}</h4>
            </el-card>
          </el-timeline-item>
        </el-timeline>
        <el-empty v-else description="暂无时间线数据" />
      </el-dialog>
    </el-card>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive, computed, onMounted } from 'vue'
import { ElMessage } from 'element-plus'
import request from '@/api/request'

const loading = ref(false)
const viewMode = ref('funnel')
const page = ref(1)
const size = ref(20)
const total = ref(0)

const funnelData = ref<any>({})
const healthList = ref<any[]>([])
const timelineVisible = ref(false)
const timelineData = ref<any[]>([])

const funnelStages = computed(() => {
  const byStage = funnelData.value.by_stage || {}
  return [
    { key: 'lead', label: '线索', count: byStage.lead?.count || 0 },
    { key: 'opportunity', label: '商机', count: byStage.opportunity?.count || 0 },
    { key: 'quotation', label: '报价', count: byStage.quotation?.count || 0 },
    { key: 'negotiation', label: '谈判', count: byStage.negotiating?.count || 0 },
    { key: 'won', label: '成交', count: byStage.won?.count || 0 },
    { key: 'lost', label: '流失', count: byStage.lost?.count || 0 }
  ]
})

function getFunnelWidth(count: number): number {
  const maxCount = Math.max(...funnelStages.value.map(s => s.count), 1)
  return Math.max((count / maxCount) * 90, 15)
}

function getRateClass(rate: number | undefined): string {
  if (!rate) return ''
  if (rate >= 30) return 'success-rate'
  if (rate >= 10) return 'warning-rate'
  return 'danger-rate'
}

function getHealthColor(score: number): string {
  if (score >= 80) return '#67C23A'
  if (score >= 60) return '#E6A23C'
  if (score >= 40) return '#F56C6C'
  return '#909399'
}

function getGradeTag(grade: string): string {
  const map: Record<string, string> = { A: 'success', B: 'warning', C: 'danger', D: 'info' }
  return map[grade] || 'info'
}

function getTimelineType(type: string): string {
  const map: Record<string, string> = { lead: 'primary', opportunity: 'warning', contract: 'success', followup: '' }
  return map[type] || ''
}

async function loadFunnelData() {
  try {
    const res = await request.get('/lifecycle/stats')
    if (res.data?.code === 200) {
      funnelData.value = res.data.data || {}
    }
  } catch (error) {
    console.error('加载漏斗数据失败:', error)
  }
}

async function loadHealthData() {
  loading.value = true
  try {
    const res = await request.get('/lifecycle/health-scores', {
      params: { page: page.value, size: size.value }
    })
    if (res.data?.code === 200) {
      healthList.value = res.data.data?.items || []
      total.value = res.data.data?.total || 0
    }
  } finally {
    loading.value = false
  }
}

async function viewTimeline(row: any) {
  try {
    const res = await request.get('/lifecycle/customer/' + row.id + '/timeline')
    if (res.data?.code === 200) {
      timelineData.value = res.data.data?.timeline || []
      timelineVisible.value = true
    }
  } catch (error) {
    console.error('加载时间线失败:', error)
  }
}

onMounted(() => {
  loadFunnelData()
  loadHealthData()
})
</script>

<style scoped>
.page-container {
  padding: 12px;
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.kpi-row {
  display: grid;
  grid-template-columns: repeat(5, 1fr);
  gap: 12px;
  margin-bottom: 16px;
}

.kpi-card {
  text-align: center;
  padding: 12px;
}

.kpi-value {
  font-size: 24px;
  font-weight: bold;
  color: #303133;
}

.kpi-value.blue { color: #409EFF; }
.kpi-value.green { color: #67C23A; }
.kpi-value.orange { color: #E6A23C; }
.kpi-value.purple { color: #909399; }

.kpi-label {
  font-size: 12px;
  color: #909399;
  margin-top: 2px;
}

.metrics-row {
  margin-bottom: 16px;
}

.success-rate { color: #67C23A; font-weight: bold; }
.warning-rate { color: #E6A23C; font-weight: bold; }
.danger-rate { color: #F56C6C; font-weight: bold; }

.funnel-container {
  margin-top: 24px;
}

.funnel-container h3 {
  margin-bottom: 16px;
}

.funnel-chart {
  display: flex;
  flex-direction: column;
  gap: 8px;
  align-items: center;
}

.funnel-stage {
  height: 50px;
  background: linear-gradient(135deg, #409EFF, #66b1ff);
  border-radius: 8px;
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 0 20px;
  color: white;
  font-weight: bold;
  transition: all 0.3s;
  cursor: pointer;
}

.funnel-stage:hover {
  transform: scale(1.02);
  box-shadow: 0 4px 12px rgba(64, 158, 255, 0.3);
}

.stage-header {
  display: flex;
  justify-content: space-between;
  width: 100%;
}

.stage-count {
  background: rgba(255, 255, 255, 0.2);
  padding: 2px 10px;
  border-radius: 10px;
  font-size: 14px;
}

.pagination-wrapper {
  display: flex;
  justify-content: flex-end;
}
</style>
