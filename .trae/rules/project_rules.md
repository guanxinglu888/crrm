# CRM 项目开发规则总纲

## 项目信息
- **项目名称**: CRM 客户关系管理系统
- **前端路径**: crm-frontend (Vue 3 + TypeScript + Element Plus)
- **后端路径**: crm-backend (FastAPI + SQLAlchemy)
- **数据库**: MySQL
- **语言**: 全程中文

---

## 零、端口号强制规则（最高优先级）

### 0.1 端口号配置
- **前端端口号**: **8081**（开发环境和生产环境统一）
- **后端端口号**: **8089**（所有环境统一）
- **移动端API端口**: **8089**（与后端保持一致）
- **严禁使用其他端口号**（包括但不限于3000、8000、8080等）

### 0.2 涉及文件
| 文件路径 | 配置项 | 端口 |
|---------|--------|------|
| crm-frontend/vite.config.js | server.port | 8081 |
| crm-frontend/vite.config.js | proxy.target | 8089 |
| crm-frontend/nginx.conf | proxy_pass | 8089 |
| CRM-Win2012-Deploy/start-backend.bat | waitress-serve --port | 8089 |
| CRM-Win2012-Deploy/start-frontend.bat | python -m http.server | 8081 |
| crm-backend/app/core/config.py | 后端默认端口 | 8089 |
| crm-mobile/.env | API_BASE_URL | 8089 |
| crm-mobile/src/config/api.js | API_BASE_URL | 8089 |

### 0.3 注意事项
- 新增任何配置文件时，必须遵循此端口号规则
- 启动脚本中的端口检查逻辑必须使用8081/8089
- 文档中的示例URL必须使用新端口

---

## 一、通用规则

### 1.0 功能开发三步走流程（最高优先级 - 必须遵守）

**🔴 熔断机制（强制执行）**：
- **修改代码前，必须先读取并回顾本规则文件**
- 收到任何涉及代码修改/新增的请求时，助手的第一条回复**必须以 `【阶段一】` 开头**
- 如果助手直接开始写代码（未经过评估和方案阶段），用户回复 **「违规」** 即可令其立即停止
- **无论改动多小**（哪怕只删一行、改一个字段），都必须走完三步流程

**核心理念**: 禁止直接动手写代码！所有功能开发必须严格遵循以下三个阶段：

#### 阶段一：需求评估（必须首先完成）
在接到任何新增/修改功能的需求后，**禁止直接开始编码**，必须先完成评估：

**评估内容清单**：
- [ ] **需求理解**: 明确要做什么？目标是什么？
- [ ] **影响范围分析**: 会影响哪些模块/页面/数据库表？
- [ ] **技术可行性**: 现有架构是否支持？是否需要引入新技术？
- [ ] **风险评估**: 可能出现什么问题？数据安全性？性能影响？
- [ ] **工作量估算**: 大概需要多长时间？复杂度如何？
- [ ] **依赖检查**: 是否依赖其他未完成的功能？

**输出物**: 向用户提供一份简洁的评估报告（包含上述要点）

#### 阶段二：方案设计（评估通过后）
获得用户确认后，才开始设计具体实施方案：

**方案内容**：
- [ ] **技术选型**: 使用什么技术方案？（前端组件、后端API、数据库设计等）
- [ ] **实现步骤**: 分解为具体的实施步骤
- [ ] **文件变更清单**: 需要修改/新建哪些文件？
- [ ] **接口设计**: API路径、请求参数、返回格式
- [ ] **数据模型**: 数据库表结构变化（如有）
- [ ] **测试策略**: 如何验证功能正确性？

**输出物**: 向用户提供详细的实施方案，并**等待用户明确同意**

#### 阶段三：实施开发（用户同意后才可开始）
只有在用户明确说"同意"、"可以开始"、"OK"等肯定回复后，才能开始写代码：

**实施要求**：
- 按照方案逐步实施，每完成一步进行验证
- 遵循项目现有的代码规范和最佳实践
- 实施过程中如发现方案需要调整，立即暂停并重新评估
- 完成后按照"五、开发自检流程"进行检查

