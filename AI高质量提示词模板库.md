# CRM项目高质量提示词模板库

## 使用说明
本文档提供CRM项目中各类代码的标准化提示词模板。使用时只需替换方括号中的内容即可。

---

## 第一部分：API开发模板

### 模板1：标准CRUD API

```markdown
请帮我创建 [模块名称] 管理API，文件路径：[路径]

## 技术栈
- 框架：FastAPI
- ORM：SQLAlchemy 2.0  
- 验证：Pydantic v2
- 认证：JWT (Depends(get_current_user))

## 数据模型
字段定义：
[field1]: [类型] [约束] - [说明]
[field2]: [类型] [约束] - [说明]

示例：
- id: int, 主键自增
- name: str(50), 必填, 客户名称
- phone: str(20), 可选, 手机号

## API端点要求

### 1. 列表查询 GET /api/[module]/list
请求参数：
- page: int, 默认1, 页码
- page_size: int, 默认20, 最大100, 每页数量
- [search_field]: str, 可选, 关键词搜索
- [filter_field]: str, 可选, 筛选条件

返回数据结构：
{
  "code": 200,
  "data": {
    "list": [...],
    "total": 100,
    "page": 1,
    "page_size": 20
  },
  "message": "查询成功"
}

### 2. 详情查询 GET /api/[module]/{id}
返回数据结构：
{
  "code": 200,
  "data": {
    "id": 1,
    "name": "xxx",
    ...
  },
  "message": "查询成功"
}

### 3. 创建数据 POST /api/[module]/
请求体：{[field1], [field2], ...}
验证规则：
- [field1]: 必填，最长50字符
- [field2]: 邮箱格式验证
- [field3]: 手机号格式验证

### 4. 更新数据 PUT /api/[module]/{id}
请求体：{[field1], [field2], ...}
只允许更新提供的字段

### 5. 删除数据 DELETE /api/[module]/{id}
软删除：设置deleted_at时间戳
禁止硬删除

## 业务规则
1. [业务规则1]
2. [业务规则2]

## 错误处理
| 错误情况 | HTTP状态码 | code | message |
|---------|-----------|------|---------|
| 参数验证失败 | 400 | 400 | [具体原因] |
| 资源不存在 | 404 | 404 | [模块名]不存在 |
| 无权限访问 | 403 | 403 | 无权限访问此资源 |
| 服务器错误 | 500 | 500 | 服务器内部错误 |

## 代码规范
1. 使用 async def 函数
2. 数据库会话：db: Session = Depends(get_db)
3. 当前用户：current_user: dict = Depends(get_current_user)
4. 日志记录：logger.info(f"操作描述: {参数}")
5. 响应封装：统一使用项目中的 ResponseModel

## 验收标准
- [ ] 所有端点正确返回JSON格式
- [ ] 分页参数正确处理
- [ ] 必填字段验证通过
- [ ] 权限验证生效
- [ ] 错误情况正确返回对应状态码
```

---

### 模板2：带统计功能的API

```markdown
在标准CRUD模板基础上，添加统计功能：

### 6. 统计接口 GET /api/[module]/stats
返回数据结构：
{
  "code": 200,
  "data": {
    "total_count": 100,      // 总数
    "today_count": 5,       // 今日新增
    "week_count": 25,        // 本周新增
    "month_count": 80,       // 本月新增
    "status_distribution": {  // 状态分布
      "active": 60,
      "inactive": 40
    }
  }
}

统计口径：
- 今日：当天0点至当前时间
- 本周：本周一0点至当前时间
- 本月：本月1日0点至当前时间
```

---

### 模板3：带流程审批的API

```markdown
在标准CRUD模板基础上，添加审批流程：

## 审批流程状态
- draft: 草稿（创建者可见，可编辑）
- pending: 待审批（审批人可见）
- approved: 已通过（所有人可见）
- rejected: 已拒绝（创建者可见，可编辑）
- cancelled: 已取消（所有人可见）

## 审批接口

### 提交审批 POST /api/[module]/{id}/submit
前置条件：
- 状态必须为 draft
- 必须填写所有必填字段

### 审批 POST /api/[module]/{id}/approve
请求体：{approved: bool, comment: str}
- approved=true: 状态变为 approved
- approved=false: 状态变为 rejected

### 审批记录 GET /api/[module]/{id}/history
返回所有审批历史记录

## 状态流转规则
1. draft → pending (提交审批)
2. pending → approved/rejected (审批结果)
3. rejected → draft (创建者修改后重新提交)
4. 任何状态 → cancelled (取消)
```

---

## 第二部分：前端组件模板

### 模板4：标准列表页组件

