@echo off
echo ============================================
echo    DDAS - Setup and Installation Script
echo ============================================
echo.

echo [1/5] Checking Python installation...
python --version
if %errorlevel% neq 0 (
    echo ERROR: Python is not installed or not in PATH!
    echo Please install Python 3.8+ from: https://www.python.org/downloads/
    pause
    exit /b 1
)

echo [2/5] Creating virtual environment...
python -m venv ddas_env
if %errorlevel% neq 0 (
    echo ERROR: Failed to create virtual environment!
    pause
    exit /b 1
)

echo [3/5] Activating virtual environment...
call ddas_env\Scripts\activate.bat

echo [4/5] Installing Python dependencies...
pip install -r requirements.txt
if %errorlevel% neq 0 (
    echo ERROR: Failed to install dependencies!
    pause
    exit /b 1
)

echo [5/5] Setup complete!
echo.
echo ============================================
echo            NEXT STEPS:
echo ============================================
echo 1. Set up MySQL database (see README.md)
echo 2. Update password in app.py
echo 3. Run: python app.py
echo 4. Open: http://localhost:5000
echo ============================================
echo.
pause