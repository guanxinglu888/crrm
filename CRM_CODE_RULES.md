# CRM后端代码质量检测规则

## 一、FastAPI路由规则

### 1.1 路由顺序规则 ⚠️
```
问题：路由 `/{id}` 在 `/stats` 之前导致路径冲突
症状："stats" 被当作路径参数 {id}，返回 422 或 404

规则：
- 路由顺序：具体路径必须放在路径参数路由之前
- 示例：
  ✅ @router.get("/stats")      # 先匹配
  ✅ @router.get("/{customer_id}")  # 后匹配
  ❌ @router.get("/{customer_id}")  # 错误顺序
  ❌ @router.get("/stats")      # 永远不会被匹配
```

### 1.2 POST接口参数规则 ⚠️
```
问题：POST接口使用Query参数而不是JSON Body
症状：测试返回 422 "Field required"

规则：
- POST创建接口必须使用 JSON Body (Pydantic BaseModel)
- 禁止使用 Query 参数作为必填参数

✅ 正确示例：
```python
from pydantic import BaseModel

class TaskCreate(BaseModel):
    title: str
    content: Optional[str] = None

@router.post("/")
def create_task(task: TaskCreate):
    ...
```

❌ 错误示例：
```python
@router.post("/")
def create_task(title: str, content: str = None):  # Query参数
    ...
```
```

### 1.3 路由前缀注册规则 ⚠️
```
问题：API文件创建了但没有在 routers.py 中注册
症状：返回 404 Not Found

规则：
- 每个新的 API 模块必须在 app/api/v1/routers.py 中注册
- 注册格式：
  from .xxx import router as xxx_router
  router.include_router(xxx_router, prefix="/xxx", tags=["xxx"])
```

## 二、SQLAlchemy模型规则

### 2.1 Base继承规则 ⚠️
```
问题：模型只继承 BaseMixin 但没有继承 Base
症状：查询时报 ArgumentError: Column expression...expected

规则：
- 所有模型必须同时继承 BaseMixin 和 Base
- 格式：
  class SystemConfig(BaseMixin, Base):  # ✅ 正确
  class SystemConfig(BaseMixin):          # ❌ 缺少Base

❌ 错误：
class SystemConfig(BaseMixin):
    # 查询时报错：ArgumentError
```

### 2.2 字段类型一致性规则 ⚠️
```
问题：DateTime 与 date/datetime.date 混用
症状：类型比较错误或 TypeError

规则：
- 统一使用 DateTime 类型
- 或使用 func.date() 显式转换

✅ 正确：
query.filter(ContractPaymentPlan.plan_date >= start_dt)

❌ 错误：
query.filter(ContractPaymentPlan.plan_date >= start_dt.date())
```

### 2.3 NULL值保护规则 ⚠️
```
问题：数据库允许NULL但代码直接调用方法
症状：TypeError: 'NoneType' object has no attribute...

规则：
- 查询时添加 .isnot(None) 过滤
- 运行时有空值检查

✅ 正确：
query = query.filter(DeliveryPhase.plan_start_date.isnot(None))
if dp.plan_start_date:
    ...

❌ 错误：
# 直接使用可能导致 TypeError
start = datetime.combine(dp.plan_start_date, time.min)
```

### 2.4 外键类型匹配规则 ⚠️
```
问题：主表ID是 BIGINT UNSIGNED，外表用 BIGINT
症状：MySQL外键约束报错

规则：
- 外键类型必须与主键类型完全一致

✅ 正确：
# contract.id 是 BIGINT UNSIGNED
contract_id = Column(BigInt UNSIGNED, ForeignKey("contract.id"))

❌ 错误：
contract_id = Column(BigInteger, ForeignKey("contract.id"))  # 类型不匹配
```

## 三、数据库迁移规则

### 3.1 模型与数据库同步规则 ⚠️
```
问题：模型新增字段但没有同步到数据库
症状：Unknown column 'xxx' in 'field list'

规则：
- 修改模型后必须执行数据库迁移
- 方法1：手动执行 ALTER TABLE
- 方法2：使用 Alembic
  alembic revision --autogenerate -m "描述"
  alembic upgrade head
```

### 3.2 BaseMixin时间字段规则 ⚠️
```
问题：模型定义了 updated_at 但 BaseMixin 已有 update_time
症状：Duplicate column 或字段冲突

规则：
- BaseMixin 已提供 create_time, update_time
- 不要在模型中重复定义

❌ 错误：
class SystemConfig(BaseMixin, Base):
    updated_at = Column(DateTime, ...)  # 与 BaseMixin 冲突

✅ 正确：
class SystemConfig(BaseMixin, Base):
    # 使用继承的 update_time，不要重复定义
    pass
```

## 四、API返回格式规则

### 4.1 统一返回格式
```
规则：
- 所有API返回统一格式：{"code": 200, "message": "xxx", "data": {...}}
- 或使用 Pydantic Response Model
```

## 五、自动检测清单

### 开发前检查
- [ ] 新增API是否在routers.py注册？
- [ ] 路由顺序是否正确（具体路径在前）？
- [ ] POST接口是否使用JSON Body？

### 修改模型后检查
- [ ] 是否执行了数据库迁移？
- [ ] BaseMixin和Base是否都继承？
- [ ] 字段类型是否与数据库一致？

### 代码提交前检查
- [ ] 是否有未处理的NULL值？
- [ ] 外键类型是否匹配？
- [ ] 日期类型是否统一？

---

## 六、常见错误与解决方案

| 错误 | 原因 | 解决方案 |
|------|------|---------|
| 422 "Field required" | POST用Query参数 | 改为JSON Body |
| 404 Not Found | 路由未注册 | 在routers.py添加 |
| 500 Unknown column | 模型与DB不同步 | 执行ALTER TABLE |
| 500 ArgumentError | 缺少Base继承 | 添加Base继承 |
| TypeError NoneType | NULL值未处理 | 添加空值检查 |

---

最后更新：2026-05-09
