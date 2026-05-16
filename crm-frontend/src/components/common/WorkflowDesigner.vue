<template>
  <div class="workflow-designer" :class="{ 'readonly-mode': readonly }">
    
    <!-- 工具栏（非只读模式） -->
    <div v-if="!readonly" class="wd-toolbar">
      <div class="toolbar-left">
        <span class="wd-title">⚙️ 流程设计器</span>
      </div>
      <div class="toolbar-center">
        <el-button-group size="small">
          <el-button :type="toolMode === 'select' ? 'primary' : ''" @click="toolMode = 'select'">
            <el-icon><Pointer /></el-icon> 选择
          </el-button>
          <el-button :type="toolMode === 'add-node' ? 'primary' : ''" @click="toolMode = 'add-node'">
            <el-icon><Plus /></el-icon> 添加节点
          </el-button>
          <el-button :type="toolMode === 'connect' ? 'primary' : ''" @click="toolMode = 'connect'">
            <el-icon><Connection /></el-icon> 连线
          </el-button>
        </el-button-group>
        
        <!-- 节点类型选择器（添加模式下显示） -->
        <transition name="el-zoom-in">
          <div v-if="toolMode === 'add-node'" class="node-type-picker">
            <div 
              v-for="nt in nodeTypeOptions" 
              :key="nt.type"
              class="ntp-item"
              :class="nt.type"
              @click="addNodeFromPalette(nt.type)"
            >
              <span class="ntp-icon">{{ nt.icon }}</span>
              <span class="ntp-label">{{ nt.label }}</span>
            </div>
          </div>
        </transition>
      </div>
      
      <div class="toolbar-right">
        <el-button text size="small" @click="autoLayout">
          <el-icon><Sort /></el-icon> 自动布局
        </el-button>
        <el-button text size="small" type="danger" @click="clearCanvas">
          <el-icon><Delete /></el-icon> 清空
        </el-button>
        <el-button type="primary" size="small" @click="handleValidate">
          <el-icon><CircleCheck /></el-icon> 验证流程
        </el-button>
      </div>
    </div>

    <!-- 画布区域 -->
    <div 
      class="wd-canvas-wrap"
      ref="canvasWrapRef"
      :style="{ height: props.height }"
      @mousedown="onCanvasMouseDown"
      @mousemove="onCanvasMouseMove"
      @mouseup="onCanvasMouseUp"
    >
      <!-- SVG连线层 -->
      <svg class="wd-svg-layer" :width="canvasWidth" :height="canvasHeight">
        <defs>
          <marker id="arrowhead" markerWidth="10" markerHeight="7" refX="9" refY="3.5" orient="auto">
            <polygon points="0 0, 10 3.5, 0 7" fill="#94a3b8" />
          </marker>
          <marker id="arrowhead-active" markerWidth="10" markerHeight="7" refX="9" refY="3.5" orient="auto">
            <polygon points="0 0, 10 3.5, 0 7" fill="#6366f1" />
          </marker>
          <marker id="arrowhead-success" markerWidth="10" markerHeight="7" refX="9" refY="3.5" orient="auto">
            <polygon points="0 0, 10 3.5, 0 7" fill="#10b981" />
          </marker>
          <marker id="arrowhead-danger" markerWidth="10" markerHeight="7" refX="9" refY="3.5" orient="auto">
            <polygon points="0 0, 10 3.5, 0 7" fill="#ef4444" />
          </marker>
        </defs>
        
        <!-- 已有的边 -->
        <path
          v-for="edge in internalEdges"
          :key="edge.id"
          :d="getEdgePath(edge)"
          class="edge-path"
          :class="{ 'edge-temp': (edge as any).isTemp }"
          :stroke="getEdgeColor(edge)"
          stroke-width="2"
          fill="none"
          :marker-end="getEdgeMarker(edge)"
          @click="!readonly && removeEdge(edge)"
        />
        
        <!-- 正在绘制的临时边 -->
        <path
          v-if="tempEdge"
          :d="tempEdge.d"
          stroke="#6366f1"
          stroke-width="2"
          stroke-dasharray="6,4"
          fill="none"
          opacity="0.6"
        />
      </svg>

      <!-- 节点层 -->
      <div 
        v-for="node in internalNodes" 
        :key="node.id"
        class="flow-node"
        :class="['node-' + node.type, { 'node-selected': selectedNodeId === node.id, 'node-dragging': draggingNodeId === node.id }]"
        :style="{ left: node.x + 'px', top: node.y + 'px' }"
        @mousedown.stop="onNodeMouseDown($event, node)"
        @click.stop="$emit('node-click', node)"
      >
        <div class="node-header" :class="'header-' + node.type">
          <span class="node-icon">{{ getNodeIcon(node.type) }}</span>
          <span class="node-label">{{ node.label }}</span>
          <button v-if="!readonly" class="node-delete-btn" @click.stop="removeNode(node.id)">
            <el-icon><Close /></el-icon>
          </button>
        </div>
        <div class="node-body" v-if="node.config">
          <div v-if="node.type === 'approver'" class="node-config-row">
            <span class="config-label">审批人:</span>
            <span class="config-value">{{ node.config.approver_name || '未设置' }}</span>
          </div>
          <div v-if="node.type === 'condition'" class="node-config-row">
            <span class="config-label">条件:</span>
            <span class="config-value">{{ node.config.condition_text || '未设置' }}</span>
          </div>
        </div>
        
        <!-- 连接点 -->
        <div v-if="!readonly" class="connect-point cp-out" @mousedown.stop="startConnectFrom(node, $event)"></div>
        <div v-if="!readonly" class="connect-point cp-in" @mouseup.stop="endConnectTo(node)"></div>
      </div>

      <!-- 空状态 -->
      <div v-if="internalNodes.length === 0" class="canvas-empty">
        <div class="empty-icon">📋</div>
        <p>点击上方「添加节点」开始设计流程</p>
        <p class="empty-hint">或使用「自动布局」快速生成模板</p>
      </div>
    </div>

    <!-- 属性面板（选中节点时显示） -->
    <transition name="slide-up">
      <div v-if="selectedNode && !readonly" class="wd-prop-panel">
        <h4 class="prop-title">节点属性</h4>
        <el-form :model="propForm" label-width="80px" size="small">
          <el-form-item label="名称">
            <el-input v-model="propForm.label" @change="updateNodeProp('label', propForm.label)" />
          </el-form-item>
          <el-form-item v-if="selectedNode.type === 'approver'" label="审批人">
            <el-select v-model="propForm.approver_id" placeholder="选择审批人" filterable @change="updateApprover">
              <el-option v-for="u in approverOptions" :key="u.id" :label="u.name" :value="u.id" />
            </el-select>
          </el-form-item>
          <el-form-item v-if="selectedNode.type === 'approver'" label="会签方式">
            <el-radio-group v-model="propForm.sign_type" @change="updateNodeProp('sign_type', propForm.sign_type)">
              <el-radio value="or_sign">或签（任一人通过）</el-radio>
              <el-radio value="and_sign">会签（全部通过）</el-radio>
            </el-radio-group>
          </el-form-item>
          <el-form-item v-if="selectedNode.type === 'condition'" label="条件表达式">
            <el-input v-model="propForm.condition_expr" placeholder="如: amount > 50000" @change="updateCondition" />
          </el-form-item>
          <el-form-item v-if="selectedNode.type === 'condition'" label="条件描述">
            <el-input v-model="propForm.condition_desc" @change="updateConditionDesc" />
          </el-form-item>
        </el-form>
        <div class="prop-actions">
          <el-button type="danger" size="small" text @click="removeNode(selectedNode!.id)">删除此节点</el-button>
        </div>
      </div>
    </transition>

    <!-- 验证结果弹窗 -->
    <el-dialog v-model="showValidationResult" title="✅ 流程验证结果" width="450px">
      <div class="validation-result">
        <div v-if="validationErrors.length === 0" class="val-success">
          <el-icon :size="40" color="#10b981"><CircleCheck /></el-icon>
          <p>流程配置完整，验证通过！</p>
          <div class="val-stats">
            <span>共 {{ internalNodes.length }} 个节点</span>
            <span>共 {{ internalEdges.length }} 条连接</span>
          </div>
        </div>
        <div v-else class="val-errors">
          <el-icon :size="40" color="#ef4444"><WarningFilled /></el-icon>
          <p>发现 {{ validationErrors.length }} 个问题：</p>
          <ul>
            <li v-for="(err, idx) in validationErrors" :key="idx">{{ err }}</li>
          </ul>
        </div>
      </div>
    </el-dialog>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive, computed, watch, onMounted } from 'vue'