**❌ 错误做法示例**：
```
用户: "帮我加个客户导出功能"
助手: （直接开始写代码）好的，我来实现...
✗ 违反规则！跳过了评估和方案阶段
```

**✅ 正确做法示例**：
```
用户: "帮我加个客户导出功能"
助手:
【阶段一 - 需求评估】
1. 需求理解：需要将客户数据导出为Excel/CSV格式
2. 影响范围：前端增加导出按钮，后端新增导出API
3. 技术可行性：可以使用openpyxl库处理Excel
4. 风险评估：大数据量导出可能影响性能，需分页或异步
5. 工作量：中等复杂度，预计2-3小时
6. 依赖检查：无特殊依赖

请确认是否继续进入方案设计阶段？

用户: "好的，继续"
助手:
【阶段二 - 方案设计】
1. 技术选型：
   - 后端：使用openpyxl生成Excel文件
   - 前端：使用el-button + download方式下载
2. 实施步骤：
   - 步骤1：后端新增 /customer/export 接口
   - 步骤2：前端客户列表页添加"导出"按钮
   - 步骤3：测试导出功能
3. 文件变更：
   - 新增：crm-backend/app/api/customer_export.py
   - 修改：crm-frontend/src/views/CustomerList.vue
4. 接口设计：
   - POST /customer/export
   - 参数：{ ids: [], fields: [], format: "xlsx" }
5. 测试策略：导出少量数据验证格式，大量数据测试性能

请确认此方案是否可以开始实施？

用户: "同意，开始吧"
助手:
【阶段三 - 实施开发】
好的，现在开始按方案实施...
（开始编写代码）
```

### 1.1 代码规范
- 所有修改要有日志记录
- 功能添加需同步更新开发文档、操作手册和日志
- 新增功能前必须检查现有开发文档，推演可能出现的问题
- 对话记录自动发送到印象笔记
- 修改/更新后检查乱码问题

### 1.2 构建规则
- 使用 Maven 打包时**不静默**（显示完整输出）

### 1.3 API路径规范（重要 - 高频错误）
**问题背景**: 前端 `request.js` 已配置 `baseURL: '/api'`，如果代码中再写 `/api/xxx` 会导致路径重复为 `/api/api/xxx`，返回404错误。此错误已多次出现，必须严格避免。

**强制规则**:
- 前端调用API时，**绝对禁止**以 `/api` 开头
- 正确: `request.get('/customer-field-config/list')` ✅
- 错误: `request.get('/api/customer-field-config/list')` ❌
- 错误: `request.post('/api/customer-field-config/reset')` ❌
- 错误: `request.put('/api/customer-field-config/' + id)` ❌

**后端路由前缀说明**:
- 后端API路由已统一添加 `/api` 前缀
- 例如后端定义 `@router.get("/list")`，实际路径为 `/api/customer-field-config/list`
- 前端只需写路由定义后的路径部分，即 `/customer-field-config/list`

**常见错误场景**:
```javascript
// ❌ 错误：路径重复，会变成 /api/api/customer-field-config/list
const res = await request.get('/api/customer-field-config/list')

// ❌ 错误：同样的问题
const res = await request.post('/api/customer-field-config/reset')

// ✅ 正确：只写路由部分
const res = await request.get('/customer-field-config/list')
const res = await request.post('/customer-field-config/reset')
const res = await request.put('/customer-field-config/' + row.id)
```

**自检清单（每次提交前必须检查）**:
- [ ] 搜索代码中所有 `request.` 调用
- [ ] 确认没有以 `/api/` 开头的路径
- [ ] 复制粘贴代码时，必须修改API路径
- [ ] 出现404错误时，首先检查路径是否重复
- [ ] 代码审查时重点检查API路径
- [ ] **API路径必须使用 kebab-case**（如 `customer-field-config`，不是 `customer_field_config`）

