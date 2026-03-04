@echo off
setlocal

:: ── Payroll Comparator Launcher ──────────────────────────────────────────────
:: This file lives next to app.py inside the distributable folder.
:: Double-click it to start the app. Close this window to stop.
:: ─────────────────────────────────────────────────────────────────────────────

:: Work relative to wherever this .bat lives, not the user's CWD
cd /d "%~dp0"

:: 1. Sanity check — make sure the bundled Python is present
if not exist "python\python.exe" (
    echo.
    echo  ERROR: Bundled Python not found.
    echo  Expected: python\python.exe inside this folder.
    echo  Please re-download the full "Payroll Comparator" package and try again.
    echo.
    pause
    exit /b 1
)

:: 2. First-run setup — install packages once, then skip forever
if not exist ".setup_done" (
    echo.
    echo  First-run setup: installing required packages ^(this takes about a minute^)...
    echo.
    python\python.exe -m pip install --no-warn-script-location -r requirements.txt
    if errorlevel 1 (
        echo.
        echo  ERROR: Package installation failed. Check that you are connected to
        echo  the internet for the first run, then try again.
        echo.
        pause
        exit /b 1
    )
    echo. > .setup_done
    echo  Setup complete.
    echo.
)

:: 3. Launch the app
echo  App is starting — your browser will open shortly.
echo  Close this window to stop the app.
echo.
python\python.exe -m streamlit run app.py --server.headless false

:: Keep window open if streamlit exits with an error
if errorlevel 1 (
    echo.
    echo  The app exited with an error. See messages above for details.
    pause
)

endlocal
