import json
from pathlib import Path
from typing import Literal

import joblib
import pandas as pd
from fastapi import FastAPI, Request
from pydantic import BaseModel
from prometheus_client import Counter, Gauge

from observability.tracing import setup_tracing
from observability.metrics import ServiceMetrics
from opentelemetry.trace import SpanKind
from opentelemetry.trace.propagation.tracecontext import TraceContextTextMapPropagator


BASE_DIR = Path(__file__).resolve().parent.parent

model = joblib.load(
    BASE_DIR / "models" / "car_model.joblib"
)

app = FastAPI(
    title="Car Evaluation API",
    version="1.0.0",
)

tracer = setup_tracing("car-evaluation-api")

metrics = ServiceMetrics(app, "/predict")


# Load training baseline

baseline_path = BASE_DIR / "models" / "drift_baseline.json"

baseline = json.loads(
    baseline_path.read_text(encoding="utf-8")
)


# Track incoming feature categories

feature_counter = Counter(
    "mlops_feature_observations_total",
    "Observed input feature categories",
    ["feature", "category"],
    registry=metrics.registry
)


# Export training reference distributions

baseline_gauge = Gauge(
    "mlops_feature_baseline_ratio",
    "Training feature distribution",
    ["feature", "category"],
    registry=metrics.registry
)


for feature, categories in baseline.items():

    for category, ratio in categories.items():

        baseline_gauge.labels(feature, category).set(ratio)

        feature_counter.labels(feature, category)


class CarInput(BaseModel):

    buying: Literal["vhigh", "high", "med", "low"]
    maint: Literal["vhigh", "high", "med", "low"]
    doors: Literal["2", "3", "4", "5more"]
    persons: Literal["2", "4", "more"]
    lug_boot: Literal["small", "med", "big"]
    safety: Literal["low", "med", "high"]


@app.get("/")
def root():
    return {"message": "Car Evaluation API"}


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/predict")
def predict(car: CarInput, request: Request):

    context = TraceContextTextMapPropagator().extract(
        dict(request.headers)
    )

    with tracer.start_as_current_span(
        "POST /predict",
        context=context,
        kind=SpanKind.SERVER
    ):

        features = car.model_dump()

        # Record incoming data for drift monitoring

        for feature, category in features.items():

            feature_counter.labels(
                feature,
                category
            ).inc()

        data = pd.DataFrame([features])

        with tracer.start_as_current_span("model.predict"):

            prediction = model.predict(data)[0]

            confidence = model.predict_proba(data)[0].max()

        return {
            "prediction": str(prediction),
            "confidence": float(confidence)
        }