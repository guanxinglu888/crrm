<template>
  <div class="system-config-container">
    <el-card class="header-card">
      <div class="header-actions">
        <div class="title-section">
          <h2>⚙️ 系统配置</h2>
          <p class="subtitle">自定义公司信息、打印设置，让系统更符合您的业务需求</p>
        </div>
        <div class="action-buttons">
          <el-button type="primary" @click="initDefaults" :loading="initLoading">
            <el-icon><Refresh /></el-icon> 初始化默认配置
          </el-button>
          <el-button @click="exportConfig">
            <el-icon><Download /></el-icon> 导出配置
          </el-button>
          <el-button @click="showImportDialog = true">
            <el-icon><Upload /></el-icon> 导入配置
          </el-button>
        </div>
      </div>
    </el-card>

    <el-card class="tabs-card">
      <el-tabs v-model="activeTab" @tab-change="handleTabChange">
        <el-tab-pane label="🏢 公司信息" name="company">
          <template #label>
            <span class="tab-label">🏢 公司信息</span>
          </template>
        </el-tab-pane>
        <el-tab-pane label="🖨️ 打印设置" name="print">
          <template #label>
            <span class="tab-label">🖨️ 打印设置</span>
          </template>
        </el-tab-pane>
        <el-tab-pane label="📄 合同报价" name="document">
          <template #label>
            <span class="tab-label">📄 合同报价</span>
          </template>
        </el-tab-pane>
      </el-tabs>

      <div class="config-content">
        <div v-if="activeTab === 'company'" class="config-section">
          <div class="section-header">
            <h3>公司基本信息</h3>
            <p class="section-desc">这些信息将显示在打印模板、合同和报价单上</p>
          </div>
          <el-form :model="companyForm" label-width="120px" class="config-form">
            <el-row :gutter="20">
              <el-col :xs="24" :sm="12" :md="12" :lg="12" :xl="12">
                <el-form-item label="公司名称">
                  <el-input v-model="companyForm.company_name" placeholder="请输入公司名称" />
                </el-form-item>
              </el-col>
              <el-col :xs="24" :sm="12" :md="12" :lg="12" :xl="12">
                <el-form-item label="公司简称">
                  <el-input v-model="companyForm.company_short_name" placeholder="请输入公司简称" />
                </el-form-item>
              </el-col>
            </el-row>

            <el-form-item label="公司地址">
              <el-input v-model="companyForm.company_address" placeholder="请输入公司地址" />
            </el-form-item>

            <el-row :gutter="20">
              <el-col :xs="24" :sm="12" :md="12" :lg="12" :xl="12">
                <el-form-item label="联系电话">
                  <el-input v-model="companyForm.company_phone" placeholder="请输入联系电话" />
                </el-form-item>
              </el-col>
              <el-col :xs="24" :sm="12" :md="12" :lg="12" :xl="12">
                <el-form-item label="传真">
                  <el-input v-model="companyForm.company_fax" placeholder="请输入传真" />
                </el-form-item>
              </el-col>
            </el-row>

            <el-row :gutter="20">
              <el-col :xs="24" :sm="12" :md="12" :lg="12" :xl="12">
                <el-form-item label="邮箱">
                  <el-input v-model="companyForm.company_email" placeholder="请输入邮箱" />
                </el-form-item>
              </el-col>
              <el-col :xs="24" :sm="12" :md="12" :lg="12" :xl="12">
                <el-form-item label="网址">
                  <el-input v-model="companyForm.company_website" placeholder="请输入网址" />
                </el-form-item>
              </el-col>
            </el-row>

            <el-row :gutter="20">
              <el-col :xs="24" :sm="12" :md="12" :lg="12" :xl="12">
                <el-form-item label="开户银行">
                  <el-input v-model="companyForm.bank_name" placeholder="请输入开户银行" />
                </el-form-item>
              </el-col>
              <el-col :xs="24" :sm="12" :md="12" :lg="12" :xl="12">
                <el-form-item label="银行账号">
                  <el-input v-model="companyForm.bank_account" placeholder="请输入银行账号" />
                </el-form-item>
              </el-col>
            </el-row>

            <el-form-item label="公司Logo">
              <div class="logo-upload">
                <el-input v-model="companyForm.company_logo" placeholder="Logo图片URL" />
                <div class="logo-preview" v-if="companyForm.company_logo">
                  <img :src="companyForm.company_logo" alt="Logo预览" />
                </div>
              </div>
            </el-form-item>

            <el-form-item>
              <el-button type="primary" @click="saveCompanyInfo" :loading="saving">
                <el-icon><Check /></el-icon> 保存公司信息
              </el-button>
            </el-form-item>
          </el-form>
        </div>

        <div v-if="activeTab === 'print'" class="config-section">
          <div class="section-header">
            <h3>打印设置</h3>
            <p class="section-desc">配置打印模板的默认样式和显示选项</p>
          </div>
          <el-form :model="printForm" label-width="150px" class="config-form">
            <el-form-item label="默认打印模板">
              <el-select v-model="printForm.print_default_template" placeholder="请选择默认模板">
                <el-option label="经典模板" value="classic" />
                <el-option label="现代模板" value="modern" />
                <el-option label="简约模板" value="minimal" />
              </el-select>
            </el-form-item>

            <el-form-item label="显示公司Logo">
              <el-switch
                v-model="printForm.print_show_logo"
                :active-value="'true'"
                :inactive-value="'false'"
              />
              <span class="form-tip">开启后打印时会在页眉显示公司Logo</span>
            </el-form-item>

            <el-form-item label="显示公司信息">
              <el-switch
                v-model="printForm.print_show_company_info"
                :active-value="'true'"
                :inactive-value="'false'"
              />
              <span class="form-tip">开启后打印时会在页眉显示公司联系信息</span>
            </el-form-item>

            <el-form-item label="显示页脚">
              <el-switch
                v-model="printForm.print_show_footer"
                :active-value="'true'"
                :inactive-value="'false'"
              />
              <span class="form-tip">开启后打印时会在页脚显示页码和打印日期</span>
            </el-form-item>

            <el-form-item label="水印">
              <el-input v-model="printForm.print_watermark" placeholder="输入水印文字（留空则不显示）" />
            </el-form-item>

            <el-form-item>
              <el-button type="primary" @click="savePrintSettings" :loading="saving">
                <el-icon><Check /></el-icon> 保存打印设置
              </el-button>
            </el-form-item>
          </el-form>

          <el-divider />

          <div class="section-header">
            <h3>模板预览</h3>
            <p class="section-desc">预览不同模板的打印效果</p>
          </div>
          <div class="template-preview">
            <el-radio-group v-model="previewTemplate" size="large">
              <el-radio-button label="classic">经典模板</el-radio-button>
              <el-radio-button label="modern">现代模板</el-radio-button>
              <el-radio-button label="minimal">简约模板</el-radio-button>
            </el-radio-group>
            <div class="preview-box">
              <p class="preview-note">点击下方按钮预览打印效果</p>
              <el-button type="primary" plain @click="previewPrint">
                <el-icon><View /></el-icon> 预览打印效果
              </el-button>
            </div>
          </div>
        </div>

        <div v-if="activeTab === 'document'" class="config-section">
          <div class="section-header">
            <h3>合同与报价单设置</h3>
            <p class="section-desc">配置合同和报价单的前言、条款等文本内容</p>
          </div>
          <el-form :model="documentForm" label-width="120px" class="config-form">
            <el-form-item label="合同前言">
              <el-input
                v-model="documentForm.contract_intro"
                type="textarea"
                :rows="4"
                placeholder="请输入合同前言内容，显示在合同正文之前"
              />
              <div class="input-tip">支持多行文本，将显示在合同正文之前</div>
            </el-form-item>

            <el-form-item label="报价单前言">
              <el-input
                v-model="documentForm.quotation_intro"
                type="textarea"
                :rows="4"
                placeholder="请输入报价单前言内容，显示在报价单正文之前"
              />
              <div class="input-tip">支持多行文本，将显示在报价单正文之前</div>
            </el-form-item>

            <el-form-item label="付款条款">
              <el-input
                v-model="documentForm.payment_terms"
                type="textarea"
                :rows="3"
                placeholder="请输入默认付款条款"
              />
            </el-form-item>

            <el-form-item label="售后服务">
              <el-input
                v-model="documentForm.after_sales_service"
                type="textarea"
                :rows="3"
                placeholder="请输入售后服务条款"
              />
            </el-form-item>

            <el-form-item>
              <el-button type="primary" @click="saveDocumentSettings" :loading="saving">
                <el-icon><Check /></el-icon> 保存文档设置
              </el-button>
            </el-form-item>
          </el-form>
        </div>
      </div>
    </el-card>

    <el-dialog v-model="showImportDialog" title="导入配置" width="500px">
      <el-upload
        class="config-upload"
        drag
        :action="importUrl"
        :headers="uploadHeaders"
        :on-success="handleImportSuccess"
        :on-error="handleImportError"
        accept=".json"
      >
        <el-icon class="el-icon--upload"><UploadFilled /></el-icon>
        <div class="el-upload__text">将配置文件拖到此处，或<em>点击上传</em></div>
        <template #tip>
          <div class="el-upload__tip">只能上传json文件</div>
        </template>
      </el-upload>
    </el-dialog>

    <el-dialog v-model="showPreviewDialog" title="打印预览" width="800px" fullscreen>
      <div class="preview-content">
        <iframe :src="previewUrl" frameborder="0" class="preview-iframe"></iframe>
      </div>
    </el-dialog>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import {
  Refresh,
  Download,
  Upload,
  Check,
  View,
  UploadFilled
} from '@element-plus/icons-vue'
import axios from 'axios'

