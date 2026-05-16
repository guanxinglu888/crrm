/**
 * ==================== ✅ R4: 表单验证增强系统 ====================
 * 
 * 功能：
 * 1. 验证失败后自动滚动到第一个错误字段
 * 2. 自动聚焦到错误输入框
 * 3. 显示错误总数提示
 * 4. 错误字段高亮动画
 * 
 * 使用方式：
 * import { enhancedValidate } from '@/utils/formValidationEnhance'
 * 
 * // 替换原有的 formRef.value.validate()
 * const isValid = await enhancedValidate(formRef.value)
 */

/**
 * 增强版表单验证
 * @param formRef Element Plus的FormInstance ref
 * @param options 配置选项
 * @returns Promise<boolean> 是否通过验证
 */
export async function enhancedValidate(
  formRef: any,
  options: {
    scrollToError?: boolean       // 是否滚动到错误字段（默认true）
    focusFirstError?: boolean     // 是否聚焦第一个错误（默认true）
    showErrorCount?: boolean      // 是否显示错误数量提示（默认true）
    scrollBehavior?: ScrollBehavior // 滚动行为（默认'smooth'）
  } = {}
): Promise<boolean> {
  const {
    scrollToError = true,
    focusFirstError = true,
    showErrorCount = true,
    scrollBehavior = 'smooth'
  } = options

  try {
    await formRef.validate()
    return true // 验证通过
  } catch (errors) {
    // 获取所有错误字段的DOM元素
    const errorFields = document.querySelectorAll('.el-form-item.is-error')
    
    if (errorFields.length === 0) return false

    // 统计错误数量
    const errorCount = errorFields.length
    
    // 显示错误提示
    if (showErrorCount && errorCount > 0) {
      import('element-plus').then(({ ElMessage }) => {
        ElMessage.warning('⚠️ 请完善标红字段的填写（共 ' + errorCount + ' 处错误）')
      })
    }

    // 滚动到第一个错误字段
    if (scrollToError && errorFields.length > 0) {
      const firstErrorField = errorFields[0] as HTMLElement
      
      // 添加高亮动画
      firstErrorField.classList.add('validation-error-highlight')
      
      // 滚动到可见区域
      firstErrorField.scrollIntoView({
        behavior: scrollBehavior,
        block: 'center',
        inline: 'nearest'
      })

      // 聚焦到输入框
      if (focusFirstError) {
        setTimeout(() => {
          const input = firstErrorField.querySelector(
            'input, textarea, select, .el-input__inner'
          ) as HTMLElement | null
          input?.focus()
          
          // 如果是select或cascader等组件，尝试触发focus
          const wrapper = firstErrorField.querySelector('.el-select, .el-cascader') as HTMLElement | null
          wrapper?.classList.add('is-focus')
        }, 100)
      }
      
      // 移除高亮类（动画结束后）
      setTimeout(() => {
        firstErrorField.classList.remove('validation-error-highlight')
      }, 2000)
    }

    return false // 验证失败
  }
}

/**
 * 批量验证多个表单
 */
export async function validateMultipleForms(
  forms: Array<{ ref: any; name?: string }>
): Promise<{ valid: boolean; errors: string[] }> {
  const results = await Promise.allSettled(
    forms.map(f => enhancedValidate(f.ref, { showErrorCount: false }))
  )
  
  const errors: string[] = []
  let allValid = true
  
  results.forEach((result, index) => {
    if (result.status === 'rejected' || result.value === false) {
      allValid = false
      const formName = forms[index]?.name || ('表单' + (index + 1))
      errors.push(formName)
    }
  })
  
  if (!allValid && errors.length > 0) {
    import('element-plus').then(({ ElMessage }) => {
      ElMessage.error('❌ 以下表单存在错误：' + errors.join('、'))
    })
  }
  
  return { valid: allValid, errors }
}

// 注入全局CSS样式（在main.ts中调用一次）
export function injectValidationStyles() {
  if (document.getElementById('validation-enhance-styles')) return
  
  const style = document.createElement('style')
  style.id = 'validation-enhance-styles'
  style.textContent = `
    /* 表单验证失败时的脉冲高亮效果 */
    .validation-error-highlight {
      animation: validationPulse 0.6s ease-in-out 3;
      border: 2px solid #f56c6c !important;
      border-radius: 8px;
      box-shadow: 0 0 12px rgba(245, 108, 108, 0.3);
    }
    
    @keyframes validationPulse {
      0%, 100% { 
        transform: scale(1); 
        box-shadow: 0 0 0 rgba(245, 108, 108, 0); 
      }
      50% { 
        transform: scale(1.01); 
        box-shadow: 0 0 16px rgba(245, 108, 108, 0.4); 
      }
    }
    
    /* 增强错误提示的视觉反馈 */
    .el-form-item.is-error .el-form-item__error {
      animation: errorShake 0.3s ease-in-out;
      font-weight: 500;
    }
    
    @keyframes errorShake {
      0%, 100% { transform: translateX(0); }
      25% { transform: translateX(-3px); }
      75% { transform: translateX(3px); }
    }
  `
  document.head.appendChild(style)
}