**批量检查命令**:
```bash
# 检查是否有以 /api/ 开头的API调用（应该在结果中为空）
grep -r "request\.(get|post|put|delete)('/api/" src/

# 检查是否使用正确的 kebab-case（推荐）
grep -r "request.get.*customer_field_config\|request.get.*sea_customer" src/
```

**后端命名规范交叉引用**:
- 后端API路径规范详见: **三、3.1 FastAPI 路由规范**
- 后端统一使用 **kebab-case** 命名（如 `/api/sea-customer`）
- 前端调用时去掉 `/api` 前缀（如 `request.get('/sea-customer/list')`）

---

## 二、前端 Vue 组件开发规范

### 2.1 模板 (Template) 规则
```vue
<!-- 标签闭合: 必须配对 -->
<div v-if="condition">...</div>        <!-- 正确 -->
<div v-if="condition">...</template>   <!-- 错误 -->

<!-- HTML标签: 不能有多余符号 -->
<el-button>按钮</el-button>            <!-- 正确 -->
<-el-button>按钮</el-button>           <!-- 错误 -->

<!-- 条件渲染: v-if/v-else 分离 -->
<div v-if="loading">加载中</div>
<div v-else>内容</div>                 <!-- 正确 -->

<!-- 字符串拼接: 禁止使用反引号模板字符串 -->
@click="$router.push('/customer/' + cust.id)">           <!-- 正确 -->
@click="$router.push(`/customer/${cust.id}`)">          <!-- 错误! -->
```

### 2.2 脚本 (Script) 规则
```vue
<!-- 必须声明 TypeScript 支持 -->
<script setup lang="ts">              <!-- 正确 -->
<script setup>                         <!-- 错误(使用TS类型语法时) -->

<!-- 函数定义: 禁止重复 -->
function handleClick() { ... }         <!-- 只能定义一次 -->
function handleClick() { ... }         <!-- 错误! 重复定义 -->

<!-- 类型注解示例 -->
const errorType = ref<'error' | 'warning'>('error')
const count = ref<number>(0)
```

### 2.3 导入顺序
```typescript
// 1. Vue 核心
import { ref, computed, onMounted } from 'vue'
import { useRouter } from 'vue-router'

// 2. 第三方库
import { ElMessage } from 'element-plus'
import { User, Setting } from '@element-plus/icons-vue'

// 3. 项目内部
import request from '@/api/request'
import { useUserStore } from '@/store/user'

// 4. 组件
import NotificationCenter from '@/components/common/NotificationCenter.vue'
```

### 2.4 组件结构模板
```vue
<template>
  <div class="component-name">
    <div v-if="loading">加载中...</div>
    <div v-else-if="error">{{ error }}</div>
    <div v-else>正常内容</div>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted } from 'vue'

const loading = ref(true)
const error = ref<string | null>(null)

async function loadData() { ... }

onMounted(() => { loadData() })
</script>

<style scoped>
.component-name { }
</style>
```

### 2.5 CSS 规则
```css
/* 括号必须成对 */
.card { background: #fff; }     /* 正确 */
.card { background: #fff; } }   /* 错误: 多余括号 */

/* 必须使用 scoped 避免全局污染 */
<style scoped>...</style>
```

---

## 三、后端 Python 开发规范

### 3.1 FastAPI 路由规范

#### 3.1.1 命名规范（强制执行）
**API路径必须统一使用 kebab-case（连字符分隔）**

```python
# ✅ 正确：使用 kebab-case
router = APIRouter(prefix="/api/sea-customer", tags=["公海客户"])
router = APIRouter(prefix="/api/follow-up", tags=["客户回访"])
router = APIRouter(prefix="/api/cost-profit", tags=["成本利润"])
router = APIRouter(prefix="/api/customer-field-config", tags=["字段配置"])

# ❌ 错误：使用下划线或混合命名
router = APIRouter(prefix="/api/sea_customer", tags=["公海客户"])      # 下划线
router = APIRouter(prefix="/api/followUp", tags=["客户回访"])          # 驼峰
```

