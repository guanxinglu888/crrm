<template>
  <div class="map-container">
    <el-card>
      <template #header>
        <div class="card-header">
          <span>客户地图定位</span>
          <el-form :inline="true">
            <el-form-item label="省份">
              <el-select v-model="filterProvince" placeholder="全部" clearable @change="applyFilters">
                <el-option v-for="p in provinces" :key="p" :label="p" :value="p" />
              </el-select>
            </el-form-item>
            <el-form-item label="客户等级">
              <el-select v-model="filterLevel" placeholder="全部" clearable @change="applyFilters">
                <el-option label="A" value="A" /><el-option label="B" value="B" /><el-option label="C" value="C" /><el-option label="D" value="D" />
              </el-select>
            </el-form-item>
          </el-form>
        </div>
      </template>
      <div class="map-wrapper">
        <div ref="mapRef" class="map"></div>
        <div class="map-sidebar">
          <h4>客户分布统计</h4>
          <el-table :data="distributionData" style="width: 100%" size="small">
            <el-table-column prop="province" label="省份" />
            <el-table-column prop="count" label="数量" width="80" />
          </el-table>
          <el-divider />
          <h4>选中的客户</h4>
          <div v-if="selectedCustomer" class="customer-info">
            <p><strong>企业名称：</strong>{{ selectedCustomer.company_name || '-' }}</p>
            <p><strong>电话：</strong>{{ selectedCustomer.phone || '-' }}</p>
            <p><strong>地址：</strong>{{ selectedCustomer.address || '-' }}</p>
            <p><strong>行业：</strong>{{ selectedCustomer.industry || '-' }}</p>
            <el-button type="primary" size="small" @click="navigateToCustomer">导航</el-button>
          </div>
          <div v-else class="empty-tip">点击地图上的标记查看客户信息</div>
        </div>
      </div>
    </el-card>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted, computed, nextTick, onBeforeUnmount } from 'vue'
import { ElMessage } from 'element-plus'
import request from '@/api/request'
import L from 'leaflet'
import 'leaflet/dist/leaflet.css'

delete L.Icon.Default.prototype._getIconUrl
L.Icon.Default.mergeOptions({
  iconRetinaUrl: 'https://unpkg.com/leaflet@1.9.4/dist/images/marker-icon-2x.png',
  iconUrl: 'https://unpkg.com/leaflet@1.9.4/dist/images/marker-icon.png',
  shadowUrl: 'https://unpkg.com/leaflet@1.9.4/dist/images/marker-shadow.png',
})

const mapRef = ref(null)
let mapInstance = null
let markerGroup = null
const customers = ref([])
const selectedCustomer = ref(null)
const filterProvince = ref('')
const filterLevel = ref('')

const provinceCoords = {
  '北京市':[39.9,116.4],'天津市':[39.1,117.2],'河北省':[38.0,114.5],'山西省':[37.6,112.3],
  '内蒙古自治区':[40.8,111.7],'辽宁省':[41.8,123.4],'吉林省':[43.9,125.3],'黑龙江省':[45.8,126.5],
  '上海市':[31.2,121.5],'江苏省':[32.1,118.8],'浙江省':[29.1,120.2],'安徽省':[31.8,117.3],
  '福建省':[26.1,119.3],'江西省':[27.6,115.9],'山东省':[36.7,117.0],'河南省':[34.8,113.7],
  '湖北省':[30.6,114.3],'湖南省':[27.6,112.0],'广东省':[23.1,113.3],'广西壮族自治区':[22.8,108.3],
  '海南省':[19.2,109.7],'重庆市':[29.6,106.5],'四川省':[30.6,104.1],'贵州省':[26.6,106.7],
  '云南省':[25.0,102.7],'西藏自治区':[29.6,91.1],'陕西省':[34.3,108.9],'甘肃省':[36.1,103.8],
  '青海省':[36.6,101.8],'宁夏回族自治区':[38.5,106.3],'新疆维吾尔自治区':[43.8,87.6],
  '香港特别行政区':[22.3,114.2],'澳门特别行政区':[22.2,113.5],'台湾省':[23.7,121.0]
}

