module.exports = {
  root: true,
  env: {
    browser: true,
    es2021: true,
    node: true
  },
  extends: [
    'plugin:vue/vue3-recommended',
    'prettier'
  ],
  plugins: ['vue', 'import'],
  rules: {
    // 🔴 禁止模板字符串（核心规则）
    'no-template-curly-in-string': 'error',

    // 🔴 Console限制
    'no-console': ['warn', { allow: ['warn', 'error'] }],
    'no-debugger': 'error',

    // 🔴 代码质量
    'no-unused-vars': 'warn',
    'no-duplicate-imports': 'error',
    'prefer-const': 'error',
    'no-var': 'error',

    // 🔴 Vue最佳实践
    'vue/no-duplicate-attributes': 'error',
    'vue/no-unused-components': 'warn',
    'vue/require-default-prop': 'error',
    'vue/require-prop-types': 'error',
    'vue/multi-word-component-names': 'off',
    'vue/no-v-html': 'warn',

    // 🔴 Import排序
    'import/order': ['error', {
      groups: ['builtin', 'external', 'internal', 'parent', 'sibling', 'index'],
      'newlines-between': 'always'
    }],

    // 🟡 其他规则
    eqeqeq: ['error', 'always'],
    curly: ['error', 'multi-line'],
    'no-else-return': 'error',
    'no-nested-ternary': 'warn'
  },
  parserOptions: {
    ecmaVersion: 'latest',
    sourceType: 'module'
  },
  globals: {
    ElMessage: 'readonly',
    ElMessageBox: 'readonly',
    ElNotification: 'readonly',
    ElLoading: 'readonly'
  }
}
