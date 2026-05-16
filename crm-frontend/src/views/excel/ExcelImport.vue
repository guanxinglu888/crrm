<template>
  <div class="excel-import-container">
    <el-card>
      <template #header>
        <div class="card-header">
          <span>Excel导入导出</span>
        </div>
      </template>

      <el-tabs v-model="activeTab">
        <el-tab-pane label="公海客户导入" name="sea">
          <el-upload
            class="upload-area"
            :http-request="handleSeaUpload"
            :before-upload="beforeUpload"
            :show-file-list="false"
            accept=".xls,.xlsx"
            drag>
            <el-icon class="upload-icon"><UploadFilled /></el-icon>
            <div class="upload-text">将Excel文件拖到此处，或<em>点击上传</em></div>
            <template #tip>
              <div class="el-upload__tip">仅支持 .xls 和 .xlsx 格式，表头在第三行（爱企查模板）</div>
            </template>
          </el-upload>

          <el-divider />

          <div class="template-section">
            <h4>导入模板说明</h4>
            <el-alert title="Excel表头在第三行，前两行为标题信息" type="info" :closable="false" />
            <el-table :data="seaTemplateFields" style="width: 100%; margin-top: 10px" border>
              <el-table-column prop="column" label="Excel列名" width="150" />
              <el-table-column prop="field" label="系统字段" width="150" />
              <el-table-column prop="required" label="必填" width="80">
                <template #default="scope">
                  <el-tag :type="scope.row.required ? 'danger' : 'info'" size="small">{{ scope.row.required ? '是' : '否' }}</el-tag>
                </template>
              </el-table-column>
              <el-table-column prop="example" label="示例" />
            </el-table>
            <el-button type="primary" @click="downloadTemplate('sea')" style="margin-top: 15px">
              下载导入模板
            </el-button>
          </div>
        </el-tab-pane>

        <el-tab-pane label="客户信息导入" name="customer">
          <el-upload
            class="upload-area"
            :http-request="handleCustomerUpload"
            :before-upload="beforeUpload"
            :show-file-list="false"
            accept=".xls,.xlsx"
            drag>
            <el-icon class="upload-icon"><UploadFilled /></el-icon>
            <div class="upload-text">将Excel文件拖到此处，或<em>点击上传</em></div>
            <template #tip>
              <div class="el-upload__tip">仅支持 .xls 和 .xlsx 格式，表头在第一行</div>
            </template>
          </el-upload>

          <el-divider />

          <div class="template-section">
            <h4>客户导入字段映射</h4>
            <el-table :data="customerTemplateFields" style="width: 100%; margin-top: 10px" border>
              <el-table-column prop="column" label="Excel列名" width="150" />
              <el-table-column prop="field" label="系统字段" width="150" />
              <el-table-column prop="required" label="必填" width="80">
                <template #default="scope">
                  <el-tag :type="scope.row.required ? 'danger' : 'info'" size="small">{{ scope.row.required ? '是' : '否' }}</el-tag>
                </template>
              </el-table-column>
              <el-table-column prop="example" label="示例" />
            </el-table>
            <el-button type="primary" @click="downloadTemplate('customer')" style="margin-top: 15px">
              下载客户导入模板
            </el-button>
          </div>
        </el-tab-pane>

        <el-tab-pane label="数据导出" name="export">
          <el-form :model="exportForm" label-width="120px">
            <el-form-item label="导出数据类型">
              <el-select v-model="exportForm.type">
                <el-option label="客户数据" value="customer" />
                <el-option label="公海客户" value="sea" />
                <el-option label="线索数据" value="lead" />
                <el-option label="商机数据" value="opportunity" />
                <el-option label="合同数据" value="contract" />
              </el-select>
            </el-form-item>
            <el-form-item label="开始日期">
              <el-date-picker v-model="exportForm.start_date" type="date" value-format="YYYY-MM-DD" />
            </el-form-item>
            <el-form-item label="结束日期">
              <el-date-picker v-model="exportForm.end_date" type="date" value-format="YYYY-MM-DD" />
            </el-form-item>
            <el-form-item>
              <el-button type="primary" @click="exportData">导出数据</el-button>
            </el-form-item>
          </el-form>
        </el-tab-pane>
      </el-tabs>
    </el-card>
  </div>
</template>

<script setup lang="ts">
import { ref } from 'vue'
import { ElMessage } from 'element-plus'
import request from '@/api/request'
import { cleanSearchParams } from '@/utils/formCleaner'

const activeTab = ref('sea')

const exportForm = ref({
  type: 'customer',
  start_date: '',
  end_date: ''
})

const seaTemplateFields = [
  { column: '企业名称', field: 'company_name', required: true, example: '某某科技有限公司' },
  { column: '法定代表人', field: 'legal_person', required: false, example: '张三' },
  { column: '电话', field: 'phone', required: false, example: '13800138000' },
  { column: '统一社会信用代码', field: 'credit_code', required: false, example: '91110000XXXXXXXXXX' },
  { column: '所属行业', field: 'industry', required: false, example: '软件和信息技术服务业' },
  { column: '所属省份', field: 'province', required: false, example: '北京' },
  { column: '所属城市', field: 'city', required: false, example: '北京市' },
  { column: '注册地址', field: 'address', required: false, example: '某某区某某路1号' },
  { column: '门店名称', field: 'store_name', required: false, example: '某某门店' },
  { column: '是否连锁', field: 'is_chain', required: false, example: '1(是)/0(否)' },
  { column: '进入公海原因', field: 'enter_reason', required: false, example: '客户主动放弃' },
]

