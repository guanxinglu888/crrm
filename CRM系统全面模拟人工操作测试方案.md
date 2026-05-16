# CRM系统全面模拟人工操作测试方案

## 📋 方案概述

### 测试目标
1. **功能完整性验证** - 确保所有业务流程正常运行
2. **用户体验流畅度评估** - 模拟真实用户操作习惯，发现交互问题
3. **系统稳定性检测** - 验证边界条件和异常情况下的系统表现

### 测试范围
- ✅ 前端UI自动化测试（使用Playwright浏览器自动化）
- ✅ 后端API接口集成测试
- ✅ 多角色权限验证（7种用户角色）
- ✅ 性能指标监控与记录
- ✅ 异常场景和边界条件测试
- ✅ 跨模块业务流程端到端验证

### 测试环境
- **前端地址**: http://localhost:8081
- **后端地址**: http://localhost:8089
- **测试账号**: admin / admin123
- **浏览器**: Chromium (Playwright)

---

## 一、模拟真实用户场景的测试用例设计

### 1.1 销售人员日常工作场景（核心业务流）

#### 场景A：从线索到成交的完整销售周期 ⭐⭐⭐
```
场景ID: SCENARIO-SALES-001
优先级: P0 (最高)
角色: 销售人员 (sales)
预估耗时: 15分钟

前置条件:
- 系统中存在至少5条待处理线索
- 销售人员已登录系统

测试步骤:
Step 1: 查看今日工作台 (2分钟)
  ✓ 打开仪表盘页面
  ✓ 检查今日任务提醒
  ✓ 查看业绩概览数据
  ✓ 确认待办事项数量

Step 2: 处理新线索 (3分钟)
  ✓ 进入线索管理列表
  ✓ 筛选"新建"状态的线索
  ✓ 点击第一条线索查看详情
  ✓ 记录客户基本信息
  ✓ 评估线索质量（高/中/低）
  ✓ 添加跟进备注

Step 3: 线索转商机 (3分钟)
  ✓ 选择高质量线索
  ✓ 点击"转化为商机"按钮
  ✓ 填写商机信息（预计金额、成交概率、预期日期）
  ✓ 关联产品/服务
  ✓ 保存商机

Step 4: 商机跟进管理 (3分钟)
  ✓ 进入商机看板视图
  ✓ 将新商机拖拽到"跟进中"阶段
  ✓ 创建跟进任务（电话回访/会议安排）
  ✓ 更新商机进度

Step 5: 报价与合同 (3分钟)
  ✓ 进入报价管理
  ✓ 为该商机创建报价单
  ✓ 填写价格条款
  ✓ 提交审批（如需要）
  ✓ 审批通过后生成合同

Step 6: 交付与回款 (1分钟)
  ✓ 创建交付计划
  ✓ 设置里程碑节点
  ✓ 标记合同状态为"执行中"

验证点:
□ 所有步骤无报错
□ 数据在各模块间正确流转
□ 状态更新实时反映
□ 操作响应时间 < 3秒
□ 无控制台错误日志
```

#### 场景B：客户生命周期管理 ⭐⭐
```
场景ID: SCENARIO-CUSTOMER-001
优先级: P0
角色: 客户经理 (cm)
预估耗时: 10分钟

测试步骤:
Step 1: 客户池浏览
  ✓ 查看"我的客户"列表
  ✓ 使用筛选器按行业/规模/地区过滤
  ✓ 测试搜索功能（公司名称/联系人）

Step 2: 客户360度视图
  ✓ 点击某个客户进入详情页
  ✓ 查看基本信息、联系记录、商机、合同、回访历史
  ✓ 检查客户地图定位
  ✓ 查看客户生命周期阶段

Step 3: 客户维护操作
  ✓ 编辑客户信息
  ✓ 添加新的联系人
  ✓ 创建回访计划
  ✓ 上传相关文档

Step 4: 公海池操作
  ✓ 进入公海客户列表
  ✓ 查看待分配客户
  ✓ 领取一个客户（如权限允许）
  ✓ 或将客户放入公海

验证点:
□ 客户数据完整性
□ 关联数据显示正确
□ 地图功能正常
□ 权限控制有效
```

### 1.2 客服人员日常场景

#### 场景C：售后工单处理流程 ⭐⭐
```
场景ID: SCENARIO-SVC-001
优先级: P0
角色: 客服人员 (svc)
预估耗时: 8分钟

测试步骤:
Step 1: 工作台概览
  ✓ 查看今日待处理工单数
  ✓ 查看续费预警提醒
  ✓ 查看客户回访计划

Step 2: 处理工单
  ✓ 进入工单管理列表
  ✓ 筛选"待处理"状态
  ✓ 打开工单详情
  ✓ 查看问题描述和历史记录
  ✓ 分配给相应技术人员
  ✓ 更新处理进度
  ✓ 添加处理备注

Step 3: 续费管理
  ✓ 查看即将到期客户列表
  ✓ 发送续费提醒通知
  ✓ 创建续费跟进任务
  ✓ 更新续费状态

Step 4: 回访记录
  ✓ 完成一次客户回访
  ✓ 填写回访表单（满意度、问题反馈）
  ✓ 记录后续跟进建议

验证点:
□ 工单流转正常
□ 通知发送成功
□ 数据统计准确
```

### 1.3 管理员日常场景

#### 场景D：系统管理与监控 ⭐⭐
```
场景ID: SCENARIO-MGR-001
优先级: P1
角色: 系统管理员 (admin)
预估耗时: 12分钟

测试步骤:
Step 1: 用户管理
  ✓ 查看所有用户列表
  ✓ 新建一个测试用户
  ✓ 设置用户角色和部门
  ✓ 编辑用户信息
  ✓ 禁用/启用用户账号

Step 2: 角色权限配置
  ✓ 查看现有角色列表
  ✓ 创建新角色（如"实习销售"）
  ✓ 配置菜单权限
  ✓ 配置数据权限（查看/编辑/删除）
  ✓ 分配角色给用户

Step 3: 系统配置
  ✓ 查看系统参数设置
  ✓ 修改编码规则（如客户编号前缀）
  ✓ 配置审批流程
  ✓ 设置销售目标

Step 4: 数据备份
  ✓ 执行数据库备份
  ✓ 验证备份文件生成
  ✓ 查看系统运行日志

Step 5: 监控报表
  ✓ 查看业绩统计报表
  ✓ 查看销售排行
  ✓ 查看成本利润分析
  ✓ 导出报表数据

验证点:
□ 用户增删改查正常
□ 权限生效及时
□ 配置保存成功
□ 备份功能正常
□ 报表数据准确
```

