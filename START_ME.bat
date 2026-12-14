@echo off
title Smart PPE Safety System
echo ==========================================
echo   Smart PPE - Worker Safety System
echo   Phase 1-4 Complete
echo ==========================================
echo.

:: Check Python
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo ERROR: Python not installed!
    echo Please install Python from python.org
    pause
    exit /b 1
)

:: Create venv if needed
if not exist venv (
    echo Creating virtual environment...
    python -m venv venv
)

:: Activate venv
call venv\Scripts\activate

:: Install requirements
echo Installing dependencies...
pip install -r requirements.txt >nul 2>&1

:: Create uploads folder
if not exist static\uploads mkdir static\uploads

:: Run the app
echo.
echo Starting server at http://127.0.0.1:5000
echo Press Ctrl+C to stop
echo ==========================================
python app.py