@echo off
chcp 65001 >nul
title CRM系统 - 启动前端服务

echo ══════════════════════════════════════════════════
echo   🌐 CRM系统 - 前端Web服务
echo ══════════════════════════════════════════════════
echo.

cd /d %~dp0

:: 检查前端编译产物
if not exist crm-frontend\dist\index.html (
    echo ❌ 未找到前端编译产物！
    echo 请确保 crm-frontend\dist 目录存在且包含 index.html
    echo.
    echo 如果需要构建前端，请在开发电脑执行:
    echo   cd crm-frontend
    echo   npm install && npm run build
    echo.
    pause
    exit /b 1
)

:: 检查端口
netstat -ano | findstr ":8081" | findstr "LISTENING" >nul 2>&1
if not errorlevel 1 (
    echo ⚠️ 端口8081已被占用！
    pause
    exit /b 1
)

echo 启动前端Web服务...
echo 地址: http://localhost:8081
echo.
echo 按 Ctrl+C 停止服务
echo.

:: 使用Python内置HTTP服务器
cd crm-frontend\dist
python -m http.server 8081
