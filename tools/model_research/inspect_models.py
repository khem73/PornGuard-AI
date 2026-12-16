"""Inspect the real ONNX contracts and write an aggregate metadata report.

Research only. Reads candidate weights from a folder outside the repository,
checks their SHA-256 and byte size against catalog.json, loads each with ONNX
Runtime CPU, runs deterministic probe inputs, validates the outputs against
the model contract and writes tools/model_research/metadata_report.json.
No local path or filename is written into the report.

    python tools/model_research/inspect_models.py --weights-dir C:/Temp/pg-model-weights
"""

from __future__ import annotations

import argparse
import json
import os
import sys
import tempfile
import time

HERE = os.path.dirname(os.path.abspath(__file__))
TOOLS = os.path.dirname(HERE)
EVAL = os.path.join(TOOLS, "eval")
for path in (HERE, EVAL):
    if path not in sys.path:
        sys.path.insert(0, path)

import dataset  # noqa: E402
import models  # noqa: E402
import report as report_writer  # noqa: E402

LOCAL_NAMES = {"owen-xs": "owen-xs.onnx", "marqo-384": "marqo-384.onnx"}
BASELINE_MODEL = os.path.join(os.path.dirname(TOOLS), "extension", "models", "nudenet-320n.onnx")


def inspect_baseline(path: str) -> dict:
    """Read the frozen production model contract without changing it."""
    import numpy as np
    import onnxruntime as ort

    if not os.path.isfile(path):
        raise models.ModelLoadError("frozen baseline model is missing")
    session = ort.InferenceSession(path, providers=["CPUExecutionProvider"])
    meta = session.get_modelmeta()
    inputs = [{"name": i.name, "type": i.type, "shape": list(i.shape)} for i in session.get_inputs()]
    outputs = [{"name": o.name, "type": o.type, "shape": list(o.shape)} for o in session.get_outputs()]
    probe = np.zeros((1, 3, 320, 320), dtype=np.float32)
    raw = session.run(None, {inputs[0]["name"]: probe})[0]
    custom = meta.custom_metadata_map
    licence = custom.get("license") or next(
        (value for key, value in custom.items() if key.lower() == "license"), None
    )
    return {
        "model_id": "nudenet-320n",
        "sha256": models.sha256_file(path),
        "bytes": os.path.getsize(path),
        "opset": models.parse_opset(path),
        "producer_name": meta.producer_name,
        "graph_name": meta.graph_name,
        "metadata": {
            "author": custom.get("author"),
            "version": custom.get("version"),
            "license": licence,
            "task": custom.get("task"),
            "imgsz": custom.get("imgsz"),
            "description": custom.get("description"),
            "date": custom.get("date"),
        },
        "inputs": inputs,
        "outputs": outputs,
        "probe_output_shape": list(raw.shape),
        "probe_output_dtype": str(raw.dtype),
        "model_type": "object detector",
        "note": "Frozen production baseline. Read-only inspection; file unchanged.",
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Inspect candidate ONNX metadata (research only)")
    parser.add_argument(
        "--weights-dir",
        default=os.path.join(tempfile.gettempdir(), "pg_model_research_weights"),
    )
    parser.add_argument("--out", default=os.path.join(HERE, "metadata_report.json"))
    args = parser.parse_args()

    weights_dir = dataset.require_outside_repo(args.weights_dir)
    with open(os.path.join(HERE, "catalog.json"), encoding="utf-8") as fh:
        catalog = json.load(fh)
    by_id = {item["id"]: item for item in catalog["candidates"]}

    report = {
        "schema": "pornguard-model-metadata-report/1",
        "date": time.strftime("%Y-%m-%d %H:%M:%S"),
        "note": "Research only. Aggregate metadata; no local paths, filenames, images or credentials.",
        "weights_location": "temporary folder outside the guardian/ Git repository",
        "checks": [],
        "candidates": {},
    }

    failures = 0
    try:
        baseline = inspect_baseline(BASELINE_MODEL)
        expected = catalog["baseline"]
        if baseline["sha256"] != expected["sha256"] or baseline["bytes"] != expected["bytes"]:
            failures += 1
            report["checks"].append({"name": "baseline hash/size matches frozen release", "status": "FAIL"})
        else:
            report["checks"].append({"name": "baseline hash/size matches frozen release", "status": "PASS"})
        report["baseline"] = baseline
    except Exception as exc:  # noqa: BLE001
        failures += 1
        report["checks"].append({"name": "baseline inspect", "status": "FAIL", "detail": str(exc)[:200]})
        report["baseline"] = None

    for model_id in models.CANDIDATE_IDS:
        entry = by_id[model_id]
        path = os.path.join(weights_dir, LOCAL_NAMES[model_id])
        try:
            if not os.path.isfile(path):
                raise models.ModelLoadError(f"missing research weight for {model_id}; run fetch_models.py")
            if os.path.getsize(path) != entry["bytes"]:
                raise models.ModelLoadError(f"byte size mismatch for {model_id}")
            if models.sha256_file(path) != entry["sha256"]:
                raise models.ModelLoadError(f"SHA-256 mismatch for {model_id}")
            report["checks"].append({"name": f"{model_id} size and SHA-256 match catalog", "status": "PASS"})
            inspected = models.inspect_model(path, model_id)
            report["checks"].append({"name": f"{model_id} ONNX contract matches documented input/output", "status": "PASS"})
            opset_ok = any(
                item.get("domain") == "ai.onnx" and item.get("version") == models.CONTRACTS[model_id]["opset"]
                for item in inspected.get("opset", [])
            )
            report["checks"].append(
                {
                    "name": f"{model_id} opset matches catalog",
                    "status": "PASS" if opset_ok else "FAIL",
                    "measured": inspected.get("opset"),
                }
            )
            if not opset_ok:
                failures += 1
            report["candidates"][model_id] = inspected
            print(f"OK {model_id}: {inspected['bytes']} bytes, inputs={inspected['inputs'][0]['shape']}, "
                  f"outputs={inspected['outputs'][0]['shape']}, opset={inspected['opset']}")
        except Exception as exc:  # noqa: BLE001
            failures += 1
            report["checks"].append({"name": f"{model_id} inspect", "status": "FAIL", "detail": str(exc)[:240]})
            report["candidates"][model_id] = {"error": str(exc)[:240]}
            print(f"FAIL {model_id}: {exc}")

    report_writer.write_reports(report, args.out)
    print(f"report: {os.path.relpath(args.out, os.path.dirname(HERE))}")
    print("status:", "PASS" if failures == 0 else "FAIL")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
