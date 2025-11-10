@echo off
title Jarvis - System Check

echo.
echo ============================================
echo   JARVIS SYSTEM CHECK
echo ============================================
echo.

echo Checking Python...
python --version
if errorlevel 1 (
    echo [FAIL] Python not found!
    echo Install from: https://python.org
) else (
    echo [OK] Python installed
)
echo.

echo Checking pip...
pip --version
if errorlevel 1 (
    echo [FAIL] pip not found!
) else (
    echo [OK] pip installed
)
echo.

echo Checking virtual environment...
if exist "venv\" (
    echo [OK] Virtual environment exists
) else (
    echo [INFO] Virtual environment not created yet
)
echo.

echo Checking files...
if exist "gui.py" (
    echo [OK] gui.py found
) else (
    echo [FAIL] gui.py missing!
)

if exist "main.py" (
    echo [OK] main.py found
) else (
    echo [FAIL] main.py missing!
)

if exist "requirements.txt" (
    echo [OK] requirements.txt found
) else (
    echo [FAIL] requirements.txt missing!
)

if exist "modules\" (
    echo [OK] modules folder found
) else (
    echo [FAIL] modules folder missing!
)

if exist "config\config.json" (
    echo [OK] config.json found
) else (
    echo [FAIL] config.json missing!
)
echo.

echo ============================================
echo   CHECK COMPLETE
echo ============================================
echo.
echo If everything is OK, run start.bat
echo.
pause
