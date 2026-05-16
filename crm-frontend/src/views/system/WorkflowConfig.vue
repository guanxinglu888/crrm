<template>
  <div class="workflow-config-container">
    <el-card class="header-card">
      <div class="header-actions">
        <div class="title-section">
          <h2>工作流配置管理</h2>
          <p class="subtitle">自定义工作流自动化参数和模板管理</p>
        </div>
        <div class="action-buttons">
          <el-button type="primary" @click="initDefaults" :loading="initLoading">
            初始化默认配置
          </el-button>
          <el-button @click="resetToDefaults" :loading="resetLoading">
            重置为默认值
          </el-button>
        </div>
      </div>
    </el-card>

    <!-- R8: 主 Tab 切换（参数配置 / 可视化设计） -->
    <el-tabs v-model="activeTab" class="wf-config-tabs">
      <!-- Tab 1: 参数配置（原有内容） -->
      <el-tab-pane label="⚙️ 参数配置" name="params">
    <el-card class="tabs-card">
      <el-tabs v-model="activeCategory" @tab-change="handleCategoryChange">
        <el-tab-pane label="交付配置" name="delivery">
          <template #label>
            <span class="tab-label">交付配置</span>
          </template>
        </el-tab-pane>
        <el-tab-pane label="回访配置" name="followup">
          <template #label>
            <span class="tab-label">回访配置</span>
          </template>
        </el-tab-pane>
        <el-tab-pane label="续费配置" name="renewal">
          <template #label>
            <span class="tab-label">续费配置</span>
          </template>
        </el-tab-pane>
        <el-tab-pane label="付款配置" name="payment">
          <template #label>
            <span class="tab-label">付款配置</span>
          </template>
        </el-tab-pane>
        <el-tab-pane label="提醒配置" name="reminder">
          <template #label>
            <span class="tab-label">提醒配置</span>
          </template>
        </el-tab-pane>
        <el-tab-pane label="推荐配置" name="recommendation">
          <template #label>
            <span class="tab-label">推荐配置</span>
          </template>
        </el-tab-pane>
        <el-tab-pane label="模板管理" name="templates">
          <template #label>
            <span class="tab-label">模板管理</span>
          </template>
        </el-tab-pane>
      </el-tabs>

      <div v-if="activeCategory !== 'templates'" class="config-list">
        <el-row :gutter="20">
          <el-col :xs="24" :sm="24" :md="12" :lg="12" :xl="12" v-for="config in currentConfigs" :key="config.config_key">
            <div class="config-item" :class="{ 'disabled': !config.is_enabled }">
              <div class="config-header">
                <span class="config-name">{{ config.config_name }}</span>
                <el-tag v-if="config.is_system" type="info" size="small">系统</el-tag>
              </div>
              <div class="config-description" v-if="config.description">
                {{ config.description }}
              </div>
              <div class="config-control">
                <div v-if="config.value_type === 'bool'" class="bool-control">
                  <el-switch
                    v-model="config.config_value"
                    active-value="true"
                    inactive-value="false"
                    @change="handleConfigChange(config)"
                  />
                  <span class="value-label">{{ config.config_value === 'true' ? '已启用' : '已禁用' }}</span>
                </div>

                <div v-else-if="config.value_type === 'int'" class="number-control">
                  <el-input-number
                    v-model="config._editValue"
                    :min="config.min_value || 0"
                    :max="config.max_value || 9999"
                    size="default"
                    controls-position="right"
                    @change="handleNumberChange(config)"
                  />
                  <span class="value-unit" v-if="getUnit(config)">{{ getUnit(config) }}</span>
                </div>

                <div v-else-if="config.value_type === 'float'" class="number-control">
                  <el-input-number
                    v-model="config._editValue"
                    :min="config.min_value || 0"
                    :max="config.max_value || 99999"
                    :precision="2"
                    size="default"
                    controls-position="right"
                    @change="handleNumberChange(config)"
                  />
                  <span class="value-unit" v-if="getUnit(config)">{{ getUnit(config) }}</span>
                </div>

                <div v-else-if="config.value_type === 'select'" class="select-control">
                  <el-select v-model="config._editValue" placeholder="请选择" @change="handleSelectChange(config)">
                    <el-option
                      v-for="option in config._options"
                      :key="option"
                      :label="option"
                      :value="option"
                    />
                  </el-select>
                </div>

                <div v-else class="string-control">
                  <el-input v-model="config._editValue" placeholder="请输入值" @blur="handleStringChange(config)" />
                </div>
              </div>
              <div class="config-footer" v-if="config.min_value !== null && config.min_value !== undefined || config.max_value !== null && config.max_value !== undefined">
                <span class="config-range">
                  范围: {{ config.min_value ?? '无下限' }} ~ {{ config.max_value ?? '无上限' }}
                </span>
              </div>
            </div>
          </el-col>
        </el-row>

        <el-empty v-if="currentConfigs.length === 0" description="暂无配置项" />
      </div>

      <div v-else class="templates-section">
        <el-tabs type="border-card" v-model="activeTemplateTab">
          <el-tab-pane label="交付阶段模板" name="delivery">
            <div class="template-actions">
              <el-button type="primary" @click="showTemplateDialog('delivery')">
                新建交付模板
              </el-button>
            </div>
            <el-table :data="deliveryTemplates" style="width: 100%" stripe border size="default">
              <el-table-column prop="template_name" label="模板名称" min-width="150" show-overflow-tooltip />
              <el-table-column prop="template_category" label="分类" width="120">
                <template #default="{ row }">
                  <el-tag size="small">{{ getCategoryLabel(row.template_category) }}</el-tag>
                </template>
              </el-table-column>
              <el-table-column prop="description" label="描述" min-width="180" show-overflow-tooltip />
              <el-table-column prop="is_default" label="默认" width="80" align="center">
                <template #default="{ row }">
                  <el-tag v-if="row.is_default" type="success" size="small">是</el-tag>
                  <span v-else>否</span>
                </template>
              </el-table-column>
              <el-table-column label="阶段数" width="90" align="center">
                <template #default="{ row }">
                  {{ getPhaseCount(row) }}
                </template>
              </el-table-column>
              <el-table-column label="操作" width="160" fixed="right" align="center">
                <template #default="{ row }">
                  <el-button link type="primary" @click="viewTemplate(row, 'delivery')">查看</el-button>
                  <el-button link type="warning" @click="editTemplate(row, 'delivery')">编辑</el-button>
                  <el-button link type="danger" @click="deleteTemplate(row, 'delivery')">删除</el-button>
                </template>
              </el-table-column>
            </el-table>
            <el-empty v-if="deliveryTemplates.length === 0" description="暂无交付模板" />
          </el-tab-pane>

          <el-tab-pane label="回访计划模板" name="followup">
            <div class="template-actions">
              <el-button type="primary" @click="showTemplateDialog('followup')">
                新建回访模板
              </el-button>
            </div>
            <el-table :data="followupTemplates" style="width: 100%" stripe border size="default">
              <el-table-column prop="template_name" label="模板名称" min-width="150" show-overflow-tooltip />
              <el-table-column prop="template_category" label="分类" width="120">
                <template #default="{ row }">
                  <el-tag size="small">{{ getCategoryLabel(row.template_category) }}</el-tag>
                </template>
              </el-table-column>
              <el-table-column prop="description" label="描述" min-width="180" show-overflow-tooltip />
              <el-table-column prop="is_default" label="默认" width="80" align="center">
                <template #default="{ row }">
                  <el-tag v-if="row.is_default" type="success" size="small">是</el-tag>
                  <span v-else>否</span>
                </template>
              </el-table-column>
              <el-table-column label="操作" width="160" fixed="right" align="center">
                <template #default="{ row }">
                  <el-button link type="primary" @click="viewTemplate(row, 'followup')">查看</el-button>
                  <el-button link type="warning" @click="editTemplate(row, 'followup')">编辑</el-button>
                  <el-button link type="danger" @click="deleteTemplate(row, 'followup')">删除</el-button>
                </template>
              </el-table-column>
            </el-table>
            <el-empty v-if="followupTemplates.length === 0" description="暂无回访模板" />
          </el-tab-pane>

          <el-tab-pane label="续费提醒模板" name="renewal">
            <div class="template-actions">
              <el-button type="primary" @click="showTemplateDialog('renewal')">
                新建续费模板
              </el-button>
            </div>
            <el-table :data="renewalTemplates" style="width: 100%" stripe border size="default">
              <el-table-column prop="template_name" label="模板名称" min-width="150" show-overflow-tooltip />
              <el-table-column label="提醒时间点" min-width="200">
                <template #default="{ row }">
                  <template v-if="row.notice_days_before && row.notice_days_before.length > 0">
                    <el-tag v-for="(day, index) in parseJson(row.notice_days_before)" :key="index" size="small" style="margin-right: 4px; margin-bottom: 4px;">
                      到期前{{ day }}天
                    </el-tag>
                  </template>
                  <span v-else>-</span>
                </template>
              </el-table-column>
              <el-table-column prop="is_default" label="默认" width="80" align="center">
                <template #default="{ row }">
                  <el-tag v-if="row.is_default" type="success" size="small">是</el-tag>
                  <span v-else>否</span>
                </template>
              </el-table-column>
              <el-table-column label="操作" width="130" fixed="right" align="center">
                <template #default="{ row }">
                  <el-button link type="primary" @click="viewTemplate(row, 'renewal')">查看</el-button>
                  <el-button link type="danger" @click="deleteTemplate(row, 'renewal')">删除</el-button>
                </template>
              </el-table-column>
            </el-table>
            <el-empty v-if="renewalTemplates.length === 0" description="暂无续费模板" />
          </el-tab-pane>

          <el-tab-pane label="分期付款模板" name="payment">
            <div class="template-actions">
              <el-button type="primary" @click="showTemplateDialog('payment')">
                新建分期模板
              </el-button>
            </div>
            <el-table :data="paymentTemplates" style="width: 100%" stripe border size="default">
              <el-table-column prop="template_name" label="模板名称" min-width="150" show-overflow-tooltip />
              <el-table-column label="金额范围" width="180">
                <template #default="{ row }">
                  {{ formatAmount(row.min_amount) }} ~ {{ row.max_amount ? formatAmount(row.max_amount) : '无上限' }}
                </template>
              </el-table-column>
              <el-table-column label="分期数" width="90" align="center">
                <template #default="{ row }">
                  {{ getInstallmentCount(row) }}期
                </template>
              </el-table-column>
              <el-table-column prop="is_default" label="默认" width="80" align="center">
                <template #default="{ row }">
                  <el-tag v-if="row.is_default" type="success" size="small">是</el-tag>
                  <span v-else>否</span>
                </template>
              </el-table-column>
              <el-table-column label="操作" width="160" fixed="right" align="center">
                <template #default="{ row }">
                  <el-button link type="primary" @click="viewTemplate(row, 'payment')">查看</el-button>
                  <el-button link type="warning" @click="editTemplate(row, 'payment')">编辑</el-button>
                  <el-button link type="danger" @click="deleteTemplate(row, 'payment')">删除</el-button>
                </template>
              </el-table-column>
            </el-table>
            <el-empty v-if="paymentTemplates.length === 0" description="暂无分期模板" />
          </el-tab-pane>
        </el-tabs>
      </div>
    </el-card>
      </el-tab-pane>

      <!-- Tab 2: 可视化设计（R8 新增） -->
      <el-tab-pane label="🎨 可视化设计" name="designer">
        <div class="designer-tab-content">
          <div class="designer-tip">
            <el-icon color="#6366f1"><InfoFilled /></el-icon>
            <span>拖拽节点设计审批流程，支持开始→审批人→条件分支→结束。设计完成后可保存并生效。</span>
          </div>
          
          <WorkflowDesigner 
            v-model="workflowDesignData"
            :height="'500px'"
            @node-click="onDesignNodeClick"
            @validate="onDesignValidate"
          />

          <div class="designer-actions">
            <el-button type="primary" @click="saveDesignFromDesigner">
              💾 保存流程设计
            </el-button>
            <el-button @click="loadCurrentDesignToDesigner">
              📥 从参数加载
            </el-button>
          </div>
        </div>
      </el-tab-pane>
    </el-tabs>

    <!-- 新建/编辑模板对话框 -->
    <el-dialog
      v-model="templateDialogVisible"
      :title="templateDialogTitle"
      width="700px"
      destroy-on-close
      @close="resetTemplateForm"
    >
      <el-form :model="templateForm" :rules="templateRules" ref="templateFormRef" label-width="110px">
        <el-form-item label="模板名称" prop="template_name">
          <el-input v-model="templateForm.template_name" placeholder="请输入模板名称" maxlength="50" show-word-limit />
        </el-form-item>
        <el-form-item label="模板分类" prop="template_category">
          <el-select v-model="templateForm.template_category" placeholder="请选择分类" style="width: 100%;">
            <el-option label="软件类" value="software" />
            <el-option label="硬件类" value="hardware" />
            <el-option label="项目类" value="project" />
            <el-option label="服务类" value="service" />
            <el-option label="通用" value="general" />
          </el-select>
        </el-form-item>
        <el-form-item label="描述" prop="description">
          <el-input v-model="templateForm.description" type="textarea" rows="3" placeholder="请输入模板描述" maxlength="200" show-word-limit />
        </el-form-item>
        <el-form-item label="设为默认">
          <el-switch v-model="templateForm.is_default" />
          <span class="form-tip">设为默认后新建合同时自动使用此模板</span>
        </el-form-item>

        <!-- 交付阶段特有字段 -->
        <template v-if="currentTemplateType === 'delivery'">
          <el-divider content-position="left">交付阶段设置</el-divider>
          <el-form-item label="阶段列表">
            <div class="phase-list">
              <div v-for="(phase, index) in templateForm.phases" :key="index" class="phase-item">
                <el-input v-model="phase.name" placeholder="阶段名称" style="width: 140px;" />
                <el-input-number v-model="phase.duration" :min="1" :max="365" placeholder="天数" controls-position="right" style="width: 120px;" />
                <el-input v-model="phase.description" placeholder="阶段说明" style="flex: 1;" />
                <el-button type="danger" :icon="DeleteIcon" circle size="small" @click="removePhase(index)" />
              </div>
              <el-button type="primary" plain size="small" @click="addPhase">+ 添加阶段</el-button>
            </div>
          </el-form-item>
        </template>

        <!-- 回访计划特有字段 -->
        <template v-if="currentTemplateType === 'followup'">
          <el-divider content-position="left">回访计划设置</el-divider>
          <el-form-item label="回访安排">
            <div class="schedule-list">
              <div v-for="(item, index) in templateForm.followup_schedule" :key="index" class="schedule-item">
                <el-input-number v-model="item.days_after" :min="1" :max="720" placeholder="第N天" controls-position="right" style="width: 110px;" />
                <el-select v-model="item.type" placeholder="类型" style="width: 100px;">
                  <el-option label="电话" value="phone" />
                  <el-option label="上门" value="visit" />
                  <el-option label="微信" value="wechat" />
                  <el-option label="邮件" value="email" />
                </el-select>
                <el-input v-model="item.content" placeholder="回访内容要点" style="flex: 1;" />
                <el-button type="danger" :icon="DeleteIcon" circle size="small" @click="removeSchedule(index)" />
              </div>
              <el-button type="primary" plain size="small" @click="addSchedule">+ 添加回访项</el-button>
            </div>
          </el-form-item>
        </template>

        <!-- 续费提醒特有字段 -->
        <template v-if="currentTemplateType === 'renewal'">
          <el-divider content-position="left">提醒时间点设置</el-divider>
          <el-form-item label="提前天数">
            <div class="notice-days-list">
              <el-checkbox-group v-model="templateForm.notice_days_before">
                <el-checkbox :label="7" border>7天</el-checkbox>
                <el-checkbox :label="15" border>15天</el-checkbox>
                <el-checkbox :label="30" border>30天</el-checkbox>
                <el-checkbox :label="60" border>60天</el-checkbox>
                <el-checkbox :label="90" border>90天</el-checkbox>
              </el-checkbox-group>
            </div>
          </el-form-item>
        </template>

        <!-- 分期付款特有字段 -->
        <template v-if="currentTemplateType === 'payment'">
          <el-divider content-position="left">分期计划设置</el-divider>
          <el-form-item label="金额范围">
            <el-col :span="11">
              <el-input-number v-model="templateForm.min_amount" :min="0" :precision="2" controls-position="right" placeholder="最低金额" style="width: 100%;" />
            </el-col>
            <el-col :span="2" style="text-align: center;">~</el-col>
            <el-col :span="11">
              <el-input-number v-model="templateForm.max_amount" :min="0" :precision="2" controls-position="right" placeholder="最高金额(留空不限)" style="width: 100%;" />
            </el-col>
          </el-form-item>
          <el-form-item label="分期明细">
            <div class="installment-list">
              <div v-for="(item, index) in templateForm.installments" :key="index" class="installment-item">
                <span class="installment-no">第{{ item.no }}期</span>
                <el-input-number v-model="item.percentage" :min="1" :max="100" :precision="0" controls-position="right" placeholder="比例%" style="width: 100px;">
                  <template #append>%</template>
                </el-input-number>
                <el-input v-model="item.condition" placeholder="触发条件(如:签约后/验收后)" style="flex: 1;" />
                <el-button type="danger" :icon="DeleteIcon" circle size="small" @click="removeInstallment(index)" />
              </div>
              <el-button type="primary" plain size="small" @click="addInstallment">+ 添加分期</el-button>
            </div>
          </el-form-item>
        </template>
      </el-form>
      <template #footer>
        <el-button @click="templateDialogVisible = false">取消</el-button>
        <el-button type="primary" @click="saveTemplate" :loading="saveLoading">保存</el-button>
      </template>
    </el-dialog>

    <!-- 查看模板详情对话框 -->
    <el-dialog v-model="viewDialogVisible" :title="viewDialogTitle" width="650px">
      <div v-if="viewingTemplate" class="template-view">
        <el-descriptions :column="2" border size="default">
          <el-descriptions-item label="模板名称">{{ viewingTemplate.template_name }}</el-descriptions-item>
          <el-descriptions-item label="分类">
            <el-tag size="small">{{ getCategoryLabel(viewingTemplate.template_category) }}</el-tag>
          </el-descriptions-item>
          <el-descriptions-item label="是否默认" :span="2">
            <el-tag v-if="viewingTemplate.is_default" type="success" size="small">是</el-tag>
            <span v-else>否</span>
          </el-descriptions-item>
          <el-descriptions-item label="描述" :span="2">{{ viewingTemplate.description || '-' }}</el-descriptions-item>
        </el-descriptions>

        <div v-if="parseJson(viewingTemplate.phases).length > 0" class="detail-section">
          <h4>交付阶段</h4>
          <el-table :data="parseJson(viewingTemplate.phases)" size="small" stripe border>
            <el-table-column prop="name" label="阶段名称" />
            <el-table-column prop="duration" label="持续天数" width="100" align="center" />
            <el-table-column prop="description" label="阶段说明" />
          </el-table>
        </div>

        <div v-if="parseJson(viewingTemplate.followup_schedule).length > 0" class="detail-section">
          <h4>回访计划</h4>
          <el-table :data="parseJson(viewingTemplate.followup_schedule)" size="small" stripe border>
            <el-table-column label="回访时间" width="120">
              <template #default="{ row }">
                第{{ row.days_after }}天
              </template>
            </el-table-column>
            <el-table-column prop="type" label="方式" width="100">
              <template #default="{ row }">
                {{ { phone: '电话', visit: '上门', wechat: '微信', email: '邮件' }[row.type] || row.type }}
              </template>
            </el-table-column>
            <el-table-column prop="content" label="内容要点" />
          </el-table>
        </div>

        <div v-if="parseJson(viewingTemplate.notice_days_before).length > 0" class="detail-section">
          <h4>续费提醒时间点</h4>
          <div class="notice-days-display">
            <el-tag v-for="(day, index) in parseJson(viewingTemplate.notice_days_before)" :key="index" size="default" style="margin-right: 8px; margin-bottom: 8px;">
              到期前{{ day }}天
            </el-tag>
          </div>
        </div>

        <div v-if="parseJson(viewingTemplate.installments).length > 0" class="detail-section">
          <h4>分期计划</h4>
          <el-table :data="parseJson(viewingTemplate.installments)" size="small" stripe border>
            <el-table-column label="期数" width="70" align="center">
              <template #default="{ row }">
                第{{ row.no }}期
              </template>
            </el-table-column>
            <el-table-column label="占比" width="90" align="center">
              <template #default="{ row }">
                {{ row.percentage }}%
              </template>
            </el-table-column>
            <el-table-column prop="condition" label="触发条件" />
          </el-table>
        </div>

        <div v-if="viewingTemplate.min_amount != null" class="detail-section">
          <h4>金额范围</h4>
          <p>{{ formatAmount(viewingTemplate.min_amount) }} ~ {{ viewingTemplate.max_amount ? formatAmount(viewingTemplate.max_amount) : '无上限' }}</p>
        </div>
      </div>
      <template #footer>
        <el-button @click="viewDialogVisible = false">关闭</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { Delete as DeleteIcon, InfoFilled } from '@element-plus/icons-vue'
