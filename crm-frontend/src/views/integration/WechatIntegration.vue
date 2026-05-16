<template>
  <div class="wechat-container">
    <el-card>
      <template #header>
        <div class="card-header">
          <span>企业微信集成</span>
        </div>
      </template>

      <el-tabs v-model="activeTab">
        <el-tab-pane label="OAuth登录" name="oauth">
          <el-card class="oauth-card">
            <h3>企业微信OAuth登录</h3>
            <p>使用企业微信扫码登录CRM系统</p>
            <el-button type="primary" size="large" @click="handleWechatLogin">
              <el-icon><ChatDotRound /></el-icon> 使用企业微信登录
            </el-button>
            <div class="qr-hint">点击按钮后将跳转到企业微信授权页面</div>
          </el-card>
        </el-tab-pane>

        <el-tab-pane label="消息推送" name="message">
          <el-form :model="messageForm" label-width="120px">
            <el-form-item label="接收人">
              <el-input v-model="messageForm.touser" placeholder="输入企业微信用户ID，多个用|分隔，留空为全员" />
            </el-form-item>
            <el-form-item label="消息类型">
              <el-radio-group v-model="messageForm.msgtype">
                <el-radio label="text">文本消息</el-radio>
                <el-radio label="textcard">卡片消息</el-radio>
              </el-radio-group>
            </el-form-item>
            <el-form-item label="消息标题" v-if="messageForm.msgtype === 'textcard'">
              <el-input v-model="messageForm.title" placeholder="请输入标题" />
            </el-form-item>
            <el-form-item label="消息内容">
              <el-input v-model="messageForm.content" type="textarea" :rows="4" placeholder="请输入消息内容" />
            </el-form-item>
            <el-form-item label="跳转链接" v-if="messageForm.msgtype === 'textcard'">
              <el-input v-model="messageForm.url" placeholder="请输入点击卡片跳转的URL" />
            </el-form-item>
            <el-form-item>
              <el-button type="primary" @click="sendMessage">发送消息</el-button>
            </el-form-item>
          </el-form>

          <el-divider />

          <h4>常用消息模板</h4>
          <el-space wrap>
            <el-button @click="useTemplate('contract')">合同审批通知</el-button>
            <el-button @click="useTemplate('followup')">客户跟进提醒</el-button>
            <el-button @click="useTemplate('delivery')">交付完成通知</el-button>
            <el-button @click="useTemplate('renewal')">续费到期提醒</el-button>
          </el-space>
        </el-tab-pane>

        <el-tab-pane label="成员管理" name="user">
          <el-form :inline="true">
            <el-form-item label="企业微信用户ID">
              <el-input v-model="searchUserId" placeholder="请输入用户ID" />
            </el-form-item>
            <el-form-item>
              <el-button type="primary" @click="fetchWechatUser">查询</el-button>
            </el-form-item>
          </el-form>

          <el-descriptions v-if="wechatUserInfo" :column="2" border>
            <el-descriptions-item label="用户ID">{{ wechatUserInfo.userid }}</el-descriptions-item>
            <el-descriptions-item label="姓名">{{ wechatUserInfo.name }}</el-descriptions-item>
            <el-descriptions-item label="部门">{{ wechatUserInfo.department?.join(', ') }}</el-descriptions-item>
            <el-descriptions-item label="职位">{{ wechatUserInfo.position }}</el-descriptions-item>
            <el-descriptions-item label="手机号">{{ wechatUserInfo.mobile }}</el-descriptions-item>
            <el-descriptions-item label="邮箱">{{ wechatUserInfo.email }}</el-descriptions-item>
          </el-descriptions>
        </el-tab-pane>

        <el-tab-pane label="部门管理" name="department">
          <el-button type="primary" @click="fetchDepartments" style="margin-bottom: 20px">获取部门列表</el-button>
          <el-tree :data="departmentTree" :props="{ children: 'children', label: 'name' }" default-expand-all />
        </el-tab-pane>
      </el-tabs>
    </el-card>
  </div>
