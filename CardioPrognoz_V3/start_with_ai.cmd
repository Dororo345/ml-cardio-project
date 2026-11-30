@echo off
setlocal
set "PYTHONUTF8=1"
cd /d "%~dp0"
if not exist ".venv\Scripts\python.exe" (
    py -3.11 -c "import sys" >nul 2>nul
    if errorlevel 1 (
        python -c "import sys; sys.exit(sys.version_info[:2] != (3, 11))" >nul 2>nul || goto error
        python -m venv .venv || goto error
    ) else (
        py -3.11 -m venv .venv || goto error
    )
)
set "cardio_python=.venv\Scripts\python.exe"
"%cardio_python%" -m pip install -r requirements.txt -r requirements-help.txt || goto error
"%cardio_python%" setup_help_model.py || goto error
"%cardio_python%" -m flask --app app init-db || goto error
if not exist "instance\ai-launch-initialized" (
    echo.
    echo For a fresh installation, create an admin account.
    echo To use an existing account, select No.
    choice /M "Create account admin"
    if not errorlevel 2 (
        "%cardio_python%" -m flask --app app create-admin admin || goto error
    )
    type nul > "instance\ai-launch-initialized"
)
echo Open http://127.0.0.1:5000 in your browser.
"%cardio_python%" app.py || goto error
exit /b 0
:error
echo Setup or startup failed. A new installation requires Python 3.11.
pause
exit /b 1
