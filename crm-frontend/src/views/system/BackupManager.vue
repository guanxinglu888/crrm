<template>
  <div class="backup-container">
    <el-card>
      <template #header>
        <div class="card-header">
          <span>📦 数据备份与清理</span>
          <div>
            <el-button type="primary" @click="showFullBackup = true">
              <el-icon><Download /></el-icon> 完整备份
            </el-button>
            <el-button type="success" @click="quickBackup">
              <el-icon><Clock /></el-icon> 快速备份
            </el-button>
          </div>
        </div>
      </template>

      <el-tabs v-model="activeTab" @tab-change="handleTabChange">
        <!-- 备份列表 Tab -->
        <el-tab-pane label="备份列表" name="list">
          <el-table :data="backupList" v-loading="loading" style="width: 100%">
            <el-table-column prop="filename" label="文件名" width="300" />
            <el-table-column prop="size_mb" label="大小(MB)" width="100" />
            <el-table-column prop="create_time" label="创建时间" width="180" />
            <el-table-column label="操作" width="250">
              <template #default="scope">
                <el-button size="small" type="primary" @click="restoreBackup(scope.row)">恢复</el-button>
                <el-button size="small" type="warning" @click="downloadBackup(scope.row)">下载</el-button>
                <el-button size="small" type="danger" @click="deleteBackup(scope.row)">删除</el-button>
              </template>
            </el-table-column>
          </el-table>

          <el-pagination
            class="pagination"
            :current-page="1"
            :page-size="20"
            layout="total, prev, pager, next"
            :total="backupList.length"
          />
        </el-tab-pane>

        <!-- 数据清理 Tab (新增) -->
        <el-tab-pane label="🗑️ 数据清理" name="cleanup">
          <el-alert
            title="⚠️ 数据清理警告"
            type="error"
            :closable="false"
            show-icon
            style="margin-bottom: 20px"
          >
            <template #default>
              <p><strong>危险操作：</strong>数据清理将永久删除数据库中的数据，此操作不可逆！</p>
              <ul style="margin-top: 8px; padding-left: 20px">
                <li>系统会在清理前<strong>自动创建完整备份</strong></li>
                <li>请仔细选择要清理的表和时间范围</li>
                <li>建议先使用"预览"功能确认影响范围</li>
                <li><strong style="color: red">admin 账号将被自动保护，不会被删除</strong></li>
              </ul>
            </template>
          </el-alert>

          <!-- 步骤指示器 -->
          <el-steps :active="cleanupStep" finish-status="success" simple style="margin-bottom: 25px">
            <el-step title="选择表" />
            <el-step title="设置条件" />
            <el-step title="预览确认" />
            <el-step title="执行清理" />
          </el-steps>

          <!-- 步骤1：选择要清理的表 -->
          <div v-if="cleanupStep === 0" class="step-container">
            <h4 style="margin-bottom: 15px">1️⃣ 选择要清理的业务数据表</h4>

            <el-alert
              title="💡 提示：默认只选择业务数据，系统配置和用户账号受保护"
              type="info"
              :closable="false"
              show-icon
              style="margin-bottom: 15px"
            >
              <template #default>
                <div style="display: flex; gap: 20px; margin-top: 8px; font-size: 13px">
                  <span><strong style="color: #67c23a">● 业务数据</strong> - 可安全清理</span>
                  <span><strong style="color: #e6a23c">● 系统配置</strong> - 需谨慎选择</span>
                  <span><strong style="color: #f56c6c">● 用户账号</strong> - 受保护不可选</span>
                </div>
              </template>
            </el-alert>

            <!-- 操作栏 -->
            <div class="action-bar">
              <el-input
                v-model="tableSearchText"
                placeholder="搜索表名..."
                clearable
                prefix-icon="Search"
                style="width: 300px"
              />
              <div class="button-group">
                <el-button type="success" @click="selectAllBusinessTables">
                  ✅ 全选业务数据
                </el-button>
                <el-button type="warning" @click="selectAllConfigTables">
                  ⚠️ 含系统配置
                </el-button>
                <el-button @click="deselectAllTables">
                  ❌ 取消全选
                </el-button>
              </div>
            </div>

            <!-- 已选择的表提示 -->
            <div v-if="selectedTables.length > 0" class="selection-info">
              <span class="selection-count">✅ 已选择 {{ selectedTables.length }} 个表</span>
              <div class="selected-tags">
                <el-tag
                  v-for="(tableName, idx) in selectedTables.slice(0, 30)"
                  :key="tableName"
                  closable
                  size="small"
                  :type="getTableType(tableName) === 'config' ? 'warning' : 'success'"
                  @close="removeTableFromSelection(tableName)"
                >
                  {{ tableName }}
                  <span v-if="getTableType(tableName) === 'config'" style="margin-left: 5px; font-size: 11px">[配置]</span>
                </el-tag>
                <span v-if="selectedTables.length > 30" class="more-hint">
                  ...还有 {{ selectedTables.length - 30 }} 个表
                </span>
              </div>
            </div>

            <!-- 按模块分组的表格列表 -->
            <div v-if="groupedTables && Object.keys(groupedTables).length > 0" class="table-selection-area">
              <el-collapse v-model="expandedModules">
                <el-collapse-item
                  v-for="(tables, moduleName) in filteredGroupedTables"
                  :key="moduleName"
                  :name="moduleName"
                >
                  <template #title>
                    <div class="module-header">
                      <div class="module-title">
                        <el-tag size="small" :type="getModuleTagType(moduleName)">
                          {{ moduleName }}
                        </el-tag>
                        <span class="module-count">{{ tables.length }} 个表</span>
                        <el-tag size="small" :type="getModuleTableTypeStats(tables).business > 0 ? 'success' : 'info'" style="margin-left: 10px">
                          {{ getModuleTableTypeStats(tables).business }} 业务
                        </el-tag>
                        <el-tag size="small" :type="getModuleTableTypeStats(tables).config > 0 ? 'warning' : 'info'">
                          {{ getModuleTableTypeStats(tables).config }} 配置
                        </el-tag>
                      </div>
                      <el-checkbox
                        :model-value="isModuleFullySelected(moduleName)"
                        :indeterminate="isModulePartiallySelected(moduleName)"
                        @change="(val) => toggleModuleSelection(moduleName, val)"
                      >
                        全选此模块
                      </el-checkbox>
                    </div>
                  </template>

                  <!-- 简化的可点击列表 -->
                  <div class="table-list">
                    <div
                      v-for="table in tables"
                      :key="table.table_name"
                      class="table-item"
                      :class="{
                        'is-selected': isTableSelected(table.table_name),
                        'is-config-table': table.is_config_table,
                        'is-user-table': table.is_user_table,
                        'is-disabled': table.is_user_table
                      }"
                      @click="toggleSingleTableSelection(table)"
                    >
                      <div class="table-info">
                        <el-checkbox
                          :model-value="isTableSelected(table.table_name)"
                          :disabled="table.is_user_table"
                          @click.stop
                        />
                        <code class="table-name">{{ table.table_name }}</code>
                        <el-tag
                          size="small"
                          :type="table.is_user_table ? 'danger' : (table.is_config_table ? 'warning' : 'success')"
                          style="margin-left: 8px"
                        >
                          {{ table.is_user_table ? '🔒 用户账号' : (table.is_config_table ? '⚙️ 系统配置' : '📊 业务数据') }}
                        </el-tag>
                      </div>
                      <div class="table-meta">
                        <el-tag
                          size="small"
                          :type="isTableSelected(table.table_name) ? '' : 'info'"
                        >
                          {{ formatNumber(table.row_count) }} 行
                        </el-tag>
                        <el-tag
                          size="small"
                          :type="isTableSelected(table.table_name) ? 'success' : 'info'"
                        >
                          {{ isTableSelected(table.table_name) ? '已选' : (table.is_user_table ? '受保护' : '未选') }}
                        </el-tag>
                      </div>
                    </div>
                  </div>
                </el-collapse-item>
              </el-collapse>
            </div>

            <div v-else v-loading="loadingTables" class="loading-area">
              <el-empty description="正在加载表信息..." />
            </div>

            <!-- 固定底部的操作栏 -->
            <div class="bottom-action-bar">
              <el-alert
                v-if="selectedTables.length === 0"
                title="请至少选择一个业务数据表"
                type="warning"
                :closable="false"
                show-icon
              />
              <el-button
                type="primary"
                size="large"
                @click="goToNextStep"
              >
                下一步：设置条件 →
              </el-button>
            </div>
          </div>

          <!-- 步骤2：设置清理条件 -->
          <div v-else-if="cleanupStep === 1" class="step-container" style="padding-bottom: 80px">
            <h4 style="margin-bottom: 15px">2️⃣ 设置清理条件</h4>

            <el-form :model="cleanupConditions" label-width="140px" style="max-width: 600px">
              <el-form-item label="时间范围">
                <el-radio-group v-model="cleanupMode">
                  <el-radio value="time_range">按时间范围清理</el-radio>
                  <el-radio value="all_data">清空全部数据</el-radio>
                </el-radio-group>
              </el-form-item>

              <el-form-item v-if="cleanupMode === 'time_range'" label="清理多久前的数据">
                <el-select v-model="cleanupConditions.days" placeholder="选择时间范围">
                  <el-option label="30天前" :value="30" />
                  <el-option label="90天前（推荐）" :value="90" />
                  <el-option label="180天前" :value="180" />
                  <el-option label="1年前" :value="365" />
                  <el-option label="2年前" :value="730" />
                  <el-option label="自定义" :value="0" />
                </el-select>

                <el-input-number
                  v-if="cleanupConditions.days === 0"
                  v-model="customDays"
                  :min="1"
                  :max="3650"
                  style="margin-left: 10px; width: 150px"
                />
                <span v-if="cleanupConditions.days === 0" style="margin-left: 5px">天</span>
              </el-form-item>

              <el-form-item label="自动备份">
                <el-switch
                  v-model="cleanupConditions.auto_backup"
                  active-text="清理前自动备份（推荐）"
                  inactive-text="不备份（危险）"
                />
                <el-alert
                  v-if="!cleanupConditions.auto_backup"
                  title="⚠️ 不备份将无法恢复数据！"
                  type="error"
                  :closable="false"
                  show-icon
                  style="margin-top: 10px"
                />
              </el-form-item>
            </el-form>

            <!-- 固定底部操作栏 -->
            <div class="bottom-action-bar">
              <div></div>
              <div class="button-group">
                <el-button size="large" @click="prevStep">← 上一步</el-button>
                <el-button size="large" type="primary" @click="previewCleanup">预览影响范围 →</el-button>
              </div>
            </div>
          </div>

          <!-- 步骤3：预览确认 -->
          <div v-else-if="cleanupStep === 2" class="step-container" style="padding-bottom: 80px">
            <h4 style="margin-bottom: 15px">3️⃣ 预览将要清理的数据</h4>

            <div v-if="previewResult" v-loading="previewLoading">
              <el-result
                icon="warning"
                title="请仔细确认以下清理操作"
                sub-title="此操作将永久删除数据，不可恢复！"
              />

              <el-descriptions :column="2" border style="margin: 20px 0">
                <el-descriptions-item label="选择的表数量">
                  {{ selectedTables.length }} 个
                </el-descriptions-item>
                <el-descriptions-item label="清理条件">
                  {{ cleanupMode === 'all_data' ? '清空全部数据' : cleanupConditions.days + '天前的数据' }}
                </el-descriptions-item>
                <el-descriptions-item label="预计删除总行数">
                  <span style="color: #f56c6c; font-weight: bold; font-size: 18px">
                    {{ formatNumber(previewResult.total_affected_rows) }}
                  </span>
                </el-descriptions-item>
                <el-descriptions-item label="是否自动备份">
                  <el-tag :type="cleanupConditions.auto_backup ? 'success' : 'danger'">
                    {{ cleanupConditions.auto_backup ? '是（推荐）' : '否（危险）' }}
                  </el-tag>
                </el-descriptions-item>
              </el-descriptions>

              <h5 style="margin: 15px 0">各表详情：</h5>
              <el-table :data="Object.values(previewResult.preview)" max-height="280" stripe>
                <el-table-column prop="table_name" label="表名" width="200">
                  <template #default="scope">
                    <code>{{ scope.row.table_name }}</code>
                  </template>
                </el-table-column>
                <el-table-column prop="affected_rows" label="将删除行数" width="150">
                  <template #default="scope">
                    <span :style="{ color: scope.row.affected_rows > 0 ? '#f56c6c' : '#67c23a', fontWeight: 'bold' }">
                      {{ formatNumber(scope.row.affected_rows) }}
                    </span>
                  </template>
                </el-table-column>
                <el-table-column prop="condition" label="条件" />
              </el-table>

              <!-- 固定底部操作栏 -->
              <div class="bottom-action-bar" style="margin-top: 20px">
                <el-alert
                  title="⚠️ 请确认以上清理操作"
                  type="error"
                  :closable="false"
                  show-icon
                  style="max-width: 400px"
                />
                <div class="button-group">
                  <el-button size="large" @click="prevStep">← 返回修改</el-button>
                  <el-button
                    size="large"
                    type="danger"
                    @click="showConfirmDialog = true"
                    :loading="executingCleanup"
                  >
                    🗑️ 确认执行清理
                  </el-button>
                </div>
              </div>
            </div>

            <div v-else v-loading="true" style="text-align: center; padding: 40px">
              <p>正在计算影响范围...</p>
            </div>
          </div>

          <!-- 步骤4：执行结果 -->
          <div v-else-if="cleanupStep === 3" class="step-container">
            <h4 style="margin-bottom: 15px">4️⃣ 清理完成</h4>

            <el-result
              :icon="cleanupFinalResult?.success ? 'success' : 'error'"
              :title="cleanupFinalResult?.success ? '✅ 数据清理成功！' : '❌ 数据清理失败'"
              :sub-title="cleanupFinalResult?.message"
            >

              <template #extra v-if="cleanupFinalResult?.success">
                <el-descriptions :column="2" border style="margin-top: 20px">
                  <el-descriptions-item label="开始时间">
                    {{ cleanupFinalResult.start_time }}
                  </el-descriptions-item>
                  <el-descriptions-item label="结束时间">
                    {{ cleanupFinalResult.end_time }}
                  </el-descriptions-item>
                  <el-descriptions-item label="总删除行数">
                    <span style="color: #f56c6c; font-weight: bold; font-size: 16px">
                      {{ formatNumber(cleanupFinalResult.total_deleted) }}
                    </span>
                  </el-descriptions-item>
                  <el-descriptions-item label="备份文件">
                    <el-link v-if="cleanupFinalResult.backup_result" type="primary">
                      {{ cleanupFinalResult.backup_result.filename }}
                    </el-link>
                    <span v-else>未备份</span>
                  </el-descriptions-item>
                </el-descriptions>

                <el-collapse style="margin-top: 20px">
                  <el-collapse-item title="查看各表清理详情" name="details">
                    <el-table :data="Object.values(cleanupFinalResult.cleanup_details || {})" stripe>
                      <el-table-column prop="table_name" label="表名" width="200" />
                      <el-table-column prop="deleted_rows" label="删除行数" width="120" />
                      <el-table-column prop="status" label="状态" width="100">
                        <template #default="scope">
                          <el-tag :type="scope.row.status === 'success' ? 'success' : 'danger'" size="small">
                            {{ scope.row.status === 'success' ? '成功' : '失败' }}
                          </el-tag>
                        </template>
                      </el-table-column>
                      <el-table-column prop="error" label="错误信息" />
                    </el-table>
                  </el-collapse-item>
                </el-collapse>
              </template>

              <template #extra>
                <div style="margin-top: 20px">
                  <el-button type="primary" @click="resetCleanup">继续清理其他数据</el-button>
                  <el-button @click="activeTab = 'list'">查看备份文件</el-button>
                </div>
              </template>
            </el-result>
          </div>
        </el-tab-pane>

        <!-- 清理历史 Tab -->
        <el-tab-pane label="📋 清理历史" name="history">
          <el-table :data="cleanupHistory" v-loading="loadingHistory" style="width: 100%">
            <el-table-column prop="timestamp" label="操作时间" width="180" />
            <el-table-column label="清理的表" min-width="200">
              <template #default="scope">
                <el-tag
                  v-for="table in (scope.row.tables_cleaned || []).slice(0, 3)"
                  :key="table"
                  size="small"
                  style="margin: 2px"
                >
                  {{ table }}
                </el-tag>
                <el-tag
                  v-if="(scope.row.tables_cleaned || []).length > 3"
                  size="small"
                  type="info"
                >
                  +{{ (scope.row.tables_cleaned || []).length - 3 }}
                </el-tag>
              </template>
            </el-table-column>
            <el-table-column prop="total_deleted" label="删除行数" width="120">
              <template #default="scope">
                <span style="color: #f56c6c">{{ formatNumber(scope.row.total_deleted) }}</span>
              </template>
            </el-table-column>
            <el-table-column prop="backup_file" label="备份文件" width="200">
              <template #default="scope">
                <el-link v-if="scope.row.backup_file" type="primary">
                  {{ scope.row.backup_file }}
                </el-link>
                <span v-else>-</span>
              </template>
            </el-table-column>
            <el-table-column prop="success" label="状态" width="80">
              <template #default="scope">
                <el-tag :type="scope.row.success ? 'success' : 'danger'" size="small">
                  {{ scope.row.success ? '成功' : '失败' }}
                </el-tag>
              </template>
            </el-table-column>
          </el-table>

          <el-pagination
            class="pagination"
            :current-page="1"
            :page-size="20"
            layout="total, prev, pager, next"
            :total="cleanupHistory.length"
          />
        </el-tab-pane>

        <!-- 备份设置 Tab -->
        <el-tab-pane label="设置" name="settings">
          <el-form :model="settings" label-width="120px">
            <el-form-item label="自动备份">
              <el-switch v-model="settings.auto_backup" />
            </el-form-item>
            <el-form-item label="备份频率" v-if="settings.auto_backup">
              <el-select v-model="settings.frequency">
                <el-option label="每天" value="daily" />
                <el-option label="每周" value="weekly" />
                <el-option label="每月" value="monthly" />
              </el-select>
            </el-form-item>
            <el-form-item label="保留数量">
              <el-input-number v-model="settings.keep_count" :min="5" :max="50" />
            </el-form-item>
            <el-form-item>
              <el-button type="primary" @click="saveSettings">保存设置</el-button>
              <el-button @click="manualCleanup">立即清理旧备份</el-button>
            </el-form-item>
          </el-form>
        </el-tab-pane>
      </el-tabs>
    </el-card>

    <!-- 完整备份对话框 -->
    <el-dialog v-model="showFullBackup" title="完整备份" width="400px">
      <el-form>
        <el-form-item label="备份名称">
          <el-input v-model="backupName" placeholder="留空则自动生成" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="showFullBackup = false">取消</el-button>
        <el-button type="primary" @click="createFullBackup" :loading="backingUp">开始备份</el-button>
      </template>
    </el-dialog>

    <!-- 恢复确认对话框 -->
    <el-dialog v-model="showRestore" title="确认恢复" width="400px">
      <el-alert
        title="恢复操作将覆盖当前所有数据！"
        type="warning"
        :closable="false"
        style="margin-bottom: 15px"
      />
      <p>确定要从备份 <strong>{{ selectedBackup?.filename }}</strong> 恢复吗？</p>
      <template #footer>
        <el-button @click="showRestore = false">取消</el-button>
        <el-button type="danger" @click="confirmRestore">确认恢复</el-button>
      </template>
    </el-dialog>

    <!-- 最终确认对话框 -->
    <el-dialog
      v-model="showConfirmDialog"
      title="⚠️ 最后确认"
      width="500px"
      :close-on-click-modal="false"
      :close-on-press-escape="false"
    >
      <el-alert
        title="此操作将永久删除数据！"
        type="error"
        :closable="false"
        show-icon
        style="margin-bottom: 20px"
      >
        <template #default>
          <p style="font-size: 14px; line-height: 1.6">
            您即将删除 <strong>{{ selectedTables.length }}</strong> 个表中的约
            <strong>{{ formatNumber(previewResult?.total_affected_rows || 0) }}</strong> 条数据记录。
          </p>
          <p v-if="cleanupConditions.auto_backup" style="color: #67c23a; margin-top: 10px">
            ✅ 系统将在清理前自动创建完整备份，如遇问题可从备份恢复。
          </p>
          <p v-else style="color: #f56c6c; margin-top: 10px">
            ❌ 您选择了不备份数据，一旦删除将无法恢复！
          </p>
        </template>
      </el-alert>

      <el-form label-position="top">
        <el-form-item label="请输入 CONFIRM 以确认此危险操作">
          <el-input
            v-model="confirmText"
            placeholder="CONFIRM"
            clearable
          />
        </el-form-item>
      </el-form>

      <template #footer>
        <el-button @click="showConfirmDialog = false" :disabled="executingCleanup">
          我再想想
        </el-button>
        <el-button
          type="danger"
          :loading="executingCleanup"
          :disabled="confirmText !== 'CONFIRM'"
          @click="executeDataCleanup"
        >
          🗑️ 确认删除数据
        </el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { Download, Clock, Search, Right, Select } from '@element-plus/icons-vue'
