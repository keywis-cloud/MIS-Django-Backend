# Technoventor MIS Django Backend

Django REST API for the Technoventor MIS.

## Deploy On Render

Use this repository as a Render Docker web service. The included `render.yaml` is ready for a separate backend-only GitHub repository.

Required environment variables:

```text
DJANGO_SETTINGS_MODULE=config.settings.production
DEBUG=False
SECRET_KEY=<strong generated secret>
ALLOWED_HOSTS=<render-api-host>
CORS_ALLOWED_ORIGINS=https://<mis-vercel-domain>
CORS_ALLOWED_ORIGIN_REGEXES=^https://technoventor-mis-frontend(-[a-z0-9]+)?\.vercel\.app$
CORS_ALLOW_ALL_ORIGINS=true
CORS_ALLOW_HEADERS=default plus x-org-id
DATABASE_URL=<Neon PostgreSQL URL>
DATABASE_SSL=true
CACHE_URL=<Redis URL>
CELERY_BROKER_URL=<Redis URL>
SECURE_SSL_REDIRECT=true
GUNICORN_WORKERS=2
GUNICORN_THREADS=4
SENTRY_DSN=
SENTRY_ENVIRONMENT=production
SENTRY_TRACES_SAMPLE_RATE=0.05
R2_ACCESS_KEY_ID=
R2_SECRET_ACCESS_KEY=
R2_BUCKET_NAME=
R2_ENDPOINT_URL=
R2_CUSTOM_DOMAIN=
R2_QUERYSTRING_AUTH=False
R2_VERIFY_SSL=True
```

Render pre-deploy command:

```bash
python manage.py migrate --noinput && python manage.py collectstatic --noinput && if [ "$SEED_DEMO_DATA" = "true" ]; then python manage.py seed_demo_workflow; fi
```

The Docker startup script also runs migrations, static collection, and optional demo seeding. This keeps Render free deployments working even when shell access is unavailable.

Health check:

```text
/api/v1/health/
```

## Demo Data

After deployment and migrations, seed demo accounts and workflow data:

```bash
python manage.py seed_demo_workflow
```

Render free services do not include shell access. For demo deployments, keep this environment variable enabled so demo users/data are seeded during each deploy:

```text
SEED_DEMO_DATA=true
RUN_MIGRATIONS=true
COLLECT_STATIC=true
```

See `DEMO_ACCOUNTS.md` for all demo emails, roles, and workflow coverage.
