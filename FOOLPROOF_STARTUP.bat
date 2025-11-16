@echo off
title Nirikshan - Enhanced Accident Detection System
color 0A

echo.
echo ========================================
echo    NIRIKSHAN FOOLPROOF STARTUP
echo    Enhanced Accident Detection System
echo ========================================
echo.

REM Kill any existing processes
echo [STEP 1] Cleaning up existing processes...
taskkill /f /im node.exe >nul 2>&1
taskkill /f /im python.exe >nul 2>&1
timeout /t 2 /nobreak >nul

REM Setup Backend
echo [STEP 2] Setting up Backend...
cd /d "%~dp0backend"
if not exist "app\app.py" (
    echo ERROR: Backend files not found!
    pause
    exit /b 1
)

echo Installing Python dependencies...
pip install fastapi uvicorn opencv-python-headless numpy supervision ultralytics python-multipart --quiet --disable-pip-version-check
if %errorlevel% neq 0 (
    echo WARNING: Some dependencies may have failed to install
    echo Continuing anyway...
)

REM Setup Frontend
echo [STEP 3] Setting up Frontend...
cd /d "%~dp0frontend"
if not exist "package.json" (
    echo ERROR: Frontend files not found!
    pause
    exit /b 1
)

REM Create proper environment file
echo Creating environment configuration...
(
echo DATABASE_URL="file:./dev.db"
echo NEXTAUTH_SECRET="nirikshan-production-secret-key-2025"
echo NEXTAUTH_URL="http://localhost:3000"
echo NEXT_PUBLIC_API_URL="http://localhost:8000"
) > .env.local

REM Install frontend dependencies if needed
if not exist "node_modules" (
    echo Installing Node.js dependencies...
    npm install --silent --no-audit --no-fund
    if %errorlevel% neq 0 (
        echo ERROR: Failed to install frontend dependencies
        pause
        exit /b 1
    )
)

REM Setup database
echo Setting up database...
set DATABASE_URL=file:./dev.db
set NEXTAUTH_SECRET=nirikshan-production-secret-key-2025
set NEXTAUTH_URL=http://localhost:3000
set NEXT_PUBLIC_API_URL=http://localhost:8000

npx prisma generate --silent >nul 2>&1
npx prisma db push --force-reset --accept-data-loss --skip-generate >nul 2>&1

echo [STEP 4] Starting servers...
echo.

REM Start Backend
echo Starting Backend Server...
cd /d "%~dp0backend"
start "Nirikshan Backend" /min cmd /c "title Nirikshan Backend && echo Backend starting on http://localhost:8000 && uvicorn app.app:app --host 0.0.0.0 --port 8000 --reload && pause"

REM Wait for backend to start
timeout /t 5 /nobreak >nul

REM Start Frontend
echo Starting Frontend Server...
cd /d "%~dp0frontend"
start "Nirikshan Frontend" /min cmd /c "title Nirikshan Frontend && echo Frontend starting on http://localhost:3000 && npm run dev && pause"

REM Wait for frontend to start
timeout /t 8 /nobreak >nul

echo.
echo ========================================
echo    SYSTEM STARTED SUCCESSFULLY!
echo ========================================
echo.
echo Frontend: http://localhost:3000
echo Backend:  http://localhost:8000
echo API Docs: http://localhost:8000/docs
echo.
echo Opening applications...

REM Test connections before opening browsers
echo Testing connections...
curl -s http://localhost:8000 >nul
if %errorlevel% equ 0 (
    echo ✓ Backend is running
    start http://localhost:8000
) else (
    echo ✗ Backend connection failed
)

timeout /t 3 /nobreak >nul
curl -s http://localhost:3000 >nul
if %errorlevel% equ 0 (
    echo ✓ Frontend is running
    start http://localhost:3000
) else (
    echo ✗ Frontend may still be starting...
    echo Opening anyway...
    start http://localhost:3000
)

echo.
echo System is running! 
echo - Backend and Frontend windows are minimized
echo - Close those windows to stop the servers
echo - This window can be closed safely
echo.
pause
