@echo off
echo Setting up virtual environment and installing dependencies...
set PIP_CACHE_DIR=%~dp0.pip_cache

echo Creating virtual environment (.venv)...
python -m venv .venv
if errorlevel 1 (
    echo [ERROR] Failed to create virtual environment. Ensure Python is installed and added to your PATH.
    pause
    exit /b 1
)

echo Activating virtual environment...
call .venv\Scripts\activate.bat

echo Installing dependencies with pip cache isolated in the current directory...
pip install -r requirements.txt
if errorlevel 1 (
    echo [ERROR] Failed to install dependencies.
    pause
    exit /b 1
)

echo Setup Complete!
pause
