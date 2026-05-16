<template>
  <div class="analytics-container">
    <el-row :gutter="20">
      <el-col :span="6">
        <el-card class="stat-card">
          <div class="stat-content">
            <div class="stat-icon" style="background: #409eff">
              <i class="el-icon-user"></i>
            </div>
            <div class="stat-info">
              <div class="stat-value">{{ dashboardData.customers?.total || 0 }}</div>
              <div class="stat-label">客户总数</div>
            </div>
          </div>
        </el-card>
      </el-col>

      <el-col :span="6">
        <el-card class="stat-card">
          <div class="stat-content">
            <div class="stat-icon" style="background: #67c23a">
              <i class="el-icon-document"></i>
            </div>
            <div class="stat-info">
              <div class="stat-value">{{ dashboardData.leads?.converted || 0 }}</div>
              <div class="stat-label">转化线索</div>
            </div>
          </div>
        </el-card>
      </el-col>

      <el-col :span="6">
        <el-card class="stat-card">
          <div class="stat-content">
            <div class="stat-icon" style="background: #e6a23c">
              <i class="el-icon-s-opportunity"></i>
            </div>
            <div class="stat-info">
              <div class="stat-value">{{ dashboardData.opportunities?.won || 0 }}</div>
              <div class="stat-label">成交商机</div>
            </div>
          </div>
        </el-card>
      </el-col>

      <el-col :span="6">
        <el-card class="stat-card">
          <div class="stat-content">
            <div class="stat-icon" style="background: #f56c6c">
              <i class="el-icon-money"></i>
            </div>
            <div class="stat-info">
              <div class="stat-value">￥{{ formatAmount(dashboardData.contracts?.total_amount) }}</div>
              <div class="stat-label">合同总金额</div>
            </div>
          </div>
        </el-card>
      </el-col>
    </el-row>

    <el-row :gutter="20" class="chart-row">
      <el-col :span="12">
        <el-card>
          <template #header>
            <div class="chart-header">
              <span>销售漏斗</span>
            </div>
          </template>
          <div ref="funnelChart" class="chart-container"></div>
        </el-card>
      </el-col>

      <el-col :span="12">
        <el-card>
          <template #header>
            <div class="chart-header">
              <span>客户来源分布</span>
            </div>
          </template>
          <div ref="sourceChart" class="chart-container"></div>
        </el-card>
      </el-col>
    </el-row>

    <el-row :gutter="20" class="chart-row">
      <el-col :span="12">
        <el-card>
          <template #header>
            <div class="chart-header">
              <span>产品销量排行</span>
            </div>
          </template>
          <div ref="productChart" class="chart-container"></div>
        </el-card>
      </el-col>

      <el-col :span="12">
        <el-card>
          <template #header>
            <div class="chart-header">
              <span>月度合同趋势</span>
            </div>
          </template>
          <div ref="trendChart" class="chart-container"></div>
        </el-card>
      </el-col>
    </el-row>

    <el-card class="data-table">
      <template #header>
        <div class="chart-header">
          <span>详细数据</span>
        </div>
      </template>

      <el-table :data="productSalesData" style="width: 100%">
        <el-table-column prop="product_name" label="产品名称" />
        <el-table-column prop="total_quantity" label="销售数量" width="150" />
        <el-table-column prop="total_amount" label="销售金额" width="150">
          <template #default="scope">
            ￥{{ formatAmount(scope.row.total_amount) }}
          </template>
        </el-table-column>
      </el-table>
    </el-card>
  </div>
</template>

<script>
import { ref, onMounted, onUnmounted } from 'vue'
import { ElMessage } from 'element-plus'
import request from '@/api/request'
import * as echarts from 'echarts/core'
import { BarChart, LineChart, PieChart } from 'echarts/charts'
import { TitleComponent, TooltipComponent, LegendComponent, GridComponent } from 'echarts/components'
import { CanvasRenderer } from 'echarts/renderers'
echarts.use([BarChart, LineChart, PieChart, TitleComponent, TooltipComponent, LegendComponent, GridComponent, CanvasRenderer])

