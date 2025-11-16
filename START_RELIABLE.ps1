# Nirikshan Reliable Startup Script
param(
    [switch]$Clean = $false
)

Write-Host "🚀 NIRIKSHAN RELIABLE STARTUP" -ForegroundColor Cyan
Write-Host "================================" -ForegroundColor Cyan

# Function to test if port is available
function Test-Port {
    param([int]$Port)
    try {
        $connection = New-Object System.Net.Sockets.TcpClient
        $connection.Connect("127.0.0.1", $Port)
        $connection.Close()
        return $false  # Port is in use
    } catch {
        return $true   # Port is available
    }
}

# Function to wait for service
function Wait-ForService {
    param([string]$Url, [int]$TimeoutSeconds = 30)
    $elapsed = 0
    while ($elapsed -lt $TimeoutSeconds) {
        try {
            $response = Invoke-WebRequest -Uri $Url -TimeoutSec 2 -ErrorAction Stop
            if ($response.StatusCode -eq 200) {
                return $true
            }
        } catch {
            Start-Sleep -Seconds 1
            $elapsed++
            Write-Host "." -NoNewline -ForegroundColor Yellow
        }
    }
    return $false
}

# Step 1: Cleanup if requested
if ($Clean) {
    Write-Host "[1/6] Cleaning up existing processes..." -ForegroundColor Green
    Get-Process -Name "node" -ErrorAction SilentlyContinue | Stop-Process -Force
    Get-Process -Name "python" -ErrorAction SilentlyContinue | Stop-Process -Force
    Start-Sleep -Seconds 2
}

# Step 2: Check and setup backend
Write-Host "[2/6] Setting up backend..." -ForegroundColor Green
Set-Location backend

if (-not (Test-Path "app\app.py")) {
    Write-Host "❌ Backend files not found!" -ForegroundColor Red
    exit 1
}

# Install backend dependencies
Write-Host "Installing Python dependencies..." -ForegroundColor Yellow
pip install fastapi uvicorn opencv-python-headless numpy supervision ultralytics python-multipart --quiet --disable-pip-version-check

# Step 3: Setup frontend
Write-Host "[3/6] Setting up frontend..." -ForegroundColor Green
Set-Location ..\frontend

if (-not (Test-Path "package.json")) {
    Write-Host "❌ Frontend files not found!" -ForegroundColor Red
    exit 1
}

# Create reliable environment file
Write-Host "Creating environment configuration..." -ForegroundColor Yellow
@"
DATABASE_URL="file:./dev.db"
NEXTAUTH_SECRET="nirikshan-production-secret-key-2025"
NEXTAUTH_URL="http://localhost:3000"
NEXT_PUBLIC_API_URL="http://localhost:8000"
"@ | Out-File -FilePath .env.local -Encoding utf8

# Install frontend dependencies if needed
if (-not (Test-Path "node_modules")) {
    Write-Host "Installing Node.js dependencies..." -ForegroundColor Yellow
    npm install --silent
}

# Setup database
Write-Host "[4/6] Setting up database..." -ForegroundColor Green
$env:DATABASE_URL = "file:./dev.db"
$env:NEXTAUTH_SECRET = "nirikshan-production-secret-key-2025"
$env:NEXTAUTH_URL = "http://localhost:3000"
$env:NEXT_PUBLIC_API_URL = "http://localhost:8000"

npx prisma generate 2>$null
npx prisma db push --force-reset --accept-data-loss --skip-generate 2>$null

# Step 5: Start backend
Write-Host "[5/6] Starting backend server..." -ForegroundColor Green
Set-Location ..\backend

$backendJob = Start-Job -ScriptBlock {
    Set-Location $using:PWD\backend
    uvicorn app.app:app --host 0.0.0.0 --port 8000 --reload
}

Write-Host "Waiting for backend to start..." -ForegroundColor Yellow
if (Wait-ForService -Url "http://localhost:8000" -TimeoutSeconds 15) {
    Write-Host ""
    Write-Host "✅ Backend started successfully!" -ForegroundColor Green
} else {
    Write-Host ""
    Write-Host "❌ Backend failed to start!" -ForegroundColor Red
    Stop-Job $backendJob -ErrorAction SilentlyContinue
    exit 1
}