const api = axios.create({
  baseURL: '/api'
})

const activeTab = ref('company')
const saving = ref(false)
const initLoading = ref(false)
const showImportDialog = ref(false)
const showPreviewDialog = ref(false)
const previewTemplate = ref('classic')
const previewUrl = ref('')

const companyForm = reactive({
  company_name: '',
  company_short_name: '',
  company_address: '',
  company_phone: '',
  company_fax: '',
  company_email: '',
  company_website: '',
  bank_name: '',
  bank_account: '',
  company_logo: ''
})

const printForm = reactive({
  print_default_template: 'classic',
  print_show_logo: 'true',
  print_show_company_info: 'true',
  print_show_footer: 'true',
  print_watermark: ''
})

const documentForm = reactive({
  contract_intro: '',
  quotation_intro: '',
  payment_terms: '',
  after_sales_service: ''
})

const importUrl = '/api/system-config/import'
const uploadHeaders = {
  Authorization: 'Bearer ' + (localStorage.getItem('token') || '')
}

const loadConfig = async () => {
  try {
    const response = await api.get('/system-config/list')
    const data = response.data?.data || {}

    // 后端返回的是分组对象，需要扁平化处理
    const configs = []
    if (typeof data === 'object' && !Array.isArray(data)) {
      Object.values(data).forEach(group => {
        if (Array.isArray(group)) {
          configs.push(...group)
        }
      })
    } else if (Array.isArray(data)) {
      configs.push(...data)
    }

    configs.forEach(config => {
      if (config.config_key in companyForm) {
        companyForm[config.config_key] = config.config_value
      }
      if (config.config_key in printForm) {
        printForm[config.config_key] = config.config_value
      }
      if (config.config_key in documentForm) {
        documentForm[config.config_key] = config.config_value
      }
    })
  } catch (error) {
    console.error('加载配置失败:', error)
  }
}

