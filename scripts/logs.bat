@echo off
REM View logs script for Windows

echo ===================================
echo Smart Media Search - Logs
echo ===================================
echo.

echo Choose an option
echo 1. View all logs
echo 2. View application logs only
echo 3. View Ollama logs
echo 4. View Redis logs
echo 5. Follow logs (real-time)
echo 6. Last 50 lines
echo.

set p choice=Enter your choice (1-6) 

if %choice%==1 (
    docker-compose logs
) else if %choice%==2 (
    docker-compose logs smart_media_search
) else if %choice%==3 (
    docker-compose logs ollama
) else if %choice%==4 (
    docker-compose logs redis
) else if %choice%==5 (
    echo Press Ctrl+C to stop following logs
    docker-compose logs -f
) else if %choice%==6 (
    docker-compose logs --tail=50
) else (
    echo Invalid choice
)

echo.
pause