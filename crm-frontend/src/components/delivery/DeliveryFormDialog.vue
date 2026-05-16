<template>
  <el-dialog :model-value="visible" :title="mode === 'edit' ? '编辑交付' : '新建交付'" width="900px" top="5vh" destroy-on-close @update:model-value="handleVisibleChange">
    <el-alert v-if="mode === 'create' && form?.project_no" title="项目编号已自动生成: " + form.project_no type="success" :closable="false" show-icon style="margin-bottom:16px" />
    <el-tabs v-model="deliveryFormTab" type="border-card">

      <!-- Tab1: 基本信息 -->
      <el-tab-pane label="📋 基本信息" name="basic">
        <el-form :model="form" label-width="110px">
          <el-row :gutter="16">
            <el-col :span="12">
              <el-form-item label="项目编号">
                <el-input v-model="form.project_no" disabled placeholder="自动生成">
                  <template #prefix><el-icon><Document /></el-icon></template>
                </el-input>
                <div class="form-tip">系统自动生成，不可修改</div>
              </el-form-item>
            </el-col>
            <el-col :span="12">
              <el-form-item label="项目名称">
                <el-input v-model="form.project_name" placeholder="输入项目名称" />
              </el-form-item>
            </el-col>
          </el-row>
          <el-row :gutter="16">
            <el-col :span="12">
              <el-form-item label="客户">
                <el-select v-model="form.customer_id" filterable placeholder="选择客户" style="width:100%">
                  <el-option v-for="c in customerOptions" :key="c.id" :label="c.company_name" :value="c.id" />
                </el-select>
              </el-form-item>
            </el-col>
            <el-col :span="12">
              <el-form-item label="关联合同">
                <el-select v-model="form.contract_id" filterable clearable placeholder="选择合同" style="width:100%">
                  <el-option v-for="ct in contractOptions" :key="ct.id" :label="ct.contract_no+' '+ct.contract_name" :value="ct.id" />
                </el-select>
              </el-form-item>
            </el-col>
          </el-row>
          <el-row :gutter="16">
            <el-col :span="12">
              <el-form-item label="负责人">
                <el-select v-model="form.manager_id" filterable clearable placeholder="选择项目经理" style="width:100%">
                  <el-option v-for="m in managerOptions" :key="m.id" :label="m.name" :value="m.id" />
                </el-select>
              </el-form-item>
            </el-col>
            <el-col :span="12">
              <el-form-item label="交付类型">
                <el-select v-model="form.delivery_type" style="width:100%">
                  <el-option label="软件部署" value="软件部署" /><el-option label="硬件交付" value="硬件交付" /><el-option label="混合交付" value="混合交付" /><el-option label="服务实施" value="服务实施" />
                </el-select>
              </el-form-item>
            </el-col>
          </el-row>
          <el-row :gutter="16">
            <el-col :span="8">
              <el-form-item label="优先级">
                <el-select v-model="form.priority" style="width:100%">
                  <el-option label="高" value="高" /><el-option label="中" value="中" /><el-option label="低" value="低" />
                </el-select>
              </el-form-item>
            </el-col>
            <el-col :span="8">
              <el-form-item label="状态">
                <el-select v-model="form.status" style="width:100%">
                  <el-option label="未开始" :value="0" />
                  <el-option label="进行中" :value="1" />
                  <el-option label="已暂停" :value="2" />
                  <el-option label="已完成" :value="3" />
                  <el-option label="已取消" :value="4" />
                </el-select>
              </el-form-item>
            </el-col>
            <el-col :span="8">
              <el-form-item label="当前进度">
                <div class="progress-wrapper">
                  <el-slider v-model="form.progress" :min="0" :max="100" :format-tooltip="(val) => val + '%'" />
                  <span class="progress-label" :style="{color: progressColor(form.progress||0)}">{{ form.progress || 0 }}%</span>
                </div>
              </el-form-item>
            </el-col>
          </el-row>
          <el-divider content-position="left">计划周期</el-divider>
          <el-row :gutter="16">
            <el-col :span="12">
              <el-form-item label="计划开始日期"><el-date-picker v-model="form.plan_start_date" type="date" value-format="YYYY-MM-DD" placeholder="开始日期" style="width:100%" /></el-form-item>
            </el-col>
            <el-col :span="12">
              <el-form-item label="计划结束日期"><el-date-picker v-model="form.plan_end_date" type="date" value-format="YYYY-MM-DD" placeholder="结束日期(默认30天后)" style="width:100%" /></el-form-item>
              <div class="form-tip">默认为开始日期后30天</div>
            </el-col>
          </el-row>
          <el-divider content-position="left">实际周期</el-divider>
          <el-row :gutter="16">
            <el-col :span="12">
              <el-form-item label="实际开始日期"><el-date-picker v-model="form.actual_start_date" type="date" value-format="YYYY-MM-DD" placeholder="可选，项目实际启动时填写" style="width:100%" /></el-form-item>
            </el-col>
            <el-col :span="12">
              <el-form-item label="实际结束日期"><el-date-picker v-model="form.actual_end_date" type="date" value-format="YYYY-MM-DD" placeholder="可选，项目完成时填写" style="width:100%" /></el-form-item>
            </el-col>
          </el-row>
        </el-form>
      </el-tab-pane>

      <!-- Tab2: 进度与里程碑 -->
      <el-tab-pane label="📊 进度与里程碑" name="milestone">
        <el-form :model="form" label-width="110px">
          <el-form-item label="整体进度">
            <div class="progress-section">
              <el-slider v-model="form.progress" :min="0" :max="100" :step="5" :show-stops="true" :format-tooltip="(val) => val + '%'" :color="getProgressGradient(form.progress||0)" />
              <div class="progress-status-text" :class="'status-' + getProgressStatusClass(form.progress||0)">
                {{ getProgressStatusText(form.progress||0) }}
              </div>
            </div>
          </el-form-item>

          <el-divider content-position="left">
            里程碑管理
            <el-button type="primary" size="small" style="margin-left:12px" @click="addMilestone">+ 添加里程碑</el-button>
          </el-divider>

          <div class="milestone-list">
            <div v-if="!form.milestones || form.milestones.length === 0" class="milestone-empty">
              <el-empty description="暂无里程碑，点击上方按钮添加" :image-size="80" />
            </div>
            <div v-for="(ms, idx) in (form.milestones || [])" :key="idx" class="milestone-item" :class="{'milestone-completed': ms.status === 'done'}">
              <div class="milestone-header">
                <div class="milestone-index">{{ idx + 1 }}</div>
                <div class="milestone-info">
                  <el-input v-model="ms.name" placeholder="里程碑名称（如：需求确认、开发完成、UAT测试通过）" size="default" style="width:280px" />
                  <el-tag :type="ms.status === 'done' ? 'success' : ms.status === 'running' ? 'primary' : 'info'" size="small" effect="dark" style="margin-left:8px">
                    {{ ms.status === 'done' ? '已完成' : ms.status === 'running' ? '进行中' : '未开始' }}
                  </el-tag>
                </div>
                <div class="milestone-actions">
                  <el-button v-if="ms.status !== 'done'" type="success" link size="small" @click="completeMilestone(idx)" title="标记完成">
                    <el-icon><CircleCheck /></el-icon> 完成
                  </el-button>
                  <el-button type="danger" link size="small" @click="removeMilestone(idx)" title="删除">
                    <el-icon><Delete /></el-icon> 删除
                  </el-button>
                </div>
              </div>
              <div class="milestone-detail">
                <el-row :gutter="12">
                  <el-col :span="8">
                    <div class="milestone-field">
                      <label>计划完成时间</label>
                      <el-date-picker v-model="ms.plan_date" type="date" value-format="YYYY-MM-DD" placeholder="计划日期" size="small" style="width:100%" />
                    </div>
                  </el-col>
                  <el-col :span="8">
                    <div class="milestone-field">
                      <label>实际完成时间</label>
                      <el-date-picker v-model="ms.actual_date" type="date" value-format="YYYY-MM-DD" placeholder="实际日期" size="small" style="width:100%" :disabled="ms.status !== 'done'" />
                    </div>
                  </el-col>
                  <el-col :span="8">
                    <div class="milestone-field">
                      <label>备注</label>
                      <el-input v-model="ms.remark" placeholder="备注说明" size="small" />
                    </div>
                  </el-col>
                </el-row>
              </div>
            </div>
          </div>
        </el-form>
      </el-tab-pane>

      <!-- Tab3: 验收与文档 -->
      <el-tab-pane label="📝 验收与文档" name="acceptance">
        <el-form :model="form" label-width="110px">
          <el-divider content-position="left">验收标准</el-divider>
          <el-form-item label="验收标准">
            <el-input v-model="form.acceptance_criteria" type="textarea" :rows="3" placeholder="详细描述项目的验收标准和要求&#10;例如：功能完整性、性能指标、安全合规等" />
          </el-form-item>

          <el-divider content-position="left">风险说明</el-divider>
          <el-form-item label="风险说明">
            <el-input v-model="form.risk_notes" type="textarea" :rows="2" placeholder="项目可能存在的风险及应对措施" />
          </el-form-item>

          <el-divider content-position="left">
            交付物清单
            <el-button type="primary" size="small" style="margin-left:12px" @click="addDeliverable">+ 添加交付物</el-button>
          </el-divider>
          <div class="deliverable-list">
            <div v-if="!form.deliverables || form.deliverables.length === 0" class="deliverable-empty">
              <el-empty description="暂无交付物，点击上方按钮添加" :image-size="60" />
            </div>
            <div v-for="(dv, idx) in (form.deliverables || [])" :key="idx" class="deliverable-item">
              <el-input v-model="dv.name" placeholder="交付物名称（如：源代码、部署文档、用户手册）" style="flex:1;margin-right:8px" />
              <el-select v-model="dv.type" placeholder="类型" size="default" style="width:120px;margin-right:8px">
                <el-option label="文档" value="文档" /><el-option label="软件" value="软件" /><el-option label="硬件" value="硬件" /><el-option label="服务" value="服务" /><el-option label="其他" value="其他" />
              </el-select>
              <el-tag :type="dv.completed ? 'success' : 'warning'" size="small" effect="dark" style="margin-right:8px;cursor:pointer" @click="dv.completed = !dv.completed">
                {{ dv.completed ? '已交付' : '待交付' }}
              </el-tag>
              <el-button type="danger" link size="small" @click="removeDeliverable(idx)">
                <el-icon><Delete /></el-icon>
              </el-button>
            </div>
          </div>

          <el-divider content-position="left">项目总结</el-divider>
          <el-form-item label="项目总结">
            <el-input v-model="form.project_summary" type="textarea" :rows="3" placeholder="项目完成后填写：总结经验教训、关键成果、改进建议等" />
          </el-form-item>

          <el-divider content-position="left">备注</el-divider>
          <el-form-item label="备注">
            <el-input v-model="form.remark" type="textarea" :rows="2" placeholder="其他备注信息" />
          </el-form-item>
        </el-form>
      </el-tab-pane>

    </el-tabs>
    <template #footer>
      <div class="dialog-footer-nav">
        <div class="nav-buttons">
          <el-button :disabled="deliveryFormTab==='basic'" @click="prevDeliveryTab">
            <el-icon><ArrowLeft /></el-icon> 上一步
          </el-button>
          <el-button :disabled="deliveryFormTab==='acceptance'" type="info" @click="nextDeliveryTab">
            下一步 <el-icon><ArrowRight /></el-icon>
          </el-button>
        </div>
        <div class="action-buttons">
          <el-button @click="handleCancel">取消</el-button>
          <el-button type="primary" @click="submitForm">确定保存</el-button>
        </div>
      </div>
    </template>
  </el-dialog>