---

## 二、关键功能点的操作流程验证

### 2.1 核心业务功能清单（必须100%通过）

| 功能模块 | 关键操作 | 验证标准 | 优先级 |
|---------|---------|---------|--------|
| **登录认证** | 用户名密码登录 | 跳转正确、Token生成 | P0 |
| | 记住密码/自动登录 | 下次访问免登录 | P1 |
| | 退出登录 | 清除Token、跳转登录页 | P0 |
| **客户管理** | 新增客户 | 表单验证、数据保存 | P0 |
| | 编辑客户 | 信息更新、历史保留 | P0 |
| | 删除客户 | 二次确认、逻辑删除 | P0 |
| | 高级搜索 | 多条件组合查询 | P0 |
| | 批量导入Excel | 数据解析、错误提示 | P1 |
| **线索管理** | 线索转化 | 状态变更、数据关联 | P0 |
| | 线索分配 | 通知接收人 | P0 |
| | 线索池查看 | 公共线索可见性 | P1 |
| **商机管理** | 商机创建 | 必填项验证 | P0 |
| | 商机看板 | 拖拽排序、状态变更 | P0 |
| | 商机关闭 | 原因记录、数据分析 | P0 |
| **报价合同** | 报价单生成 | 产品选择、价格计算 | P0 |
| | 合同审批 | 流程触发、消息通知 | P0 |
| | 电子签章（如有） | 签署流程完整 | P2 |
| **售后模块** | 工单创建 | 分类、优先级设置 | P0 |
| | 工单流转 | 状态机正确 | P0 |
| | 续费预警 | 定时任务触发 | P1 |
| **日程任务** | 日程创建 | 时间冲突检测 | P1 |
| | 任务分配 | 负责人通知 | P0 |
| | 提醒推送 | 即时消息/邮件 | P1 |
| **产品管理** | 产品CRUD | 库存联动 | P0 |
| | 分类管理 | 层级结构显示 | P1 |
| **知识库** | 文章发布 | 富文本编辑、附件上传 | P1 |
| | 文章搜索 | 全文检索 | P2 |
| **统计报表** | 图表渲染 | ECharts正常显示 | P0 |
| | 数据导出 | Excel/PDF格式正确 | P1 |
| | 自定义报表 | 维度选择、时间范围 | P2 |

### 2.2 操作流程详细验证脚本

#### 示例：客户管理完整操作流程
```javascript
// 自动化测试伪代码示例
describe('客户管理操作流程', () => {

  test('新增客户 - 正常流程', async () => {
    // 1. 导航到客户列表
    await page.click('text=我的客户');
    await waitForLoad();

    // 2. 点击新增按钮
    await page.click('button:has-text("新增")');
    await waitForDialog();

    // 3. 填写表单
    await fillForm({
      '客户名称': '测试科技有限公司',
      '联系人': '张三',
      '手机号': '13800138000',
      '邮箱': 'zhangsan@test.com',
      '公司地址': '北京市海淀区中关村大街1号',
      '所属行业': 'IT/互联网',
      '客户来源': '线上推广'
    });

    // 4. 提交并验证
    await page.click('button:has-text("保存")');
    await expect(page).toHaveText('保存成功');
    await expect(page).toContainText('测试科技有限公司');

    // 5. 验证列表数据
    const customerCount = await getTableRowCount();
    expect(customerCount).toBeGreaterThan(0);
  });

  test('搜索客户 - 模糊匹配', async () => {
    await fillSearchBox('测试科技');
    await page.click('button:has-text("搜索")');
    await expect(page).toContainText('测试科技有限公司');

    await clearSearch();
    await fillSearchBox('13800138000');
    await search();
    await expect(page).toContainText('张三');
  });

  test('编辑客户 - 数据持久化', async () => {
    await clickEditButton(第一行);
    await updateField('联系人', '李四');
    await save();
    await expect(page).toContainText('李四');

    // 刷新页面验证
    await page.reload();
    await expect(page).toContainText('李四');
  });
});
```

---

## 三、边界条件和异常情况的处理测试

### 3.1 输入边界测试矩阵

| 测试字段 | 最小值 | 最大值 | 特殊字符 | 空值 | 格式错误 |
|---------|--------|--------|---------|------|---------|
| 客户名称 | 1字符 | 500字符 | `<script>`标签 | ❌ 必填 | - |
| 手机号码 | 11位数字 | 11位数字 | 字母+数字 | ❌ 必填 | 10位/12位数字 |
| 邮箱地址 | a@b.c | 254字符 | `'; DROP TABLE` | ✅ 可空 | 缺少@符号 |
| 金额字段 | 0.01 | 999,999,999.99 | 负数 | ❌ 必填 | 中文金额 |
| 日期字段 | 1900-01-01 | 2099-12-32 | 2026-02-30 | ❌ 必填 | 13月45日 |
| 备注/描述 | 0字符 | 5000字符 | HTML标签 | ✅ 可空 | - |
| 下拉选择 | - | - | 手动输入非法值 | ❌ 必选 | - |

### 3.2 异常场景测试用例

#### E1. 网络异常处理 ⭐⭐⭐
```
用例ID: ERROR-NET-001
标题: API请求超时
测试方法: 使用Chrome DevTools Network Throttling

测试步骤:
1. 打开开发者工具 → Network面板
2. 选择"Slow 3G"网络模式
3. 尝试加载客户列表页面
4. 观察系统行为

预期结果:
✓ 显示Loading加载动画（不超过10秒）
✓ 超时后显示友好错误提示："网络连接不稳定，请稍后重试"
✓ 提供"重试"按钮
✓ 不出现白屏或崩溃
✓ 控制台无未捕获异常

实际结果: _______________
状态: □ 通过 □ 失败 □ 阻塞
```