#### 3.1.2 路由定义顺序（强制执行）
**精确路由必须放在通配路由 `/{id}` 之前**

```python
# ✅ 正确：精确路由在前
@router.get("/map")           # 精确路由 - 先匹配
@router.get("/lifecycle")      # 精确路由 - 先匹配
@router.get("/{customer_id}")  # 通配路由 - 后匹配

# ❌ 错误：通配路由在前，会导致 /map 被解析为 customer_id="map"
@router.get("/{customer_id}")  # 通配路由 - 先匹配
@router.get("/map")           # 精确路由 - 永远不会执行！
```

#### 3.1.3 根路径端点
```python
# 每个模块必须有根路径端点
@router.get("/", response_model=dict)      # 必须
@router.get("/list", response_model=dict)  # 列表端点
def get_list(...): ...
```

### 3.2 SQLAlchemy 模型规范
```python
# 关系定义: 使用 lambda 避免循环引用
ProductCategory.parent = relationship(
    "ProductCategory",
    remote_side=lambda: [ProductCategory.id],
    backref="children"
)
```

### 3.3 异步函数规范
```python
# async 函数内部调用必须 await
async def validate_file(file):
    content = await file.read()  # 正确
    content = file.read()        # 错误!
```

---

## 四、常见错误速查表

| 类别 | 错误 | 正确 |
|------|------|------|
| Vue模板 | `</template>` 闭合div | `</div>` |
| Vue脚本 | `<script setup>` 使用TS类型 | `<script setup lang="ts">` |
| Vue函数 | 同名函数定义2次 | 只定义1次 |
| HTML标签 | `<-el-tag>` | `<el-tag>` |
| Vue模板字符串 | `` ` `/path/${id}` `` | `'/' + id` |
| CSS | 多余的 `}` | 成对 `{}` |
| FastAPI | 缺少 `@router.get("/")` | 添加根路径 |
| SQLAlchemy | `remote_side=[id]` | `remote_side=lambda: [id]` |
| Python async | `await` 在非async函数内 | 函数加 `async` |

---

## 五、开发自检流程

### 5.1 前端组件开发
```
□ 复制组件结构模板
□ 检查 <script setup lang="ts">
□ 搜索确认函数名不重复
□ 检查 HTML 标签配对
□ 检查 CSS 括号成对
□ 保存后查看终端无红色错误
```

### 5.2 后端 API 开发
```
□ 添加 @router.get("/") 根路径
□ 检查 async/await 配对
□ 检查 SQLAlchemy 关系定义
□ 在 main.py 注册路由
□ 重启后端服务测试
```

### 5.3 功能发布前
```
□ 更新开发文档
□ 更新操作手册
□ 记录修改日志
□ 推演潜在问题
□ 发送到印象笔记
□ 检查乱码问题
```

---

## 六、错误排查规范（核心 - 必须遵守）

### 6.1 排查第一步：看日志，不猜原因
**铁律：修改代码前必须先看后端日志，禁止凭感觉改代码**

```
错误做法：
  看到422/500错误 → 直接改业务逻辑 → 改了不行 → 再改 → 反复试错

正确做法：
  看到错误 → 打开后端日志 → 分析响应时间/堆栈信息 → 定位根因 → 一次修复
