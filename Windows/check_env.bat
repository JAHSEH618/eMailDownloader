@echo off
REM ===================================================
REM  Python Environment Diagnostic Tool
REM ===================================================

echo.
echo ================================================
echo          Python Environment Diagnostic
echo ================================================
echo.

REM Check if Python is in PATH
echo [1] Checking if Python is in PATH...
where python >nul 2>&1
if %errorlevel% == 0 (
    echo     [SUCCESS] Found Python
    echo.
    python --version
    echo.
) else (
    echo     [FAILED] Python not found
    echo.
    echo     Possible reasons:
    echo     1. Python is not installed
    echo     2. Python is not added to PATH environment variable
    echo.
    echo     Solution:
    echo     1. Download and install Python: https://www.python.org/downloads/
    echo     2. Check "Add Python to PATH" during installation
    echo     3. Or manually add Python to system PATH
    echo.
)

REM Check Python3 command
echo [2] Checking Python3 command...
where python3 >nul 2>&1
if %errorlevel% == 0 (
    echo     [SUCCESS] Found Python3
    python3 --version
    echo.
) else (
    echo     [INFO] Python3 command not found (Windows usually uses 'python')
    echo.
)

REM Check py launcher
echo [3] Checking py launcher...
where py >nul 2>&1
if %errorlevel% == 0 (
    echo     [SUCCESS] Found py launcher
    py --version
    echo.
) else (
    echo     [INFO] py launcher not found
    echo.
)

REM Check main program file
echo [4] Checking main program file...
cd ..
if exist "easy_mail_downloader.py" (
    echo     [SUCCESS] Found main program: easy_mail_downloader.py
) else (
    echo     [FAILED] Main program not found: easy_mail_downloader.py
)
echo.

echo ================================================
echo          Diagnostic Complete
echo ================================================
echo.

pause
