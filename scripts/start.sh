#!/bin/sh
set -e

export DJANGO_SETTINGS_MODULE="${DJANGO_SETTINGS_MODULE:-config.settings.production}"

PORT="${PORT:-5555}"
WORKERS="${GUNICORN_WORKERS:-4}"
THREADS="${GUNICORN_THREADS:-4}"
TIMEOUT="${GUNICORN_TIMEOUT:-120}"
RUN_MIGRATIONS="${RUN_MIGRATIONS:-true}"
COLLECT_STATIC="${COLLECT_STATIC:-true}"
SEED_DEMO_DATA="${SEED_DEMO_DATA:-false}"

if [ "$RUN_MIGRATIONS" = "true" ]; then
  python manage.py migrate --noinput
  python manage.py seed_lrp
  python manage.py sync_default_role_permissions
  python manage.py seed_default_units
fi

if [ "$COLLECT_STATIC" = "true" ]; then
  python manage.py collectstatic --noinput
fi

if [ "$SEED_DEMO_DATA" = "true" ]; then
  python manage.py seed_demo_workflow
fi

exec gunicorn config.wsgi:application \
  --bind "0.0.0.0:${PORT}" \
  --workers "${WORKERS}" \
  --threads "${THREADS}" \
  --worker-class gthread \
  --timeout "${TIMEOUT}" \
  --max-requests 1000 \
  --max-requests-jitter 50 \
  --access-logfile - \
  --error-logfile -
