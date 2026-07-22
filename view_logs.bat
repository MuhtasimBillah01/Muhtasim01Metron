@echo off
echo ===================================================
echo 📜 HFT Data Pipeline - VIEWING LIVE LOGS
echo ===================================================
echo Press Ctrl + C to exit the logs.
echo.

cd backend\docker
docker-compose logs -f

pause