import request from '@/api/request'

/* ==================== R8: WorkflowDesigner 集成 ==================== */
import WorkflowDesigner from '@/components/common/WorkflowDesigner.vue'
import type { WorkflowConfig } from '@/components/common/WorkflowDesigner.vue'

const activeCategory = ref('delivery')
const activeTemplateTab = ref('delivery')
const activeTab = ref('params')  // R8: 主 Tab 切换（params / designer）
const configs = ref({})
const initLoading = ref(false)
const resetLoading = ref(false)
const saveLoading = ref(false)

const deliveryTemplates = ref([])
const followupTemplates = ref([])
const renewalTemplates = ref([])
const paymentTemplates = ref([])

const templateDialogVisible = ref(false)
const templateDialogTitle = ref('')
const templateFormRef = ref(null)
const currentTemplateType = ref('')
const editingTemplateId = ref(null)

const viewDialogVisible = ref(false)
const viewDialogTitle = ref('')
const viewingTemplate = ref(null)

const categoryLabelMap = {
  software: '软件类',
  hardware: '硬件类',
  project: '项目类',
  service: '服务类',
  general: '通用',
  payment: '分期'
}

const templateRules = {
  template_name: [
    { required: true, message: '请输入模板名称', trigger: 'blur' },
    { max: 50, message: '名称不能超过50个字符', trigger: 'blur' }
  ],
  template_category: [
    { required: true, message: '请选择分类', trigger: 'change' }
  ]
}

