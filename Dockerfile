# syntax=docker/dockerfile:1

# Image of the "VNA Sample Analyzer" application (Flask + Gunicorn)
FROM python:3.13-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1 \
    # Matplotlib cache in a folder writable by the unprivileged user
    MPLCONFIGDIR=/tmp/matplotlib \
    PORT=8000 \
    GUNICORN_WORKERS=2 \
    GUNICORN_THREADS=4

WORKDIR /app

# Dependencies first, to reuse Docker's layer cache
COPY requirements.txt .
RUN pip install -r requirements.txt gunicorn==23.0.0

COPY src ./src

# Unprivileged user, owner only of the uploaded data folder
RUN useradd --create-home --uid 1000 appuser \
    && mkdir -p instance/data \
    && chown -R appuser:appuser instance
USER appuser

EXPOSE 8000

HEALTHCHECK --interval=30s --timeout=5s --start-period=20s --retries=3 \
    CMD python -c "import os, urllib.request; urllib.request.urlopen(f'http://127.0.0.1:{os.environ[\"PORT\"]}/', timeout=4)" || exit 1

# --preload creates the application once before starting the workers, so
# they all share the same configuration (including the SECRET_KEY)
CMD ["sh", "-c", "exec gunicorn src.app:app --bind 0.0.0.0:${PORT} --workers ${GUNICORN_WORKERS} --threads ${GUNICORN_THREADS} --preload --access-logfile - --error-logfile -"]
