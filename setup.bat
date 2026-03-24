@echo off
echo ====================================
echo   PredictaGuard 2.0 — Setup
echo ====================================

echo [1/6] Creating virtual environment...
python -m venv venv

echo [2/6] Activating virtual environment...
call venv\Scripts\activate

echo [3/6] Installing Python dependencies...
pip install -r requirements.txt

echo [4/6] Creating .env from template...
if not exist .env copy .env.example .env

echo [5/6] Creating model directory...
if not exist backend\ml\saved_models mkdir backend\ml\saved_models

echo [6/6] Training ML models...
python scripts\train_models.py

echo.
echo [7/7] Installing frontend dependencies...
cd frontend
call npm install
cd ..

echo.
echo ====================================
echo   Setup complete!
echo   Run start.bat to launch.
echo ====================================
pause
