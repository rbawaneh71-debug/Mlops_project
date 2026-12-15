# Car Evaluation ML Service

![CI](https://github.com/rbawaneh71-debug/Mlops_project/actions/workflows/ci.yml/badge.svg?branch=main)

## Project Overview

A machine learning service that predicts car acceptability
based on six categorical features using a Random Forest
classifier and FastAPI.

Developed for AI381 - Machine Learning Operations.

## Dataset

- Source: UCI Car Evaluation Dataset
- Records: 1728
- Input features: 6
- Missing values: 0
- Classes: unacc, acc, good, vgood

Dataset source:
https://archive.ics.uci.edu/dataset/19/car+evaluation

## Model Performance

| Metric | Result |
|---|---|
| Algorithm | Random Forest |
| Accuracy | 97.98% |
| Macro F1-score | 97% |
| Training split | 80% |
| Testing split | 20% |
| Minimum accuracy threshold | 90% |

## Quick Start with Docker

```bash
docker run --rm -p 8000:8000 ghcr.io/rbawaneh71-debug/mlops_project:3bff280
```

API documentation:
http://localhost:8000/docs

## Local Setup

```bash
python -m pip install -r requirements-dev.txt
python train.py
python -m uvicorn app.main:app --port 8000
```

## API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | / | Service information |
| GET | /health | Health status |
| POST | /predict | Car acceptability prediction |

### Example Prediction

```bash
curl -X POST http://localhost:8000/predict \
-H "Content-Type: application/json" \
-d '{"buying":"low","maint":"low","doors":"4","persons":"4","lug_boot":"big","safety":"high"}'
```

Example response:

```json
{
  "prediction": "vgood",
  "confidence": 0.765
}
```

## Testing

```bash
python train.py
python -m ruff check .
python -m pytest -q
```

Latest local result: 12 tests passed.

Tests cover API responses, input validation, model loading,
edge cases, confidence range and prediction consistency.

## Docker and Security

- Multi-stage Docker build
- Pinned Python 3.12.15 slim base image
- Non-root runtime user (UID 10001)
- Docker HEALTHCHECK
- Separate runtime and development dependencies
- Trivy vulnerability scanning

## CI/CD Pipeline

GitHub Actions automatically performs:

1. Dependency installation
2. Ruff linting
3. Model training and quality validation
4. Automated testing
5. Docker image build on main
6. Trivy security scan
7. Image publishing to GHCR

Images are tagged with the short Git commit SHA.
Third-party GitHub Actions are pinned to full commit SHAs.

## Remaining Project Components

- MLflow experiment tracking
- Model promotion gate
- Minikube deployment
- GitOps manifests
- Runbook
- Architecture diagram
- COST.md