#### E2. 并发操作冲突 ⭐⭐
```
用例ID: ERROR-CONCURRENCY-001
标题: 同一客户被多人同时编辑

测试步骤:
1. 浏览器Tab A: 用户admin打开客户#1编辑页面
2. 浏览器Tab B: 用户sales打开同一客户#1编辑页面
3. Tab A修改客户名称为"A版本"
4. Tab A保存成功
5. Tab B修改客户名称为"B版本"
6. Tab B尝试保存

预期结果（根据实现策略）:
策略A - 乐观锁:
  ✓ Tab B保存时提示:"该数据已被其他人修改，请刷新后重试"
  ✓ 显示最新数据供对比

策略B - 悲观锁:
  ✓ Tab B打开时提示:"该客户正在被admin编辑"
  ✓ 只读模式或排队等待

策略C - 最后写入胜出:
  ✓ Tab B保存成功，覆盖A的修改（需确认是否接受）

实际结果: _______________
采用的策略: _______________
状态: □ 通过 □ 失败
```

#### E3. 权限越权访问 ⭐⭐⭐
```
用例ID: ERROR-PERM-001
标题: 普通用户尝试访问管理员功能

测试步骤:
1. 使用普通销售人员账号登录
2. 直接在URL输入: http://localhost:8081/system/user
3. 尝试查看用户列表
4. 尝试调用API: GET /api/user/list
5. 尝试删除管理员账号

预期结果:
✓ 页面显示"403 无权限"或跳转到无权限提示页
✓ API返回403 Forbidden
✓ 不显示任何敏感数据
✓ 操作被拒绝并在日志中记录
✓ URL不会泄露真实的后台路径

实际结果: _______________
状态: □ 通过 □ 失败
严重程度: 🔴 严重（如果失败）
```

#### E4. 数据量压力测试 ⭐⭐
```
用例ID: ERROR-PERF-001
标题: 大数据量下的性能表现

测试步骤:
1. 准备测试数据:
   - 客户数据: 10,000条
   - 线索数据: 5,000条
   - 商机数据: 2,000条
2. 测试以下场景:
   a) 客户列表首次加载时间
   b) 分页切换速度（第1页→第100页→第500页）
   c) 多条件组合搜索响应时间
   d) 导出10,000条数据的Excel文件

性能基准:
| 操作 | 可接受时间 | 理想时间 | 超时阈值 |
|------|----------|---------|---------|
| 列表加载 | ≤3秒 | ≤1.5秒 | >5秒 |
| 分页切换 | ≤1秒 | ≤0.5秒 | >3秒 |
| 搜索查询 | ≤2秒 | ≤1秒 | >5秒 |
| 数据导出 | ≤10秒 | ≤5秒 | >30秒 |

实际测试结果:
a) 列表加载: _____ 秒
b) 分页切换: _____ 秒
c) 搜索查询: _____ 秒
d) 数据导出: _____ 秒

状态: □ 全部通过 □ 部分失败 □ 全部失败
```

#### E5. 安全漏洞扫描 ⭐⭐⭐
```
用例ID: ERROR-SEC-001
标题: 常见Web安全漏洞检测

测试项目:

5.1 SQL注入测试
  在搜索框输入: ' OR '1'='1
  预期: 参数化查询，不报错

5.2 XSS跨站脚本测试
  在客户名称输入: <script>alert('XSS')</script>
  预期: 转义输出，不执行脚本

5.3 CSRF攻击测试
  构造伪造请求（无Token）
  预期: 403 Forbidden

5.4 敏感信息泄露检查
  查看页面源代码、API响应
  预期: 不包含密码、Token明文

5.5 目录遍历测试
  URL输入: ../../../etc/passwd
  预期: 400 Bad Request

安全评分: ____ / 25分
状态: □ 安全 □ 存在风险（详见附表）
```

### 3.3 兼容性测试

#### 浏览器兼容性矩阵
| 浏览器 | 版本 | 状态 | 问题记录 |
|--------|------|------|---------|
| Chrome | 最新版 | ✅ 必须 | - |
| Firefox | 最新版 | ✅ 建议 | - |
| Edge | 最新版 | ✅ 必须 | - |
| Safari | 最新版 | ⚠️ 可选 | - |
| IE 11 | - | ❌ 不支持 | 已明确不支持 |

#### 响应式布局测试
| 设备类型 | 分辨率 | 测试重点 |
|---------|--------|---------|
| 手机竖屏 | 375×812 | 菜单折叠、表格横向滚动 |
| 手机横屏 | 812×375 | 弹窗适配 |
| 平板竖屏 | 768×1024 | 双栏布局 |
| 平板横屏 | 1024×768 | 完整侧边栏 |
| 笔记本 | 1366×768 | 默认布局 |
| 桌面显示器 | 1920×1080 | 宽屏优化 |
| 大屏幕 | 2560×1440 | 内容居中限制 |

---

## 四、不同用户角色的权限验证

### 4.1 CRM系统的7种用户角色定义

| 角色 | 英文标识 | 主要职责 | 权限级别 |
|------|---------|---------|---------|
| **超级管理员** | admin | 系统全部权限 | 全部 |
| **销售经理** | mgr | 团队管理、业绩查看 | 管理+查看 |
| **销售人员** | sales | 客户开发、商机跟进 | 业务操作 |
| **客户经理** | cm | 客户维护、关系管理 | 客户模块 |
| **客服人员** | svc | 售后服务、工单处理 | 售后模块 |
| **实施工程师** | impl | 项目交付、实施管理 | 交付模块 |
| **只读用户** | viewer | 仅查看数据 | 只读 |

### 4.2 权限矩阵测试用例

