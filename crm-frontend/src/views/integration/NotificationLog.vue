﻿<template>
  <div class="integration-container">
    <el-card>
      <template #header>
        <div class="card-header">
          <span>系统集成</span>
          <el-button type="primary" @click="showSendDialog = true">
            发送通知
          </el-button>
        </div>
      </template>

      <el-tabs v-model="activeTab">
        <el-tab-pane label="通知日志" name="logs">
          <el-form :inline="true" class="search-form">
            <el-form-item label="通知类型">
              <el-select v-model="filterType" placeholder="全部" @change="fetchLogs">
                <el-option label="全部" value="" />
                <el-option label="短信" value="sms" />
                <el-option label="邮件" value="email" />
                <el-option label="微信" value="wechat" />
              </el-select>
            </el-form-item>
          </el-form>

          <el-table :data="notificationLogs" v-loading="loading" style="width: 100%">
            <el-table-column prop="type" label="类型" width="100">
              <template #default="scope">
                <el-tag :type="typeTagMap[scope.row.type]">
                  {{ typeMap[scope.row.type] }}
                </el-tag>
              </template>
            </el-table-column>
            <el-table-column prop="target" label="接收目标" width="200" />
            <el-table-column prop="content" label="内容" show-overflow-tooltip />
            <el-table-column prop="status" label="状态" width="100">
              <template #default="scope">
                <el-tag :type="scope.row.status === 1 ? 'success' : 'danger'">
                  {{ scope.row.status === 1 ? '成功' : '失败' }}
                </el-tag>
              </template>
            </el-table-column>
            <el-table-column prop="create_time" label="发送时间" width="180" />
          </el-table>

          <el-pagination
            class="pagination"
            @current-change="handlePageChange"
            :current-page="currentPage"
            :page-size="pageSize"
            layout="total, prev, pager, next"
            :total="total"
          />
        </el-tab-pane>

        <el-tab-pane label="发送短信" name="sms">
          <el-form :model="smsForm" label-width="100px">
            <el-form-item label="手机号">
              <el-input v-model="smsForm.phone" placeholder="请输入手机号" />
            </el-form-item>
            <el-form-item label="消息内容">
              <el-input v-model="smsForm.message" type="textarea" :rows="4" placeholder="请输入短信内容" />
            </el-form-item>
            <el-form-item>
              <el-button type="primary" @click="sendSms">发送短信</el-button>
            </el-form-item>
          </el-form>
        </el-tab-pane>

        <el-tab-pane label="发送邮件" name="email">
          <el-form :model="emailForm" label-width="100px">
            <el-form-item label="收件人">
              <el-input v-model="emailForm.to" placeholder="请输入收件人邮箱" />
            </el-form-item>
            <el-form-item label="主题">
              <el-input v-model="emailForm.subject" placeholder="请输入邮件主题" />
            </el-form-item>
            <el-form-item label="内容">
              <el-input v-model="emailForm.content" type="textarea" :rows="6" placeholder="请输入邮件内容" />
            </el-form-item>
            <el-form-item>
              <el-button type="primary" @click="sendEmail">发送邮件</el-button>
            </el-form-item>
          </el-form>
        </el-tab-pane>

        <el-tab-pane label="发送微信" name="wechat">
          <el-form :model="wechatForm" label-width="100px">
            <el-form-item label="用户ID">
              <el-input v-model="wechatForm.user_id" placeholder="请输入企业微信用户ID" />
            </el-form-item>
            <el-form-item label="消息内容">
              <el-input v-model="wechatForm.content" type="textarea" :rows="4" placeholder="请输入消息内容" />
            </el-form-item>
            <el-form-item>
              <el-button type="primary" @click="sendWechat">发送微信消息</el-button>
            </el-form-item>
          </el-form>
        </el-tab-pane>
      </el-tabs>
    </el-card>

    <el-dialog v-model="showSendDialog" title="快速发送通知">
      <el-form :model="quickForm" label-width="100px">
        <el-form-item label="通知方式">
          <el-select v-model="quickForm.type">
            <el-option label="短信" value="sms" />
            <el-option label="邮件" value="email" />
            <el-option label="微信" value="wechat" />
          </el-select>
        </el-form-item>
        <el-form-item label="接收目标" v-if="quickForm.type !== 'email'">
          <el-input v-model="quickForm.target" placeholder="手机号或用户ID" />
        </el-form-item>
        <el-form-item label="收件人邮箱" v-if="quickForm.type === 'email'">
          <el-input v-model="quickForm.target" placeholder="邮箱地址" />
        </el-form-item>
        <el-form-item label="内容">
          <el-input v-model="quickForm.content" type="textarea" :rows="4" />
        </el-form-item>
        <el-form-item label="主题" v-if="quickForm.type === 'email'">
          <el-input v-model="quickForm.subject" placeholder="邮件主题" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="showSendDialog = false">取消</el-button>
        <el-button type="primary" @click="sendQuickNotification">发送</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script>
