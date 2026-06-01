@echo off
REM Enhanced API Testing Launcher for Windows
REM =========================================
REM Double-click this file or run: startup.bat [custom-url] [custom-json] [custom-user] [custom-pass]
REM Default: 192.168.4.1, ../Params_Check/iot_data.json, admin, admin

echo 🚀 API Testing Automation Launcher
echo ========================================

REM Check Python
python --version >nul 2>&1
if errorlevel 1 (
    echo ❌ Python not found! Install Python or use 'py' instead.
    echo Tip: Download from python.org or run 'py launcher.py' if py is available
    pause
    exit /b 1
)
echo ✓ Python detected

REM Check if in correct directory
if not exist "api_testing_automation.py" (
    echo ❌ Please run from FinalCode_Parameter_Check directory!
    echo Current dir: %cd%
    pause
    exit /b 1
)
echo ✓ Correct directory

REM Get optional parameters (URL JSON USER PASS)
set URL=http://192.168.4.1
set JSON=../Params_Check/iot_data.json
set USER=admin
set PASS=admin

if not "%~1"=="" set URL=%~1
if not "%~2"=="" set JSON=%~2  
if not "%~3"=="" set USER=%~3
if not "%~4"=="" set PASS=%~4

REM Validate JSON file
if not exist "%JSON%" (
    echo ❌ JSON file not found: %JSON%
    echo Tip: Check path or use full path like "d:\Coding\Python\Params_Check\iot_data.json"
    pause
    exit /b 1
)
echo ✓ JSON file: %JSON%

echo.
echo 📋 Configuration:
echo    URL: %URL%
echo    JSON: %JSON%
echo    User: %USER%
echo.
echo Press any key to start testing... (Ctrl+C to cancel)
pause >nul

REM Run the test
echo 🚀 Starting API tests...
python api_testing_automation.py ^
    -u "%URL%" ^
    -j "%JSON%" ^
    -un "%USER%" ^
    -pw "%PASS%"

echo.
echo ✅ Launch complete! Check generated results (*.json, *.csv)
echo 📖 Results in current directory
pause