#### T1. 菜单可见性测试
```
测试方法: 逐个角色登录，截图记录左侧菜单

预期菜单展示:

[admin] 超级管理员:
✓ 工作台
✓ 客户管理（全部子菜单）
✓ 销售管理（全部子菜单）
✓ 合同管理（全部子菜单）
✓ 售后管理（全部子菜单）
✓ 日程任务（全部子菜单）
✓ 产品管理（全部子菜单）
✓ 知识库
✓ 审批管理
✓ 统计报表（全部子菜单）
✓ 系统（用户/角色/权限/配置/编码规则/日志/备份）

[sales] 销售人员:
✓ 工作台
✓ 我的客户
✓ 公海客户（可能受限）
✓ 线索管理
✓ 商机管理
✓ 商机看板
✓ 报价管理
✓ 日程中心
✓ 任务管理
✓ 产品信息（只读）
✓ 知识库（只读）
✗ 系统（不可见）

[svc] 客服人员:
✓ 工作台
✓ 我的客户（只读）
✓ 客户回访
✓ 续费管理
✓ 工单管理
✓ 续费预警
✓ 日程中心
✓ 任务管理
✗ 销售管理（不可见）
✗ 合同管理（不可见）
✗ 系统（不可见）

测试脚本:
for role in admin sales cm svc impl mgr viewer; do
  login_as($role)
  screenshot("menu_${role}.png")
  verify_menu_visibility($role)
  logout()
done
```

#### T2. 数据权限隔离测试 ⭐⭐⭐
```
用例ID: PERM-DATA-001
标题: 不同角色只能看到自己的数据

测试步骤:
1. 准备测试数据:
   - admin创建客户A（归属admin）
   - sales创建客户B（归属sales）
   - cm创建客户C（归属cm）

2. 使用sales账号登录:
   - 应看到: 客户B
   - 不应看到: 客户A、客户C（除非有跨部门权限）

3. 使用cm账号登录:
   - 应看到: 客户C
   - 可能看到: 公海池中的客户

4. 使用admin账号登录:
   - 应看到: 客户A、B、C（全部）

验证SQL（后端日志）:
SELECT * FROM customer WHERE owner_id = {current_user_id}
-- 或者包含部门过滤条件

实际结果:
sales可见客户: [列表]
cm可见客户: [列表]
admin可见客户: [列表]

状态: □ 通过 □ 失败（存在数据泄露风险）
```

#### T3. 操作权限粒度测试
```
用例ID: PERM-ACTION-001
标题: CRUD操作权限控制

测试矩阵:

| 角色 | 客户新增 | 客户编辑 | 客户删除 | 客户导出 | 客户分配 |
|------|---------|---------|---------|---------|---------|
| admin | ✓ | ✓ | ✓ | ✓ | ✓ |
| mgr | ✓ | ✓ | ✓（本团队） | ✓ | ✓（本团队） |
| sales | ✓ | ✓（自己的） | ✗ | ✓（自己的） | ✗ |
| cm | ✓ | ✓（自己的） | ✗ | ✓（自己的） | ✗ |
| svc | ✗ | ✗ | ✗ | ✗ | ✗ |
| viewer | ✗ | ✗ | ✗ | ✓ | ✗ |

测试方法:
对每个角色尝试点击"新增"、"编辑"、"删除"、"导出"按钮
预期: 无权限的按钮应置灰隐藏或点击后提示无权限
```

#### T4. 审批流程权限测试
```
用例ID: PERM-APPROVAL-001
标题: 审批流中的角色权限

测试场景:
1. sales提交一个需要审批的合同
2. 验证:
   - sales能看到"提交审批"按钮
   - mgr能收到审批通知
   - mgr能执行"同意"/"驳回"操作
   - sales不能自己审批自己提交的合同
   - admin可以强制审批（超级权限）

审批状态机:
草稿 → 待审批 → 已通过/已驳回 → （可撤销）

每个节点的操作人权限必须严格验证
```

---

## 五、操作响应时间和性能指标的记录

### 5.1 性能监控方案

#### 性能数据采集工具
```javascript
// 使用Performance API采集前端性能指标
const performanceMetrics = {
  // 页面加载性能
  navigationTiming: {
    dnsLookup: performance.timing.domainLookupEnd - performance.timing.domainLookupStart,
    tcpConnection: performance.timing.connectEnd - performance.timing.connectStart,
    requestTime: performance.timing.responseStart - performance.timing.requestStart,
    responseTime: performance.timing.responseEnd - performance.timing.responseStart,
    domParse: performance.timing.domInteractive - performance.timing.responseEnd,
    domComplete: performance.timing.domComplete - performance.timing.navigationStart,
    loadEvent: performance.timing.loadEventEnd - performance.timing.loadEventStart
  },

  // 资源加载性能
  resourceTiming: [],

  // 用户交互性能
  firstInputDelay: 0,
  cumulativeLayoutShift: 0
};
```

#### 后端API响应时间记录
```python
# FastAPI中间件记录每个API的响应时间
import time
from fastapi import Request

@app.middleware("http")
async def log_request_time(request: Request, call_next):
    start_time = time.time()
    response = await call_next(request)
    process_time = time.time() - start_time

    # 记录到日志
    logger.info(
        f"{request.method} {request.url.path} "
        f"- Status: {response.status_code} "
        f"- Time: {process_time:.3f}s"
    )

    # 慢查询告警（超过2秒）
    if process_time > 2.0:
        logger.warning(f"慢接口告警: {request.url.path} 耗时 {process_time:.2f}s")

    response.headers["X-Process-Time"] = str(process_time)
    return response
```

### 5.2 性能基准指标

#### 核心页面加载时间目标（首屏加载 < 3秒）
| 页面名称 | FCP (首次内容绘制) | LCP (最大内容绘制) | TTI (可交互时间) |
|---------|-------------------|-------------------|-----------------|
| 登录页 | ≤1.0s | ≤1.5s | ≤2.0s |
| 仪表盘 | ≤2.0s | ≤3.0s | ≤3.5s |
| 客户列表 | ≤1.5s | ≤2.5s | ≤3.0s |
| 客户详情 | ≤2.0s | ≤3.0s | ≤3.5s |
| 商机看板 | ≤2.5s | ≤3.5s | ≤4.0s |
| 报表页面 | ≤3.0s | ≤4.0s | ≤5.0s |