</template>

<script>
import { ref } from 'vue'
import { ElMessage } from 'element-plus'
import request from '@/api/request'

export default {
  name: 'WechatIntegration',
  setup() {
    const activeTab = ref('oauth')
    const searchUserId = ref('')
    const wechatUserInfo = ref(null)
    const departmentTree = ref([])

    const messageForm = ref({
      touser: '',
      msgtype: 'text',
      title: '',
      content: '',
      url: ''
    })

    const handleWechatLogin = async () => {
      try {
        const redirectUri = encodeURIComponent(window.location.origin + '/auth/wechat/callback')
        const res = await request.get('/wechat/oauth/authorize', {
          params: { redirect_uri: redirectUri }
        })
        if (res.code === 200) {
          const authorizeUrl = res.data.authorize_url
          const allowedDomains = ['open.weixin.qq.com', 'work.weixin.qq.com', 'open.work.weixin.qq.com']
          try {
            const url = new URL(authorizeUrl)
            if (allowedDomains.includes(url.hostname)) {
              window.location.href = authorizeUrl
            } else {
              ElMessage.error('授权地址不安全，请联系管理员')
            }
          } catch {
            ElMessage.error('授权地址格式错误')
          }
        }
      } catch (error) {
        ElMessage.error('获取授权链接失败')
      }
    }

    const sendMessage = async () => {
      if (!messageForm.value.content) {
        ElMessage.warning('请输入消息内容')
        return
      }

      try {
        await request.post('/wechat/message/send', messageForm.value)
        ElMessage.success('消息发送成功')
        messageForm.value = { touser: '', msgtype: 'text', title: '', content: '', url: '' }
      } catch (error) {
        ElMessage.error('消息发送失败')
      }
    }

    const useTemplate = (type) => {
      const templates = {
        contract: {
          msgtype: 'textcard',
          title: '合同审批通知',
          content: '您有一条新的合同审批待处理，请及时处理。',
          url: window.location.origin + '/approval'
        },
        followup: {
          msgtype: 'text',
          content: '客户跟进提醒：您有客户需要及时跟进，请查看CRM系统。'
        },
        delivery: {
          msgtype: 'textcard',
          title: '交付完成通知',
          content: '合同交付已完成，请查看交付详情。',
          url: window.location.origin + '/delivery'
        },
        renewal: {
          msgtype: 'text',
          content: '续费到期提醒：有客户合同即将到期，请及时跟进续费。'
        }
      }

      if (templates[type]) {
        messageForm.value = { ...messageForm.value, ...templates[type] }
        ElMessage.success('已加载消息模板')
      }
    }

    const fetchWechatUser = async () => {
      if (!searchUserId.value) {
        ElMessage.warning('请输入用户ID')
        return
      }

      try {
        const res = await request.get('/wechat/user/info', {
          params: { wechat_user_id: searchUserId.value }
        })
        if (res.code === 200) {
          wechatUserInfo.value = res.data
        }
      } catch (error) {
        ElMessage.error('获取用户信息失败')
      }
    }

    const fetchDepartments = async () => {
      try {
        const res = await request.get('/wechat/department/list')
        if (res.code === 200) {
          departmentTree.value = res.data
        }
      } catch (error) {
        ElMessage.error('获取部门列表失败')
      }
    }

    return {
      activeTab,
      searchUserId,
      wechatUserInfo,
      departmentTree,
      messageForm,
      handleWechatLogin,
      sendMessage,
      useTemplate,
      fetchWechatUser,
      fetchDepartments
    }
  }
}
</script>

<style scoped>
.wechat-container { padding: 20px; }
.card-header { display: flex; justify-content: space-between; align-items: center; }

.oauth-card {
  text-align: center;
  padding: 40px;
}

.oauth-card h3 {
  margin-bottom: 10px;
  color: #333;
}

.oauth-card p {
  color: #666;
  margin-bottom: 30px;
}

.qr-hint {
  margin-top: 15px;
  color: #999;
  font-size: 12px;
}
</style>