</template>

<script setup lang="ts">
import { ref, watch } from 'vue'
import request from '@/api/request'
import { updateDelivery, createDelivery } from '@/api/delivery'
import { ElMessage } from 'element-plus'
import { Document, CircleCheck, Delete, ArrowLeft, ArrowRight } from '@element-plus/icons-vue'

const props = defineProps<{
  visible: boolean
  mode: 'create' | 'edit'
  editData: any
  customerOptions: any[]
  contractOptions: any[]
  managerOptions: any[]
}>()

const emit = defineEmits<{
  (e: 'update:visible', value: boolean): void
  (e: 'success'): void
}>()

const deliveryFormTab = ref('basic')
const form = ref<any>(null)
const editingId = ref<any>(null)

const tabOrder = ['basic', 'milestone', 'acceptance']

watch(() => props.visible, (val) => {
  if (val) {
    if (props.mode === 'create') {
      initCreateForm()
    } else if (props.mode === 'edit' && props.editData) {
      initEditForm()
    }
  }
})

function initCreateForm() {
  editingId.value = null
  deliveryFormTab.value = 'basic'
  const today = new Date()
  const planEnd = new Date(today)
  planEnd.setDate(planEnd.getDate() + 30)
  form.value = {
    project_no: generateProjectNo(),
    project_name:'', customer_id:null, manager_id:null, contract_id:null,
    priority:'中', delivery_type:'软件部署',
    plan_start_date: today.toISOString().slice(0,10),
    plan_end_date: planEnd.toISOString().slice(0,10),
    actual_start_date:'', actual_end_date:'',
    status: 0, progress: 0,
    milestones: [],
    acceptance_criteria: '', risk_notes: '',
    deliverables: [],
    project_summary: '',
    remark:''
  }
}

