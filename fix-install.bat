@echo off
title Jarvis - Fix Installation for Python 3.12+

echo.
echo ============================================
echo   JARVIS - FIXING PYGAME INSTALLATION
echo   For Python 3.12 and higher
echo ============================================
echo.

echo [1/5] Updating pip...
python -m pip install --upgrade pip
if errorlevel 1 (
    echo [ERROR] Failed to upgrade pip!
    pause
    exit /b 1
)
echo [OK] pip updated!
echo.

echo [2/5] Activating virtual environment...
call venv\Scripts\activate.bat
if errorlevel 1 (
    echo [ERROR] Failed to activate virtual environment!
    pause
    exit /b 1
)
echo [OK] Virtual environment activated!
echo.

echo [3/5] Installing setuptools (fixes distutils error)...
pip install --upgrade setuptools wheel
if errorlevel 1 (
    echo [ERROR] Failed to install setuptools!
    pause
    exit /b 1
)
echo [OK] setuptools installed!
echo.

echo [4/5] Clearing pip cache (ensures fresh pygame installation)...
pip cache purge
echo [OK] Cache cleared!
echo.

echo [5/5] Installing pygame and all dependencies...
echo This may take a few minutes...
echo.

REM Install pygame 2.5.0+ (compatible with Python 3.12+)
pip install --no-cache-dir pygame>=2.5.0
if errorlevel 1 (
    echo.
    echo [ERROR] Failed to install pygame!
    echo.
    echo Please try these manual steps:
    echo   1. pip install --upgrade setuptools wheel
    echo   2. pip cache purge
    echo   3. pip install --no-cache-dir pygame
    echo.
    pause
    exit /b 1
)

REM Install all other requirements
pip install --no-cache-dir -r requirements.txt
if errorlevel 1 (
    echo [WARNING] Some packages failed to install
)

echo.
echo ============================================
echo   INSTALLATION COMPLETE!
echo ============================================
echo.
echo The distutils error has been fixed by:
echo   - Installing setuptools (provides distutils)
echo   - Clearing pip cache
echo   - Installing pygame 2.5.0+ (no distutils dependency)
echo.
echo Now run start.bat to launch Jarvis
echo.
pause
