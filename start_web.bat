@echo off
echo ============================================================
echo VISTA Face Recognition - Web Interface
echo ============================================================
echo.
echo Activating virtual environment...
call venv\Scripts\activate.bat
echo.
echo Starting web server...
echo.
echo Open your browser and go to: http://localhost:5000
echo.
echo Press Ctrl+C to stop the server
echo ============================================================
echo.
python app.py