import { ElMessage } from 'element-plus'
import {
  Pointer, Plus, Connection, Sort, Delete, CircleCheck,
  Close, WarningFilled
} from '@element-plus/icons-vue'

export interface FlowNode {
  id: string
  type: 'start' | 'approver' | 'condition' | 'end'
  label: string
  x: number
  y: number
  config?: Record<string, any>
}

export interface FlowEdge {
  id: string
  from: string
  to: string
  label?: string
  isTemp?: boolean
}

export interface WorkflowConfig {
  name: string
  description?: string
  nodes: FlowNode[]
  edges: FlowEdge[]
}

const props = withDefaults(defineProps<{
  modelValue?: WorkflowConfig
  readonly?: boolean
  height?: string
}>(), {
  readonly: false,
  height: '400px'
})

const emit = defineEmits<{
  (e: 'update:modelValue', config: WorkflowConfig): void
  (e: 'node-click', node: FlowNode): void
  (e: 'node-config-change', nodeId: string, config: Record<string, any>): void
  (e: 'validate', result: { valid: boolean; errors: string[] }): void
}>()

const canvasWrapRef = ref<HTMLElement>()
const toolMode = ref<'select' | 'add-node' | 'connect'>('select')
const selectedNodeId = ref<string | null>(null)
const draggingNodeId = ref<string | null>(null)
const tempEdge = ref<{ d: string } | null>(null)
const showValidationResult = ref(false)
const validationErrors = ref<string[]>([])
const canvasWidth = ref(800)
const canvasHeight = ref(400)
let nextNodeId = 1
let nextEdgeId = 1

