@echo off
cd /d "%~dp0"
echo.
echo PornGuard AI - MODEL-FREE REVIEW CANDIDATE
echo ------------------------------------------
echo This build excludes NudeNet and ONNX Runtime.
echo AI image detection and video-frame analysis will be unavailable.
echo This is a review candidate, not automatic approval for public release.
echo.
python build.py model-free-candidate || goto :error
echo.
echo Candidate ZIP:
echo See the exact model-free review candidate ZIP path printed above.
echo.
echo Review remaining third-party licences and the V031 release gates before sharing.
pause
exit /b 0

:error
echo.
echo Build failed. Read the messages above.
pause
exit /b 1
