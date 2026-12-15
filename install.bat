@echo off
REM =====================
REM RED-BULLFROG v1.0.0 - Windows Batch Installation Script
REM =====================
setlocal EnableDelayedExpansion

title RED-BULLFROG Installer
color 0A

set "SCRIPT_DIR=%~dp0"
set "VENV_DIR=%SCRIPT_DIR%venv"
set "LOG_FILE=%SCRIPT_DIR%install.log"

echo.
echo ============================================================
echo   RED-BULLFROG v1.0.0 - Installation
echo ============================================================
echo.

REM ---------- CHECK PYTHON ----------
echo [INFO] Checking Python installation...

where python >nul 2>&1
if %ERRORLEVEL% NEQ 0 (
    echo [ERROR] Python not found in PATH!
    echo [ERROR] Please install Python 3.8+ from https://python.org
    pause
    exit /b 1
)

for /f "tokens=2" %%i in ('python --version 2^>^&1') do set "PY_VERSION=%%i"
echo [OK] Found Python %PY_VERSION%

python -c "import sys; sys.exit(0 if sys.version_info >= (3,8) else 1)"
if %ERRORLEVEL% NEQ 0 (
    echo [ERROR] Python 3.8+ required. Found: %PY_VERSION%
    pause
    exit /b 1
)
echo [OK] Python version OK

REM ---------- CREATE VENV ----------
echo.
echo [INFO] Creating virtual environment at %VENV_DIR%...

if exist "%VENV_DIR%" (
    echo [WARN] Virtual environment already exists. Skipping creation.
) else (
    python -m venv "%VENV_DIR%"
    if %ERRORLEVEL% NEQ 0 (
        echo [ERROR] Failed to create virtual environment
        pause
        exit /b 1
    )
    echo [OK] Virtual environment created
)

REM ---------- ACTIVATE VENV ----------
echo.
echo [INFO] Activating virtual environment...
call "%VENV_DIR%\Scripts\activate.bat"
if %ERRORLEVEL% NEQ 0 (
    echo [ERROR] Failed to activate virtual environment
    pause
    exit /b 1
)
echo [OK] Virtual environment activated

REM ---------- UPGRADE PIP ----------
echo.
echo [INFO] Upgrading pip...
python -m pip install --upgrade pip setuptools wheel --quiet
echo [OK] pip upgraded

REM ---------- INSTALL DEPENDENCIES ----------
echo.
echo [INFO] Installing Python dependencies...

if not exist "%SCRIPT_DIR%requirements.txt" (
    echo [ERROR] requirements.txt not found in %SCRIPT_DIR%
    pause
    exit /b 1
)

pip install -r "%SCRIPT_DIR%requirements.txt" --quiet
if %ERRORLEVEL% NEQ 0 (
    echo [ERROR] Failed to install dependencies
    pause
    exit /b 1
)
echo [OK] Python dependencies installed

REM ---------- VERIFY ----------
echo.
echo [INFO] Verifying installation...

if exist "%SCRIPT_DIR%requirements-check.py" (
    python "%SCRIPT_DIR%requirements-check.py"
    if %ERRORLEVEL% NEQ 0 (
        echo [WARN] Some optional dependencies are missing
    ) else (
        echo [OK] Dependency check passed
    )
) else (
    echo [WARN] requirements-check.py not found, skipping verification
)

REM ---------- CREATE LAUNCHER ----------
echo.
echo [INFO] Creating launcher script...

(
    echo @echo off
    echo call "%VENV_DIR%\Scripts\activate.bat"
    echo python "%SCRIPT_DIR%red_bullfrog.py" %%*
) > "%SCRIPT_DIR%run.bat"

echo [OK] Launcher created: %SCRIPT_DIR%run.bat

REM ---------- DONE ----------
echo.
echo ============================================================
echo   Installation Complete!
echo ============================================================
echo.
echo   To run RED-BULLFROG:
echo     run.bat
echo.
echo   Or manually:
echo     venv\Scripts\activate.bat
echo     python red_bullfrog.py
echo.
echo   Install log: %LOG_FILE%
echo.

pause
endlocal
exit /b 0
