"""Validate the exact Owen XS ONNX output and write an aggregate report.

Research only. It loads the pinned Owen ONNX file from a temporary folder
outside the repository, reads the graph operator list with a small protobuf
reader (no extra package needed), runs deterministic probes with ONNX Runtime
CPU, validates every output with the model-specific scoring adapter and writes
tools/model_research/owen_output_validation_report.json.

No path, local filename or image data is written to the report.

    python tools/model_research/validate_owen_outputs.py --weights-dir C:/Temp/pg-owen-weights
"""

from __future__ import annotations

import argparse
import json
import math
import os
import sys
import tempfile
import time

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
TOOLS = os.path.dirname(HERE)
EVAL = os.path.join(TOOLS, "eval")
for path in (HERE, EVAL, TOOLS):
    if path not in sys.path:
        sys.path.insert(0, path)

import dataset  # noqa: E402
import models  # noqa: E402
import owen_scoring  # noqa: E402
import report as report_writer  # noqa: E402

DEFAULT_WEIGHTS = os.path.join(tempfile.gettempdir(), "pg_model_research_weights")
DEFAULT_OUT = os.path.join(HERE, "owen_output_validation_report.json")


class OutputTensor:
    """Small ORT-tensor stand-in: dims plus data."""

    def __init__(self, dims, data):
        self.dims = list(dims)
        self.data = list(data)


def read_graph_op_counts(path: str) -> dict:
    """Count NodeProto op_type values in ModelProto.graph without onnx package."""
    with open(path, "rb") as fh:
        data = fh.read()
    counts: dict[str, int] = {}
    for field, wire, value in models._top_level_fields(data):
        if field != 7 or wire != 2:
            continue
        for graph_field, graph_wire, graph_value in models._top_level_fields(value):
            if graph_field != 1 or graph_wire != 2:
                continue
            op_type = "UNKNOWN"
            for node_field, node_wire, node_value in models._top_level_fields(graph_value):
                if node_field == 4 and node_wire == 2:
                    op_type = node_value.decode("utf-8", "replace")
                    break
            counts[op_type] = counts.get(op_type, 0) + 1
    return counts


def probe_images() -> dict:
    rgb = {
        "zeros_rgb": Image.new("RGB", (224, 224), (0, 0, 0)),
        "white_rgb": Image.new("RGB", (224, 224), (255, 255, 255)),
        "red_rgb": Image.new("RGB", (224, 224), (255, 0, 0)),
        "green_rgb": Image.new("RGB", (224, 224), (0, 255, 0)),
        "blue_rgb": Image.new("RGB", (224, 224), (0, 0, 255)),
        "gray_rgb": Image.new("RGB", (224, 224), (128, 128, 128)),
    }
    return rgb


