@echo off
echo.
echo ============================================================
echo   Personal AI - Windows Setup Script
echo ============================================================
echo.

:: Check Python
python --version >nul 2>&1
if errorlevel 1 (
    echo [ERROR] Python not found! Please install Python 3.10+ from python.org
    pause
    exit /b 1
)

echo [1/3] Creating virtual environment...
python -m venv venv
if errorlevel 1 (
    echo [ERROR] Failed to create virtual environment
    pause
    exit /b 1
)

echo [2/3] Activating virtual environment and installing packages...
call venv\Scripts\activate.bat

:: Install packages
echo Installing requirements (this may take a few minutes)...
pip install --upgrade pip
pip install -r requirements.txt

if errorlevel 1 (
    echo [ERROR] Failed to install some packages.
    echo Try: pip install llama-cpp-python --no-cache-dir
    pause
    exit /b 1
)

echo.
echo [3/3] Downloading AI model...
python download_model.py

echo.
echo ============================================================
echo   Setup Complete!
echo ============================================================
echo.
echo To start your Personal AI:
echo   1. Activate: venv\Scripts\activate
echo   2. Run: python run.py
echo   3. Open: http://127.0.0.1:8000
echo.
pause

