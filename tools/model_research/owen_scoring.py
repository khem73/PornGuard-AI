"""Model-specific scoring adapter for OwenElliott/image-safety-classifier-xs.

Research only. This module is not imported by the extension and is not copied
into a release ZIP. It validates the raw Owen XS output and turns it into a
named, normalised result. It does NOT choose policy thresholds and does NOT
force the result into the NudeNet detector schema.

The browser copy with the same logic is in qual_harness/owen_scoring.js.
No network access is used or needed by this module.
"""

from __future__ import annotations

import math
import numbers
from collections.abc import Mapping

OWEN_MODEL_ID = "owen-xs"
OWEN_MODEL_SHA256 = "8c28c49d9075f3ad15ebdc2961f02d5b3f99be944815b848b49c9f0e6f3fb689"
OWEN_OUTPUT_NAME = "probabilities"
OWEN_LABELS = ("NSFL", "NSFW", "SFW")
OWEN_OUTPUT_SHAPE = (1, 3)
# Float32 softmax output can sit a hair outside 0..1. Anything larger is a fault.
OWEN_PROBABILITY_TOLERANCE = 1e-4
OWEN_SUM_TOLERANCE = 1e-3
REQUIRED_RESULT_FIELDS = (
    "model_id",
    "output_kind",
    "labels",
    "probabilities",
    "label_scores",
    "risk_scores",
    "top_label",
    "top_probability",
    "probability_sum",
)


class OwenOutputError(ValueError):
    """The Owen XS inference result is missing or does not match the contract."""

    def __init__(self, code: str, message: str):
        super().__init__(f"{code}: {message}")
        self.code = code
        self.message = message


def _is_number(value) -> bool:
    return isinstance(value, numbers.Real) and not isinstance(value, bool)


def _validate_probability_vector(probabilities) -> list[float]:
    if isinstance(probabilities, (str, bytes, bytearray)):
        raise OwenOutputError("invalid_probabilities", "probabilities must be a numeric sequence")
    try:
        values = list(probabilities)
    except TypeError as exc:
        raise OwenOutputError("invalid_probabilities", "probabilities must be a numeric sequence") from exc
    if len(values) != len(OWEN_LABELS):
        raise OwenOutputError(
            "invalid_probabilities",
            f"expected {len(OWEN_LABELS)} probabilities, got {len(values)}",
        )
    cleaned: list[float] = []
    for value in values:
        if not _is_number(value):
            raise OwenOutputError("invalid_type", "probability value is not a number")
        number = float(value)
        if not math.isfinite(number):
            raise OwenOutputError("non_finite", "probability contains NaN or Infinity")
        if number < 0.0 or number > 1.0:
            raise OwenOutputError("out_of_range", f"probability outside 0..1: {number!r}")
        cleaned.append(number)
    total = sum(cleaned)
    if abs(total - 1.0) > OWEN_SUM_TOLERANCE:
        raise OwenOutputError("invalid_sum", f"probabilities must sum to 1, got {total!r}")
    return cleaned