const internalNodes = ref<FlowNode[]>(props.modelValue?.nodes?.map(n => ({ ...n })) || [])
const internalEdges = ref<FlowEdge[]>(props.modelValue?.edges?.map(e => ({ ...e })) || [])

const nodeTypeOptions = [
  { type: 'start', icon: '🚀', label: '开始' },
  { type: 'approver', icon: '👤', label: '审批人' },
  { type: 'condition', icon: '🔀', label: '条件分支' },
  { type: 'end', icon: '🏁', label: '结束' }
]

const approverOptions = ref([
  { id: 1, name: '直属经理' },
  { id: 2, name: '部门总监' },
  { id: 3, name: '财务主管' },
  { id: 4, name: '总经理' }
])

const propForm = reactive({
  label: '',
  approver_id: null as number | null,
  sign_type: 'or_sign',
  condition_expr: '',
  condition_desc: ''
})

const selectedNode = computed(() => 
  internalNodes.value.find(n => n.id === selectedNodeId.value) || null
)

watch(() => props.modelValue, (val) => {
  if (val) {
    internalNodes.value = val.nodes?.map(n => ({ ...n })) || []
    internalEdges.value = val.edges?.map(e => ({ ...e })) || []
  }
}, { deep: true })

watch([internalNodes, internalEdges], () => {
  emit('update:modelValue', {
    name: props.modelValue?.name || '',
    description: props.modelValue?.description || '',
    nodes: internalNodes.value.map(n => ({ ...n })),
    edges: internalEdges.value.map(e => ({ ...e }))
  })
}, { deep: true })

watch(selectedNodeId, (val) => {
  if (val) {
    const node = internalNodes.value.find(n => n.id === val)
    if (node) {
      propForm.label = node.label
      propForm.approver_id = node.config?.approver_id || null
      propForm.sign_type = node.config?.sign_type || 'or_sign'
      propForm.condition_expr = node.config?.condition_expr || ''
      propForm.condition_desc = node.config?.condition_text || ''
    }
  }
})