import request from '@/api/request'

const activeTab = ref('list')
const backupList = ref([])
const loading = ref(false)
const showFullBackup = ref(false)
const showRestore = ref(false)
const selectedBackup = ref<any>(null)
const backupName = ref('')
const backingUp = ref(false)

// 数据清理相关状态
const cleanupStep = ref(0)
const selectedTables = ref<string[]>([])
const allTables = ref<any[]>([])
const groupedTables = ref<any>(null)
const loadingTables = ref(false)
const tableSearchText = ref('')
const expandedModules = ref<string[]>([])

// 清理条件
const cleanupMode = ref('time_range')
const cleanupConditions = ref({
  days: 90,
  auto_backup: true
})
const customDays = ref(90)

// 预览和执行结果
const previewResult = ref<any>(null)
const previewLoading = ref(false)
const executingCleanup = ref(false)
const cleanupFinalResult = ref<any>(null)
const showConfirmDialog = ref(false)
const confirmText = ref('')

// 历史记录
const cleanupHistory = ref<any[]>([])
const loadingHistory = ref(false)

// 设置
const settings = ref({
  auto_backup: false,
  frequency: 'daily',
  keep_count: 10
})

// ==================== 计算属性 ====================

const filteredGroupedTables = computed(() => {
  if (!groupedTables.value) return {}

  if (!tableSearchText.value) return groupedTables.value

  const filtered: Record<string, any[]> = {}
  for (const [module, tables] of Object.entries(groupedTables.value)) {
    const matchedTables = (tables as any[]).filter((t: any) =>
      t.table_name.toLowerCase().includes(tableSearchText.value.toLowerCase())
    )
    if (matchedTables.length > 0) {
      filtered[module] = matchedTables
    }
  }
  return filtered
})