const defaultTemplateForm = () => ({
  template_name: '',
  template_category: '',
  description: '',
  is_default: false,
  phases: [],
  followup_schedule: [],
  notice_days_before: [],
  installments: [],
  min_amount: 0,
  max_amount: null
})

const templateForm = ref(defaultTemplateForm())

const currentConfigs = computed(() => {
  const list = configs.value[activeCategory.value] || []
  return list.map(config => {
    if (config.value_type === 'int' || config.value_type === 'float') {
      config._editValue = Number(config.config_value) || Number(config.default_value) || 0
    } else if (config.value_type === 'select' || config.value_type === 'string') {
      config._editValue = config.config_value || config.default_value || ''
    }

    if (config.options) {
      try {
        config._options = typeof config.options === 'string' ? JSON.parse(config.options) : (Array.isArray(config.options) ? config.options : [])
      } catch {
        config._options = []
      }
    } else {
      config._options = []
    }
    return config
  })
})

function getUnit(config) {
  const unitMap = {
    first_followup_days: '天',
    periodic_followup_days: '天',
    renewal_start_days: '天',
    critical_warning_days: '天',
    followup_overdue_warning_days: '天',
    followup_overdue_critical_days: '天',
    followup_overdue_churn_days: '天',
    opportunity_stage_stagnant_days: '天',
    payment_threshold: '元',
    auto_archive_days: '天',
    reminder_advance_days: '天',
    recommendation_min_score: '分'
  }
  return unitMap[config.config_key] || ''
}

