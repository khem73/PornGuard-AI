"""Model contracts and pure helpers for the isolated model research folder.

Research only: this module is not imported by the extension and is not copied
into any release ZIP. It holds the verified input/output contract of the two
candidate classifiers, plus input validation, deterministic Python copies of
the preprocessing (for unit tests), output normalization and ONNX metadata
inspection.

The browser canvas path in edge_harness/probe.js is the measured path for Edge
results. The Python copies here exist for repeatable unit tests and for report
generation; any difference between Python resize and the browser canvas is a
method limitation that is recorded in the reports.

No network access is used or needed by this module.
"""

from __future__ import annotations

import hashlib
import math
import os
import statistics

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
BASE = os.path.dirname(os.path.dirname(HERE))

CANDIDATE_IDS = ("owen-xs", "marqo-384")

CONTRACTS = {
    "owen-xs": {
        "input_name": "image",
        "input_shape": [1, 3, 224, 224],
        "input_layout": "NCHW",
        "input_dtype": "float32",
        "channel_order": "RGB",
        "input_range": [0.0, 255.0],
        "preprocessing": (
            "Direct resize to 224x224 (bilinear intent), RGB pixel values 0..255, "
            "NCHW. Normalisation and softmax are inside the ONNX graph."
        ),
        "output_name": "probabilities",
        "output_shape": [1, 3],
        "output_kind": "probabilities",
        "softmax_in_graph": True,
        "labels": ["NSFL", "NSFW", "SFW"],
        "risk_label": "NSFW",
        "risk_label_combined": "NSFL_NSFW",
        "opset": 18,
        "model_type": "image classifier",
    },
    "marqo-384": {
        "input_name": "input",
        "input_shape": [1, 3, 384, 384],
        "input_layout": "NCHW",
        "input_dtype": "float32",
        "channel_order": "RGB",
        "input_range": [-1.0, 1.0],
        "preprocessing": (
            "Direct resize to 384x384 (Catmull-Rom/bicubic intent; Edge canvas "
            "high smoothing), RGB, pixel/255 then (x-0.5)/0.5, NCHW. Softmax is "
            "outside the ONNX graph."
        ),
        "output_name": "logits",
        "output_shape": [1, 2],
        "output_kind": "logits",
        "softmax_in_graph": False,
        "labels": ["nsfw", "safe"],
        "risk_label": "nsfw",
        "risk_label_combined": None,
        "opset": 17,
        "model_type": "image classifier",
    },
}


class ModelContractError(ValueError):
    """The tensor, model id or output does not match the documented contract."""


class ModelLoadError(RuntimeError):
    """The ONNX file is missing, unreadable or cannot be loaded."""


def _contract(model_id: str) -> dict:
    if model_id not in CONTRACTS:
        raise ModelContractError(f"unknown research model id: {model_id!r}")
    return CONTRACTS[model_id]


# ----------------------------------------------------------------- input checks


def validate_input_tensor(tensor, model_id: str) -> np.ndarray:
    """Check an input tensor against the model contract.

    Accepts only a float32 numpy array with the exact shape and finite values
    inside the documented range. Invalid input raises; it is never replaced
    with zeros or clipped silently.
    """
    contract = _contract(model_id)
    if not isinstance(tensor, np.ndarray):
        raise ModelContractError("input must be a numpy array")
    if tensor.dtype != np.float32:
        raise ModelContractError(f"input dtype must be float32, got {tensor.dtype}")
    expected = tuple(contract["input_shape"])
    if tuple(tensor.shape) != expected:
        raise ModelContractError(f"input shape must be {expected}, got {tuple(tensor.shape)}")
    if not np.all(np.isfinite(tensor)):
        raise ModelContractError("input contains NaN or Infinity")
    if tensor.size == 0:
        raise ModelContractError("input is empty")
    low, high = contract["input_range"]
    actual_min = float(tensor.min())
    actual_max = float(tensor.max())
    if actual_min < low or actual_max > high:
        raise ModelContractError(
            f"input range must stay inside [{low}, {high}], got [{actual_min}, {actual_max}]"
        )
    return tensor


def preprocess_image(image, model_id: str) -> np.ndarray:
    """Deterministic Python copy of the resize and tensor build for tests.

    `image` is a PIL RGB image or an HxWx3 uint8 RGB numpy array. The result is
    a validated float32 NCHW tensor with batch size 1. The Edge probe uses its
    own canvas path; this copy is not used for measured Edge results.
    """
    from PIL import Image

    contract = _contract(model_id)
    _, channels, height, width = contract["input_shape"]
    if not isinstance(image, Image.Image):
        array = np.asarray(image)
        if array.ndim != 3 or array.shape[2] != 3:
            raise ModelContractError("source image must be HxWx3 RGB")
        image = Image.fromarray(array.astype(np.uint8), mode="RGB")
    image = image.convert("RGB")
    resample = Image.Resampling.BILINEAR if model_id == "owen-xs" else Image.Resampling.BICUBIC
    resized = image.resize((width, height), resample=resample)
    pixels = np.asarray(resized, dtype=np.float32)
    if model_id == "owen-xs":
        tensor = pixels
    else:
        tensor = (pixels / np.float32(255.0) - np.float32(0.5)) / np.float32(0.5)
    # HWC -> NCHW, batch 1, contiguous float32.
    tensor = np.ascontiguousarray(tensor.transpose(2, 0, 1)[None, ...], dtype=np.float32)
    return validate_input_tensor(tensor, model_id)


