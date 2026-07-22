@echo off
echo ===================================================
echo 🚀 HFT Data Pipeline - STARTING SYSTEM...
echo ===================================================

cd backend\docker
docker-compose up -d

echo.
echo ===================================================
echo ✅ All databases and brokers (Kafka, Redis, ClickHouse, TimescaleDB) are now RUNNING in the background!
echo ===================================================
pause
