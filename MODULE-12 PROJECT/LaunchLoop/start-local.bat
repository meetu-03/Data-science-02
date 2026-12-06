@echo off
set "PROJECT_ROOT=%~dp0"
start "LaunchLoop API" /D "%PROJECT_ROOT%backend" cmd /k python -m uvicorn app:app --reload --host 127.0.0.1 --port 8000
start "LaunchLoop Web" /D "%PROJECT_ROOT%" cmd /k npm run dev -- --host=127.0.0.1 --port=5173
timeout /t 4 /nobreak >nul
start "" http://localhost:5173/