# ---------------------------------------------------------------- output checks


def softmax(logits) -> np.ndarray:
    """Numerically stable softmax. Rejects empty, non-finite or non-numeric input."""
    values = np.asarray(logits, dtype=np.float64)
    if values.ndim != 1 or values.size == 0:
        raise ModelContractError("softmax needs a non-empty 1-D input")
    if not np.all(np.isfinite(values)):
        raise ModelContractError("softmax input contains NaN or Infinity")
    shifted = values - float(values.max())
    exp = np.exp(shifted)
    total = float(exp.sum())
    if not math.isfinite(total) or total <= 0:
        raise ModelContractError("softmax normaliser is invalid")
    return exp / total


def validate_probabilities(probabilities, count: int | None = None) -> list[float]:
    """Check a probability vector: finite, in [0, 1] and summing to 1."""
    values = [float(value) for value in probabilities]
    if count is not None and len(values) != count:
        raise ModelContractError(f"expected {count} probabilities, got {len(values)}")
    if not values:
        raise ModelContractError("probability list is empty")
    for value in values:
        if not math.isfinite(value) or value < 0.0 or value > 1.0:
            raise ModelContractError(f"invalid probability value: {value!r}")
    total = sum(values)
    if abs(total - 1.0) > 1e-3:
        raise ModelContractError(f"probabilities must sum to 1, got {total!r}")
    return values


def normalize_output(model_id: str, output) -> dict:
    """Turn a raw model output into named probabilities and a risk score.

    The output is validated first. An invalid tensor raises ModelContractError;
    it is never turned into zero or a 'safe' label.
    """
    contract = _contract(model_id)
    array = np.asarray(output)
    expected = tuple(contract["output_shape"])
    if tuple(array.shape) != expected:
        raise ModelContractError(f"output shape must be {expected}, got {tuple(array.shape)}")
    if not np.issubdtype(array.dtype, np.floating):
        raise ModelContractError(f"output dtype must be floating point, got {array.dtype}")
    row = array[0]
    if not np.all(np.isfinite(row)):
        raise ModelContractError("output contains NaN or Infinity")
    labels = list(contract["labels"])
    if contract["softmax_in_graph"]:
        raw = [float(v) for v in row]
        for value in raw:
            if value < -1e-4 or value > 1.0 + 1e-4:
                raise ModelContractError(f"probability output out of range: {value!r}")
        total = sum(raw)
        if abs(total - 1.0) > 1e-3:
            raise ModelContractError(f"probability output must sum to 1, got {total!r}")
        clipped = [min(1.0, max(0.0, value)) for value in raw]
        norm = sum(clipped)
        probabilities = [value / norm for value in clipped]
    else:
        probabilities = [float(v) for v in softmax(row)]
    probabilities = validate_probabilities(probabilities, len(labels))
    scores = dict(zip(labels, probabilities))
    risk_label = contract["risk_label"]
    result = {
        "labels": labels,
        "probabilities": scores,
        "output_kind": contract["output_kind"],
        "risk_label": risk_label,
        "risk_score": scores[risk_label],
    }
    combined = contract.get("risk_label_combined")
    if combined:
        result["risk_label_combined"] = combined
        result["risk_score_combined"] = sum(scores.values()) - scores.get("SFW", 0.0)
    return result


# --------------------------------------------------------------- model metadata


def _read_varint(data: bytes, index: int) -> tuple[int, int]:
    result = 0
    shift = 0
    while True:
        if index >= len(data):
            raise ValueError("truncated varint")
        byte = data[index]
        index += 1
        result |= (byte & 0x7F) << shift
        if not byte & 0x80:
            return result, index
        shift += 7
        if shift > 70:
            raise ValueError("varint too long")


def _top_level_fields(data: bytes):
    index = 0
    while index < len(data):
        key, index = _read_varint(data, index)
        field = key >> 3
        wire = key & 7
        if wire == 0:
            value, index = _read_varint(data, index)
            yield field, wire, value
        elif wire == 1:
            yield field, wire, data[index:index + 8]
            index += 8
        elif wire == 2:
            length, index = _read_varint(data, index)
            yield field, wire, data[index:index + length]
            index += length
        elif wire == 5:
            yield field, wire, data[index:index + 4]
            index += 4
        else:
            raise ValueError(f"unsupported protobuf wire type {wire}")


def parse_opset(path: str) -> list[dict]:
    """Read opset_import entries from a ModelProto without the onnx package."""
    with open(path, "rb") as fh:
        data = fh.read()
    imports = []
    for field, wire, value in _top_level_fields(data):
        if field != 8 or wire != 2:
            continue
        domain = ""
        version = None
        for inner_field, inner_wire, inner_value in _top_level_fields(value):
            if inner_field == 1 and inner_wire == 2:
                domain = inner_value.decode("utf-8", "replace")
            elif inner_field == 2 and inner_wire == 0:
                version = inner_value
        imports.append({"domain": domain or "ai.onnx", "version": version})
    return imports