const provinces = computed(() => {
  const ps = new Set(customers.value.map(c => c.province).filter(Boolean))
  return Array.from(ps)
})

const filteredCustomers = computed(() => {
  return customers.value.filter(c => {
    if (filterProvince.value && c.province !== filterProvince.value) return false
    if (filterLevel.value && c.level !== filterLevel.value) return false
    return true
  })
})

const distributionData = computed(() => {
  const dist = {}
  filteredCustomers.value.forEach(c => {
    if (c.province) dist[c.province] = (dist[c.province] || 0) + 1
  })
  return Object.entries(dist).map(([province, count]) => ({province, count})).sort((a, b) => b.count - a.count)
})

const initMap = () => {
  if (!mapRef.value) return
  mapInstance = L.map(mapRef.value).setView([35.8, 104.1], 4)
  L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png', {
    attribution: '&copy; OpenStreetMap contributors', maxZoom: 18
  }).addTo(mapInstance)
  markerGroup = L.layerGroup().addTo(mapInstance)
}

const addMarkers = () => {
  if (!markerGroup) return
  markerGroup.clearLayers()

  const provinceAgg = {}
  filteredCustomers.value.forEach(c => {
    if (!c.province) return
    if (!provinceAgg[c.province]) provinceAgg[c.province] = {province: c.province, count: 0, customers: []}
    provinceAgg[c.province].count++
    provinceAgg[c.province].customers.push(c)
  })

  Object.values(provinceAgg).forEach(item => {
    const coords = provinceCoords[item.province]
    if (!coords) return

    const marker = L.marker(coords)
    marker.bindPopup('<b>' + item.province + '</b><br>客户数: ' + item.count)
    marker.on('click', () => {
      if (item.customers.length > 0) {
        selectedCustomer.value = item.customers[0]
      }
    })
    markerGroup.addLayer(marker)
  })

  if (filterProvince.value && provinceCoords[filterProvince.value]) {
    mapInstance.setView(provinceCoords[filterProvince.value], 7)
  } else {
    mapInstance.setView([35.8, 104.1], 4)
  }
}

const applyFilters = () => { addMarkers() }

const navigateToCustomer = () => {
  const customer = selectedCustomer.value
  if (customer?.province && provinceCoords[customer.province]) {
    const [lat, lng] = provinceCoords[customer.province]
    window.open('https://uri.amap.com/marker?position=' + lng + ',' + lat + '&name=' + encodeURIComponent(customer.company_name || ''))
  } else if (customer?.address) {
    window.open('https://uri.amap.com/search?keyword=' + encodeURIComponent(customer.address))
  } else {
    ElMessage.warning('该客户暂无位置信息')
  }
}

const fetchCustomers = async () => {
  try {
    const res = await getCustomerList({page:1, size:500, status:1})
    customers.value = res.data?.items || []
    addMarkers()
  } catch(e) {
    ElMessage.error('获取客户数据失败')
  }
}

onMounted(async () => {
  await nextTick()
  initMap()
  fetchCustomers()
})

onBeforeUnmount(() => {
  if (mapInstance) { mapInstance.remove(); mapInstance = null }
})
</script>

<style scoped>
.map-container { padding: 12px; }
.card-header { display: flex; justify-content: space-between; align-items: center; }
.map-wrapper { display: flex; gap: 12px; height: 600px; }
.map { flex: 1; border-radius: 8px; min-height: 500px; }
.map-sidebar { width: 300px; overflow-y: auto; }
.map-sidebar h4 { margin-bottom: 8px; color: #333; }
.customer-info { padding: 12px; background: #f9f9f9; border-radius: 8px; }
.customer-info p { margin-bottom: 6px; font-size: 13px; color: #666; }
.customer-info p strong { color: #333; }
.empty-tip { padding: 15px; text-align: center; color: #999; }
</style>
