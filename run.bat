@echo off
echo Running Smart Pantry Application...
set PIP_CACHE_DIR=%~dp0.pip_cache

if not exist ".venv\Scripts\activate.bat" (
    echo [ERROR] Virtual environment not found. Please run setup.bat first.
    pause
    exit /b 1
)

call .venv\Scripts\activate.bat
streamlit run app.py
pause
