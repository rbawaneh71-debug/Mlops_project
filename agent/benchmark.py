

import json
import time
from pathlib import Path

import httpx

URL = "http://127.0.0.1:8003/agent/chat"

EXPECTED_INCOMPLETE = {
    "buying": "low",
    "maint": None,
    "doors": None,
    "persons": None,
    "lug_boot": None,
    "safety": "high"
}

EXPECTED_COMPLETE = {
    "buying": "low",
    "maint": "low",
    "doors": "4",
    "persons": "4",
    "lug_boot": "big",
    "safety": "high"
}

TESTS = [
    {
        "name": "English Incomplete",
        "language": "English",
        "message": "The car has a low buying price and high safety.",
        "expected_status": "needs_input",
        "expected_features": EXPECTED_INCOMPLETE
    },
    {
        "name": "Arabic Incomplete",
        "language": "Arabic",
        "message": "عندي سيارة سعرها منخفض ومستوى الأمان فيها مرتفع",
        "expected_status": "needs_input",
        "expected_features": EXPECTED_INCOMPLETE
    },
    {
        "name": "English Complete",
        "language": "English",
        "message": (
            "The car has a low buying price, low maintenance cost, "
            "4 doors, capacity for 4 persons, big luggage boot "
            "and high safety."
        ),
        "expected_status": "ok",
        "expected_features": EXPECTED_COMPLETE
    },
    {
        "name": "Arabic Complete",
        "language": "Arabic",
        "message": (
            "سيارة سعر شرائها منخفض وتكلفة صيانتها منخفضة "
            "ولها 4 أبواب وتتسع لأربعة أشخاص "
            "وصندوق أمتعة كبير ومستوى أمان مرتفع"
        ),
        "expected_status": "ok",
        "expected_features": EXPECTED_COMPLETE
    }
]

results = []

with httpx.Client(timeout=180) as client:

    for test in TESTS:

        print("\n" + "=" * 60)
        print("TEST:", test["name"])
        print("MESSAGE:", test["message"])

        # Explicit UTF-8 encoding
        payload = json.dumps(
            {"message": test["message"]},
            ensure_ascii=False
        ).encode("utf-8")

        start = time.perf_counter()

        try:
            response = client.post(
                URL,
                content=payload,
                headers={
                    "Content-Type": "application/json; charset=utf-8"
                }
            )

            latency = time.perf_counter() - start

            response.raise_for_status()
            data = response.json()

            expected_missing = [
                key
                for key, value in test["expected_features"].items()
                if value is None
            ]

            passed = (
                data.get("status") == test["expected_status"]
                and data.get("features") == test["expected_features"]
            )

            if test["expected_status"] == "needs_input":
                passed = (
                    passed
                    and sorted(data.get("missing", []))
                    == sorted(expected_missing)
                    and "prediction" not in data
                )
            else:
                passed = (
                    passed
                    and data.get("prediction") == "vgood"
                    and abs(data.get("confidence", -1) - 0.765) < 0.000001
                )

            usage = data.get("usage", {})

            result = {
                "test": test["name"],
                "language": test["language"],
                "model": data.get("model", "unknown"),
                "passed": passed,
                "latency_seconds": round(latency, 3),
                "input_tokens": usage.get("input_tokens"),
                "output_tokens": usage.get("output_tokens"),
                "expected_features": test["expected_features"],
                "response": data
            }

            results.append(result)

            print("HTTP Status:", response.status_code)

            print(json.dumps(
                data,
                ensure_ascii=False,
                indent=2
            ))

            print(f"Latency: {latency:.2f} seconds")
            print("RESULT:", "PASS" if passed else "FAIL")

        except (httpx.HTTPError, ValueError, TypeError) as error:

            results.append({
                "test": test["name"],
                "language": test["language"],
                "passed": False,
                "error": str(error)
            })

            print("ERROR:", error)


# Benchmark summary

total = len(TESTS)
passed_count = sum(r["passed"] for r in results)

english_passed = sum(
    r["passed"]
    for r in results
    if r["language"] == "English"
)

arabic_passed = sum(
    r["passed"]
    for r in results
    if r["language"] == "Arabic"
)

successful = [
    r for r in results
    if "latency_seconds" in r
]

avg_latency = (
    sum(r["latency_seconds"] for r in successful)
    / len(successful)
    if successful else None
)

model = next(
    (r["model"] for r in successful),
    "unknown"
)

summary = {
    "model": model,
    "total_tests": total,
    "passed_tests": passed_count,
    "failed_tests": total - passed_count,
    "pass_rate_percent": passed_count / total * 100,
    "english_pass_rate_percent": english_passed / 2 * 100,
    "arabic_pass_rate_percent": arabic_passed / 2 * 100,
    "average_latency_seconds": (
        round(avg_latency, 3)
        if avg_latency is not None else None
    )
}

print("\n" + "=" * 60)
print("BENCHMARK SUMMARY")
print("=" * 60)

print(json.dumps(
    summary,
    ensure_ascii=False,
    indent=2
))

# Save benchmark results

output_dir = Path(__file__).resolve().parent.parent / "docs"
output_dir.mkdir(exist_ok=True)

filename = f"benchmark_{model.replace(':', '_')}.json"
output_file = output_dir / filename

output_file.write_text(
    json.dumps(
        {
            "summary": summary,
            "results": results
        },
        ensure_ascii=False,
        indent=2
    ),
    encoding="utf-8"
)

print("\nResults saved to:", output_file)