```markdown
请帮我创建 [模块名] 列表页组件，文件路径：[路径]

## 技术栈
- Vue 3 Composition API
- TypeScript
- Element Plus UI
- 项目request实例调用API

## 功能需求

### 1. 搜索区域
搜索字段：
- keyword: 输入框，placeholder="搜索关键词"
- [filter1]: 下拉选择，选项来源于API
- dateRange: 日期范围选择器

布局：flex布局，一行展示，搜索按钮在右侧

### 2. 数据表格
列定义：
- {prop: 'name', label: '名称', width: 150, fixed: 'left'}
- {prop: 'phone', label: '电话', width: 120}
- {prop: 'email', label: '邮箱', width: 180}
- {prop: 'status', label: '状态', width: 100, slot: 'status'}
- {prop: 'created_at', label: '创建时间', width: 160}
- {prop: 'actions', label: '操作', width: 200, fixed: 'right', slot: 'actions'}

交互：
- 单选/多选支持
- 行点击查看详情
- 排序支持

### 3. 分页组件
- el-pagination
- background
- layout="total, prev, pager, next"
- page-sizes: [10, 20, 50, 100]

### 4. 操作按钮区
按钮权限：[基于用户角色的按钮显示控制]
- 新增按钮：点击打开新建对话框
- 导出按钮：导出Excel
- 批量操作：批量删除、批量分配等

### 5. 新建/编辑对话框
表单字段：
- [field1]: el-input, 必填, maxlength=50
- [field2]: el-input, 必填, type="textarea"
- [field3]: el-select, 必填, options来源于API
- [field4]: el-date-picker, 日期选择
- [field5]: el-input-number, 数字输入

对话框宽度：600px
表单验证：符合Element Plus规则

### 6. 详情对话框
- 使用 el-drawer
- 宽度：800px
- 显示所有字段（只读）
- 包含操作按钮

## API调用
```typescript
// 列表查询
request.get('/api/[module]/list', { params: {...} })

// 创建
request.post('/api/[module]/', {...})

// 更新  
request.put('/api/[module]/{id}', {...})

// 删除
request.delete('/api/[module]/{id}')

// 详情
request.get('/api/[module]/{id}')
```

## 代码规范
1. 使用 <script setup lang="ts">
2. 所有函数使用 async/await
3. 错误使用 ElMessage.error() 提示
4. 成功使用 ElMessage.success() 提示
5. 加载状态使用 v-loading 指令
6. 表格使用 el-table，表格列使用 el-table-column

## 验收标准
- [ ] 页面加载时自动请求数据
- [ ] 搜索条件变化时自动刷新列表
- [ ] 分页切换时正确加载数据
- [ ] 新增/编辑表单验证生效
- [ ] 删除操作有二次确认
- [ ] 操作成功后刷新列表
- [ ] 网络错误有友好提示
- [ ] 加载中有loading状态
```

---

### 模板5：详情页组件

```markdown
请帮我创建 [模块名] 详情页组件，文件路径：[路径]

## 技术栈
- Vue 3 Composition API
- TypeScript
- Element Plus UI

## 功能需求

### 1. 基本信息区域
使用 el-descriptions 展示
分为左右两列布局

### 2. 关联信息Tab
使用 el-tabs 切换
- Tab1: [关联模块1]列表
- Tab2: [关联模块2]列表
- Tab3: 操作记录时间线

### 3. 操作日志区域
使用 el-timeline 展示
包含：操作人、操作时间、操作内容、变更详情

## 布局规范
- 使用 el-card 包裹
- 标题区域显示状态标签
- 操作按钮固定在底部

## API调用
```typescript
// 获取详情
request.get('/api/[module]/{id}')

// 获取关联数据
request.get('/api/[module]/{id}/[relation]')

// 获取操作日志
request.get('/api/[module]/{id}/logs')
```

---

## 第三部分：测试用例模板

### 模板6：API测试用例

```markdown
为 [模块名] API编写测试用例：

## 测试用例设计

### 功能测试

#### TC001: 创建[模块]
前置条件：无
测试步骤：
1. 调用 POST /api/[module]/
2. 传入有效参数
预期结果：
- 返回 code=200
- data包含新创建的id
- 数据库中存在对应记录

#### TC002: 创建时必填字段为空
前置条件：无
测试步骤：
1. 调用 POST /api/[module]/
2. 不传入必填字段
预期结果：
- 返回 code=400
- message提示具体验证错误

#### TC003: 查询列表（分页）
前置条件：存在多条数据
测试步骤：
1. 调用 GET /api/[module]/list?page=1&page_size=10
预期结果：
- 返回10条数据
- total大于等于10
- page正确

