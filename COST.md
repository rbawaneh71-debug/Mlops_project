# Cost Analysis – Car Evaluation ML Service

## 1. Overview

This document provides an estimated cost analysis for developing and running the Car Evaluation ML Service.

The project uses open-source tools and a local Kubernetes environment to minimize infrastructure expenses.

## 2. Infrastructure Costs

| Component | Technology | Estimated Cost |
|---|---|---:|
| Machine Learning | Python, Scikit-learn | $0 |
| API Framework | FastAPI | $0 |
| Experiment Tracking | MLflow (local SQLite) | $0 |
| Containerization | Docker Desktop | $0 |
| Container Registry | GitHub Container Registry | $0 under applicable free usage limits |
| CI/CD | GitHub Actions | $0 within available free minutes |
| Security Scanning | Trivy | $0 |
| Kubernetes | Minikube | $0 |
| Manifest Management | Kustomize | $0 |

## 3. Estimated Monthly Cost

For local development and testing:

**Estimated monthly infrastructure cost: $0**

This estimate excludes electricity, internet access, and computer hardware costs.

## 4. Cost Optimization

- Use Minikube locally instead of a managed Kubernetes cluster.
- Use SQLite for local MLflow tracking.
- Use open-source machine learning libraries.
- Reuse Docker images when possible.
- Configure CPU and memory resource requests and limits.
- Use GitHub Actions within the available free usage allowance.

## 5. Production Considerations

A production deployment may introduce additional costs, including:

- Cloud virtual machines or managed Kubernetes.
- Persistent storage.
- Monitoring and logging services.
- Container registry storage and data transfer.
- CI/CD usage beyond free allowances.

Actual production costs depend on the cloud provider, workload, and resource consumption.

## 6. Conclusion

The current project can be developed, tested, and demonstrated locally with no additional infrastructure spending, assuming existing hardware and free service allowances are available.