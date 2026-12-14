@echo off
cd C:\Users\Admin\AppData\Local\Claude-3p\local-agent-mode-sessions\a9be9d85\00000000\3786039e\outputs
if not exist venv python -m venv venv
call venv\Scripts\activate
pip install -r requirements.txt 2>&1 | find "Successfully" >nul
echo.
echo Starting Smart PPE Server...
echo.
echo Open your browser at: http://127.0.0.1:5000
echo.
echo Press Ctrl+C to stop the server when done.
echo.
python app.py