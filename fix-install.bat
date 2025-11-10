@echo off
title Jarvis - Fix Installation for Python 3.14

echo.
echo ============================================
echo   JARVIS - FIXING INSTALLATION
echo   For Python 3.14
echo ============================================
echo.

echo Updating pip...
python -m pip install --upgrade pip
echo.

echo Activating virtual environment...
call venv\Scripts\activate.bat
echo.

echo Installing compatible packages...
echo This may take a few minutes...
echo.

pip install SpeechRecognition
pip install edge-tts
pip install gTTS
pip install pyautogui
pip install psutil
pip install pygetwindow
pip install pywin32
pip install pygame
pip install sounddevice
pip install soundfile
pip install requests
pip install colorama
pip install loguru

echo.
echo ============================================
echo   INSTALLATION COMPLETE!
echo ============================================
echo.
echo Now run start.bat to launch Jarvis
echo.
pause
