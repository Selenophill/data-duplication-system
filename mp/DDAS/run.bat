@echo off
echo ============================================
echo         Starting DDAS Application
echo ============================================
echo.

echo Activating virtual environment...
call ddas_env\Scripts\activate.bat

echo Starting Flask application...
echo.
echo The application will be available at:
echo - http://localhost:5000
echo - http://127.0.0.1:5000
echo.
echo Press Ctrl+C to stop the application
echo ============================================
echo.

python app.py