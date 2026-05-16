<template>
  <el-dialog
    v-model="dialogVisible"
    :title="title"
    :width="dialogWidth"
    :destroy-on-close="destroyOnClose"
    @close="handleClose"
  >
    <el-form
      ref="formRef"
      :model="formData"
      :rules="formRules"
      :label-width="labelWidth"
      label-position="right"
    >
      <el-row :gutter="20">
        <template v-for="field in visibleFields" :key="field.field">
          <el-col :span="field.span || 12">
            <!-- 输入框 -->
            <el-form-item
              :label="field.label"
              :prop="field.field"
              v-if="field.type === 'input'"
            >
              <el-input
                v-model="formData[field.field]"
                :placeholder="field.placeholder || '请输入' + field.label"
                :disabled="field.disabled"
                clearable
              />
            </el-form-item>

            <!-- 下拉框 -->
            <el-form-item
              :label="field.label"
              :prop="field.field"
              v-else-if="field.type === 'select'"
            >
              <el-select
                v-model="formData[field.field]"
                :placeholder="'请选择' + field.label"
                style="width: 100%"
                :disabled="field.disabled"
                clearable
                :filterable="field.filterable || false"
              >
                <el-option
                  v-for="opt in field.options"
                  :key="typeof opt === 'object' ? opt.value : opt"
                  :label="typeof opt === 'object' ? opt.label : opt"
                  :value="typeof opt === 'object' ? opt.value : opt"
                />
              </el-select>
            </el-form-item>

            <!-- 文本域 -->
            <el-form-item
              :label="field.label"
              :prop="field.field"
              v-else-if="field.type === 'textarea'"
            >
              <el-input
                v-model="formData[field.field]"
                type="textarea"
                :rows="field.rows || 3"
                :placeholder="field.placeholder || '请输入' + field.label"
                :disabled="field.disabled"
                resize="vertical"
              />
            </el-form-item>

            <!-- 日期选择器 -->
            <el-form-item
              :label="field.label"
              :prop="field.field"
              v-else-if="field.type === 'date'"
            >
              <el-date-picker
                v-model="formData[field.field]"
                type="date"
                :placeholder="'请选择' + field.label"
                style="width: 100%"
                value-format="YYYY-MM-DD"
                :disabled="field.disabled"
                clearable
              />
            </el-form-item>

            <!-- 数字输入框 -->
            <el-form-item
              :label="field.label"
              :prop="field.field"
              v-else-if="field.type === 'number'"
            >
              <el-input-number
                v-model="formData[field.field]"
                style="width: 100%"
                :placeholder="field.placeholder || '请输入' + field.label"
                :disabled="field.disabled"
                controls-position="right"
                :min="field.min"
                :max="field.max"
                :precision="field.precision"
              />
            </el-form-item>

            <!-- 单选框组 -->
            <el-form-item
              :label="field.label"
              :prop="field.field"
              v-else-if="field.type === 'radio'"
            >
              <el-radio-group v-model="formData[field.field]" :disabled="field.disabled">
                <el-radio
                  v-for="opt in field.options"
                  :key="typeof opt === 'object' ? opt.value : opt"
                  :value="typeof opt === 'object' ? opt.value : opt"
                >
                  {{ typeof opt === 'object' ? opt.label : opt }}
                </el-radio>
              </el-radio-group>
            </el-form-item>

            <!-- 多选框组 -->
            <el-form-item
              :label="field.label"
              :prop="field.field"
              v-else-if="field.type === 'checkbox'"
            >
              <el-checkbox-group v-model="formData[field.field]" :disabled="field.disabled">
                <el-checkbox
                  v-for="opt in field.options"
                  :key="typeof opt === 'object' ? opt.value : opt"
                  :value="typeof opt === 'object' ? opt.value : opt"
                >
                  {{ typeof opt === 'object' ? opt.label : opt }}
                </el-checkbox>
              </el-checkbox-group>
            </el-form-item>

            <!-- 开关 -->
            <el-form-item
              :label="field.label"
              :prop="field.field"
              v-else-if="field.type === 'switch'"
            >
              <el-switch
                v-model="formData[field.field]"
                :active-text="field.activeText"
                :inactive-text="field.inactiveText"
                :disabled="field.disabled"
              />
            </el-form-item>
          </el-col>
        </template>
      </el-row>
    </el-form>

    <template #footer>
      <slot name="footer" :formData="formData" :validate="validate" :loading="submitLoading">
        <el-button @click="handleCancel">取消</el-button>
        <el-button type="primary" @click="handleSubmit" :loading="submitLoading">
          确定
        </el-button>
      </slot>
    </template>
  </el-dialog>
