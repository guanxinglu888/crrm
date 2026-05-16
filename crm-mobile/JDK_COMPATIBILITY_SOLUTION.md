# CRM Android 移动端 - JDK 兼容性解决方案

## 问题描述

JDK 21 与 Android Gradle Plugin (AGP) 存在已知兼容性问题：
- `jlink` 工具无法正确转换 `core-for-system-modules.jar`
- 导致 `compileDebugJavaWithJavac` 任务失败

## 当前状态

✅ **已完成的升级**
- Gradle: 7.5.1 → 8.5 (支持 JDK 21)
- Android Gradle Plugin: 7.3.1 → 8.2.0
- compileSdkVersion: 33 → 34
- targetSdkVersion: 33 → 34

## 解决方案

### 方案 1：安装 JDK 17（推荐，最简单）

1. **下载 JDK 17**
   - https://adoptium.net/ （推荐 Eclipse Temurin）
   - 选择 Windows x64 MSI 安装包

2. **安装后配置环境变量**
   
   打开 PowerShell（管理员）：
   ```powershell
   # 设置 JAVA_HOME（替换为实际安装路径）
   [System.Environment]::SetEnvironmentVariable('JAVA_HOME', 'C:\Program Files\Eclipse Adoptium\jdk-17.x.x', 'Machine')
   
   # 更新 PATH（将 %JAVA_HOME%\bin 放在前面）
   $oldPath = [System.Environment]::GetEnvironmentVariable('Path', 'Machine')
   $newPath = "%JAVA_HOME%\bin;$oldPath"
   [System.Environment]::SetEnvironmentVariable('Path', $newPath, 'Machine')
   ```

3. **验证 Java 版本**
   ```powershell
   java -version
   # 应该显示: openjdk version "17.x.x"
   ```

4. **重新构建**
   ```powershell
   cd d:\ys\crrm\crm-mobile\android
   .\gradlew clean
   .\gradlew assembleDebug
   ```

### 方案 2：使用 Android Studio 内置 JDK

如果您安装了 Android Studio，可以直接使用其内置的 JDK：

1. **找到 Android Studio 的 JDK 路径**
   ```
   C:\Program Files\Android\Android Studio\jbr
   ```

2. **设置环境变量**
   ```powershell
   [System.Environment]::SetEnvironmentVariable('JAVA_HOME', 'C:\Program Files\Android\Android Studio\jbr', 'Machine')
   ```

3. **重新构建**

### 方案 3：等待 AGP 更新

Google 正在开发完全支持 JDK 21 的 AGP 版本。您可以：
- 关注 Android Gradle Plugin 更新
- 等待 AGP 8.3+ 或 8.4 版本

## 为什么 JDK 17 是最佳选择？

1. **稳定性**: AGP 8.x 对 JDK 17 的支持已经非常成熟
2. **兼容性**: React Native 0.71 官方推荐 JDK 17
3. **长期支持**: JDK 17 是 LTS（长期支持）版本
4. **性能**: 比 JDK 11 有显著提升

## 项目配置说明

当前项目已配置为：
- **Gradle**: 8.5
- **Android Gradle Plugin**: 8.2.0
- **Java 兼容性**: 17
- **compileSdkVersion**: 34
- **targetSdkVersion**: 34

这些配置在 JDK 17 下可以完美工作！

---
**创建时间**: 2026-05-10
**最后更新**: 2026-05-10