import { ref, onMounted } from 'vue'
import { ElMessage } from 'element-plus'
import request from '@/api/request'

export default {
  name: 'NotificationLog',
  setup() {
    const activeTab = ref('logs')
    const notificationLogs = ref([])
    const loading = ref(false)
    const currentPage = ref(1)
    const pageSize = ref(20)
    const total = ref(0)
    const filterType = ref('')
    const showSendDialog = ref(false)

    const smsForm = ref({
      phone: '',
      message: ''
    })

    const emailForm = ref({
      to: '',
      subject: '',
      content: ''
    })

    const wechatForm = ref({
      user_id: '',
      content: ''
    })

    const quickForm = ref({
      type: 'sms',
      target: '',
      content: '',
      subject: ''
    })

    const typeMap = {
      sms: '短信',
      email: '邮件',
      wechat: '微信'
    }

    const typeTagMap = {
      sms: '',
      email: 'success',
      wechat: 'warning'
    }

    const fetchLogs = async () => {
      try {
        const params = {
          page: currentPage.value,
          size: pageSize.value
        }
        if (filterType.value) {
          params.type = filterType.value
        }

        const res = await request.get('/integration/notification-logs', { params })
        notificationLogs.value = res.data.items
        total.value = res.data.total
      } catch (error) {
        ElMessage.error('获取通知日志失败')
      }
    }

    const sendSms = async () => {
      if (!smsForm.value.phone || !smsForm.value.message) {
        ElMessage.warning('请填写完整信息')
        return
      }

      try {
        await request.post('/integration/sms/send', smsForm.value)
        ElMessage.success('短信发送成功')
        smsForm.value = { phone: '', message: '' }
        fetchLogs()
      } catch (error) {
        ElMessage.error('短信发送失败')
      }
    }

    const sendEmail = async () => {
      if (!emailForm.value.to || !emailForm.value.subject) {
        ElMessage.warning('请填写完整信息')
        return
      }

      try {
        await request.post('/integration/email/send', emailForm.value)
        ElMessage.success('邮件发送成功')
        emailForm.value = { to: '', subject: '', content: '' }
        fetchLogs()
      } catch (error) {
        ElMessage.error('邮件发送失败')
      }
    }

    const sendWechat = async () => {
      if (!wechatForm.value.user_id || !wechatForm.value.content) {
        ElMessage.warning('请填写完整信息')
        return
      }

      try {
        await request.post('/integration/wechat/send', wechatForm.value)
        ElMessage.success('微信消息发送成功')
        wechatForm.value = { user_id: '', content: '' }
        fetchLogs()
      } catch (error) {
        ElMessage.error('微信消息发送失败')
      }
    }

    const sendQuickNotification = async () => {
      if (!quickForm.value.target || !quickForm.value.content) {
        ElMessage.warning('请填写完整信息')
        return
      }

      try {
        let endpoint = ''
        let payload = {}

        switch (quickForm.value.type) {
          case 'sms':
            endpoint = '/integration/sms/send'
            payload = { phone: quickForm.value.target, message: quickForm.value.content }
            break
          case 'email':
            endpoint = '/integration/email/send'
            payload = { to: quickForm.value.target, subject: quickForm.value.subject || '通知', content: quickForm.value.content }
            break
          case 'wechat':
            endpoint = '/integration/wechat/send'
            payload = { user_id: quickForm.value.target, content: quickForm.value.content }
            break
        }

        await request.post(endpoint, payload)
        ElMessage.success('通知发送成功')
        showSendDialog.value = false
        quickForm.value = { type: 'sms', target: '', content: '', subject: '' }
        fetchLogs()
      } catch (error) {
        ElMessage.error('通知发送失败')
      }
    }

    const handlePageChange = (page) => {
      currentPage.value = page
      fetchLogs()
    }

    onMounted(() => {
      fetchLogs()
    })

    return {
      activeTab,
      notificationLogs,
      currentPage,
      pageSize,
      total,
      filterType,
      showSendDialog,
      smsForm,
      emailForm,
      wechatForm,
      quickForm,
      typeMap,
      typeTagMap,
      sendSms,
      sendEmail,
      sendWechat,
      sendQuickNotification,
      handlePageChange,
      fetchLogs
    }
  }
}
</script>

<style scoped>
.integration-container {
  padding: 20px;
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.search-form {
  margin-bottom: 20px;
}

.pagination {
  margin-top: 20px;
  display: flex;
  justify-content: flex-end;
}
</style>
