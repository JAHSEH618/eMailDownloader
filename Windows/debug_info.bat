@echo off
chcp 65001 > nul

echo.
echo ================================================
echo          Debug Information Collector
echo ================================================
echo.

echo [1] Current Directory
echo     %CD%
echo.

echo [2] Batch File Location
echo     %~dp0
echo.

echo [3] Python Command Check
where python 2>nul
if %errorlevel% == 0 (
    echo     [OK] python command available
    python --version 2>nul
) else (
    echo     [FAILED] python command not available
)
echo.

echo [4] Python3 Command Check
where python3 2>nul
if %errorlevel% == 0 (
    echo     [OK] python3 command available
    python3 --version 2>nul
) else (
    echo     [FAILED] python3 command not available
)
echo.

echo [5] py Launcher Check
where py 2>nul
if %errorlevel% == 0 (
    echo     [OK] py launcher available
    py --version 2>nul
) else (
    echo     [FAILED] py launcher not available
)
echo.

echo [6] Parent Directory Contents
echo     Parent directory: %~dp0..
dir "%~dp0.." /b
echo.

echo [7] Check Main Program File
if exist "%~dp0..\easy_mail_downloader.py" (
    echo     [OK] Found easy_mail_downloader.py
) else (
    echo     [FAILED] easy_mail_downloader.py not found
)
echo.

echo ================================================
echo       Debug Information Collection Complete
echo ================================================
echo.
echo Please screenshot the above information for troubleshooting
echo.

pause