def parse_owen_output_tensor(dims, data) -> dict:
    """Validate a raw [1, 3] probability tensor from the Owen XS graph.

    Returns {dims, probabilities}. A tiny float32 overshoot inside
    OWEN_PROBABILITY_TOLERANCE is clipped, then the vector is re-normalised.
    Anything else raises OwenOutputError. Invalid output never becomes zero
    or a 'safe' label.
    """
    if isinstance(dims, (str, bytes, bytearray)):
        raise OwenOutputError("wrong_shape", "output dims are not a shape")
    try:
        dims_list = list(dims)
    except TypeError as exc:
        raise OwenOutputError("wrong_shape", "output dims are not a shape") from exc
    if (
        len(dims_list) != 2
        or isinstance(dims_list[0], bool)
        or isinstance(dims_list[1], bool)
        or not isinstance(dims_list[0], numbers.Integral)
        or not isinstance(dims_list[1], numbers.Integral)
        or int(dims_list[0]) != 1
        or int(dims_list[1]) != 3
    ):
        raise OwenOutputError("wrong_shape", f"output shape must be [1, 3], got {dims_list!r}")
    if data is None:
        raise OwenOutputError("invalid_output", "output data is missing")
    if isinstance(data, (str, bytes, bytearray)):
        raise OwenOutputError("invalid_type", "output data is not numeric")
    try:
        values = list(data)
    except TypeError as exc:
        raise OwenOutputError("invalid_output", "output data is not a sequence") from exc
    if len(values) != len(OWEN_LABELS):
        raise OwenOutputError(
            "wrong_shape",
            f"output must have {len(OWEN_LABELS)} values, got {len(values)}",
        )
    raw: list[float] = []
    for value in values:
        if not _is_number(value):
            raise OwenOutputError("invalid_type", "output value is not a number")
        number = float(value)
        if not math.isfinite(number):
            raise OwenOutputError("non_finite", "output contains NaN or Infinity")
        if number < -OWEN_PROBABILITY_TOLERANCE or number > 1.0 + OWEN_PROBABILITY_TOLERANCE:
            raise OwenOutputError("out_of_range", f"probability output out of range: {number!r}")
        raw.append(number)
    total = sum(raw)
    if abs(total - 1.0) > OWEN_SUM_TOLERANCE:
        raise OwenOutputError("invalid_sum", f"probability output must sum to 1, got {total!r}")
    clipped = [min(1.0, max(0.0, value)) for value in raw]
    clipped_total = sum(clipped)
    if not math.isfinite(clipped_total) or clipped_total <= 0:
        raise OwenOutputError("invalid_sum", "probability output normaliser is invalid")
    return {
        "dims": [int(dims_list[0]), int(dims_list[1])],
        "probabilities": [value / clipped_total for value in clipped],
    }


def _extract_tensor(tensor):
    if tensor is None:
        raise OwenOutputError("missing_output", "output tensor is missing")
    if isinstance(tensor, Mapping):
        if "dims" not in tensor or "data" not in tensor:
            raise OwenOutputError("invalid_output", "output tensor needs dims and data")
        return tensor["dims"], tensor["data"]
    dims = getattr(tensor, "dims", None)
    data = getattr(tensor, "data", None)
    if dims is not None or data is not None:
        return dims, data
    shape = getattr(tensor, "shape", None)
    flatten = getattr(tensor, "flatten", None)
    if shape is not None and callable(flatten):
        return list(shape), flatten().tolist()
    raise OwenOutputError("invalid_output", "output tensor is malformed")


def parse_owen_outputs(output_map) -> dict:
    """Validate ORT-style outputs {probabilities: tensor} and score them."""
    if not isinstance(output_map, Mapping):
        raise OwenOutputError("missing_output", "inference results are missing or not a map")
    keys = list(output_map.keys())
    if OWEN_OUTPUT_NAME not in output_map:
        raise OwenOutputError("missing_output", f"missing output named {OWEN_OUTPUT_NAME}")
    if len(keys) != 1:
        raise OwenOutputError("unexpected_outputs", "model must return exactly one output")
    tensor = output_map[OWEN_OUTPUT_NAME]
    if tensor is None:
        raise OwenOutputError("missing_output", "output tensor is missing")
    dims, data = _extract_tensor(tensor)
    parsed = parse_owen_output_tensor(dims, data)
    return owen_scores_from_probabilities(parsed["probabilities"])


def owen_scores_from_probabilities(probabilities) -> dict:
    """Turn NSFL/NSFW/SFW probabilities into a normalised model result.

    Score conversion is model-specific:
      risk_scores.nsfw = P(NSFW)
      risk_scores.nsfl = P(NSFL)
      risk_scores.nsfw_or_nsfl = P(NSFW) + P(NSFL)
    No threshold is applied here. Ties keep the first label in class order.
    """
    cleaned = _validate_probability_vector(probabilities)
    scores = {label: value for label, value in zip(OWEN_LABELS, cleaned)}
    top_index = 0
    for index in range(1, len(cleaned)):
        if cleaned[index] > cleaned[top_index]:
            top_index = index
    return {
        "model_id": OWEN_MODEL_ID,
        "output_kind": "probabilities",
        "labels": list(OWEN_LABELS),
        "probabilities": list(cleaned),
        "label_scores": scores,
        "risk_scores": {
            "nsfw": cleaned[1],
            "nsfl": cleaned[0],
            "nsfw_or_nsfl": cleaned[1] + cleaned[0],
        },
        "top_label": OWEN_LABELS[top_index],
        "top_probability": cleaned[top_index],
        "probability_sum": sum(cleaned),
    }


