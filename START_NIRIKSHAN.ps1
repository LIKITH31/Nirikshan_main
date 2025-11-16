# Nirikshan Enhanced Startup Script
Write-Host "========================================" -ForegroundColor Cyan
Write-Host "   NIRIKSHAN - Enhanced Accident Detection" -ForegroundColor Yellow
Write-Host "   With AI-Powered Severity Analysis" -ForegroundColor Yellow
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

# Function to check if port is available
function Test-Port {
    param([int]$Port)
    try {
        $listener = [System.Net.Sockets.TcpListener]::new([System.Net.IPAddress]::Any, $Port)
        $listener.Start()
        $listener.Stop()
        return $true
    } catch {
        return $false
    }
}

# Step 1: Install Backend Dependencies
Write-Host "[1/5] Installing Backend Dependencies..." -ForegroundColor Green
Set-Location backend
try {
    pip install -r requirements.txt --quiet --disable-pip-version-check
    Write-Host "✅ Backend dependencies installed" -ForegroundColor Green
} catch {
    Write-Host "❌ Failed to install backend dependencies" -ForegroundColor Red
    Read-Host "Press Enter to continue anyway"
}

# Step 2: Start Backend
Write-Host "[2/5] Starting Backend Server..." -ForegroundColor Green
$backendJob = Start-Job -ScriptBlock {
    Set-Location $using:PWD\backend
    uvicorn app.app:app --host 0.0.0.0 --port 8000 --reload
}

# Wait for backend to start
Start-Sleep -Seconds 3
Write-Host "✅ Backend starting on http://localhost:8000" -ForegroundColor Green

# Step 3: Setup Frontend
Write-Host "[3/5] Setting up Frontend..." -ForegroundColor Green
Set-Location ..\frontend

# Set environment variables
$env:DATABASE_URL = "file:./dev.db"
$env:NEXTAUTH_SECRET = "nirikshan-secret-key-12345-production-ready"
$env:NEXTAUTH_URL = "http://localhost:3001"
$env:NEXT_PUBLIC_API_URL = "http://localhost:8000"

# Install frontend dependencies if needed
if (-not (Test-Path "node_modules")) {
    Write-Host "Installing frontend dependencies..." -ForegroundColor Yellow
    npm install --silent
}

# Setup database
Write-Host "[4/5] Setting up Database..." -ForegroundColor Green
try {
    npx prisma generate 2>$null
    npx prisma db push --force-reset --accept-data-loss --skip-generate 2>$null
    Write-Host "✅ Database setup complete" -ForegroundColor Green
} catch {
    Write-Host "⚠️ Database setup had issues, but continuing..." -ForegroundColor Yellow
}

# Step 4: Start Frontend
Write-Host "[5/5] Starting Frontend Server..." -ForegroundColor Green
$frontendJob = Start-Job -ScriptBlock {
    Set-Location $using:PWD\frontend
    $env:DATABASE_URL = "file:./dev.db"
    $env:NEXTAUTH_SECRET = "nirikshan-secret-key-12345-production-ready"
    $env:NEXTAUTH_URL = "http://localhost:3001"
    $env:NEXT_PUBLIC_API_URL = "http://localhost:8000"
    npm run dev
}

# Wait for frontend to start
Start-Sleep -Seconds 5

Write-Host ""
Write-Host "========================================" -ForegroundColor Cyan
Write-Host "   🚀 NIRIKSHAN SYSTEM STARTED!" -ForegroundColor Green
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""
Write-Host "🌐 Frontend App:    http://localhost:3001" -ForegroundColor Yellow
Write-Host "🔧 Backend API:     http://localhost:8000" -ForegroundColor Yellow
Write-Host "📚 API Docs:        http://localhost:8000/docs" -ForegroundColor Yellow
Write-Host ""
Write-Host "✨ Features Available:" -ForegroundColor Cyan
Write-Host "   • Real-time accident detection (YOLOv11)" -ForegroundColor White
Write-Host "   • AI-powered severity analysis (MINOR/MAJOR/CRITICAL)" -ForegroundColor White
Write-Host "   • Enhanced feature extraction" -ForegroundColor White
Write-Host "   • Training system for your datasets" -ForegroundColor White
Write-Host "   • WebSocket real-time updates" -ForegroundColor White
Write-Host ""

# Open browsers
Write-Host "Opening applications..." -ForegroundColor Green
Start-Process "http://localhost:3001"
Start-Process "http://localhost:8000"

Write-Host ""
Write-Host "🎯 System Status:" -ForegroundColor Cyan
Write-Host "   Backend Job ID: $($backendJob.Id)" -ForegroundColor Gray
Write-Host "   Frontend Job ID: $($frontendJob.Id)" -ForegroundColor Gray
Write-Host ""
Write-Host "To stop the system:" -ForegroundColor Yellow
Write-Host "   1. Press Ctrl+C to stop this script" -ForegroundColor White
Write-Host "   2. Or close the PowerShell window" -ForegroundColor White
Write-Host ""
Write-Host "System is running! Monitoring jobs..." -ForegroundColor Green

# Monitor jobs
try {
    while ($true) {
        Start-Sleep -Seconds 10
        
        # Check job status
        $backendStatus = Get-Job -Id $backendJob.Id | Select-Object -ExpandProperty State
        $frontendStatus = Get-Job -Id $frontendJob.Id | Select-Object -ExpandProperty State
        
        if ($backendStatus -eq "Failed") {
            Write-Host "❌ Backend job failed!" -ForegroundColor Red
            Receive-Job -Id $backendJob.Id
        }
        
        if ($frontendStatus -eq "Failed") {
            Write-Host "❌ Frontend job failed!" -ForegroundColor Red
            Receive-Job -Id $frontendJob.Id
        }
        
        Write-Host "." -NoNewline -ForegroundColor Green
    }
} finally {
    # Cleanup
    Write-Host ""
    Write-Host "Stopping services..." -ForegroundColor Yellow
    Stop-Job -Id $backendJob.Id -ErrorAction SilentlyContinue
    Stop-Job -Id $frontendJob.Id -ErrorAction SilentlyContinue
    Remove-Job -Id $backendJob.Id -ErrorAction SilentlyContinue
    Remove-Job -Id $frontendJob.Id -ErrorAction SilentlyContinue
    Write-Host "✅ Services stopped" -ForegroundColor Green
}