```

### 6.2 通过响应时间判断错误类型（重要）

| 响应时间 | 日志特征 | 错误类型 | 排查方向 |
|---------|---------|---------|---------|
| **< 10ms** + ROLLBACK | 无业务日志输出 | **FastAPI 参数验证层**（422） | 检查参数定义、Query vs Body |
| **10-100ms** | 有 SQL / 业务日志 | **业务逻辑错误**（500） | 检查 SQL、数据、逻辑 |
| **> 100ms** | 有完整执行链路 | **超时/性能问题** | 检查查询效率、索引 |

**实战案例 - 报价单422错误（耗时3次才修好）**:
- 第1次：直接改 ORM → raw SQL → 仍然422 ❌（没看日志）
- 第2次：重启服务 → 仍然422 ❌（没看日志）
- 第3次：看日志发现响应5ms+ROLLBACK → 从未进入函数体 → 发现是参数类型问题 ✅

### 6.3 HTTP状态码快速定位

| 状态码 | 含义 | 常见原因 | 排查方法 |
|-------|------|---------|---------|
| **400** | 请求参数错误 | 缺少必填字段、格式不对 | 检查前端传参和后端校验 |
| **401** | 未登录/token过期 | token缺失或失效 | 检查请求头 Authorization |
| **404** | 路由不存在 | API路径重复 `/api/api/xxx` | 检查路径是否以 `/api` 开头 |
| **422** | 参数验证失败 | Query/Body混用、类型不匹配 | **先看日志确认是否进入函数体** |
| **500** | 服务器内部错误 | SQL异常、空指针、ORM映射失败 | **查看后端完整堆栈** |

### 6.4 FastAPI 参数绑定规则（高频错误）

```python
# 场景1: GET请求 - 使用 Query 参数（URL问号后面）
@router.get("/list")
def get_list(
    page: int = Query(1, ge=1),
    keyword: str = Query(default=""),
    db: Session = Depends(get_db)
):
    # 前端调用: request.get('/customer/list?page=1&keyword=xx')
    pass

# 场景2: POST请求 + JSON Body - 必须使用 Body()
@router.post("/create")
def create_data(
    data: dict = Body(...),          # 从请求体读取JSON
    db: Session = Depends(get_db)
):
    # 前端调用: request.post('/customer/create', { name: 'xx' })
    name = data.get("name")
    pass

# 场景3: POST请求 + 路径参数 + Body
@router.post("/{id}/to-opportunity")
def convert(
    customer_id: int,                # 路径参数
    data: dict = Body(default=None), # 请求体（可选）
    db: Session = Depends(get_db)
):
    pass

# ❌ 常见错误：POST接口用了Query参数，前端发JSON，永远收不到
def wrong_example(
    opportunity_id: int,             # 这是Query参数！前端POST JSON收不到！
    db: Session = Depends(get_db)
):
    pass
```

**自检清单**:
- [ ] POST/PUT/DELETE 传 JSON 数据 → 后端用 `Body()` 接收
- [ ] GET 请求传参 → 用 `Query()` 或直接声明
- [ ] 路径参数 `{id}` → 直接写在函数参数里
- [ ] 出现422时 → 先看日志确认是否进入函数体

### 6.5 大模型表必须使用 Raw SQL（AmbiguousColumnError）

**问题背景**: 当 SQLAlchemy 模型字段数超过约50个时，ORM 映射会失败，抛出 `AmbiguousColumnError`。本项目 Customer 模型有52个字段，已触发此问题。

**解决方案**: 对大模型全部使用 `text()` 原生SQL

```python
from sqlalchemy import text

# ❌ 错误：ORM查询大模型会报 AmbiguousColumnError
customer = db.query(Customer).filter(Customer.id == customer_id).first()

# ✅ 正确：使用原生SQL
result = db.execute(
    text("SELECT * FROM customer WHERE id = :id"),
    {"id": customer_id}
)
row = result.fetchone()
if row:
    customer = dict(row._mapping)

