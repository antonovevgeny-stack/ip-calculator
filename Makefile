.PHONY: build up down logs clean test deploy

# Переменные
DOCKER_COMPOSE = docker-compose
APP_NAME = ip-calculator
IMAGE_NAME = $(APP_NAME):latest

# Сборка и запуск
build:
	@echo "Building Docker images..."
	$(DOCKER_COMPOSE) build --no-cache

up:
	@echo "Starting services..."
	$(DOCKER_COMPOSE) up -d

down:
	@echo "Stopping services..."
	$(DOCKER_COMPOSE) down

restart:
	@echo "Restarting services..."
	$(DOCKER_COMPOSE) restart

# Логи
logs:
	$(DOCKER_COMPOSE) logs -f --tail=100

logs-app:
	$(DOCKER_COMPOSE) logs -f app

logs-nginx:
	$(DOCKER_COMPOSE) logs -f nginx

# Управление контейнерами
ps:
	$(DOCKER_COMPOSE) ps

status:
	@echo "=== Container Status ==="
	$(DOCKER_COMPOSE) ps
	@echo ""
	@echo "=== Health Checks ==="
	$(DOCKER_COMPOSE) ps --format "table {{.Name}}\t{{.Status}}"

# Очистка
clean:
	@echo "Cleaning up..."
	$(DOCKER_COMPOSE) down -v
	docker system prune -f

# Тестирование
test:
	@echo "Running tests..."
	docker-compose exec app python -m pytest tests/ -v

# Деплой
deploy: build up
	@echo "Deployment complete!"
	@echo "App is running at: http://localhost"
	@echo "Health check: http://localhost/health"

# Мониторинг
monitor:
	@echo "=== System Resources ==="
	docker stats --no-stream
	@echo ""
	@echo "=== Recent Logs ==="
	$(DOCKER_COMPOSE) logs --tail=20

# Резервное копирование
backup:
	@mkdir -p backups
	@tar -czf backups/backup-$(shell date +%Y%m%d-%H%M%S).tar.gz \
		app/ \
		nginx/ \
		docker-compose.yml \
		Dockerfile \
		.env
	@echo "Backup created in backups/"

# Помощь
help:
	@echo "Available commands:"
	@echo "  build     - Build Docker images"
	@echo "  up        - Start services"
	@echo "  down      - Stop services"
	@echo "  restart   - Restart services"
	@echo "  logs      - View all logs"
	@echo "  ps        - Show container status"
	@echo "  status    - Detailed status"
	@echo "  clean     - Clean up containers and images"
	@echo "  test      - Run tests"
	@echo "  deploy    - Full deployment"
	@echo "  monitor   - System monitoring"
	@echo "  backup    - Create backup"
	@echo "  help      - Show this help"