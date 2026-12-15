@echo off
cd /d "%~dp0"
echo Installing packages (first run only)...
python -m pip install -q -r requirements.txt
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0install.ps1"
echo.
pause
