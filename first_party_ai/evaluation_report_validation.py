"""Validate first-party evaluation reports structurally and against their count data.

This tool checks arithmetic consistency; it does not verify dataset rights, labels,
model quality, reviewer independence, or release authorization.
"""
from __future__ import annotations

import argparse
import json
import math
from pathlib import Path
from typing import Any

from jsonschema import Draft202012Validator


def _close(actual: float, expected: float, name: str, tolerance: float) -> None:
    if not math.isfinite(actual) or abs(actual - expected) > tolerance:
        raise ValueError(
            f"{name} is inconsistent with the confusion matrix: "
            f"reported={actual:.8f}, expected={expected:.8f}"
        )


def validate_report(report: dict[str, Any], schema_path: Path, tolerance: float = 1e-6) -> None:
    schema = json.loads(schema_path.read_text(encoding="utf-8"))
    Draft202012Validator.check_schema(schema)
    errors = sorted(
        Draft202012Validator(schema).iter_errors(report),
        key=lambda error: list(error.path),
    )
    if errors:
        first = errors[0]
        location = ".".join(str(part) for part in first.path) or "<root>"
        raise ValueError(f"Schema validation failed at {location}: {first.message}")

    evaluation = report["evaluation"]
    support = evaluation["class_support"]
    matrix = evaluation["confusion_matrix"]
    tn = matrix["true_allowed_pred_allowed"]
    fp = matrix["true_allowed_pred_blocked"]
    fn = matrix["true_blocked_pred_allowed"]
    tp = matrix["true_blocked_pred_blocked"]

    if support["allowed"] != tn + fp:
        raise ValueError("allowed class_support must equal the true-allowed confusion-matrix row")
    if support["blocked"] != fn + tp:
        raise ValueError("blocked class_support must equal the true-blocked confusion-matrix row")

    total = tn + fp + fn + tp
    if evaluation["sample_count"] != total:
        raise ValueError("sample_count must equal the sum of the confusion matrix")

    blocked_recall = tp / (tp + fn)
    allowed_recall = tn / (tn + fp)
    blocked_precision = tp / (tp + fp) if tp + fp else 0.0
    blocked_f1 = (
        2 * blocked_precision * blocked_recall / (blocked_precision + blocked_recall)
        if blocked_precision + blocked_recall else 0.0
    )
    expected = {
        "accuracy": (tn + tp) / total,
        "balanced_accuracy": (blocked_recall + allowed_recall) / 2,
        "blocked_precision": blocked_precision,
        "blocked_recall": blocked_recall,
        "blocked_f1": blocked_f1,
        "allowed_recall": allowed_recall,
        "false_positive_rate_on_allowed": fp / (tn + fp),
    }
    for name, value in expected.items():
        _close(float(evaluation["metrics"][name]), value, f"metrics.{name}", tolerance)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("report", type=Path, help="JSON evaluation report to validate")
    parser.add_argument(
        "--schema",
        type=Path,
        default=Path(__file__).with_name("evaluation_report.schema.json"),
        help="JSON Schema path (defaults to the adjacent project schema)",
    )
    args = parser.parse_args()
    report = json.loads(args.report.read_text(encoding="utf-8"))
    validate_report(report, args.schema)
    print("PASS: schema and confusion-matrix arithmetic are internally consistent.")
    print("NOTE: this does not establish data rights, model accuracy, independent review, or release approval.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