function getCategoryLabel(category) {
  return categoryLabelMap[category] || category || '-'
}

function formatAmount(amount) {
  if (amount == null || amount === '') return '0'
  return Number(amount).toLocaleString('zh-CN', { minimumFractionDigits: 2, maximumFractionDigits: 2 })
}

function getPhaseCount(template) {
  const phases = parseJson(template.phases)
  return Array.isArray(phases) ? phases.length : 0
}

function getInstallmentCount(template) {
  const items = parseJson(template.installments)
  return Array.isArray(items) ? items.length : 0
}

function parseJson(val) {
  if (!val) return []
  try {
    return typeof val === 'string' ? JSON.parse(val) : val
  } catch {
    return Array.isArray(val) ? val : []
  }
}

async function fetchConfigs() {
  try {
    const res = await request.get('/workflow-config/configs')
    if (res.code === 200 || res.success) {
      configs.value = res.data || res.results || {}
    }
  } catch (error) {
    console.error('获取配置失败:', error)
  }
}

async function fetchTemplates() {
  try {
    const [deliveryRes, followupRes, renewalRes, paymentRes] = await Promise.all([
      request.get('/workflow-config/delivery-templates'),
      request.get('/workflow-config/followup-templates'),
      request.get('/workflow-config/renewal-templates'),
      request.get('/workflow-config/payment-templates')
    ])
    if (deliveryRes.code === 200 || deliveryRes.success) deliveryTemplates.value = deliveryRes.data || deliveryRes.results || []
    if (followupRes.code === 200 || followupRes.success) followupTemplates.value = followupRes.data || followupRes.results || []
    if (renewalRes.code === 200 || renewalRes.success) renewalTemplates.value = renewalRes.data || renewalRes.results || []
    if (paymentRes.code === 200 || paymentRes.success) paymentTemplates.value = paymentRes.data || paymentRes.results || []
  } catch (error) {
    console.error('获取模板失败:', error)
  }
}

