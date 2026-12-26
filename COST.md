
# FinOps and Cost Analysis – Car Evaluation ML Service

## 1. Overview

This document analyzes the infrastructure costs, LLM token usage, response latency, and cost optimization of the Car Evaluation ML Service.

The AI Agent runs locally using Ollama with the `qwen2.5:3b` model. The project uses open-source tools and local infrastructure to minimize operating expenses.

## 2. Infrastructure Costs

| Component | Technology | Estimated Cost |
|---|---|---:|
| Machine Learning | Python, Scikit-learn | $0 |
| API Framework | FastAPI | $0 |
| LLM Inference | Ollama, qwen2.5:3b (local) | $0 API fees |
| Experiment Tracking | MLflow (local SQLite) | $0 |
| Containerization | Docker Desktop | $0 under applicable terms |
| Container Registry | GitHub Container Registry | $0 within applicable free limits |
| CI/CD | GitHub Actions | $0 within available free minutes |
| Security Scanning | Trivy | $0 |
| Kubernetes | Minikube | $0 |
| Manifest Management | Kustomize | $0 |

## 3. LLM Evaluation Measurements

The Golden Set contains four test cases:
- Two English cases.
- Two Arabic cases.

### 3.1 Baseline Measurements (Before Prompt Optimization)

| Metric | Result |
|---|---:|
| Total test cases | 4 |
| Passed cases | 4 |
| Overall pass rate | 100% |
| English pass rate | 100% |
| Arabic pass rate | 100% |
| Feature accuracy | 100% |
| Input tokens | 1,485 |
| Output tokens | 184 |
| Total tokens | 1,669 |
| Average latency | 6.181 seconds |

### 3.2 Optimized Measurements (After Prompt Optimization)

| Metric | Result |
|---|---:|
| Total test cases | 4 |
| Passed cases | 4 |
| Overall pass rate | 100% |
| English pass rate | 100% |
| Arabic pass rate | 100% |
| Feature accuracy | 100% |
| Input tokens | 1,485 |
| Output tokens | 184 |
| Total tokens | 1,669 |
| Average latency | 4.355 seconds |

## 4. Optimization Results

The system prompt was simplified to remove redundant instructions while preserving:
- Arabic and English attribute extraction.
- The six required car attributes.
- Allowed values and Arabic mappings.
- Missing-value handling using null.
- Protection against user instructions embedded in input.

### Before and After Comparison

| Metric | Before | After |
|---|---:|---:|
| Average latency | 6.181 s | 4.355 s |
| Total tokens | 1,669 | 1,669 |
| Pass rate | 100% | 100% |

Latency improvement:

**29.5% reduction**

Token reduction:

**0% measured reduction**

The optimization improved observed response latency without reducing evaluation accuracy. However, token usage remained unchanged in this evaluation.

These measurements represent one evaluation run before and one after optimization. More repeated runs are required to confirm the latency improvement.

## 5. Estimated Token Usage per Request

Based on four Golden Set test cases:

| Metric | Average per Request |
|---|---:|
| Input tokens | 371.25 |
| Output tokens | 46 |
| Total tokens | 417.25 |

Estimated usage for 1,000 requests:

| Metric | Estimated Tokens |
|---|---:|
| Input tokens | 371,250 |
| Output tokens | 46,000 |
| Total tokens | 417,250 |

These estimates assume the same average request characteristics as the Golden Set.

## 6. Estimated Operating Cost

The LLM runs locally through Ollama, so there are no external LLM API token charges.

| Cost Item | Estimated Cost |
|---|---:|
| Local LLM API fees | $0 |
| Local ML inference API fees | $0 |
| Additional monthly infrastructure | $0 under the current local setup |

Electricity and hardware costs are excluded because total system power consumption during inference has not been measured.

For future energy measurements:

Energy (kWh) = Power (W) × Runtime (seconds) / 3,600,000

Electricity Cost (JOD) = Energy (kWh) × 0.10

The electricity tariff of 0.10 JOD/kWh is an illustrative assumption, not a measured project expense.

## 7. Cost Optimization Strategies

- Run the LLM locally using Ollama instead of a paid external API.
- Simplify system prompts while preserving extraction accuracy.
- Use a lightweight model suitable for local inference.
- Reuse local Docker images when possible.
- Use SQLite for local MLflow tracking.
- Use Minikube instead of managed Kubernetes during development.
- Monitor token usage and latency for future optimization.

## 8. Production Considerations

Production deployment may introduce additional expenses:
- Cloud compute or managed Kubernetes.
- Persistent storage.
- Monitoring and logging.
- Container registry storage and data transfer.
- Electricity or GPU hosting costs.
- CI/CD usage beyond free allowances.

Actual costs depend on provider pricing and workload requirements.

## 9. Conclusion

The project currently runs locally with no external LLM API charges and no additional monthly infrastructure spending under the stated assumptions.

The prompt optimization maintained 100% Golden Set accuracy and reduced the observed average latency from 6.181 to 4.355 seconds.

Token usage did not decrease in the measured run. Further repeated evaluations and active power measurements are recommended for more reliable performance and energy-cost estimates.
