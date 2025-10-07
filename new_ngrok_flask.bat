@echo off
REM ================================
REM Start Flask + ngrok for Streetwear Syndicate (no venv)
REM ================================

cd /d "C:\Users\Administrator\Downloads\Streetwear Syndicate na binigay saken"

echo Starting Flask server...
start cmd /k "python app.py"

timeout /t 5 /nobreak >nul

echo Starting ngrok tunnel on port 5000...
start cmd /k "ngrok http 5000"

echo Both Flask and ngrok are now running!
pause
