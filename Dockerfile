

FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1

WORKDIR /app

COPY requirements-lock.txt .

RUN pip install --no-cache-dir --default-timeout=300 --retries=10 -r requirements-lock.txt

RUN groupadd --gid 10001 appgroup && \
    useradd --uid 10001 --gid appgroup \
    --create-home appuser

COPY --chown=appuser:appgroup app/ ./app/
COPY --chown=appuser:appgroup data/ ./data/
COPY --chown=appuser:appgroup train.py .

RUN mkdir -p models && chown appuser:appgroup models

USER appuser

RUN python train.py

EXPOSE 8000

HEALTHCHECK --interval=30s --timeout=5s \
    CMD python -c "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8000/health')" || exit 1

CMD ["python", "-m", "uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
