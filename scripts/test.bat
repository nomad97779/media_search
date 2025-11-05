@echo off
REM Test script for Windows

echo ===================================
echo Smart Media Search - Test
echo ===================================
echo.

echo Testing API with sample queries...
echo.

echo Test 1: Health check
curl -X GET "http://localhost:8000/health"
echo.
echo.

echo Test 2: Simple search
curl -X POST "http://localhost:8000/api/search" ^
  -H "Content-Type: application/json" ^
  -d "{\"query\": \"nature\", \"max_results\": 3}"
echo.
echo.

echo Test 3: Video search
curl -X POST "http://localhost:8000/api/search" ^
  -H "Content-Type: application/json" ^
  -d "{\"query\": \"mountain landscape\", \"content_types\": [\"video\"], \"max_results\": 2}"
echo.
echo.

echo Test 4: Image search
curl -X POST "http://localhost:8000/api/search" ^
  -H "Content-Type: application/json" ^
  -d "{\"query\": \"ocean sunset\", \"content_types\": [\"image\"], \"max_results\": 2}"
echo.
echo.

echo Test 5: Cache stats
curl -X GET "http://localhost:8000/api/cache/stats"
echo.
echo.

echo ===================================
echo Tests completed!
echo ===================================
pause