# ✅ INSERT 也必须用原生SQL，且要显式传入时间字段
insert_sql = text("""
    INTO opportunity (name, amount, ..., create_time, update_time)
    VALUES (:name, :amount, ..., :now, :now)
""")
db.execute(insert_sql, {
    "name": name,
    "amount": amount,
    "now": datetime.now()  # ORM的default=datetime.now对原生SQL无效！
})
db.commit()
```

**注意事项**:
- [ ] 原生 SQL INSERT 必须**显式传入 `create_time` 和 `update_time`**
- [ ] ORM 的 `Column(default=datetime.now)` 只在 ORM 层面生效，原生 SQL 不会自动填充
- [ ] 查询结果用 `dict(row._mapping)` 转为字典返回
- [ ] 已知大模型: Customer (52字段)，其他超过40字段的模型也建议用原生SQL

### 6.6 SQLAlchemy 模型与数据库结构不一致的修复方案

**问题背景**: SQLAlchemy 模型中定义的字段如果在数据库中不存在，会抛出 `Unknown column 'xxx' in 'field list'` 错误。

**解决方案**：

1. **查看后端日志确定缺失字段**：
   - 查看 `OperationalError` 异常信息，定位缺失的列名

2. **查看实际 API 使用的 SQL**：
   - 检查对应模块的 API 代码（如 `quotation.py`），看原生 SQL 使用了哪些字段

3. **修复模型**：
   - 只保留数据库中**实际存在**的字段
   - 使用 `@property` 装饰器提供兼容字段访问
   - 在 `to_dict()` 方法中返回兼容字段

```python
# ❌ 错误：模型中定义了数据库不存在的字段
class Quotation(BaseMixin, Base):
    __tablename__ = "quotation"
    customer_name = Column(String(200))  # 数据库中不存在！
    creator_name = Column(String(100))  # 数据库中不存在！

# ✅ 正确：只保留实际存在的字段，使用 @property 提供兼容
class Quotation(BaseMixin, Base):
    __tablename__ = "quotation"
    # 只保留数据库实际存在的字段
    quotation_no = Column(String(100))
    customer_id = Column(BigInteger)
    # ...

    # 使用 @property 提供兼容字段
    @property
    def customer_name(self):
        return ''  # 返回默认值
    
    @property
    def creator_name(self):
        return ''  # 返回默认值

    # 在 to_dict() 中也返回兼容字段
    def to_dict(self):
        result = {c.name: getattr(self, c.name) for c in self.__table__.columns}
        result['customer_name'] = ''
        result['creator_name'] = ''
        return result
```

**实战案例 - 2026-05-14 CustomerDetail 503错误**:
- 问题：`quotation` 表缺少 `customer_name`、`creator_name` 等字段
- 修复：移除这些字段，用 `@property` 提供兼容访问
- 文件：`crm-backend/app/models/__init__.py`

### 6.7 标准排查流程（每次遇到bug必按此流程）

```
第一步：复现问题
  □ 在浏览器操作，确认错误现象
  □ 记录完整的错误信息（状态码、提示文字）

第二步：查看后端日志
  □ 找到对应请求的日志行
  □ 看响应时间：<10ms 还是 >100ms？
  □ 看 SQL 输出：是否有 ROLLBACK？
  □ 看堆栈信息：具体哪一行报错？

第三步：定位根因
  □ <10ms + ROLLBACK → 参数验证问题（422）→ 检查参数绑定
  □ 有明确堆栈 → 业务逻辑问题（500）→ 检查SQL/代码
  □ 404 → 路径问题 → 检查 /api 重复

第四步：修复并验证
  □ 针对根因做一处修改（不要同时改多处）
  □ 重启后端服务
  □ 复现操作确认修复成功

第五步：记录经验（如果是有价值的坑）
  □ 更新本规则文件
  □ 记录到开发文档