// ==================== 方法 ====================

const fetchBackups = async () => {
  try {
    loading.value = true
    const res = await request.get('/data-cleanup/backup/list')
    backupList.value = res.data.backups || []
  } catch (error) {
    ElMessage.error('获取备份列表失败')
  } finally {
    loading.value = false
  }
}

const fetchTables = async () => {
  try {
    loadingTables.value = true
    const res = await request.get('/data-cleanup/tables')

    if (res.data && res.data.all_tables) {
      allTables.value = res.data.all_tables
      groupedTables.value = res.data.grouped_tables

      // 默认展开所有模块
      expandedModules.value = Object.keys(res.data.grouped_tables)
    }
  } catch (error) {
    console.error('获取表列表失败:', error)
    ElMessage.error('获取可清理的表列表失败')
  } finally {
    loadingTables.value = false
  }
}

const fetchCleanupHistory = async () => {
  try {
    loadingHistory.value = true
    const res = await request.get('/data-cleanup/history')
    cleanupHistory.value = res.data.history || []
  } catch (error) {
    ElMessage.error('获取清理历史失败')
  } finally {
    loadingHistory.value = false
  }
}

const createFullBackup = async () => {
  try {
    backingUp.value = true
    const params = backupName.value ? { backup_name: backupName.value } : {}
    await request.post('/data-cleanup/backup/full', params)
    ElMessage.success('✅ 完整备份成功')
    showFullBackup.value = false
    backupName.value = ''
    fetchBackups()
  } catch (error: any) {
    ElMessage.error('备份失败: ' + (error.response?.data?.detail || error.message))
  } finally {
    backingUp.value = false
  }
}

