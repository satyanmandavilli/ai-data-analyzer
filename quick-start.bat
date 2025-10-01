@echo off
echo ========================================
echo  AI Data Analyzer - Quick Start
echo ========================================
echo.

REM Check if Docker is installed
docker --version >nul 2>&1
if errorlevel 1 (
    echo [ERROR] Docker is not installed or not in PATH
    echo Please install Docker Desktop from https://www.docker.com/products/docker-desktop
    pause
    exit /b 1
)

echo [1/3] Checking environment file...
if not exist "backend\.env" (
    echo Creating .env file from template...
    copy "backend\.env.example" "backend\.env" >nul
    echo .env file created successfully
) else (
    echo .env file already exists
)

echo.
echo [2/3] Starting Docker services...
echo This may take a few minutes on first run...
cd backend
docker-compose up --build -d

if errorlevel 1 (
    echo.
    echo [ERROR] Failed to start Docker services
    echo Please check Docker Desktop is running
    pause
    exit /b 1
)

echo.
echo [3/3] Waiting for services to be ready...
timeout /t 10 /nobreak >nul

echo.
echo ========================================
echo   Services Started Successfully! 
echo ========================================
echo.
echo Frontend:    http://localhost:3000
echo Backend API: http://localhost:8000
echo API Docs:    http://localhost:8000/docs
echo.
echo Press Ctrl+C to stop the services when done
echo.

REM Follow logs
docker-compose logs -f

cd ..


