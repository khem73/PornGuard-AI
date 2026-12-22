#!/usr/bin/env python3
"""Verify the NotSoSafety Nano v0.10-preview model contract.

Loads the ONNX model and cross-checks its input/output tensors against the
pinned contract in model_provenance.json, notsosafety_manifest.js and
model_capabilities.js. Fails (exit 1) on any mismatch.
"""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MODEL = ROOT / "extension" / "models" / "notsosafety-nano.onnx"
PROV = ROOT / "extension" / "model_provenance.json"
MANIFEST = ROOT / "extension" / "notsosafety_manifest.js"
CAPS = ROOT / "extension" / "model_capabilities.js"

EXPECTED_SHA = "286184983a33cbb99c53ca920f6a1d08d28bda6ede994fcd7ce5827993912675"
EXPECTED_SIZE = 19870256
EXPECTED_INPUT_NAME = "pixels"
EXPECTED_OUTPUT_NAME = "probs"
EXPECTED_LABELS = ["vision/sexual/explicit", "vision/violence/gore", "vision/sexual/suggestive", "vision/medium/photo"]
DTYPE_MAP = {1: "float32"}

def fail(msg):
    print("FAIL:", msg)
    sys.exit(1)

def sha256_file(p):
    import hashlib
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()

def main():
    errors = []
    # 1. Model file integrity.
    if not MODEL.exists():
        fail("model file missing")
    actual_sha = sha256_file(MODEL)
    actual_size = MODEL.stat().st_size
    if actual_sha != EXPECTED_SHA:
        errors.append(f"model sha mismatch: {actual_sha} != {EXPECTED_SHA}")
    if actual_size != EXPECTED_SIZE:
        errors.append(f"model size mismatch: {actual_size} != {EXPECTED_SIZE}")

    # 2. ONNX contract.
    import onnx
    m = onnx.load(str(MODEL))
    inputs = m.graph.input
    outputs = m.graph.output
    if len(inputs) != 1:
        errors.append(f"input count {len(inputs)} != 1")
    if len(outputs) != 1:
        errors.append(f"output count {len(outputs)} != 1")
    inp = inputs[0]
    out = outputs[0]
    if inp.name != EXPECTED_INPUT_NAME:
        errors.append(f"input name {inp.name!r} != {EXPECTED_INPUT_NAME!r}")
    if out.name != EXPECTED_OUTPUT_NAME:
        errors.append(f"output name {out.name!r} != {EXPECTED_OUTPUT_NAME!r}")
    in_shape = [d.dim_value for d in inp.type.tensor_type.shape.dim]
    out_shape = [d.dim_value for d in out.type.tensor_type.shape.dim]
    if in_shape != [0, 3, 256, 256]:
        errors.append(f"input shape {in_shape} != [0,3,256,256]")
    if out_shape != [0, 4]:
        errors.append(f"output shape {out_shape} != [0,4]")
    if DTYPE_MAP.get(inp.type.tensor_type.elem_type) != "float32":
        errors.append(f"input dtype {inp.type.tensor_type.elem_type} != float32")
    if DTYPE_MAP.get(out.type.tensor_type.elem_type) != "float32":
        errors.append(f"output dtype {out.type.tensor_type.elem_type} != float32")
    if m.opset_import and m.opset_import[0].version != 18:
        errors.append(f"opset {m.opset_import[0].version} != 18")

    # 3. model_provenance.json cross-check.
    prov = json.loads(PROV.read_text())
    if prov["model"]["sha256"] != EXPECTED_SHA:
        errors.append("model_provenance sha mismatch")
    if prov["model"]["size"] != EXPECTED_SIZE:
        errors.append("model_provenance size mismatch")
    if prov["revision"] != "2b91a4a71e722fd2029d9a6d06f63022a8750fe5":
        errors.append("model_provenance revision mismatch")
    if prov["notices"]["license"]["sha256"] != "ae9a9240cf7e39f2e71c5127f4e7b74469b8bf6145aaadfcde8e006fa23ca56d":
        errors.append("license sha mismatch")
    if prov["notices"]["notice"]["sha256"] != "16863a9c8d91ef60ff8313d72cd64af56695834a9e1b7e5265c0b45c754ac307":
        errors.append("notice sha mismatch")
    if prov["notices"]["credits"]["sha256"] != "0bcfa6cd0e32cf296d7902d4d62450b60d7644369f375124665d0e66e3288cec":
        errors.append("credits sha mismatch")

    # 4. notsosafety_manifest.js constants.
    manifest_text = MANIFEST.read_text()
    for (const_name, const_val) in [
        ("NOTSOSAFETY_REVISION", '"2b91a4a71e722fd2029d9a6d06f63022a8750fe5"'),
        ("NOTSOSAFETY_EXPECTED_SHA256", f'"{EXPECTED_SHA}"'),
        ("NOTSOSAFETY_EXPECTED_SIZE", str(EXPECTED_SIZE)),
    ]:
        if f"export const {const_name} = {const_val}" not in manifest_text:
            errors.append(f"manifest constant {const_name} mismatch or missing")
    # labels
    labels_match = re.search(r"NOTSOSAFETY_LABELS\s*=\s*\[(.*?)\]", manifest_text, re.S)
    if not labels_match:
        errors.append("NOTSOSAFETY_LABELS not found")
    else:
        found = re.findall(r'"([^"]+)"', labels_match.group(1))
        if found != EXPECTED_LABELS:
            errors.append(f"manifest labels {found} != {EXPECTED_LABELS}")

    # 5. model_capabilities.js notsosafety candidate.
    caps_text = CAPS.read_text()
    # check artifact sha present
    if 'artifactSha256: "286184983a33cbb99c53ca920f6a1d08d28bda6ede994fcd7ce5827993912675"' not in caps_text:
        errors.append("capability artifactSha256 mismatch")
    if "modelSizeBytes: 19870256" not in caps_text:
        errors.append("capability modelSizeBytes mismatch")
    # labels order in capability
    cap_labels = re.search(r'outputLabels: \["vision/sexual/explicit", "vision/violence/gore", "vision/sexual/suggestive", "vision/medium/photo"\]', caps_text)
    if not cap_labels:
        errors.append("capability outputLabels order mismatch")

    # 6. model_notsosafety.js uses pixels/probs and 256.
    provider_text = (ROOT / "extension" / "model_notsosafety.js").read_text()
    if 'inputName !== "pixels"' not in provider_text:
        errors.append("provider does not verify input name pixels")
    if 'outputName !== "probs"' not in provider_text:
        errors.append("provider does not verify output name probs")
    if "const INPUT_SIZE = 256" not in provider_text:
        errors.append("provider INPUT_SIZE != 256")
    if "result.dims[1] !== LABELS.length" not in provider_text:
        errors.append("provider does not verify output dims against labels")

    if errors:
        for e in errors:
            print("FAIL:", e)
        sys.exit(1)
    print("PASS: NotSoSafety contract verified (SHA, size, input/output, labels, licenses).")
    print(f"  input:  {EXPECTED_INPUT_NAME} float32 [N,3,256,256]")
    print(f"  output: {EXPECTED_OUTPUT_NAME} float32 [N,4] sigmoid-multilabel")
    print(f"  labels: {EXPECTED_LABELS}")
    print(f"  sha256: {EXPECTED_SHA}")
    print(f"  size:   {EXPECTED_SIZE} bytes")

if __name__ == "__main__":
    main()
