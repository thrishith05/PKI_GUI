@echo off
REM Mini PKI System - Setup Script for Windows
REM This script will install dependencies and prepare the environment

echo ==========================================
echo   Mini PKI System - Setup Script
echo ==========================================
echo.

REM Check Python
echo Checking Python installation...
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo X Error: Python is not installed or not in PATH
    echo   Please install Python 3.6 or higher from python.org
    pause
    exit /b 1
)

python --version
echo + Python is installed

REM Check pip
echo.
echo Checking pip installation...
pip --version >nul 2>&1
if %errorlevel% neq 0 (
    echo X Error: pip is not installed
    echo   Please install pip
    pause
    exit /b 1
)
echo + pip is installed

REM Install dependencies
echo.
echo Installing dependencies...
pip install -r requirements.txt

if %errorlevel% neq 0 (
    echo X Error installing dependencies
    pause
    exit /b 1
)
echo + Dependencies installed successfully

REM Create directories
echo.
echo Creating required directories...
if not exist "ca" mkdir ca
if not exist "server" mkdir server
echo + Directories created

echo.
echo ==========================================
echo   Setup Complete!
echo ==========================================
echo.
echo To run the application:
echo   python main.py
echo.
echo For a quick guide, see QUICKSTART.md
echo For detailed information, see README.md
echo.
pause

