# 🚀 真机推送测试 - 快速启动指南

## ⏱️ 5 分钟快速开始

### 前置条件（必须完成）

- [x] Firebase 项目已创建（[查看配置指南](./FIREBASE_SETUP_GUIDE.md)）
- [x] FCM Server Key 已获取
- [x] `google-services.json` 已放置到 `android/app/`
- [x] Android 真机已连接并开启 USB 调试

---

## 📦 工具清单

我们为您创建了 **5 个专业测试工具**：

| 工具 | 文件 | 功能 |
|------|------|------|
| **推送测试器** | [tools/push_tester.py](../tools/push_tester.py) | 自动化发送测试通知 |
| **设备Token获取** | [tools/get_device_token.py](../tools/get_device_token.py) | 验证和管理设备 Token |
| **报告生成器** | [tools/test_report_generator.py](../tools/test_report_generator.py) | 生成标准化测试报告 |
| **API联调脚本** | [test_api_integration.py](../test_api_integration.py) | 测试后端 API 接口 |
| **通知服务** | [src/services/PushNotificationService.js](../src/services/PushNotificationService.js) | 移动端 FCM 客户端 |

---

## 🎯 三步完成真机测试

### 第一步：构建并安装 APK（2 分钟）

```bash
cd crm-mobile

# 构建 Debug 版本（推荐测试用）
npm run android   # 或使用 build.bat 选择选项 3

# 或手动执行
cd android && ./gradlew assembleDebug

# 安装到设备
adb install android/app/build/outputs/apk/debug/app-debug.apk
```

**验证安装成功**：
```bash
# 查看已安装的包
adb shell pm list packages | grep crmmobile

# 启动应用
adb shell am start -n com.crmmobile/.MainActivity
```

---

### 第二步：获取设备 Token（1 分钟）

#### 方法 A：从应用日志获取

1. 打开 CRM Mobile 应用
2. 登录系统
3. 进入 **个人中心 → 推送设置**
4. 开启推送开关
5. 复制显示的 **设备 Token**

或查看 Logcat：
```bash
# 过滤 FCM 相关日志
adb logcat -s ReactNative:V | grep "\[FCM\]"

# 应该看到类似输出：
# [FCM] 新设备 Token 获取成功: e7pEqgLTQhOqN...
```

#### 方法 B：使用专用工具

```bash
cd crm-mobile/tools

# 运行 Token 获取助手
python get_device_token.py

# 输入从应用复制的 Token
# 工具会自动验证格式并保存
```

---

### 第三步：运行自动化测试（2 分钟）

#### 运行完整测试套件

```bash
cd crm-mobile/tools

# 启动推送测试器
python push_tester.py

# 按照提示输入：
# ① FCM Server Key: AAAA... (您的密钥)
# ② Device Token: e7pEqgLTQhOqN... (上一步获取的)
# ③ 选择模式: 1 (完整测试套件)
```

#### 测试流程自动执行

```
测试器会依次发送以下通知：

📱 场景 1: 前台通知测试
   ↓ 等待您确认应用在前台运行
   ↓ 发送测试通知
   ↓ 验证 Alert 弹窗是否出现
   
📱 场景 2: 后台通知测试  
   ↓ 提示您按 Home 键切换到后台
   ↓ 等待 5 秒
   ↓ 发送测试通知
   ↓ 验证系统通知栏是否显示
   
📱 场景 3: 退出状态通知测试
   ↓ 提示您关闭应用
   ↓ 等待 5 秒
   ↓ 发送测试通知
   ↓ 验证能否通过通知唤醒应用
   
🔗 场景 4: 通知点击跳转测试
   ↓ 依次发送 3 种不同类型的通知
   ↓ 每条间隔 10 秒
   ↓ 点击每条通知验证跳转目标
```

---

## ✅ 快速验证清单

测试完成后，逐项确认：

### 核心功能（必须通过）