const quickBackup = async () => {
  try {
    backingUp.value = true
    await request.post('/data-cleanup/backup/tables')
    ElMessage.success('✅ 快速备份成功')
    fetchBackups()
  } catch (error) {
    ElMessage.error('备份失败')
  } finally {
    backingUp.value = false
  }
}

const restoreBackup = (row: any) => {
  selectedBackup.value = row
  showRestore.value = true
}

const confirmRestore = async () => {
  try {
    await request.post('/data-cleanup/backup/restore', {
      backup_file: selectedBackup.value.full_path
    })
    ElMessage.success('✅ 恢复成功，页面将刷新')
    showRestore.value = false
    setTimeout(() => window.location.reload(), 1500)
  } catch (error) {
    ElMessage.error('恢复失败')
  }
}

const downloadBackup = (row: any) => {
  const link = document.createElement('a')
  link.href = row.full_path
  link.download = row.filename
  link.click()
  ElMessage.success('开始下载')
}

const deleteBackup = async (row: any) => {
  try {
    await ElMessageBox.confirm(
      '确定要删除备份 "' + row.filename + '" 吗？',
      '提示',
      { type: 'warning' }
    )
    await request.delete('/data-cleanup/backup/' + row.filename)
    ElMessage.success('删除成功')
    fetchBackups()
  } catch (error: any) {
    if (error !== 'cancel') ElMessage.error('删除失败')
  }
}

