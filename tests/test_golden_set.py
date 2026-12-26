
import json
from pathlib import Path

import pytest

GOLDEN_SET_PATH = Path(__file__).parent / "golden_set.json"


@pytest.fixture
def golden_set():
    with GOLDEN_SET_PATH.open(encoding="utf-8") as file:
        return json.load(file)


def test_golden_set_has_valid_structure(golden_set):
    assert golden_set["version"] == "1.0"
    assert isinstance(golden_set["tests"], list)
    assert isinstance(golden_set["acceptance_thresholds"], dict)


def test_golden_set_contains_four_cases(golden_set):
    assert len(golden_set["tests"]) == 4


def test_golden_set_has_unique_test_ids(golden_set):
    ids = [case["id"] for case in golden_set["tests"]]
    assert len(ids) == len(set(ids))


def test_golden_set_covers_both_languages(golden_set):
    languages = {case["language"] for case in golden_set["tests"]}
    assert languages == {"English", "Arabic"}


def test_acceptance_thresholds_are_valid(golden_set):
    thresholds = golden_set["acceptance_thresholds"]
    assert len(thresholds) == 5

    for value in thresholds.values():
        assert isinstance(value, (int, float))
        assert 0 <= value <= 100


def test_each_case_has_required_features(golden_set):
    expected_keys = {
        "buying", "maint", "doors",
        "persons", "lug_boot", "safety",
    }

    for case in golden_set["tests"]:
        assert case["message"].strip()
        assert set(case["expected_features"]) == expected_keys
        assert case["expected_status"] in {"ok", "needs_input"}


def test_complete_cases_have_expected_prediction(golden_set):
    complete_cases = [
        case for case in golden_set["tests"]
        if case["expected_status"] == "ok"
    ]

    assert len(complete_cases) == 2

    for case in complete_cases:
        assert case["expected_prediction"] == "vgood"


def test_incomplete_cases_have_missing_features(golden_set):
    incomplete_cases = [
        case for case in golden_set["tests"]
        if case["expected_status"] == "needs_input"
    ]

    assert len(incomplete_cases) == 2

    for case in incomplete_cases:
        assert None in case["expected_features"].values()
        assert "expected_prediction" not in case