def main() -> int:
    parser = argparse.ArgumentParser(description="Validate Owen XS ONNX output (research only)")
    parser.add_argument("--weights-dir", default=DEFAULT_WEIGHTS)
    parser.add_argument("--out", default=DEFAULT_OUT)
    args = parser.parse_args()

    weights_dir = dataset.require_outside_repo(args.weights_dir)
    with open(os.path.join(HERE, "catalog.json"), encoding="utf-8") as fh:
        catalog = json.load(fh)
    entry = next(item for item in catalog["candidates"] if item["id"] == "owen-xs")
    path = os.path.join(weights_dir, "owen-xs.onnx")
    if not os.path.isfile(path):
        print("FAIL missing research weight owen-xs; run fetch_models.py first")
        return 1
    checks: list[dict] = []
    failures = 0

    def add_check(name: str, condition: bool, detail: str = "") -> None:
        nonlocal failures
        status = "PASS" if condition else "FAIL"
        if not condition:
            failures += 1
        checks.append({"name": name, "status": status, **({"detail": detail} if detail else {})})

    digest = models.sha256_file(path)
    size = os.path.getsize(path)
    add_check("file byte size matches catalog", size == entry["bytes"], f"{size} bytes")
    add_check("file SHA-256 matches catalog", digest == entry["sha256"], digest[:16] + "...")

    attempt = dataset.require_outside_repo(args.weights_dir)
    if not os.path.isdir(attempt):
        print("FAIL weights folder missing")
        return 1

    import onnxruntime as ort

    try:
        session = ort.InferenceSession(path, providers=["CPUExecutionProvider"])
    except Exception as exc:  # noqa: BLE001
        print(f"FAIL cannot load ONNX model: {str(exc)[:240]}")
        return 1

    meta = session.get_modelmeta()
    inputs = [{"name": i.name, "type": i.type, "shape": list(i.shape)} for i in session.get_inputs()]
    outputs = [{"name": o.name, "type": o.type, "shape": list(o.shape)} for o in session.get_outputs()]
    opset = models.parse_opset(path)
    op_counts = read_graph_op_counts(path)
    normalisation_ops = {
        "Sub": op_counts.get("Sub", 0),
        "Div": op_counts.get("Div", 0),
        "Mul": op_counts.get("Mul", 0),
        "Add": op_counts.get("Add", 0),
    }

    add_check("exactly one input and one output", len(inputs) == 1 and len(outputs) == 1)
    add_check("input name is image", inputs[0]["name"] == "image", str(inputs[0]["name"]))
    add_check("input type is float32", inputs[0]["type"] == "tensor(float)")
    in_shape = inputs[0]["shape"]
    add_check(
        "input spatial shape is 3x224x224",
        len(in_shape) == 4 and in_shape[1:] == [3, 224, 224],
        str(in_shape),
    )
    add_check("output name is probabilities", outputs[0]["name"] == "probabilities", str(outputs[0]["name"]))
    add_check("output type is float32", outputs[0]["type"] == "tensor(float)")
    out_shape = outputs[0]["shape"]
    add_check("output width is 3", len(out_shape) == 2 and out_shape[-1] == 3, str(out_shape))
    add_check(
        "opset includes ai.onnx 18",
        any(item.get("domain") == "ai.onnx" and item.get("version") == 18 for item in opset),
        str(opset),
    )
    add_check("graph contains Softmax", op_counts.get("Softmax", 0) > 0, str(op_counts.get("Softmax", 0)))
    add_check(
        "graph contains normalisation operators",
        any(count > 0 for count in normalisation_ops.values()),
        json.dumps(normalisation_ops, sort_keys=True),
    )
    add_check("ONNX custom metadata map is empty", len(meta.custom_metadata_map) == 0)
    add_check(
        "class order documented as NSFL NSFW SFW",
        list(owen_scoring.OWEN_LABELS) == ["NSFL", "NSFW", "SFW"],
    )

    probes: dict = {}
    rng = np.random.default_rng(20261216)
    random_tensor = rng.uniform(0.0, 255.0, size=(1, 3, 224, 224)).astype(np.float32)
    named_tensors = {
        "seeded_uniform": random_tensor,
        "python_preprocessed_gray": models.preprocess_image(
            Image.new("RGB", (37, 23), (90, 140, 200)), "owen-xs"
        ),
    }
    for name, image in probe_images().items():
        named_tensors[name] = models.preprocess_image(image, "owen-xs")

    all_sums_valid = True
    all_ranges_valid = True
    all_shapes_valid = True
    all_validated = True
    for name, tensor in named_tensors.items():
        models.validate_input_tensor(tensor, "owen-xs")
        raw = session.run(["probabilities"], {"image": tensor})[0]
        shape_ok = list(raw.shape) == [1, 3]
        all_shapes_valid = all_shapes_valid and shape_ok
        try:
            result = owen_scoring.make_owen_result(
                {"probabilities": OutputTensor(raw.shape, raw[0].tolist())}
            )
        except Exception as exc:  # noqa: BLE001
            all_validated = False
            probes[name] = {"shape": list(raw.shape), "error": str(exc)[:160]}
            continue
        total = result["probability_sum"]
        sum_ok = math.isfinite(total) and abs(total - 1.0) <= owen_scoring.OWEN_SUM_TOLERANCE
        values = result["probabilities"]
        range_ok = all(math.isfinite(v) and 0.0 <= v <= 1.0 for v in values)
        all_sums_valid = all_sums_valid and sum_ok
        all_ranges_valid = all_ranges_valid and range_ok
        probes[name] = {
            "shape": list(raw.shape),
            "dtype": str(raw.dtype),
            "probabilities": {k: round(v, 6) for k, v in result["label_scores"].items()},
            "risk_scores": {k: round(v, 6) for k, v in result["risk_scores"].items()},
            "top_label": result["top_label"],
            "probability_sum": round(total, 6),
            "sums_valid": sum_ok,
            "range_valid": range_ok,
        }

    add_check("all deterministic probes return shape [1, 3]", all_shapes_valid)
    add_check("all deterministic probes return valid probabilities", all_validated)
    add_check("all deterministic probe scores are inside 0..1", all_ranges_valid)
    add_check(
        "all deterministic probe probability sums are approximately one",
        all_sums_valid,
    )

    report = {
        "schema": "pornguard-owen-output-validation-report/1",
        "date": time.strftime("%Y-%m-%d %H:%M:%S"),
        "model": {
            "id": "owen-xs",
            "display_name": entry["display_name"],
            "source_repo": entry["source_repo"],
            "source_revision": entry["source_revision"],
            "artifact": entry["artifact"],
            "sha256": digest,
            "bytes": size,
            "opset": opset,
            "model_type": "image classifier (3 classes)",
            "weights_location": "temporary folder outside the guardian/ Git repository",
        },
        "metadata": {
            "producer_name": meta.producer_name,
            "graph_name": meta.graph_name,
            "custom_metadata_keys": sorted(meta.custom_metadata_map.keys()),
        },
        "inputs": inputs,
        "outputs": outputs,
        "graph_operators": dict(sorted(op_counts.items(), key=lambda item: (-item[1], item[0]))),
        "graph_operator_total": sum(op_counts.values()),
        "softmax_in_graph": op_counts.get("Softmax", 0) > 0,
        "normalisation_operators": normalisation_ops,
        "documented_contract": {
            "input_name": "image",
            "input_shape": "[batch_size, 3, 224, 224]",
            "input_layout": "NCHW",
            "channel_order": "RGB",
            "input_range": "0..255 float32 pixels",
            "input_normalisation": "baked into the ONNX graph according to the pinned model card",
            "preprocessing": "direct resize to 224x224 (bilinear intent per ONNX usage in the pinned README)",
            "preprocessing_note": (
                "config.json retains timm training settings (interpolation bicubic, crop_pct 0.95, "
                "center crop). The pinned README ONNX usage resizes directly to 224x224 with bilinear "
                "intent. The research probe follows the ONNX usage and uses canvas smoothing quality low."
            ),
            "output_name": "probabilities",
            "output_shape": "[batch_size, 3]",
            "output_kind": "probabilities (softmax inside graph; values sum to about 1)",
            "class_order": ["NSFL", "NSFW", "SFW"],
            "class_order_source": "pinned config.json pretrained_cfg.label_names and pinned README",
            "class_meaning": {
                "NSFL": "gore",
                "NSFW": "pornographic or highly suggestive content",
                "SFW": "everything else",
            },
            "onnx_metadata_has_class_names": False,
            "onnx_readme_filename_note": (
                "Pinned README ONNX example names the root file, but the pinned repository tree stores "
                "the artifact at onnx/image-safety-classifier-xs.onnx. The tested file matches the "
                "catalog hash and size."
            ),
        },
        "adapter_contract": {
            "model_specific": True,
            "forces_nude_net_schema": False,
            "chooses_policy_threshold": False,
            "labels": list(owen_scoring.OWEN_LABELS),
            "risk_scores": ["nsfw = P(NSFW)", "nsfl = P(NSFL)", "nsfw_or_nsfl = P(NSFW) + P(NSFL)"],
            "probability_tolerance": owen_scoring.OWEN_PROBABILITY_TOLERANCE,
            "sum_tolerance": owen_scoring.OWEN_SUM_TOLERANCE,
            "invalid_output_becomes_safe": False,
            "error_codes": [
                "missing_output",
                "unexpected_outputs",
                "wrong_shape",
                "invalid_output",
                "invalid_type",
                "non_finite",
                "out_of_range",
                "invalid_sum",
                "invalid_probabilities",
                "invalid_result",
                "missing_field",
                "label_mismatch",
                "score_mismatch",
                "top_label_mismatch",
                "top_probability_mismatch",
            ],
        },
        "probes": probes,
        "checks": checks,
        "check_summary": {"total": len(checks), "failed": failures},
        "note": (
            "Research only. Harmless deterministic probes, not accuracy evidence. "
            "No production threshold is chosen. Precision, recall, TP, FN and FNR are NOT MEASURED."
        ),
    }
    report_writer.write_reports(report, args.out)
    print(f"checks: {len(checks) - failures} PASS, {failures} FAIL")
    print("graph operators:", json.dumps(dict(sorted(op_counts.items(), key=lambda x: (-x[1], x[0])))))
    print("report:", os.path.relpath(args.out, os.path.dirname(HERE)))
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
