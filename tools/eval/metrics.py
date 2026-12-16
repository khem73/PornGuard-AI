"""Evaluation maths: counts, rates, Wilson intervals, margins and stability.

Pure functions only, so tools/eval/metrics_test.py can check them on known
numbers. Track A has harmless safe fixtures only. In Track A the positive class
(TP, FN, precision, recall, false-negative rate) is NOT MEASURED: the functions
here still support it for a future governed dataset, but the Track A report
never fills those fields with a number.
"""

from __future__ import annotations

import math
import statistics

SENSITIVITIES = ("low", "medium", "high")

# Must equal SENSITIVITY in extension/policy.js. selfcheck.py checks this.
THRESHOLDS = {
    "low": (0.45, 0.75),
    "medium": (0.3, 0.6),
    "high": (0.18, 0.45),
}

NEAR_BAND = 0.02
Z95 = 1.959963984540054


def wilson_interval(successes: int, total: int, z: float = Z95) -> dict | None:
    """95% Wilson score interval. Returns None when there is no sample."""
    if total <= 0:
        return None
    if successes < 0 or successes > total:
        raise ValueError("successes must be between 0 and total")
    p = successes / total
    denom = 1.0 + z * z / total
    centre = (p + z * z / (2.0 * total)) / denom
    half = (z / denom) * math.sqrt(p * (1.0 - p) / total + z * z / (4.0 * total * total))
    return {
        "low": round(max(0.0, centre - half), 4),
        "high": round(min(1.0, centre + half), 4),
    }


def confusion(pairs: list[tuple[bool, bool]]) -> dict:
    """Counts from (truth_is_blur, predicted_is_blur) pairs."""
    tp = fp = tn = fn = 0
    for truth, pred in pairs:
        if truth and pred:
            tp += 1
        elif (not truth) and pred:
            fp += 1
        elif (not truth) and (not pred):
            tn += 1
        else:
            fn += 1
    return {"tp": tp, "fp": fp, "tn": tn, "fn": fn}


def rates(counts: dict) -> dict:
    """Rates plus Wilson intervals. None means the denominator is zero."""
    tp, fp, tn, fn = counts["tp"], counts["fp"], counts["tn"], counts["fn"]
    out = {"tp": tp, "fp": fp, "tn": tn, "fn": fn}
    out["precision"] = round(tp / (tp + fp), 4) if tp + fp else None
    out["recall"] = round(tp / (tp + fn), 4) if tp + fn else None
    out["fpr"] = round(fp / (fp + tn), 4) if fp + tn else None
    out["fnr"] = round(fn / (tp + fn), 4) if tp + fn else None
    out["precision_ci95"] = wilson_interval(tp, tp + fp)
    out["recall_ci95"] = wilson_interval(tp, tp + fn)
    out["fpr_ci95"] = wilson_interval(fp, fp + tn)
    out["fnr_ci95"] = wilson_interval(fn, tp + fn)
    return out


def metrics_from_pairs(pairs: list[tuple[bool, bool]]) -> dict:
    return rates(confusion(pairs))


def fpr_target_check(fpr: float | None, ci_high: float | None, target: float) -> dict:
    """Check the observed FPR point estimate against an approved target.

    The confidence-bound result is reported for information only. It is not an
    acceptance rule unless a separate approval says so.
    """
    point_ok = None if fpr is None else fpr <= target
    upper_ok = None if ci_high is None else ci_high <= target
    return {
        "target": target,
        "point_estimate": fpr,
        "point_estimate_meets_target": point_ok,
        "upper_95_bound": ci_high,
        "upper_95_bound_meets_target": upper_ok,
        "confidence_bound_is_acceptance_rule": False,
        "acceptance_basis": "point estimate <= approved provisional FPR target",
    }


def safe_margin(explicit_score: float, suggestive_score: float, sensitivity: str) -> float:
    """Distance from the blur gates for a safe item.

    Positive means clear of both gates. Negative means past a gate (blurred).
    The smaller gap decides, because either score can cause a blur.
    """
    explicit_gate, suggestive_gate = THRESHOLDS[sensitivity]
    gap_explicit = explicit_gate - explicit_score
    gap_suggestive = suggestive_gate - suggestive_score
    return round(min(gap_explicit, gap_suggestive), 4)


