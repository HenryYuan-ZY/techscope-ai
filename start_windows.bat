@echo off
setlocal DisableDelayedExpansion
cd /d "%~dp0"
if errorlevel 1 goto failed
if not exist ".venv\Scripts\python.exe" goto setup_required
".venv\Scripts\python.exe" local_dashboard.py
if errorlevel 1 goto failed
exit /b 0

:setup_required
echo ERROR: Setup is required. Double-click setup_windows.bat first.
:failed
echo See WINDOWS_GUIDE.md. Keep the exact error text if asking for help.
pause
exit /b 1
