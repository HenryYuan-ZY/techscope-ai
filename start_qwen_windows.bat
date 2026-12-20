@echo off
setlocal DisableDelayedExpansion
cd /d "%~dp0"
if errorlevel 1 goto failed
if not exist ".venv\Scripts\python.exe" goto setup_required
".venv\Scripts\python.exe" windows_model.py start
if errorlevel 1 goto failed
exit /b 0

:setup_required
echo ERROR: Run setup_windows.bat and then setup_qwen_windows.bat first.
:failed
echo See WINDOWS_GUIDE.md. Rules mode remains available in the Dashboard.
pause
exit /b 1