function addNodeFromPalette(type: string) {
  const newNode: FlowNode = {
    id: 'node_' + (nextNodeId++),
    type: type as FlowNode['type'],
    label: getDefaultLabel(type),
    x: 100 + Math.random() * 400,
    y: 50 + Math.random() * 250,
    config: {}
  }
  internalNodes.value.push(newNode)
  selectedNodeId.value = newNode.id
  toolMode.value = 'select'
  ElMessage.success('已添加 ' + getDefaultLabel(type) + ' 节点')
}

function getDefaultLabel(type: string): string {
  const map: Record<string, string> = { start: '开始', approver: '审批节点', condition: '条件判断', end: '结束' }
  return map[type] || '节点'
}

function removeNode(id: string) {
  internalNodes.value = internalNodes.value.filter(n => n.id !== id)
  internalEdges.value = internalEdges.value.filter(e => e.from !== id && e.to !== id)
  if (selectedNodeId.value === id) selectedNodeId.value = null
}

let dragStartPos = { x: 0, y: 0 }
let dragNodeStartPos = { x: 0, y: 0 }

function onNodeMouseDown(e: MouseEvent, node: FlowNode) {
  if (props.readonly) return
  if (toolMode.value === 'connect') return
  
  draggingNodeId.value = node.id
  selectedNodeId.value = node.id
  dragStartPos = { x: e.clientX, y: e.clientY }
  dragNodeStartPos = { x: node.x, y: node.y }
}

let connectingFrom: string | null = null

function onCanvasMouseMove(e: MouseEvent) {
  if (draggingNodeId.value) {
    const dx = e.clientX - dragStartPos.x
    const dy = e.clientY - dragStartPos.y
    const node = internalNodes.value.find(n => n.id === draggingNodeId.value)
    if (node) {
      node.x = Math.max(0, dragNodeStartPos.x + dx)
      node.y = Math.max(0, dragNodeStartPos.y + dy)
    }
  }
  
  if (connectingFrom.value && tempEdge.value) {
    const rect = canvasWrapRef.value?.getBoundingClientRect()
    if (rect) {
      const mx = e.clientX - rect.left
      const my = e.clientY - rect.top
      const fromNode = internalNodes.value.find(n => n.id === connectingFrom.value)
      if (fromNode) {
        tempEdge.value.d = generateCurvePath(fromNode.x + 120, fromNode.y + 30, mx, my)
      }
    }
  }
}

function onCanvasMouseUp() {
  draggingNodeId.value = null
}

function startConnectFrom(node: FlowNode, e: MouseEvent) {
  if (toolMode.value !== 'connect') return
  connectingFrom = node.id
  const rect = canvasWrapRef.value?.getBoundingClientRect()
  if (rect) {
    tempEdge.value = {
      d: generateCurvePath(node.x + 120, node.y + 30, e.clientX - rect.left, e.clientY - rect.top)
    }
  }
}

function endConnectTo(node: FlowNode) {
  if (!connectingFrom || connectingFrom === node.id) {
    connectingFrom = null
    tempEdge.value = null
    return
  }
  
  const exists = internalEdges.value.some(e => e.from === connectingFrom && e.to === node.id)
  if (!exists) {
    internalEdges.value.push({
      id: 'edge_' + (nextEdgeId++),
      from: connectingFrom,
      to: node.id
    })
    ElMessage.success('连接成功')
  }
  
  connectingFrom = null
  tempEdge.value = null
}

function removeEdge(edge: FlowEdge) {
  internalEdges.value = internalEdges.value.filter(e => e.id !== edge.id)
}

function generateCurvePath(x1: number, y1: number, x2: number, y2: number): string {
  const cx1 = x1 + Math.abs(x2 - x1) * 0.4
  const cy1 = y1
  const cx2 = x2 - Math.abs(x2 - x1) * 0.4
  const cy2 = y2
  return 'M ' + x1 + ' ' + y1 + ' C ' + cx1 + ' ' + cy1 + ', ' + cx2 + ' ' + cy2 + ', ' + x2 + ' ' + y2
}

function getEdgePath(edge: FlowEdge): string {
  const fromNode = internalNodes.value.find(n => n.id === edge.from)
  const toNode = internalNodes.value.find(n => n.id === edge.to)
  if (!fromNode || !toNode) return ''
  return generateCurvePath(fromNode.x + 120, fromNode.y + 30, toNode.x, toNode.y + 30)
}