async function handleConfigChange(config) {
  try {
    await request.put('/v1/workflow-config/config/' + config.config_key + '/', {
      config_value: String(config.config_value)
    })
    ElMessage.success('配置已更新')
  } catch (error) {
    ElMessage.error('更新失败')
    fetchConfigs()
  }
}

async function handleNumberChange(config) {
  config.config_value = String(config._editValue)
  await handleConfigChange(config)
}

async function handleSelectChange(config) {
  config.config_value = config._editValue
  await handleConfigChange(config)
}

async function handleStringChange(config) {
  if (config.config_value !== config._editValue) {
    config.config_value = config._editValue
    await handleConfigChange(config)
  }
}

function handleCategoryChange() {}

async function initDefaults() {
  try {
    await ElMessageBox.confirm(
      '确定要初始化默认配置吗？这将添加所有默认配置项。',
      '初始化确认',
      { confirmButtonText: '确定', cancelButtonText: '取消', type: 'info' }
    )
    initLoading.value = true
    const res = await request.post('/workflow-config/init-defaults', {})
    if (res.code === 200 || res.success) {
      ElMessage.success(res.message || '初始化成功')
      fetchConfigs()
      fetchTemplates()
    } else {
      ElMessage.error(res.message || '初始化失败')
    }
  } catch (error) {
    if (error !== 'cancel') {
      ElMessage.error(error?.response?.data?.message || error?.message || '初始化失败')
    }
  } finally {
    initLoading.value = false
  }
}

