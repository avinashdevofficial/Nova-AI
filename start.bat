@echo off
echo Starting Personal AI...
echo.

:: Activate virtual environment if it exists
if exist venv\Scripts\activate.bat (
    call venv\Scripts\activate.bat
)

:: Start the server
python run.py

pause