#### API接口响应时间目标（P95延迟 < 500ms）
| API分类 | 简单查询 | 复杂查询 | 写操作 | 文件上传 |
|---------|---------|---------|--------|---------|
| 认证接口 | ≤200ms | - | ≤300ms | - |
| 客户CRUD | ≤150ms | ≤300ms (搜索) | ≤200ms | - |
| 商机CRUD | ≤150ms | ≤300ms | ≤200ms | - |
| 报表统计 | - | ≤1000ms | - | - |
| 文件操作 | - | - | - | ≤3000ms |
| 批量导入 | - | - | - | ≤10000ms |

### 5.3 性能测试执行计划

#### 单用户性能基线测试
```bash
# 运行自动化脚本，记录每个操作的响应时间
pytest test_performance_baseline.py --html=report.html

# 测试内容:
# 1. 登录操作 × 10次 → 平均响应时间
# 2. 客户列表加载 × 10次 → P50/P90/P99
# 3. 搜索操作 × 20次（不同关键词）→ 平均响应时间
# 4. 新增客户 × 10次 → 端到端时间
# 5. 导出数据 × 5次 → 文件生成时间
```

#### 并发用户压力测试（可选，使用Locust/JMeter）
```python
# locustfile.py示例
from locust import HttpUser, task, between

class CRMUser(HttpUser):
    wait_time = between(1, 3)

    def on_start(self):
        # 登录获取token
        response = self.client.post("/api/auth/login", json={
            "username": "test_user",
            "password": "test123"
        })
        self.token = response.json()["access_token"]

    @task(5)
    def view_customer_list(self):
        self.client.get("/api/customer/list", headers={
            "Authorization": f"Bearer {self.token}"
        })

    @task(3)
    def search_customer(self):
        self.client.get("/api/customer/list?keyword=测试", headers={
            "Authorization": f"Bearer {self.token}"
        })

    @task(2)
    def create_customer(self):
        self.client.post("/api/customer/", json={
            "name": f"客户_{random_int()}",
            "contact": "测试",
            "phone": "13800138000"
        }, headers={
            "Authorization": f"Bearer {self.token}"
        })

# 运行: locust -f locustfile.py --users=50 --spawn-rate=10
# 目标: 50并发用户，QPS ≥ 100，错误率 < 1%
```

### 5.4 资源占用监控

| 资源类型 | 监控指标 | 告警阈值 |
|---------|---------|---------|
| CPU使用率 | 平均/峰值 | >80% 持续5分钟 |
| 内存占用 | RSS/Heap | >85% 物理内存 |
| 数据库连接池 | 活跃连接数 | >80% 最大连接数 |
| 磁盘I/O | 读写速率 | I/O等待 >20% |
| 网络带宽 | 入站/出站流量 | >80% 带宽上限 |

---

## 六、测试结果的文档化与问题跟踪流程

### 6.1 测试报告模板

```markdown
# CRM系统测试报告 v{version}

## 报告元信息
- **测试日期**: {date}
- **测试人员**: {tester_name}
- **测试环境**: {environment}
- **CRM版本**: {crm_version}
- **Git Commit**: {commit_hash}

## 执行摘要

### 总体结果
| 指标 | 数值 | 目标 | 状态 |
|------|------|------|------|
| 测试用例总数 | {total_cases} | - | - |
| 通过 | {passed} | ≥95% | {status} |
| 失败 | {failed} | ≤5% | {status} |
| 阻塞 | {blocked} | 0 | {status} |
| 通过率 | {pass_rate}% | ≥95% | {status} |

### 缺陷统计
| 严重程度 | 数量 | 占比 |
|---------|------|------|
| 🔴 致命 (Critical) | {critical_count} | {critical_pct}% |
| 🟠 严重 (Major) | {major_count} | {major_pct}% |
| 🟡 一般 (Minor) | {minor_count} | {minor_pct}% |
| 🟢 建议 (Suggestion) | {suggestion_count} | {suggestion_pct}% |

### 性能摘要
| 指标 | 平均值 | 最大值 | 基准线 | 达标状态 |
|------|--------|--------|--------|---------|
| 页面平均加载时间 | {avg_load} | {max_load} | ≤3s | {perf_status} |
| API平均响应时间 | {avg_api} | {max_api} | ≤500ms | {api_status} |
| 并发用户支持数 | {concurrent_users} | - | ≥50 | {concurrent_status} |

## 详细测试结果

### 1. 功能测试结果
{module_results_table}

### 2. 权限测试结果
{permission_test_results}

### 3. 性能测试结果
{performance_test_results}

### 4. 兼容性测试结果
{compatibility_results}

## 缺陷清单

### 致命缺陷（必须修复才能上线）
{critical_defects_table}

### 严重缺陷（强烈建议修复）
{major_defects_table}

### 一般缺陷（可延后修复）
{minor_defects_table}

## 测试覆盖率分析
- **需求覆盖率**: {requirement_coverage}%
- **代码覆盖率**: {code_coverage}% (如果有单元测试)
- **场景覆盖率**: {scenario_coverage}%

## 风险评估
{risk_assessment}

## 测试结论与建议
{conclusion_and_recommendations}

## 附录
- 附录A: 截图证据（{screenshots_count}张）
- 附录B: 性能原始数据（performance_data.csv）
- 附录C: 错误日志片段（error_logs.txt）
- 附录D: 测试环境信息（environment_info.txt）
```

### 6.2 缺陷生命周期管理

#### 缺陷状态流转图
```
新建(New) → 已确认(Confirmed) → 已分配(Assigned) → 修复中(In Progress)
                                                    ↓
已解决(Fixed) → 待验证(Verified) → 关闭(Closed)
    ↓                                       ↑
重新打开(Reopened) ← 验证失败 ------------------┘

特殊状态:
- 暂缓(Postponed): 低优先级，延期处理
- 无法复现(Cannot Reproduce): 缺少复现步骤
- 设计如此(By Design): 不是bug，是特性
```

