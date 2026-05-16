# CRM客户关系管理系统 - 生产环境部署文档

## 📋 文档信息

| 项目 | 内容 |
|------|------|
| **系统名称** | CRM客户关系管理系统 |
| **版本号** | v2.6.0 |
| **文档版本** | v1.0 |
| **编写日期** | 2026-05-12 |
| **适用环境** | Windows Server 2012 R2 / Windows Server 2016+ |
| **最后更新** | 2026-05-12 |

---

## 📚 目录

1. [系统架构概述](#一系统架构概述)
2. [环境要求](#二环境要求)
3. [部署前准备](#三部署前准备)
4. [安装步骤](#四安装步骤)
5. [配置说明](#五配置说明)
6. [启动与停止](#六启动与停止)
7. [Nginx配置（可选）](#七nginx配置可选)
8. [安全加固建议](#八安全加固建议)
9. [性能优化建议](#九性能优化建议)
10. [监控与日志](#十监控与日志)
11. [备份与恢复](#十一备份与恢复)
12. [故障排查](#十二故障排查)
13. [附录](#十三附录)

---

## 一、系统架构概述

### 1.1 技术栈

```
┌─────────────────────────────────────────────────────┐
│                    用户浏览器                        │
│              (Chrome/Firefox/Edge)                  │
└──────────────────────┬──────────────────────────────┘
                       │ HTTP/HTTPS :8081 (或80)
                       ▼
┌─────────────────────────────────────────────────────┐
│              前端 Web 服务层                         │
│         Nginx (可选) / Python HTTP Server           │
│              Vue 3 + Element Plus                   │
│              端口: 8081 (或标准80端口)               │
└──────────────────────┬──────────────────────────────┘
                       │ API Proxy: /api/* → :8089
                       ▼
┌─────────────────────────────────────────────────────┐
│              后端 API 服务层                         │
│            FastAPI + SQLAlchemy                     │
│              端口: 8089                              │
│              Waitress (生产WSGI服务器)              │
└──────────────────────┬──────────────────────────────┘
                       │ MySQL Protocol :3306
                       ▼
┌─────────────────────────────────────────────────────┐
│                数据存储层                            │
│              MySQL 5.7+ / 8.0+                      │
│              数据库名: crm_system                   │
│              字符集: utf8mb4                         │
└─────────────────────────────────────────────────────┘
```

### 1.2 组件清单

| 组件 | 版本要求 | 用途 | 端口 |
|------|---------|------|------|
| **Python** | 3.9 - 3.11 | 后端运行环境 | - |
| **Node.js** | 18.x LTS | 前端构建（仅开发时需要） | - |
| **MySQL** | 5.7+ 或 8.0+ | 数据库 | 3306 |
| **Nginx** (可选) | 1.18+ | 反向代理/静态文件服务 | 80/443 |
| **Waitress** | 2.1+ | Python WSGI生产服务器 | 8089 |

### 1.3 目录结构

```
CRM-Win2012-Deploy/                    # 部署根目录
├── crm-backend/                      # 后端代码
│   ├── app/                          # 应用主程序
│   │   ├── api/v1/                   # API路由
│   │   ├── core/                    # 核心配置
│   │   ├── models/                  # 数据模型
│   │   ├── schemas/                 # Pydantic模式
│   │   ├── services/                # 业务逻辑
│   │   └── main.py                  # FastAPI入口
│   ├── alembic/                     # 数据库迁移
│   ├── .env                         # 环境配置 ⭐
│   └── requirements.txt             # Python依赖
│
├── crm-frontend/                    # 前端代码
│   ├── dist/                        # 编译产物 ⭐ 生产使用
│   │   ├── index.html               # 入口HTML
│   │   ├── assets/                  # JS/CSS资源
│   │   └── manifest.json            # PWA配置
│   ├── nginx.conf                   # Nginx配置文件
│   └── package.json                 # Node依赖
│
├── venv/                           # Python虚拟环境
│
├── backups/                        # 数据库备份目录
│   └── 20260512/                   # 按日期归档
│       └── crm_system_0700.sql
│
├── start-crm.bat                   # 一键启动脚本 ⭐
├── stop-crm.bat                    # 一键停止脚本
├── start-backend.bat               # 单独启动后端
├── start-frontend.bat              # 单独启动前端
├── init-database.bat               # 数据库初始化脚本
└── backup-db.bat                   # 数据库备份脚本
```

---

## 二、环境要求

### 2.1 硬件要求

#### 最低配置（< 50用户）

| 资源 | 最低要求 | 推荐配置 |
|------|---------|---------|
| **CPU** | 2核 | 4核 |
| **内存** | 4 GB RAM | 8 GB RAM |
| **硬盘** | 50 GB SSD | 100 GB SSD |
| **网络** | 10 Mbps | 100 Mbps |

#### 标准配置（50-200用户）

| 资源 | 最低要求 | 推荐配置 |
|------|---------|---------|
| **CPU** | 4核 | 8核 |
| **内存** | 8 GB RAM | 16 GB RAM |
| **硬盘** | 100 GB SSD | 256 GB SSD |
| **网络** | 100 Mbps | 1 Gbps |

#### 企业配置（200+用户）

| 资源 | 要求 | 说明 |
|------|------|------|
| **CPU** | 8核+ | 建议独立数据库服务器 |
| **内存** | 16 GB+ | 数据库单独分配8GB+ |
| **硬盘** | 500 GB SSD | RAID 10 推荐 |
| **网络** | 1 Gbps | 负载均衡器 |

### 2.2 软件要求

#### 操作系统

- ✅ **Windows Server 2012 R2** (主要目标平台)
- ✅ **Windows Server 2016 / 2019 / 2022**
- ✅ **Windows 10 / 11** (开发/测试环境)

> ⚠️ 不支持 Windows 7 / Windows Server 2008

#### 必需软件

| 软件 | 版本 | 用途 | 下载地址 |
|------|------|------|---------|
| **Python** | 3.9 - 3.11 | 后端运行时 | https://www.python.org/downloads/ |
| **MySQL** | 5.7+ 或 8.0+ | 数据库 | https://dev.mysql.com/downloads/ |
| **Node.js** (构建用) | 18.x LTS | 前端编译 | https://nodejs.org/ |
| **Nginx** (可选) | 1.18+ | 反向代理 | http://nginx.org/en/download.html |

#### 可选软件

| 软件 | 用途 | 是否必须 |
|------|------|---------|
| **Git** | 版本控制 | 开发环境推荐 |
| **VS Code** | 代码编辑 | 开发环境推荐 |
| **WinSW** | Windows服务包装器 | 生产环境推荐 |
| **Let's Encrypt** | HTTPS证书 | 公网部署推荐 |

---

## 三、部署前准备

### 3.1 获取部署包

#### 方式A：从Git仓库克隆（推荐）

```bash
# 克隆完整项目
git clone <your-repository-url> CRM-Win2012-Deploy
cd CRM-Win2012-Deploy

# 切换到稳定版本分支
git checkout release-v2.6.0
```

#### 方式B：下载发布包

1. 从版本控制系统导出ZIP包
2. 解压到目标目录：`D:\CRM` 或 `C:\CRM`

### 3.2 安装Python

```powershell
# 1. 下载Python 3.10或3.11
# 访问: https://www.python.org/downloads/
# 选择: Windows installer (64-bit)

# 2. 安装时务必勾选:
# ☑️ Add Python to PATH
# ☑️ Install pip

# 3. 验证安装
python --version    # 应显示: Python 3.10.x 或 3.11.x
pip --version       # 应显示: pip xx.x.x
```

### 3.3 安装MySQL

#### Windows安装MySQL：

```powershell
# 1. 下载MySQL Installer
# 访问: https://dev.mysql.com/downloads/installer/

# 2. 选择 "Server only" 安装类型

# 3. 配置选项:
# Type and Networking: Development Computer
# Authentication Method: Use Strong Password Encryption
# Root Password: 设置强密码 (记录下来!)

# 4. 完成安装后验证
mysql --version     # 应显示: mysql Ver 8.0.xx

# 5. 启动MySQL服务
net start mysql      # 或通过服务管理器启动
```

#### 创建CRM专用数据库：

```sql
-- 登录MySQL
mysql -u root -p

-- 创建数据库
CREATE DATABASE IF NOT EXISTS crm_system
CHARACTER SET utf8mb4
COLLATE utf8mb4_unicode_ci;

-- 验证
USE crm_system;
SHOW VARIABLES LIKE 'character_set_database';
-- 应显示: utf8mb4

-- 退出
EXIT;
```

### 3.4 构建前端（如果需要）

> ⚠️ **注意**: 如果您已经有 `crm-frontend/dist/` 目录且包含 `index.html`，可以跳过此步骤！

```bash
# 进入前端目录
cd CRM-Win2012-Deploy/crm-frontend

# 安装Node.js依赖
npm install

# 构建生产版本
npm run build

# 验证构建产物
ls dist/
# 应包含: index.html, assets/, manifest.json 等
```

---

## 四、安装步骤

### 4.1 快速部署（一键脚本）⭐推荐

适用于大多数场景，约 **10分钟** 完成。

#### Step 1: 准备目录和权限

```powershell
# 以管理员身份打开PowerShell
cd D:\CRM-Win2012-Deploy

# 检查目录结构
dir
# 应看到: crm-backend/, crm-frontend/, *.bat 文件
```

#### Step 2: 配置环境变量

```powershell
# 编辑后端配置文件
notepad crm-backend\.env
```

修改以下关键配置（根据您的实际环境）：

```ini
# ============================================
# 数据库配置 ⭐ 必须修改
# ============================================
DB_HOST=localhost          # 数据库地址（本机用localhost）
DB_PORT=3306               # MySQL端口
DB_USER=root               # 数据库用户名
DB_PASSWORD=你的MySQL密码   # ⭐ 改为实际的root密码
DB_NAME=crm_system         # 数据库名称（通常不改）

# ============================================
# 安全配置 ⭐ 生产环境必须修改
# ============================================
SECRET_KEY=生成一个随机长字符串_至少32位_用于JWT签名
DEBUG=false                # ⚠️ 生产环境必须设为false!
ENVIRONMENT=production     # 设为生产环境

# ============================================
# Token过期时间
# ============================================
ACCESS_TOKEN_EXPIRE_MINUTES=1440  # 24小时，可根据安全需求调整

# ============================================
# 允许的主机
# ============================================
ALLOWED_HOSTS_STR=*        # 生产环境建议限制为实际域名/IP
```

**生成安全的 SECRET_KEY：**

```python
# 在Python中执行
import secrets
print(secrets.token_urlsafe(64))
# 复制输出到 .env 的 SECRET_KEY
```

#### Step 3: 初始化数据库

双击运行或命令行执行：

```batch
init-database.bat
```

该脚本会自动：
1. ✅ 检查MySQL连接
2. ✅ 创建 `crm_system` 数据库
3. ✅ 执行数据库迁移（创建所有表）
4. ✅ 初始化管理员账号 `admin / admin123`
5. ✅ 验证数据完整性

**预期输出：**
```
✅ MySQL连接成功
✅ 数据库创建成功 (或已存在)
✅ 数据库迁移完成
✅ 管理员账号创建成功 (admin/admin123)
🎉 数据库初始化完成！
```

#### Step 4: 启动系统

```batch
start-crm.bat
```

该脚本会自动：
1. ✅ 检查端口占用（默认后端8089，前端8081）
2. ✅ 启动后端API服务
3. ✅ 启动前端Web服务
4. ✅ 打开浏览器访问系统

**访问地址：**
- 前端界面: http://localhost:8081
- 后端API: http://localhost:8089
- API文档: http://localhost:8089/docs

**默认登录账号：**
- 用户名: `admin`
- 密码: `admin123`

> ⚠️ **首次登录后请立即修改密码！**

---

### 4.2 手动分步部署（高级）

适用于需要自定义配置的场景。

#### Step 1: 创建Python虚拟环境

```powershell
cd D:\CRM-Win2012-Deploy

# 创建虚拟环境
python -m venv venv

# 激活虚拟环境
venv\Scripts\activate.bat

# 验证激活成功（提示符前应有(venv)）
which python
```

#### Step 2: 安装Python依赖

```powershell
# 使用国内镜像加速（推荐）
pip install -r crm-backend\requirements.txt -i https://pypi.tuna.tsinghua.edu.cn/simple

# 或者使用官方源
pip install -r crm-backend\requirements.txt
```

**关键依赖列表：**

```
fastapi>=0.104.0          # Web框架
uvicorn[standard]>=0.24.0 # ASGI服务器
waitress>=2.1.0           # WSGI生产服务器
sqlalchemy>=2.0.0         # ORM框架
pymysql>=1.1.0            # MySQL驱动
alembic>=1.13.0           # 数据库迁移工具
python-jose[cryptography]  # JWT认证
passlib[bcrypt]>=1.7.4     # 密码哈希
python-multipart>=0.0.6   # 文件上传支持
pydantic>=2.5.0            # 数据验证
python-dotenv>=1.0.0      # 环境变量管理
```

#### Step 3: 配置数据库连接

编辑 `crm-backend\.env`（参见4.1节的Step 2）

#### Step 4: 执行数据库迁移

```powershell
cd crm-backend

# 升级到最新数据库结构
alembic upgrade head

# 如果失败，尝试手动创建表
python -c "
from app.core.database import engine
from app.models.base import Base
Base.metadata.create_all(engine)
print('✅ 表结构创建成功')
"
```

#### Step 5: 初始化管理员账号

```powershell
cd crm-backend

python -c "
import sys
sys.path.insert(0, '.')
from app.core.database import SessionLocal
from app.models import User
from passlib.context import CryptContext

pwd_context = CryptContext(schemes=['bcrypt'], deprecated='auto')
db = SessionLocal()

try:
    existing = db.query(User).filter(User.username == 'admin').first()
    if not existing:
        admin_user = User(
            username='admin',
            email='admin@yourcompany.com',  # ⭐ 修改为实际邮箱
            hashed_password=pwd_context.hash('admin123'),
            is_active=True,
            is_superuser=True,
            full_name='系统管理员'
        )
        db.add(admin_user)
        db.commit()
        print('✅ 管理员账号创建成功')
    else:
        print('ℹ️ 管理员账号已存在')
except Exception as e:
    print(f'❌ 错误: {e}')
finally:
    db.close()
"
```

#### Step 6: 启动后端服务

```powershell
# 方式A: 使用Waitress（生产推荐）
cd D:\CRM-Win2012-Deploy
venv\Scripts\activate.bat
waitress-serve --host=0.0.0.0 --port=8089 --threads=4 app.main:app

# 方式B: 使用Uvicorn（开发调试用）
uvicorn app.main:app --host 0.0.0.0 --port 8089 --reload
```

**验证后端启动成功：**

```powershell
# 测试API健康检查
curl http://localhost:8089/api/health
# 应返回: {"status": "ok", ...}

# 或在浏览器访问
http://localhost:8089/docs  # Swagger API文档
```

#### Step 7: 启动前端服务

```powershell
# 方式A: Python HTTP Server（简单快速）
cd D:\CRM-Win2012-Deploy\crm-frontend\dist
python -m http.server 8081

# 方式B: Nginx（生产推荐，见第七章）
```

**验证前端启动成功：**

浏览器访问: http://localhost:8081  
应看到CRM登录页面。

---

## 五、配置说明

### 5.1 后端核心配置 (.env)

```ini
# ==================== 应用基础配置 ====================
APP_NAME=CRM客户关系管理系统
APP_VERSION=2.6.0

# 运行模式: development / production
ENVIRONMENT=production      # ⭐ 生产环境必须是production!

# 调试模式: false (生产环境关闭!)
DEBUG=false                 # ⚠️ true会泄露敏感信息!

# ==================== 数据库配置 ====================
DB_HOST=localhost           # 数据库主机地址
DB_PORT=3306                # MySQL端口
DB_USER=root                # 数据库用户名
DB_PASSWORD=你的密码         # ⭐ 强密码（至少12位，含大小写+数字+符号）
DB_NAME=crm_system          # 数据库名称

# 连接池配置
DB_POOL_SIZE=10             # 连接池大小（根据并发调整）
DB_MAX_OVERFLOW=20          # 最大溢出连接数
DB_POOL_RECYCLE=3600        # 连接回收时间（秒）

# ==================== 安全配置 ====================
# JWT密钥 ⭐⭐⭐ 必须修改为随机字符串!
SECRET_KEY=你的超长随机密钥_至少64位字符_包含特殊符号

# Token有效期（分钟）
ACCESS_TOKEN_EXPIRE_MINUTES=1440   # 24小时
REFRESH_TOKEN_EXPIRE_DAYS=30       # 30天

# CORS允许的来源（前端地址）
CORS_ORIGINS=http://localhost:8081,http://你的域名

# 允许的主机（* 表示允许所有，生产环境应限制）
ALLOWED_HOSTS_STR=*

# ==================== 文件上传配置 ====================
UPLOAD_MAX_SIZE=50MB        # 最大上传文件大小
UPLOAD_DIR=uploads/         # 上传文件存储目录
ALLOWED_EXTENSIONS=.jpg,.jpeg,.png,.gif,.pdf,.doc,.docx,.xls,.xlsx

# ==================== 日志配置 ====================
LOG_LEVEL=INFO              # DEBUG / INFO / WARNING / ERROR
LOG_FILE=logs/app.log      # 日志文件路径
LOG_MAX_SIZE=100MB          # 单个日志文件最大
LOG_BACKUP_COUNT=10         # 保留的日志文件数量

# ==================== 邮件配置（如需邮件通知） ====================
SMTP_HOST=smtp.example.com
SMTP_PORT=587
SMTP_USER=noreply@yourcompany.com
SMTP_PASSWORD=邮箱密码或应用专用密码
SMTP_FROM_NAME=CRM系统通知
SMTP_TLS=true

# ==================== 微信/钉钉集成（可选） ====================
WECHAT_APP_ID=
WECHAT_APP_SECRET=
DINGTALK_WEBHOOK=
```

### 5.2 前端配置（如需修改API地址）

如果前后端不在同一台机器，需要修改前端API地址：

**开发环境修改：**

```javascript
// crm-frontend/src/api/request.js
const BASE_URL = '/api'  // 相对路径（Nginx代理模式下）
// 或
const BASE_URL = 'http://后端IP:8089/api'  // 直接访问后端
```

**生产环境重新构建：**

```bash
cd crm-frontend
# 修改 .env.production 文件中的 VITE_API_BASE_URL
npm run build
```

---

## 六、启动与停止

### 6.1 一键操作脚本

#### 🚀 启动系统 (`start-crm.bat`)

```batch
@echo off
:: 双击此文件即可一键启动整个CRM系统
:: 会自动:
::   1. 检查端口占用
::   2. 启动后端API (8089)
::   3. 启动前端服务 (8081)
::   4. 打开浏览器

start-crm.bat
```

#### 🛑 停止系统 (`stop-crm.bat`)

```batch
@echo off
:: 双击此文件可停止所有CRM相关进程
:: 会自动查找并结束:
::   - Python后端进程
::   - Python前端HTTP服务进程

stop-crm.bat
```

### 6.2 分别启动（调试用）

#### 仅启动后端：

```batch
start-backend.bat
```

输出示例：
```
═════════════════════════════════════════════════
  🔧 CRM系统 - 后端API服务
═════════════════════════════════════════════════

启动后端API服务...
地址: http://localhost:8089
API文档: http://localhost:8089/docs

按 Ctrl+C 停止服务
```

#### 仅启动前端：

```batch
start-frontend.bat
```

输出示例：
```
═════════════════════════════════════════════════
  🌐 CRM系统 - 前端Web服务
═════════════════════════════════════════════════

启动前端Web服务...
地址: http://localhost:8081

按 Ctrl+C 停止服务
```

### 6.3 注册为Windows服务（生产推荐）

使用 **WinSW** 将CRM注册为Windows服务，实现开机自启。

#### 安装WinSW：

1. 下载 WinSW: https://github.com/winsw/winsw/releases
2. 重命名为 `winsw.exe` 放到部署根目录

#### 创建CRM后端服务配置 (`crm-backend-service.xml`)：

```xml
<service>
  <id>CrmBackend</id>
  <name>CRM Backend Service</name>
  <description>CRM系统后端API服务</description>

  <executable>venv\Scripts\python.exe</executable>
  <arguments>-m waitress-serve --host=0.0.0.0 --port=8089 --threads=4 app.main:app</arguments>

  <logpath>logs</logpath>
  <logmode>rotate</logmode>
  <startmode>Automatic</startmode>
  <onfailure action="restart" delay="10 sec"/>
</service>
```

#### 安装服务：

```batch
:: 安装CRM后端服务
winsw.exe install crm-backend-service.xml
net start CrmBackend

:: 验证服务状态
sc query CrmBackend
```

#### 卸载服务（如需）：

```batch
net stop CrmBackend
winsw.exe uninstall crm-backend-service.xml
```

---

## 七、Nginx配置（可选）

使用Nginx作为反向代理可以提供更好的性能和安全。

### 7.1 安装Nginx

Windows版Nginx下载：http://nginx.org/en/download.html

解压到：`C:\nginx` 或 `D:\nginx`

### 7.2 配置文件

将提供的 `nginx.conf` 复制到 Nginx 的 `conf` 目录：

```batch
copy CRM-Win2012-Deploy\crm-frontend\nginx.conf C:\nginx\conf\nginx.conf
```

**重要配置项说明：**

```nginx
server {
    listen 80;                          # 监听端口（改为80则可直接用域名访问）
    server_name your-domain.com;        # ⭐ 改为您的域名或IP

    root D:/CRM-Win2012-Deploy/crm-frontend/dist;  # ⭐ 前端dist目录绝对路径
    index index.html;

    # API代理到后端
    location /api/ {
        proxy_pass http://127.0.0.1:8089/;  # ⭐ 后端地址
        # ... 其他代理设置 ...
    }

    # SPA路由支持（重要!）
    location / {
        try_files $uri $uri/ /index.html;  # Vue Router History模式
    }
}
```

### 7.3 启动Nginx

```batch
# 进入Nginx目录
cd C:\nginx

# 测试配置语法是否正确
nginx -t

# 启动Nginx
start nginx

# 停止Nginx
nginx -s stop

# 重新加载配置（不中断服务）
nginx -s reload
```

### 7.4 配置HTTPS（推荐生产环境）

使用 Let's Encrypt 免费证书：

```nginx
# HTTP → HTTPS 重定向
server {
    listen 80;
    server_name your-domain.com;
    return 301 https://$host$request_uri;
}

# HTTPS配置
server {
    listen 443 ssl;
    server_name your-domain.com;

    ssl_certificate     C:/nginx/ssl/fullchain.pem;   # 证书路径
    ssl_certificate_key C:/nginx/ssl/privkey.pem;      # 私钥路径

    # SSL优化
    ssl_protocols TLSv1.2 TLSv1.3;
    ssl_ciphers HIGH:!aNULL:!MD5;

    # 其余配置同上...
}
```

---

## 八、安全加固建议

### 8.1 必须执行的安全措施 🔴

#### 1. 修改默认密码

```sql
-- 登录MySQL
mysql -u root -p crm_system

-- 修改admin密码（通过API或直接改数据库）
UPDATE users SET hashed_password='新哈希值' WHERE username='admin';
```

**或在系统中操作：**
1. 用 admin/admin123 登录
2. 进入「系统」→「用户管理」
3. 点击admin用户 → 修改密码

#### 2. 更换SECRET_KEY

```python
import secrets
print("新的SECRET_KEY:", secrets.token_urlsafe(64))
```

将生成的密钥写入 `.env` 的 `SECRET_KEY=` 行。

#### 3. 关闭DEBUG模式

确保 `.env` 中：
```ini
DEBUG=false
ENVIRONMENT=production
```

#### 4. 数据库权限最小化

```sql
-- 创建CRM专用数据库用户（不要用root！）
CREATE USER 'crm_user'@'localhost' IDENTIFIED BY '强密码!';
GRANT SELECT, INSERT, UPDATE, DELETE ON crm_system.* TO 'crm_user'@'localhost';
FLUSH PRIVILEGES;
```

然后更新 `.env`：
```ini
DB_USER=crm_user
DB_PASSWORD=强密码!
```

#### 5. 防火墙配置

只开放必要端口：

```powershell
# 以管理员身份运行PowerShell

# 开放Web访问端口（80/443/8081）
New-NetFirewallRule -DisplayName "CRM HTTP" -Direction Inbound -Protocol TCP -LocalPort 8081 -Action Allow

# 如果使用Nginx在80端口
New-NetFirewallRule -DisplayName "CRM Nginx" -Direction Inbound -Protocol TCP -LocalPort 80 -Action Allow

# 只允许内网访问后端API（更安全）
New-NetFirewallRule -DisplayName "CRM Backend" -Direction Inbound -Protocol TCP -LocalPort 8089 -Action Allow -RemoteAddress LocalSubnet
```

### 8.2 推荐的安全增强 🟡

#### 1. 定期备份数据库

```batch
# 手动备份
backup-db.bat

# 或添加到Windows计划任务（每天凌晨3点自动备份）
schtasks /create /tn "CRM Daily Backup" /tr "D:\CRM-Win2012-Deploy\backup-db.bat" /sc daily /st 03:00
```

#### 2. 启用操作日志审计

系统已内置操作日志功能，可在「系统」→「系统日志」查看所有用户操作记录。

#### 3. 定期更新依赖

```powershell
# 每月检查一次安全更新
cd D:\CRM-Win2012-Deploy
venv\Scripts\activate.bat
pip list --outdated
pip install --upgrade package_name
```

#### 4. 限制登录尝试次数

系统已内置登录失败锁定机制（默认5次失败锁定30分钟），可在系统配置中调整。

---

## 九、性能优化建议

### 9.1 数据库优化

```sql
-- 1. 添加必要的索引（已在迁移中包含）
SHOW INDEX FROM customers;
SHOW INDEX FROM opportunities;

-- 2. 优化MySQL配置 (my.ini)
[mysqld]
innodb_buffer_pool_size = 2G    # 设置为物理内存的60-70%
innodb_log_file_size = 256M
max_connections = 200
query_cache_size = 128M
slow_query_log = 1
long_query_time = 2             # 记录超过2秒的慢查询

-- 3. 定期维护
OPTIMIZE TABLE customers, leads, opportunities, contracts;
ANALYZE TABLE customers, leads, opportunities, contracts;
```

### 9.2 后端性能调优

```ini
# .env 性能参数调整
DB_POOL_SIZE=20               # 高并发时增加连接池
WAITRESS_THREADS=8            # 增加工作线程数（CPU核数 * 2 + 1）
```

### 9.3 前端性能优化

- ✅ 已启用Gzip压缩（Nginx配置中）
- ✅ 已配置静态资源长期缓存（30-90天）
- ✅ 已使用CDN加速Element Plus等库（如有条件）

### 9.4 服务器硬件优化

1. **SSD硬盘**: 数据库放在SSD上可提升10倍IO性能
2. **足够内存**: MySQL InnoDB缓冲池设置为可用内存的70%
3. **CPU**: 多核CPU可提升并发处理能力

---

## 十、监控与日志

### 10.1 日志位置

| 日志类型 | 位置 | 说明 |
|---------|------|------|
| **后端应用日志** | `logs/app.log` | 所有API请求和错误 |
| **Nginx访问日志** | `C:\nginx\logs\access.log` | HTTP请求记录 |
| **Nginx错误日志** | `C:\nginx\logs\error.log` | 服务器错误 |
| **MySQL慢查询日志** | MySQL data目录 | 超过阈值的SQL |
| **Windows事件日志** | 事件查看器 | 系统级错误 |

### 10.2 关键监控指标

建议监控以下指标：

| 指标 | 正常范围 | 告警阈值 | 工具 |
|------|---------|---------|------|
| **CPU使用率** | < 70% | > 90% 持续5分钟 | Task Manager |
| **内存使用率** | < 80% | > 95% | Task Manager |
| **磁盘空间** | > 20GB剩余 | < 10GB | PowerShell |
| **API响应时间** | < 500ms (P95) | > 2秒 | APM工具 |
| **错误率** | < 1% | > 5% | 日志分析 |
| **数据库连接数** | < 80% max | > 90% | MySQL STATUS |

### 10.3 简单监控脚本

```powershell
# monitor-crm.ps1 - 基本健康检查
while ($true) {
    Clear-Host
    Write-Host "CRM系统状态监控 - $(Get-Date)" -ForegroundColor Cyan
    Write-Host "================================"

    # 检查后端
    try {
        $response = Invoke-RestMethod -Uri "http://localhost:8089/api/health" -TimeoutSec 5
        Write-Host "[OK] 后端API: $($response.status)" -ForegroundColor Green
    } catch {
        Write-Host "[FAIL] 后端API无响应!" -ForegroundColor Red
    }

    # 检查前端
    try {
        $test = Invoke-WebRequest -Uri "http://localhost:8081" -TimeoutSec 5 -UseBasicParsing
        Write-Host "[OK] 前端服务: HTTP $($test.StatusCode)" -ForegroundColor Green
    } catch {
        Write-Host "[FAIL] 前端服务无响应!" -ForegroundColor Red
    }

    # 检查MySQL
    $mysqlProcess = Get-Process mysqld -ErrorAction SilentlyContinue
    if ($mysqlProcess) {
        Write-Host "[OK] MySQL: 运行中 (PID: $($mysqlProcess.Id))" -ForegroundColor Green
    } else {
        Write-Host "[FAIL] MySQL未运行!" -ForegroundColor Red
    }

    # 系统资源
    $cpu = (Get-Counter '\Processor(_Total)\% Processor Time').CounterSamples.CookedValue
    $mem = (Get-Counter '\Memory\Available MBytes').CounterSamples.CookedValue
    Write-Host "`n[INFO] CPU: ${cpu}% | 可用内存: ${mem}MB"

    Start-Sleep -Seconds 10
}
```

---

## 十一、备份与恢复

### 11.1 自动化备份

#### 使用内置脚本：

```batch
# 手动执行一次完整备份
backup-db.bat

# 输出示例:
# ✅ 备份成功！
#   文件: backups\20260512\crm_system_0700.sql
#   大小: 15342056 bytes (~15MB)
```

#### 配置定时备份：

```powershell
# 添加Windows计划任务 - 每天凌晨3点自动备份
$action = New-ScheduledTaskAction -Execute "D:\CRM-Win2012-Deploy\backup-db.bat"
$trigger = New-ScheduledTaskTrigger -Daily -At "03:00am"
$settings = New-ScheduledTaskSettingsSet -StartWhenAvailable
Register-ScheduledTask -TaskName "CRM Database Backup" -Action $action -Trigger $trigger -Settings $settings -Description "CRM系统每日自动数据库备份"
```

### 11.2 备份策略建议

| 备份类型 | 频率 | 保留时间 | 存储位置 |
|---------|------|---------|---------|
| **完全备份** | 每天 | 30天 | 本地 + 异地 |
| **增量备份** | 每4小时 | 7天 | 本地快速恢复 |
| **实时同步** | 持续 | - | 主从复制（大型企业） |

### 11.3 灾难恢复流程

#### 从备份恢复数据库：

```batch
:: 1. 停止CRM服务
stop-crm.bat

:: 2. 选择备份文件（假设要恢复 backups\20260510\crm_system_0600.sql）
set BACKUP_FILE=backups\20260510\crm_system_0600.sql

:: 3. 恢复数据库（会清空当前数据并导入备份）
mysql -u root -p crm_system < %BACKUP_FILE%

:: 4. 验证恢复结果
mysql -u root -p -e "USE crm_system; SHOW TABLES; SELECT COUNT(*) FROM users;"

:: 5. 重启CRM服务
start-crm.bat
```

#### 注意事项：
- ⚠️ 恢复操作会覆盖现有数据，请先确认！
- 💡 大型数据库恢复可能需要较长时间
- 🔄 恢复前建议先备份当前数据库

---

## 十二、故障排查

### 12.1 常见问题及解决方案

#### ❌ 问题1: 后端无法启动

**症状：** 运行 `start-backend.bat` 后报错

**可能原因及解决：**

```powershell
# 1. 端口被占用
netstat -ano | findstr ":8089"
# 如果有结果，记下PID并结束进程
taskkill /PID <PID号> /F

# 2. Python依赖缺失
venv\Scripts\activate.bat
pip install -r crm-backend\requirements.txt

# 3. 数据库连接失败
# 检查 .env 中的 DB_HOST, DB_PORT, DB_USER, DB_PASSWORD
# 测试连接: mysql -u root -p -h localhost

# 4. 缺少.env文件
copy crm-backend\.env.example crm-backend\.env
notepad crm-backend\.env
```

#### ❌ 问题2: 前端页面空白或404

**症状：** 浏览器访问 http://localhost:8081 显示空白或404

**解决方案：**

```powershell
# 1. 检查dist目录是否存在
dir crm-frontend\dist\index.html
# 如果不存在，需要重新构建前端（见第三章3.4节）

# 2. 检查前端服务是否正常启动
curl http://localhost:8081/index.html
# 应返回HTML内容

# 3. 清除浏览器缓存
# Chrome: Ctrl+Shift+Delete → 清除缓存 → 刷新
```

#### ❌ 问题3: 登录失败提示500错误

**症状：** 输入正确账号密码后提示"登录失败"

**排查步骤：**

```powershell
# 1. 检查后端日志
type logs\app.log | Select-String "ERROR" | Select-Object -Last 20

# 2. 测试API直接调用
curl -X POST http://localhost:8089/api/auth/login -H "Content-Type: application/json" -d "{\"username\":\"admin\",\"password\":\"admin123\"}"

# 3. 常见原因:
#    - 数据库中users表不存在 → 运行 init-database.bat
#    - SECRET_KEY不一致 → 检查.env
#    - 密码被bcrypt加密方式改变 → 重新初始化admin账号
```

#### ❌ 问题4: 页面加载很慢

**症状：** 首次加载超过10秒

**优化方案：**

```powershell
# 1. 检查网络延迟
ping localhost

# 2. 检查数据库查询慢查询
# 登录MySQL: SHOW PROCESSLIST;
# 查看是否有长时间运行的查询

# 3. 检查服务器资源
tasklist | findstr python
# CPU/内存是否接近100%

# 4. 优化建议:
#    - 增加数据库索引
#    - 升级服务器硬件
#    - 使用CDN加速静态资源
#    - 开启Gzip压缩（Nginx配置）
```

#### ❌ 问题5: 文件上传失败

**症状：** 上传图片或文档时报错

**解决方案：**

```powershell
# 1. 检查uploads目录是否存在且可写
mkdir uploads 2>nul
icacls uploads /grant Everyone:F

# 2. 检查文件大小限制
# .env 中 UPLOAD_MAX_SIZE=50MB
# Nginx 中 client_max_body_size=50M;

# 3. 检查文件扩展名白名单
# .env 中 ALLOWED_EXTENSIONS 配置
```

### 12.2 获取帮助

如果以上方法都无法解决问题：

1. **收集诊断信息：**
   ```powershell
   # 生成诊断报告
   echo "=== 系统信息 ===" > diagnostic.txt
   systeminfo >> diagnostic.txt
   echo "`n=== Python版本 ===" >> diagnostic.txt
   python --version >> diagnostic.txt
   echo "`n=== MySQL状态 ===" >> diagnostic.txt
   net start | findstr mysql >> diagnostic.txt
   echo "`n=== 端口占用 ===" >> diagnostic.txt
   netstat -ano | findstr ":8081 :8089 :3306" >> diagnostic.txt
   echo "`n=== 最近错误日志 ===" >> diagnostic.txt
   type logs\app.log | Select-String "ERROR" | Select-Object -Last 30 >> diagnostic.txt
   ```

2. **联系技术支持：**
   - 附上 `diagnostic.txt` 内容
   - 描述问题的详细现象
   - 提供截图（如有错误提示）

---

## 十三、附录

### A. 端口速查表

| 端口 | 服务 | 用途 | 外网访问 |
|------|------|------|---------|
| **8081** | 前端HTTP服务 | 用户访问CRM界面 | ✅ 需要 |
| **8089** | 后端API服务 | 前端调用API | ⚠️ 仅内网（或Nginx代理后关闭） |
| **3306** | MySQL数据库 | 数据存储 | ❌ 禁止外网访问 |
| **80** | Nginx（可选） | 反向代理/HTTPS入口 | ✅ 替代8081 |
| **443** | Nginx HTTPS | 加密访问 | ✅ 生产环境推荐 |

### B. 默认账号清单

| 角色 | 用户名 | 初始密码 | 权限 | 首次登录必做 |
|------|--------|---------|------|------------|
| 超级管理员 | admin | admin123 | 全部权限 | ⚠️ **立即修改密码** |
| 销售经理 | zhangwei | 123456 | 团队管理 | 修改密码 |
| 销售人员 | sales | 123456 | 业务操作 | 修改密码 |
| 客户经理 | lisi | 123456 | 客户模块 | 修改密码 |
| 客服人员 | wangwu | 123456 | 售后模块 | 修改密码 |
| 只读用户 | zhaoliu | 123456 | 仅查看 | 修改密码 |

> ⚠️ **安全提醒**: 生产环境上线前，请立即修改所有默认密码！

### C. 常用命令速查

```powershell
# ========== 服务管理 ==========
start-crm.bat              # 一键启动全部服务
stop-crm.bat               # 一键停止全部服务
start-backend.bat          # 仅启动后端
start-frontend.bat         # 仅启动前端

# ========== 数据库管理 ==========
init-database.bat          # 初始化/重置数据库
backup-db.bat             # 手动备份数据库

# ========== 状态检查 ==========
netstat -ano | findstr ":8081 :8089"  # 检查端口
tasklist | findstr python             # 查看Python进程
curl http://localhost:8089/api/health # 检查后端健康

# ========== 日志查看 ==========
type logs\app.log                    # 查看应用日志
type logs\app.log | findstr "ERROR"  # 只看错误日志

# ========== Windows服务（如已注册）==========
net start CrmBackend                 # 启动后端服务
net stop CrmBackend                  # 停止后端服务
sc query CrmBackend                  # 查询服务状态
```

### D. 性能基准参考

| 场景 | 响应时间 | 并发支持 | QPS |
|------|---------|---------|-----|
| 页面加载（首屏） | < 3秒 | 100用户 | - |
| API接口响应 | < 500ms | 50并发 | ≥100 |
| 数据库查询 | < 200ms | 20并发 | ≥200 |
| 文件上传（10MB） | < 10秒 | 10并发 | - |
| 报表导出（1000条） | < 15秒 | 5并发 | - |

### E. 更新升级流程

当发布新版本时：

```powershell
# 1. 备份当前版本和数据
backup-db.bat
copy crm-backend backups\old_version\ /E
copy crm-frontend/dist backups\old_version_dist\ /E

# 2. 停止服务
stop-crm.bat

# 3. 替换后端代码（保留.env配置）
xcopy /E /Y new_version\crm-backend\* crm-backend\
# 但不要覆盖 .env 文件!

# 4. 替换前端编译产物
xcopy /E /Y new_version\crm-frontend\dist\* crm-frontend\dist\

# 5. 执行数据库迁移（如有）
cd crm-backend
alembic upgrade head

# 6. 重启服务
start-crm.bat

# 7. 验证升级成功
curl http://localhost:8089/api/health
```

### F. 相关文档链接

- **测试报告**: [CRM系统全面测试最终报告.md](../CRM系统全面测试最终报告.md)
- **测试方案**: [CRM系统全面模拟人工操作测试方案.md](../CRM系统全面模拟人工操作测试方案.md)
- **API文档**: http://localhost:8089/docs （启动后端后访问）
- **Vue官方文档**: https://cn.vuejs.org/
- **FastAPI官方文档**: https://fastapi.tiangolo.com/
- **Element Plus组件库**: https://element-plus.org/zh-CN/

---

## 📝 文档修订历史

| 版本 | 日期 | 作者 | 修订内容 |
|------|------|------|---------|
| v1.0 | 2026-05-12 | AI助手 | 初版创建，基于v2.6.0系统 |

---

## ✅ 部署检查清单

在宣布部署完成前，请逐项确认：

### 部署阶段
- [ ] Python 3.9-3.11 已安装
- [ ] MySQL 5.7+/8.0+ 已安装并运行
- [ ] `.env` 配置文件已修改（数据库密码、SECRET_KEY）
- [ ] 数据库已初始化（运行 `init-database.bat`）
- [ ] 管理员账号可正常登录
- [ ] 前端页面可正常访问

### 安全阶段
- [ ] DEBUG=false 且 ENVIRONMENT=production
- [ ] SECRET_KEY 已更换为随机字符串
- [ ] 默认密码已修改
- [ ] 数据库非root用户（推荐）
- [ ] 防火墙规则已配置
- [ ] 备份计划已设置

### 功能验证
- [ ] 用户登录/登出正常
- [ ] 客户CRUD操作正常
- [ ] 线索转商机流程正常
- [ ] 合同审批流程正常（如启用）
- [ ] 报表统计数据显示正确
- [ ] 文件上传/下载正常

### 性能验证
- [ ] 首页加载 < 5秒
- [ ] API平均响应 < 1秒
- [ ] 10个并发用户无明显卡顿

### 运维准备
- [ ] 备份脚本可正常执行
- [ ] 日志目录已创建且有写权限
- [ ] 监控脚本已就绪（可选）
- [ ] 故障排查文档已阅读

---

**全部确认完毕？恭喜！🎉 您的CRM系统已成功部署到生产环境！**

---

*本文档基于CRM系统 v2.6.0版本编写*
*如有疑问，请联系技术支持团队*
*最后更新: 2026-05-12*
