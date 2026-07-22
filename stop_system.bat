@echo off
echo ===================================================
echo 🛑 HFT Data Pipeline - STOPPING SYSTEM...
echo ===================================================

cd backend\docker
docker-compose down

echo.
echo ===================================================
echo ✅ All databases and brokers have been safely STOPPED!
echo ===================================================
pause
