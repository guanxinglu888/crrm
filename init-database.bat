@echo off
chcp 65001 >nul
title CRM系统 - 初始化数据库

echo ══════════════════════════════════════════════════
echo   🗄️ CRM系统 - 数据库初始化工具
echo ══════════════════════════════════════════════════
echo.

cd /d %~dp0

:: 检查.env文件是否存在
if not exist crm-backend\.env (
    echo ❌ 错误: 未找到 .env 配置文件！
    echo.
    echo 请先配置数据库连接:
    echo   copy crm-backend\.env.example crm-backend\.env
    echo   notepad crm-backend\.env
    echo.
    pause
    exit /b 1
)

:: 激活虚拟环境
call venv\Scripts\activate.bat

:: 读取数据库配置
for /f "tokens=1,2 delims==" %%a in (crm-backend\.env) do (
    if "%%a"=="DB_PASSWORD" set DB_PWD=%%b
)

echo [1/5] 检查MySQL连接...
mysql -u root -p%DB_PWD% -e "SELECT 1;" >nul 2>&1
if errorlevel 1 (
    echo ❌ 无法连接到MySQL数据库！
    echo 请检查:
    echo   1. MySQL是否已安装并启动
    echo   2. .env中的DB_PASSWORD是否正确
    echo.
    echo 测试连接命令:
    echo   mysql -u root -p你的密码
    echo.
    pause
    exit /b 1
)
echo ✅ MySQL连接成功

echo [2/5] 创建数据库...
mysql -u root -p%DB_PWD% -e "CREATE DATABASE IF NOT EXISTS crm_system CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;" 2>nul
echo ✅ 数据库创建成功 (或已存在)

echo [3/5] 执行数据库迁移...
cd crm-backend
alembic upgrade head
if errorlevel 1 (
    echo ⚠️ 数据库迁移可能失败，尝试初始化表结构...
    python -c "from app.core.database import engine; from app.models.base import Base; Base.metadata.create_all(engine); print('✅ 表结构创建成功')"
) else (
    echo ✅ 数据库迁移完成
)
cd ..

echo [4/5] 初始化基础数据...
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
            email='admin@crm.com',
            hashed_password=pwd_context.hash('admin123'),
            is_active=True,
            is_superuser=True,
            full_name='系统管理员'
        )
        db.add(admin_user)
        db.commit()
        print('✅ 管理员账号创建成功 (admin/admin123)')
    else:
        print('ℹ️ 管理员账号已存在')
except Exception as e:
    print(f'⚠️ 初始化数据时出错: {e}')
finally:
    db.close()
"
cd ..

echo [5/5] 验证数据库...
mysql -u root -p%DB_PWD% -e "USE crm_system; SHOW TABLES; SELECT COUNT(*) as user_count FROM users;"
echo.

echo ══════════════════════════════════════════════════
echo   🎉 数据库初始化完成！
echo ══════════════════════════════════════════════════
echo.
echo   下一步:
echo     运行 start-crm.bat 启动系统
echo     访问 http://localhost:8080 使用 admin/admin123 登录
echo.
pause
