@echo off
echo ====================================
echo   PredictaGuard 2.0 — Launch
echo ====================================

echo Starting 3 processes...

:: 1. Backend
start "PredictaGuard Backend" cmd /k "cd /d %~dp0 && call venv\Scripts\activate && uvicorn backend.main:app --reload --port 8000"

:: 2. Frontend
start "PredictaGuard Frontend" cmd /k "cd /d %~dp0\frontend && npm run dev"

:: Wait for backend to start
timeout /t 4 /nobreak >nul

:: 3. Simulator
start "PredictaGuard Simulator" cmd /k "cd /d %~dp0 && call venv\Scripts\activate && python scripts\run_simulator.py --domain all"

echo.
echo All 3 processes launched:
echo   - Backend:   http://localhost:8000
echo   - Frontend:  http://localhost:5173
echo   - Simulator: running (all domains)
echo.
pause