async function resetToDefaults() {
  try {
    await ElMessageBox.confirm(
      '确定要重置所有配置为默认值吗？此操作不可恢复。',
      '重置确认',
      { confirmButtonText: '确定重置', cancelButtonText: '取消', type: 'warning' }
    )
    resetLoading.value = true
    const res = await request.post('/workflow-config/reset-defaults', {})
    if (res.code === 200 || res.success) {
      ElMessage.success(res.message || '重置成功')
      fetchConfigs()
    } else {
      ElMessage.error(res.message || '重置失败')
    }
  } catch (error) {
    if (error !== 'cancel') {
      ElMessage.error(error?.response?.data?.message || error?.message || '重置失败')
    }
  } finally {
    resetLoading.value = false
  }
}

function showTemplateDialog(type) {
  currentTemplateType.value = type
  editingTemplateId.value = null
  templateForm.value = defaultTemplateForm()
  templateForm.value.template_category = type === 'payment' ? 'payment' : 'software'

  const titleMap = {
    delivery: '新建交付阶段模板',
    followup: '新建回访计划模板',
    renewal: '新建续费提醒模板',
    payment: '新建分期付款模板'
  }
  templateDialogTitle.value = titleMap[type] || '新建模板'
  templateDialogVisible.value = true
}

function editTemplate(template, type) {
  currentTemplateType.value = type
  editingTemplateId.value = template.id || template.template_id
  templateForm.value = {
    template_name: template.template_name || '',
    template_category: template.template_category || '',
    description: template.description || '',
    is_default: !!template.is_default,
    phases: parseJson(template.phases),
    followup_schedule: parseJson(template.followup_schedule),
    notice_days_before: parseJson(template.notice_days_before),
    installments: parseJson(template.installments),
    min_amount: template.min_amount || 0,
    max_amount: template.max_amount || null
  }

  const titleMap = {
    delivery: '编辑交付阶段模板',
    followup: '编辑回访计划模板',
    renewal: '编辑续费提醒模板',
    payment: '编辑分期付款模板'
  }
  templateDialogTitle.value = titleMap[type] || '编辑模板'
  templateDialogVisible.value = true
}

