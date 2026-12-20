@echo off
setlocal DisableDelayedExpansion
cd /d "%~dp0"
if errorlevel 1 goto failed
if not exist ".venv\Scripts\python.exe" goto setup_required

echo Qwen setup will download about 1.15 GB from Hugging Face and GitHub.
echo Close this window to cancel. Press any key to download and verify both files.
pause >nul
".venv\Scripts\python.exe" windows_model.py setup
if errorlevel 1 goto failed
echo.
echo Model setup complete. Press any key, then double-click start_qwen_windows.bat.
pause >nul
exit /b 0

:setup_required
echo ERROR: Run setup_windows.bat successfully before configuring the model.
:failed
echo See WINDOWS_GUIDE.md for help with downloads and verification errors.
pause
exit /b 1
