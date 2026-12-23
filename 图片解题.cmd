@echo off
setlocal
python "%~dp0solve.py" "%~1"
if errorlevel 1 pause