function viewTemplate(template, type) {
  viewingTemplate.value = template
  viewDialogTitle.value = (template.template_name || '模板') + ' - 详情'
  viewDialogVisible.value = true
}

async function deleteTemplate(template, type) {
  try {
    await ElMessageBox.confirm(
      '确定要删除模板「' + template.template_name + '」吗？',
      '删除确认',
      { confirmButtonText: '确定删除', cancelButtonText: '取消', type: 'warning' }
    )

    const id = template.id || template.template_id
    const urlMap = {
      delivery: '/api/v1/workflow-config/delivery-templates/',
      followup: '/api/v1/workflow-config/followup-templates/',
      renewal: '/api/v1/workflow-config/renewal-templates/',
      payment: '/api/v1/workflow-config/payment-templates/'
    }
    await request.delete(urlMap[type] + id + '/')
    ElMessage.success('删除成功')
    fetchTemplates()
  } catch (error) {
    if (error !== 'cancel') {
      ElMessage.error(error?.response?.data?.message || error?.message || '删除失败')
    }
  }
}

async function saveTemplate() {
  if (!templateFormRef.value) return

  try {
    await templateFormRef.value.validate()
  } catch {
    return
  }

  saveLoading.value = true
  try {
    const payload = { ...templateForm.value }

    const urlMap = {
      delivery: '/api/v1/workflow-config/delivery-templates/',
      followup: '/api/v1/workflow-config/followup-templates/',
      renewal: '/api/v1/workflow-config/renewal-templates/',
      payment: '/api/v1/workflow-config/payment-templates/'
    }

    if (editingTemplateId.value) {
      await request.put(urlMap[currentTemplateType.value] + editingTemplateId.value + '/', payload)
      ElMessage.success('模板更新成功')
    } else {
      await request.post(urlMap[currentTemplateType.value], payload)
      ElMessage.success('模板创建成功')
    }

    templateDialogVisible.value = false
    fetchTemplates()
  } catch (error) {
    ElMessage.error(error?.response?.data?.message || error?.message || '保存失败')
  } finally {
    saveLoading.value = false
  }
}

function resetTemplateForm() {
  templateForm.value = defaultTemplateForm()
  editingTemplateId.value = null
  if (templateFormRef.value) {
    templateFormRef.value.resetFields()
  }
}

// 交付阶段相关操作
function addPhase() {
  templateForm.value.phases.push({ name: '', duration: 7, description: '' })
}
function removePhase(index) {
  templateForm.value.phases.splice(index, 1)
}

// 回访计划相关操作
function addSchedule() {
  templateForm.value.followup_schedule.push({ days_after: 7, type: 'phone', content: '' })
}
function removeSchedule(index) {
  templateForm.value.followup_schedule.splice(index, 1)
}

// 分期付款相关操作
function addInstallment() {
  const nextNo = templateForm.value.installments.length + 1
  templateForm.value.installments.push({ no: nextNo, percentage: 0, condition: '' })
}
function removeInstallment(index) {
  templateForm.value.installments.splice(index, 1)
  // 重新编号
  templateForm.value.installments.forEach((item, idx) => {
    item.no = idx + 1
  })
}

// R8: 设计器数据（v-model 双向绑定）
const workflowDesignData = ref<WorkflowConfig>({
  name: '',
  description: '',
  nodes: [],
  edges: []
})

// R8: 设计器事件处理
function onDesignNodeClick(node: any) {
  /* 点击节点处理 */
}

function onDesignValidate(result: { valid: boolean; errors: string[] }) {
  if (result.valid) {
    ElMessage.success('✅ 流程验证通过！')
  } else {
    ElMessage.warning('⚠️ 发现 ' + result.errors.length + ' 个问题')
  }
}

// R8: 从设计器保存
async function saveDesignFromDesigner() {
  if (!workflowDesignData.value.nodes.length) {
    ElMessage.warning('流程为空，请先设计节点')
    return
  }
  
  try {
    // 将可视化设计转换为后端可接受的格式
    const designPayload = {
      workflow_name: workflowDesignData.value.name || '自定义流程',
      design_json: JSON.stringify(workflowDesignData.value),
      nodes: workflowDesignData.value.nodes,
      edges: workflowDesignData.value.edges
    }
    
    await request.post('/workflow/save-design', designPayload)
    ElMessage.success('流程设计已保存')
    activeTab.value = 'params'  // 切回参数页查看
  } catch (e: any) {
    ElMessage.error(e.message || '保存失败')
  }
}

