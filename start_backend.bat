@echo off
chcp 65001 >nul
echo ========================================
echo   电梯传感器数据监控系统 - 后端启动
echo ========================================
echo.
cd /d "%~dp0backend"

REM 检查虚拟环境
if exist venv\Scripts\activate.bat (
    echo [激活虚拟环境]
    call venv\Scripts\activate.bat
)

echo [安装依赖]
pip install -r requirements.txt -q

echo [初始化测试数据]
python seed_data.py

echo.
echo [启动Flask服务]
echo 后端API地址: http://localhost:5000/api
echo 健康检查: http://localhost:5000/api/health
echo.
python app.py
pause
