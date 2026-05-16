***

name: "crm-ui-tester"
description: "Automatically tests all CRM frontend pages and operations by visiting every route, clicking buttons, filling forms, and auto-fixing errors. Invoke when user asks to test UI, check pages, verify functionality, or find bugs."
---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------

# CRM UI 自动测试器

## 功能说明

自动遍历CRM系统所有前端页面，模拟用户操作，检测报错并自动修复。

## 测试策略

### 第一阶段：登录验证

1. 访问 <http://localhost:3000/login>
2. 输入用户名 admin，密码 admin123
3. 点击登录，等待跳转到工作台
4. 验证登录成功（检查是否跳转到 /dashboard）

### 第二阶段：菜单遍历

按以下顺序逐个访问每个菜单页面：

**客户模块**

- /customer (我的客户)
- /sea (公海客户)
- /map (客户地图)
- /customer-lifecycle (客户生命周期)
- /customer-report (客户统计)

**销售模块**

- /lead (线索管理)
- /opportunity (商机管理)
- /opportunity-kanban (商机看板)
- /quotation (报价管理)

**合同模块**

- /contract (合同管理)
- /delivery (交付管理)

**售后模块**

- /follow-up (客户回访)
- /renewal (续费管理)
- /ticket (工单管理)
- /renewal-alert (续费预警)
- /task (任务管理)
- /schedule (日程中心)

**产品模块**

- /product (产品信息)
- /product-category (分类管理)
- /inventory (库存管理)

**知识库**

- /knowledge (知识库)

**审批模块**

- /approval (审批列表)
- /approval-workflow-config (流程设计)

**统计模块**

- /performance (业绩统计)
- /sales-ranking (业绩排行)
- /commission-rule (提成规则)
- /cost-profit (成本利润)
- /analytics (报表分析)

**系统模块**

- /excel (导入导出)
- /backup (备份恢复)
- /workflow-config (智能配置)
- /system-config (系统配置)
- /code-rule (编码规则)
- /user-management (用户管理)
- /system/roles (角色管理)
- /system/permissions (权限管理)
- /system/targets (目标管理)
- /system-log (系统日志)

### 第三阶段：页面操作测试

每个页面执行以下操作：

1. 检查页面是否正常加载（无空白、无报错）
2. 检查列表数据是否正常显示
3. 点击「新增」按钮，测试表单弹窗
4. 检查表单字段是否正常
5. 测试搜索/筛选功能
6. 测试分页功能

### 第四阶段：错误处理

发现错误时：

1. 截图记录错误
2. 查看浏览器控制台日志（console.error/warn）
3. 查看终端后端日志
4. 分析错误原因
5. 自动修复：
   - API路径错误 → 修正前端请求路径
   - 参数类型错误 → 修改参数格式
   - 组件渲染错误 → 修复Vue模板
   - 路由缺失 → 添加后端路由

### 第五阶段：生成报告

输出完整测试报告：

- 测试通过的页面列表
- 测试失败的页面列表及原因
- 已修复的问题列表
- 仍需手动处理的问题列表

## 执行方式

使用 Playwright MCP 工具执行测试：

1. playwright\_navigate 访问每个页面
2. playwright\_screenshot 截图记录
3. playwright\_console\_logs 检查控制台错误
4. playwright\_click 测试按钮点击
5. playwright\_fill 测试表单输入
6. playwright\_get/post/put/delete 测试API调用

## 注意事项

- 每个页面停留2秒等待加载
- 弹窗操作后需关闭弹窗
- 测试完一个模块再测下一个
- 遇到阻塞性错误时记录并跳过该页面
- 修复代码后需重新测试该页面

