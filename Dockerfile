# NovaCare AI - Production Dockerfile
# Multi-stage build for optimised image size

# Stage 1: Builder
FROM python:3.12-slim AS builder

WORKDIR /app

RUN apt-get update && apt-get install -y --no-install-recommends gcc \
    && rm -rf /var/lib/apt/lists/*

COPY requirements.txt .
RUN pip install --user --no-cache-dir -r requirements.txt

# Stage 2: Runtime
FROM python:3.12-slim

WORKDIR /app

RUN groupadd -r novacare && useradd -r -g novacare novacare

COPY --from=builder /root/.local /home/novacare/.local
ENV PATH=/home/novacare/.local/bin:$PATH

COPY --chown=novacare:novacare . .

RUN mkdir -p static/uploads && chown -R novacare:novacare static/uploads

USER novacare

EXPOSE 5000

HEALTHCHECK --interval=30s --timeout=5s --start-period=5s --retries=3 \
    CMD python -c "import urllib.request; urllib.request.urlopen('http://localhost:5000/health')" || exit 1

CMD ["gunicorn", "--bind", "0.0.0.0:5000", "--workers", "4", "--timeout", "60", "app:create_app()"]
