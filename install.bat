@echo off
echo Installing Jarvis Assistant...
echo.

python -m venv venv
call venv\Scripts\activate.bat
pip install -r requirements.txt

echo.
echo Installation complete!
echo Run start.bat to launch Jarvis
pause