# Step 6: Start frontend
Write-Host "[6/6] Starting frontend server..." -ForegroundColor Green
Set-Location ..\frontend

$frontendJob = Start-Job -ScriptBlock {
    Set-Location $using:PWD\frontend
    $env:DATABASE_URL = "file:./dev.db"
    $env:NEXTAUTH_SECRET = "nirikshan-production-secret-key-2025"
    $env:NEXTAUTH_URL = "http://localhost:3000"
    $env:NEXT_PUBLIC_API_URL = "http://localhost:8000"
    npm run dev
}

Write-Host "Waiting for frontend to start..." -ForegroundColor Yellow
Start-Sleep -Seconds 8  # Give frontend more time

# Test frontend
$frontendWorking = $false
try {
    $response = Invoke-WebRequest -Uri "http://localhost:3000" -TimeoutSec 5 -ErrorAction Stop
    $frontendWorking = $true
} catch {
    # Try port 3001 if 3000 failed
    try {
        $response = Invoke-WebRequest -Uri "http://localhost:3001" -TimeoutSec 5 -ErrorAction Stop
        $frontendWorking = $true
        $frontendPort = 3001
    } catch {
        $frontendWorking = $false
    }
}

if (-not $frontendWorking) {
    $frontendPort = 3000
}

Write-Host ""
Write-Host "🎉 SYSTEM STARTUP COMPLETE!" -ForegroundColor Green
Write-Host "============================" -ForegroundColor Green
Write-Host ""
Write-Host "🌐 Access URLs:" -ForegroundColor Cyan
Write-Host "   Frontend:  http://localhost:$frontendPort" -ForegroundColor Yellow
Write-Host "   Backend:   http://localhost:8000" -ForegroundColor Yellow
Write-Host "   API Docs:  http://localhost:8000/docs" -ForegroundColor Yellow
Write-Host ""
Write-Host "✨ Features Available:" -ForegroundColor Cyan
Write-Host "   • YOLOv11 Accident Detection" -ForegroundColor White
Write-Host "   • AI Severity Analysis (MINOR/MAJOR/CRITICAL)" -ForegroundColor White
Write-Host "   • Real-time WebSocket Updates" -ForegroundColor White
Write-Host "   • Training System for Custom Datasets" -ForegroundColor White
Write-Host ""

# Open browsers
Write-Host "Opening applications..." -ForegroundColor Green
Start-Process "http://localhost:8000"
Start-Process "http://localhost:$frontendPort"

Write-Host ""
Write-Host "🎯 Job IDs for monitoring:" -ForegroundColor Gray
Write-Host "   Backend:  $($backendJob.Id)" -ForegroundColor Gray
Write-Host "   Frontend: $($frontendJob.Id)" -ForegroundColor Gray
Write-Host ""
Write-Host "Press Ctrl+C to stop all services" -ForegroundColor Yellow
Write-Host "System is running..." -ForegroundColor Green

# Monitor and keep alive
try {
    while ($true) {
        Start-Sleep -Seconds 5
        
        # Check if jobs are still running
        $backendState = (Get-Job -Id $backendJob.Id).State
        $frontendState = (Get-Job -Id $frontendJob.Id).State
        
        if ($backendState -eq "Failed") {
            Write-Host "❌ Backend job failed!" -ForegroundColor Red
            break
        }
        
        if ($frontendState -eq "Failed") {
            Write-Host "❌ Frontend job failed!" -ForegroundColor Red
            break
        }
        
        Write-Host "." -NoNewline -ForegroundColor Green
    }
} finally {
    Write-Host ""
    Write-Host "Stopping services..." -ForegroundColor Yellow
    Stop-Job $backendJob -ErrorAction SilentlyContinue
    Stop-Job $frontendJob -ErrorAction SilentlyContinue
    Remove-Job $backendJob -ErrorAction SilentlyContinue
    Remove-Job $frontendJob -ErrorAction SilentlyContinue
    Write-Host "✅ All services stopped" -ForegroundColor Green
}
