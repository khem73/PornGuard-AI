@echo off
cd /d "%~dp0"
echo.
echo WARNING: PRIVATE / OWNER-CONTROLLED AI TESTING ONLY
echo --------------------------------------------------
echo NudeNet model licensing is unresolved.
echo Do NOT publish, upload to a store, or share the resulting archive.
echo.
set /p CONFIRM=Type PRIVATE to download the model and continue: 
if /I not "%CONFIRM%"=="PRIVATE" goto :cancel
echo.
echo Downloading pinned ONNX Runtime and NudeNet model...
python build.py deps || goto :error
echo.
python build.py check || goto :error
echo.
python build.py private-ai-zip || goto :error
echo.
echo The archive is in dist\private-testing\ and is NOT cleared for redistribution.
pause
exit /b 0

:cancel
echo Cancelled. No model download was started.
pause
exit /b 0

:error
echo.
echo Private testing build failed. Read the messages above.
pause
exit /b 1