#### 缺陷优先级定义
| 优先级 | 定义 | 响应时间 | 修复时限 | 示例 |
|--------|------|---------|---------|------|
| P0-致命 | 系统崩溃、数据丢失、安全漏洞 | 立即 | 24小时 | 登录后白屏、数据库被删除 |
| P1-严重 | 核心功能无法使用、数据错误 | 2小时内 | 48小时 | 无法保存客户、金额计算错误 |
| P2-一般 | 功能异常但可通过绕过方式使用 | 8小时内 | 1周 | 搜索结果不准确、样式错乱 |
| P3-建议 | 体验优化、小瑕疵 | 下个迭代 | 按排期 | 按钮文字不够友好、颜色搭配 |

### 6.3 问题跟踪工具链

#### 推荐工具选项
1. **GitHub Issues**（推荐，免费且与代码关联）
2. **Jira**（企业级，功能强大）
3. **禅道/Tapd**（国内常用）
4. **自建简易系统**（使用Markdown + Git）

#### GitHub Issues模板示例
```yaml
name: Bug Report
description: 报告CRM系统缺陷
labels: ['bug']
body:
  - type: markdown
    attributes:
      value: "感谢反馈！请尽量详细填写以下信息。"

  - type: input
    id: environment
    attributes:
      label: 测试环境
      description: "浏览器、操作系统、屏幕分辨率等"
      placeholder: "Chrome 120 / Windows 11 / 1920x1080"

  - type: textarea
    id: steps
    attributes:
      label: 复现步骤
      description: "详细的操作步骤，最好1-2-3列出"
      validation: required

  - type: textarea
    id: expected
    attributes:
      label: 预期行为
      description: "您期望的正确结果"

  - type: textarea
    id: actual
    attributes:
      label: 实际行为
      description: "实际观察到的错误现象"

  - type: input
    id: severity
    attributes:
      label: 严重程度
      description: "P0致命 / P1严重 / P2一般 / P3建议"
      options:
        - P0-致命
        - P1-严重
        - P2一般
        - P3建议

  - type: textarea
    id: screenshots
    attributes:
      label: 截图/录屏
      description: "拖拽图片或粘贴链接"

  - type: checkboxes
    id: checklist
    attributes:
      label: 自检清单
      options:
        - label: 我已在最新代码上测试
        - label: 这不是重复提交的问题
        - label: 我已提供详细的复现步骤
```

### 6.4 测试执行每日站会模板

```markdown
## 测试日报 - {date}

### 今日完成
- [ ] 完成{module_name}模块测试（{case_count}个用例）
- [ ] 发现{defect_count}个缺陷
- [ ] 验证{fixed_count}个已修复缺陷

### 发现的问题
| 问题ID | 模块 | 描述 | 严重程度 | 状态 |
|--------|------|------|---------|------|
| #001 | 客户管理 | 搜索框输入中文报错 | P1 | 已提交 |
| #002 | 商机看板 | 拖拽卡顿 | P2 | 待确认 |

### 明日计划
- [ ] 计划测试{next_module}
- [ ] 回归测试已修复的问题
- [ ] 性能压测准备

### 阻塞事项
- ❌ {blocker_description}（影响{affected_modules}）

### 测试进度
总进度: ████████░░ {progress}%
剩余工作日: {days_remaining}天
```

### 6.5 自动化测试持续集成

#### CI/CD Pipeline集成测试
```yaml
# .github/workflows/test.yml
name: CRM Automated Tests

on:
  push:
    branches: [main, develop]
  pull_request:
    branches: [main]

jobs:
  ui-test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v3

      - name: Setup Node.js
        uses: actions/setup-node@v3
        with:
          node-version: '18'

      - name: Install dependencies
        run: npm ci

      - name: Start backend server
        run: |
          cd crm-backend
          pip install -r requirements.txt
          uvicorn app.main:app --port 8089 &
          sleep 5

      - name: Start frontend dev server
        run: npm run dev &
        sleep 10

      - name: Run Playwright tests
        run: npx playwright test

      - name: Upload test results
        uses: actions/upload-artifact@v3
        if: always()
        with:
          name: playwright-report
          path: playwright-report/

  api-test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v3

      - name: Setup Python
        uses: actions/setup-python@v3
        with:
          python-version: '3.11'

      - name: Run pytest
        run: |
          cd crm-backend
          pip install -r requirements-test.txt
          pytest tests/ -v --junitxml=result.xml

      - name: Publish test results
        uses: EnricoMi/publish-unit-test-result-action@v2
        if: always()
        with:
          files: crm-backend/result.xml
```

---

## 七、测试执行时间表

### 7.1 测试阶段规划

| 阶段 | 内容 | 预估时长 | 产出物 |
|------|------|---------|--------|
| **第1天** | 环境准备 + 冒烟测试 | 4小时 | 环境就绪报告 |
| **第2天** | 核心业务流程测试（场景A/B/C） | 8小时 | 业务流测试报告 |
| **第3天** | 权限测试 + 异常场景测试 | 8小时 | 权限/异常报告 |
| **第4天** | 性能测试 + 兼容性测试 | 8小时 | 性能测试报告 |
| **第5天** | 回归测试 + 缺陷验证 | 8小时 | 最终测试报告 |
| **总计** | - | **36小时** | 完整测试包 |

### 7.2 每日测试执行Checklist

#### Day 1: 环境准备与冒烟测试 ☐
```
□ 启动后端服务（端口8089）
□ 启动前端服务（端口8081）
□ 验证数据库连接正常
□ 准备测试数据（如需要）
□ 执行冒烟测试（Top 10核心页面快速验证）
□ 录制冒烟测试视频/截图
□ 输出: 环境就绪确认单
```

#### Day 2: 核心业务流程测试 ☐
```
上午 (4h):
□ 执行场景A: 销售全周期流程（3次迭代）
□ 录制操作视频
□ 记录每个步骤的响应时间
□ 收集控制台错误日志

下午 (4h):
□ 执行场景B: 客户生命周期管理
□ 执行场景C: 售后工单处理
□ 执行场景D: 系统管理（如用admin账号）
□ 整理发现的缺陷清单
□ 输出: 业务流程测试报告
```

#### Day 3: 权限与异常测试 ☐
```
上午 (4h):
□ 准备7种角色的测试账号
□ 逐个角色登录并截图记录菜单
□ 执行数据权限隔离测试（T2）
□ 执行操作权限粒度测试（T3）

下午 (4h):
□ 执行网络异常测试（E1）
□ 执行并发冲突测试（E2）
□ 执行越权访问测试（E3）
□ 执行安全漏洞扫描（E5）
□ 输出: 权限测试报告 + 安全扫描报告
```

