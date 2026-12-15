
# Car Evaluation ML Service – Architecture

```mermaid
flowchart TD
    A[UCI Car Evaluation Dataset] --> B[Data Processing]
    B --> C[Random Forest Training]
    C --> D[Model Evaluation]
    D --> E{Accuracy >= 90%?}
    E -->|Yes| F[Model Saved]
    E -->|No| G[Promotion Rejected]

    C --> H[MLflow Experiment Tracking]
    D --> H
    F --> I[Docker Image Build]
    I --> J[GitHub Actions CI/CD]
    J --> K[Trivy Security Scan]
    K --> L[GitHub Container Registry]

    L --> M[Minikube Kubernetes]
    M --> N[FastAPI Deployment]
    N --> O[Kubernetes Service]
    O --> P[Health Endpoint]
    O --> Q[Prediction Endpoint]
    Q --> R[Car Evaluation Prediction]
    
    S[Kustomize Manifests] --> M
    T[Model Promotion Gate] --> E