const saveSettings = () => {
  localStorage.setItem('backup_settings', JSON.stringify(settings.value))
  ElMessage.success('设置已保存')
}

const manualCleanup = async () => {
  try {
    await request.post('/data-cleanup/backup/auto-cleanup', {
      keep_count: settings.value.keep_count
    })
    ElMessage.success('旧备份清理完成')
    fetchBackups()
  } catch (error) {
    ElMessage.error('清理失败')
  }
}

// ==================== 数据清理相关方法 ====================

const handleTabChange = (tab: string) => {
  if (tab === 'cleanup' && (!allTables.value || allTables.value.length === 0)) {
    fetchTables()
  }
  if (tab === 'history') {
    fetchCleanupHistory()
  }
  if (tab === 'list') {
    fetchBackups()
  }
}

const selectAllTables = () => {
  if (!allTables.value || allTables.value.length === 0) {
    ElMessage.warning('表数据还在加载中...')
    return
  }
  // 排除 user 表以保护 admin 账号
  selectedTables.value = allTables.value
    .map((t: any) => t.table_name)
    .filter((name: string) => name.toLowerCase() !== 'user')
  ElMessage.success('✅ 已选择 ' + selectedTables.value.length + ' 个业务表')
}

// 只选择业务数据表（排除配置表和用户表）
const selectAllBusinessTables = () => {
  if (!allTables.value || allTables.value.length === 0) {
    ElMessage.warning('表数据还在加载中...')
    return
  }

  // 只选择非配置、非用户的业务表
  selectedTables.value = allTables.value
    .filter((t: any) => !t.is_config_table && !t.is_user_table)
    .map((t: any) => t.table_name)

  const configCount = allTables.value.filter((t: any) => t.is_config_table).length
  const userCount = allTables.value.filter((t: any) => t.is_user_table).length

  ElMessage.success(
    '✅ 已选择 ' + selectedTables.value.length + ' 个业务数据表' +
    (configCount > 0 ? '\n（已跳过 ' + configCount + ' 个系统配置表）' : '') +
    (userCount > 0 ? '（已保护 ' + userCount + ' 个用户表）' : '')
  )
}

