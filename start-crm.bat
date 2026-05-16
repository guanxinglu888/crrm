@echo off
chcp 65001 >nul
title CRM系统 - 一键启动

echo ══════════════════════════════════════════════════
echo   🚀 CRM系统 - 一键启动
echo ══════════════════════════════════════════════════
echo.

:: 设置工作目录
cd /d %~dp0

:: 端口配置（可修改）
set BACKEND_PORT=8089
set FRONTEND_PORT=8081

:: 检查端口占用
echo [检查] 检查端口占用...

netstat -ano | findstr ":%BACKEND_PORT%" | findstr "LISTENING" >nul 2>&1
if not errorlevel 1 (
    echo ⚠️ 警告: 端口 %BACKEND_PORT% 已被占用！
    echo 请先关闭占用该端口的程序，或修改本脚本中的端口配置
    pause
    exit /b 1
)

netstat -ano | findstr ":%FRONTEND_PORT%" | findstr "LISTENING" >nul 2>&1
if not errorlevel 1 (
    echo ⚠️ 警告: 端口 %FRONTEND_PORT% 已被占用！
    echo 请先关闭占用该端口的程序，或修改本脚本中的端口配置
    pause
    exit /b 1
)

echo ✅ 端口检查通过
echo.

:: 启动MySQL服务
echo [1/4] 启动MySQL服务...
net start mysql >nul 2>&1
if errorlevel 1 (
    echo ℹ️ MySQL服务可能已在运行或未安装
) else (
    echo ✅ MySQL服务已启动
)

:: 启动后端API
echo [2/4] 启动后端API服务 (端口 %BACKEND_PORT%)...
start "CRM Backend" cmd /c "call venv\Scripts\activate.bat && waitress-serve --host=0.0.0.0 --port=%BACKEND_PORT% --threads=4 app.main:app"

:: 等待后端启动
echo ⏳ 等待后端启动...
timeout /t 5 /nobreak >nul

:: 测试后端是否正常
curl -s http://localhost:%BACKEND_PORT%/api/health >nul 2>&1
if errorlevel 1 (
    echo ⚠️ 后端可能还在启动中，继续启动前端...
) else (
    echo ✅ 后端API启动成功 (http://localhost:%BACKEND_PORT%)
)

:: 启动前端服务
echo [3/4] 启动前端Web服务 (端口 %FRONTEND_PORT%)...
start "CRM Frontend" cmd /c "cd crm-frontend\dist && python -m http.server %FRONTEND_PORT%"

:: 等待前端启动
timeout /t 2 /nobreak >nul
echo ✅ 前端服务启动成功 (http://localhost:%FRONTEND_PORT%)

echo.
echo ══════════════════════════════════════════════════
echo   🎉 CRM系统启动成功！
echo ══════════════════════════════════════════════════
echo.
echo   访问地址:
echo     前端界面: http://localhost:%FRONTEND_PORT%
echo     后端API:  http://localhost:%BACKEND_PORT%
echo     API文档:  http://localhost:%BACKEND_PORT%/docs
echo.
echo   默认账号: admin / admin123
echo.
echo   按任意键打开浏览器访问系统...
pause >nul

:: 打开浏览器
start http://localhost:%FRONTEND_PORT%

echo.
echo 💡 提示:
echo   - 关闭此窗口不会停止服务
echo   - 运行 stop-crm.bat 可停止所有服务
echo   - 服务日志会在各自的命令行窗口显示
echo.
echo 按任意键退出...
pause >nul
