@echo off
setlocal

:: ── Payroll Comparator — Distribution Builder ─────────────────────────────────
:: Run this ONCE from the repo root on your development machine.
:: It downloads embedded Python 3.12, installs all dependencies, and assembles
:: the distributable in dist\Payroll Comparator\.
::
:: Requirements: internet connection, PowerShell 5+, robocopy (Windows built-in)
:: Usage:  build_dist.bat
:: ─────────────────────────────────────────────────────────────────────────────

cd /d "%~dp0"

set "DIST=dist\Payroll Comparator"
set "PYTHON_ZIP=python-3.12.10-embed-amd64.zip"
set "PYTHON_URL=https://www.python.org/ftp/python/3.12.10/python-3.12.10-embed-amd64.zip"
set "PIP_URL=https://bootstrap.pypa.io/get-pip.py"
set "PYTHON_DIR=%DIST%\python"
set "PYTHON_EXE=%PYTHON_DIR%\python.exe"

echo.
echo  ┌──────────────────────────────────────────────────┐
echo  │   Payroll Comparator — Building distributable   │
echo  └──────────────────────────────────────────────────┘
echo.

:: ── Step 1: Create output folder ─────────────────────────────────────────────
echo [1/9] Creating dist folder...
if exist "%DIST%" (
    echo       Removing existing dist folder...
    rmdir /s /q "%DIST%"
)
mkdir "%DIST%"
mkdir "%PYTHON_DIR%"

:: ── Step 2: Download embedded Python ─────────────────────────────────────────
echo [2/9] Downloading embedded Python 3.12.10...
powershell -NoProfile -Command "Invoke-WebRequest -Uri '%PYTHON_URL%' -OutFile '%PYTHON_ZIP%'"
if errorlevel 1 (
    echo  ERROR: Failed to download Python. Check internet connection.
    pause & exit /b 1
)

:: ── Step 3: Extract embedded Python ──────────────────────────────────────────
echo [3/9] Extracting Python to %PYTHON_DIR%...
powershell -NoProfile -Command "Expand-Archive -Path '%PYTHON_ZIP%' -DestinationPath '%PYTHON_DIR%' -Force"
if errorlevel 1 (
    echo  ERROR: Failed to extract Python zip.
    pause & exit /b 1
)

:: ── Step 4: Enable site-packages (uncomment 'import site' in ._pth file) ─────
echo [4/9] Enabling site-packages in embedded Python...
powershell -NoProfile -Command ^
    "(Get-Content '%PYTHON_DIR%\python312._pth') -replace '^#import site', 'import site' | Set-Content '%PYTHON_DIR%\python312._pth'"
if errorlevel 1 (
    echo  ERROR: Failed to patch python312._pth.
    pause & exit /b 1
)

:: ── Step 5: Download get-pip.py ───────────────────────────────────────────────
echo [5/9] Downloading get-pip.py...
powershell -NoProfile -Command "Invoke-WebRequest -Uri '%PIP_URL%' -OutFile 'get-pip.py'"
if errorlevel 1 (
    echo  ERROR: Failed to download get-pip.py. Check internet connection.
    pause & exit /b 1
)

:: ── Step 6: Bootstrap pip into embedded Python ────────────────────────────────
echo [6/9] Installing pip into embedded Python...
"%PYTHON_EXE%" get-pip.py --no-warn-script-location
if errorlevel 1 (
    echo  ERROR: get-pip.py failed.
    pause & exit /b 1
)

:: ── Step 7: Install app dependencies ─────────────────────────────────────────
echo [7/9] Installing app dependencies (this may take a few minutes)...
"%PYTHON_EXE%" -m pip install --no-warn-script-location -r requirements.txt
if errorlevel 1 (
    echo  ERROR: pip install failed.
    pause & exit /b 1
)

:: ── Step 8: Copy app files into dist ─────────────────────────────────────────
echo [8/9] Copying app files...
copy /y "app.py"           "%DIST%\app.py"          >nul
copy /y "requirements.txt" "%DIST%\requirements.txt" >nul
copy /y "run.bat"          "%DIST%\run.bat"          >nul
robocopy "src" "%DIST%\src" /e /njh /njs /ndl /nc /ns >nul

:: ── Step 9: Clean up temporary files ─────────────────────────────────────────
echo [9/9] Cleaning up...
if exist "get-pip.py"   del /q "get-pip.py"
if exist "%PYTHON_ZIP%" del /q "%PYTHON_ZIP%"

echo.
echo  ┌──────────────────────────────────────────────────────────────────────┐
echo  │  Done!                                                               │
echo  │                                                                      │
echo  │  Zip the folder:  dist\Payroll Comparator\                           │
echo  │  and send it to the user.                                            │
echo  │                                                                      │
echo  │  The user unzips it and double-clicks run.bat — that's all they do. │
echo  └──────────────────────────────────────────────────────────────────────┘
echo.
pause
endlocal
