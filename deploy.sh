#!/bin/bash
set -e  # Прерывать выполнение при ошибках

# Цвета для вывода
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

echo -e "${GREEN}Starting production deployment...${NC}"

# Проверка наличия необходимых файлов
echo -e "${YELLOW}Checking required files...${NC}"
[ -f "docker-compose.yml" ] || { echo -e "${RED}docker-compose.yml not found${NC}"; exit 1; }
[ -f "Dockerfile" ] || { echo -e "${RED}Dockerfile not found${NC}"; exit 1; }
[ -f "app/requirements.txt" ] || { echo -e "${RED}requirements.txt not found${NC}"; exit 1; }

# Проверка переменных окружения
if [ ! -f ".env" ]; then
    echo -e "${YELLOW}.env file not found, creating from example...${NC}"
    cp .env.example .env
    echo -e "${YELLOW}Please edit .env file with your settings${NC}"
    exit 1
fi

# Остановка старых контейнеров
echo -e "${YELLOW}Stopping old containers...${NC}"
docker compose down --remove-orphans || true

# Очистка старых образов
echo -e "${YELLOW}Cleaning old images...${NC}"
docker system prune -f

# Сборка образов
echo -e "${YELLOW}Building new images...${NC}"
docker compose build --no-cache

# Запуск сервисов
echo -e "${YELLOW}Starting services...${NC}"
docker compose up -d

# Ожидание запуска
echo -e "${YELLOW}Waiting for services to start...${NC}"
sleep 10

# Проверка здоровья
echo -e "${YELLOW}Checking health status...${NC}"
if docker compose ps | grep -q "Up"; then
    echo -e "${GREEN}? All services are up and running!${NC}"
else
    echo -e "${RED}? Some services failed to start${NC}"
    docker compose logs --tail=50
    exit 1
fi

# Финальный статус
echo -e "${GREEN}Deployment completed successfully!${NC}"
echo ""
echo -e "${YELLOW}=== Deployment Summary ===${NC}"
echo -e "App URL: http://localhost"
echo -e "Health check: http://localhost/health"
echo ""
echo -e "Useful commands:"
echo -e "  docker compose logs -f     # View logs"
echo -e "  docker compose ps          # Check status"
echo -e "  make monitor              # Monitor resources"
echo ""
echo -e "${GREEN}?? IP Calculator is now running in production!${NC}"