function initEditForm() {
  editingId.value = props.editData.id
  deliveryFormTab.value = 'basic'
  form.value = {
    ...props.editData,
    milestones: props.editData.milestones || [],
    deliverables: props.editData.deliverables || [],
    project_summary: props.editData.project_summary || ''
  }
}

function generateProjectNo() {
  const now = new Date()
  const dateStr = now.getFullYear().toString() +
    String(now.getMonth() + 1).padStart(2, '0') +
    String(now.getDate()).padStart(2, '0')
  const random = String(Math.floor(Math.random() * 900) + 100)
  return 'JF' + dateStr + '-' + random
}

function nextDeliveryTab() {
  const currentIdx = tabOrder.indexOf(deliveryFormTab.value)
  if (currentIdx < tabOrder.length - 1) {
    deliveryFormTab.value = tabOrder[currentIdx + 1]
  }
}

function prevDeliveryTab() {
  const currentIdx = tabOrder.indexOf(deliveryFormTab.value)
  if (currentIdx > 0) {
    deliveryFormTab.value = tabOrder[currentIdx - 1]
  }
}

function addMilestone() {
  if (!form.value.milestones) form.value.milestones = []
  form.value.milestones.push({
    name: '',
    plan_date: '',
    actual_date: '',
    status: 'pending',
    remark: ''
  })
}

