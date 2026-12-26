
import json
import os
import sys
import time
from pathlib import Path

import httpx

ROOT = Path(__file__).resolve().parents[1]

GOLDEN_SET = ROOT / "tests" / "golden_set.json"
RESULTS_FILE = ROOT / "docs" / "evaluation_results.json"

AGENT_URL = os.getenv(
    "AGENT_URL",
    "http://127.0.0.1:8003/agent/chat"
)

TIMEOUT = 180


def evaluate_test(client, test):
    start = time.perf_counter()

    result = {
        "id": test["id"],
        "language": test["language"],
        "passed": False
    }

    try:
        response = client.post(
            AGENT_URL,
            json={"message": test["message"]}
        )

        latency = time.perf_counter() - start
        response.raise_for_status()

        data = response.json()

        expected_features = test["expected_features"]
        actual_features = data.get("features", {})

        feature_correct = (
            actual_features == expected_features
        )

        status_correct = (
            data.get("status") == test["expected_status"]
        )

        complete = (
            test["expected_status"] == "ok"
        )

        tool_success = None

        if complete:
            tool_success = (
                data.get("prediction")
                == test.get("expected_prediction")
                and isinstance(data.get("confidence"), (int, float))
                and 0 <= data.get("confidence", -1) <= 1
            )

        else:
            expected_missing = [
                key
                for key, value in expected_features.items()
                if value is None
            ]

            missing_correct = (
                sorted(data.get("missing", []))
                == sorted(expected_missing)
            )

            tool_success = (
                "prediction" not in data
                and missing_correct
            )

        passed = (
            feature_correct
            and status_correct
            and tool_success
        )

        result.update({
            "passed": passed,
            "feature_correct": feature_correct,
            "status_correct": status_correct,
            "tool_success": tool_success,
            "latency_seconds": round(latency, 3),
            "input_tokens": data.get("usage", {}).get(
                "input_tokens"
            ),
            "output_tokens": data.get("usage", {}).get(
                "output_tokens"
            ),
            "expected_features": expected_features,
            "actual_features": actual_features,
            "actual_status": data.get("status"),
            "actual_prediction": data.get("prediction")
        })

    except (httpx.HTTPError, ValueError, TypeError) as exc:
        result["error"] = str(exc)

    return result


def percentage(value, total):
    if total == 0:
        return 0.0

    return round(value / total * 100, 2)


def main():
    golden = json.loads(
        GOLDEN_SET.read_text(encoding="utf-8")
    )

    tests = golden["tests"]
    results = []

    with httpx.Client(timeout=TIMEOUT) as client:
        for test in tests:
            print(f"\nRunning {test['id']} ({test['language']})")

            result = evaluate_test(client, test)
            results.append(result)

            print(
                "PASS" if result["passed"] else "FAIL"
            )

            if "error" in result:
                print(result["error"])

    total = len(results)
    passed = sum(r["passed"] for r in results)

    english = [
        r for r in results
        if r["language"] == "English"
    ]

    arabic = [
        r for r in results
        if r["language"] == "Arabic"
    ]

    all_fields = sum(
        len(t["expected_features"])
        for t in tests
    )

    correct_fields = sum(
        sum(
            actual.get(key) == expected
            for key, expected in t["expected_features"].items()
        )
        for t, actual in zip(
            tests,
            [r.get("actual_features", {}) for r in results]
        )
    )

    complete_results = [
        r for r, t in zip(results, tests)
        if t["expected_status"] == "ok"
    ]

    tool_successes = sum(
        r.get("tool_success") is True
        for r in complete_results
    )

    latencies = [
        r["latency_seconds"]
        for r in results
        if "latency_seconds" in r
    ]

    input_tokens = [
        r["input_tokens"]
        for r in results
        if isinstance(r.get("input_tokens"), int)
    ]

    output_tokens = [
        r["output_tokens"]
        for r in results
        if isinstance(r.get("output_tokens"), int)
    ]

    thresholds = golden["acceptance_thresholds"]

    metrics = {
        "total_tests": total,
        "passed_tests": passed,
        "failed_tests": total - passed,
        "overall_pass_rate": percentage(passed, total),
        "english_pass_rate": percentage(
            sum(r["passed"] for r in english),
            len(english)
        ),
        "arabic_pass_rate": percentage(
            sum(r["passed"] for r in arabic),
            len(arabic)
        ),
        "feature_accuracy": percentage(
            correct_fields,
            all_fields
        ),
        "tool_call_success_rate": percentage(
            tool_successes,
            len(complete_results)
        ),
        "average_latency_seconds": (
            round(sum(latencies) / len(latencies), 3)
            if latencies else None
        ),
        "total_input_tokens": sum(input_tokens),
        "total_output_tokens": sum(output_tokens)
    }

    checks = {
        "overall_pass_rate": (
            metrics["overall_pass_rate"]
            >= thresholds["overall_pass_rate"]
        ),
        "english_pass_rate": (
            metrics["english_pass_rate"]
            >= thresholds["english_pass_rate"]
        ),
        "arabic_pass_rate": (
            metrics["arabic_pass_rate"]
            >= thresholds["arabic_pass_rate"]
        ),
        "feature_accuracy": (
            metrics["feature_accuracy"]
            >= thresholds["feature_accuracy"]
        ),
        "tool_call_success_rate": (
            metrics["tool_call_success_rate"]
            >= thresholds["tool_call_success_rate"]
        )
    }

    report = {
        "metrics": metrics,
        "acceptance_checks": checks,
        "accepted": all(checks.values()),
        "results": results
    }

    RESULTS_FILE.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    RESULTS_FILE.write_text(
        json.dumps(
            report,
            ensure_ascii=False,
            indent=2
        ),
        encoding="utf-8"
    )

    print("\n========== EVALUATION SUMMARY ==========")
    print(json.dumps(report, ensure_ascii=False, indent=2))

    print("\nRESULT:", "ACCEPTED" if report["accepted"] else "REJECTED")

    if not report["accepted"]:
        sys.exit(1)


if __name__ == "__main__":
    main()
