@echo off
title Jarvis Voice Assistant - Startup

echo.
echo ============================================
echo   JARVIS VOICE ASSISTANT - STARTING...
echo ============================================
echo.

REM Check Python
echo [1/5] Checking Python installation...
python --version
if errorlevel 1 (
    echo.
    echo [ERROR] Python is NOT installed!
    echo.
    echo Please install Python 3.10 or higher from:
    echo https://www.python.org/downloads/
    echo.
    echo IMPORTANT: Check "Add Python to PATH" during installation!
    echo.
    pause
    exit /b 1
)
echo [OK] Python found!
echo.

REM Check/Create venv
if not exist "venv\" (
    echo [2/5] Creating virtual environment...
    python -m venv venv
    if errorlevel 1 (
        echo [ERROR] Failed to create virtual environment!
        pause
        exit /b 1
    )
    echo [OK] Virtual environment created!
) else (
    echo [2/5] Virtual environment already exists
)
echo.

REM Activate venv
echo [3/5] Activating virtual environment...
call venv\Scripts\activate.bat
if errorlevel 1 (
    echo [ERROR] Failed to activate virtual environment!
    pause
    exit /b 1
)
echo [OK] Virtual environment activated!
echo.

REM Install dependencies
echo [4/5] Checking dependencies...
python -c "import pygame" >nul 2>&1
if errorlevel 1 (
    echo Dependencies not found. Installing...
    echo This will take 2-5 minutes. Please wait...
    echo.
    pip install -r requirements.txt
    if errorlevel 1 (
        echo.
        echo [ERROR] Failed to install dependencies!
        echo.
        echo Try manually:
        echo   1. Open Command Prompt in this folder
        echo   2. Run: venv\Scripts\activate
        echo   3. Run: pip install -r requirements.txt
        echo.
        pause
        exit /b 1
    )
    echo.
    echo [OK] Dependencies installed!
) else (
    echo [OK] Dependencies already installed!
)
echo.

REM Create folders
if not exist "logs\" mkdir logs
if not exist "models\" mkdir models

REM Launch GUI
echo [5/5] Launching Jarvis GUI...
echo.
echo ============================================
echo   Starting application...
echo   Please wait for the window to appear
echo ============================================
echo.

python gui.py

if errorlevel 1 (
    echo.
    echo ============================================
    echo [ERROR] Application crashed!
    echo ============================================
    echo.
    echo Possible solutions:
    echo   1. Check logs\ folder for error details
    echo   2. Make sure microphone is connected
    echo   3. Try running: python gui.py
    echo.
    pause
) else (
    echo.
    echo Application closed normally.
)
