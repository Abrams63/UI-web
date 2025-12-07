FROM python:3.9-slim

WORKDIR /app

# Установка зависимостей для системных пакетов
RUN apt-get update && apt-get install -y \
    gcc \
    && rm -rf /var/lib/apt/lists/*

# Копирование файла зависимостей
COPY requirements.txt .

# Установка зависимостей Python
RUN pip install --no-cache-dir -r requirements.txt

# Копирование исходного кода
COPY . .

# Установка переменных окружения
ENV PYTHONPATH=/app
ENV SECRET_KEY=your-secret-key-change-in-production

# Экспорт порта
EXPOSE 800

# Запуск приложения
CMD ["uvicorn", "backend.main:app", "--host", "0.0.0.0", "--port", "8000"]