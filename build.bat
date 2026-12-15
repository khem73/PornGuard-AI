@echo off
cd /d "%~dp0"
echo Downloading the AI files (first run only)...
python build.py deps || goto :error
echo.
python build.py check || goto :error
echo.
python build.py zip || goto :error
echo.
pause
exit /b 0

:error
echo.
echo Build failed. Read the messages above.
pause
exit /b 1
