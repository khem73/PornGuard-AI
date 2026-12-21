"""Independent ONNX contract verification for NotSoSafety Nano v0.10-preview."""

from __future__ import annotations

import hashlib
import json
import os
import sys

import numpy as np
import onnxruntime as ort

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
MODEL_PATH = os.path.join(ROOT, "extension", "models", "notsosafety-nano.onnx")
MANIFEST_PATH = os.path.join(ROOT, "extension", "notsosafety_manifest.js")

EXPECTED_SHA = "286184983a33cbb99c53ca920f6a1d08d28bda6ede994fcd7ce5827993912675"
EXPECTED_SIZE = 19870256
EXPECTED_INPUT = "pixels"
EXPECTED_OUTPUT = "probs"
EXPECTED_LABELS = [
    "vision/sexual/explicit",
    "vision/violence/gore",
    "vision/sexual/suggestive",
    "vision/medium/photo",
]
INPUT_SIZE = 256


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def main():
    result = {"checks": [], "passed": 0, "failed": 0}
    def check(name, cond, detail=""):
        result["checks"].append({"name": name, "ok": bool(cond), "detail": detail})
        if cond:
            result["passed"] += 1
        else:
            result["failed"] += 1

    # File integrity
    check("model file exists", os.path.exists(MODEL_PATH), MODEL_PATH)
    size = os.path.getsize(MODEL_PATH) if os.path.exists(MODEL_PATH) else 0
    check("model size matches", size == EXPECTED_SIZE, f"size={size}")
    actual_sha = sha256_file(MODEL_PATH) if os.path.exists(MODEL_PATH) else ""
    check("model sha matches", actual_sha.lower() == EXPECTED_SHA.lower(), actual_sha)

    # Load session
    session = None
    try:
        session = ort.InferenceSession(MODEL_PATH, providers=["CPUExecutionProvider"])
        check("session loads", True, "")
    except Exception as exc:
        check("session loads", False, str(exc))

    if session is not None:
        inp = session.get_inputs()[0]
        out = session.get_outputs()[0]
        check("input name pixels", inp.name == EXPECTED_INPUT, inp.name)
        check("output name probs", out.name == EXPECTED_OUTPUT, out.name)
        check("input dims [batch,3,256,256]", (inp.shape[1:] == [3, INPUT_SIZE, INPUT_SIZE]) and (inp.shape[0] in (1, "batch", None)), str(inp.shape))
        check("output dims [batch,4]", (out.shape[-1] == 4) and (out.shape[0] in (1, "batch", None)), str(out.shape))
        check("input dtype float32", inp.type == "tensor(float)", inp.type)
        check("output dtype float32", out.type == "tensor(float)", out.type)
        check("single input", len(session.get_inputs()) == 1, str(len(session.get_inputs())))
        check("single output", len(session.get_outputs()) == 1, str(len(session.get_outputs())))

        # Run inference on a golden zero-ish image
        x = np.zeros((1, 3, INPUT_SIZE, INPUT_SIZE), dtype=np.float32)
        y = session.run([EXPECTED_OUTPUT], {EXPECTED_INPUT: x})[0]
        check("output shape [1,4]", list(y.shape) == [1, 4], str(y.shape))
        check("all scores finite", bool(np.all(np.isfinite(y))), "")
        check("all scores in [0,1]", bool(np.all((y >= 0) & (y <= 1))), str(y))
        check("output length 4", y.flatten().shape[0] == 4, str(y.shape))

        # Repeated inference consistency
        y2 = session.run([EXPECTED_OUTPUT], {EXPECTED_INPUT: x})[0]
        maxdiff = float(np.max(np.abs(y - y2)))
        check("repeated inference identical", maxdiff == 0.0, f"maxdiff={maxdiff}")

        # Distinct input changes output (not constant)
        x2 = np.ones((1, 3, INPUT_SIZE, INPUT_SIZE), dtype=np.float32) * 0.5
        y3 = session.run([EXPECTED_OUTPUT], {EXPECTED_INPUT: x2})[0]
        check("different input changes output", not np.allclose(y, y3), "")

    # Write result
    out_path = os.path.join(HERE, "model_contract_report.json")
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(result, f, indent=2)
    print(f"passed={result['passed']} failed={result['failed']}")
    print(f"report: {out_path}")
    return 0 if result["failed"] == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
