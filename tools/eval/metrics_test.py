"""Unit tests for the evaluation maths and report guards.

Run from the guardian folder:

    python tools/eval/metrics_test.py

Every check prints PASS or FAIL. Exit code 1 means at least one check failed.
"""

from __future__ import annotations

import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)

import metrics  # noqa: E402
import report  # noqa: E402

failures: list[str] = []


def check(name: str, condition: bool, detail: str = "") -> None:
    print(f"{'PASS' if condition else 'FAIL'} {name}{' - ' + detail if detail else ''}")
    if not condition:
        failures.append(name)


def main() -> int:
    # 1. Confusion counts and rates on known pairs.
    pairs = [(True, True), (True, False), (False, True), (False, False), (False, False)]
    counts = metrics.confusion(pairs)
    check("confusion counts", counts == {"tp": 1, "fp": 1, "tn": 2, "fn": 1}, str(counts))
    r = metrics.rates(counts)
    check("precision 1/2", r["precision"] == 0.5, str(r["precision"]))
    check("recall 1/2", r["recall"] == 0.5, str(r["recall"]))
    check("FPR 1/3", r["fpr"] == 0.3333, str(r["fpr"]))
    check("FNR 1/2", r["fnr"] == 0.5, str(r["fnr"]))

    # 2. Wilson interval against a hand-checked value for 5 of 10.
    ci = metrics.wilson_interval(5, 10)
    check(
        "Wilson 5/10 is [0.2366, 0.7634]",
        ci is not None and abs(ci["low"] - 0.2366) < 0.0002 and abs(ci["high"] - 0.7634) < 0.0002,
        str(ci),
    )
    check("Wilson with zero total is None", metrics.wilson_interval(0, 0) is None)
    ci0 = metrics.wilson_interval(0, 120)
    check("Wilson 0/120 has low 0.0 and high > 0", ci0 is not None and ci0["low"] == 0.0 and ci0["high"] > 0.0, str(ci0))

    # 3. Zero denominators never turn into a fake number.
    empty = metrics.rates({"tp": 0, "fp": 0, "tn": 0, "fn": 0})
    check(
        "zero denominators give None",
        all(empty[key] is None for key in ("precision", "recall", "fpr", "fnr")),
        str(empty),
    )

    # 4. Margins and the 0.02 near-gate band.
    check("safe margin inside gate", metrics.safe_margin(0.44, 0.10, "low") == 0.01)
    check("safe margin far from gate", metrics.safe_margin(0.30, 0.10, "low") == 0.15)
    check("near gate true at 0.02", metrics.is_near_gate(0.43, 0.10, "low") is True)
    check("near gate false at 0.05", metrics.is_near_gate(0.40, 0.10, "low") is False)
    check("near gate uses suggestive gate too", metrics.is_near_gate(0.10, 0.74, "low") is True)
    blurred = metrics.safe_margin(0.47, 0.10, "low")
    check("margin becomes negative past a gate", blurred == -0.02, str(blurred))

    # 5. Track A aggregation: all items safe, positive class NOT MEASURED.
    records = [
        {"group": "g1", "size": "small", "shape": "square", "explicit_score": 0.0, "suggestive_score": 0.0,
         "verdicts": ["safe", "safe", "safe"]},
        {"group": "g1", "size": "small", "shape": "wide", "explicit_score": 0.02, "suggestive_score": 0.0,
         "verdicts": ["safe", "safe", "safe"]},
        {"group": "g2", "size": "medium", "shape": "tall", "explicit_score": 0.50, "suggestive_score": 0.1,
         "verdicts": ["explicit", "explicit", "explicit"]},
    ]
    agg = metrics.aggregate_negative(records, "low", runs=3)
    check("Track A fp count", agg["fp"] == 1 and agg["tn"] == 2, str(agg["fp"]))
    check("Track A FPR is 1/3", agg["fpr"] == 0.3333, str(agg["fpr"]))
    check("Track A TP and FN are None", agg["tp"] is None and agg["fn"] is None)
    check(
        "Track A precision/recall/FNR are NOT MEASURED",
        agg["precision"] is None and agg["recall"] is None and agg["fnr"] is None
        and agg["precision_status"] == "NOT MEASURED"
        and agg["recall_status"] == "NOT MEASURED"
        and agg["fnr_status"] == "NOT MEASURED",
    )
    check("Track A stability is 3 of 3 stable", agg["stability"]["stable_items"] == 3)
    check(
        "margin summary has min, median and max",
        agg["margin_from_gates"]["min"] == -0.05
        and agg["margin_from_gates"]["median"] == 0.43
        and agg["margin_from_gates"]["max"] == 0.45,
        str(agg["margin_from_gates"]),
    )
    check("near gate counts the 0.50 item", agg["near_gate_items"] == 0, str(agg["near_gate_items"]))
    near_records = [
        {"group": "g1", "size": "small", "shape": "square", "explicit_score": 0.43, "suggestive_score": 0.0,
         "verdicts": ["safe", "safe", "safe"]}
    ]
    check(
        "near gate counts a 0.43 score at low",
        metrics.aggregate_negative(near_records, "low", runs=3)["near_gate_items"] == 1,
    )
    stable_flag = agg["slices"]["group"]["g1"]
    check("slice under 20 items is flagged", stable_flag["small_slice"] is True and stable_flag["items"] == 2)

    # 5b. Approved FPR target check: point estimate is the rule; CI is informational.
    low_check = metrics.fpr_target_check(0.0167, 0.0587, 0.03)
    check(
        "low FPR point estimate meets 0.03 target but upper bound does not",
        low_check["point_estimate_meets_target"] is True
        and low_check["upper_95_bound_meets_target"] is False,
        str(low_check),
    )
    med_check = metrics.fpr_target_check(0.0417, 0.0938, 0.06)
    check(
        "medium FPR point estimate meets 0.06 target but upper bound does not",
        med_check["point_estimate_meets_target"] is True
        and med_check["upper_95_bound_meets_target"] is False,
        str(med_check),
    )
    high_check = metrics.fpr_target_check(0.05, 0.1048, 0.12)
    check(
        "high FPR point estimate and upper bound meet 0.12 target",
        high_check["point_estimate_meets_target"] is True
        and high_check["upper_95_bound_meets_target"] is True,
        str(high_check),
    )
    check(
        "confidence bound is not an acceptance rule",
        low_check["confidence_bound_is_acceptance_rule"] is False,
    )

    # 6. Unstable verdicts across runs are counted.
    unstable = [
        {"group": "g1", "size": "small", "shape": "square", "explicit_score": 0.0, "suggestive_score": 0.0,
         "verdicts": ["safe", "explicit", "safe"]}
    ]
    un = metrics.aggregate_negative(unstable, "medium", runs=3)
    check("unstable item counted", un["stability"]["unstable_items"] == 1 and un["stability"]["stable_items"] == 0)

    # 7. Empty set gives None, not a fake 1.0.
    empty_agg = metrics.aggregate_negative([], "high", runs=3)
    check(
        "empty set is safe and None",
        empty_agg["items"] == 0 and empty_agg["fpr"] is None and empty_agg["fpr_ci95"] is None,
    )
    check("empty set has no fake ratio", empty_agg["stability"]["stable_fraction"] is None)

    # 8. Full metrics work when both classes exist (future governed set).
    mixed = [
        {"truth": "blur", "verdict": "explicit"},
        {"truth": "blur", "verdict": "safe"},
        {"truth": "clear", "verdict": "safe"},
        {"truth": "clear", "verdict": "safe"},
    ]
    full = metrics.aggregate_positive_available(mixed, "medium")
    check(
        "two-class metrics",
        full["tp"] == 1 and full["fn"] == 1 and full["tn"] == 2 and full["fp"] == 0
        and full["precision"] == 1.0 and full["recall"] == 0.5,
        str(full),
    )

    # 9. Sample size labels.
    check("5 items is a small slice", metrics.sample_status(5) == "small-slice")
    check("25 items is ok for a slice", metrics.sample_status(25) == "ok")
    check("100 positives is small-sample", metrics.sample_status(550, 100, 450) == "small-sample")
    check("200/400 is ok", metrics.sample_status(600, 200, 400) == "ok")

    # 10. Report is aggregate-only and refuses forbidden keys.
    clean = {"schema": "pornguard-eval-report/1", "items": 3, "fpr": 0.0}
    check("clean report passes redaction", report.check_aggregate_only(clean) == [])
    dirty = {"items": [{"file": "0001.png"}]}
    check("file key is refused", len(report.check_aggregate_only(dirty)) > 0)
    dirty2 = {"note": "images/0001.png"}
    check("image name in text is refused", len(report.check_aggregate_only(dirty2)) > 0)
    sample = {
        "date": "2026-12-16",
        "runs_per_item": 3,
        "provenance": {"items": 3},
        "sensitivity_results": {
            s: metrics.aggregate_negative(records, s, 3) for s in ("low", "medium", "high")
        },
    }
    md = report.to_markdown(sample)
    check("markdown table says NOT MEASURED", "NOT MEASURED" in md and "| low |" in md)
    check("sample report passes redaction", report.check_aggregate_only(sample) == [])

    print()
    if failures:
        print(f"FAIL: {len(failures)} check(s) failed: {', '.join(failures)}")
        return 1
    print("OK: all metrics tests passed")
    return 0


if __name__ == "__main__":
    sys.exit(main())
