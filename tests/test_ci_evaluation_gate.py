
import json
from pathlib import Path
from unittest.mock import patch

import httpx
from fastapi.testclient import TestClient

from agent.main import app


ROOT = Path(__file__).resolve().parents[1]
GOLDEN_SET_PATH = ROOT / "tests" / "golden_set.json"

client = TestClient(app)


def acceptance_checks(metrics, thresholds):
    return {
        name: metrics[name] >= threshold
        for name, threshold in thresholds.items()
    }


def mock_ollama_response(features):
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
            "http://localhost:11434/api/chat",
        ),
    )


def mock_prediction_response():
    return httpx.Response(
        200,
        json={
            "prediction": "vgood",
            "confidence": 0.765,
        },
        request=httpx.Request(
            "POST",
            "http://localhost:8000/predict",
        ),
    )


def test_ci_golden_set_evaluation_passes_thresholds():
    golden = json.loads(
        GOLDEN_SET_PATH.read_text(encoding="utf-8")
    )

    results = []

    for case in golden["tests"]:
        expected_features = case["expected_features"]
        complete = case["expected_status"] == "ok"

        with patch("agent.main.httpx.Client") as mock_client:
            mocked_post = (
                mock_client.return_value.__enter__.return_value.post
            )

            if complete:
                mocked_post.side_effect = [
                    mock_ollama_response(expected_features),
                    mock_prediction_response(),
                ]
            else:
                mocked_post.return_value = (
                    mock_ollama_response(expected_features)
                )

            response = client.post(
                "/agent/chat",
                json={"message": case["message"]},
            )

        assert response.status_code == 200

        data = response.json()

        features_correct = (
            data.get("features") == expected_features
        )

        status_correct = (
            data.get("status") == case["expected_status"]
        )

        if complete:
            confidence = data.get("confidence")

            tool_success = (
                data.get("prediction")
                == case["expected_prediction"]
                and isinstance(confidence, (int, float))
                and 0 <= confidence <= 1
                and mocked_post.call_count == 2
            )
        else:
            expected_missing = sorted(
                key
                for key, value in expected_features.items()
                if value is None
            )

            tool_success = (
                "prediction" not in data
                and sorted(data.get("missing", []))
                == expected_missing
                and mocked_post.call_count == 1
            )

        results.append({
            "language": case["language"],
            "passed": (
                features_correct
                and status_correct
                and tool_success
            ),
            "actual_features": data.get("features", {}),
            "features_correct": features_correct,
            "tool_success": tool_success,
        })

    total = len(results)

    passed = sum(
        result["passed"] for result in results
    )

    english = [
        result for result in results
        if result["language"] == "English"
    ]

    arabic = [
        result for result in results
        if result["language"] == "Arabic"
    ]

    total_fields = sum(
        len(case["expected_features"])
        for case in golden["tests"]
    )

    correct_fields = sum(
        result["actual_features"].get(key) == expected
        for case, result in zip(golden["tests"], results)
        for key, expected in case["expected_features"].items()
    )

    complete_count = sum(
        case["expected_status"] == "ok"
        for case in golden["tests"]
    )

    tool_successes = sum(
        result["tool_success"]
        for result, case in zip(results, golden["tests"])
        if case["expected_status"] == "ok"
    )

    metrics = {
        "overall_pass_rate": passed / total * 100,
        "english_pass_rate": (
            sum(item["passed"] for item in english)
            / len(english) * 100
        ),
        "arabic_pass_rate": (
            sum(item["passed"] for item in arabic)
            / len(arabic) * 100
        ),
        "feature_accuracy": (
            correct_fields / total_fields * 100
        ),
        "tool_call_success_rate": (
            tool_successes / complete_count * 100
            if complete_count else 0
        ),
    }

    checks = acceptance_checks(
        metrics,
        golden["acceptance_thresholds"],
    )

    assert all(checks.values()), (
        f"Evaluation Gate rejected results: "
        f"Metrics={metrics}, Checks={checks}"
    )


def test_gate_accepts_metrics_at_threshold():
    thresholds = {
        "overall_pass_rate": 100,
        "english_pass_rate": 100,
        "arabic_pass_rate": 100,
        "feature_accuracy": 100,
        "tool_call_success_rate": 100,
    }

    metrics = thresholds.copy()

    checks = acceptance_checks(metrics, thresholds)

    assert all(checks.values())


def test_gate_rejects_metrics_below_threshold():
    thresholds = {
        "overall_pass_rate": 100,
        "english_pass_rate": 100,
        "arabic_pass_rate": 100,
        "feature_accuracy": 100,
        "tool_call_success_rate": 100,
    }

    metrics = thresholds.copy()
    metrics["overall_pass_rate"] = 75

    checks = acceptance_checks(metrics, thresholds)

    assert not all(checks.values())
    assert checks["overall_pass_rate"] is False
