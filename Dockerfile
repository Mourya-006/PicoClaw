FROM python:3.11-slim

WORKDIR /app

COPY pyproject.toml README.md /app/
COPY sentinelclaw /app/sentinelclaw

ENV PYTHONUNBUFFERED=1
ENV SENTINELCLAW_AUDIT_FILE=/app/logs/audit.jsonl

EXPOSE 8000

CMD ["python", "-m", "sentinelclaw.api", "--host", "0.0.0.0", "--port", "8000"]
