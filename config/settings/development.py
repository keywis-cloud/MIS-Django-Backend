from .base import *

# Security settings
DEBUG = True
ALLOWED_HOSTS = ["*"]

# CORS configurations
CORS_ALLOW_ALL_ORIGINS = True
CORS_ALLOW_CREDENTIALS = True

# Email backend for development (console logging instead of real SMTP)
EMAIL_BACKEND = "django.core.mail.backends.console.EmailBackend"
