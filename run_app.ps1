# AI-Powered Job Application Assistant Launcher for Windows PowerShell
# This script helps you set up and run the application

Write-Host ""
Write-Host "============================================================"
Write-Host "     🤖 AI-Powered Job Application Assistant" -ForegroundColor Cyan
Write-Host "============================================================"
Write-Host ""

# Check if Python is available
try {
    $pythonVersion = python --version 2>&1
    if ($LASTEXITCODE -ne 0) {
        throw "Python not found"
    }
    Write-Host "✅ Python found: $pythonVersion" -ForegroundColor Green
} catch {
    Write-Host "❌ Python is not installed or not in PATH" -ForegroundColor Red
    Write-Host "Please install Python 3.8+ from https://python.org" -ForegroundColor Yellow
    Read-Host "Press Enter to exit"
    exit 1
}

# Check if pip is available
try {
    $pipVersion = python -m pip --version 2>&1
    if ($LASTEXITCODE -ne 0) {
        throw "pip not found"
    }
    Write-Host "✅ pip found" -ForegroundColor Green
} catch {
    Write-Host "❌ pip is not available" -ForegroundColor Red
    Write-Host "Please ensure pip is installed with Python" -ForegroundColor Yellow
    Read-Host "Press Enter to exit"
    exit 1
}

# Install requirements
Write-Host ""
Write-Host "📦 Installing/updating dependencies..." -ForegroundColor Yellow
try {
    python -m pip install -r requirements.txt
    if ($LASTEXITCODE -ne 0) {
        throw "Failed to install dependencies"
    }
    Write-Host "✅ Dependencies installed successfully" -ForegroundColor Green
} catch {
    Write-Host "❌ Failed to install dependencies" -ForegroundColor Red
    Write-Host "Please check your internet connection and try again" -ForegroundColor Yellow
    Read-Host "Press Enter to exit"
    exit 1
}

# Test the setup
Write-Host ""
Write-Host "🧪 Testing application setup..." -ForegroundColor Yellow
try {
    python test_setup.py
    if ($LASTEXITCODE -ne 0) {
        throw "Setup test failed"
    }
} catch {
    Write-Host "❌ Setup test failed" -ForegroundColor Red
    Write-Host "Please check the error messages above" -ForegroundColor Yellow
    Read-Host "Press Enter to exit"
    exit 1
}

# Run the application
Write-Host ""
Write-Host "🚀 Starting AI Job Application Assistant..." -ForegroundColor Green
Write-Host ""
Write-Host "The application will open in your default web browser" -ForegroundColor Cyan
Write-Host "Press Ctrl+C to stop the application" -ForegroundColor Yellow
Write-Host ""

# Start Streamlit
try {
    streamlit run ai_job_assistant.py
} catch {
    Write-Host "❌ Failed to start the application" -ForegroundColor Red
    Write-Host "Error: $_" -ForegroundColor Red
    Read-Host "Press Enter to exit"
    exit 1
}
