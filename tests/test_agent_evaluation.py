
import json
from unittest.mock import patch

import httpx
from fastapi.testclient import TestClient

from agent.main import app

client = TestClient(app)


INCOMPLETE_FEATURES = {
    "buying": "low",
    "maint": None,
    "doors": None,
    "persons": None,
    "lug_boot": None,
    "safety": "high",
}

COMPLETE_FEATURES = {
    "buying": "low",
    "maint": "low",
    "doors": "4",
    "persons": "4",
    "lug_boot": "big",
    "safety": "high",
}


def ollama_response(features):
    return httpx.Response(
        200,
        json={
            "message": {
                "content": json.dumps(features)
            },
            "prompt_eval_count": 100,
            "eval_count": 30,
        },
        request=httpx.Request(
            "POST",
            "http://localhost:11434/api/chat"
        ),
    )


def prediction_response():
    return httpx.Response(
        200,
        json={
            "prediction": "vgood",
            "confidence": 0.765,
        },
        request=httpx.Request(
            "POST",
            "http://localhost:8000/predict"
        ),
    )


def test_incomplete_input_does_not_call_prediction_api():
    with patch("agent.main.httpx.Client") as mock_client:
        mock_client.return_value.__enter__.return_value.post.return_value = (
            ollama_response(INCOMPLETE_FEATURES)
        )

        response = client.post(
            "/agent/chat",
            json={
                "message": "The car has a low buying price and high safety."
            },
        )

    assert response.status_code == 200

    data = response.json()

    assert data["status"] == "needs_input"
    assert data["features"] == INCOMPLETE_FEATURES

    # Only Ollama was called. Prediction API was not called.
    assert (
        mock_client.return_value.__enter__.return_value.post.call_count
        == 1
    )


def test_complete_input_calls_prediction_api():
    with patch("agent.main.httpx.Client") as mock_client:
        mocked_post = (
            mock_client.return_value.__enter__.return_value.post
        )

        mocked_post.side_effect = [
            ollama_response(COMPLETE_FEATURES),
            prediction_response(),
        ]

        response = client.post(
            "/agent/chat",
            json={
                "message": (
                    "The car has low buying and maintenance costs, "
                    "4 doors, 4 persons, big luggage boot and high safety."
                )
            },
        )

    assert response.status_code == 200

    data = response.json()

    assert data["status"] == "ok"
    assert data["features"] == COMPLETE_FEATURES
    assert data["prediction"] == "vgood"
    assert data["confidence"] == 0.765

    # First call: Ollama. Second call: Prediction API.
    assert mocked_post.call_count == 2

    first_url = mocked_post.call_args_list[0].args[0]
    second_url = mocked_post.call_args_list[1].args[0]

    assert first_url.endswith("/api/chat")
    assert second_url.endswith("/predict")


def test_arabic_incomplete_input():
    with patch("agent.main.httpx.Client") as mock_client:
        mock_client.return_value.__enter__.return_value.post.return_value = (
            ollama_response(INCOMPLETE_FEATURES)
        )

        response = client.post(
            "/agent/chat",
            json={
                "message": "سيارة سعرها منخفض ومستوى الأمان مرتفع"
            },
        )

    assert response.status_code == 200
    assert response.json()["status"] == "needs_input"


def test_invalid_prediction_response_returns_502():
    invalid_prediction = httpx.Response(
        200,
        json={
            "prediction": "unknown",
            "confidence": 0.8,
        },
        request=httpx.Request(
            "POST",
            "http://localhost:8000/predict"
        ),
    )

    with patch("agent.main.httpx.Client") as mock_client:
        mock_client.return_value.__enter__.return_value.post.side_effect = [
            ollama_response(COMPLETE_FEATURES),
            invalid_prediction,
        ]

        response = client.post(
            "/agent/chat",
            json={"message": "Complete car description"},
        )

    assert response.status_code == 502


def test_empty_message_is_rejected():
    response = client.post(
        "/agent/chat",
        json={"message": ""},
    )

    assert response.status_code == 422
