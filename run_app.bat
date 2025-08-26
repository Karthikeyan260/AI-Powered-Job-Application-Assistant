@echo off
REM AI-Powered Job Application Assistant Launcher for Windows
REM This script helps you set up and run the application

echo.
echo ============================================================
echo     🤖 AI-Powered Job Application Assistant
echo ============================================================
echo.

REM Check if Python is available
python --version >nul 2>&1
if errorlevel 1 (
    echo ❌ Python is not installed or not in PATH
    echo Please install Python 3.8+ from https://python.org
    pause
    exit /b 1
)

echo ✅ Python found
python --version

REM Check if pip is available
python -m pip --version >nul 2>&1
if errorlevel 1 (
    echo ❌ pip is not available
    echo Please ensure pip is installed with Python
    pause
    exit /b 1
)

echo ✅ pip found

REM Install requirements
echo.
echo 📦 Installing/updating dependencies...
python -m pip install -r requirements.txt

if errorlevel 1 (
    echo ❌ Failed to install dependencies
    echo Please check your internet connection and try again
    pause
    exit /b 1
)

echo ✅ Dependencies installed successfully

REM Test the setup
echo.
echo 🧪 Testing application setup...
python test_setup.py

if errorlevel 1 (
    echo ❌ Setup test failed
    echo Please check the error messages above
    pause
    exit /b 1
)

REM Run the application
echo.
echo 🚀 Starting AI Job Application Assistant...
echo.
echo The application will open in your default web browser
echo Press Ctrl+C to stop the application
echo.

streamlit run ai_job_assistant.py

pause
