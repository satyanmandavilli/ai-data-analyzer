@echo off
echo ========================================
echo  Stopping AI Data Analyzer Services
echo ========================================
echo.

cd backend
docker-compose down

echo.
echo Services stopped successfully!
echo.
pause

cd ..


