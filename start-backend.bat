@echo off
chcp 65001 >nul
title CRM系统 - 启动后端API

echo ══════════════════════════════════════════════════
echo   🔧 CRM系统 - 后端API服务
echo ══════════════════════════════════════════════════
echo.

cd /d %~dp0

:: 检查虚拟环境
if not exist venv (
    echo ❌ 未找到Python虚拟环境！
    echo 请先创建虚拟环境并安装依赖:
    echo   python -m venv venv
    echo   venv\Scripts\activate
    echo   pip install -r crm-backend\requirements.txt -i https://pypi.tuna.tsinghua.edu.cn/simple
    pause
    exit /b 1
)

:: 激活虚拟环境
call venv\Scripts\activate.bat

:: 检查端口
netstat -ano | findstr ":8089" | findstr "LISTENING" >nul 2>&1
if not errorlevel 1 (
    echo ⚠️ 端口8089已被占用！
    pause
    exit /b 1
)

echo 启动后端API服务...
echo 地址: http://localhost:8089
echo API文档: http://localhost:8089/docs
echo.
echo 按 Ctrl+C 停止服务
echo.

:: 使用Waitress生产服务器（Windows更稳定）
waitress-serve --host=0.0.0.0 --port=8089 --threads=4 app.main:app
