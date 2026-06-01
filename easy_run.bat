@echo off
REM Easy API Testing Launcher - Interactive Menu
REM =============================================
REM Just double-click! Or run: easy_run.bat

title API Testing - Easy Launcher
color 0A

:MENU
cls
echo.
echo ╔══════════════════════════════════════════════════════╗
echo ║              🚀 API Testing Launcher                 ║  
echo ║                   Easy Mode!                        ║
echo ╚══════════════════════════════════════════════════════╝
echo.
echo 1. Quick Test (192.168.4.1 + iot_data.json + admin/admin)
echo 2. Custom Configuration
echo 3. Use startup.bat (Advanced)
echo 4. View Results Folder  
echo 5. Exit
echo.
set /p choice="Enter choice (1-5): "

if "%choice%"=="1" goto QUICK
if "%choice%"=="2" goto CUSTOM
if "%choice%"=="3" goto STARTUP
if "%choice%"=="4" goto RESULTS
if "%choice%"=="5" goto EXIT
goto MENU

:QUICK
cls
echo 🔥 Quick Test - Default Settings
set URL=http://192.168.4.1
set JSON=../Params_Check/iot_data.json
set USER=admin
set PASS=admin
goto RUN

:CUSTOM
cls
echo ⚙️  Custom Configuration
set /p URL=API URL ^(default: http://192.168.4.1^): 
if "%URL%"=="" set URL=http://192.168.4.1

set /p JSON=JSON File ^(default: ../Params_Check/iot_data.json^): 
if "%JSON%"=="" set JSON=../Params_Check/iot_data.json

set /p USER=Username ^(default: admin^): 
if "%USER%"=="" set USER=admin

set /p PASS=Password ^(default: admin^): 
if "%PASS%"=="" set PASS=admin
goto RUN

:STARTUP
echo 📄 Running startup.bat...
call startup.bat
goto END

:RESULTS
cls
echo 📁 Results ^(api_test_results_*.json/csv^):
dir /b api_test_results_*.* 2^>nul
if errorlevel 1 echo No results found yet. Run a test first!
pause
goto MENU

:RUN
echo.
echo 📋 Running with:
echo    URL: %URL%
echo    JSON: %JSON%
echo    User: %USER%
echo.
echo Press any key to start...
pause >nul

python api_testing_automation.py -u "%URL%" -j "%JSON%" -un "%USER%" -pw "%PASS%"

:END
echo.
echo ✅ Done! Check for results.
pause
goto MENU

:EXIT
exit /b 0