</template>

<script setup>
import { ref, reactive, computed, watch, nextTick } from 'vue'

const props = defineProps({
  modelValue: {
    type: Boolean,
    default: false
  },
  title: {
    type: String,
    default: '表单'
  },
  fields: {
    type: Array,
    default: () => []
  },
  formData: {
    type: Object,
    default: () => ({})
  },
  dialogWidth: {
    type: String,
    default: '700px'
  },
  labelWidth: {
    type: String,
    default: '100px'
  },
  destroyOnClose: {
    type: Boolean,
    default: true
  },
  // 自定义验证规则（可从外部传入）
  customRules: {
    type: Object,
    default: () => ({})
  }
})

const emit = defineEmits(['update:modelValue', 'submit', 'cancel', 'close'])

const formRef = ref()
const submitLoading = ref(false)
const dialogVisible = computed({
  get: () => props.modelValue,
  set: (val) => emit('update:modelValue', val)
})

// 内部表单数据
const internalFormData = reactive({})

// 过滤可见字段
const visibleFields = computed(() => {
  return props.fields.filter(f => f.visible !== false)
})

// 动态生成验证规则
const formRules = computed(() => {
  const rules = {}
  props.fields.forEach(field => {
    if (field.required) {
      const fieldRules = [
        { required: true, message: field.rules?.[0]?.message || '请输入' + field.label, trigger: ['blur', 'change'] }
      ]
      
      // 添加自定义规则
      if (field.rules) {
        fieldRules.push(...field.rules.filter(r => !r.required))
      }
      
      rules[field.field] = fieldRules
    } else if (field.rules) {
      rules[field.field] = field.rules
    }
    
    // 合并外部自定义规则
    if (props.customRules[field.field]) {
      if (!rules[field.field]) {
        rules[field.field] = []
      }
      rules[field.field].push(...props.customRules[field.field])
    }
  })
  
  return rules
})

// 监听外部传入的表单数据变化
watch(() => props.formData, (newData) => {
  nextTick(() => {
    Object.keys(internalFormData).forEach(key => delete internalFormData[key])
    Object.assign(internalFormData, newData || {})
  })
}, { deep: true, immediate: true })

// 初始化表单数据
const initFormData = (data = {}) => {
  Object.keys(internalFormData).forEach(key => delete internalFormData[key])
  
  props.fields.forEach(field => {
    if (field.type === 'number') {
      internalFormData[field.field] = data[field.field] ?? null
    } else if (field.type === 'switch') {
      internalFormData[field.field] = data[field.field] ?? false
    } else if (field.type === 'checkbox') {
      internalFormData[field.field] = data[field.field] || []
    } else {
      internalFormData[field.field] = data[field.field] ?? ''
    }
  })
}

// 表单验证
const validate = () => {
  return new Promise((resolve, reject) => {
    if (!formRef.value) {
      resolve(true)
      return
    }
    formRef.value.validate((valid) => {
      if (valid) {
        resolve({ ...internalFormData })
      } else {
        reject(new Error('表单验证失败'))
      }
    })
  })
}

// 提交处理
const handleSubmit = async () => {
  try {
    const validData = await validate()
    emit('submit', validData)
  } catch (e) {
    /* 表单验证失败 */
  }
}

// 取消处理
const handleCancel = () => {
  emit('cancel')
  dialogVisible.value = false
}

// 关闭处理
const handleClose = () => {
  emit('close')
}

// 设置加载状态
const setSubmitLoading = (loading) => {
  submitLoading.value = loading
}

// 重置表单
const resetForm = () => {
  if (formRef.value) {
    formRef.value.resetFields()
  }
  initFormData()
}

// 设置表单数据
const setFormData = (data) => {
  initFormData(data)
}

// 暴露方法和属性给父组件
defineExpose({
  validate,
  resetForm,
  setFormData,
  setSubmitLoading,
  getFormData: () => ({ ...internalFormData }),
  getFormRef: () => formRef.value
})
</script>

<style scoped>
:deep(.el-dialog__body) {
  padding-top: 20px;
  max-height: 65vh;
  overflow-y: auto;
}
</style>
