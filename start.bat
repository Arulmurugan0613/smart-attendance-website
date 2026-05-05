@echo off
REM Smart Attendance System - Quick Start Script
REM For Windows

echo ==========================================
echo Smart Attendance System - Quick Start
echo ==========================================
echo.

REM Check Python version
echo Checking Python version...
python --version

if %errorlevel% neq 0 (
    echo X Python is not installed. Please install Python 3.8 or higher.
    pause
    exit /b 1
)

echo √ Python found
echo.

REM Create virtual environment
if not exist "venv" (
    echo Creating virtual environment...
    python -m venv venv
    echo √ Virtual environment created
) else (
    echo √ Virtual environment already exists
)

echo.

REM Activate virtual environment
echo Activating virtual environment...
call venv\Scripts\activate.bat

echo √ Virtual environment activated
echo.

REM Upgrade pip
echo Upgrading pip...
python -m pip install --upgrade pip setuptools wheel

echo.

REM Install dependencies
echo Installing dependencies...
echo This may take 5-10 minutes...
pip install -r requirements.txt

if %errorlevel% neq 0 (
    echo X Failed to install dependencies
    pause
    exit /b 1
)

echo √ Dependencies installed
echo.

REM Create directories
if not exist "dataset" mkdir dataset
if not exist "attendance" mkdir attendance

echo √ Directories created
echo.

REM Start application
echo ==========================================
echo Starting Smart Attendance System...
echo ==========================================
echo.
echo Access the application at: http://localhost:5000
echo Press Ctrl+C to stop the server
echo.

python app.py

pause
