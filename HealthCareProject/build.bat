@echo off
echo Building HealthCare Microservices Architecture...

echo.
echo [1/3] Creating network and volumes if they don't exist...
docker network create healthcare_net 2>nul
docker volume create postgres_data 2>nul

echo.
echo [2/3] Building all containers...
docker-compose build

echo.
echo [3/3] Starting Infrastructure (Postgres, RabbitMQ)...
docker-compose up -d postgres rabbitmq

echo Wait for infrastructure to become healthy...
timeout /t 10

echo Starting Microservices...
docker-compose up -d

echo.
echo ====================================================
echo HealthCare System is running!
echo Gateway URL: http://localhost:8000
echo ====================================================
echo Use "docker-compose down" to stop the system.
pause
