@echo off
REM Setup script for Windows

echo ===================================
echo Smart Media Search - Setup
echo ===================================
echo.

REM Check if Docker is installed
docker --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: Docker is not installed!
    echo Please install Docker Desktop from https://www.docker.com/products/docker-desktop
    pause
    exit /b 1
)

echo [1/5] Docker is installed
echo.

REM Check if Docker is running
docker info >nul 2>&1
if errorlevel 1 (
    echo ERROR: Docker is not running!
    echo Please start Docker Desktop
    pause
    exit /b 1
)

echo [2/5] Docker is running
echo.

REM Create necessary directories
echo [3/5] Creating directories...
if not exist "config" mkdir config
if not exist "data\cache" mkdir data\cache
if not exist "logs" mkdir logs
if not exist "providers" mkdir providers

echo Directories created
echo.

REM Create default config if not exists
if not exist "config\config.json" (
    echo [4/5] Creating default configuration...
    (
        echo {
        echo   "llm": {
        echo     "model": "phi3:mini",
        echo     "endpoint": "http://ollama:11434",
        echo     "temperature": 0.3
        echo   },
        echo   "cache": {
        echo     "enabled": true,
        echo     "ttl": 3600,
        echo     "path": "data/cache"
        echo   },
        echo   "providers": {
        echo     "pexels": {
        echo       "enabled": true,
        echo       "api_key": "YOUR_PEXELS_API_KEY",
        echo       "priority": 1,
        echo       "rate_limit": 200
        echo     },
        echo     "pixabay": {
        echo       "enabled": true,
        echo       "api_key": "YOUR_PIXABAY_API_KEY",
        echo       "priority": 2,
        echo       "rate_limit": 100
        echo     },
        echo     "unsplash": {
        echo       "enabled": true,
        echo       "api_key": "YOUR_UNSPLASH_API_KEY",
        echo       "priority": 3,
        echo       "rate_limit": 50
        echo     },
        echo     "freesound": {
        echo       "enabled": true,
        echo       "api_key": "YOUR_FREESOUND_API_KEY",
        echo       "priority": 4,
        echo       "rate_limit": 60
        echo     }
        echo   }
        echo }
    ) > config\config.json
    
    echo Configuration file created at: config\config.json
    echo.
    echo IMPORTANT: Edit config\config.json and add your API keys!
    echo.
) else (
    echo [4/5] Configuration already exists
    echo.
)

REM Pull phi3 model
echo [5/5] Setting up phi3 model...
echo This may take a few minutes on first run...
echo.

docker-compose up -d ollama
timeout /t 10 /nobreak >nul

docker exec sms_ollama ollama pull phi3:mini
if errorlevel 1 (
    echo WARNING: Could not pull phi3 model automatically
    echo You can pull it manually after starting the system with:
    echo   docker exec sms_ollama ollama pull phi3:mini
    echo.
)

echo.
echo ===================================
echo Setup Complete!
echo ===================================
echo.
echo Next steps:
echo 1. Edit config\config.json and add your API keys
echo 2. Run: scripts\start.bat
echo.
pause