#### Day 4: 性能与兼容性测试 ☐
```
上午 (4h):
□ 执行单用户性能基线测试
□ 记录所有页面的加载时间
□ 记录所有API的响应时间
□ 识别慢接口（>2秒）

下午 (4h):
□ 多分辨率响应式测试（6种设备）
□ 多浏览器兼容性测试（Chrome/Firefox/Edge）
□ 大数据量压力测试（E4）
□ 移动端基本功能验证（如有）
□ 输出: 性能测试报告 + 兼容性报告
```

#### Day 5: 回归测试与收尾 ☐
```
上午 (4h):
□ 验证Day 2-4发现的缺陷是否已修复
□ 回归测试核心业务流程（场景A）
□ 补充测试遗漏的边界条件

下午 (4h):
□ 汇总所有测试数据
□ 生成最终测试报告（使用6.1模板）
□ 编写测试总结PPT
□ 组织测试评审会议
□ 输出: 最终测试报告 + 上线建议书
```

---

## 八、测试自动化脚本示例

### 8.1 Playwright主测试脚本框架

```javascript
// tests/crm-e2e.spec.js
const { test, expect } = require('@playwright/test');

test.describe('CRM系统E2E测试', () => {

  test.beforeEach(async ({ page }) => {
    // 登录
    await page.goto('http://localhost:8081/login');
    await page.fill('input[type="text"]', 'admin');
    await page.fill('input[type="password"]', 'admin123');
    await page.click('button[type="submit"]');
    await page.waitForURL('**/dashboard');
  });

  test('场景A: 销售全周期流程', async ({ page }) => {
    console.log('=== 开始销售全周期测试 ===');
    const startTime = Date.now();

    // Step 1: 工作台
    await testStep(page, '查看工作台', async () => {
      await page.click('text=工作台');
      await page.waitForLoadState('networkidle');
      await screenshot(page, '01_dashboard');
      await checkConsoleErrors(page);
    });

    // Step 2: 线索管理
    await testStep(page, '处理线索', async () => {
      await navigateToMenu(page, '线索管理');
      await page.waitForSelector('.el-table', { timeout: 5000 });
      const rowCount = await page.locator('.el-table__row').count();
      console.log(`当前线索数: ${rowCount}`);
      await screenshot(page, '02_lead_list');
    });

    // Step 3: 转化为商机（如果有线索的话）
    if (rowCount > 0) {
      await testStep(page, '线索转商机', async () => {
        await page.locator('.el-table__row').first().click();
        await page.click('text=转化为商机');
        await page.waitForSelector('.el-dialog', { timeout: 3000 });
        // 填写商机信息...
        await page.click('text=保存');
        await expect(page.locator('.el-message--success')).toBeVisible();
      });
    }

    // ... 更多步骤

    const duration = ((Date.now() - startTime) / 1000).toFixed(1);
    console.log(`=== 测试完成，总耗时: ${duration}秒 ===`);
  });

  // 辅助函数
  async function testStep(page, name, action) {
    console.log(`\n📝 ${name}`);
    const stepStart = Date.now();
    try {
      await action();
      const stepTime = ((Date.now() - stepStart) / 1000).toFixed(1);
      console.log(`   ✅ 通过 (${stepTime}s)`);
    } catch (error) {
      console.log(`   ❌ 失败: ${error.message}`);
      await screenshot(page, `error_${name}`);
      throw error;
    }
  }

  async function checkConsoleErrors(page) {
    const errors = [];
    page.on('console', msg => {
      if (msg.type() === 'error') {
        errors.push(msg.text());
      }
    });
    if (errors.length > 0) {
      console.warn(`   ⚠️ 控制台错误 (${errors.length}个):`);
      errors.forEach(e => console.warn(`      - ${e}`));
    }
  }

  async function screenshot(page, name) {
    await page.screenshot({
      path: `test-results/screenshots/${name}_${Date.now()}.png`,
      fullPage: true
    });
  }
});
```

### 8.2 性能数据收集脚本

```javascript
// tests/performance-collector.js
const puppeteer = require('puppeteer');

const pagesToTest = [
  { name: '登录页', url: 'http://localhost:8081/login' },
  { name: '工作台', url: 'http://localhost:8081/dashboard' },
  { name: '客户列表', url: 'http://localhost:8081/customer/list' },
  { name: '线索列表', url: 'http://localhost:8081/lead/list' },
  { name: '商机看板', url: 'http://localhost:8081/opportunity/kanban' },
];

(async () => {
  const browser = await puppeteer.launch();
  const results = [];

  for (const pageConfig of pagesToTest) {
    const page = await browser.newPage();

    // 收集性能指标
    const metrics = await page.evaluate(() => {
      return new Promise((resolve) => {
        const observer = new PerformanceObserver((list) => {
          const entries = list.getEntries();
          resolve({
            fcp: entries.find(e => e.name === 'first-contentful-paint')?.startTime,
            lcp: entries.find(e => e.entryType === 'largest-contentful-paint')?.startTime,
            fid: entries.find(e => e.name === 'first-input')?.processingStart,
            cls: entries.find(e => e.entryType === 'layout-shift')?.value,
          });
        });
        observer.observe({ entryTypes: ['paint', 'largest-contentful-paint', 'first-input', 'layout-shift'] });
      });
    });

    // 开始导航计时
    const navStart = Date.now();
    await page.goto(pageConfig.url, { waitUntil: 'networkidle0' });
    const loadTime = Date.now() - navStart;

    results.push({
      page: pageConfig.name,
      loadTime: `${loadTime}ms`,
      fcp: metrics.fcp ? `${Math.round(metrics.fcp)}ms` : 'N/A',
      lcp: metrics.lcp ? `${Math.round(metrics.lcp)}ms` : 'N/A',
      cls: metrics.cls ? metrics.cls.toFixed(3) : 'N/A',
    });

    await page.close();
  }

  // 输出结果表格
  console.table(results);

  // 保存到CSV
  const csv = [
    ['页面', '加载时间', 'FCP', 'LCP', 'CLS'],
    ...results.map(r => [r.page, r.loadTime, r.fcp, r.lcp, r.cls])
  ].map(row => row.join(',')).join('\n');

  require('fs').writeFileSync('performance-results.csv', csv);
  console.log('\n性能数据已保存到 performance-results.csv');

  await browser.close();
})();
```

