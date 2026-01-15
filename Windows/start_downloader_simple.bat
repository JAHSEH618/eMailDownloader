@echo off
chcp 65001 > nul

echo.
echo ========================================
echo   Generic Mail Downloader (Simple)
echo ========================================
echo.

REM Get script directory
set SCRIPT_DIR=%~dp0
set MAIN_DIR=%SCRIPT_DIR%..

REM Switch to main program directory
cd /d "%MAIN_DIR%"

REM Display current directory
echo Current directory: %CD%
echo.

REM Check file
if not exist "easy_mail_downloader.py" (
    echo [ERROR] File not found: easy_mail_downloader.py
    echo.
    pause
    exit /b 1
)

REM Run program
echo [INFO] Starting program...
echo.
python easy_mail_downloader.py

pause