- [ ] **前台通知**：应用在前台时收到 Alert 弹窗
- [ ] **后台通知**：应用在后台时系统通知栏显示通知
- [ ] **退出状态**：应用完全关闭后能收到通知并唤醒
- [ ] **点击跳转**：点击通知能跳转到正确的业务页面

### 详细检查项

| 检查项 | 前台 | 后台 | 退出状态 |
|--------|------|------|----------|
| 收到通知 | □ | □ | □ |
| 显示标题/内容 | □ | □ | □ |
| 有提示音 | N/A | □ | □ |
| 点击有响应 | □ | □ | □ |
| 跳转正确 | □ | □ | □ |

---

## 🛠️ 单独测试某个场景

如果只想测试特定场景：

```bash
# 仅测试前台通知
python push_tester.py → 选择模式 2

# 仅测试后台通知
python push_tester.py → 选择模式 3

# 仅测试退出状态
python push_tester.py → 选择模式 4

# 仅测试点击跳转（发送 3 条不同类型）
python push_tester.py → 选择模式 5
```

---

## 📊 生成测试报告

测试完成后，生成标准化报告：

```bash
cd crm-mobile/tools

# 运行报告生成器
python test_report_generator.py

# 报告将保存到 test_reports/ 目录：
# • push_test_report_YYYYMMDD_HHMMSS.md  (Markdown 格式)
# • push_test_report_YYYYMMDD_HHMMSS.json  (原始数据)
```

**报告内容包括**：
- ✅ 测试环境信息
- ✅ 各场景通过/失败状态
- ✅ 性能指标（延迟、内存等）
- ✅ 发现的问题列表（按严重度分类）
- ✅ 总体评价和发布建议

---

## 🔧 手动测试（备用方案）

如果自动化工具不可用，可使用 curl：

### 发送前台通知

```bash
curl -X POST https://fcm.googleapis.com/fcm/send \
  -H "Authorization: key=YOUR_SERVER_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "to": "DEVICE_TOKEN",
    "notification": {
      "title": "🔵 前台测试",
      "body": "前台通知测试内容"
    },
    "data": {"type": "foreground"},
    "android": {"priority": "high"}
  }'
```

### 发送后台通知

```bash
curl -X POST https://fcm.googleapis.com/fcm/send \
  -H "Authorization: key=YOUR_SERVER_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "to": "DEVICE_TOKEN",
    "notification": {
      "title": "🟢 后台测试", 
      "body": "后台通知测试内容"
    },
    "data": {"type": "background"},
    "android": {
      "priority": "high",
      "notification": {"channel_id": "crm_notifications"}
    }
  }'
```

### 发送带跳转的通知

```bash
curl -X POST https://fcm.googleapis.com/fcm/send \
  -H "Authorization: key=YOUR_SERVER_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "to": "DEVICE_TOKEN",
    "notification": {
      "title": "📋 审批通知",
      "body": "点击跳转到审批列表"
    },
    "data": {
      "related_type": "approval",
      "related_id": "test_001",
      "action": "navigate"
    },
    "android": {"priority": "high"}
  }'
```

---

## ❗ 常见问题速查

### Q: 提示 "403 Forbidden" 或 "InvalidServerKey"

**原因**: FCM Server Key 无效或过期

