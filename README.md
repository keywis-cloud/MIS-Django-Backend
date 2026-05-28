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
python manage.py migrate --noinput && python manage.py collectstatic --noinput
```

Health check:

```text
/api/v1/health/
```
