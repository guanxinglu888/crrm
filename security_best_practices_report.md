# CRM系统安全最佳实践审计报告

**审计日期**: 2026-05-10  
**审计范围**: CRM系统后端 (Python/FastAPI) + 前端 (Vue.js)  
**审计标准**: OWASP安全最佳实践 + FastAPI/Vue.js安全规范

---

## 执行摘要

本次安全审计针对CRM客户关系管理系统进行了全面的安全评估。审计发现了 **3个严重问题**、**4个高危问题**、**5个中危问题** 和 **2个低危问题**。最关键的问题包括：敏感凭据暴露、调试模式默认开启、CORS配置不安全等。建议立即修复严重和高危问题以降低安全风险。

---

## 发现的问题

### 🔴 严重 (Critical)

#### C-001: .env 文件包含明文敏感凭据

**规则ID**: FASTAPI-DEPLOY-002 / VUE-SECRETS-001  
**严重程度**: Critical  
**位置**: [crm-backend/.env](file:///d:/ys/crrm/crm-backend/.env)

**证据**:
```env
DB_PASSWORD=6vp28EtUeX9Mo9Y7NoeoMg
SECRET_KEY=u09IJkRKtrv1SzQzYp9J2-J8q0G8-lLsGF7ZvIR6a8E
```

**影响**: 
- 数据库密码和JWT密钥以明文形式存储
- 如果该文件被提交到版本控制系统或泄露，攻击者可以：
  - 直接访问数据库
  - 伪造任意用户的JWT令牌
  - 完全接管系统

**修复建议**:
1. 立即将 `.env` 添加到 `.gitignore`
2. 使用环境变量或密钥管理服务（如AWS Secrets Manager、HashiCorp Vault）
3. 轮换所有已暴露的密钥和密码
4. 为不同环境（开发/测试/生产）使用不同的密钥

---

#### C-002: DEBUG 模式默认开启

**规则ID**: FASTAPI-DEPLOY-002  
**严重程度**: Critical  
**位置**: [app/core/config.py:10](file:///d:/ys/crrm/crm-backend/app/core/config.py#L10)

**证据**:
```python
DEBUG: bool = True
```

**影响**:
- 生产环境中启用DEBUG模式会：
  - 泄露详细的堆栈跟踪信息
  - 暴露系统内部配置
  - 帮助攻击者了解系统架构
  - 可能暴露数据库查询、变量值等敏感信息

**修复建议**:
```python
DEBUG: bool = False  # 生产环境必须为False
```
或在环境变量中控制：
```python
import os
DEBUG: bool = os.getenv("DEBUG", "False").lower() == "true"
```

---

#### C-003: CORS 配置不安全 - 通配符源 + 凭据

**规则ID**: FASTAPI-CORS-001  
**严重程度**: Critical  
**位置**: [app/main.py:67-73](file:///d:/ys/crrm/crm-backend/app/main.py#L67-L73)

**证据**:
```python
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.ALLOWED_HOSTS,  # ["*"]
    allow_credentials=True,  # ⚠️ 危险组合
    allow_methods=["*"],
    allow_headers=["*"],
)
```

**影响**:
- `allow_origins=["*"]` + `allow_credentials=True` 是**极度危险**的组合
- 允许任何网站在用户浏览器中发送带凭据的请求
- 容易导致CSRF攻击和数据窃取
- 浏览器可能会拒绝此配置，导致功能异常

**修复建议**:
```python
# 生产环境配置
app.add_middleware(
    CORSMiddleware,
    allow_origins=[  # 明确指定允许的域名
        "https://yourdomain.com",
        "https://www.yourdomain.com"
    ],
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "DELETE"],
    allow_headers=["Authorization", "Content-Type"],
)
```

---

### 🟠 高危 (High)

#### H-001: OpenAPI 文档端点在生产环境暴露

**规则ID**: FASTAPI-OPENAPI-001  
**严重程度**: High  
**位置**: [app/main.py:61-63](file:///d:/ys/crrm/crm-backend/app/main.py#L61-L63)

**证据**:
```python
app = FastAPI(
    ...
    docs_url="/docs",
    redoc_url="/redoc",
    ...
)
```

**影响**:
- `/docs`、`/redoc` 和 `/openapi.json` 端点始终可用
- 暴露完整的API文档给未授权用户
- 攻击者可以利用这些信息：
  - 了解所有API端点
  - 分析请求/响应格式
  - 寻找潜在的安全漏洞
  - 自动化攻击

**修复建议**:
```python
import os

app = FastAPI(
    ...
    docs_url="/docs" if settings.DEBUG else None,  # 仅开发环境
    redoc_url="/redoc" if settings.DEBUG else None,  # 仅开发环境
    openapi_url="/openapi.json" if settings.DEBUG else None,
)
```

---

#### H-002: 命令注入风险 - 使用 shell=True

**规则ID**: FASTAPI-INJECT-002  
**严重程度**: High  
**位置**: [app/services/backup_service.py:97-103](file:///d:/ys/crrm/crm-backend/app/services/backup_service.py#L97-L103), [194-195](file:///d:/ys/crrm/crm-backend/app/services/backup_service.py#L194-L195), [281-282](file:///d:/ys/crrm/crm-backend/app/services/backup_service.py#L281-L282)

**证据**:
```python
cmd = (
    f'mysqldump -h{self.DB_CONFIG["host"]} '
    f'-P{self.DB_CONFIG["port"]} '
    f'-u{self.DB_CONFIG["user"]} '
    f'-p\'{self.DB_CONFIG["password"]}\' '  # ⚠️ 密码注入点
    ...
)
result = subprocess.run(cmd, shell=True, ...)
```

**影响**:
- 使用 `shell=True` + 字符串格式化构建命令
- 虽然当前参数来自配置文件，但：
  - 如果配置被篡改，可导致命令注入
  - 密码中包含特殊字符时可能导致命令执行异常
  - 不符合安全编码最佳实践

**修复建议**:
```python
import subprocess

# 使用列表形式，避免shell=True
cmd = [
    'mysqldump',
    f'-h{self.DB_CONFIG["host"]}',
    f'-P{self.DB_CONFIG["port"]}',
    f'-u{self.DB_CONFIG["user"]}',
    f'-p{self.DB_CONFIG["password"]}',
    self.DB_CONFIG["database"],
    '--single-transaction',
]
result = subprocess.run(cmd, capture_output=True, text=True)
```

---

#### H-003: Token 存储在 localStorage (XSS风险)

**规则ID**: VUE-AUTH-001  
**严重程度**: High  
**位置**: 
- [src/api/request.js:14](file:///d:/ys/crrm/crm-frontend/src/api/request.js#L14)
- [src/store/user.js:6,10,15,21-22](file:///d:/ys/crrm/crm-frontend/src/store/user.js#L6-L22)

**证据**:
```javascript
// request.js
const token = localStorage.getItem('token')

// user.js
const token = ref(localStorage.getItem('token') || '')
localStorage.setItem('token', newToken)
localStorage.removeItem('token')
```

**影响**:
- localStorage 容易受到XSS攻击
- 如果应用存在任何XSS漏洞，攻击者可以：
  - 窃取用户的JWT Token
  - 冒充用户身份
  - 访问所有用户数据
- Token长期存储在客户端，无法主动失效

**修复建议**:

**方案1 (推荐): 使用HttpOnly Cookie**
```python
# 后端 - 设置HttpOnly Cookie
from fastapi.response import JSONResponse

response = JSONResponse({"access_token": token})
response.set_cookie(
    key="access_token",
    value=token,
    httponly=True,      # JS无法访问
    secure=True,       # 仅HTTPS传输
    samesite="lax"     # CSRF保护
)
return response
```

**方案2: 内存存储 + 短期Token**
```javascript
// 使用内存变量存储（页面刷新需重新登录）
let token = null

function setToken(newToken) {
    token = newToken
    // 不存储到localStorage
}
```

---

#### H-004: ALLOWED_HOSTS 配置过于宽松

**规则ID**: FASTAPI-HOST-001  
**严重程度**: High  
**位置**: [app/core/config.py:26](file:///d:/ys/crrm/crm-backend/app/core/config.py#L26)

**证据**:
```python
ALLOWED_HOSTS: list[str] = ["*"]
```

**影响**:
- 接受来自任何Host头的请求
- 容易受到Host头注入攻击
- 可用于密码重置投毒、缓存投毒等攻击
- 在反向代理后面时尤其危险

**修复建议**:
```python
ALLOWED_HOSTS: list[str] = [
    "localhost",
    "127.0.0.1",
    "yourdomain.com",      # 生产域名
    "www.yourdomain.com",
    "api.yourdomain.com"
]

# 并添加TrustedHostMiddleware
from starlette.middleware.trustedhost import TrustedHostMiddleware
app.add_middleware(TrustedHostMiddleware, allowed_hosts=settings.ALLOWED_HOSTS)
```

---

### 🟡 中危 (Medium)

#### M-001: 缺少安全响应头

**规则ID**: FASTAPI-HEADERS-001 / VUE-HEADERS-001  
**严重程度**: Medium  
**位置**: [app/main.py](file:///d:/ys/crrm/crm-backend/app/main.py)

**影响**:
- 缺少以下重要安全头：
  - `X-Content-Type-Options: nosniff` - 防止MIME嗅探
  - `X-Frame-Options: DENY` - 防止点击劫持
  - `Content-Security-Policy` - 防止XSS
  - `Referrer-Policy` - 控制Referer头泄露
  - `Permissions-Policy` - 限制浏览器功能

**修复建议**:
```python
from starlette.middleware.base import BaseHTTPMiddleware

class SecurityHeadersMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request, call_next):
        response = await call_next(request)
        response.headers["X-Content-Type-Options"] = "nosniff"
        response.headers["X-Frame-Options"] = "DENY"
        response.headers["X-XSS-Protection"] = "1; mode=block"
        response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
        response.headers["Permissions-Policy"] = "camera=(), microphone=(), geolocation=()"
        return response

app.add_middleware(SecurityHeadersMiddleware)
```

---

#### M-002: JWT Token 有效期过长

**规则ID**: FASTAPI-AUTH-004  
**严重程度**: Medium  
**位置**: [.env:8](file:///d:/ys/crrm/crm-backend/.env#L8)

**证据**:
```env
ACCESS_TOKEN_EXPIRE_MINUTES=1440  # 24小时
```

**影响**:
- Token有效期24小时过长
- 如果Token被盗，攻击者有很长时间窗口滥用
- 无法及时撤销已泄露的Token

**修复建议**:
```env
# 短期Access Token (15-30分钟)
ACCESS_TOKEN_EXPIRE_MINUTES=30

# 可选：实现Refresh Token机制
REFRESH_TOKEN_EXPIRE_DAYS=7
```

---

#### M-003: 文件上传缺少大小限制

**规则ID**: FASTAPI-UPLOAD-001 / FASTAPI-LIMITS-001  
**严重程度**: Medium  
**位置**: [app/api/v1/excel_import.py:48-59](file:///d:/ys/crrm/crm-backend/app/api/v1/excel_import.py#L48-L59)

**证据**:
```python
@router.post("/import/sea-customers")
async def import_sea_customers_from_excel(
    file: UploadFile = File(...),
    ...
):
    content = await file.read()  # ⚠️ 无大小限制
```

**影响**:
- 攻击者可以上传超大文件
- 导致服务器内存耗尽（DoS攻击）
- 长时间占用服务器资源

**修复建议**:
```python
from fastapi import UploadFile, File, HTTPException

MAX_FILE_SIZE = 10 * 1024 * 1024  # 10MB

@router.post("/import/sea-customers")
async def import_sea_customers_from_excel(
    file: UploadFile = File(...),
    ...
):
    # 验证文件大小
    content = await file.read()
    if len(content) > MAX_FILE_SIZE:
        raise HTTPException(status_code=400, detail="文件大小超过限制(10MB)")
    
    # 或者使用中间件全局限制
```

---

#### M-004: 数据库默认凭据不安全

**规则ID**: General Security  
**严重程度**: Medium  
**位置**: [app/core/config.py:14-17](file:///d:/ys/crrm/crm-backend/app/core/config.py#L14-L17)

**证据**:
```python
DB_USER: str = "root"
DB_PASSWORD: str = ""  # 空密码！
DB_NAME: str = "crm_system"
```

**影响**:
- 默认使用root账户且密码为空
- 如果忘记配置.env文件，将使用不安全的默认值
- 生产环境使用root账户不符合最小权限原则

**修复建议**:
```python
# 移除默认值，强制从环境变量获取
import os

class Settings(BaseSettings):
    DB_USER: str  # 必须提供
    DB_PASSWORD: str  # 必须提供
    
    class Config:
        env_file = ".env"
        
    @validator('DB_PASSWORD')
    def validate_db_password(cls, v):
        if not v or v == '':
            raise ValueError('数据库密码不能为空')
        return v
```

---

#### M-005: 用户信息过度暴露

**规则ID**: FASTAPI-RESP-001  
**严重程度**: Medium  
**位置**: [app/api/v1/auth.py:57-63](file:///d:/ys/crrm/crm-backend/app/api/v1/auth.py#L57-L63)

**证据**:
```python
return {
    ...
    "data": {
        "access_token": access_token,
        "user": {
            "id": user.id,
            "username": user.username,
            "real_name": user.real_name,
            "role": user.role,          # ⚠️ 暴露角色信息
            "avatar": user.avatar       # ⚠️ 可能包含路径信息
        }
    }
}
```

**影响**:
- 登录响应暴露了不必要的用户信息
- 角色信息可能被用于权限提升攻击
- 不符合最小信息披露原则

**修复建议**:
```python
# 创建专用的响应模型
class LoginResponse(BaseModel):
    access_token: str
    token_type: str
    user_id: int
    username: str

return LoginResponse(
    access_token=access_token,
    token_type="bearer",
    user_id=user.id,
    username=user.username
)
```

---

### 🟢 低危 (Low)

#### L-001: 缺少请求速率限制

**规则ID**: FASTAPI-LIMITS-001  
**严重程度**: Low  
**位置**: 全局

**影响**:
- 没有速率限制机制
- 容易受到暴力破解攻击（登录接口）
- 可能遭受DoS攻击

**修复建议**:
```python
# 使用 slowapi 或类似库
from slowapi import Limiter
from slowapi.util import get_remote_address

limiter = Limiter(key_func=get_remote_address)
app.state.limiter = limiter

@router.post("/login")
@limiter.limit("5/minute")  # 每分钟最多5次登录尝试
async def login(request: Request, ...):
    ...
```

---

#### L-002: 错误信息过于详细

**规则ID**: FASTAPI-DEPLOY-002  
**严重程度**: Low  
**位置**: 多处API端点

**证据**:
```python
except Exception as e:
    raise HTTPException(status_code=500, detail=f"导入失败: {str(e)}")
```

**影响**:
- 将内部异常信息返回给客户端
- 可能暴露：
  - 文件系统路径
  - 数据库结构
  - 库版本信息
  - 堆栈跟踪

**修复建议**:
```python
import logging

logger = logging.getLogger(__name__)

except Exception as e:
    logger.error(f"导入失败: {str(e)}", exc_info=True)
    raise HTTPException(status_code=500, detail="内部服务器错误")
```

---

## 安全评分

| 类别 | 得分 | 说明 |
|------|------|------|
| 认证与授权 | 6/10 | JWT实现基本正确，但Token管理需要改进 |
| 输入验证 | 7/10 | 使用Pydantic进行验证，但缺少文件大小限制 |
| 数据保护 | 4/10 | 敏感信息处理不当，DEBUG模式开启 |
| 配置安全 | 3/10 | CORS、Host配置不安全，默认凭据问题 |
| 前端安全 | 5/10 | Token存储方式不安全 |
| **总体评分** | **5/10** | **需要立即关注安全问题** |

---

## 优先修复建议

### 🚨 立即修复 (24小时内)

1. **将 .env 从版本控制中移除** (C-001)
2. **关闭生产环境DEBUG模式** (C-002)
3. **修复CORS配置** (C-003)

### ⚠️ 尽快修复 (1周内)

4. **禁用或保护OpenAPI文档端点** (H-001)
5. **修复命令注入风险** (H-002)
6. **配置ALLOWED_HOSTS** (H-004)

### 📅 计划修复 (1个月内)

7. **改进Token存储机制** (H-003)
8. **添加安全响应头** (M-001)
9. **缩短Token有效期** (M-002)
10. **添加文件上传限制** (M-003)
11. **修复默认凭据问题** (M-004)
12. **优化错误信息处理** (L-002)

### 🔄 持续改进

13. **实现速率限制** (L-001)
14. **定期依赖更新和安全扫描**
15. **建立安全开发生命周期(SDLC)**

---

## 正面发现 ✅

尽管存在上述问题，CRM系统在一些安全方面做得不错：

1. **✅ 密码哈希**: 使用bcrypt进行密码哈希，符合最佳实践 ([security.py:16-20](file:///d:/ys/crrm/crm-backend/app/core/security.py#L16-L20))
2. **✅ JWT实现**: 使用python-jose库，算法白名单正确 ([security.py:27,32](file:///d:/ys/crrm/crm-backend/app/core/security.py#L27-L32))
3. **✅ ORM使用**: 使用SQLAlchemy ORM，有效防止SQL注入
4. **✅ 认证依赖**: 使用FastAPI的Depends机制统一认证
5. **✅ 权限控制**: 实现了基于角色的访问控制 (admin/sales_manager/sales)

---

## 技术栈安全状态

### 后端 (Python/FastAPI)
- **框架版本**: 需要确认FastAPI/Starlette/Uvicorn版本
- **依赖安全**: 需要运行 `pip audit` 检查已知CVE
- **数据库**: MySQL - 需要确保使用参数化查询（已通过ORM实现）

### 前端 (Vue.js 3)
- **构建工具**: Vite - 需要确保生产构建配置正确
- **UI框架**: Element Plus - 保持更新
- **HTTP客户端**: Axios - 已实现拦截器

---

## 附录：检查清单

### 已检查项目 ✅
- [x] 认证机制 (JWT/密码)
- [x] 授权控制 (RBAC)
- [x] 输入验证 (Pydantic)
- [x] SQL注入防护 (ORM)
- [x] CORS配置
- [x] 文件上传处理
- [x] 错误处理
- [x] 日志记录
- [x] 配置管理
- [x] 前端Token存储

### 待补充检查 ⏳
- [ ] HTTPS/TLS配置（需要在部署层面确认）
- [ ] WAF/Web应用防火墙配置
- [ ] 数据库访问控制（用户权限）
- [ ] 备份加密（备份文件应加密存储）
- [ ] 审计日志完整性
- [ ] 会话管理（如果使用Cookie）

---

## 参考资料

- [OWASP Top 10](https://owasp.org/www-project-top-ten/)
- [FastAPI安全最佳实践](https://fastapi.tiangolo.com/tutorial/security/)
- [Vue.js安全指南](https://vuejs.org/guide/best-practices/security)
- [ASVS (Application Security Verification Standard)](https://owasp.org/www-project-application-security-verification-standard/)

---

**报告生成时间**: 2026-05-10  
**审计工具**: Security Best Practices Skill (AI辅助)  
**下次审计建议**: 修复关键问题后进行复查

---

> ⚠️ **重要提示**: 本报告基于代码静态分析生成，建议结合动态测试（DAST）和渗透测试进行更全面的安全评估。