### 8.3 权限测试自动化脚本

```javascript
// tests/permission-test.js
const roles = [
  { username: 'admin', password: 'admin123', expectedMenus: 35 },
  { username: 'sales', password: 'sales123', expectedMenus: 18 },
  { username: 'svc', password: 'svc123', expectedMenus: 12 },
  { username: 'viewer', password: 'viewer123', expectedMenus: 8 },
];

for (const role of roles) {
  test(`${role.username}角色权限验证`, async ({ page }) => {
    // 登录
    await page.goto('/login');
    await login(page, role.username, role.password);

    // 统计可见菜单数量
    const menuItems = await page.locator('.el-menu-item').count();
    console.log(`${role.username}: 可见菜单数=${menuItems}, 期望=${role.expectedMenus}`);

    // 验证菜单数量
    expect(menuItems).toBe(role.expectedMenus);

    // 尝试访问无权限页面
    const response = await page.request.get('/system/user');
    if (role.username !== 'admin') {
      expect(response.status()).toBe(403);
    }

    // 截图留存
    await page.screenshot({ path: `permission_${role.username}.png`, fullPage: true });
  });
}
```

---

## 九、风险评估与应对策略

### 9.1 可能遇到的风险

| 风险类别 | 风险描述 | 发生概率 | 影响程度 | 应对措施 |
|---------|---------|---------|---------|---------|
| 环境风险 | 测试环境不稳定 | 中 | 高 | 提前1天搭建，准备虚拟机快照 |
| 数据风险 | 测试数据不足或不真实 | 高 | 中 | 准备数据生成脚本，使用脱敏生产数据 |
| 时间风险 | 测试时间不足 | 中 | 高 | 优先保证P0用例，降低P2用例覆盖率 |
| 人员风险 | 测试人员技能不足 | 低 | 中 | 提供详细操作手册，结对编程 |
| 工具风险 | 自动化脚本维护成本高 | 中 | 低 | 先手动执行，稳定后再自动化 |
| 依赖风险 | 第三方服务不可用（短信/邮件） | 低 | 中 | Mock外部服务，标记为已知问题 |

### 9.2 上线决策标准

#### ✅ 可以上线的情况
- P0致命缺陷 = 0
- P1严重缺陷 ≤ 2个（且有规避方案）
- 核心业务流程100%通过
- 权限控制验证通过
- 无安全漏洞
- 性能指标达标率 ≥ 90%

#### ⚠️ 有条件上线的情况
- P0致命缺陷 = 0
- P1严重缺陷 3-5个（均有规避方案）
- 核心业务流程通过率 ≥ 95%
- 非核心功能可后续迭代完善

#### ❌ 不能上线的情况
- P0致命缺陷 > 0
- 存在数据丢失或安全漏洞风险
- 核心业务流程无法走通
- 性能严重不达标（用户无法忍受）

---

## 十、附录

### 附录A: 测试账号清单
| 账号 | 密码 | 角色 | 用途 |
|------|------|------|------|
| admin | admin123 | 超级管理员 | 全功能测试 |
| manager | mgr123 | 销售经理 | 管理功能测试 |
| sales | sales123 | 销售人员 | 销售流程测试 |
| customer_mgr | cm123 | 客户经理 | 客户维护测试 |
| service | svc123 | 客服人员 | 售后功能测试 |
| implementer | impl123 | 实施工程师 | 交付功能测试 |
| viewer | viewer123 | 只读用户 | 权限验证测试 |

### 附录B: 常用快捷键和操作技巧
- `F12`: 打开开发者工具
- `Ctrl+Shift+C`: 元素选择器
- `Ctrl+Shift+Network`: 网络面板（可模拟弱网）
- `Console`面板: 查看JavaScript错误
- `Application`面板: 查看LocalStorage/Cookie
- `Lighthouse`: Chrome内置性能审计工具

### 附录C: 测试数据准备SQL
```sql
-- 插入测试客户数据
INSERT INTO customer (name, contact, phone, email, owner_id) VALUES
('测试客户A', '张三', '13800000001', 'zhangsan@test.com', 1),
('测试客户B', '李四', '13800000002', 'lisi@test.com', 2),
('测试客户C', '王五', '13800000003', 'wangwu@test.com', 3);

-- 插入测试线索数据
INSERT INTO lead (company, contact, phone, source, status, owner_id) VALUES
('测试公司A', '赵六', '13800000004', '线上推广', 'new', 2),
('测试公司B', '钱七', '13800000005', '展会', 'new', 2),
('测试公司C', '孙八', '13800000006', '老客户介绍', 'contacted', 2);
```

### 附录D: 参考资源
- Playwright官方文档: https://playwright.dev/
- Element Plus组件库: https://element-plus.org/
- FastAPI最佳实践: https://fastapi.tiangolo.com/
- Web性能优化指南: https://web.dev/performance/
- OWASP Top 10安全风险: https://owasp.org/www-project-top-ten/

---

## 📌 最后说明

本测试方案基于CRM系统v2.6.0版本设计，涵盖了：
- ✅ **4大真实业务场景**（销售全周期、客户管理、售后服务、系统管理）
- ✅ **50+关键功能点**的操作流程验证
- ✅ **5类边界条件和异常场景**测试
- ✅ **7种用户角色**的权限矩阵验证
- ✅ **完整的性能指标体系**和基准线
- ✅ **标准化的问题跟踪流程**和报告模板

**预计总测试工作量**: 5个工作日（1人）或 2-3天（2人并行）

**建议**: 先执行Day 1-2的核心流程测试，快速发现重大问题，再决定是否继续深入测试。

---

*文档版本: v1.0*
*创建时间: 2026-05-12*
*适用系统: CRM客户关系管理系统 v2.6.0+
