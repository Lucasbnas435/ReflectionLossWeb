# syntax=docker/dockerfile:1

# Imagem da aplicação "Analisador de Amostras VNA" (Flask + Gunicorn)
FROM python:3.13-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1 \
    # Cache do Matplotlib em pasta gravável pelo usuário sem privilégios
    MPLCONFIGDIR=/tmp/matplotlib \
    PORT=8000 \
    GUNICORN_WORKERS=2 \
    GUNICORN_THREADS=4

WORKDIR /app

# Dependências primeiro, para aproveitar o cache de camadas do Docker
COPY requirements.txt .
RUN pip install -r requirements.txt gunicorn==23.0.0

COPY src ./src

# Usuário sem privilégios, dono apenas da pasta de dados enviados
RUN useradd --create-home --uid 1000 appuser \
    && mkdir -p instance/dados \
    && chown -R appuser:appuser instance
USER appuser

EXPOSE 8000

HEALTHCHECK --interval=30s --timeout=5s --start-period=20s --retries=3 \
    CMD python -c "import os, urllib.request; urllib.request.urlopen(f'http://127.0.0.1:{os.environ[\"PORT\"]}/', timeout=4)" || exit 1

# --preload cria a aplicação uma única vez antes de iniciar os workers, então
# todos compartilham a mesma configuração (inclusive a SECRET_KEY)
CMD ["sh", "-c", "exec gunicorn src.app:app --bind 0.0.0.0:${PORT} --workers ${GUNICORN_WORKERS} --threads ${GUNICORN_THREADS} --preload --access-logfile - --error-logfile -"]
