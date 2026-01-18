# Этап 1: Сборка
FROM python:3.11-slim as builder

WORKDIR /app

# Установка необходимых инструментов для сборки
RUN apt-get update && apt-get install -y \
    build-essential \
    python3-dev \
    libssl-dev \
    && rm -rf /var/lib/apt/lists/*

# Копирование зависимостей
COPY app/requirements.txt .

# Создание виртуального окружения
RUN python -m venv /opt/venv
ENV PATH="/opt/venv/bin:$PATH"

# Установка зависимостей из requirements.txt
RUN python -m pip install --no-cache-dir --upgrade pip \
    && pip install --no-cache-dir wheel \
    && if [ -f requirements.txt ]; then pip install --no-cache-dir -r requirements.txt; else echo "Файл requirements.txt не найден"; exit 1; fi

# Этап 2: Финальный образ
FROM python:3.11-slim

# Метаданные
LABEL maintainer="your-email@example.com"
LABEL version="1.0"
LABEL description="Production IP Calculator"

# Создание non-root пользователя
RUN groupadd -r appgroup && useradd -r -g appgroup appuser

# Установка необходимых инструментов
RUN apt-get update && apt-get install -y \
    curl \
    && rm -rf /var/lib/apt/lists/*

# Установка виртуального окружения из builder
COPY --from=builder /opt/venv /opt/venv
ENV PATH="/opt/venv/bin:$PATH"

# Копирование приложения
WORKDIR /app
COPY app/ .

# Установка прав на директорию приложения
RUN chown -R appuser:appgroup /app

# Переключение на non-root пользователя
USER appuser

# Открытие порта
EXPOSE 8000

# Настройка Gunicorn
ENV GUNICORN_CMD_ARGS="--bind=0.0.0.0:8000 --workers=4 --worker-class=gthread --threads=2 --access-logfile=- --error-logfile=-"

# Запуск приложения через Gunicorn
CMD ["gunicorn", "app:app"]