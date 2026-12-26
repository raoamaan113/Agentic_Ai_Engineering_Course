@echo off
cd /d "%~dp0"

echo Starting University Student Facilitation Bot...
py -3 app\main.py

if errorlevel 1 (
    echo.
    echo Application encountered an error.
    pause
)