// 选择业务数据 + 配置表（但不包括用户表）
const selectAllConfigTables = () => {
  if (!allTables.value || allTables.value.length === 0) {
    ElMessage.warning('表数据还在加载中...')
    return
  }

  // 选择所有非用户表（包括配置表）
  selectedTables.value = allTables.value
    .filter((t: any) => !t.is_user_table)
    .map((t: any) => t.table_name)

  const userCount = allTables.value.filter((t: any) => t.is_user_table).length

  ElMessage.warning(
    '⚠️ 已选择 ' + selectedTables.value.length + ' 个表（含系统配置）\n' +
    '用户表(' + userCount + '个)受保护未选'
  )
}

// 获取表的类型
const getTableType = (tableName: string): string => {
  const table = allTables.value.find((t: any) => t.table_name === tableName)
  if (!table) return 'business'
  if (table.is_user_table) return 'user'
  if (table.is_config_table) return 'config'
  return 'business'
}

// 获取模块中各类型表的统计
const getModuleTableTypeStats = (tables: any[]): { business: number; config: number; user: number } => {
  let business = 0, config = 0, user = 0

  tables.forEach((t: any) => {
    if (t.is_user_table) user++
    else if (t.is_config_table) config++
    else business++
  })

  return { business, config, user }
}

const deselectAllTables = () => {
  selectedTables.value = []
  ElMessage.info('已取消所有选择')
}

