# Stage 1: Install dependencies and train model
FROM python:3.12.15-slim-trixie AS builder

WORKDIR /build

COPY requirements.txt .

RUN pip install --no-cache-dir --default-timeout=300 --retries=10 --prefix=/install -r requirements.txt

ENV PYTHONPATH=/install/lib/python3.12/site-packages

COPY train.py .
COPY data/ data/

RUN python train.py

# Stage 2: Runtime
FROM python:3.12.15-slim-trixie

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

RUN useradd --create-home --uid 10001 appuser

WORKDIR /app

COPY --from=builder /install /usr/local
COPY --from=builder /build/models models/
COPY app/ app/

USER 10001

EXPOSE 8000

HEALTHCHECK --interval=15s --timeout=3s --start-period=10s --retries=3 \
    CMD ["python", "-c", "import urllib.request; urllib.request.urlopen('http://localhost:8000/health', timeout=2)"]

CMD ["python", "-m", "uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]