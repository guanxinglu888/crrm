<template>
  <el-table
    :data="tableData"
    v-loading="loading"
    border
    stripe
    row-key="id"
    @selection-change="handleSelectionChange"
    @sort-change="handleSortChange"
  >
    <!-- 动态列 -->
    <template v-for="column in visibleColumns" :key="column.field_key">
      <!-- 选择列 -->
      <el-table-column
        v-if="column.field_key === '_selection'"
        type="selection"
        :width="column.field_width"
        :selectable="column.selectable"
      />

      <!-- 操作列 -->
      <el-table-column
        v-else-if="column.field_key === '_actions'"
        :label="column.field_name"
        :width="column.field_width"
        :fixed="column.fixed"
      >
        <template #default="{ row }">
          <slot name="actions" :row="row" />
        </template>
      </el-table-column>

      <!-- 展开列 -->
      <el-table-column
        v-else-if="column.field_key === '_expand'"
        type="expand"
      >
        <template #default="{ row }">
          <slot name="expand" :row="row" />
        </template>
      </el-table-column>

      <!-- 动态数据列 -->
      <el-table-column
        v-else
        :prop="column.field_key"
        :label="column.field_name"
        :width="column.field_width"
        :min-width="column.min_width"
        :sortable="column.sortable ? 'custom' : false"
        :show-overflow-tooltip="column.show_tip !== false"
        :fixed="column.fixed"
        :align="column.align || 'left'"
      >
        <template #default="{ row }">
          <!-- 自定义列插槽 -->
          <slot
            v-if="column.slot"
            :name="column.slot"
            :row="row"
            :column="column"
          />
          <!-- 默认显示 -->
          <span v-else>{{ formatCellValue(row[column.field_key], column) }}</span>
        </template>
      </el-table-column>
    </template>
  </el-table>
</template>

<script setup lang="ts">
import { ref, computed, watch, onMounted } from 'vue'
import request from '@/api/request'

interface TableColumn {
  field_key: string
  field_name: string
  field_type?: string
  field_width?: number
  min_width?: number
  sortable?: boolean
  show_tip?: boolean
  fixed?: 'left' | 'right' | boolean
  align?: 'left' | 'center' | 'right'
  slot?: string
  selectable?: (row: any) => boolean
  formatter?: (value: any, row: any, column: any) => string
}

interface Props {
  configApi?: string
  defaultColumns?: TableColumn[]
  selectable?: boolean
}

const props = withDefaults(defineProps<Props>(), {
  configApi: '/api/customer-field-config/list',
  defaultColumns: () => [],
  selectable: false
})

const emit = defineEmits(['selection-change', 'sort-change', 'columns-loaded'])

const loading = ref(false)
const fieldConfigs = ref<TableColumn[]>([])

const visibleColumns = computed(() => {
  // 如果有字段配置，使用配置的字段
  if (fieldConfigs.value.length > 0) {
    return fieldConfigs.value.map(config => ({
      field_key: config.field_key,
      field_name: config.field_name,
      field_type: config.field_type,
      field_width: config.field_width,
      sortable: config.is_sortable,
      show_tip: true,
      align: 'left'
    }))
  }
  
  // 否则使用默认列
  return props.defaultColumns
})

async function fetchFieldConfigs() {
  if (!props.configApi) return
  
  loading.value = true
  try {
    const res = await request.get(props.configApi)
    if (res.code === 200) {
      fieldConfigs.value = res.data.list
      emit('columns-loaded', fieldConfigs.value)
    }
  } catch (error) {
    console.error('获取字段配置失败:', error)
  } finally {
    loading.value = false
  }
}

function formatCellValue(value: any, column: TableColumn): string {
  if (value === null || value === undefined) return '-'
  
  // 根据字段类型格式化
  switch (column.field_type) {
    case 'date':
      return value ? new Date(value).toLocaleString() : '-'
    case 'datetime':
      return value ? new Date(value).toLocaleString() : '-'
    case 'boolean':
      return value ? '是' : '否'
    case 'number':
      return typeof value === 'number' ? value.toLocaleString() : value
    default:
      return String(value)
  }
}

function handleSelectionChange(selection: any[]) {
  emit('selection-change', selection)
}

function handleSortChange({ prop, order }: any) {
  emit('sort-change', { prop, order })
}

onMounted(() => {
  fetchFieldConfigs()
})

watch(() => props.configApi, () => {
  fetchFieldConfigs()
})
</script>

<script lang="ts">
export default {
  name: 'DynamicTable'
}
</script>

<style scoped>
/* 自定义表格样式可以根据需要添加 */
</style>