function getEdgeColor(edge: FlowEdge): string {
  if (edge.label === '通过') return '#10b981'
  if (edge.label === '驳回') return '#ef4444'
  return '#94a3b8'
}

function getEdgeMarker(edge: FlowEdge): string {
  if (edge.label === '通过') return 'url(#arrowhead-success)'
  if (edge.label === '驳回') return 'url(#arrowhead-danger)'
  return 'url(#arrowhead)'
}

function autoLayout() {
  if (internalNodes.value.length === 0) {
    createDefaultTemplate()
    return
  }
  
  const startX = 300
  const startY = 30
  const gapY = 100
  
  internalNodes.value.forEach((node, idx) => {
    node.x = startX
    node.y = startY + idx * gapY
  })
  
  for (let i = 0; i < internalNodes.value.length - 1; i++) {
    const exists = internalEdges.value.some(e => 
      e.from === internalNodes.value[i].id && e.to === internalNodes.value[i + 1].id
    )
    if (!exists) {
      internalEdges.value.push({
        id: 'edge_' + (nextEdgeId++),
        from: internalNodes.value[i].id,
        to: internalNodes.value[i + 1].id
      })
    }
  }
  
  ElMessage.success('已自动排列节点并建立连接')
}

function createDefaultTemplate() {
  internalNodes.value = [
    { id: 'node_1', type: 'start', label: '发起申请', x: 320, y: 20, config: {} },
    { id: 'node_2', type: 'approver', label: '直属经理审批', x: 280, y: 130, config: { approver_name: '直属经理', sign_type: 'or_sign' } },
    { id: 'node_3', type: 'condition', label: '金额>5万?', x: 280, y: 240, config: { condition_text: '合同金额超过50000元' } },
    { id: 'node_4', type: 'approver', label: '总经理审批', x: 480, y: 240, config: { approver_name: '总经理', sign_type: 'and_sign' } },
    { id: 'node_5', type: 'end', label: '结束', x: 340, y: 360, config: {} }
  ]
  internalEdges.value = [
    { id: 'edge_1', from: 'node_1', to: 'node_2' },
    { id: 'edge_2', from: 'node_2', to: 'node_3', label: '通过' },
    { id: 'edge_3', from: 'node_3', to: 'node_4', label: '是' },
    { id: 'edge_4', from: 'node_3', to: 'node_5', label: '否' },
    { id: 'edge_5', from: 'node_4', to: 'node_5', label: '通过' },
    { id: 'edge_6', from: 'node_2', to: 'node_5', label: '驳回' }
  ]
  nextNodeId = 6
  nextEdgeId = 7
  ElMessage.success('已创建默认审批流程模板')
}

function clearCanvas() {
  internalNodes.value = []
  internalEdges.value = []
  selectedNodeId.value = null
  nextNodeId = 1
  nextEdgeId = 1
}

function handleValidate() {
  const errors: string[] = []
  
  if (internalNodes.value.length === 0) {
    errors.push('流程为空，至少需要一个节点')
  }
  
  const hasStart = internalNodes.value.some(n => n.type === 'start')
  const hasEnd = internalNodes.value.some(n => n.type === 'end')
  if (!hasStart) errors.push('缺少「开始」节点')
  if (!hasEnd) errors.push('缺少「结束」节点')
  
  const connectedIds = new Set<string>()
  internalEdges.value.forEach(e => { connectedIds.add(e.from); connectedIds.add(e.to) })
  const isolated = internalNodes.value.filter(n => !connectedIds.has(n.id))
  if (isolated.length > 0) errors.push(isolated.length + '个孤立节点未连接: ' + isolated.map(n => n.label).join(', '))
  
  internalNodes.value.filter(n => n.type === 'approver').forEach(n => {
    if (!n.config?.approver_name) errors.push('审批节点"' + n.label + '"未指定审批人')
  })
  
  validationErrors.value = errors
  showValidationResult.value = true
  emit('validate', { valid: errors.length === 0, errors })
}

function updateNodeProp(key: string, val: any) {
  if (selectedNode.value) {
    ;(selectedNode.value as any)[key] = val
  }
}