const removeTableFromSelection = (tableName: string) => {
  const index = selectedTables.value.indexOf(tableName)
  if (index > -1) {
    selectedTables.value.splice(index, 1)
  }
}

const isTableSelected = (tableName: string): boolean => {
  return selectedTables.value.includes(tableName)
}

const toggleSingleTableSelection = (table: any) => {
  // 保护 user 表（用户账号）
  if (table.is_user_table || table.table_name.toLowerCase() === 'user') {
    ElMessage.warning('🔒 用户账号表受保护，不允许清理（保护admin等系统账号）')
    return
  }

  // 配置表需要特别警告
  if (table.is_config_table && !isTableSelected(table.table_name)) {
    ElMessage.warning('⚠️ 这是系统配置表，请确认是否真的需要清理')
  }

  const index = selectedTables.value.indexOf(table.table_name)
  if (index > -1) {
    selectedTables.value.splice(index, 1)
  } else {
    selectedTables.value.push(table.table_name)
  }
}

const isModuleFullySelected = (moduleName: string): boolean => {
  const tables = groupedTables.value?.[moduleName]
  if (!tables) return false
  // 过滤掉 user 表
  const safeTables = tables.filter((t: any) => t.table_name.toLowerCase() !== 'user')
  return safeTables.length > 0 && safeTables.every((t: any) => selectedTables.value.includes(t.table_name))
}

const isModulePartiallySelected = (moduleName: string): boolean => {
  const tables = groupedTables.value?.[moduleName]
  if (!tables) return false
  const safeTables = tables.filter((t: any) => t.table_name.toLowerCase() !== 'user')
  const selectedCount = safeTables.filter((t: any) => selectedTables.value.includes(t.table_name)).length
  return selectedCount > 0 && selectedCount < safeTables.length
}

const toggleModuleSelection = (moduleName: string, checked: boolean) => {
  const tables = groupedTables.value?.[moduleName]
  if (!tables) return

  // 过滤掉 user 表
  const safeTables = tables.filter((t: any) => t.table_name.toLowerCase() !== 'user')
  const tableNames = safeTables.map((t: any) => t.table_name)

  if (checked) {
    // 添加该模块的所有表（排除已有的）
    tableNames.forEach((name: string) => {
      if (!selectedTables.value.includes(name)) {
        selectedTables.value.push(name)
      }
    })
  } else {
    // 移除该模块的所有表
    selectedTables.value = selectedTables.value.filter(
      (name: string) => !tableNames.includes(name)
    )
  }
}

const nextStep = () => {
  if (cleanupStep.value < 3) {
    cleanupStep.value++
  }
}

const goToNextStep = () => {
  if (selectedTables.value.length === 0) {
    ElMessage.warning('⚠️ 请先选择要清理的业务表！（可以点击"全选所有表"快速选择）')
    return
  }
  nextStep()
}

const prevStep = () => {
  if (cleanupStep.value > 0) {
    cleanupStep.value--
  }
}

const previewCleanup = async () => {
  try {
    previewLoading.value = true

    let days = cleanupConditions.value.days
    if (days === 0) {
      days = customDays.value
    }

    const requestData: any = {
      tables: selectedTables.value,
      days: cleanupMode.value === 'time_range' ? days : null
    }

    const res = await request.post('/data-cleanup/preview', requestData)
    previewResult.value = res.data

    cleanupStep.value = 2

  } catch (error: any) {
    ElMessage.error('预览失败: ' + (error.response?.data?.detail || error.message))
  } finally {
    previewLoading.value = false
  }
}

const executeDataCleanup = async () => {
  try {
    executingCleanup.value = true

    let days = cleanupConditions.value.days
    if (days === 0) {
      days = customDays.value
    }

    const requestData: any = {
      tables: selectedTables.value,
      days: cleanupMode.value === 'time_range' ? days : undefined,
      auto_backup: cleanupConditions.value.auto_backup
    }

    const res = await request.post('/data-cleanup/execute', requestData)

    cleanupFinalResult.value = res.data
    showConfirmDialog.value = false
    confirmText.value = ''
    cleanupStep.value = 3

    ElMessage.success('✅ 数据清理完成！')

    // 刷新历史记录
    fetchCleanupHistory()

  } catch (error: any) {
    ElMessage.error(
      '清理失败: ' + (error.response?.data?.detail || error.message)
    )
    cleanupFinalResult.value = {
      success: false,
      message: error.response?.data?.detail || error.message
    }
    cleanupStep.value = 3
  } finally {
    executingCleanup.value = false
  }
}

