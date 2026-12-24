
# LLM Model Selection

## 1. Objective

Select a locally hosted LLM for the Car Evaluation Agent
that supports English and Arabic, extracts structured car
attributes, and integrates with the Part 1 prediction API.

## 2. Candidate Models

- qwen2.5:3b
- qwen2.5:7b

Both models were downloaded and served locally using Ollama
with Docker Compose.

## 3. Testing Environment

- Operating system: Windows
- Host RAM: approximately 15.7 GiB
- Docker memory limit: 7.604 GiB
- Inference processor: CPU
- Serving framework: Ollama
- Agent framework: FastAPI
- Temperature: 0
- Context length: 4096
- Prediction backend: Part 1 Car Evaluation API

## 4. Evaluation Methodology

Both models were evaluated using the same four bilingual
test cases and the same structured extraction schema.

Test cases:

1. English incomplete input
2. Arabic incomplete input
3. English complete input
4. Arabic complete input

The benchmark measures:

- Exact feature extraction
- Correct handling of missing attributes
- Prediction correctness
- Arabic and English support
- End-to-end response latency
- Input and output token usage

The benchmark uses explicit UTF-8 encoding to ensure
correct transmission of Arabic text.

Initial curl-based Arabic tests produced incorrect results.
After switching to Python with explicit UTF-8 encoding,
both models passed all four tests.

The final comparison includes the first request latency.
Model loading may affect the first request.

## 5. Benchmark Results

| Metric | Qwen 2.5 3B | Qwen 2.5 7B |
|---|---:|---:|
| English Incomplete | PASS | PASS |
| Arabic Incomplete | PASS | PASS |
| English Complete | PASS | PASS |
| Arabic Complete | PASS | PASS |
| Overall Pass Rate | 100% | 100% |
| English Pass Rate | 100% | 100% |
| Arabic Pass Rate | 100% | 100% |
| Average Latency | 12.716 s | 24.410 s |
| Average Input Tokens | 371.25 | 371.25 |
| Average Output Tokens | 46 | 46 |
| Download Size | 1.9 GB | 4.7 GB |
| Observed Container RAM | 3.849 GiB | 4.751 GiB |
| API Fees | $0 | $0 |
| Data Residency | Local | Local |
| License | Qwen Research | Apache 2.0 |

Memory measurements are point-in-time observations,
not peak memory measurements.

## 6. Detailed Latency Results

| Test Case | Qwen 2.5 3B | Qwen 2.5 7B |
|---|---:|---:|
| English Incomplete | 21.02 s | 47.35 s |
| Arabic Incomplete | 8.44 s | 15.20 s |
| English Complete | 10.63 s | 17.19 s |
| Arabic Complete | 10.77 s | 17.90 s |
| Average | 12.716 s | 24.410 s |

Qwen 2.5 3B reduced average latency by approximately
47.9% compared with Qwen 2.5 7B.

## 7. Cost Analysis

Both models run locally without paid external LLM APIs.

- External LLM API fees: $0
- Hosting: existing local laptop
- Electricity and hardware usage: not measured

Local inference is not entirely cost-free because it
consumes CPU, memory, electricity, and storage.

## 8. License Verification

Licenses were inspected directly using Ollama.

### Qwen 2.5 3B

License: Qwen Research License Agreement,
September 19, 2024.

The license permits non-commercial research and
evaluation under its terms. Commercial use requires
additional licensing from the provider.

### Qwen 2.5 7B

License: Apache License, Version 2.0.

Commercial use, modification, and redistribution
are permitted subject to the license conditions.

## 9. Data Residency and Privacy

LLM inference is performed locally through Ollama.

The Agent communicates with the local Ollama endpoint
and the local Part 1 prediction API.

No external hosted LLM API is required.

Local processing reduces external data exposure,
provided no external forwarding or telemetry is enabled.

## 10. Selected Model

Selected model: qwen2.5:3b

Qwen 2.5 3B was selected for this non-commercial
academic project because:

- It passed all four benchmark tests.
- It correctly processed Arabic and English inputs.
- It achieved the same tested prediction results as 7B.
- It reduced average latency by approximately 47.9%.
- It requires less storage and observed container memory.
- It runs locally without external LLM API fees.

Qwen 2.5 7B remains an alternative where a more
permissive commercial-use license is required.

## 11. Deployment Decision

Docker Compose was used for local development.

The Docker environment has a memory limit of 7.604 GiB.
Ollama and the Part 1 prediction service must share
available resources.

Docker Compose avoids additional local Kubernetes
overhead during development.

Minikube deployment was not benchmarked in this evaluation.
Therefore, insufficient Minikube memory has not been proven.

## 12. Reproducibility

Benchmark script:

    agent/benchmark.py

Benchmark evidence:

- benchmark_qwen2.5_3b.json
- benchmark_qwen2.5_7b.json

Run the benchmark from the repository root:

    python -X utf8 agent/benchmark.py

Ensure the benchmark URL matches the running Agent port
and OLLAMA_MODEL is set to the model being evaluated.

## 13. Limitations

- Only four benchmark cases were evaluated.
- Results are specific to the tested hardware and prompts.
- First-request latency may include model loading.
- Electricity consumption was not measured.
- Peak memory consumption was not measured.
- Lab 6 model-selection alignment remains to be verified.

The reported 100% pass rate applies only to the
evaluated test cases, not general language accuracy.
