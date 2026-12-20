@echo off
setlocal DisableDelayedExpansion
cd /d "%~dp0"
if errorlevel 1 goto failed
if not exist ".venv\Scripts\python.exe" goto setup_required
".venv\Scripts\python.exe" local_dashboard.py --with-model
if errorlevel 1 goto failed
exit /b 0

:setup_required
echo ERROR: Run setup_windows.bat in this project folder first.
:failed
echo See WINDOWS_GUIDE.md for local startup and port checks.
pause
exit /b 1
