
# Student 1: LLM Serving and Agent Integration

## Overview

The Car Evaluation Agent uses a locally hosted LLM
to extract structured car attributes from Arabic
and English natural language input.

The Agent validates the extracted attributes and
calls the existing Part 1 prediction API.

## Architecture

User
  -> FastAPI Agent
  -> Ollama LLM
  -> Structured Feature Validation
  -> Part 1 /predict API
  -> Bilingual Response

## Selected Model

qwen2.5:3b

Alternative model: qwen2.5:7b

See MODEL_SELECTION.md for benchmark results,
license verification, and selection rationale.

## Step 1: Start Part 1

Follow the existing repository README to start
the Car Evaluation prediction service.

Expected endpoint:

    http://localhost:8000/predict

Health endpoint:

    http://localhost:8000/health

## Step 2: Start Ollama

From the repository root:

    docker compose -f llm/docker-compose.yml up -d

Download the selected model:

    docker compose -f llm/docker-compose.yml exec ollama ollama pull qwen2.5:3b

Verify installed models:

    docker compose -f llm/docker-compose.yml exec ollama ollama list

## Step 3: Install Agent Dependencies

    python -m pip install -r agent/requirements.txt

## Step 4: Configure and Start the Agent

For Git Bash:

    export OLLAMA_URL=http://localhost:11434
    export OLLAMA_MODEL=qwen2.5:3b
    export PREDICT_URL=http://localhost:8000/predict

Start the Agent:

    python -m uvicorn agent.main:app --host 127.0.0.1 --port 8003

## Step 5: API Documentation

Swagger UI:

    http://localhost:8003/docs

Agent endpoint:

    POST /agent/chat

Health endpoint:

    GET /health

## Step 6: Example Requests

English complete input:

    {"message":"The car has a low buying price, low maintenance cost, 4 doors, capacity for 4 persons, big luggage boot and high safety."}

Arabic complete input:

    {"message":"سيارة سعر شرائها منخفض وتكلفة صيانتها منخفضة ولها 4 أبواب وتتسع لأربعة أشخاص وصندوق أمتعة كبير ومستوى أمان مرتفع"}

Incomplete input:

    {"message":"The car has a low buying price and high safety."}

Incomplete requests return needs_input and identify
missing attributes instead of generating a prediction.

The endpoint is stateless. Users must resubmit all
six attributes when providing missing information.

## Step 7: Run the Benchmark

    python -X utf8 agent/benchmark.py

The benchmark evaluates four bilingual test cases,
records latency and token usage, and saves JSON
results inside the docs directory.

## Team Integration

### Student 1

- Local LLM serving
- Model evaluation and selection
- Structured feature extraction
- Agent API
- Part 1 prediction integration

### Student 2

- Input and output guardrails
- Security and safety evaluation
- Agent evaluation

### Student 3

- Deployment integration
- Observability and monitoring
- Infrastructure configuration

## Integration Contract

Agent endpoint:

    POST /agent/chat

Environment variables:

| Variable | Default |
|---|---|
| OLLAMA_URL | http://localhost:11434 |
| OLLAMA_MODEL | qwen2.5:3b |
| PREDICT_URL | http://localhost:8000/predict |

The Agent exposes token usage in its response.

The Agent validates extracted attributes and uses
a configured prediction URL rather than accepting
arbitrary tool URLs from users.

The final prediction is obtained from Part 1,
not invented by the LLM.

For containerized deployment, replace localhost
with the appropriate internal service addresses.

## Deployment Notes

Docker Compose was used for local development.

The available Docker memory limit was 7.604 GiB.
Minikube deployment and its memory requirements
have not yet been experimentally verified.

Coordinate final Kubernetes deployment with
Student 3.