function updateApprover() {
  if (selectedNode.value) {
    if (!selectedNode.value.config) selectedNode.value.config = {}
    const approver = approverOptions.value.find(a => a.id === propForm.approver_id)
    selectedNode.value.config.approver_id = propForm.approver_id
    selectedNode.value.config.approver_name = approver?.name || ''
    emit('node-config-change', selectedNode.value.id, selectedNode.value.config)
  }
}

function updateCondition() {
  if (selectedNode.value) {
    if (!selectedNode.value.config) selectedNode.value.config = {}
    selectedNode.value.config.condition_expr = propForm.condition_expr
    emit('node-config-change', selectedNode.value.id, selectedNode.value.config)
  }
}

function updateConditionDesc() {
  if (selectedNode.value) {
    if (!selectedNode.value.config) selectedNode.value.config = {}
    selectedNode.value.config.condition_text = propForm.condition_desc
    emit('node-config-change', selectedNode.value.id, selectedNode.value.config)
  }
}

function getNodeIcon(type: string): string {
  const map: Record<string, string> = { start: '🚀', approver: '👤', condition: '🔀', end: '🏁' }
  return map[type] || '📦'
}

function onCanvasMouseDown(e: MouseEvent) {
  if ((e.target as HTMLElement).classList.contains('wd-canvas-wrap')) {
    selectedNodeId.value = null
  }
}

onMounted(() => {
  if (canvasWrapRef.value) {
    canvasWidth.value = canvasWrapRef.value.clientWidth || 800
    canvasHeight.value = parseInt(props.height) || 400
  }
})
</script>

<style scoped>
.workflow-designer {
  border: 1px solid #e5e7eb;
  border-radius: 8px;
  overflow: hidden;
  background: #f8fafc;
  display: flex;
  flex-direction: column;
  position: relative;
}

.workflow-designer.readonly-mode {
  pointer-events: none;
}
.workflow-designer.readonly-mode .flow-node {
  cursor: default;
}

/* ====== 工具栏 ====== */
.wd-toolbar {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 8px 16px;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: #fff;
  flex-shrink: 0;
  z-index: 10;
}

.toolbar-left {
  min-width: 140px;
}

.wd-title {
  font-weight: 600;
  font-size: 14px;
  letter-spacing: 1px;
}

.toolbar-center {
  display: flex;
  align-items: center;
  gap: 12px;
  flex: 1;
  justify-content: center;
}

.toolbar-center :deep(.el-button) {
  --el-button-text-color: #fff;
  --el-button-hover-text-color: #fff;
  --el-button-bg-color: rgba(255,255,255,0.15);
  --el-button-hover-bg-color: rgba(255,255,255,0.3);
  --el-button-border-color: transparent;
}

.toolbar-center :deep(.el-button--primary) {
  --el-button-bg-color: rgba(255,255,255,0.35);
  --el-button-hover-bg-color: rgba(255,255,255,0.5);
}

.toolbar-right {
  display: flex;
  align-items: center;
  gap: 4px;
  min-width: 200px;
  justify-content: flex-end;
}

.toolbar-right :deep(.el-button) {
  --el-button-text-color: #fff;
  --el-button-hover-text-color: #fff;
  --el-button-hover-bg-color: rgba(255,255,255,0.15);
}

/* ====== 节点类型选择器 ====== */
.node-type-picker {
  display: flex;
  gap: 8px;
  background: rgba(255,255,255,0.95);
  padding: 8px 12px;
  border-radius: 8px;
  box-shadow: 0 4px 12px rgba(0,0,0,0.15);
}

.ntp-item {
  display: flex;
  flex-direction: column;
  align-items: center;
  padding: 8px 14px;
  border-radius: 8px;
  cursor: pointer;
  transition: all 0.2s ease;
  border: 2px solid transparent;
  min-width: 70px;
}

.ntp-item:hover {
  transform: translateY(-2px);
  box-shadow: 0 4px 12px rgba(0,0,0,0.1);
}