#### TC004: 关键词搜索
前置条件：存在匹配数据
测试步骤：
1. 调用 GET /api/[module]/list?keyword=xxx
预期结果：
- 只返回匹配的数据
- 其他数据不出现

### 边界测试

#### TC005: page_size超出最大值
前置条件：无
测试步骤：
1. 调用 GET /api/[module]/list?page_size=200
预期结果：
- 自动限制为最大值（如100）
- 正常返回数据

#### TC006: 分页越界
前置条件：只有20条数据
测试步骤：
1. 调用 GET /api/[module]/list?page=100
预期结果：
- 返回空列表
- 不报错

### 异常测试

#### TC007: 资源不存在
前置条件：无
测试步骤：
1. 调用 GET /api/[module]/999999
预期结果：
- 返回 code=404
- message提示不存在

#### TC008: 未授权访问
前置条件：无token
测试步骤：
1. 不携带Authorization头
2. 调用任意接口
预期结果：
- 返回 code=401
- message提示未登录

#### TC009: 无权限访问
前置条件：普通用户token
测试步骤：
1. 使用普通用户token
2. 访问管理员接口
预期结果：
- 返回 code=403
- message提示无权限
```

---

## 第四部分：使用示例

### 示例1：创建客户API

```markdown
请帮我创建客户管理API，文件路径：app/api/v1/customer.py

## 技术栈
- FastAPI + SQLAlchemy 2.0 + Pydantic v2

## 数据模型字段
- id: int, 主键自增
- name: str(50), 必填, 客户姓名
- phone: str(20), 可选, 手机号
- email: str(100), 可选, 邮箱
- company: str(100), 必填, 公司名称
- industry: str(50), 可选, 所属行业
- owner_id: int, 外键关联User, 负责人
- source: str(20), 可选, 来源（线上/线下/转介绍）
- status: str(20), 状态（潜在/正式/流失）
- created_at: datetime, 创建时间
- updated_at: datetime, 更新时间

## API端点要求

### GET /api/customer/list
支持搜索：name、phone、company
支持筛选：industry、status、owner_id
返回字段：id、name、phone、company、status、created_at、owner_name（关联查询）

### GET /api/customer/{id}
返回完整信息，包含：
- 负责人信息（id、name）
- 关联商机数量
- 关联合同数量
- 最近一次回访时间

### POST /api/customer/
必填验证：name、company
格式验证：phone为手机号、email为邮箱格式

### PUT /api/customer/{id}
部分更新，只更新提供的字段
禁止修改owner_id（需用专门的分配接口）

### DELETE /api/customer/{id}
软删除，设置deleted_at

## 业务规则
1. 创建客户时自动分配给当前用户为owner
2. 只有owner或管理员可以编辑客户
3. 被分配后发送通知消息

## 错误处理规范
| 情况 | code | message |
|-----|------|---------|
| 客户不存在 | 404 | 客户不存在或已删除 |
| 无权限 | 403 | 无权操作此客户 |
| 手机号格式错误 | 400 | 手机号格式不正确 |
| 邮箱格式错误 | 400 | 邮箱格式不正确 |

## 代码规范
- async def
- db: Session = Depends(get_db)
- current_user: dict = Depends(get_current_user)
- logger.info/logging
- 统一响应格式

## 验收标准
- [ ] CRUD功能完整
- [ ] 分页正确
- [ ] 搜索筛选有效
- [ ] 权限验证生效
- [ ] 关联查询正确
- [ ] 错误处理完善
```

### 示例2：创建客户列表页

```markdown
请帮我创建客户列表页组件，路径：src/views/customer/CustomerList.vue

## 技术栈
- Vue 3 Composition API
- TypeScript
- Element Plus UI

## 功能需求

### 搜索区域（el-row, :gutter=20）
- 关键词搜索：el-input, placeholder="姓名/电话/公司"
- 行业选择：el-select, 选项来自API /api/dict/industry
- 状态选择：el-select, 选项：潜在客户/正式客户/流失客户
- 日期范围：el-date-picker, type="daterange"
- 搜索按钮：el-button type="primary"
- 重置按钮：el-button

### 数据表格（el-table, :data="tableData", v-loading="loading"）
列定义：
1. 选择框：el-table-column type="selection", width="55"
2. 姓名：el-table-column prop="name", label="姓名", width="120"
3. 电话：el-table-column prop="phone", label="电话", width="130"
4. 公司：el-table-column prop="company", label="公司", min-width="180"
5. 行业：el-table-column prop="industry", label="行业", width="100"
6. 状态：el-table-column prop="status", label="状态", width="100"
   - 使用 el-tag, potential=info, formal=success, lost=danger
