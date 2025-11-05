@echo off
REM Start script for Windows

echo ===================================
echo Smart Media Search - Starting
echo ===================================
echo.

REM Check if Docker is running
docker info >nul 2>&1
if errorlevel 1 (
    echo ERROR: Docker is not running!
    echo Please start Docker Desktop
    pause
    exit /b 1
)

echo Starting services...
echo.

REM Start all services
docker-compose up -d

if errorlevel 1 (
    echo ERROR: Failed to start services
    pause
    exit /b 1
)

echo.
echo Services are starting up...
echo.

REM Wait for services to be healthy
echo Waiting for services to be ready (30 seconds)...
timeout /t 30 /nobreak >nul

echo.
echo ===================================
echo Smart Media Search is running!
echo ===================================
echo.
echo Services:
echo   - API Server:    http://localhost:8000
echo   - API Docs:      http://localhost:8000/docs
echo   - Web UI:        http://localhost:3000 (if enabled)
echo   - Health Check:  http://localhost:8000/health
echo.
echo To view logs:     scripts\logs.bat
echo To stop:          scripts\stop.bat
echo To check status:  scripts\status.bat
echo.
pause