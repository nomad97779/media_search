@echo off
REM Stop script for Windows

echo ===================================
echo Smart Media Search - Stopping
echo ===================================
echo.

docker-compose down

echo.
echo Services stopped
echo.
pause