```

---

## 七、中文提示词规范（新增）

### 7.1 通用原则
1. **表述清晰**：避免过于简略的提示，如"操作失败"应明确为"合同删除失败，请稍后重试"
2. **术语一致**：CRM核心术语必须统一，禁止混用
3. **信息完整**：错误提示应包含操作对象、失败原因、后续指引
4. **专业准确**：避免口语化表达，使用正式商务用语

### 7.2 CRM核心术语表（强制统一）

| 标准术语 | 禁止使用的变体 | 使用场景 |
|---------|--------------|---------|
| 客户 | 顾客、用户、买家 | 企业客户管理模块 |
| 线索 | 潜在客户、意向客户 | 售前线索管理模块 |
| 商机 | 销售机会、项目机会 | 商机跟进模块 |
| 报价单 | 报价、价格单 | 报价管理模块 |
| 合同 | 协议、订单 | 合同管理模块 |
| 回款 | 收款、到账 | 财务管理模块 |
| 跟进 | 回访、联系 | 客户互动记录 |
| 公海 | 公共池 | 未分配客户资源 |
| 转化 | 转换、变更 | 线索→客户流程 |
| 分配 | 指派、转交 | 资源归属变更 |

### 7.3 成功提示规范

**格式**：`{操作对象}{操作类型}成功`

| 场景 | 正确示例 | 错误示例 |
|------|---------|---------|
| 创建客户 | "客户创建成功" | "创建成功" |
| 更新线索 | "线索信息更新成功" | "更新成功" |
| 删除合同 | "合同删除成功" | "删除成功" |
| 转化线索 | "线索转化客户成功" | "转化成功" |
| 分配资源 | "成功分配5条线索" | "分配完成" |

### 7.4 错误提示规范

**格式**：`{操作对象}{操作类型}失败，{原因/建议}`

| 场景 | 正确示例 | 错误示例 |
|------|---------|---------|
| 通用加载 | "合同列表加载失败，请刷新页面重试" | "加载失败" |
| 网络错误 | "附件下载失败，请检查网络后重试" | "下载失败" |
| 数据错误 | "回款记录创建失败，请检查数据后重试" | "操作失败" |
| 权限错误 | "只有管理员和销售经理可以分配线索" | "权限不足" |
| 不存在 | "客户不存在，请检查ID是否正确" | "客户不存在" |

### 7.5 异常类默认消息规范

```python
# 后端异常类默认消息必须使用完整表述
class NotFoundException:
    message = "请求的资源不存在，请检查参数是否正确"

class UnauthorizedException:
    message = "未登录或登录状态已过期，请重新登录"

class DatabaseException:
    message = "数据库操作失败，请稍后重试或联系管理员"

class ValidationException:
    message = "数据验证失败，请检查输入内容是否符合要求"
```

### 7.6 前端ElMessage规范

```javascript
// 成功提示 - 必须指明操作对象
ElMessage.success('客户创建成功')
ElMessage.success('线索信息更新成功')

// 错误提示 - 必须包含操作对象和重试指引
ElMessage.error('合同列表加载失败，请刷新页面重试')
ElMessage.error('附件上传失败，请检查文件大小和格式后重试')

// 警告提示 - 必须说明原因
ElMessage.warning('请选择新合同期限或续签时长')
ElMessage.warning('已选择5条线索进行批量分配')

// 信息提示 - 必须清晰描述状态
ElMessage.info('已从商机自动填充基本信息')
ElMessage.info('已关闭自动刷新')
```

### 7.7 表单验证提示规范

```python
# 字段验证错误 - 格式："{字段名} {错误类型}"
"客户名称 为必填项，不能为空"
"合同金额 必须为数字，请检查输入内容"
"签订日期 日期格式不正确"

# 禁止使用引号包裹字段名（已修正）
# 错误：'"客户名称" 为必填项'
# 正确：'客户名称 为必填项'
```

### 7.8 批量操作提示规范

```python
# 批量操作结果 - 必须包含成功/失败数量
"批量转化完成，成功5条，失败2条"
"成功分配10条线索"
"已批量通过3项审批"

# 禁止使用模糊表述
# 错误："批量操作完成"
# 正确："批量转化完成，成功5条，失败2条"
```

### 7.9 自检清单

```
□ 成功提示是否包含操作对象？（如"客户创建成功"而非"创建成功"）
□ 错误提示是否包含失败原因和重试指引？
□ 术语是否与CRM核心术语表一致？
□ 异常类默认消息是否完整专业？
□ 字段验证提示是否使用正确格式（无引号包裹）？
□ 批量操作提示是否包含数量统计？
□ 提示信息中是否使用中文冒号（：）而非英文冒号（:）？
```

---

*最后更新: 2026-05-14 - 新增6.6「SQLAlchemy 模型与数据库结构不一致的修复方案」*
*最后更新: 2026-05-14 - 新增7.0「中文提示词规范」*
