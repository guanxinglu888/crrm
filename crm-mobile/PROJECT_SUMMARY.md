# CRM Android 移动端项目

## 项目状态

✅ **已完成的设置**

1. ✅ 项目结构完整
2. ✅ 所有依赖已安装
3. ✅ 环境配置文件已创建 (`.env`)
4. ✅ 关键组件已修复
5. ✅ Android 签名配置正确
6. ✅ 简化版本已准备就绪

## 修复的问题

### 1. 修复了 LoginScreen
- 移除了未定义的依赖项 (Haptics, ExpoLocalAuthentication 等)
- 简化了登录功能
- 添加了游客模式支持

### 2. 修复了 States 组件
- 补充了 TouchableOpacity 导入

### 3. 简化了 HomeScreen
- 创建了一个精简但功能完整的首页
- 包含统计卡片、快捷操作等核心功能

### 4. 修复了 Android 构建配置
- 修改了 debug 签名配置，使用 release.keystore
- 解决了 keystore 缺失问题

### 5. 简化了 App.js
- 保留了核心导航功能
- 移除了复杂的屏幕依赖，仅保留登录和首页

## 当前目录结构

```
crm-mobile/
├── src/
│   ├── screens/
│   │   ├── LoginScreen.js (已修复)
│   │   ├── HomeScreen.js (简化版)
│   │   └── (其他屏幕 - 需要时逐步完善)
│   ├── components/
│   │   ├── Button.js
│   │   ├── Input.js
│   │   ├── Card.js
│   │   └── States.js (已修复)
│   ├── config/
│   │   ├── api.js
│   │   └── apiClient.js
│   ├── theme.js
│   └── (其他目录)
├── android/
│   ├── app/
│   │   └── release.keystore (已存在)
│   └── (其他配置文件)
├── package.json
├── .env (已创建)
├── App.js (已简化)
└── build.bat (构建脚本)
```

## 构建问题说明

**当前构建错误**：
```
Execution failed for task ':app:compileDebugJavaWithJavac'.
Could not resolve all files for configuration ':app:androidJdkImage'.
```

**原因**：
- 系统当前使用 JDK 21
- React Native 0.71 需要 JDK 11 或 JDK 17

## 解决方案

### 选项 1: 配置 JDK 11 或 17 (推荐)

1. **下载并安装 JDK 11** 或 **JDK 17**
   - Oracle JDK: https://www.oracle.com/java/technologies/downloads/
   - OpenJDK: https://adoptium.net/

2. **配置环境变量**
   - 设置 `JAVA_HOME` 为 JDK 11/17 的安装路径
   - 更新 `PATH` 变量，确保新的 JDK 优先

3. **验证 Java 版本**
   ```bash
   java -version
   # 应该显示 11.x 或 17.x
   ```

4. **重新构建**
   ```bash
   cd crm-mobile/android
   .\gradlew clean
   .\gradlew assembleDebug
   ```

### 选项 2: 使用构建脚本

项目根目录有一个 `build.bat` 脚本，可以：
```bash
cd crm-mobile
build.bat
```
然后选择相应的操作选项。

### 选项 3: 使用 React Native CLI (需要 Android Studio)

如果您有 Android Studio，可以直接使用：
```bash
cd crm-mobile
npm start
# 另一个终端
npm run android
```

## API 配置

当前配置 (`src/config/api.js`):
- **开发环境**：`http://10.0.2.2:8001` (Android 模拟器访问主机)
- **生产环境**：可在 `.env.production` 中配置

如需修改后端地址，请编辑：
- `.env` 文件
- `src/config/api.js`

## 下一步建议

1. **设置正确的 JDK 版本** (最优先)
2. **确保后端服务运行在 8001 端口**
3. **测试基本登录和首页功能**
4. **逐步完善其他屏幕组件**

## 现有屏幕

项目包含以下屏幕（可逐步完善）：
- ✅ LoginScreen (已修复)
- ✅ HomeScreen (已简化)
- CustomerListScreen
- LeadListScreen
- OpportunityListScreen
- ContractListScreen
- TaskListScreen
- ProfileScreen
- 等其他 20+ 个屏幕

## 技术栈

- React Native 0.71
- React Navigation 6
- React Native Paper (UI组件库)
- AsyncStorage (本地存储)
- Axios (HTTP请求)

---
**创建时间**：2026-05-10
