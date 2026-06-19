@echo off
chcp 65001 >nul
echo ========================================
echo   电梯传感器数据监控系统 - 前端启动
echo ========================================
echo.
cd /d "%~dp0frontend"

echo [安装依赖]
call npm install

echo.
echo [启动Webpack开发服务器]
echo 前端地址: http://localhost:8080
echo.
call npm run dev
pause