function removeMilestone(index) {
  form.value.milestones.splice(index, 1)
}

function completeMilestone(index) {
  const ms = form.value.milestones[index]
  if (ms) {
    ms.status = 'done'
    ms.actual_date = new Date().toISOString().slice(0, 10)
    const doneCount = form.value.milestones.filter(m => m.status === 'done').length
    const total = form.value.milestones.length
    if (total > 0) {
      form.value.progress = Math.round((doneCount / total) * 100)
    }
    if (form.value.progress === 100) {
      form.value.status = 3
    } else if (form.value.progress > 0 && form.value.status === 0) {
      form.value.status = 1
    }
  }
}

function addDeliverable() {
  if (!form.value.deliverables) form.value.deliverables = []
  form.value.deliverables.push({
    name: '',
    type: '文档',
    completed: false
  })
}

function removeDeliverable(index) {
  form.value.deliverables.splice(index, 1)
}

function getProgressGradient(val: number) {
  if (val >= 80) return '#67C23A'
  if (val >= 50) return '#E6A23C'
  if (val >= 20) return '#409EFF'
  return '#909399'
}

function getProgressStatusText(val: number) {
  if (val === 0) return '🔘 项目尚未开始'
  if (val < 30) return '🌱 刚刚起步，继续加油！'
  if (val < 60) return '🚀 稳步推进中，保持节奏'
  if (val < 90) return '💪 接近尾声，冲刺阶段'
  if (val < 100) return '🎯 即将完成，最后冲刺'
  return '✅ 恭喜！项目已全部完成'
}

