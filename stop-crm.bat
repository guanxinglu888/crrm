@echo off
chcp 65001 >nul
title CRM系统 - 停止服务

echo ══════════════════════════════════════════════════
echo   🛑 CRM系统 - 停止所有服务
echo ══════════════════════════════════════════════════
echo.

:: 停止后端进程（Python/Waitress）
echo [1/3] 停止后端API服务...
tasklist /FI "WINDOWTITLE eq CRM Backend*" 2>nul | find /I "cmd.exe" >nul && taskkill /FI "WINDOWTITLE eq CRM Backend*" /F >nul 2>&1
for /f "tokens=2" %%i in ('wmic process where "commandline like '%%waitress-serve%%app.main:app%%'" get processid /value ^| findstr ProcessId') do (
    taskkill /PID %%i /F >nul 2>&1
)
echo ✅ 后端服务已停止

:: 停止前端进程（Python HTTP Server）
echo [2/3] 停止前端Web服务...
tasklist /FI "WINDOWTITLE eq CRM Frontend*" 2>nul | find /I "cmd.exe" >nul && taskkill /FI "WINDOWTITLE eq CRM Frontend*" /F >nul 2>&1
for /f "tokens=2" %%i in ('wmic process where "commandline like '%%http.server 8080%%'" get processid /value ^| findstr ProcessId') do (
    taskkill /PID %%i /F >nul 2>&1
)
echo ✅ 前端服务已停止

:: 询问是否停止MySQL
echo [3/3] MySQL服务状态...
sc query mysql | findstr RUNNING >nul 2>&1
if not errorlevel 1 (
    echo ℹ️ MySQL正在运行
    choice /C YN /M "是否停止MySQL数据库服务"
    if errorlevel 2 goto :skip_mysql
    if errorlevel 1 (
        net stop mysql
        echo ✅ MySQL服务已停止
    )
) else (
    echo ℹ️ MySQL未运行
)

:skip_mysql

echo.
echo ══════════════════════════════════════════════════
echo   ✅ 所有CRM服务已停止！
echo ══════════════════════════════════════════════════
echo.
echo   如需重新启动，请运行 start-crm.bat
echo.
pause