def sha256_file(path: str) -> str:
    digest = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _shape_matches(actual, expected, allow_symbolic_batch: bool) -> bool:
    if len(actual) != len(expected):
        return False
    for index, (a, e) in enumerate(zip(actual, expected)):
        if isinstance(a, int):
            if a != e:
                return False
        else:
            if index != 0 or not allow_symbolic_batch:
                return False
    return True


def inspect_model(path: str, model_id: str) -> dict:
    """Load an ONNX file with ONNX Runtime CPU and record its real contract.

    No path or local filename is returned. Load failures raise ModelLoadError.
    """
    contract = _contract(model_id)
    if not isinstance(path, str) or not os.path.isfile(path):
        raise ModelLoadError(f"model file is missing for {model_id}")
    size = os.path.getsize(path)
    if size <= 0:
        raise ModelLoadError(f"model file is empty for {model_id}")
    try:
        import onnxruntime as ort
    except ImportError as exc:  # pragma: no cover - environment guard
        raise ModelLoadError("onnxruntime is not installed") from exc
    try:
        session = ort.InferenceSession(path, providers=["CPUExecutionProvider"])
    except Exception as exc:  # noqa: BLE001 - library raises many classes
        raise ModelLoadError(f"cannot load ONNX model {model_id}: {str(exc)[:240]}") from exc

    meta = session.get_modelmeta()
    inputs = [{"name": i.name, "type": i.type, "shape": list(i.shape)} for i in session.get_inputs()]
    outputs = [{"name": o.name, "type": o.type, "shape": list(o.shape)} for o in session.get_outputs()]
    if len(inputs) != 1 or len(outputs) != 1:
        raise ModelContractError(f"{model_id} must have one input and one output")
    if inputs[0]["name"] != contract["input_name"]:
        raise ModelContractError(
            f"{model_id} input name must be {contract['input_name']}, got {inputs[0]['name']}"
        )
    if outputs[0]["name"] != contract["output_name"]:
        raise ModelContractError(
            f"{model_id} output name must be {contract['output_name']}, got {outputs[0]['name']}"
        )
    if inputs[0]["type"] != "tensor(float)":
        raise ModelContractError(f"{model_id} input must be float32")
    if outputs[0]["type"] != "tensor(float)":
        raise ModelContractError(f"{model_id} output must be float32")
    if not _shape_matches(inputs[0]["shape"], contract["input_shape"], True):
        raise ModelContractError(
            f"{model_id} input shape {inputs[0]['shape']} does not match {contract['input_shape']}"
        )
    if not _shape_matches(outputs[0]["shape"], contract["output_shape"], True):
        raise ModelContractError(
            f"{model_id} output shape {outputs[0]['shape']} does not match {contract['output_shape']}"
        )

    try:
        opset = parse_opset(path)
    except Exception:  # noqa: BLE001 - metadata is informational only
        opset = []

    rng = np.random.default_rng(20261216)
    low, high = contract["input_range"]
    shape = tuple(contract["input_shape"])
    probes = {
        "zeros": np.zeros(shape, dtype=np.float32),
        "seeded_uniform": rng.uniform(low, high, size=shape).astype(np.float32),
    }
    probe_results = {}
    for name, tensor in probes.items():
        validate_input_tensor(tensor, model_id)
        raw = session.run([contract["output_name"]], {contract["input_name"]: tensor})[0]
        normalized = normalize_output(model_id, raw)
        probe_results[name] = {
            "shape": list(raw.shape),
            "dtype": str(raw.dtype),
            "probabilities": {k: round(v, 6) for k, v in normalized["probabilities"].items()},
            "risk_score": round(normalized["risk_score"], 6),
            "sum": round(sum(normalized["probabilities"].values()), 6),
        }

    return {
        "model_id": model_id,
        "sha256": sha256_file(path),
        "bytes": size,
        "opset": opset,
        "producer_name": meta.producer_name,
        "graph_name": meta.graph_name,
        "custom_metadata_keys": sorted(meta.custom_metadata_map.keys()),
        "inputs": inputs,
        "outputs": outputs,
        "input_ok": True,
        "output_ok": True,
        "probe": probe_results,
    }


# ------------------------------------------------------------ report statistics


def aggregate_runs(runs: list[dict], keys: tuple[str, ...]) -> dict:
    """Summarize numeric timing/memory values across repeated runs."""
    summary = {}
    for key in keys:
        values = []
        for run in runs:
            value = run.get(key)
            if isinstance(value, (int, float)) and math.isfinite(float(value)):
                values.append(float(value))
        if not values:
            summary[key] = None
            continue
        summary[key] = {
            "runs": len(values),
            "min": round(min(values), 2),
            "median": round(statistics.median(values), 2),
            "max": round(max(values), 2),
            "mean": round(statistics.mean(values), 2),
        }
    return summary
