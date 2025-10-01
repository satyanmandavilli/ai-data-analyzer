# AI Data Analyzer - Quick Start Script (PowerShell)
Write-Host "========================================" -ForegroundColor Cyan
Write-Host " AI Data Analyzer - Quick Start" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

# Check if Docker is installed
try {
    $dockerVersion = docker --version
    Write-Host "[✓] Docker found: $dockerVersion" -ForegroundColor Green
} catch {
    Write-Host "[✗] Docker is not installed or not in PATH" -ForegroundColor Red
    Write-Host "Please install Docker Desktop from https://www.docker.com/products/docker-desktop" -ForegroundColor Yellow
    Read-Host "Press Enter to exit"
    exit 1
}

# Check if Docker is running
try {
    docker ps > $null 2>&1
    Write-Host "[✓] Docker is running" -ForegroundColor Green
} catch {
    Write-Host "[✗] Docker is not running" -ForegroundColor Red
    Write-Host "Please start Docker Desktop and try again" -ForegroundColor Yellow
    Read-Host "Press Enter to exit"
    exit 1
}

Write-Host ""
Write-Host "[1/3] Checking environment file..." -ForegroundColor Yellow

if (-not (Test-Path "backend\.env")) {
    Write-Host "Creating .env file from template..." -ForegroundColor Yellow
    Copy-Item "backend\.env.example" "backend\.env"
    Write-Host "[✓] .env file created successfully" -ForegroundColor Green
} else {
    Write-Host "[✓] .env file already exists" -ForegroundColor Green
}

Write-Host ""
Write-Host "[2/3] Starting Docker services..." -ForegroundColor Yellow
Write-Host "This may take a few minutes on first run..." -ForegroundColor Gray

Set-Location backend
$process = Start-Process -FilePath "docker-compose" -ArgumentList "up --build -d" -Wait -PassThru -NoNewWindow

if ($process.ExitCode -ne 0) {
    Write-Host ""
    Write-Host "[✗] Failed to start Docker services" -ForegroundColor Red
    Write-Host "Please check Docker Desktop is running" -ForegroundColor Yellow
    Set-Location ..
    Read-Host "Press Enter to exit"
    exit 1
}

Write-Host "[✓] Docker services started" -ForegroundColor Green

Write-Host ""
Write-Host "[3/3] Waiting for services to be ready..." -ForegroundColor Yellow
Start-Sleep -Seconds 10

Write-Host ""
Write-Host "========================================" -ForegroundColor Green
Write-Host "  Services Started Successfully! " -ForegroundColor Green
Write-Host "========================================" -ForegroundColor Green
Write-Host ""
Write-Host "Frontend:    " -NoNewline
Write-Host "http://localhost:3000" -ForegroundColor Cyan
Write-Host "Backend API: " -NoNewline
Write-Host "http://localhost:8000" -ForegroundColor Cyan
Write-Host "API Docs:    " -NoNewline
Write-Host "http://localhost:8000/docs" -ForegroundColor Cyan
Write-Host ""
Write-Host "Sample data file available: sample-data.csv" -ForegroundColor Yellow
Write-Host ""
Write-Host "To stop services, run: " -NoNewline
Write-Host ".\stop-services.ps1" -ForegroundColor Cyan
Write-Host "or press Ctrl+C and run: " -NoNewline
Write-Host "docker-compose down" -ForegroundColor Cyan
Write-Host ""

# Ask if user wants to view logs
$viewLogs = Read-Host "Would you like to view live logs? (y/n)"
if ($viewLogs -eq 'y' -or $viewLogs -eq 'Y') {
    Write-Host ""
    Write-Host "Showing live logs (Press Ctrl+C to exit)..." -ForegroundColor Yellow
    docker-compose logs -f
}

Set-Location ..


