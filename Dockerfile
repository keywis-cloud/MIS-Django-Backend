# ==========================================
# Multi-stage production Dockerfile for LRP Django Server
# ==========================================

# --- Stage 1: Build virtual environment ---
FROM python:3.13-slim AS builder

WORKDIR /app

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

# Install essential system build tools
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    libpq-dev \
    && rm -rf /var/lib/apt/lists/*

# Create virtualenv and build dependencies
RUN python -m venv /opt/venv
ENV PATH="/opt/venv/bin:$PATH"

COPY requirements/base.txt ./requirements.txt
RUN pip install --no-cache-dir --upgrade pip && \
    pip install --no-cache-dir -r requirements.txt

# --- Stage 2: Final minimal runner stage ---
FROM python:3.13-slim AS runner

WORKDIR /app

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PATH="/opt/venv/bin:$PATH" \
    DJANGO_SETTINGS_MODULE=config.settings.production \
    PORT=10000

# Create low-privilege system user and group for container security
RUN groupadd -r django && useradd -r -g django django

# Install runtime PostgreSQL client library and health checking tools
RUN apt-get update && apt-get install -y --no-install-recommends \
    libpq5 \
    curl \
    && rm -rf /var/lib/apt/lists/*

# Copy virtualenv and codebase
COPY --from=builder /opt/venv /opt/venv
COPY . .

# Normalize Windows line endings before using the shell entrypoint.
RUN sed -i 's/\r$//' /app/scripts/start.sh && \
    chmod +x /app/scripts/start.sh && \
    chown -R django:django /app

USER django

# Render sets PORT at runtime (default 10000)
EXPOSE 10000

HEALTHCHECK --interval=30s --timeout=5s --start-period=40s --retries=3 \
  CMD sh -c 'curl -fsS "http://127.0.0.1:${PORT:-10000}/api/v1/health/" || exit 1'

CMD ["sh", "/app/scripts/start.sh"]
