# Firebase Cloud Messaging (FCM) 配置指南

## 📋 前置条件

1. **Google 账号** - 用于访问 Firebase Console
2. **CRM 移动端项目代码** - 已完成基础开发
3. **Android 真机或模拟器** - 用于测试

---

## 🔧 第一步：创建 Firebase 项目

### 1.1 访问 Firebase Console

打开浏览器访问：[https://console.firebase.google.com/](https://console.firebase.google.com/)

### 1.2 创建新项目

1. 点击 **"添加项目"** 或 **"创建项目"**
2. 输入项目名称：`CRM Mobile App`
3. 选择或创建 Google Analytics 账号（可选）
4. 点击 **"创建项目"**

### 1.3 添加 Android 应用

在项目仪表板中：

1. 点击 Android 图标（🤖）添加 Android 应用
2. 输入以下信息：
   ```
   Android 包名: com.crmmobile
   应用昵称: CRM Mobile（可选）
   调试签名证书: SHA-1（生产环境必需，开发阶段可跳过）
   ```
3. 点击 **"注册应用"**
4. 下载 `google-services.json` 文件
5. 点击 **"下一步"** 继续配置

---

## 📥 第二步：配置 Android 项目

### 2.1 放置 google-services.json

将下载的 `google-services.json` 文件放到：

```
crm-mobile/android/app/google-services.json
```

**文件位置确认**：
```
crm-mobile/
├── android/
│   ├── app/
│   │   ├── google-services.json  ← 放在这里
│   │   ├── build.gradle
│   │   └── src/
│   ├── build.gradle
│   └── settings.gradle
└── ...
```

### 2.2 修改 android/build.gradle

在文件 **`android/build.gradle`** 中添加：

```gradle
buildscript {
    dependencies {
        // 添加这一行
        classpath('com.google.gms:google-services:4.3.15')
    }
}

allprojects {
    repositories {
        google()  // 确保存在
        mavenCentral()
    }
}
```

### 2.3 修改 android/app/build.gradle

在文件 **`android/app/build.gradle`** 中：

```gradle
// 在文件顶部添加
apply plugin: 'com.google.gms.google-services'

android {
    // ... 其他配置
    
    defaultConfig {
        applicationId "com.crmmobile"
        // ... 其他配置
        
        manifestPlaceholders = [
            firebaseProjectNumber: 'YOUR_PROJECT_NUMBER',  // 从 Firebase Console 获取
        ]
    }
    
    buildTypes {
        release {
            // ... 其他配置
        }
    }
}

dependencies {
    // Firebase BoM（物料清单）
    implementation platform('com.google.firebase:firebase-bom:32.7.0')
    
    // FCM 依赖
    implementation 'com.google.firebase:firebase-messaging'
    implementation 'com.google.firebase:firebase-analytics'
}
```

**重要**：将 `YOUR_PROJECT_NUMBER` 替换为您的实际项目编号（可在 Firebase Console → 项目设置 → 通用中找到）

---

## 🔑 第三步：获取 FCM Server Key

### 3.1 找到 Server Key

1. 在 Firebase Console 中，进入您的项目
2. 点击左侧菜单的 **⚙️ 设置（齿轮图标）**
3. 选择 **"云消息传递"** 标签页
4. 在 **"Cloud Messaging API (Legacy)"** 部分，找到 **"服务器密钥"**
5. 复制该密钥（格式：`AAAA...` 长约 160 个字符）

### 3.2 配置后端服务

编辑 **`crm-backend/.env`** 或 **`crm-backend/.env.production`**：

```bash
# Firebase Cloud Messaging
FCM_SERVER_KEY=AAAAyour_server_key_here_from_firebase_console
```

**安全提醒**：
- ⚠️ **不要将 Server Key 提交到 Git 仓库！**
- ✅ 使用环境变量或密钥管理服务存储
- 🔄 定期轮换 Server Key（如泄露）

---

## 📱 第四步：获取设备 Token

### 方法一：通过移动端日志查看

启动应用后，在 Logcat 或控制台中搜索 `[FCM]` 关键词：

```
[FCM] 新设备 Token 获取成功: e7pEqgLTQhOqN... 
[FCM] 设备 Token 注册到服务器成功
```

### 方法二：使用专用工具脚本

我们已创建了设备 Token 提取工具：

```bash
cd crm-mobile/tools
python get_device_token.py
```

或者直接在应用中使用 **Token 显示页面**（稍后提供）。

### 方法三：通过后端 API 查看

如果设备已注册，可以查询数据库中的 device_tokens 表。

---

## 🧪 第五步：运行推送测试

### 5.1 使用自动化测试工具

```bash
cd crm-mobile/tools

# 运行完整测试套件
python push_tester.py

# 按照提示输入：
# 1. FCM Server Key
# 2. 设备 Token
# 3. 选择测试模式（1-5）
```

### 5.2 手动测试（使用 curl）

#### 发送前台测试通知：

```bash
curl -X POST https://fcm.googleapis.com/fcm/send \
  -H "Authorization: key=YOUR_SERVER_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "to": "DEVICE_TOKEN",
    "notification": {
      "title": "🔵 前台测试",
      "body": "这是一条测试通知"
    },
    "data": {
      "type": "test",
      "click_action": "FLUTTER_NOTIFICATION_CLICK"
    },
    "android": {
      "priority": "high"
    }
  }'
```

#### 发送后台测试通知：

```bash
curl -X POST https://fcm.googleapis.com/fcm/send \
  -H "Authorization: key=YOUR_SERVER_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "to": "DEVICE_TOKEN",
    "notification": {
      "title": "🟢 后台测试",
      "body": "后台通知测试",
      "sound": "default"
    },
    "data": {
      "type": "background_test"
    },
    "android": {
      "priority": "high",
      "notification": {
        "channel_id": "crm_notifications"
      }
    }
  }'
```

---

## ✅ 第六步：验证测试结果

### 6.1 前台通知检查项

- [ ] 应用在前台时收到 Alert 弹窗
- [ ] 弹窗显示正确的标题和内容
- [ ] 点击"立即查看"按钮可跳转到对应页面
- [ ] 控制台输出 `[FCM] 收到前台消息` 日志

### 6.2 后台通知检查项

- [ ] 应用在后台时，系统通知栏显示通知
- [ ] 通知显示正确的图标、标题、内容
- [ ] 下拉通知栏可看到完整内容
- [ ] 点击通知可唤醒应用并跳转

### 6.3 退出状态通知检查项

- [ ] 应用完全关闭时能收到通知
- [ ] 通知出现在系统通知中心
- [ ] 点击通知可启动应用并自动跳转
- [ ] 跳转目标页面正确（审批/任务/续费等）

### 6.4 点击跳转检查项

| 测试用例 | 预期行为 | 实际结果 |
|---------|----------|----------|
| 审批通知点击 | 跳转到审批列表页 | □ 通过 / □ 失败 |
| 任务通知点击 | 跳转到任务列表页 | □ 通过 / □ 失败 |
| 续费通知点击 | 跳转到续费列表页 | □ 通过 / □ 失败 |
| 未知类型通知 | 不跳转，仅打开首页 | □ 通过 / □ 失败 |

---

## ❗ 常见问题排查

### 问题 1：收不到通知

**可能原因及解决方案**：

| 原因 | 解决方案 |
|------|----------|
| 应用未获取通知权限 | 设置 → 应用管理 → CRM → 通知 → 允许所有通知 |
| FCM 未正确配置 | 检查 google-services.json 是否放置正确 |
| Server Key 无效 | 重新从 Firebase Console 复制 |
| 设备 Token 过期 | 重新启动应用获取新 Token |
| 后台限制（Android 8+） | 确保配置了 Notification Channel |

### 问题 2：前台不显示弹窗

**排查步骤**：

1. 检查 `PushNotificationService.js` 是否初始化
2. 确认 `messaging().onMessage` 监听器已设置
3. 查看控制台是否有 `[FCM] 收到前台消息` 日志
4. 检查是否被其他弹窗拦截

### 问题 3：后台通知无声音/振动

**解决方案**：

确保 `android/notification` 配置包含：
```json
{
  "sound": "default",
  "default_vibrate_timings": true,
  "default_lights": true,
  "channel_id": "crm_notifications"
}
```

并在应用中创建对应的 Notification Channel。

### 问题 4：点击通知不跳转

**调试方法**：

1. 在 `handleNotificationPress()` 函数开头添加日志
2. 检查 `data.related_type` 和 `data.related_id` 是否正确
3. 确认 NavigationService 或路由配置正确
4. 测试不同应用状态下的跳转行为

---

## 📊 性能优化建议

### 通知发送最佳实践

1. **批量发送**：单次最多 1000 个设备 Token
2. **主题广播**：对同类型用户使用 Topic 推送
3. **时间窗口**：避免在凌晨发送（23:00-07:00）
4. **频率限制**：同一用户每小时不超过 3 条
5. **消息体大小**：通知 < 2KB，数据 < 4KB

### Token 管理

- 定期清理无效 Token（建议每周）
- 监听 `onTokenRefresh` 事件更新 Token
- 用户登出时调用 `unregisterDevice()`

---

## 🎯 下一步

完成上述配置后：

1. ✅ 运行 `push_tester.py` 进行自动化测试
2. ✅ 记录测试结果到测试报告中
3. ✅ 根据测试结果调整配置
4. ✅ 准备生产环境部署

---

**配置完成后，您就可以开始真机推送测试了！** 🚀
