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
  # Fail fast if models drift from committed migrations (avoids obscure boot errors in sync).
  python manage.py makemigrations --check --dry-run
  python manage.py seed_lrp
  python manage.py sync_default_role_permissions
  python manage.py seed_default_units
fi

if [ "$COLLECT_STATIC" = "true" ]; then
  python manage.py collectstatic --noinput
fi

# Demo seed is local/staging only — never fail production boot if misconfigured on Render.
if [ "$SEED_DEMO_DATA" = "true" ] && [ "$ALLOW_DEMO_SEED" = "true" ]; then
  python manage.py seed_demo_workflow
elif [ "$SEED_DEMO_DATA" = "true" ]; then
  echo "SEED_DEMO_DATA=true ignored (set ALLOW_DEMO_SEED=true only on private staging)."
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
