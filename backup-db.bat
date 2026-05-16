@echo off
chcp 65001 >nul
title CRM系统 - 数据库备份

echo ══════════════════════════════════════════════════
echo   💾 CRM系统 - 数据库自动备份
echo ══════════════════════════════════════════════════
echo.

cd /d %~dp0

:: 创建备份目录
set BACKUP_DIR=backups\%date:~0,4%%date:~5,2%%date:~8,2%
if not exist %BACKUP_DIR% mkdir %BACKUP_DIR%

:: 生成时间戳
set TIMESTAMP=%time:~0,2%%time:~3,2%

:: 从.env读取数据库密码
set DB_PWD=
for /f "tokens=1,2 delims==" %%a in (crm-backend\.env) do (
    if "%%a"=="DB_PASSWORD" set DB_PWD=%%b
)

echo 开始备份数据库...
echo 备份目录: %BACKUP_DIR%
echo.

:: 备份数据库
set BACKUP_FILE=%BACKUP_DIR%\crm_system_%TIMESTAMP%.sql
mysqldump -u root -p%DB_PWD% --single-transaction --routines --triggers crm_system > "%BACKUP_FILE%" 2>nul

if exist "%BACKUP_FILE%" (
    for %%A in ("%BACKUP_FILE%") do set SIZE=%%~zA
    echo ✅ 备份成功！
    echo   文件: %BACKUP_FILE%
    echo   大小: %SIZE% bytes
) else (
    echo ❌ 备份失败！请检查数据库连接和权限
)

echo.
echo ══════════════════════════════════════════════════
echo   备份完成
echo ══════════════════════════════════════════════════
echo.
echo 提示: 可将此脚本添加到Windows计划任务实现定时备份
echo.
pause
