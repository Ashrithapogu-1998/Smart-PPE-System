@echo off
echo ==========================================
echo Smart PPE Safety System - Phase 1 Setup
echo ==========================================
echo.

:: Check Python
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo Error: Python is not installed or not in PATH
    pause
    exit /b 1
)

:: Create virtual environment if not exists
if not exist venv (
    echo Creating virtual environment...
    python -m venv venv
)

:: Activate virtual environment
call venv\Scripts\activate

:: Install dependencies
echo Installing dependencies...
pip install -r requirements.txt >nul 2>&1
if %errorlevel% neq 0 (
    echo Warning: Some dependencies may already be installed
)

:: Create necessary directories
echo Creating directories...
mkdir static/uploads .flask_session_data templates

:: Initialize database
echo Initializing database...
python app.py >nul 2>&1 || true

:: Start the application
echo.
echo Starting Smart PPE Server...
echo.
echo Access the application at: http://127.0.0.1:5000
echo.
echo Press Ctrl+C to stop the server
echo.

python app.py
