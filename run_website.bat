@echo off
cd /d "%~dp0"
title GlucoCare - Diabetes Prediction Website

echo ============================================
echo   GlucoCare - Diabetes Prediction Website
echo ============================================
echo.

if not exist ".venv\Scripts\python.exe" (
    echo Creating Python environment for the website...
    py -3 -m venv .venv
    if errorlevel 1 goto python_error
)

call ".venv\Scripts\activate.bat"

echo.
echo Installing or checking required packages...
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
if errorlevel 1 goto install_error

echo.
echo Starting website. Your browser will open automatically.
echo Keep this black window open while using the website.
echo To stop the website, close this window or press CTRL+C.
echo.
python app.py
goto end

:python_error
echo Could not create the environment. Please install Python 3.11 or newer and enable Add Python to PATH.
pause
goto end

:install_error
echo Package installation failed. Check your internet connection and try again.
pause

:end
