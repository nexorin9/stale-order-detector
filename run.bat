@echo off
REM 医嘱老嘱未停检测器 - Windows 运行脚本

echo ================================================
echo 医嘱老嘱未停检测器
echo ================================================
echo.

REM 检查 Python 是否安装
python --version >nul 2>&1
if errorlevel 1 (
    echo 错误: 未找到 Python，请先安装 Python
    pause
    exit /b 1
)

REM 运行分析
if "%1"=="" (
    echo 用法: run.bat [数据文件]
    echo.
    echo 示例:
    echo   run.bat sample_data\orders_sample.csv
    echo   run.bat sample_data\mock_orders.csv
    echo.
    set /p INPUT_FILE=请输入数据文件路径:
) else (
    set INPUT_FILE=%1
)

echo 正在分析: %INPUT_FILE%
echo.

REM 执行分析
python -m src.cli analyze "%INPUT_FILE%" --output-dir output --format csv html

echo.
echo 分析完成！
echo 输出目录: output\
echo.

pause