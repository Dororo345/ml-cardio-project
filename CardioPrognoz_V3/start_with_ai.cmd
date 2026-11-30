@echo off
setlocal
set "PYTHONUTF8=1"
cd /d "%~dp0"
set "cardio_venv=.venv"
if not "%CD:~95,1%"=="" if defined LOCALAPPDATA set "cardio_venv=%LOCALAPPDATA%\CardioPrognoz\venv-ai"
set "cardio_python=%cardio_venv%\Scripts\python.exe"
echo Python environment: "%cardio_venv%"
if not exist "%cardio_python%" (
    py -3.11 -c "import sys" >nul 2>nul
    if errorlevel 1 (
        python -c "import sys; sys.exit(sys.version_info[:2] != (3, 11))" >nul 2>nul || goto error
        python -m venv "%cardio_venv%" || goto error
    ) else (
        py -3.11 -m venv "%cardio_venv%" || goto error
    )
)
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
echo Setup or startup failed. Check the error above.
echo A fresh installation needs Python 3.11 and internet access.
echo For path-length errors, use a short folder such as "C:\Cardio".
pause
exit /b 1