const saveCompanyInfo = async () => {
  saving.value = true
  try {
    const configs = Object.entries(companyForm).map(([key, value]) => ({
      config_key: key,
      config_value: value
    }))

    await api.post('/system-config/batch-update', { configs })
    ElMessage.success('公司信息保存成功')
  } catch (error) {
    ElMessage.error('保存失败: ' + (error.response?.data?.message || error.message))
  } finally {
    saving.value = false
  }
}

const savePrintSettings = async () => {
  saving.value = true
  try {
    const configs = Object.entries(printForm).map(([key, value]) => ({
      config_key: key,
      config_value: value
    }))

    await api.post('/system-config/batch-update', { configs })
    ElMessage.success('打印设置保存成功')
  } catch (error) {
    ElMessage.error('保存失败: ' + (error.response?.data?.message || error.message))
  } finally {
    saving.value = false
  }
}

const saveDocumentSettings = async () => {
  saving.value = true
  try {
    const configs = Object.entries(documentForm).map(([key, value]) => ({
      config_key: key,
      config_value: value
    }))

    await api.post('/system-config/batch-update', { configs })
    ElMessage.success('文档设置保存成功')
  } catch (error) {
    ElMessage.error('保存失败: ' + (error.response?.data?.message || error.message))
  } finally {
    saving.value = false
  }
}

