@echo off
cd C:\Users\Admin\AppData\Local\Claude-3p\local-agent-mode-sessions\a9be9d85\00000000\3786039e\outputs
if not exist venv python -m venv venv
call venv\Scripts\activate
pip install flask flask-cors 2>&1 | find "Successfully" >nul
echo.
echo Starting Smart PPE Server...
echo Access at: http://127.0.0.1:5000
timeout /t 2 /nobreak >nul
start "" python app.py
timeout /t 3 /nobreak >nul
echo.
echo To stop: close this window or find python process and terminate it