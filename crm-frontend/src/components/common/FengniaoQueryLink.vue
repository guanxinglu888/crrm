<template>
  <a
    class="fengniao-query-link"
    :href="queryUrl"
    target="_blank"
    :title="title"
    rel="noopener noreferrer"
  >
    <slot>
      <el-icon :size="size">
        <Search />
      </el-icon>
    </slot>
  </a>
</template>

<script setup lang="ts">
import { computed } from 'vue'
import { Search } from '@element-plus/icons-vue'

interface Props {
  keyword: string
  type?: 'company' | 'phone' | 'credit_code'
  title?: string
  baseUrl?: string
  size?: number
}

const props = withDefaults(defineProps<Props>(), {
  type: 'company',
  title: '凤鸟查询',
  baseUrl: 'https://www.riskbird.com/search',
  size: 16
})

const queryUrl = computed(() => {
  if (!props.keyword) return ''
  const keyword = encodeURIComponent(props.keyword)
  const timestamp = Date.now()
  return props.baseUrl + '/' + props.type + '?keyword=' + keyword + '&timestamp=' + timestamp
})
</script>

<style scoped>
.fengniao-query-link {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  margin-left: 8px;
  color: #409eff;
  text-decoration: none;
  cursor: pointer;
  transition: all 0.3s;
  border-radius: 4px;
  padding: 2px 4px;
}

.fengniao-query-link:hover {
  color: #66b1ff;
  background-color: #ecf5ff;
  transform: scale(1.1);
}

.fengniao-query-link:active {
  transform: scale(0.95);
}
</style>
