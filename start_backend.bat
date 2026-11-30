@echo off
echo ========================================================
echo   Launching DR-MARVEL-V2 Backend (FastAPI on Port 8000)
echo ========================================================
cd /d "%~dp0backend"
python -m uvicorn main:app --reload --port 8000 --host 0.0.0.0
pause
