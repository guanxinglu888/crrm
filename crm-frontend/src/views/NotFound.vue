<template>
  <div class="not-found">
    <div class="not-found-content">
      <h1 class="code">404</h1>
      <h2>页面未找到</h2>
      <p>您访问的页面不存在或已被移除</p>
      <el-button type="primary" @click="$router.push('/')">返回首页</el-button>
    </div>
  </div>
</template>

<script setup lang="ts">
</script>

<style scoped>
.not-found {
  height: 100vh;
  display: flex;
  align-items: center;
  justify-content: center;
  background: #f5f7fa;
}
.not-found-content {
  text-align: center;
}
.code {
  font-size: 120px;
  font-weight: 800;
  color: #409eff;
  margin: 0;
  line-height: 1;
}
h2 {
  font-size: 24px;
  color: #303133;
  margin: 16px 0 8px;
}
p {
  font-size: 14px;
  color: #909399;
  margin: 0 0 24px;
}
</style>