.ntp-item.start { background: #ecfdf5; border-color: #34d399; }
.ntp-item.start:hover { background: #d1fae5; }

.ntp-item.approver { background: #eff6ff; border-color: #60a5fa; }
.ntp-item.approver:hover { background: #dbeafe; }

.ntp-item.condition { background: #fffbeb; border-color: #fbbf24; }
.ntp-item.condition:hover { background: #fef3c7; }

.ntp-item.end { background: #f3f4f6; border-color: #9ca3af; }
.ntp-item.end:hover { background: #e5e7eb; }

.ntp-icon {
  font-size: 22px;
  margin-bottom: 4px;
}

.ntp-label {
  font-size: 12px;
  color: #374151;
  font-weight: 500;
}

/* ====== 画布区域 ====== */
.wd-canvas-wrap {
  position: relative;
  overflow: auto;
  flex: 1;
  min-height: 300px;
  background-color: #f1f5f9;
  background-image:
    radial-gradient(circle, #cbd5e1 1px, transparent 1px);
  background-size: 20px 20px;
  cursor: default;
  user-select: none;
}

/* ====== SVG 连线层 ====== */
.wd-svg-layer {
  position: absolute;
  top: 0;
  left: 0;
  pointer-events: none;
  z-index: 1;
}

.edge-path {
  pointer-events: stroke;
  cursor: pointer;
  transition: stroke-width 0.15s ease;
}

.edge-path:hover {
  stroke-width: 3.5;
  stroke: #6366f1;
}

.edge-temp {
  opacity: 0.5;
}

/* ====== 节点卡片 ====== */
.flow-node {
  position: absolute;
  width: 180px;
  border-radius: 10px;
  background: #fff;
  box-shadow: 0 2px 8px rgba(0,0,0,0.08);
  cursor: grab;
  transition: box-shadow 0.2s ease, transform 0.15s ease, border-color 0.2s ease;
  z-index: 2;
  border: 2px solid transparent;
  overflow: hidden;
}

.flow-node:hover {
  box-shadow: 0 6px 20px rgba(0,0,0,0.12);
  z-index: 5;
}

/* 节点类型主题色 */
.node-start {
  border-top: 3px solid #10b981;
}
.node-start .node-header {
  background: linear-gradient(135deg, #ecfdf5 0%, #d1fae5 100%);
  color: #065f46;
}

.node-approver {
  border-top: 3px solid #3b82f6;
}
.node-approver .node-header {
  background: linear-gradient(135deg, #eff6ff 0%, #dbeafe 100%);
  color: #1e40af;
}

.node-condition {
  border-top: 3px solid #f59e0b;
}
.node-condition .node-header {
  background: linear-gradient(135deg, #fffbeb 0%, #fef3c7 100%);
  color: #92400e;
}

.node-end {
  border-top: 3px solid #6b7280;
}
.node-end .node-header {
  background: linear-gradient(135deg, #f3f4f6 0%, #e5e7eb 100%);
  color: #374151;
}

/* 选中态 */
.node-selected {
  border-color: #6366f1;
  box-shadow: 0 0 0 3px rgba(99,102,241,0.25), 0 6px 20px rgba(0,0,0,0.12);
  animation: pulse-border 2s infinite;
}

@keyframes pulse-border {
  0%, 100% { border-color: #6366f1; }
  50% { border-color: #818cf8; }
}

/* 拖拽态 */
.node-dragging {
  opacity: 0.85;
  cursor: grabbing;
  box-shadow: 0 12px 32px rgba(0,0,0,0.18);
  z-index: 100;
  transform: scale(1.02);
}

/* ====== 节点内部结构 ====== */
.node-header {
  display: flex;
  align-items: center;
  padding: 8px 10px;
  gap: 6px;
  font-size: 13px;
  font-weight: 600;
  line-height: 1.3;
}

.node-icon {
  font-size: 16px;
  flex-shrink: 0;
}

.node-label {
  flex: 1;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.node-delete-btn {
  display: none;
  align-items: center;
  justify-content: center;
  width: 20px;
  height: 20px;
  border: none;
  background: rgba(239,68,68,0.1);
  border-radius: 50%;
  color: #ef4444;
  cursor: pointer;
  flex-shrink: 0;
  transition: all 0.15s ease;
  padding: 0;
  font-size: 12px;
}

.node-delete-btn:hover {
  background: #ef4444;
  color: #fff;
}

.flow-node:hover .node-delete-btn {
  display: flex;
}

.node-body {
  padding: 8px 10px;
  border-top: 1px solid #f0f0f0;
  font-size: 12px;
  background: #fafafa;
}

.node-config-row {
  display: flex;
  gap: 4px;
  line-height: 1.6;
}

.config-label {
  color: #9ca3af;
  flex-shrink: 0;
}

.config-value {
  color: #374151;
  font-weight: 500;
}

/* ====== 连接点 ====== */
.connect-point {
  position: absolute;
  width: 12px;
  height: 12px;
  border-radius: 50%;
  background: #94a3b8;
  border: 2px solid #fff;
  box-shadow: 0 1px 4px rgba(0,0,0,0.15);
  transition: all 0.2s ease;
  z-index: 10;
  cursor: crosshair;
}

.connect-point:hover {
  transform: scale(1.6);
  background: #6366f1;
  box-shadow: 0 0 0 3px rgba(99,102,241,0.25);
}

.cp-out {
  right: -6px;
  top: 50%;
  margin-top: -6px;
}

.cp-in {
  left: -6px;
  top: 50%;
  margin-top: -6px;
}

/* ====== 空状态 ====== */
.canvas-empty {
  position: absolute;
  top: 50%;
  left: 50%;
  transform: translate(-50%, -50%);
  text-align: center;
  color: #9ca3af;
  pointer-events: none;
}

.empty-icon {
  font-size: 56px;
  margin-bottom: 16px;
}

.canvas-empty p {
  margin: 6px 0;
  font-size: 15px;
  color: #6b7280;
}

.empty-hint {
  font-size: 13px !important;
  color: #9ca3af !important;
}

/* ====== 属性面板 ====== */
.wd-prop-panel {
  position: absolute;
  bottom: 0;
  left: 0;
  right: 0;
  background: #fff;
  border-top: 2px solid #e5e7eb;
  padding: 16px 20px;
  box-shadow: 0 -4px 16px rgba(0,0,0,0.08);
  z-index: 20;
  max-height: 280px;
  overflow-y: auto;
}

.prop-title {
  margin: 0 0 12px 0;
  font-size: 14px;
  color: #374151;
  font-weight: 600;
  padding-bottom: 8px;
  border-bottom: 1px solid #f0f0f0;
}

.prop-actions {
  margin-top: 12px;
  padding-top: 10px;
  border-top: 1px dashed #e5e7eb;
  text-align: right;
}

/* ====== 验证结果弹窗 ====== */
.validation-result {
  text-align: center;
  padding: 10px 0;
}

.val-success {
  color: #059669;
}

.val-success p {
  margin: 12px 0;
  font-size: 16px;
  font-weight: 500;
}

.val-stats {
  display: flex;
  justify-content: center;
  gap: 20px;
  color: #6b7280;
  font-size: 13px;
  margin-top: 8px;
}

.val-errors {
  color: #dc2626;
  text-align: left;
}

.val-errors p {
  margin: 12px 0 8px;
  font-size: 15px;
  font-weight: 500;
}

.val-errors ul {
  list-style: none;
  padding: 0;
  margin: 0;
}

.val-errors ul li {
  padding: 6px 0;
  padding-left: 20px;
  position: relative;
  font-size: 13px;
  color: #7f1d1d;
  line-height: 1.5;
}

.val-errors ul li::before {
  content: '•';
  position: absolute;
  left: 6px;
  color: #ef4444;
  font-weight: bold;
}

/* ====== 过渡动画 ====== */
.slide-up-enter-active,
.slide-up-leave-active {
  transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
}

.slide-up-enter-from,
.slide-up-leave-to {
  transform: translateY(100%);
  opacity: 0;
}

/* ====== 响应式适配 ====== */
@media (max-width: 768px) {
  .wd-toolbar {
    flex-wrap: wrap;
    gap: 8px;
    padding: 8px 12px;
  }

  .toolbar-left,
  .toolbar-right {
    min-width: auto;
  }

  .toolbar-center {
    order: 3;
    width: 100%;
    justify-content: flex-start;
  }

  .node-type-picker {
    flex-wrap: wrap;
  }

  .flow-node {
    width: 150px;
  }

  .wd-prop-panel {
    max-height: 220px;
    padding: 12px 14px;
  }
}
</style>
