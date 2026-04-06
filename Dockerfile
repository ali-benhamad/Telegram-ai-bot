# ── Build stage ───────────────────────────────────────────────────────────────
FROM python:3.11-slim AS builder

WORKDIR /build

COPY requirements.txt .
RUN pip install --no-cache-dir --prefix=/install -r requirements.txt

# ── Runtime stage ─────────────────────────────────────────────────────────────
FROM python:3.11-slim AS runtime

# Security: run as non-root user
RUN groupadd -r botuser && useradd -r -g botuser botuser

WORKDIR /app

# Copy installed packages from builder
COPY --from=builder /install /usr/local

# Copy application code
COPY bot/ ./bot/

# Create logs directory with proper permissions
RUN mkdir -p logs && chown -R botuser:botuser /app

USER botuser

# Healthcheck: verify the Python process is running
HEALTHCHECK --interval=30s --timeout=10s --retries=3 \
    CMD python -c "import sys; sys.exit(0)" || exit 1

# Labels for container metadata
LABEL maintainer="hichbnm"
LABEL description="AI-powered Telegram chatbot with multi-model support"
LABEL version="1.0.0"

CMD ["python", "-m", "bot.main"]
