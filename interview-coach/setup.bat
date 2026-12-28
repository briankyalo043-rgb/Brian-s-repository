@echo off
cd /d "%~dp0"
py -3 -m venv .venv || goto :fail
.venv\Scripts\python -m pip install --no-cache-dir -r requirements.txt || goto :fail
echo Setup done. Now run run.bat
pause
exit /b 0
:fail
echo Setup failed. Take a photo of the message above.
pause
exit /b 1