const initDefaults = async () => {
  try {
    await ElMessageBox.confirm(
      '确定要初始化默认配置吗？这将重置所有配置为系统默认值。',
      '初始化确认',
      {
        confirmButtonText: '确定',
        cancelButtonText: '取消',
        type: 'warning'
      }
    )

    initLoading.value = true
    await api.post('/system-config/init-defaults')
    ElMessage.success('默认配置初始化成功')
    await loadConfig()
  } catch (error) {
    if (error !== 'cancel') {
      ElMessage.error('初始化失败: ' + (error.response?.data?.message || error.message))
    }
  } finally {
    initLoading.value = false
  }
}

const exportConfig = async () => {
  try {
    const response = await api.get('/system-config/list', {
      responseType: 'blob'
    })

    const blob = new Blob([JSON.stringify(response.data, null, 2)], { type: 'application/json' })
    const url = window.URL.createObjectURL(blob)
    const link = document.createElement('a')
    link.href = url
    link.download = 'system-config-' + new Date().toISOString().split('T')[0] + '.json'
    link.click()
    window.URL.revokeObjectURL(url)

    ElMessage.success('配置导出成功')
  } catch (error) {
    ElMessage.error('导出失败')
  }
}

const handleImportSuccess = (response) => {
  if (response.success) {
    ElMessage.success('配置导入成功')
    showImportDialog.value = false
    loadConfig()
  } else {
    ElMessage.error(response.message || '导入失败')
  }
}

const handleImportError = () => {
  ElMessage.error('导入失败，请检查文件格式')
}

const handleTabChange = () => {
  // Tab切换时可以添加特定逻辑
}

const previewPrint = () => {
  const template = previewTemplate.value
  previewUrl.value = '/print-preview?template=' + template + '&type=preview'
  showPreviewDialog.value = true
}

onMounted(() => {
  loadConfig()
})
</script>

<style scoped>
.system-config-container {
  padding: 12px;
  background-color: #f5f7fa;
  min-height: 100vh;
}

.header-card {
  margin-bottom: 12px;
}

.header-actions {
  display: flex;
  justify-content: space-between;
  align-items: center;
  flex-wrap: wrap;
  gap: 10px;
}

.title-section h2 {
  margin: 0 0 5px 0;
  font-size: 20px;
  color: #303133;
}

.subtitle {
  margin: 0;
  color: #909399;
  font-size: 13px;
}

.action-buttons {
  display: flex;
  gap: 8px;
  flex-wrap: wrap;
}

.tabs-card {
  min-height: calc(100vh - 180px);
}

.config-content {
  padding: 15px 0;
}

.config-section {
  animation: fadeIn 0.3s ease-in-out;
}

@keyframes fadeIn {
  from {
    opacity: 0;
    transform: translateY(10px);
  }
  to {
    opacity: 1;
    transform: translateY(0);
  }
}

.section-header {
  margin-bottom: 20px;
  padding-bottom: 10px;
  border-bottom: 1px solid #ebeef5;
}

.section-header h3 {
  margin: 0 0 5px 0;
  font-size: 18px;
  color: #303133;
}

.section-desc {
  margin: 0;
  color: #909399;
  font-size: 14px;
}

.config-form {
  max-width: 800px;
}

.form-tip {
  margin-left: 10px;
  color: #909399;
  font-size: 12px;
}

.input-tip {
  color: #909399;
  font-size: 12px;
  margin-top: 5px;
}

.logo-upload {
  display: flex;
  gap: 15px;
  align-items: flex-start;
}

.logo-upload .el-input {
  flex: 1;
}

.logo-preview {
  width: 100px;
  height: 100px;
  border: 1px dashed #dcdfe6;
  border-radius: 4px;
  display: flex;
  align-items: center;
  justify-content: center;
  overflow: hidden;
  background: #fafafa;
}

.logo-preview img {
  max-width: 100%;
  max-height: 100%;
  object-fit: contain;
}

.template-preview {
  margin-top: 20px;
}

.preview-box {
  margin-top: 15px;
  padding: 30px;
  background: #f5f7fa;
  border-radius: 8px;
  text-align: center;
}

.preview-note {
  color: #909399;
  margin-bottom: 15px;
}

.preview-content {
  height: calc(100vh - 120px);
}

.preview-iframe {
  width: 100%;
  height: 100%;
  background: white;
}

.config-upload {
  width: 100%;
}
</style>
