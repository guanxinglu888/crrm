<template>
  <div class="workflow-rules-container">
    <el-card class="header-card">
      <div class="header-actions">
        <div class="title-section">
          <h2>智能流程规则配置</h2>
          <p class="subtitle">配置业务实体的下一步操作建议规则</p>
        </div>
        <div class="action-buttons">
          <el-button type="primary" @click="initDefaults" :loading="initLoading">
            初始化默认规则
          </el-button>
          <el-button @click="refreshRules">
            刷新
          </el-button>
        </div>
      </div>
    </el-card>

    <el-card class="content-card">
      <el-tabs v-model="activeGroup" @tab-change="handleGroupChange">
        <el-tab-pane
          v-for="group in groupedRules"
          :key="group.group_name"
          :label="group.group_name"
          :name="group.group_name"
        >
          <el-table :data="group.rules" border stripe style="width: 100%">
            <el-table-column prop="config_name" label="规则名称" min-width="150" />
            <el-table-column label="状态" width="100" align="center">
              <template #default="{ row }">
                <el-tag :type="row.is_enabled ? 'success' : 'info'" size="small">
                  {{ row.is_enabled ? '启用' : '禁用' }}
                </el-tag>
              </template>
            </el-table-column>
            <el-table-column label="建议操作" width="150">
              <template #default="{ row }">
                <span v-if="row.config_value">
                  {{ row.config_value.action_icon }} {{ row.config_value.action_label || row.config_value.next_action }}
                </span>
              </template>
            </el-table-column>
            <el-table-column prop="description" label="说明" min-width="200" show-overflow-tooltip />
            <el-table-column label="操作" width="150" fixed="right" align="center">
              <template #default="{ row }">
                <el-button link type="primary" @click="showEditDialog(row)">编辑</el-button>
                <el-switch
                  v-model="row.is_enabled"
                  size="small"
                  @change="toggleRule(row)"
                />
              </template>
            </el-table-column>
          </el-table>
        </el-tab-pane>

        <el-tab-pane v-if="!groupedRules.length" label="全部" name="全部">
          <el-empty description="暂无规则配置，请点击「初始化默认规则」">
            <el-button type="primary" @click="initDefaults">初始化默认规则</el-button>
          </el-empty>
        </el-tab-pane>
      </el-tabs>
    </el-card>

    <el-dialog
      v-model="editDialogVisible"
      :title="'编辑规则 - ' + editingRule?.config_name"
      width="600px"
      destroy-on-close
    >
      <el-form :model="editForm" label-width="100px" v-if="editForm">
        <el-form-item label="规则名称">
          <el-input v-model="editForm.config_name" />
        </el-form-item>
        <el-form-item label="说明">
          <el-input v-model="editForm.description" type="textarea" rows="2" />
        </el-form-item>
        <el-form-item label="建议操作">
          <el-input v-model="editForm.config_value.next_action" placeholder="操作名称" style="width: 200px; margin-right: 10px;" />
          <el-input v-model="editForm.config_value.action_icon" placeholder="图标" style="width: 80px;" />
        </el-form-item>
        <el-form-item label="操作描述">
          <el-input v-model="editForm.config_value.description" type="textarea" rows="2" />
        </el-form-item>
        <el-form-item label="优先级">
          <el-select v-model="editForm.config_value.priority">
            <el-option label="紧急 (critical)" value="critical" />
            <el-option label="高 (high)" value="high" />
            <el-option label="中 (medium)" value="medium" />
            <el-option label="低 (low)" value="low" />
          </el-select>
        </el-form-item>
        <el-form-item label="快捷操作">
          <el-checkbox-group v-model="editForm.config_value.quick_actions">
            <el-checkbox label="follow">跟进</el-checkbox>
            <el-checkbox label="call">拨号</el-checkbox>
            <el-checkbox label="create_opportunity">商机</el-checkbox>
            <el-checkbox label="create_quotation">报价</el-checkbox>
            <el-checkbox label="create_contract">合同</el-checkbox>
          </el-checkbox-group>
        </el-form-item>
        <el-form-item label="启用状态">
          <el-switch v-model="editForm.is_enabled" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="editDialogVisible = false">取消</el-button>
        <el-button type="primary" @click="saveRule" :loading="saveLoading">保存</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import request from '@/api/request'

const activeGroup = ref('全部')
const groupedRules = ref<any[]>([])
const loading = ref(false)
const initLoading = ref(false)
const saveLoading = ref(false)
const editDialogVisible = ref(false)
const editingRule = ref<any>(null)
const editForm = ref<any>(null)

async function loadRules() {
  loading.value = true
  try {
    const res = await request.get('/workflow-config/suggestion-rules')
    if (res.code === 200) {
      groupedRules.value = res.data || []
      if (groupedRules.value.length > 0 && !activeGroup.value) {
        activeGroup.value = groupedRules.value[0].group_name
      }
    }
  } catch (e: any) {
    ElMessage.error(e.message || '加载规则失败')
  } finally {
    loading.value = false
  }
}

function handleGroupChange() {}

async function refreshRules() {
  await loadRules()
  ElMessage.success('已刷新')
}

async function initDefaults() {
  try {
    await ElMessageBox.confirm(
      '确定要初始化默认规则吗？这将创建所有业务规则。',
      '初始化确认',
      { confirmButtonText: '确定', cancelButtonText: '取消', type: 'info' }
    )
    initLoading.value = true
    const res = await request.post('/workflow-config/init-default-rules')
    if (res.code === 200) {
      ElMessage.success('初始化成功')
      await loadRules()
    } else {
      ElMessage.error(res.message || '初始化失败')
    }
  } catch (e: any) {
    if (e !== 'cancel') {
      ElMessage.error(e.message || '初始化失败')
    }
  } finally {
    initLoading.value = false
  }
}

function showEditDialog(row: any) {
  editingRule.value = row
  editForm.value = JSON.parse(JSON.stringify(row))
  editDialogVisible.value = true
}

async function toggleRule(row: any) {
  try {
    await request.put('/workflow-config/rule/' + row.config_key, {
      is_enabled: row.is_enabled
    })
    ElMessage.success(row.is_enabled ? '已启用' : '已禁用')
  } catch (e: any) {
    row.is_enabled = !row.is_enabled
    ElMessage.error(e.message || '操作失败')
  }
}

async function saveRule() {
  if (!editingRule.value) return

  saveLoading.value = true
  try {
    const res = await request.put('/workflow-config/rule/' + editingRule.value.config_key, {
      config_value: editForm.value.config_value,
      config_name: editForm.value.config_name,
      description: editForm.value.description,
      is_enabled: editForm.value.is_enabled
    })

    if (res.code === 200) {
      ElMessage.success('保存成功')
      editDialogVisible.value = false
      await loadRules()
    } else {
      ElMessage.error(res.message || '保存失败')
    }
  } catch (e: any) {
    ElMessage.error(e.message || '保存失败')
  } finally {
    saveLoading.value = false
  }
}

onMounted(() => {
  loadRules()
})
</script>

<style scoped>
.workflow-rules-container {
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
}

.title-section h2 {
  margin: 0 0 6px 0;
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
}

.content-card {
  border-radius: 8px;
}
</style>
