@echo off
setlocal DisableDelayedExpansion
cd /d "%~dp0"
if errorlevel 1 goto folder_error
if not exist "requirements-windows.txt" goto extracted_error
if not exist "app.py" goto extracted_error
if exist ".venv\Scripts\python.exe" goto check_venv

echo [1/3] Creating the project environment with 64-bit Python 3.12...
py -3.12 -c "import sys,platform; sys.exit(0 if platform.machine().upper() in ('AMD64','X86_64') and sys.maxsize > 2**32 else 1)" >nul 2>&1
if errorlevel 1 goto python_error
py -3.12 -m venv ".venv"
if errorlevel 1 goto venv_error

:check_venv
".venv\Scripts\python.exe" -c "import sys,platform; sys.exit(0 if sys.version_info[:2] == (3,12) and platform.machine().upper() in ('AMD64','X86_64') and sys.maxsize > 2**32 else 1)" >nul 2>&1
if errorlevel 1 goto venv_error
if not exist ".research" mkdir ".research"
if not exist ".research" goto folder_error

echo [2/3] Installing pinned Windows dependencies. Internet access is needed.
".venv\Scripts\python.exe" -m pip --disable-pip-version-check --log ".research\windows-setup.log" install --only-binary=:all: -r "requirements-windows.txt"
if errorlevel 1 goto pip_error
".venv\Scripts\python.exe" -m pip check
if errorlevel 1 goto pip_error

echo [3/3] Checking project files, financial data and local storage...
".venv\Scripts\python.exe" local_dashboard.py --check
if errorlevel 1 goto check_error
echo.
echo Setup complete. Press any key, then double-click start_windows.bat.
pause >nul
exit /b 0

:python_error
echo ERROR: 64-bit Python 3.12 and the Python launcher ^(py^) are required.
echo See WINDOWS_GUIDE.md. Install Python, reopen this folder, and run setup again.
goto failed
:venv_error
echo ERROR: Could not create or use the Windows Python environment.
echo If .venv came from another computer or Python version, rename it to .venv-old and retry.
echo Use a writable, fully extracted folder on this computer.
goto failed
:folder_error
echo ERROR: This project folder could not be opened or written to.
echo Extract the ZIP to a writable folder in Documents or Downloads and retry.
goto failed
:extracted_error
echo ERROR: Project files are missing. Use Extract All on the full TechScope ZIP first.
goto failed
:pip_error
echo ERROR: Dependency installation failed. Check the pip message above and internet access.
echo Detailed log: .research\windows-setup.log
goto failed
:check_error
echo ERROR: The project check failed. See the message above and WINDOWS_GUIDE.md.
:failed
pause
exit /b 1