export default {
  name: 'AnalyticsDashboard',
  setup() {
    const dashboardData = ref({})
    const funnelChartData = ref([])
    const sourceChartData = ref([])
    const productSalesData = ref([])
    const trendChartData = ref([])

    const funnelChart = ref(null)
    const sourceChart = ref(null)
    const productChart = ref(null)
    const trendChart = ref(null)

    const formatAmount = (amount) => {
      if (!amount) return '0.00'
      return parseFloat(amount).toLocaleString('zh-CN', {
        minimumFractionDigits: 2,
        maximumFractionDigits: 2
      })
    }

    const fetchDashboard = async () => {
      try {
        const res = await request.get('/analytics/dashboard')
        dashboardData.value = res.data
      } catch (error) {
        ElMessage.error('获取仪表盘数据失败')
      }
    }

    const fetchFunnelData = async () => {
      try {
        const res = await request.get('/analytics/sales-funnel')
        funnelChartData.value = res.data
        renderFunnelChart()
      } catch (error) {
        ElMessage.error('获取销售漏斗数据失败')
      }
    }

    const fetchSourceData = async () => {
      try {
        const res = await request.get('/analytics/customer-source')
        sourceChartData.value = res.data
        renderSourceChart()
      } catch (error) {
        ElMessage.error('获取客户来源数据失败')
      }
    }

    const fetchProductData = async () => {
      try {
        const res = await request.get('/analytics/product-sales')
        productSalesData.value = res.data
        renderProductChart()
      } catch (error) {
        ElMessage.error('获取产品销量数据失败')
      }
    }

    const fetchTrendData = async () => {
      try {
        const res = await request.get('/analytics/monthly-trend', {
          params: { months: 12 }
        })
        trendChartData.value = res.data
        renderTrendChart()
      } catch (error) {
        ElMessage.error('获取月度趋势数据失败')
      }
    }

    const renderFunnelChart = () => {
      if (!funnelChart.value) return
      
      const chart = echarts.init(funnelChart.value)
      const option = {
        tooltip: {
          trigger: 'item',
          formatter: '{b}: {c}'
        },
        series: [
          {
            name: '销售漏斗',
            type: 'funnel',
            left: '10%',
            top: 60,
            bottom: 60,
            width: '80%',
            min: 0,
            max: funnelChartData.value[0]?.count || 100,
            minSize: '0%',
            maxSize: '100%',
            sort: 'descending',
            gap: 2,
            label: {
              show: true,
              position: 'inside'
            },
            labelLine: {
              length: 10,
              lineStyle: {
                width: 1,
                type: 'solid'
              }
            },
            itemStyle: {
              borderColor: '#fff',
              borderWidth: 1
            },
            emphasis: {
              label: {
                fontSize: 20
              }
            },
            data: funnelChartData.value.map(item => ({
              name: item.stage,
              value: item.count
            }))
          }
        ]
      }
      chart.setOption(option)
    }

    const renderSourceChart = () => {
      if (!sourceChart.value) return
      
      const chart = echarts.init(sourceChart.value)
      const option = {
        tooltip: {
          trigger: 'item',
          formatter: '{b}: {c} ({d}%)'
        },
        legend: {
          orient: 'vertical',
          left: 'left'
        },
        series: [
          {
            name: '客户来源',
            type: 'pie',
            radius: '50%',
            data: sourceChartData.value.map(item => ({
              name: item.source,
              value: item.count
            })),
            emphasis: {
              itemStyle: {
                shadowBlur: 10,
                shadowOffsetX: 0,
                shadowColor: 'rgba(0, 0, 0, 0.5)'
              }
            }
          }
        ]
      }
      chart.setOption(option)
    }

    const renderProductChart = () => {
      if (!productChart.value) return
      
      const chart = echarts.init(productChart.value)
      const option = {
        tooltip: {
          trigger: 'axis',
          axisPointer: {
            type: 'shadow'
          }
        },
        grid: {
          left: '3%',
          right: '4%',
          bottom: '3%',
          containLabel: true
        },
        xAxis: {
          type: 'value',
          name: '销售金额'
        },
        yAxis: {
          type: 'category',
          data: productSalesData.value.map(item => item.product_name),
          axisTick: {
            alignWithLabel: true
          }
        },
        series: [
          {
            name: '销售金额',
            type: 'bar',
            data: productSalesData.value.map(item => item.total_amount),
            itemStyle: {
              color: '#409eff'
            }
          }
        ]
      }
      chart.setOption(option)
    }

    const renderTrendChart = () => {
      if (!trendChart.value) return
      
      const chart = echarts.init(trendChart.value)
      const option = {
        tooltip: {
          trigger: 'axis'
        },
        legend: {
          data: ['合同数量', '合同金额']
        },
        grid: {
          left: '3%',
          right: '4%',
          bottom: '3%',
          containLabel: true
        },
        xAxis: {
          type: 'category',
          boundaryGap: false,
          data: trendChartData.value.map(item => item.year + '-' + item.month)
        },
        yAxis: [
          {
            type: 'value',
            name: '合同数量'
          },
          {
            type: 'value',
            name: '合同金额',
            position: 'right'
          }
        ],
        series: [
          {
            name: '合同数量',
            type: 'line',
            data: trendChartData.value.map(item => item.contract_count),
            smooth: true
          },
          {
            name: '合同金额',
            type: 'line',
            yAxisIndex: 1,
            data: trendChartData.value.map(item => item.total_amount),
            smooth: true,
            itemStyle: {
              color: '#67c23a'
            }
          }
        ]
      }
      chart.setOption(option)
    }

    onMounted(() => {
      fetchDashboard()
      fetchFunnelData()
      fetchSourceData()
      fetchProductData()
      fetchTrendData()
    })

    onUnmounted(() => {
      ;[funnelChart, sourceChart, productChart, trendChart].forEach(chartRef => {
        if (chartRef.value) {
          const instance = echarts.getInstanceByDom(chartRef.value)
          if (instance) instance.dispose()
        }
      })
    })

    return {
      dashboardData,
      funnelChartData,
      sourceChartData,
      productSalesData,
      trendChartData,
      funnelChart,
      sourceChart,
      productChart,
      trendChart,
      formatAmount
    }
  }
}
</script>

<style scoped>
.analytics-container {
  padding: 12px;
}

.stat-card {
  margin-bottom: 12px;
}

:deep(.stat-card .el-card__body) {
  padding: 10px 14px;
}

.stat-content {
  display: flex;
  align-items: center;
}

.stat-icon {
  width: 44px;
  height: 44px;
  border-radius: 8px;
  display: flex;
  align-items: center;
  justify-content: center;
  margin-right: 12px;
}

.stat-icon i {
  font-size: 24px;
  color: white;
}

.stat-info {
  flex: 1;
}

.stat-value {
  font-size: 22px;
  font-weight: bold;
  color: #333;
}

.stat-label {
  font-size: 12px;
  color: #666;
  margin-top: 2px;
}

.chart-row {
  margin-top: 12px;
}

.chart-header {
  font-size: 14px;
  font-weight: bold;
}

.chart-container {
  height: 280px;
}

.data-table {
  margin-top: 12px;
}
</style>