const resetCleanup = () => {
  cleanupStep.value = 0
  selectedTables.value = []
  previewResult.value = null
  cleanupFinalResult.value = null
  confirmText.value = ''
  cleanupMode.value = 'time_range'
  cleanupConditions.value = {
    days: 90,
    auto_backup: true
  }
}

// ==================== 工具方法 ====================

const formatNumber = (num: number | null | undefined): string => {
  if (num === null || num === undefined || num < 0) return '-'
  return num.toLocaleString()
}

const getModuleTagType = (moduleName: string): string => {
  const types: Record<string, string> = {
    '客户管理': '',
    '线索商机': 'success',
    '合同报价': 'warning',
    '回访续费': 'danger',
    '产品库存': 'info',
    '任务工单': '',
    '系统管理': 'info',
    '其他': 'info'
  }
  return types[moduleName] || ''
}

// ==================== 生命周期 ====================

onMounted(() => {
  fetchBackups()

  const saved = localStorage.getItem('backup_settings')
  if (saved) {
    settings.value = { ...settings.value, ...JSON.parse(saved) }
  }
})
</script>

<style scoped>
.backup-container {
  padding: 12px;
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.pagination {
  margin-top: 12px;
  display: flex;
  justify-content: flex-end;
}

/* 步骤容器 */
.step-container {
  position: relative;
}

/* 操作栏 */
.action-bar {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 12px;
  flex-wrap: wrap;
  gap: 8px;
}

.button-group {
  display: flex;
  gap: 8px;
}

/* 已选择信息 */
.selection-info {
  background-color: #f0f9eb;
  border: 1px solid #e1f3d8;
  border-radius: 4px;
  padding: 10px 12px;
  margin-bottom: 12px;
}

.selection-count {
  color: #67c23a;
  font-weight: bold;
  font-size: 13px;
  display: block;
  margin-bottom: 6px;
}

.selected-tags {
  display: flex;
  flex-wrap: wrap;
  gap: 6px;
}

.more-hint {
  color: #909399;
  font-size: 12px;
  line-height: 28px;
}

/* 表选择区域 */
.table-selection-area {
  border: 1px solid #e4e7ed;
  border-radius: 4px;
  padding: 10px;
  max-height: 400px;
  overflow-y: auto;
}

.loading-area {
  text-align: center;
  padding: 40px;
}

/* 模块标题 */
.module-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  width: 100%;
  margin-right: 20px;
}

.module-title {
  display: flex;
  align-items: center;
  gap: 10px;
}

.module-count {
  color: #666;
  font-size: 13px;
}

/* 表格列表 */
.table-list {
  padding: 10px 0;
}

.table-item {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 10px 12px;
  margin: 4px 0;
  border-radius: 4px;
  cursor: pointer;
  transition: all 0.2s ease;
  background-color: #fafafa;
  border: 1px solid #ebeef5;
}

.table-item:hover {
  background-color: #ecf5ff;
  border-color: #b3d8ff;
}

.table-item.is-selected {
  background-color: #ecf5ff;
  border-color: #409eff;
}

/* 配置表样式 - 黄色边框 */
.table-item.is-config-table {
  background-color: #fdf6ec;
  border-color: #faecd8;
}

.table-item.is-config-table:hover {
  background-color: #faecd8;
  border-color: #e6a23c;
}

.table-item.is-config-table.is-selected {
  background-color: #fdf6ec;
  border-color: #e6a23c;
}

/* 用户表样式 - 红色边框 + 禁用效果 */
.table-item.is-user-table {
  background-color: #fef0f0;
  border-color: #fde2e2;
  cursor: not-allowed;
  opacity: 0.7;
}

.table-item.is-user-table:hover {
  background-color: #fef0f0;
  border-color: #fde2e2;
}

.table-item.is-disabled {
  cursor: not-allowed;
  opacity: 0.65;
}

.table-info {
  display: flex;
  align-items: center;
  gap: 10px;
}

.table-name {
  font-size: 13px;
  color: #303133;
}

.table-meta {
  display: flex;
  align-items: center;
  gap: 8px;
}

/* 底部操作栏 */
.bottom-action-bar {
  position: sticky;
  bottom: 0;
  background: white;
  padding: 15px 0;
  margin-top: 15px;
  border-top: 1px solid #ebeef5;
  text-align: right;
  z-index: 10;
  display: flex;
  justify-content: flex-end;
  align-items: center;
  gap: 15px;
}

/* 步骤条样式优化 */
:deep(.el-step__title) {
  font-size: 13px;
}

/* 代码样式 */
code {
  background-color: #f5f7fa;
  padding: 2px 6px;
  border-radius: 3px;
  font-family: 'Courier New', monospace;
  font-size: 13px;
  color: #303133;
}
</style>
