from pathlib import Path

import joblib
from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)

VALID_CAR = {
    "buying": "low",
    "maint": "low",
    "doors": "4",
    "persons": "4",
    "lug_boot": "big",
    "safety": "high",
}


def test_root():
    response = client.get("/")
    assert response.status_code == 200
    assert response.json()["message"] == "Car Evaluation API"


def test_health():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_valid_prediction():
    response = client.post("/predict", json=VALID_CAR)
    assert response.status_code == 200


def test_prediction_class():
    response = client.post("/predict", json=VALID_CAR)
    assert response.json()["prediction"] in [
        "unacc", "acc", "good", "vgood"
    ]


def test_confidence_range():
    response = client.post("/predict", json=VALID_CAR)
    confidence = response.json()["confidence"]
    assert 0 <= confidence <= 1


def test_missing_field():
    data = VALID_CAR.copy()
    del data["safety"]
    response = client.post("/predict", json=data)
    assert response.status_code == 422


def test_invalid_buying():
    data = {**VALID_CAR, "buying": "invalid"}
    response = client.post("/predict", json=data)
    assert response.status_code == 422


def test_invalid_safety():
    data = {**VALID_CAR, "safety": "invalid"}
    response = client.post("/predict", json=data)
    assert response.status_code == 422


def test_empty_request():
    response = client.post("/predict", json={})
    assert response.status_code == 422


def test_prediction_consistency():
    first = client.post("/predict", json=VALID_CAR)
    second = client.post("/predict", json=VALID_CAR)
    assert first.status_code == 200
    assert second.status_code == 200
    assert first.json() == second.json()


def test_model_loads():
    model_path = (
        Path(__file__).resolve().parents[1]
        / "models"
        / "car_model.joblib"
    )

    assert model_path.exists()

    model = joblib.load(model_path)
    assert hasattr(model, "predict_proba")


def test_edge_case():
    data = {
        "buying": "vhigh",
        "maint": "vhigh",
        "doors": "2",
        "persons": "2",
        "lug_boot": "small",
        "safety": "low",
    }

    response = client.post("/predict", json=data)

    assert response.status_code == 200
    assert response.json()["prediction"] in [
        "unacc", "acc", "good", "vgood"
    ]