const customerTemplateFields = [
  { column: '企业名称', field: 'company_name', required: true, example: '某某科技有限公司' },
  { column: '经营状态', field: 'business_status', required: false, example: '开业' },
  { column: '法定代表人', field: 'legal_person', required: false, example: '张三' },
  { column: '注册资本', field: 'registered_capital', required: false, example: '1000万元' },
  { column: '成立日期', field: 'establish_date', required: false, example: '2020-01-01' },
  { column: '电话', field: 'phone', required: false, example: '13800138000' },
  { column: '邮箱', field: 'email', required: false, example: 'test@example.com' },
  { column: '统一社会信用代码', field: 'credit_code', required: false, example: '91110000XXXXXXXXXX' },
  { column: '所属行业', field: 'industry', required: false, example: '软件和信息技术服务业' },
  { column: '所属省份', field: 'province', required: false, example: '北京' },
  { column: '所属城市', field: 'city', required: false, example: '北京市' },
  { column: '注册地址', field: 'address', required: false, example: '某某区某某路1号' },
  { column: '门店名称', field: 'store_name', required: false, example: '某某门店' },
  { column: '是否连锁', field: 'is_chain', required: false, example: '1(是)/0(否)' },
  { column: '联系人', field: 'contact_person', required: false, example: '李四' },
  { column: '等级', field: 'level', required: false, example: 'A/B/C/D' },
  { column: '来源', field: 'source', required: false, example: '手动录入' },
]

const beforeUpload = (file) => {
  const isExcel = file.type === 'application/vnd.ms-excel' ||
                  file.type === 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
  if (!isExcel) {
    ElMessage.error('只能上传Excel文件!')
    return false
  }
  const token = localStorage.getItem('token')
  if (!token) {
    ElMessage.error('请先登录')
    return false
  }
  return true
}

const handleSeaUpload = async ({ file }) => {
  const formData = new FormData()
  formData.append('file', file)

  try {
    const res = await request.post('/excel/import/sea-customers', formData, {
      headers: { 'Content-Type': 'multipart/form-data' }
    })

    if (res.code === 200) {
      const data = res.data
      ElMessage.success('公海客户导入成功' + data.success_count + '条，失败' + data.fail_count + '条')
      if (data.errors && data.errors.length > 0) {
        const errorMsg = data.errors.map(e => '第' + e.row + '行: ' + e.error).join('\n')
        ElMessage.warning(errorMsg)
      }
    } else {
      ElMessage.error(res.message || '导入失败')
    }
  } catch (error) {
    console.error('公海客户上传错误:', error)
    ElMessage.error('导入失败，请重试')
  }
}

const handleCustomerUpload = async ({ file }) => {
  const formData = new FormData()
  formData.append('file', file)

  try {
    const res = await request.post('/excel/import/customers', formData, {
      headers: { 'Content-Type': 'multipart/form-data' }
    })

    if (res.code === 200) {
      const data = res.data
      ElMessage.success('客户信息导入成功' + data.success_count + '条，失败' + data.fail_count + '条')
      if (data.errors && data.errors.length > 0) {
        const errorMsg = data.errors.map(e => '第' + e.row + '行: ' + e.error).join('\n')
        ElMessage.warning(errorMsg)
      }
    } else {
      ElMessage.error(res.message || '导入失败')
    }
  } catch (error) {
    console.error('客户信息上传错误:', error)
    ElMessage.error('导入失败，请重试')
  }
}

const downloadTemplate = (type) => {
  const url = '/api/excel/template/' + type
  window.open(url, '_blank')
}

const exportData = async () => {
  try {
    const params = cleanSearchParams(exportForm.value)
    const response = await request.get('/excel/export/customers', {
      params,
      responseType: 'blob'
    })
    const url = window.URL.createObjectURL(new Blob([response]))
    const link = document.createElement('a')
    link.href = url
    link.setAttribute('download', `customers_export.xlsx`)
    document.body.appendChild(link)
    link.click()
    ElMessage.success('数据导出成功')
  } catch (error) {
    console.error('导出错误:', error)
    ElMessage.error('数据导出失败')
  }
}
</script>

<style scoped>
.excel-import-container { padding: 20px; }
.card-header { display: flex; justify-content: space-between; align-items: center; }

.upload-area {
  width: 400px;
  margin: 0 auto;
}

.upload-icon {
  font-size: 67px;
  color: #8c939d;
  margin: 40px 0 16px;
  line-height: 50px;
}

.upload-text {
  color: #606266;
  font-size: 14px;
}

.upload-text em {
  color: #409eff;
  font-style: normal;
}

.template-section {
  padding: 0 20px;
}

.template-section h4 {
  margin-bottom: 10px;
  color: #333;
}
</style>
