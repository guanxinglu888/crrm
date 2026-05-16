@echo off
chcp 65001 >nul
echo ========================================
echo   CRM 移动端应用 - 构建工具
echo ========================================
echo.

cd /d %~dp0

:menu
echo 请选择操作:
echo   [1] 安装依赖 (npm install)
echo   [2] 启动开发服务器 (Metro)
echo   [3) 运行 Android 调试版
echo   [4] 构建 Android Release APK
echo   [5) 清理构建缓存
echo   [6) 检查代码质量 (ESLint)
echo   [7) 运行测试
echo   [8) 生成签名密钥 (仅首次)
echo   [0) 退出
echo.
set /p choice=请输入选项编号:

if "%choice%"=="1" goto install
if "%choice%"=="2" goto start
if "%choice%"=="3" goto android_debug
if "%choice%"=="4" goto android_release
if "%choice%"=="5" goto clean
if "%choice%"=="6" goto lint
if "%choice%"=="7" goto test
if "%choice%"=="8" goto generate_key
if "%choice%"=="0" goto end

echo 无效选项，请重新选择
goto menu

:install
echo.
echo [1/4] 正在安装依赖...
call npm install
if %errorlevel% neq 0 (
    echo ❌ 依赖安装失败！
    pause
    goto menu
)
echo ✅ 依赖安装完成！

echo.
echo [2/4] 正在配置 iOS Pods (如需要)...
if exist "ios" (
    cd ios && pod install && cd ..
    echo ✅ iOS 配置完成！
)

echo.
echo [3/4] 正在链接原生模块...
npx react-native link 2>nul || echo ℹ️ 原生模块已自动链接

echo.
echo [4/4] 验证安装...
if exist "node_modules\.bin\react-native" (
    echo ✅ React Native CLI 已就绪
) else (
    echo ⚠️ 可能需要手动运行: npm install
)

echo.
echo ========================================
echo 🎉 安装完成！可以开始开发了
echo ========================================
pause
goto menu

:start
echo.
echo 启动 Metro 开发服务器...
echo 按 Ctrl+C 停止服务器
echo.
npx react-native start
goto menu

:android_debug
echo.
echo 运行 Android 调试版本...
echo 确保已连接模拟器或真机
echo.
npx react-native run-android --variant debug
if %errorlevel% neq 0 (
    echo ❌ 构建失败！
    echo 请检查:
    echo   1. ANDROID_HOME 环境变量是否设置
    echo   2. 模拟器是否运行 (emulator -list-avds)
    echo   3. USB调试是否开启（真机）
)
pause
goto menu

:android_release
echo ========================================
echo   构建 Android Release APK
echo ========================================
echo.

set /p confirm=确认构建 Release 版本? (y/n):
if not "%confirm%"=="y" if not "%confirm%"=="Y" goto menu

echo.
echo [1/5] 清理旧的构建文件...
call gradlew clean >nul 2>&1
echo ✅ 清理完成

echo.
echo [2/5] 开始构建 Release APK...
echo 这可能需要几分钟时间...
echo.

cd android
call gradlew assembleRelease 2>&1 | findstr /V "^$" | findstr /V "^[[:space:]]*$"
set build_result=%errorlevel%
cd ..

if %build_result% equ 0 (
    echo.
    echo ✅ 构建成功！
    echo.
    echo APK 文件位置:
    echo   android/app/build/outputs/apk/release/app-release.apk
    echo.
    
    set /p open=是否打开文件夹? (y/n):
    if "%open%"=="y" if "%open%"=="Y" explorer "android\app\build\outputs\apk\release"
) else (
    echo.
    echo ❌ 构建失败！
    echo 请查看上方错误信息
)

pause
goto menu

:clean
echo.
echo 清理构建缓存...

echo [1/3] 清理 Metro 缓存...
npx react-native start --reset-cache >nul 2>&1 &
timeout /t 2 >nul
taskkill /f /im node.exe >nul 2>&1
echo ✅ Metro 缓存已清理

echo.
echo [2/3] 清理 Android 构建缓存...
cd android
call gradlew clean >nul 2>&1
cd ..
echo ✅ Android 缓存已清理

echo.
echo [3/3] 清理 node_modules (可选)...
set /p clean_node=是否同时删除 node_modules? (y/n):
if "%clean_node%"=="y" if "%clean_node%"=="Y" (
    if exist "node_modules" rmdir /s /q node_modules
    echo ✅ node_modules 已删除
    echo 请运行选项 [1] 重新安装依赖
)

echo.
echo ✅ 清理完成！
pause
goto menu

:lint
echo.
echo 运行 ESLint 代码检查...
echo.
npx eslint src/ --ext .js,.jsx --format stylish
if %errorlevel% equ 0 (
    echo.
    echo ✅ 代码质量检查通过！
) else (
    echo.
    echo ⚠️ 发现代码问题，请修复后重试
)
pause
goto menu

:test
echo.
echo 运行单元测试...
echo.
npx jest --coverage --verbose
if %errorlevel% equ 0 (
    echo.
    echo ✅ 所有测试通过！
) else (
    echo.
    echo ❌ 测试失败！
)
pause
goto menu

:generate_key
echo ========================================
echo   生成 Android 签名密钥
echo ========================================
echo.
echo 此密钥用于签名 Release 版本 APK
echo 请妥善保管密钥文件和密码！
echo.

set /p alias_name=输入密钥别名 (例如: crm-key):
if "%alias_name%=="" set alias_name=crm-key

set /p keystore_password=输入密钥密码:

echo.
echo 正在生成签名密钥...
keytool -genkeypair -v -keystore android/app/release.keystore -alias %alias_name% -keyalg RSA -keysize 2048 -validity 10000 -storepass %keystore_password% -keypass %keystore_password% -dname "CN=CRM Mobile, OU=Development, O=Your Company, L=City, ST=State, C=CN"

if %errorlevel% equ 0 (
    echo.
    echo ✅ 密钥生成成功！
    echo 文件位置: android/app/release.keystore
    echo.
    echo 请在 android/gradle.properties 中添加:
    echo   MYAPP_UPLOAD_STORE_FILE=release.keystore
    echo   MYAPP_UPLOAD_STORE_ALIAS=%alias_name%
    echo   MYAPP_UPLOAD_STORE_PASSWORD=%keystore_password%
    echo   MYAPP_UPLOAD_KEY_PASSWORD=%keystore_password%
) else (
    echo.
    echo ❌ 密钥生成失败！
    echo 确保 Java JDK 已安装且 PATH 已配置
)

pause
goto menu

:end
echo.
echo 感谢使用 CRM 移动端构建工具！
echo.
pause