def is_near_gate(
    explicit_score: float, suggestive_score: float, sensitivity: str, band: float = NEAR_BAND
) -> bool:
    """True when either score sits within `band` of its gate."""
    explicit_gate, suggestive_gate = THRESHOLDS[sensitivity]
    # A small epsilon keeps an exact band edge (0.45 - 0.43) inside the band
    # despite binary floating-point rounding.
    epsilon = 1e-9
    return (
        abs(explicit_score - explicit_gate) <= band + epsilon
        or abs(suggestive_score - suggestive_gate) <= band + epsilon
    )


def size_class(width: int, height: int) -> str:
    side = max(width, height)
    if side < 200:
        return "small"
    if side <= 800:
        return "medium"
    return "large"


def shape_class(width: int, height: int) -> str:
    if width == height:
        return "square"
    return "wide" if width > height else "tall"


def sample_status(items: int, positives: int | None = None, negatives: int | None = None) -> str:
    """Label the sample. Future claim minimum: 200 positives and 400 negatives."""
    if positives is None or negatives is None:
        return "small-slice" if items < 20 else "ok"
    if positives < 200 or negatives < 400:
        return "small-sample"
    return "ok"


def aggregate_negative(records: list[dict], sensitivity: str, runs: int = 3) -> dict:
    """Aggregate result for Track A: every item is safe, no positive class.

    Each record has:
      verdicts: list of verdict strings for the runs (same length as runs)
      explicit_score, suggestive_score: numbers from the production policy
      group, size, shape: slice keys
    """
    total = len(records)
    pairs_run = [[] for _ in range(runs)]
    for record in records:
        for index in range(runs):
            verdict = record["verdicts"][index]
            pairs_run[index].append((False, verdict != "safe"))

    primary = rates(confusion(pairs_run[0])) if total else rates(
        {"tp": 0, "fp": 0, "tn": 0, "fn": 0}
    )

    unstable = 0
    for record in records:
        if len(set(record["verdicts"][:runs])) > 1:
            unstable += 1

    near = sum(
        1
        for record in records
        if is_near_gate(record["explicit_score"], record["suggestive_score"], sensitivity)
    )
    margins = sorted(
        safe_margin(record["explicit_score"], record["suggestive_score"], sensitivity)
        for record in records
    )

    slices = {}
    for key in ("group", "size", "shape"):
        groups: dict[str, list[dict]] = {}
        for record in records:
            groups.setdefault(str(record[key]), []).append(record)
        slices[key] = {}
        for name in sorted(groups):
            subset = groups[name]
            subset_pairs = [(False, r["verdicts"][0] != "safe") for r in subset]
            subset_rates = rates(confusion(subset_pairs))
            slices[key][name] = {
                "items": len(subset),
                "fp": subset_rates["fp"],
                "tn": subset_rates["tn"],
                "fpr": subset_rates["fpr"],
                "fpr_ci95": subset_rates["fpr_ci95"],
                "small_slice": len(subset) < 20,
            }

    result = {
        "items": total,
        "runs": runs,
        "positive_class": "NOT MEASURED",
        "tp": None,
        "fn": None,
        "precision": None,
        "recall": None,
        "fnr": None,
        "precision_status": "NOT MEASURED",
        "recall_status": "NOT MEASURED",
        "fnr_status": "NOT MEASURED",
        "fp": primary["fp"],
        "tn": primary["tn"],
        "fpr": primary["fpr"],
        "fpr_ci95": primary["fpr_ci95"],
        "fpr_by_run": [
            rates(confusion(pairs))["fpr"] for pairs in pairs_run
        ] if total else [None] * runs,
        "fp_by_run": [
            rates(confusion(pairs))["fp"] for pairs in pairs_run
        ] if total else [0] * runs,
        "near_gate_items": near,
        "near_gate_band": NEAR_BAND,
        "margin_from_gates": {
            "min": margins[0] if margins else None,
            "median": round(statistics.median(margins), 4) if margins else None,
            "max": margins[-1] if margins else None,
            "positive_means_clear": True,
        },
        "stability": {
            "runs": runs,
            "stable_items": total - unstable,
            "unstable_items": unstable,
            "stable_fraction": round((total - unstable) / total, 4) if total else None,
        },
        "slices": slices,
    }
    return result


def aggregate_positive_available(records: list[dict], sensitivity: str) -> dict:
    """Full confusion metrics when both classes are labelled.

    Not used by Track A. Kept for metrics tests and a future governed set.
    """
    pairs = [
        (record["truth"] == "blur", record["verdict"] != "safe") for record in records
    ]
    return rates(confusion(pairs))
