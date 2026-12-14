

from pathlib import Path
from typing import Literal

import joblib
import pandas as pd
from fastapi import FastAPI
from pydantic import BaseModel

BASE_DIR = Path(__file__).resolve().parent.parent

model = joblib.load(BASE_DIR / "models" / "car_model.joblib")

app = FastAPI(
    title="Car Evaluation API",
    version="1.0.0",
)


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
def predict(car: CarInput):
    data = pd.DataFrame([car.model_dump()])

    prediction = model.predict(data)[0]
    confidence = model.predict_proba(data)[0].max()

    return {
        "prediction": str(prediction),
        "confidence": float(confidence),
    }
