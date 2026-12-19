@echo off
cd /d "%~dp0"
echo Building the model-free public beta package...
python build.py zip --profile public || goto :error
echo.
echo Public beta ZIP created in dist\.
pause
exit /b 0

:error
echo.
echo Build failed. Read the messages above.
pause
exit /b 1