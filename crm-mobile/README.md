# CRM 移动端应用 - 开发指南

## 📱 项目概述

这是一个基于 **React Native** 开发的 CRM（客户关系管理）移动端应用，采用现代化的 Material Design 设计语言，支持 Android 和 iOS 双平台。

### 核心特性

- ✅ **现代化UI设计** - Material Design 3 风格
- ✅ **完整功能模块** - 客户、线索、商机、合同、任务等
- ✅ **离线支持** - 离线缓存和自动同步
- ✅ **状态管理** - 全局 Context + Reducer 架构
- ✅ **API封装** - 统一请求层，支持缓存
- ✅ **组件库** - 可复用的 UI 组件
- ✅ **类型安全** - TypeScript 支持（可选）

## 🚀 快速开始

### 环境要求

- Node.js >= 16.0.0
- npm 或 yarn
- Java JDK 11+ (Android)
- Android Studio (Android)
- Xcode 14+ (iOS, 仅 macOS)

### 安装步骤

1. **克隆项目**
   ```bash
   cd crm-mobile
   ```

2. **安装依赖**
   ```bash
   npm install
   # 或者使用构建脚本
   build.bat (选择选项 1)
   ```

3. **配置环境**
   ```bash
   cp .env.example .env
   # 编辑 .env 文件，配置 API 地址等
   ```

4. **运行应用**

   **Android:**
   ```bash
   # 启动 Metro 服务
   npm start
   
   # 新终端窗口运行 Android
   npm run android
   
   # 或者使用构建脚本
   build.bat (选择选项 3)
   ```

   **iOS:**
   ```bash
   cd ios && pod install && cd ..
   npm run ios
   ```

## 📁 项目结构

```
crm-mobile/
├── android/                    # Android 原生代码
│   └── app/
│       ├── build.gradle        # 应用构建配置
│       └── proguard-rules.pro  # 混淆规则
├── src/
│   ├── components/            # 通用组件库
│   │   ├── Button.js          # 按钮组件
│   │   ├── Input.js           # 输入框组件
│   │   ├── Card.js            # 卡片组件
│   │   ├── States.js          # 状态组件（空/加载/错误）
│   │   ├── NetworkStatus.js   # 网络状态栏
│   │   └── index.js           # 导出文件
│   ├── config/
│   │   ├── api.js             # API 基础配置
│   │   └── apiClient.js       # Axios 封装（拦截器）
│   ├── context/
│   │   └── AppContext.js      # 全局状态管理
│   ├── screens/               # 页面组件
│   │   ├── LoginScreen.js     # 登录页
│   │   ├── HomeScreen.js      # 首页仪表盘
│   │   ├── CustomerListScreen.js    # 客户列表
│   │   ├── LeadListScreen.js        # 线索列表
│   │   ├── TaskListScreen.js        # 任务列表
│   │   └── ...                # 其他页面
│   ├── services/              # API 服务层
│   │   ├── ApiService.js      # API 基础服务 + 缓存
│   │   ├── OfflineService.js  # 离线同步服务
│   │   └── index.js           # 业务服务（客户、线索等）
│   └── theme.js               # 主题配置（颜色、字体、间距）
├── App.js                      # 应用入口和路由
├── index.js                    # 注册入口
├── app.json                    # 应用配置
├── metro.config.js             # Metro 打包配置
├── react-native.config.js      # RN 配置
├── package.json                # 依赖管理
├── build.bat                   # Windows 构建脚本
└── .env.example               # 环境变量示例
```

## 🔧 技术栈

| 技术 | 版本 | 用途 |
|------|------|------|
| React Native | 0.72.0 | 跨平台框架 |
| React Navigation | 6.x | 路由导航 |
| Axios | 1.4.0 | HTTP 请求 |
| React Native Paper | 5.10.0 | Material Design 组件 |
| Vector Icons | 10.0.0 | 图标库 |
| AsyncStorage | 1.19.0 | 本地存储 |

## 🎨 设计规范

### 颜色系统

```javascript
Colors = {
  primary: '#409eff',      // 主色调（蓝色）
  secondary: '#67c23a',    // 成功（绿色）
  warning: '#e6a23c',      // 警告（橙色）
  danger: '#f56c6c',       // 危险（红色）
  // ... 更多颜色定义在 theme.js
}
```

### 间距系统

```javascript
Spacing = {
  xs: 4,
  sm: 8,
  md: 12,
  lg: 16,
  xl: 20,
  xxl: 24,
  xxxl: 32,
}
```

