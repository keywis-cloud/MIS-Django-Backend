from .base import *
import sentry_sdk
from corsheaders.defaults import default_headers

DEBUG = False

# Demo deployment: allow every browser origin to call the API.
ALLOWED_HOSTS = env.list("ALLOWED_HOSTS", default=[])
CORS_ALLOWED_ORIGINS = env.list("CORS_ALLOWED_ORIGINS", default=[])
CORS_ALLOWED_ORIGIN_REGEXES = env.list(
    "CORS_ALLOWED_ORIGIN_REGEXES",
    default=[
        r"^https://technoventor-mis-frontend(-[a-z0-9]+)?\.vercel\.app$",
    ],
)
CORS_ALLOW_ALL_ORIGINS = env.bool("CORS_ALLOW_ALL_ORIGINS", default=True)
CORS_ALLOW_CREDENTIALS = False
CORS_ALLOW_HEADERS = (*default_headers, "x-org-id")

# TLS is terminated at Render's edge; trust X-Forwarded-* from the proxy.
SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO", "https")
USE_X_FORWARDED_HOST = True
USE_X_FORWARDED_PORT = True

# Security headers & cookies
SECURE_SSL_REDIRECT = env.bool("SECURE_SSL_REDIRECT", default=True)
SESSION_COOKIE_SECURE = True
CSRF_COOKIE_SECURE = True
SECURE_BROWSER_XSS_FILTER = True
SECURE_CONTENT_TYPE_NOSNIFF = True
SECURE_HSTS_SECONDS = 31536000  # 1 year
SECURE_HSTS_INCLUDE_SUBDOMAINS = True
SECURE_HSTS_PRELOAD = True
X_FRAME_OPTIONS = "DENY"

# Managed Postgres (e.g. external URL). Internal Render URLs do not need SSL.
if env.bool("DATABASE_SSL", default=False):
    DATABASES["default"].setdefault("OPTIONS", {})
    DATABASES["default"]["OPTIONS"]["sslmode"] = "require"

# Serve admin/static assets without a separate CDN (Render web service)
MIDDLEWARE.insert(1, "whitenoise.middleware.WhiteNoiseMiddleware")

STORAGES = {
    "staticfiles": {
        "BACKEND": "whitenoise.storage.CompressedStaticFilesStorage",
    },
}

# Email
EMAIL_BACKEND = "django.core.mail.backends.smtp.EmailBackend"
EMAIL_HOST = env("SMTP_HOST", default="localhost")
EMAIL_PORT = env.int("SMTP_PORT", default=587)
EMAIL_USE_TLS = env.bool("SMTP_USE_TLS", default=True)
EMAIL_HOST_USER = env("SMTP_USERNAME", default="")
EMAIL_HOST_PASSWORD = env("SMTP_PASSWORD", default="")
DEFAULT_FROM_EMAIL = env("SMTP_FROM_MAIL", default="no-reply@lrp-saas.com")

# S3-compatible object storage. Cloudflare R2 is supported through the S3 API.
_storage_access_key = env("R2_ACCESS_KEY_ID", default=env("MINIO_ACCESS_KEY", default=""))
_storage_bucket = env("R2_BUCKET_NAME", default=env("MINIO_BUCKET_NAME", default=""))
_storage_endpoint = env("R2_ENDPOINT_URL", default=env("MINIO_URL", default=""))

if _storage_access_key and _storage_bucket:
    STORAGES["default"] = {
        "BACKEND": "storages.backends.s3.S3Storage",
        "OPTIONS": {
            "access_key": _storage_access_key,
            "secret_key": env("R2_SECRET_ACCESS_KEY", default=env("MINIO_SECRET_KEY", default="")),
            "bucket_name": _storage_bucket,
            "endpoint_url": _storage_endpoint,
            "custom_domain": env("R2_CUSTOM_DOMAIN", default=None),
            "querystring_auth": env.bool("R2_QUERYSTRING_AUTH", default=False),
            "verify": env.bool("R2_VERIFY_SSL", default=True),
        },
    }
else:
    STORAGES["default"] = {
        "BACKEND": "django.core.files.storage.FileSystemStorage",
    }

SENTRY_DSN = env("SENTRY_DSN", default="")
if SENTRY_DSN:
    sentry_sdk.init(
        dsn=SENTRY_DSN,
        environment=env("SENTRY_ENVIRONMENT", default="production"),
        traces_sample_rate=env.float("SENTRY_TRACES_SAMPLE_RATE", default=0.05),
        send_default_pii=False,
    )
