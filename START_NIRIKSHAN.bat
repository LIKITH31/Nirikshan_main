@echo off
echo ========================================
echo    NIRIKSHAN - Enhanced Accident Detection
echo    With AI-Powered Severity Analysis
echo ========================================
echo.

echo [1/4] Checking Python dependencies...
cd backend
pip install -r requirements.txt --quiet
if %errorlevel% neq 0 (
    echo ERROR: Failed to install Python dependencies
    pause
    exit /b 1
)

echo [2/4] Starting Backend Server...
start "Nirikshan Backend" cmd /k "echo Backend Server Starting... && uvicorn app.app:app --host 0.0.0.0 --port 8000 --reload"
timeout /t 5 /nobreak >nul

echo [3/4] Setting up Frontend Database...
cd ..\frontend
set DATABASE_URL=file:./dev.db
set NEXTAUTH_SECRET=nirikshan-secret-key-12345-production-ready
set NEXTAUTH_URL=http://localhost:3001
set NEXT_PUBLIC_API_URL=http://localhost:8000

npx prisma generate --silent
npx prisma db push --force-reset --accept-data-loss --skip-generate

echo [4/4] Starting Frontend Server...
start "Nirikshan Frontend" cmd /k "echo Frontend Server Starting... && npm run dev"

echo.
echo ========================================
echo    NIRIKSHAN SYSTEM STARTED!
echo ========================================
echo.
echo Backend API:     http://localhost:8000
echo Frontend App:    http://localhost:3001
echo API Docs:        http://localhost:8000/docs
echo.
echo Both servers are starting in separate windows...
echo Wait 10-15 seconds for full startup.
echo.
echo Press any key to open the application...
pause >nul

start http://localhost:3001
start http://localhost:8000

echo.
echo System is running! Close this window when done.
echo To stop servers, close the Backend and Frontend windows.
pause
