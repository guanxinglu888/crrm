<template>
  <div class="quotation-share-dialog" v-if="visible">
    <el-dialog title="生成分享链接" v-model="visible" width="500px">
      <el-form :model="form" label-width="100px">
        <el-form-item label="有效期">
          <el-select v-model="form.days" placeholder="选择有效期">
            <el-option label="1天" :value="1" />
            <el-option label="3天" :value="3" />
            <el-option label="7天" :value="7" />
            <el-option label="15天" :value="15" />
            <el-option label="30天" :value="30" />
          </el-select>
        </el-form-item>
        <el-form-item label="访问密码">
          <el-switch v-model="form.enable_password" />
          <span v-if="form.enable_password && resultData" class="password-display">{{ resultData.access_password }}</span>
        </el-form-item>
        <el-form-item label="允许下载">
          <el-switch v-model="form.allow_download" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="visible = false">取消</el-button>
        <el-button type="primary" @click="generateShareLink" :loading="generating">
          生成分享链接
        </el-button>
      </template>
    </el-dialog>
    <el-dialog title="分享链接已生成" v-model="showResult" width="550px">
      <div class="share-result">
        <el-alert title="分享链接" type="success" :closable="false" style="margin-bottom: 15px">
          <div class="share-url">{{ resultData.share_url }}</div>
          <el-button size="small" type="primary" @click="copyLink">复制链接</el-button>
        </el-alert>
        <el-alert v-if="resultData.access_password" title="访问密码" type="warning" :closable="false">
          <div class="password-display-large">{{ resultData.access_password }}</div>
          <el-button size="small" @click="copyPassword">复制密码</el-button>
        </el-alert>
        <div class="expire-info">有效期至: {{ resultData.expire_at }}</div>
        <div class="qrcode-container">
          <div id="qrcode"></div>
          <el-button size="small" @click="downloadQRCode">下载二维码</el-button>
        </div>
      </div>
      <template #footer>
        <el-button @click="showResult = false">关闭</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup lang="ts">
import { ref, watch, nextTick } from 'vue'
import { ElMessage } from 'element-plus'
import request from '@/api/request'
import QRCode from 'qrcodejs2'

interface Props {
  visible: boolean
  quotationId: number
}

const props = defineProps<Props>()
const emit = defineEmits(['update:visible'])

const generating = ref(false)
const showResult = ref(false)
const resultData = ref<any>(null)
const form = ref({
  days: 7,
  enable_password: true,
  allow_download: false
})

watch(() => props.visible, (val) => {
  if (val) {
    form.value = { days: 7, enable_password: true, allow_download: false }
    resultData.value = null
    showResult.value = false
  }
})

async function generateShareLink() {
  generating.value = true
  try {
    const res = await request.post('/quotation/' + props.quotationId + '/share', {
      days: form.value.days,
      enable_password: form.value.enable_password,
      allow_download: form.value.allow_download
    })
    if (res.data.code === 200) {
      resultData.value = res.data.data
      showResult.value = true
      nextTick(() => {
        new QRCode(document.getElementById('qrcode'), {
          text: resultData.value.share_url,
          width: 200,
          height: 200
        })
      })
      ElMessage.success('分享链接生成成功')
    }
  } catch (err) {
    ElMessage.error('生成失败')
  } finally {
    generating.value = false
  }
}

function copyLink() {
  navigator.clipboard.writeText(resultData.value.share_url)
  ElMessage.success('链接已复制')
}

function copyPassword() {
  navigator.clipboard.writeText(resultData.value.access_password)
  ElMessage.success('密码已复制')
}

function downloadQRCode() {
  const canvas = document.querySelector('#qrcode canvas') as HTMLCanvasElement
  if (canvas) {
    const link = document.createElement('a')
    link.download = '报价单' + props.quotationId + '_分享二维码.png'
    link.href = canvas.toDataURL()
    link.click()
    ElMessage.success('二维码已下载')
  }
}
</script>

<style scoped>
.share-url {
  word-break: break-all;
  margin-bottom: 10px;
  padding: 10px;
  background: #f5f7fa;
  border-radius: 4px;
  font-size: 13px;
}
.password-display {
  margin-left: 10px;
  font-weight: bold;
  color: #e6a23c;
}
.password-display-large {
  font-size: 24px;
  font-weight: bold;
  color: #e6a23c;
  letter-spacing: 8px;
  text-align: center;
  padding: 15px 0;
}
.expire-info {
  margin: 15px 0;
  color: #606266;
}
.qrcode-container {
  text-align: center;
  margin: 15px 0;
}
#qrcode {
  display: inline-block;
  margin-bottom: 10px;
}
</style>