7. 负责人：el-table-column prop="owner_name", label="负责人", width="100"
8. 创建时间：el-table-column prop="created_at", label="创建时间", width="160"
9. 操作：el-table-column label="操作", width="180", fixed="right"
   - 查看按钮：el-button link type="primary" size="small"
   - 编辑按钮：el-button link type="primary" size="small"
   - 删除按钮：el-button link type="danger" size="small"

### 分页（el-pagination）
- background
- layout="total, sizes, prev, pager, next, jumper"
- :total="total"
- v-model:current-page="queryParams.page"
- v-model:page-size="queryParams.page_size"

### 操作按钮区（el-row, justify="space-between"）
左侧：
- 新增客户：el-button type="primary"
- 批量分配：el-button
- 批量删除：el-button type="danger"
右侧：
- 导出Excel：el-button
- 刷新：el-button (带图标)

### 新建/编辑对话框（el-dialog）
宽度：650px
表单字段（el-form, :model="form", :rules="rules"）：
1. 姓名：el-form-item label="客户姓名" prop="name"
   - el-input v-model="form.name" maxlength="50"
2. 性别：el-form-item label="性别" prop="gender"
   - el-radio-group v-model="form.gender"
   - 选项：男、女
3. 电话：el-form-item label="手机号码" prop="phone"
   - el-input v-model="form.phone"
4. 邮箱：el-form-item label="电子邮箱" prop="email"
   - el-input v-model="form.email"
5. 公司：el-form-item label="公司名称" prop="company"
   - el-input v-model="form.company" maxlength="100"
6. 行业：el-form-item label="所属行业" prop="industry"
   - el-select v-model="form.industry"
7. 来源：el-form-item label="客户来源" prop="source"
   - el-select v-model="form.source"
8. 备注：el-form-item label="备注" prop="remark"
   - el-input type="textarea" v-model="form.remark"

表单验证规则：
- name: [{required: true, message: '请输入客户姓名', trigger: 'blur'}]
- phone: [{pattern: /^1[3-9]\d{9}$/, message: '手机号格式不正确'}]
- email: [{type: 'email', message: '邮箱格式不正确'}]

对话框底部按钮：
- 取消：el-button @click="dialogVisible = false"
- 保存：el-button type="primary" @click="handleSubmit"

### 详情抽屉（el-drawer）
标题：[客户姓名] - 详情
宽度：700px
内容区域：
1. 基本信息（el-descriptions, :column="2", border）
2. 关联信息Tab（el-tabs）
   - Tab1: 商机列表（子表格）
   - Tab2: 合同列表（子表格）
   - Tab3: 回访记录（时间线）
3. 操作日志（el-timeline）

## API调用规范
```typescript
// 获取列表
const fetchList = async () => {
  const res = await request.get('/api/customer/list', { 
    params: queryParams.value 
  })
  tableData.value = res.data.list
  total.value = res.data.total
}

// 创建
const handleCreate = async () => {
  await request.post('/api/customer/', form.value)
  ElMessage.success('创建成功')
  fetchList()
}

// 更新
const handleUpdate = async () => {
  await request.put(`/api/customer/${form.value.id}`, form.value)
  ElMessage.success('更新成功')
  fetchList()
}

// 删除
const handleDelete = async (id: number) => {
  await ElMessageBox.confirm('确认删除此客户？', '提示', {type: 'warning'})
  await request.delete(`/api/customer/${id}`)
  ElMessage.success('删除成功')
  fetchList()
}
```

## 验收标准
- [ ] 页面加载自动获取数据
- [ ] 搜索条件变化自动刷新
- [ ] 分页切换正确
- [ ] 新建表单验证生效
- [ ] 编辑回显数据正确
- [ ] 删除确认有效
- [ ] 详情查看完整
- [ ] 加载状态正常
- [ ] 错误提示友好

---

## 附录：快速参考卡片

### API开发快速模板
```
技术栈：FastAPI + SQLAlchemy 2.0 + Pydantic v2
文件路径：[填写]
数据模型：[字段列表]
API端点：[5个标准端点]
验证规则：[具体规则]
业务规则：[业务逻辑]
错误处理：[错误码定义]
代码规范：async def, Depends(get_db), Depends(get_current_user)
```

### 前端组件快速模板
```
技术栈：Vue 3 + TypeScript + Element Plus
文件路径：[填写]
组件类型：[列表页/详情页/表单页]
API调用：[具体API路径]
功能点：[搜索/表格/分页/CRUD]
表单验证：[验证规则]
交互要求：[具体交互]
验收标准：[检查清单]
```