def validate_normalised_result(result) -> dict:
    """Check the normalised adapter result before policy code may use it."""
    if not isinstance(result, Mapping):
        raise OwenOutputError("invalid_result", "normalised result must be a map")
    for field in REQUIRED_RESULT_FIELDS:
        if field not in result:
            raise OwenOutputError("missing_field", f"normalised result is missing {field}")
    if result["model_id"] != OWEN_MODEL_ID:
        raise OwenOutputError("invalid_result", "model_id does not match owen-xs")
    if result["output_kind"] != "probabilities":
        raise OwenOutputError("invalid_result", "output_kind must be probabilities")
    labels = result["labels"]
    if not isinstance(labels, (list, tuple)) or list(labels) != list(OWEN_LABELS):
        raise OwenOutputError("label_mismatch", "labels must be NSFL, NSFW, SFW in order")
    probabilities = _validate_probability_vector(result["probabilities"])
    label_scores = result["label_scores"]
    if not isinstance(label_scores, Mapping) or set(label_scores.keys()) != set(OWEN_LABELS):
        raise OwenOutputError("score_mismatch", "label_scores keys do not match the three labels")
    expected_scores = dict(zip(OWEN_LABELS, probabilities))
    for label in OWEN_LABELS:
        value = label_scores[label]
        if not _is_number(value) or not math.isfinite(float(value)):
            raise OwenOutputError("score_mismatch", f"label score is invalid: {label}")
        if abs(float(value) - expected_scores[label]) > 1e-9:
            raise OwenOutputError("score_mismatch", f"label score does not match probability: {label}")
    risk_scores = result["risk_scores"]
    expected_risk = {
        "nsfw": probabilities[1],
        "nsfl": probabilities[0],
        "nsfw_or_nsfl": probabilities[1] + probabilities[0],
    }
    if not isinstance(risk_scores, Mapping) or set(risk_scores.keys()) != set(expected_risk.keys()):
        raise OwenOutputError("score_mismatch", "risk_scores keys do not match the model contract")
    for key, expected in expected_risk.items():
        value = risk_scores[key]
        if not _is_number(value) or not math.isfinite(float(value)):
            raise OwenOutputError("score_mismatch", f"risk score is invalid: {key}")
        if float(value) < -OWEN_PROBABILITY_TOLERANCE or float(value) > 1.0 + OWEN_PROBABILITY_TOLERANCE:
            raise OwenOutputError("out_of_range", f"risk score outside 0..1: {key}")
        if abs(float(value) - expected) > 1e-9:
            raise OwenOutputError("score_mismatch", f"risk score does not match probabilities: {key}")
    top_index = 0
    for index in range(1, len(probabilities)):
        if probabilities[index] > probabilities[top_index]:
            top_index = index
    if result["top_label"] != OWEN_LABELS[top_index]:
        raise OwenOutputError("top_label_mismatch", "top_label does not match probabilities")
    top_probability = result["top_probability"]
    if not _is_number(top_probability) or not math.isfinite(float(top_probability)):
        raise OwenOutputError("top_probability_mismatch", "top_probability is not a finite number")
    if abs(float(top_probability) - probabilities[top_index]) > 1e-9:
        raise OwenOutputError("top_probability_mismatch", "top_probability does not match probabilities")
    probability_sum = result["probability_sum"]
    if not _is_number(probability_sum) or not math.isfinite(float(probability_sum)):
        raise OwenOutputError("invalid_sum", "probability_sum is not a finite number")
    if abs(float(probability_sum) - sum(probabilities)) > 1e-6:
        raise OwenOutputError("invalid_sum", "probability_sum does not match probabilities")
    return result


def make_owen_result(output_map) -> dict:
    """Full adapter entry point: raw ORT outputs -> validated normalised result."""
    return validate_normalised_result(parse_owen_outputs(output_map))
