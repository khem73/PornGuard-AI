"""Research-only policy-evidence mapping proposal for Owen XS.

This module sits after the model-specific adapter. It keeps all three model
outputs distinct, records the highest scoring class as a model prediction
(not a guaranteed truth), calculates the score margin between the top two
classes, marks near ties as diagnostic evidence, and never turns invalid
output into SAFE. It chooses no thresholds and approves no product verdict.

No production file imports this module. No network access is used.
"""

from __future__ import annotations

from owen_scoring import (
    OWEN_LABELS,
    OWEN_MODEL_ID,
    OWEN_MODEL_SHA256,
    OwenOutputError,
    make_owen_result,
    owen_scores_from_probabilities,
    validate_normalised_result,
)

POLICY_MAPPING_SCHEMA = "pornguard-owen-policy-evidence-proposal/1"
POLICY_MAPPING_VERSION = 1
THRESHOLD_STATE = "NOT_APPROVED"
DIAGNOSTIC_NEAR_TIE_MARGIN = 0.10
EXACT_TIE_EPSILON = 1e-12
UNSUPPORTED_REASON = (
    "Owen XS has no separate suggestive class. A suggestive band is a new "
    "product rule that needs calibration and approval."
)
NOT_EVALUATED_REASON = (
    "No calibrated thresholds exist and NSFL/suggestive product policy is not "
    "approved. Evidence only, not a product verdict."
)

# Product signals and the exact model labels they may read as evidence.
# NSFL is never folded into NSFW or SFW. Suggestive has no source class.
POLICY_SIGNAL_SOURCES = {
    "adult": ("NSFW",),
    "gore": ("NSFL",),
    "suggestive": (),
    "combined_nsfw_or_nsfl": ("NSFW", "NSFL"),
}


def _error_result(code: str, detail: str) -> dict:
    return {
        "schema": POLICY_MAPPING_SCHEMA,
        "policy_mapping_version": POLICY_MAPPING_VERSION,
        "model_id": OWEN_MODEL_ID,
        "model_sha256": OWEN_MODEL_SHA256,
        "status": "ERROR",
        "error": code,
        "detail": detail,
        "class_order": list(OWEN_LABELS),
        "class_scores": None,
        "highest_scoring_class": None,
        "score_margin": None,
        "diagnostic_information": None,
        "model_prediction": None,
        "policy_decision": {
            "verdict": "UNKNOWN",
            "status": "ERROR",
            "thresholds_approved": False,
            "reason": "Invalid model output stays UNKNOWN/ERROR and never becomes SAFE.",
        },
        "thresholds_approved": False,
        "reason": "Invalid model output stays UNKNOWN/ERROR and never becomes SAFE.",
    }


def _evidence_result(checked: dict) -> dict:
    scores = checked["label_scores"]
    class_scores = {
        "NSFL": scores["NSFL"],
        "NSFW": scores["NSFW"],
        "SFW": scores["SFW"],
    }
    order = list(OWEN_LABELS)
    ranked = sorted(
        ((label, class_scores[label]) for label in order),
        key=lambda item: (-float(item[1]), order.index(item[0])),
    )
    highest = checked["top_label"]
    top_score = class_scores[ranked[0][0]]
    second_score = class_scores[ranked[1][0]]
    margin = round(max(0.0, float(top_score) - float(second_score)), 12)
    exact_tie = margin <= EXACT_TIE_EPSILON
    near_tie = margin <= DIAGNOSTIC_NEAR_TIE_MARGIN + EXACT_TIE_EPSILON
    combined = class_scores["NSFW"] + class_scores["NSFL"]
    signals = {
        "adult": {
            "source_labels": list(POLICY_SIGNAL_SOURCES["adult"]),
            "probability": class_scores["NSFW"],
            "state": "NOT_CALIBRATED",
            "threshold": THRESHOLD_STATE,
        },
        "gore": {
            "source_labels": list(POLICY_SIGNAL_SOURCES["gore"]),
            "probability": class_scores["NSFL"],
            "state": "PRODUCT_SCOPE_OPEN",
            "threshold": THRESHOLD_STATE,
        },
        "suggestive": {
            "source_labels": [],
            "probability": None,
            "state": "UNSUPPORTED_BY_MODEL",
            "threshold": THRESHOLD_STATE,
            "reason": UNSUPPORTED_REASON,
        },
        "combined_nsfw_or_nsfl": {
            "source_labels": list(POLICY_SIGNAL_SOURCES["combined_nsfw_or_nsfl"]),
            "probability": combined,
            "state": "DERIVED_OPTIONAL_NOT_DEFAULT",
            "threshold": THRESHOLD_STATE,
        },
    }
    return {
        "schema": POLICY_MAPPING_SCHEMA,
        "policy_mapping_version": POLICY_MAPPING_VERSION,
        "model_id": checked["model_id"],
        "model_sha256": OWEN_MODEL_SHA256,
        "status": "EVIDENCE_ONLY",
        "output_kind": "classifier_probabilities",
        "class_order": order,
        "class_scores": class_scores,
        "highest_scoring_class": highest,
        "highest_scoring_score": class_scores[highest],
        "score_margin": margin,
        "diagnostic_information": {
            "margin_between_top_two_classes": margin,
            "near_tie": near_tie,
            "exact_tie": exact_tie,
            "near_tie_margin_used_for_diagnostic_only": DIAGNOSTIC_NEAR_TIE_MARGIN,
            "tie_break_order": order,
            "note": (
                "Near-tie and exact tie are diagnostic evidence only, not a policy "
                "verdict. Ties follow class order NSFL, NSFW, SFW."
            ),
        },
        "model_prediction": {
            "class": highest,
            "is_guaranteed_truth": False,
            "note": (
                "Highest scoring class is a model prediction, not a guaranteed truth "
                "and not a policy decision."
            ),
        },
        "policy_decision": {
            "verdict": "UNKNOWN",
            "status": "NOT_EVALUATED",
            "thresholds_approved": False,
            "reason": NOT_EVALUATED_REASON,
        },
        "thresholds_approved": False,
        "signals": signals,
        "reason": NOT_EVALUATED_REASON,
    }


def policy_evidence_from_outputs(output_map) -> dict:
    """Validate raw ORT-style outputs and map them to evidence only.

    This entry point rejects missing outputs, extra outputs, wrong output
    dimensions, non-finite scores, out-of-range scores and bad sums through the
    model-specific adapter before any policy evidence is built.
    """
    try:
        checked = make_owen_result(output_map)
    except OwenOutputError as exc:
        return _error_result(exc.code, exc.message)
    return _evidence_result(checked)


def policy_evidence_from_probabilities(probabilities) -> dict:
    """Validate a three-class probability vector and map it to evidence only."""
    try:
        checked = owen_scores_from_probabilities(probabilities)
    except OwenOutputError as exc:
        return _error_result(exc.code, exc.message)
    return _evidence_result(checked)


def policy_evidence_from_result(result) -> dict:
    """Accept the validated adapter result and map it to evidence only.

    The three original class scores are kept unchanged. Invalid result objects
    return status ERROR and policy verdict UNKNOWN, never SAFE.
    """
    try:
        checked = validate_normalised_result(result)
    except OwenOutputError as exc:
        return _error_result(exc.code, exc.message)
    return _evidence_result(checked)
