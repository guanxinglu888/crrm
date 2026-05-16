# Husky 配置说明

## 初始化步骤（首次使用）

在项目根目录执行以下命令：

```bash
# 1. 安装依赖
npm install

# 2. 初始化 Git（如果还没有）
git init

# 3. 初始化 Husky
npx husky init

# 4. 添加 pre-commit 钩子
npx husky add .husky/pre-commit "npx lint-staged"
```

## 配置文件说明

### .husky/pre-commit
Git提交前自动运行的钩子脚本。

### package.json - lint-staged配置
```json
"lint-staged": {
  "*.{js,vue,ts}": [
    "eslint --fix",
    "prettier --write"
  ]
}
```

## 工作流程

1. 开发者修改代码
2. 执行 `git commit`
3. Husky 自动触发 pre-commit 钩子
4. lint-stage 只检查暂存的文件
5. ESLint 自动修复可修复的问题
6. Prettier 格式化代码
7. 如果有错误，提交被阻止
8. 修复错误后重新提交

## 手动运行检查

```bash
# 检查所有文件
npm run lint

# 格式化所有文件
npm run format

# 仅检查不修复
npx eslint src/ --ext .vue,.js,.ts
```
