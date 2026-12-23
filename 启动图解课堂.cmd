@echo off
setlocal
for /f "usebackq delims=" %%D in (`powershell.exe -NoProfile -Command "(Get-AppxPackage OpenAI.Codex).InstallLocation"`) do if exist "%%D\app\resources\codex.exe" set "CODEX_APP_RUNTIME_CLI_PATH=%%D\app\resources\codex.exe"
python "%~dp0server.py"
if errorlevel 1 pause
