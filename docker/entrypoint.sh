#!/bin/bash
set -e

echo "🔄 Waiting for database..."
while ! nc -z $POSTGRES_HOST $POSTGRES_PORT; do
  sleep 0.1
done
echo "✅ Database available"

echo "🔄 Running migrations..."
python manage.py migrate --noinput
python manage.py migrate django_celery_beat --noinput

echo "🔄 Collecting static files..."
python manage.py collectstatic --noinput

echo "🚀 Starting server..."
exec "$@"
