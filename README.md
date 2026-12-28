# Car Evaluation ML Service

[![CI](https://github.com/rbawaneh71-debug/Mlops_project/actions/workflows/ci.yml/badge.svg)](https://github.com/rbawaneh71-debug/Mlops_project/actions)

## Project Overview

A machine learning service that predicts car acceptability based on six categorical features using a Random Forest classifier and FastAPI.

Developed for AI381 - Machine Learning Operations.

## Dataset

- **Source:** UCI Car Evaluation Dataset
- **Records:** 1,728
- **Input features:** 6
- **Missing values:** 0
- **Classes:** unacc, acc, good, vgood
- **Dataset source:** https://archive.ics.uci.edu/dataset/19/car+evaluation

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

Install dependencies:

```bash
python -m pip install -r requirements-dev.txt
```

Train the model:

```bash
python train.py
```

Run the API:

```bash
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

The response above is an illustrative example.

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

- Multi-stage Docker build.
- Pinned Python 3.12.15 slim base image.
- Non-root runtime user (UID 10001).
- Docker HEALTHCHECK.
- Separate runtime and development dependencies.
- Trivy vulnerability scanning.

## CI/CD Pipeline

GitHub Actions runs automated validation when a pull request targets the main branch.

The validation pipeline performs:

- Dependency installation.
- Ruff linting.
- Model training and quality validation.
- Automated testing.

When changes are pushed to main, the pipeline additionally performs:

- Docker image build.
- Trivy security scan.
- Image publishing to GitHub Container Registry (GHCR).

Docker images are tagged with the short Git commit SHA. Third-party GitHub Actions are pinned to full commit SHAs.

## MLflow Experiment Tracking

MLflow tracks model training experiments locally.

Tracked information includes:

- Model parameters and training configuration.
- Dataset information.
- Accuracy, macro F1-score, and weighted F1-score.
- Trained model artifact.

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

---

# Part 2 - Student 1: LLM Serving and Agent Integration

## Model Selection

Selected model: `qwen2.5:3b` (academic use).

Both evaluated models passed all four bilingual benchmark tests.

Selected model average latency: 12.716 seconds.

## Agent API

The AI Agent provides a conversational interface for car evaluation.

- **Endpoint:** `POST /agent/chat`
- **Health endpoint:** `GET /health`
- **Swagger UI:** http://localhost:8002/docs
- **Selected model:** Qwen 2.5 3B served through Ollama.

The agent extracts the six car evaluation features from user messages, identifies missing information, and communicates with the Prediction API to obtain a prediction.

The integration was tested successfully, including feature extraction and prediction responses.

## Documentation

- Setup Guide
- Model Selection
- 3B Benchmark
- 7B Benchmark

---

# Part 3 - Student 3: Kubernetes Deployment and GitOps

This part focuses on container orchestration, Kubernetes deployment, and GitOps-based management of application resources.

## Responsibilities

- Preparing and configuring Kubernetes manifests.
- Deploying the application on Minikube.
- Configuring Argo CD and connecting it to the GitHub repository.
- Validating Kubernetes manifests and verifying successful synchronization.
- Documenting deployment commands and operational procedures.

## Kubernetes Manifests

The Kubernetes deployment uses Kustomize to manage application resources.

The configuration includes:

| File | Description |
|---|---|
| `deployment.yaml` | Car Evaluation API Deployment |
| `service.yaml` | Car Evaluation API Service |
| `agent-deployment.yaml` | AI Agent Deployment |
| `agent-service.yaml` | AI Agent Service |
| `kustomization.yaml` | Kustomize resource configuration |

## Minikube Deployment

Start Minikube:

```bash
minikube start --driver=docker
```

Validate the Kubernetes manifests:

```bash
kubectl kustomize k8s/
```

Apply the Kubernetes resources:

```bash
kubectl apply -k k8s/
```

Check deployments, pods, and services:

```bash
kubectl get deployments,pods,services -n default
```

Check rollout status:

```bash
kubectl rollout status deployment/car-evaluation-api -n default
kubectl rollout status deployment/car-evaluation-agent -n default
```

## Accessing the Services

### Car Evaluation API

```bash
kubectl port-forward service/car-evaluation-service 8001:8000 -n default
```

Health check:

```bash
curl http://localhost:8001/health
```

### AI Agent

```bash
kubectl port-forward service/car-evaluation-agent-service 8002:8002 -n default
```

Health check:

```bash
curl http://localhost:8002/health
```

## Argo CD and GitOps

Argo CD is configured to monitor the project's GitHub repository and manage the Kubernetes resources using GitOps.

**Argo CD configuration:**

- Application: `car-evaluation-gitops`
- Repository: `https://github.com/rbawaneh71-debug/Mlops_project.git`
- Branch: `student2/evaluation-guardrails`
- Application path: `k8s/`
- Destination namespace: `default`

Synchronization is triggered manually through the Argo CD dashboard.

Check the application status:

```bash
kubectl get application car-evaluation-gitops -n argocd
```

## Deployment Verification

The deployment was successfully verified on Minikube.

Verified results:

- Car Evaluation API Deployment: 1/1 Ready.
- AI Agent Deployment: 1/1 Ready.
- API Pod: Running.
- AI Agent Pod: Running.
- Agent health check: Passed.
- Agent chat endpoint: Successfully tested.
- Prediction API integration: Successful.
- Argo CD Sync Status: Synced.
- Argo CD Health Status: Healthy.

The AI Agent successfully extracts car features, communicates with the Prediction API, and returns a prediction using the Qwen 2.5 3B model served through Ollama.

---

## Project Documentation

- `RUNBOOK.md`: Operational instructions and troubleshooting.
- `architecture.md`: Project architecture diagram.
- `COST.md`: Infrastructure cost analysis.

## Project Status

- [x] MLflow experiment tracking.
- [x] Model promotion gate.
- [x] Minikube deployment.
- [x] Kubernetes and Kustomize manifests.
- [x] Runbook.
- [x] Architecture diagram.
- [x] Cost analysis.
- [x] AI Agent integration.
- [x] Argo CD GitOps configuration.
- [x] Kubernetes deployment verification.

## Infrastructure Notes

Docker Compose was used to reduce local infrastructure overhead during the LLM serving and agent integration work.

The Kubernetes deployment was subsequently tested on Minikube, including the API and AI Agent deployments, health checks, prediction integration, and Argo CD synchronization.
