# Runbook – Car Evaluation ML Service

## 1. Overview

This runbook describes how to install, train, run, test, and deploy the Car Evaluation ML Service.

The application uses a Random Forest model and FastAPI to predict car acceptability.

## 2. Prerequisites

Make sure the following tools are installed:

- Python 3.12
- Docker Desktop
- kubectl
- Minikube
- Git

## 3. Local Setup

Open PowerShell in the project directory.

Install dependencies:

```powershell
python -m pip install -r requirements-dev.txt
```

Train the model:

```powershell
python train.py
```

Start the API:

```powershell
python -m uvicorn app.main:app --host 0.0.0.0 --port 8000
```

API documentation:

http://127.0.0.1:8000/docs

## 4. Health Check

Check whether the API is running:

```powershell
Invoke-RestMethod http://127.0.0.1:8000/health
```

Expected response:

```json
{
  "status": "ok"
}
```

## 5. Prediction Test

Send a prediction request:

```powershell
$body = @{
    buying = "vhigh"
    maint = "vhigh"
    doors = "2"
    persons = "2"
    lug_boot = "small"
    safety = "low"
} | ConvertTo-Json

Invoke-RestMethod -Uri http://127.0.0.1:8000/predict -Method Post -ContentType "application/json" -Body $body
```

## 6. Testing and Code Quality

Run linting:

```powershell
python -m ruff check .
```

Run automated tests:

```powershell
python -m pytest -q
```

## 7. Docker

Run the published Docker image:

```powershell
docker run --rm -p 8000:8000 ghcr.io/rbawaneh71-debug/mlops_project:a75d9cb
```

## 8. Minikube Deployment

Start Minikube:

```powershell
minikube start --driver=docker
```

Check cluster status:

```powershell
kubectl get nodes
```

Apply Kubernetes manifests:

```powershell
kubectl apply -k k8s/
```

Check deployment:

```powershell
kubectl get pods
kubectl get deployments,services
```

Check rollout:

```powershell
kubectl rollout status deployment/car-evaluation-api
```

## 9. Access the Kubernetes Service

Forward local port 8001 to the service:

```powershell
kubectl port-forward service/car-evaluation-service 8001:8000
```

Keep this terminal open.

In another terminal, test:

```powershell
Invoke-RestMethod http://127.0.0.1:8001/health
```

## 10. Troubleshooting

### Pod is not running

```powershell
kubectl get pods
kubectl describe pod <pod-name>
```

### View application logs

```powershell
kubectl logs deployment/car-evaluation-api
```

### Port 8000 is already in use

Use another local port:

```powershell
kubectl port-forward service/car-evaluation-service 8001:8000
```

### Restart the deployment

```powershell
kubectl rollout restart deployment/car-evaluation-api
```

## 11. Stop the Environment

Stop port forwarding using Ctrl+C in its terminal.

Stop Minikube:

```powershell
minikube stop
```

## 12. Model Promotion Gate

Run the model promotion check:

```powershell
python scripts/promote_model.py
```

The model is approved when its accuracy meets or exceeds the configured threshold of 0.90.