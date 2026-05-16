<template>
  <div class="approval-workflow-config">
    <el-card class="page-header">
      <template #header>
        <div class="card-header">
          <span>审批流程配置</span>
          <div>
            <el-button type="primary" @click="showNewDialog = true">
              <el-icon><Plus /></el-icon>新建流程
            </el-button>
          </div>
        </div>
      </template>

      <!-- 工作流列表 -->
      <el-table :data="workflowList" v-loading="loading" stripe>
        <el-table-column prop="id" label="ID" width="80" />
        <el-table-column prop="name" label="流程名称" width="200" />
        <el-table-column prop="workflow_type" label="类型" width="120">
          <template #default="{ row }">
            <el-tag size="small">{{ workflowTypeMap[row.workflow_type] || row.workflow_type }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="status" label="状态" width="100">
          <template #default="{ row }">
            <el-tag :type="row.status === 1 ? 'success' : 'info'" size="small">
              {{ row.status === 1 ? '启用' : '停用' }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="create_time" label="创建时间" width="180" />
        <el-table-column label="操作" width="250" fixed="right">
          <template #default="{ row }">
            <el-button type="primary" link @click="openDesigner(row)">设计</el-button>
            <el-button type="warning" link @click="toggleStatus(row)">
              {{ row.status === 1 ? '停用' : '启用' }}
            </el-button>
            <el-button type="danger" link @click="deleteWorkflow(row)">删除</el-button>
          </template>
        </el-table-column>
      </el-table>
    </el-card>

    <!-- 新建流程对话框 -->
    <el-dialog v-model="showNewDialog" title="新建审批流程" width="500px">
      <el-form :model="newWorkflow" label-width="100px">
        <el-form-item label="流程名称" required>
          <el-input v-model="newWorkflow.name" placeholder="如：合同审批流程" />
        </el-form-item>
        <el-form-item label="流程类型" required>
          <el-select v-model="newWorkflow.workflow_type" placeholder="选择类型" style="width: 100%">
            <el-option label="合同审批" value="contract" />
            <el-option label="报价审批" value="quotation" />
            <el-option label="折扣审批" value="discount" />
            <el-option label="退款审批" value="refund" />
            <el-option label="通用审批" value="general" />
          </el-select>
        </el-form-item>
        <el-form-item label="描述">
          <el-input v-model="newWorkflow.description" type="textarea" :rows="3" placeholder="流程描述" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="showNewDialog = false">取消</el-button>
        <el-button type="primary" @click="createWorkflow">创建并设计</el-button>
      </template>
    </el-dialog>

    <!-- 可视化流程设计器 -->
    <el-dialog
      v-model="showDesigner"
      :title="'设计流程 - ' + (currentWorkflow?.name || '')"
      width="95%"
      top="3vh"
      :close-on-click-modal="false"
    >
      <div class="designer-container">
        <!-- 左侧工具栏 -->
        <div class="toolbar">
          <h4>节点工具</h4>
          <div class="node-palette">
            <div
              v-for="nodeType in nodeTypes"
              :key="nodeType.type"
              class="palette-item"
              draggable="true"
              @dragstart="onDragStart($event, nodeType)"
            >
              <span :class="['node-icon', nodeType.type]">{{ nodeType.icon }}</span>
              <span>{{ nodeType.label }}</span>
            </div>
          </div>
          <el-divider />
          <h4>操作</h4>
          <el-button size="small" type="success" style="width: 100%" @click="saveWorkflow">💾 保存流程</el-button>
          <el-button size="small" style="width: 100%; margin-top: 8px" @click="autoLayout">🔄 自动布局</el-button>
          <el-button size="small" type="warning" style="width: 100%; margin-top: 8px" @click="clearCanvas">🗑️ 清空画布</el-button>
        </div>

        <!-- 中间画布区域 -->
        <div
          class="canvas-container"
          ref="canvasContainer"
          @drop="onDrop"
          @dragover.prevent
        >
          <svg class="connections-svg" ref="connectionsSvg">
            <defs>
              <marker id="arrowhead" markerWidth="10" markerHeight="7" refX="9" refY="3.5" orient="auto">
                <polygon points="0 0, 10 3.5, 0 7" fill="#666" />
              </marker>
            </defs>
            <line
              v-for="(edge, index) in edges"
              :key="'edge-' + index"
              :x1="edge.x1"
              :y1="edge.y1"
              :x2="edge.x2"
              :y2="edge.y2"
              stroke="#666"
              stroke-width="2"
              marker-end="url(#arrowhead)"
            />
          </svg>
          <div
            v-for="node in nodes"
            :key="node.id"
            :class="['flow-node', node.type, { selected: selectedNode?.id === node.id }]"
            :style="{ left: node.x + 'px', top: node.y + 'px' }"
            @mousedown="onNodeMouseDown($event, node)"
            @dblclick="openNodeConfig(node)"
          >
            <div class="node-header">{{ getNodeLabel(node) }}</div>
            <div class="node-body" v-if="node.config?.approver_name">
              <small>{{ node.config.approver_name }}</small>
            </div>
            <!-- 连接点 -->
            <div class="connector output" @mousedown.stop="startConnect($event, node, 'output')"></div>
            <div class="connector input" @mouseup.stop="endConnect($event, node, 'input')"></div>
          </div>
          <div v-if="nodes.length === 0" class="empty-canvas">
            <el-empty description="从左侧拖拽节点到此处开始设计流程" />
          </div>
        </div>

        <!-- 右侧属性面板 -->
        <div class="property-panel" v-if="selectedNode">
          <h4>节点属性</h4>
          <el-form label-width="80px" size="small">
            <el-form-item label="节点名称">
              <el-input v-model="selectedNode.name" @change="updateNodeConfig" />
            </el-form-item>
            <el-form-item label="节点类型">
              <el-tag size="small">{{ getTypeLabel(selectedNode.type) }}</el-tag>
            </el-form-item>
            <el-form-item v-if="selectedNode.type === 'approver'" label="审批人">
              <el-select
                v-model="selectedNode.config.approver_id"
                placeholder="选择审批人"
                style="width: 100%"
                @change="updateNodeConfig"
              >
                <el-option
                  v-for="user in userList"
                  :key="user.id"
                  :label="user.real_name || user.username"
                  :value="user.id"
                />
              </el-select>
            </el-form-item>
            <el-form-item v-if="selectedNode.type === 'condition'" label="条件表达式">
              <el-input
                v-model="selectedNode.config.condition"
                placeholder="如: amount > 10000"
                @change="updateNodeConfig"
              />
            </el-form-item>
            <el-form-item v-if="selectedNode.type === 'notify'" label="通知方式">
              <el-checkbox-group v-model="selectedNode.config.notify_methods" @change="updateNodeConfig">
                <el-checkbox label="sms">短信</el-checkbox>
                <el-checkbox label="email">邮件</el-checkbox>
                <el-checkbox label="wechat">微信</el-checkbox>
              </el-checkbox-group>
            </el-form-item>
            <el-divider />
            <el-button type="danger" size="small" style="width: 100%" @click="deleteNode">删除节点</el-button>
          </el-form>
        </div>
        <div class="property-panel" v-else>
          <el-empty description="选择节点查看属性" :image-size="60" />
        </div>
      </div>
    </el-dialog>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive, computed, nextTick, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { Plus } from '@element-plus/icons-vue'
import axios from '@/api/request'

const loading = ref(false)
const showNewDialog = ref(false)
const showDesigner = ref(false)
const workflowList = ref([])
const currentWorkflow = ref(null)
const userList = ref([])

const workflowTypeMap = {
  contract: '合同审批',
  quotation: '报价审批',
  discount: '折扣审批',
  refund: '退款审批',
  general: '通用审批'
}

const newWorkflow = reactive({
  name: '',
  workflow_type: '',
  description: ''
})

// 节点类型定义
const nodeTypes = [
  { type: 'start', label: '开始', icon: '▶️' },
  { type: 'approver', label: '审批节点', icon: '✅' },
  { type: 'condition', label: '条件分支', icon: '🔀' },
  { type: 'notify', label: '通知节点', icon: '📧' },
  { type: 'end', label: '结束', icon: '⏹️' }
]

// 画布相关状态
const canvasContainer = ref(null)
const connectionsSvg = ref(null)
const nodes = ref([])
const edges = ref([])
const selectedNode = ref(null)
let nodeIdCounter = 0
let isDragging = false
let dragNode = null
let dragOffset = { x: 0, y: 0 }
let connectingFrom = null
let tempLine = null

const getNodeLabel = (node) => {
  const typeLabels = {
    start: '开始',
    approver: node.name || '审批',
    condition: node.name || '条件',
    notify: node.name || '通知',
    end: '结束'
  }
  return typeLabels[node.type] || node.type
}

const getTypeLabel = (type) => {
  const t = nodeTypes.find(n => n.type === type)
  return t ? t.label : type
}

// 加载工作流列表
const loadWorkflows = async () => {
  loading.value = true
  try {
    const res = await axios.get('/api/approval-workflow/list')
    if (res.data.success) {
      workflowList.value = res.data.data || []
    }
  } catch (e) {
    console.error('加载工作流失败:', e)
  } finally {
    loading.value = false
  }
}

// 创建新工作流
const createWorkflow = async () => {
  if (!newWorkflow.name || !newWorkflow.workflow_type) {
    ElMessage.warning('请填写完整信息')
    return
  }
  try {
    const res = await axios.post('/api/approval-workflow/', {
      name: newWorkflow.name,
      workflow_type: newWorkflow.workflow_type,
      description: newWorkflow.description,
      nodes: JSON.stringify([{ id: 'node-0', type: 'start', name: '开始', x: 400, y: 50, config: {} }]),
      edges: JSON.stringify([]),
      status: 0
    })
    if (res.data.success) {
      ElMessage.success('创建成功')
      showNewDialog.value = false
      const workflow = res.data.data
      openDesigner(workflow)
      newWorkflow.name = ''
      newWorkflow.workflow_type = ''
      newWorkflow.description = ''
    }
  } catch (e) {
    ElMessage.error('创建失败')
  }
}

// 打开设计器
const openDesigner = async (workflow) => {
  currentWorkflow.value = workflow
  showDesigner.value = true
  
  // 解析节点和边
  try {
    const parsedNodes = typeof workflow.nodes === 'string' 
      ? JSON.parse(workflow.nodes || '[]') 
      : (workflow.nodes || [])
    const parsedEdges = typeof workflow.edges === 'string'
      ? JSON.parse(workflow.edges || '[]')
      : (workflow.edges || [])
    
    nodes.value = parsedNodes.map(n => ({ ...n }))
    edges.value = parsedEdges.map(e => ({ ...e }))
    
    // 找到最大节点ID
    nodeIdCounter = parsedNodes.length > 0 
      ? Math.max(...parsedNodes.map(n => parseInt(n.id.split('-')[1]) || 0)) + 1
      : 0
  } catch (e) {
    console.error('解析流程数据失败:', e)
    nodes.value = []
    edges.value = []
  }

  // 加载用户列表
  loadUsers()
}

// 加载用户列表
const loadUsers = async () => {
  try {
    const res = await axios.get('/user/list')
    if (res.data.success) {
      userList.value = res.data.data?.items || res.data.data || []
    }
  } catch (e) {
    console.error('加载用户失败:', e)
  }
}

// 拖拽相关
const onDragStart = (e, nodeType) => {
  e.dataTransfer.setData('nodeType', JSON.stringify(nodeType))
}

const onDrop = (e) => {
  e.preventDefault()
  const nodeTypeStr = e.dataTransfer.getData('nodeType')
  if (!nodeTypeStr) return
  
  const nodeType = JSON.parse(nodeTypeStr)
  const rect = canvasContainer.value.getBoundingClientRect()
  const x = e.clientX - rect.left - 60
  const y = e.clientY - rect.top - 25
  
  addNode(nodeType.type, x, y)
}

const addNode = (type, x, y) => {
  const node = {
    id: 'node-' + (nodeIdCounter++),
    type,
    name: '',
    x: Math.max(0, x),
    y: Math.max(0, y),
    config: {}
  }
  nodes.value.push(node)
  selectedNode.value = node
}

// 节点拖拽移动
const onNodeMouseDown = (e, node) => {
  if (e.button !== 0) return
  selectedNode.value = node
  isDragging = true
  dragNode = node
  dragOffset = {
    x: e.clientX - node.x,
    y: e.clientY - node.y
  }
  
  document.addEventListener('mousemove', onMouseMove)
  document.addEventListener('mouseup', onMouseUp)
}

const onMouseMove = (e) => {
  if (!isDragging || !dragNode) return
  dragNode.x = Math.max(0, e.clientX - dragOffset.x)
  dragNode.y = Math.max(0, e.clientY - dragOffset.y)
  updateEdges()
}

const onMouseUp = () => {
  isDragging = false
  dragNode = null
  document.removeEventListener('mousemove', onMouseMove)
  document.removeEventListener('mouseup', onMouseUp)
}

// 连线功能
const startConnect = (e, node, port) => {
  connectingFrom = { node, port }
}

const endConnect = (e, node, port) => {
  if (!connectingFrom || connectingFrom.node.id === node.id) {
    connectingFrom = null
    return
  }
  
  // 检查是否已存在相同连线
  const exists = edges.value.some(
    edge => edge.from === connectingFrom.node.id && edge.to === node.id
  )
  if (!exists) {
    edges.value.push({
      from: connectingFrom.node.id,
      to: node.id
    })
    updateEdges()
  }
  connectingFrom = null
}

// 更新边的坐标
const updateEdges = () => {
  nextTick(() => {
    edges.value.forEach(edge => {
      const fromNode = nodes.value.find(n => n.id === edge.from)
      const toNode = nodes.value.find(n => n.id === edge.to)
      if (fromNode && toNode) {
        edge.x1 = fromNode.x + 120
        edge.y1 = fromNode.y + 30
        edge.x2 = toNode.x
        edge.y2 = toNode.y + 30
      }
    })
  })
}

// 打开节点配置
const openNodeConfig = (node) => {
  selectedNode.value = node
}

// 更新节点配置
const updateNodeConfig = () => {
  // 配置更新是响应式的，这里可以添加额外逻辑
}

// 删除节点
const deleteNode = () => {
  if (!selectedNode.value) return
  ElMessageBox.confirm('确定删除此节点？', '提示', {
    confirmButtonText: '确定',
    cancelButtonText: '取消',
    type: 'warning'
  }).then(() => {
    const nodeId = selectedNode.value.id
    nodes.value = nodes.value.filter(n => n.id !== nodeId)
    edges.value = edges.value.filter(e => e.from !== nodeId && e.to !== nodeId)
    selectedNode.value = null
  }).catch(() => {})
}

// 自动布局
const autoLayout = () => {
  if (nodes.value.length === 0) return
  
  const startX = 50
  const startY = 50
  const levelHeight = 120
  const nodeGap = 40
  
  // 简单的层级布局：按类型排序
  const typeOrder = ['start', 'approver', 'condition', 'notify', 'end']
  const levels = {}
  
  nodes.value.forEach((node, idx) => {
    const levelIdx = typeOrder.indexOf(node.type)
    const level = levelIdx >= 0 ? levelIdx : Math.floor(idx / 3)
    if (!levels[level]) levels[level] = []
    levels[level].push(node)
  })
  
  Object.keys(levels).sort((a, b) => a - b).forEach((level, li) => {
    const nodesInLevel = levels[level]
    const totalWidth = nodesInLevel.length * 160 + (nodesInLevel.length - 1) * nodeGap
    let xOffset = (800 - totalWidth) / 2
    
    nodesInLevel.forEach(node => {
      node.x = Math.max(startX, xOffset)
      node.y = startY + li * levelHeight
      xOffset += 160 + nodeGap
    })
  })
  
  // 重建默认连线
  edges.value = []
  const sortedLevels = Object.keys(levels).sort((a, b) => a - b)
  for (let i = 0; i < sortedLevels.length - 1; i++) {
    const currentLevel = levels[sortedLevels[i]]
    const nextLevel = levels[sortedLevels[parseInt(i) + 1]]
    if (currentLevel.length > 0 && nextLevel.length > 0) {
      edges.value.push({
        from: currentLevel[currentLevel.length - 1].id,
        to: nextLevel[0].id
      })
    }
  }
  
  nextTick(() => updateEdges())
  ElMessage.success('自动布局完成')
}

// 清空画布
const clearCanvas = () => {
  ElMessageBox.confirm('确定清空画布？所有节点将被删除', '警告', {
    confirmButtonText: '确定',
    cancelButtonText: '取消',
    type: 'warning'
  }).then(() => {
    nodes.value = [{
      id: 'node-0',
      type: 'start',
      name: '开始',
      x: 400,
      y: 50,
      config: {}
    }]
    edges.value = []
    nodeIdCounter = 1
    selectedNode.value = null
  }).catch(() => {})
}

// 保存工作流
const saveWorkflow = async () => {
  if (!currentWorkflow.value) return
  
  try {
    const res = await axios.put('/api/approval-workflow/' + currentWorkflow.value.id, {
      nodes: JSON.stringify(nodes.value),
      edges: JSON.stringify(edges.value)
    })
    if (res.data.success) {
      ElMessage.success('保存成功')
      showDesigner.value = false
      loadWorkflows()
    }
  } catch (e) {
    ElMessage.error('保存失败')
  }
}

// 切换状态
const toggleStatus = async (row) => {
  const newStatus = row.status === 1 ? 0 : 1
  try {
    const res = await axios.put('/api/approval-workflow/' + row.id, {
      status: newStatus
    })
    if (res.data.success) {
      ElMessage.success(newStatus === 1 ? '已启用' : '已停用')
      loadWorkflows()
    }
  } catch (e) {
    ElMessage.error('操作失败')
  }
}

// 删除工作流
const deleteWorkflow = (row) => {
  ElMessageBox.confirm('确定删除流程「' + row.name + '」？', '警告', {
    confirmButtonText: '确定',
    cancelButtonText: '取消',
    type: 'warning'
  }).then(async () => {
    try {
      const res = await axios.delete('/api/approval-workflow/' + row.id)
      if (res.data.success) {
        ElMessage.success('删除成功')
        loadWorkflows()
      }
    } catch (e) {
      ElMessage.error('删除失败')
    }
  }).catch(() => {})
}

onMounted(() => {
  loadWorkflows()
})
</script>

<style scoped>
.approval-workflow-config {
  padding: 20px;
}
.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}
.designer-container {
  display: flex;
  height: 70vh;
  border: 1px solid #e4e7ed;
  border-radius: 4px;
  overflow: hidden;
}
.toolbar {
  width: 180px;
  background: #f5f7fa;
  border-right: 1px solid #e4e7ed;
  padding: 15px;
  overflow-y: auto;
}
.toolbar h4 {
  margin: 0 0 12px 0;
  font-size: 14px;
  color: #303133;
}
.node-palette {
  display: flex;
  flex-direction: column;
  gap: 8px;
}
.palette-item {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 10px 12px;
  background: white;
  border-radius: 6px;
  cursor: grab;
  font-size: 13px;
  border: 1px solid #e4e7ed;
  transition: all 0.2s;
}
.palette-item:hover {
  border-color: #409eff;
  box-shadow: 0 2px 8px rgba(64, 158, 255, 0.15);
}
.node-icon {
  font-size: 18px;
}
.canvas-container {
  flex: 1;
  position: relative;
  background: #fafbfc;
  overflow: hidden;
  background-image:
    radial-gradient(circle, #ddd 1px, transparent 1px);
  background-size: 20px 20px;
}
.connections-svg {
  position: absolute;
  top: 0;
  left: 0;
  width: 100%;
  height: 100%;
  pointer-events: none;
  z-index: 1;
}
.flow-node {
  position: absolute;
  width: 120px;
  min-height: 60px;
  background: white;
  border: 2px solid #dcdfe6;
  border-radius: 8px;
  cursor: move;
  z-index: 2;
  user-select: none;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  transition: box-shadow 0.2s, border-color 0.2s;
}
.flow-node:hover {
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.1);
}
.flow-node.selected {
  border-color: #409eff;
  box-shadow: 0 0 0 3px rgba(64, 158, 255, 0.2);
}
.flow-node.start {
  background: linear-gradient(135deg, #67c23a 0%, #85ce61 100%);
  color: white;
  border-color: #67c23a;
}
.flow-node.approver {
  background: linear-gradient(135deg, #409eff 0%, #66b1ff 100%);
  color: white;
  border-color: #409eff;
}
.flow-node.condition {
  background: linear-gradient(135deg, #e6a23c 0%, #ebb563 100%);
  color: white;
  border-color: #e6a23c;
}
.flow-node.notify {
  background: linear-gradient(135deg, #f56c6c 0%, #f78989 100%);
  color: white;
  border-color: #f56c6c;
}
.flow-node.end {
  background: linear-gradient(135deg, #909399 0%, #a6a9ad 100%);
  color: white;
  border-color: #909399;
}
.node-header {
  font-weight: bold;
  font-size: 13px;
  text-align: center;
}
.node-body {
  font-size: 11px;
  opacity: 0.9;
  margin-top: 4px;
}
.connector {
  position: absolute;
  width: 12px;
  height: 12px;
  background: #409eff;
  border: 2px solid white;
  border-radius: 50%;
  cursor: crosshair;
  z-index: 3;
}
.connector.output {
  right: -6px;
  top: 50%;
  transform: translateY(-50%);
}
.connector.input {
  left: -6px;
  top: 50%;
  transform: translateY(-50%);
}
.connector:hover {
  transform: translateY(-50%) scale(1.3);
  background: #66b1ff;
}
.property-panel {
  width: 260px;
  background: #fafbfc;
  border-left: 1px solid #e4e7ed;
  padding: 15px;
  overflow-y: auto;
}
.property-panel h4 {
  margin: 0 0 15px 0;
  font-size: 14px;
  color: #303133;
}
.empty-canvas {
  position: absolute;
  top: 50%;
  left: 50%;
  transform: translate(-50%, -50%);
  text-align: center;
  color: #999;
}
</style>
