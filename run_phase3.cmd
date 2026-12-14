@cd C:\Users\Admin\AppData\Local\Claude-3p\local-agent-mode-sessions\a9be9d85\00000000\3786039e\outputs
@if not exist venv python -m venv venv
@call venv\Scripts\activate
@pip install opencv-python-headless numpy -q 2>&1 | find "Successfully" >nul
@echo.
@echo Starting Flask application...
@timeout /t 2 /nobreak >nul
@python app.py > server.log 2>&1 &
@timeout /t 3 /nobreak >nul
@echo.
@echo Running Phase 3 test suite...
@python test_phase3.py
@timeout /t 2 /nobreak >nul
@taskkill /f /im python.exe >nul 2>&1
@echo.
@echo Test complete - server stopped
@if exist server.log type server.log