### 字体大小

```javascript
FontSize = {
  xs: 10,
  sm: 12,
  md: 14,
  lg: 16,
  xl: 18,
  xxl: 20,
  xxxl: 24,
  title: 28,
}
```

## 📦 核心功能

### 1. 用户认证

- 登录/登出
- Token 自动刷新
- 安全存储（AsyncStorage）

### 2. 数据管理

- 客户 CRUD
- 线索管理
- 商机跟踪
- 合同管理
- 任务分配

### 3. 离线支持

- 自动缓存 API 响应
- 离线操作队列
- 联网自动同步
- 冲突处理机制

### 4. 仪表盘

- 实时统计数据
- 快捷操作入口
- 最新动态展示
- 下拉刷新

## 🔌 API 对接

### 配置 API 地址

编辑 `src/config/api.js`:

```javascript
const API_BASE_URL = __DEV__
  ? 'http://10.0.2.2:8001'  // Android 模拟器
  : 'https://your-api.com'; // 生产环境
```

### 使用服务层

```javascript
import {CustomerService} from '../services';

// 获取客户列表（带缓存）
const customers = await CustomerService.getCustomers({page: 1, size: 20});

// 创建客户
await CustomerService.createCustomer({
  company_name: '测试公司',
  contact_person: '张三',
  phone: '13800138000',
});
```

## 🛠️ 构建与部署

### 开发模式

```bash
npm start              # 启动 Metro
npm run android        # 运行 Android 调试版
npm run ios            # 运行 iOS 调试版
```

### 生产构建

**Android APK:**
```bash
# 使用构建脚本（推荐）
build.bat (选择选项 4)

# 或手动执行
cd android
./gradlew assembleRelease
```

**APK 输出位置：**
```
android/app/build/outputs/apk/release/app-release.apk
```

### 签名配置（Release）

1. **生成签名密钥：**
   ```bash
   keytool -genkeypair -v \
     -keystore release.keystore \
     -alias crm-key \
     -keyalg RSA \
     -keysize 2048 \
     -validity 10000
   ```

2. **配置 gradle.properties：**
   ```properties
   MYAPP_UPLOAD_STORE_FILE=release.keystore
   MYAPP_UPLOAD_STORE_ALIAS=crm-key
   MYAPP_UPLOAD_STORE_PASSWORD=your_password
   MYAPP_UPLOAD_KEY_PASSWORD=your_password
   ```

## 🧪 测试

```bash
# 运行单元测试
npm test

# 运行测试并生成覆盖率报告
npm test -- --coverage

# 代码检查
npx eslint src/
```

## 📊 性能优化

### 已实施的优化

- ✅ Metro 缓存优化（inlineRequires）
- ✅ 图片懒加载
- ✅ 列表虚拟化（FlatList）
- ✅ API 响应缓存
- ✅ ProGuard 混淆（Release）
- ✅ 多架构支持（armeabi-v7a, arm64-v8a）

### 进一步优化建议

- 使用 Hermes 引擎
- 启用 RAM 格式
- 图片压缩和 CDN
- Code Splitting

## 🐛 常见问题

### Q: Metro 启动报错？
```bash
# 清理缓存后重启
npx react-native start --reset-cache
# 或使用构建脚本选项 5
```

### Q: Android 构建失败？
1. 检查 JAVA_HOME 环境变量
2. 确保 ANDROID_HOME 已设置
3. 更新 Gradle 版本
4. 清理构建缓存：`cd android && ./gradlew clean`

### Q: 模拟器无法访问本地服务器？
- Android 模拟器使用 `10.0.2.2` 访问主机
- 真机使用电脑的实际 IP 地址

### Q: 离线功能不工作？
1. 确保已安装 `@react-native-community/netinfo`
2. 检查网络权限配置
3. 查看 AsyncStorage 是否正常工作

## 📝 开发规范

### 代码风格

- 使用 ES6+ 语法
- 组件使用函数式组件 + Hooks
- 文件命名：PascalCase（组件），camelCase（工具）
- 中文注释

### Git 提交规范

```
feat: 新增客户搜索功能
fix: 修复登录页面内存泄漏
docs: 更新 API 文档
style: 调整首页布局
refactor: 重构 API 服务层
test: 添加单元测试
chore: 更新依赖版本
```

## 📞 支持与反馈

如有问题或建议，请提交 Issue 或联系开发团队。

---

**最后更新:** 2026-05-10
**版本:** 1.0.0
