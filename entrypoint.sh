#!/bin/sh
set -e

echo "Applying database migrations..."
alembic upgrade head

# 2. Проверяем, передали ли нам дополнительную команду (например, pytest или bash)
if [ "$#" -gt 0 ]; then
    # Если да, выполняем её (например, exec pytest)
    exec "$@"
else
    # Если нет, запускаем сервер по умолчанию
    echo "Starting application..."
    exec python src/main.py
fi