// R8: 从现有参数加载到设计器
function loadCurrentDesignToDesigner() {
  ElMessage.info('正在从当前配置生成可视化流程图...')
  
  // 尝试调用 API 获取当前流程的设计数据
  request.get('/workflow/current-design').then((res: any) => {
    if (res.code === 200 && res.data) {
      workflowDesignData.value = res.data
      activeTab.value = 'designer'
      ElMessage.success('已加载当前流程到设计器')
    } else {
      // 无数据时使用设计器的默认模板
      workflowDesignData.value = {
        name: '默认审批流程',
        nodes: [],
        edges: []
      }
      activeTab.value = 'designer'
      ElMessage.info('已打开空白设计器（含默认模板）')
    }
  }).catch(() => {
    // API 失败时直接切换到设计器 tab（设计器自身有默认模板）
    workflowDesignData.value = { name: '', description: '', nodes: [], edges: [] }
    activeTab.value = 'designer'
  })
}

onMounted(() => {
  fetchConfigs()
  fetchTemplates()
})
</script>

<style scoped>
.workflow-config-container {
  padding: 12px;
  background-color: #f5f7fa;
  min-height: calc(100vh - 84px);
}

.header-card {
  margin-bottom: 12px;
  border-radius: 8px;
}

.header-actions {
  display: flex;
  justify-content: space-between;
  align-items: center;
  flex-wrap: wrap;
  gap: 10px;
}

.title-section h2 {
  margin: 0 0 6px 0;
  font-size: 20px;
  color: #303133;
  font-weight: 600;
}

.subtitle {
  margin: 0;
  color: #909399;
  font-size: 13px;
}

.action-buttons {
  display: flex;
  gap: 8px;
  flex-shrink: 0;
}

.tabs-card {
  border-radius: 8px;
  min-height: 500px;
}

.tab-label {
  font-size: 13px;
  font-weight: 500;
}

.config-list {
  padding: 12px 0;
}

.config-item {
  background: #fff;
  border: 1px solid #e4e7ed;
  border-radius: 8px;
  padding: 14px;
  margin-bottom: 12px;
  transition: all 0.25s ease;
  box-sizing: border-box;
}

.config-item:hover {
  border-color: #409eff;
  box-shadow: 0 2px 12px rgba(64, 158, 255, 0.12);
}

.config-item.disabled {
  opacity: 0.55;
  pointer-events: none;
}

.config-header {
  display: flex;
  align-items: center;
  gap: 10px;
  margin-bottom: 8px;
}

.config-name {
  font-weight: 600;
  font-size: 15px;
  color: #303133;
}

.config-description {
  font-size: 13px;
  color: #909399;
  margin-bottom: 14px;
  line-height: 1.5;
}

.config-control {
  display: flex;
  align-items: center;
}

.bool-control {
  display: flex;
  align-items: center;
  gap: 12px;
}

.value-label {
  font-size: 13px;
  color: #606266;
}

.number-control {
  display: flex;
  align-items: center;
  gap: 8px;
}

.value-unit {
  font-size: 13px;
  color: #909399;
  white-space: nowrap;
}

.select-control {
  width: 220px;
}

.string-control {
  width: 300px;
}

.config-footer {
  margin-top: 10px;
  padding-top: 8px;
  border-top: 1px dashed #e4e7ed;
}

.config-range {
  font-size: 12px;
  color: #c0c4cc;
  background: #f5f7fa;
  padding: 2px 10px;
  border-radius: 4px;
  display: inline-block;
}

.templates-section {
  padding: 16px 0;
}

.template-actions {
  margin-bottom: 16px;
  display: flex;
  justify-content: flex-end;
}

.form-tip {
  margin-left: 10px;
  color: #909399;
  font-size: 12px;
}

.phase-list,
.schedule-list,
.installment-list {
  width: 100%;
}

.phase-item,
.schedule-item,
.installment-item {
  display: flex;
  align-items: center;
  gap: 10px;
  margin-bottom: 10px;
  flex-wrap: wrap;
}

.installment-no {
  font-weight: 600;
  color: #409eff;
  min-width: 45px;
}

.notice-days-list .el-checkbox {
  margin-right: 10px;
  margin-bottom: 8px;
}

.template-view {
  max-height: 60vh;
  overflow-y: auto;
}

.detail-section {
  margin-top: 20px;
}

.detail-section h4 {
  margin: 0 0 12px 0;
  padding-bottom: 8px;
  border-bottom: 2px solid #409eff;
  color: #303133;
  font-size: 15px;
  font-weight: 600;
}

.notice-days-display {
  padding: 12px 16px;
  background: #f5f7fa;
  border-radius: 6px;
}

.detail-section p {
  color: #606266;
  font-size: 14px;
}

/* ===== R8: WorkflowDesigner 集成 ===== */
.wf-config-tabs { margin-top: 16px; }
.wf-config-tabs :deep(.el-tabs__header) { background: #fafbff; border-radius: 10px; padding: 0 16px; }
.designer-tab-content { padding: 0 0 16px; }
.designer-tip {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 10px 16px;
  background: #eff6ff;
  border-radius: 8px;
  font-size: 13px;
  color: #3b82f6;
  margin-bottom: 14px;
}
.designer-actions {
  display: flex;
  justify-content: center;
  gap: 12px;
  padding-top: 16px;
  border-top: 1px dashed #e5e7eb;
  margin-top: 16px;
}
</style>
