@echo off
title Lunar SCADA AI System Launcher

echo ==============================
echo   STARTING BACKEND SERVER
echo ==============================

cd backend

if exist venv\Scripts\activate (
    call venv\Scripts\activate
)

start cmd /k "uvicorn app.main:app --reload --host 127.0.0.1 --port 8005"

cd ..

echo.
echo ==============================
echo   STARTING FRONTEND SERVER
echo ==============================

cd frontend\rover-frontend

start cmd /k "npm run dev"

cd ..\..

echo.
echo ==============================
echo   SYSTEM RUNNING
echo ==============================
echo Backend:   http://localhost:8005
echo Frontend:  http://localhost:3000
echo WebSocket: ws://localhost:8005/ws/scada
echo ==============================

pause
