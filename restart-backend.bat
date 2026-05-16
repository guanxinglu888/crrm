@echo off
chcp 65001 >nul
cd /d %~dp0
call venv\Scripts\activate.bat
start "CRM Backend" cmd /k "waitress-serve --host=0.0.0.0 --port=8089 --threads=4 app.main:app"
timeout /t 3 /nobreak >nul
echo Backend started on port 8089
