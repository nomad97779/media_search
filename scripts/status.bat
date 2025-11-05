@echo off
REM Status check script for Windows

echo ===================================
echo Smart Media Search - Status
echo ===================================
echo.

echo Checking Docker status...
docker info >nul 2>&1
if errorlevel 1 (
    echo [ERROR] Docker is not running
    echo Please start Docker Desktop
    pause
    exit /b 1
)
echo [OK] Docker is running
echo.

echo Checking containers...
docker-compose ps
echo.

echo Checking API health...
curl -s http://localhost:8000/health >nul 2>&1
if errorlevel 1 (
    echo [WARNING] API is not responding
    echo The service may still be starting up...
) else (
    echo [OK] API is healthy
    echo.
    echo API Details:
    curl -s http://localhost:8000/health | python -m json.tool 2>nul
    if errorlevel 1 (
        curl -s http://localhost:8000/health
    )
)
echo.

echo Cache statistics:
curl -s http://localhost:8000/api/cache/stats 2>nul | python -m json.tool 2>nul
if errorlevel 1 (
    echo Could not retrieve cache stats
)
echo.

echo ===================================
echo Service Endpoints:
echo   - API Server:    http://localhost:8000
echo   - API Docs:      http://localhost:8000/docs
echo   - Health Check:  http://localhost:8000/health
echo ===================================
echo.

pause