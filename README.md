# Car Evaluation ML Service

![CI](https://github.com/rbawaneh71-debug/Mlops_project/actions/workflows/ci.yml/badge.svg?branch=main)

## Project Overview

A machine learning service that predicts car acceptability based on six categorical features using a Random Forest classifier and FastAPI.

Developed for AI381 - Machine Learning Operations.

## Dataset

- **Source:** UCI Car Evaluation Dataset
- **Records:** 1,728
- **Input features:** 6
- **Missing values:** 0
- **Classes:** unacc, acc, good, vgood

Dataset source: https://archive.ics.uci.edu/dataset/19/car+evaluation

## Model Performance

| Metric | Result |
|---|---|
| Algorithm | Random Forest |
| Accuracy | 97.98% |
| Macro F1-score | 96.70% |
| Weighted F1-score | 97.98% |
| Training split | 80% |
| Testing split | 20% |
| Minimum accuracy threshold | 90% |

## Quick Start with Docker

```bash
docker run --rm -p 8000:8000 ghcr.io/rbawaneh71-debug/mlops_project:a75d9cb
```

API documentation: http://localhost:8000/docs

## Local Setup

```bash
python -m pip install -r requirements-dev.txt
python train.py
python -m uvicorn app.main:app --port 8000
```

## API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | `/` | Service information |
| GET | `/health` | Health status |
| POST | `/predict` | Car acceptability prediction |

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

*The response above is an illustrative example.*

## Testing

Run the following commands:

```bash
python train.py
python -m ruff check .
python -m pytest -q
```

Latest local test result: **12 tests passed**.

Tests cover API responses, input validation, model loading, edge cases, confidence range, and prediction consistency.

## Docker and Security

- Multi-stage Docker build
- Pinned Python 3.12.15 slim base image
- Non-root runtime user (UID 10001)
- Docker HEALTHCHECK
- Separate runtime and development dependencies
- Trivy vulnerability scanning

## CI/CD Pipeline

GitHub Actions runs automated validation when a pull request targets the `main` branch.

The validation pipeline performs:

1. Dependency installation
2. Ruff linting
3. Model training and quality validation
4. Automated testing

When changes are pushed to `main`, the pipeline additionally performs:

5. Docker image build
6. Trivy security scan
7. Image publishing to GitHub Container Registry (GHCR)

Docker images are tagged with the short Git commit SHA. Third-party GitHub Actions are pinned to full commit SHAs.

## MLflow Experiment Tracking

MLflow tracks model training experiments locally.

Tracked information includes:

- Model parameters and training configuration
- Dataset information
- Accuracy, macro F1-score, and weighted F1-score
- Trained model artifact

The tracking database uses local SQLite.

Start the MLflow UI:

```bash
mlflow ui --host 127.0.0.1 --port 5000
```

Open http://127.0.0.1:5000 to view experiments.

## Model Promotion Gate

The project includes a model quality gate that checks the latest MLflow run.

Run:

```bash
python scripts/promote_model.py
```

The script approves the model when its accuracy is at least 0.90. Otherwise, promotion is rejected.

This is an initial quality gate; automated deployment to a model registry or production environment is not configured.

## Kubernetes Deployment

The application can be deployed locally using Minikube and Kustomize.

Start Minikube:

```bash
minikube start --driver=docker
```

Apply Kubernetes resources:

```bash
kubectl apply -k k8s/
```

Check deployment status:

```bash
kubectl get pods
kubectl get deployments,services
kubectl rollout status deployment/car-evaluation-api
```

Access the service:

```bash
kubectl port-forward service/car-evaluation-service 8001:8000
```

Health check:

```bash
curl http://127.0.0.1:8001/health
```

The application was tested successfully on Minikube, including health checks and prediction requests.

Kubernetes resources are managed using Kustomize. No Argo CD or Flux continuous reconciliation controller is currently configured.

## Project Documentation

- `RUNBOOK.md`: Operational instructions and troubleshooting.
- `architecture.md`: Project architecture diagram.
- `COST.md`: Infrastructure cost analysis.

## Project Status

- [x] MLflow experiment tracking
- [x] Model promotion gate
- [x] Minikube deployment
- [x] Kubernetes and Kustomize manifests
- [x] Runbook
- [x] Architecture diagram
- [x] Cost analysis
## Part 2 - Student 1: LLM Serving and Agent Integration

- Selected model: qwen2.5:3b (academic use).
- Both evaluated models passed all four bilingual benchmark tests.
- Selected model average latency: 12.716 seconds.
- Agent API: POST /agent/chat
- Swagger UI: http://localhost:8003/docs

### Documentation

- [Setup Guide](docs/STUDENT1_SETUP.md)
- [Model Selection](docs/MODEL_SELECTION.md)
- [3B Benchmark](docs/benchmark_qwen2.5_3b.json)
- [7B Benchmark](docs/benchmark_qwen2.5_7b.json)

Docker Compose was used to reduce local infrastructure overhead.
Available Docker memory: 7.604 GiB.
Minikube memory constraints and Lab 6 alignment remain unverified.
