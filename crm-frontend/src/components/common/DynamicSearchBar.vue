<template>
  <div class="dynamic-search-bar" v-if="fields && fields.length > 0">
    <div class="search-fields">
      <template v-for="field in visibleFields" :key="field.field">
        <!-- 输入框 -->
        <el-input
          v-if="field.type === 'input'"
          v-model="searchForm[field.field]"
          :placeholder="field.placeholder || '请输入' + field.label"
          :style="{ width: (field.width || 150) + 'px' }"
          clearable
          @keyup.enter="handleSearch"
        >
          <template #prefix><el-icon><Search /></el-icon></template>
        </el-input>

        <!-- 下拉框 -->
        <el-select
          v-else-if="field.type === 'select'"
          v-model="searchForm[field.field]"
          :placeholder="'请选择' + field.label"
          :style="{ width: (field.width || 150) + 'px' }"
          clearable
        >
          <el-option
            v-for="opt in field.options"
            :key="typeof opt === 'object' ? opt.value : opt"
            :label="typeof opt === 'object' ? opt.label : opt"
            :value="typeof opt === 'object' ? opt.value : opt"
          />
        </el-select>

        <!-- 日期选择器 -->
        <el-date-picker
          v-else-if="field.type === 'date'"
          v-model="searchForm[field.field]"
          type="date"
          :placeholder="'请选择' + field.label"
          :style="{ width: (field.width || 180) + 'px' }"
          value-format="YYYY-MM-DD"
          clearable
        />

        <!-- 日期范围选择器 -->
        <el-date-picker
          v-else-if="field.type === 'daterange'"
          v-model="searchForm[field.field]"
          type="daterange"
          range-separator="至"
          start-placeholder="开始日期"
          end-placeholder="结束日期"
          :style="{ width: (field.width || 280) + 'px' }"
          value-format="YYYY-MM-DD"
          clearable
        />

        <!-- 数字输入框 -->
        <el-input-number
          v-else-if="field.type === 'number'"
          v-model="searchForm[field.field]"
          :placeholder="field.placeholder || '请输入' + field.label"
          :style="{ width: (field.width || 150) + 'px' }"
          controls-position="right"
        />
      </template>

      <el-button type="primary" @click="handleSearch">
        <el-icon><Search /></el-icon> 搜索
      </el-button>
      <el-button @click="handleReset">
        <el-icon><RefreshLeft /></el-icon> 重置
      </el-button>
    </div>
  </div>
</template>

<script setup>
import { ref, reactive, computed, watch, onMounted } from 'vue'
import { Search, RefreshLeft } from '@element-plus/icons-vue'

const props = defineProps({
  fields: {
    type: Array,
    default: () => []
  },
  modelValue: {
    type: Object,
    default: () => ({})
  }
})

const emit = defineEmits(['update:modelValue', 'search', 'reset'])

const searchForm = reactive({})

// 过滤出可见字段
const visibleFields = computed(() => {
  return props.fields.filter(f => f.visible !== false)
})

// 初始化搜索表单
const initSearchForm = () => {
  // 清空现有属性
  Object.keys(searchForm).forEach(key => delete searchForm[key])
  
  // 根据字段配置初始化
  props.fields.forEach(field => {
    if (field.type === 'daterange') {
      searchForm[field.field] = null
    } else if (field.type === 'number') {
      searchForm[field.field] = null
    } else {
      searchForm[field.field] = ''
    }
  })
}

// 监听字段变化，重新初始化
watch(() => props.fields, () => {
  initSearchForm()
}, { deep: true, immediate: true })

// 同步到父组件
watch(searchForm, (val) => {
  emit('update:modelValue', { ...val })
}, { deep: true })

const handleSearch = () => {
  emit('search', { ...searchForm })
}

const handleReset = () => {
  initSearchForm()
  emit('reset')
  emit('search', { ...searchForm })
}

// 暴露方法给父组件
defineExpose({
  getSearchForm: () => ({ ...searchForm }),
  resetForm: handleReset,
  setSearchForm: (data) => {
    Object.assign(searchForm, data)
  }
})
</script>

<style scoped>
.dynamic-search-bar {
  margin-bottom: 16px;
  padding: 16px;
  background: #fafafa;
  border-radius: 4px;
  border: 1px solid #ebeef5;
}

.search-fields {
  display: flex;
  gap: 12px;
  flex-wrap: wrap;
  align-items: center;
}
</style>
