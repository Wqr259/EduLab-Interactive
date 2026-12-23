@echo off
setlocal
cd /d "%~dp0"
set "EDULAB_PROVIDER=session"
if exist ".venv\Scripts\python.exe" (
    ".venv\Scripts\python.exe" server.py
) else (
    python server.py
)
if errorlevel 1 pause
