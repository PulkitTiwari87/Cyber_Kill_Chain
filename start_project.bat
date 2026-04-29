@echo off
echo ========================================================
echo       CYBER KILL CHAIN ANALYSIS STARTUP SCRIPT
echo ========================================================
echo.

:: Check if backend dependencies are installed
echo Checking Python dependencies...
cd backend
python -c "import fastapi, uvicorn, sklearn, pydantic, websockets" >nul 2>&1
IF %ERRORLEVEL% NEQ 0 (
    echo Installing backend requirements...
    pip install -r requirements.txt
)
cd ..

:: Check if frontend node_modules exist
echo Checking Node.js dependencies...
cd frontend
if not exist "node_modules" (
    echo Installing frontend dependencies...
    call npm install
)
cd ..

echo.
echo Starting FastAPI Backend...
start cmd /k "cd backend && title FastAPI Backend && uvicorn main:app --reload --port 8000"

echo.
echo Starting React Dashboard...
start cmd /k "cd frontend && title React Frontend && npm run dev"

echo.
echo ========================================================
echo [SUCCESS] Application is starting!
echo Backend API running at: http://localhost:8000
echo WebSocket stream at: ws://localhost:8000/ws/stream
echo Frontend running at: http://localhost:5173
echo ========================================================
echo.
pause
