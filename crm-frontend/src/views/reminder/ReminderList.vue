<template>
  <div class="reminder-list">
    <div class="search-bar">
      <el-select v-model="searchForm.reminder_type" placeholder="提醒类型" clearable style="width: 150px">
        <el-option label="合同到期" value="合同到期" />
        <el-option label="回访" value="回访" />
        <el-option label="交付" value="交付" />
        <el-option label="续费" value="续费" />
        <el-option label="商机跟进" value="商机跟进" />
      </el-select>
      <el-select v-model="searchForm.status" placeholder="状态" clearable style="width: 120px">
        <el-option label="待提醒" :value="0" />
        <el-option label="已提醒" :value="1" />
        <el-option label="已完成" :value="2" />
        <el-option label="已忽略" :value="3" />
      </el-select>
      <el-button type="primary" @click="handleSearch">搜索</el-button>
      <el-button type="success" @click="showCreateDialog"><el-icon><Plus /></el-icon>新建提醒</el-button>
    </div>
    <el-table :data="reminderList" v-loading="loading" border stripe>
      <el-table-column prop="title" label="提醒标题" min-width="200" show-overflow-tooltip />
      <el-table-column prop="reminder_type" label="提醒类型" width="120" />
      <el-table-column prop="reminder_time" label="提醒时间" width="180" />
      <el-table-column prop="status" label="状态" width="100">
        <template #default="{ row }">
          <el-tag :type="getStatusType(row.status)">{{ getStatusText(row.status) }}</el-tag>
        </template>
      </el-table-column>
      <el-table-column prop="content" label="提醒内容" min-width="200" show-overflow-tooltip />
      <el-table-column label="操作" width="200" fixed="right">
        <template #default="{ row }">
          <el-button type="success" link @click="handleComplete(row)" v-if="row.status === 0 || row.status === 1">完成</el-button>
          <el-button type="info" link @click="handleIgnore(row)" v-if="row.status === 0">忽略</el-button>
          <el-button type="danger" link @click="handleDelete(row)">删除</el-button>
        </template>
      </el-table-column>
    </el-table>
    <el-pagination v-model:current-page="pagination.page" v-model:page-size="pagination.size" :total="pagination.total" layout="total, sizes, prev, pager, next" @current-change="loadData" @size-change="loadData" style="margin-top: 20px; justify-content: flex-end" />
    <el-dialog v-model="dialogVisible" :title="isEdit ? '编辑提醒' : '新建提醒'" width="600px" destroy-on-close>
      <el-form :model="form" :rules="formRules" ref="formRef" label-width="100px">
        <el-row :gutter="20">
          <el-col :span="24"><el-form-item label="提醒标题" prop="title"><el-input v-model="form.title" /></el-form-item></el-col>
          <el-col :span="12"><el-form-item label="提醒类型"><el-select v-model="form.reminder_type" style="width: 100%"><el-option label="合同到期" value="合同到期" /><el-option label="回访" value="回访" /><el-option label="交付" value="交付" /><el-option label="续费" value="续费" /><el-option label="商机跟进" value="商机跟进" /></el-select></el-form-item></el-col>
          <el-col :span="12"><el-form-item label="提醒时间"><el-date-picker v-model="form.reminder_time" type="datetime" value-format="YYYY-MM-DD HH:mm:ss" style="width: 100%" /></el-form-item></el-col>
          <el-col :span="24"><el-form-item label="提醒内容"><el-input v-model="form.content" type="textarea" :rows="3" /></el-form-item></el-col>
        </el-row>
      </el-form>
      <template #footer><el-button @click="dialogVisible = false">取消</el-button><el-button type="primary" @click="handleSubmit" :loading="submitLoading">确定</el-button></template>
    </el-dialog>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { Plus } from '@element-plus/icons-vue'
import request from '@/api/request'
import { cleanFormData, cleanSearchParams, fieldTypes } from '@/utils/formCleaner'
import { REMINDER_STATUS_MAP } from '@/constants'

const loading = ref(false), submitLoading = ref(false), dialogVisible = ref(false), isEdit = ref(false), formRef = ref(), reminderList = ref([])
const searchForm = reactive({ reminder_type: '', status: '' }), pagination = reactive({ page: 1, size: 20, total: 0 })
const form = reactive({ id: null, title: '', content: '', reminder_time: '', reminder_type: '' })
const formRules = {
  title: [{ required: true, message: '请输入提醒标题', trigger: 'blur' }],
  reminder_time: [{ required: true, message: '请选择提醒时间', trigger: 'change' }]
}
const getStatusType = (status) => REMINDER_STATUS_MAP[status]?.type || ''
const getStatusText = (status) => REMINDER_STATUS_MAP[status]?.label || '未知'
const loadData = async () => { loading.value = true; try { const params = cleanSearchParams({ ...searchForm, page: pagination.page, size: pagination.size }); const res = await request.get('/reminder/list', { params }); reminderList.value = res.data.items; pagination.total = res.data.total } catch (e) { ElMessage.error('加载失败') } finally { loading.value = false } }
const handleSearch = () => { pagination.page = 1; loadData() }
const showCreateDialog = () => { isEdit.value = false; Object.assign(form, { id: null, title: '', content: '', reminder_time: '', reminder_type: '' }); dialogVisible.value = true }
const handleEdit = (row) => { isEdit.value = true; Object.assign(form, row); dialogVisible.value = true }
const handleSubmit = async () => { if (!formRef.value) return; await formRef.value.validate(async (valid) => { if (!valid) return; submitLoading.value = true; try { const cleaned = cleanFormData(form, fieldTypes.reminder.int, fieldTypes.reminder.float); if (isEdit.value) { await request.put('/reminder/' + form.id, cleaned); ElMessage.success('更新成功') } else { await request.post('/reminder/', cleaned); ElMessage.success('创建成功') } dialogVisible.value = false; loadData() } catch (e) { ElMessage.error('操作失败') } finally { submitLoading.value = false } }) }
const handleComplete = async (row) => { try { await request.put('/reminder/' + row.id, { status: 2 }); ElMessage.success('已完成'); loadData() } catch (e) { ElMessage.error('操作失败') } }
const handleIgnore = async (row) => { try { await request.put('/reminder/' + row.id, { status: 3 }); ElMessage.success('已忽略'); loadData() } catch (e) { ElMessage.error('操作失败') } }
const handleDelete = async (row) => { try { await ElMessageBox.confirm('确定删除该提醒吗?', '提示', { type: 'warning' }); await request.delete('/reminder/' + row.id); ElMessage.success('删除成功'); loadData() } catch (e) { if (e !== 'cancel') ElMessage.error('删除失败') } }
onMounted(() => { loadData() })
</script>

<style scoped>.search-bar { margin-bottom: 12px; display: flex; gap: 8px; }</style>