function getProgressStatusClass(val: number) {
  if (val >= 80) return 'success'
  if (val >= 50) return 'warning'
  if (val >= 20) return 'primary'
  return 'info'
}

const progressColor = (p: number) => {
  if (p >= 80) return '#67C23A'
  if (p >= 50) return '#E6A23C'
  if (p >= 20) return '#409EFF'
  return '#909399'
}

function handleVisibleChange(value: boolean) {
  emit('update:visible', value)
}

function handleCancel() {
  emit('update:visible', false)
}

const submitForm = async () => {
  try {
    if (editingId.value) {
      await updateDelivery(editingId.value, form.value)
      ElMessage.success('更新成功')
    } else {
      await createDelivery(form.value)
      ElMessage.success('创建成功')
    }
    emit('update:visible', false)
    emit('success')
  } catch(e: any) { ElMessage.error(e.response?.data?.detail || '操作失败') }
}
</script>

<style scoped>
.dialog-footer-nav { display:flex; justify-content:space-between; align-items:center; width:100%; }
.nav-buttons { display:flex; gap:8px; }
.action-buttons { display:flex; gap:8px; }

.form-tip { font-size:12px; color:#909399; margin-top:2px; line-height:1.4; }

.progress-wrapper { display:flex; align-items:center; gap:10px; width:100%; }
.progress-wrapper .el-slider { flex:1; }
.progress-label { font-size:14px; font-weight:600; min-width:42px; text-align:right; }
.progress-section { padding:8px 0; }
.progress-status-text { margin-top:8px; font-size:13px; font-weight:500; padding:8px 14px; border-radius:6px; background:#f5f7fa; }
.progress-status-text.status-success { background:#f0f9eb; color:#67C23A; border:1px solid #e1f3d8; }
.progress-status-text.status-warning { background:#fdf6ec; color:#E6A23C; border:1px solid #faecd8; }
.progress-status-text.status-primary { background:#ecf5ff; color:#409EFF; border:1px solid #d9ecff; }
.progress-status-text.status-info { background:#f4f4f5; color:#909399; border:1px solid #e9e9eb; }

.milestone-list { max-height:380px; overflow-y:auto; padding:4px 0; }
.milestone-empty { padding:20px 0; }
.milestone-item { border:1px solid #E4E7ED; border-radius:8px; margin-bottom:12px; background:#fff; transition:all .25s ease; }
.milestone-item:hover { box-shadow:0 2px 12px rgba(0,0,0,.08); border-color:#C0C4CC; }
.milestone-item.milestone-completed { border-left:4px solid #67C23A; background:#fafbfc; }
.milestone-item:not(.milestone-completed) { border-left:4px solid #409EFF; }
.milestone-header { display:flex; align-items:center; padding:12px 14px; gap:10px; }
.milestone-index { width:28px; height:28px; border-radius:50%; background:linear-gradient(135deg,#409EFF,#79bbff); color:#fff; font-size:13px; font-weight:700; display:flex; align-items:center; justify-content:center; flex-shrink:0; }
.milestone-completed .milestone-index { background:linear-gradient(135deg,#67C23A,#95d475); }
.milestone-info { flex:1; display:flex; align-items:center; gap:8px; }
.milestone-actions { display:flex; gap:2px; flex-shrink:0; }
.milestone-detail { padding:0 14px 12px 14px; border-top:1px dashed #EBEEF5; padding-top:10px; }
.milestone-field label { display:block; font-size:12px; color:#909399; margin-bottom:4px; }

.deliverable-list { padding:4px 0; }
.deliverable-empty { padding:16px 0; }
.deliverable-item { display:flex; align-items:center; gap:8px; margin-bottom:8px; padding:8px 12px; border:1px solid #EBEEF5; border-radius:6px; background:#fafbfc; transition:all .2s; }
.deliverable-item:hover { border-color:#C0C4CC; background:#fff; }
</style>
