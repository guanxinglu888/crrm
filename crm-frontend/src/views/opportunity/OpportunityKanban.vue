<template>
  <div class="opportunity-funnel">
    <el-card>
      <template #header>
        <div class="card-header">
          <span>商机漏斗看板</span>
          <el-button type="primary" @click="loadData" :loading="loading">刷新</el-button>
        </div>
      </template>

      <el-row :gutter="20" class="stats-row">
        <el-col :span="6">
          <el-statistic title="商机总数" :value="funnelData.total_count" />
        </el-col>
        <el-col :span="6">
          <el-statistic title="总金额(元)" :value="funnelData.total_amount" :precision="2" />
        </el-col>
        <el-col :span="6">
          <el-statistic title="已成交金额(元)" :value="funnelData.won_amount" :precision="2" />
        </el-col>
        <el-col :span="6">
          <el-statistic title="转化率" :value="funnelData.conversion_rate" suffix="%" />
        </el-col>
      </el-row>

      <el-divider />

      <h3 style="margin-bottom: 20px">各阶段分布</h3>
      <el-table :data="funnelData.funnel" stripe border style="width: 100%">
        <el-table-column prop="stage" label="阶段" width="150">
          <template #default="{ row }">
            <el-tag :type="getStageType(row.stage)">{{ row.stage }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="count" label="数量" width="120" align="center" />
        <el-table-column prop="amount" label="金额(元)" align="right">
          <template #default="{ row }">{{ formatAmount(row.amount) }}</template>
        </el-table-column>
        <el-table-column prop="probability" label="预计成功率" width="130" align="center">
          <template #default="{ row }">
            <el-progress :percentage="row.probability" :stroke-width="15" :text-inside="true" />
          </template>
        </el-table-column>
        <el-table-column label="金额占比" width="200" align="center">
          <template #default="{ row }">
            <el-progress
              v-if="funnelData.total_amount > 0"
              :percentage="Math.round(row.amount / funnelData.total_amount * 100)"
              :stroke-width="10"
              status="success"
            />
            <span v-else>0%</span>
          </template>
        </el-table-column>
      </el-table>

      <el-divider />

      <h3 style="margin-bottom: 20px">销售漏斗图</h3>
      <div class="funnel-chart">
        <div
          v-for="(item, index) in funnelData.funnel"
          :key="item.stage"
          class="funnel-item"
          :style="{
            backgroundColor: getFunnelColor(index),
            width: getFunnelWidth(item.count)
          }"
        >
          <div class="funnel-content">
            <span class="funnel-stage">{{ item.stage }}</span>
            <span class="funnel-info">{{ item.count }}个 | {{ formatAmount(item.amount) }} | {{ item.probability }}%</span>
          </div>
        </div>
      </div>
    </el-card>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive, onMounted } from 'vue'
import { ElMessage } from 'element-plus'
import request from '../../api/request'

const loading = ref(false)
const funnelData = reactive({
  funnel: [],
  total_count: 0,
  total_amount: 0,
  won_amount: 0,
  conversion_rate: 0
})

const STAGE_COLORS = ['#409EFF', '#67C23A', '#E6A23C', '#F56C6C', '#909399']

const getStageType = (stage) => {
  const map = {
    '初步接触': '',
    '需求确认': 'success',
    '方案报价': 'warning',
    '谈判审核': 'danger',
    '赢单': 'success',
    '输单': 'info'
  }
  return map[stage] || 'info'
}

const getFunnelColor = (index) => STAGE_COLORS[index % STAGE_COLORS.length]

const getFunnelWidth = (count) => {
  const maxCount = Math.max(...funnelData.funnel.map(f => f.count), 1)
  const percentage = count / maxCount * 100
  return Math.max(percentage, 15) + '%'
}

const formatAmount = (amount) => {
  if (!amount && amount !== 0) return '-'
  return new Intl.NumberFormat('zh-CN', { minimumFractionDigits: 2, maximumFractionDigits: 2 }).format(amount)
}

const loadData = async () => {
  loading.value = true
  try {
    const res = await request.get('/opportunity/funnel')
    Object.assign(funnelData, res.data)
  } catch (e) {
    ElMessage.error('加载看板数据失败')
  } finally {
    loading.value = false
  }
}

onMounted(() => {
  loadData()
})
</script>

<style scoped>
.opportunity-funnel {
  padding: 20px;
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.stats-row {
  margin-bottom: 10px;
}

.funnel-chart {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 8px;
  padding: 20px 0;
}

.funnel-item {
  height: 50px;
  border-radius: 4px;
  transition: all 0.3s ease;
  display: flex;
  align-items: center;
  justify-content: center;
  cursor: pointer;
}

.funnel-item:hover {
  transform: scale(1.02);
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.15);
}

.funnel-content {
  color: white;
  font-weight: bold;
  display: flex;
  justify-content: space-between;
  width: 90%;
  padding: 0 16px;
}

.funnel-stage {
  font-size: 14px;
}

.funnel-info {
  font-size: 12px;
  opacity: 0.9;
}
</style>