**解决**:
1. 重新登录 [Firebase Console](https://console.firebase.google.com/)
2. 项目设置 → 云消息传递 → 复制最新的服务器密钥
3. 更新到 `.env` 配置文件中

---

### Q: 设备收不到任何通知

**排查步骤**:
```bash
# 1. 检查网络连接
ping fcm.googleapis.com

# 2. 查看设备日志
adb logcat -s FirebaseMessaging:V

# 3. 检查通知权限
adb shell dumpsys package com.crmmobile | grep notification

# 4. 验证 Token 是否有效
# 使用 get_device_token.py 验证格式
```

---

### Q: 前台收到但后台收不到

**可能原因**:
- Android 8+ 未配置 Notification Channel
- 被电池优化限制
- OEM 定制 ROM 限制（小米、华为等）

**解决方案**:
```javascript
// 在 PushNotificationService.initialize() 中添加：
await messaging().createChannel({
  channelId: 'crm_notifications',
  name: 'CRM 系统通知',
  importance: AndroidImportance.HIGH,
});
```

---

### Q: 通知点击后不跳转

**调试方法**:

1. 查看 Logcat 日志：
```bash
adb logcat | grep "FCM NOTIFICATION CLICK"
```

应看到类似输出：
```
[FCM NOTIFICATION CLICK] ==================================
[FCM] 📱 通知点击事件触发
[FCM] 通知类型: approval
[FCM] 目标路由: ApprovalList
...
```

2. 如果没有日志，说明 `handleNotificationPress()` 未被调用
3. 如果有日志但无跳转，检查路由名称是否匹配 App.js 注册的路由

---

## 📈 进阶功能

### 批量压力测试

修改 `push_tester.py`，添加：

```python
def stress_test(device_token, count=50):
    for i in range(count):
        send_fcm_direct(
            device_token,
            title=f"压力测试 #{i}",
            body=f"第 {i} 条 / 共 {count} 条",
        )
        time.sleep(0.5)
```

### 多设备同时测试

创建设备列表文件 `devices.json`：
```json
[
  {"name": "Pixel 6", "token": "device_token_1"},
  {"name": "Samsung S22", "token": "device_token_2"}
]
```

循环发送：
```python
for device in devices:
    send_to_device(device['token'], "群发测试", "这是一条群发消息")
```

---

## 📝 下一步

### 如果全部测试通过 ✅

1. **整理测试报告**
   ```bash
   python tools/test_report_generator.py
   ```

2. **准备生产部署**
   - 参考文档：[FIREBASE_SETUP_GUIDE.md](./FIREBASE_SETUP_GUIDE.md)
   - 配置生产环境变量
   - 构建 Release APK

3. **配置监控**
   - 设置 Firebase 推送统计
   - 监控送达率和打开率

### 如果存在问题 ⚠️

1. **查看详细日志**
   ```bash
   # 导出完整 Logcat
   adb logcat -d > logcat_full.txt
   
   # 搜索关键词
   grep -E "(FCM|Firebase|Push)" logcat_full.txt
   ```

2. **记录问题**
   - 使用 `test_report_generator.py` 的 `add_issue()` 方法
   - 截图保存异常界面
   - 记录复现步骤

3. **参考排查指南**
   - 文档：[REAL_DEVICE_TEST_MANUAL.md](./REAL_DEVICE_TEST_MANUAL.md)
   - 章节："常见问题快速排查"

---

## 🎯 成功标准

### 可以发布的标准

✅ 所有 P0 必须项通过（4/4）  
✅ P1 建议项通过率 ≥ 75% (≥6/8)  
✅ 无 CRITICAL 级别问题  
✅ MAJOR 问题 ≤ 2 个且已有修复计划  
✅ 平均通知延迟 < 10 秒  

### 当前项目状态

根据第九轮开发成果，项目已完成：

- ✅ 后端 FCM 服务层实现
- ✅ 移动端客户端集成完成
- ✅ 测试工具链就绪
- ✅ 文档体系完善

**现在就可以开始真机测试了！** 🚀

---

## 📞 需要帮助？

如果遇到问题：

1. **查看文档**
   - [Firebase 配置指南](./FIREBASE_SETUP_GUIDE.md)
   - [真机测试手册](./REAL_DEVICE_TEST_MANUAL.md)

2. **检查日志**
   - 后端日志：`crm-backend/logs/`
   - 移动端 Logcat：`adb logcat`

3. **运行诊断**
   ```bash
   # 后端 API 测试
   cd crm-mobile && python test_api_integration.py
   
   # 设备连接检查
   adb devices -l
   ```

---

**祝测试顺利！如有问题请参考上述文档。** 🎉

*最后更新：2026-05-10*
