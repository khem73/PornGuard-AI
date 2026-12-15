"""Print the real input/output contract of the packaged model.

Roadmap Phase 1 asks for evidence, not assumptions: read the file and record
what it says. Run: python tools/onnx_meta.py
"""

import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
MODEL = os.path.join(HERE, "..", "extension", "models", "nudenet-320n.onnx")
LABELS = 18  # engine.js LABELS


def shape(node):
    return [d if isinstance(d, (int, str)) else "?" for d in node.shape]


def main():
    if not os.path.exists(MODEL):
        print("missing model:", MODEL)
        return 1
    try:
        import onnxruntime as ort
    except ImportError:
        print("onnxruntime is not installed. pip install onnxruntime")
        return 2

    options = ort.SessionOptions()
    options.graph_optimization_level = ort.GraphOptimizationLevel.ORT_DISABLE_ALL
    session = ort.InferenceSession(MODEL, options, providers=["CPUExecutionProvider"])

    report = {
        "file": os.path.relpath(MODEL, os.path.join(HERE, "..")),
        "bytes": os.path.getsize(MODEL),
        "opset": "unknown (read with onnx, not installed)",
        "inputs": [{"name": i.name, "type": i.type, "shape": shape(i)} for i in session.get_inputs()],
        "outputs": [{"name": o.name, "type": o.type, "shape": shape(o)} for o in session.get_outputs()],
    }
    print(json.dumps(report, indent=2))

    # The file gives symbolic shapes, so run one real inference: the shapes the
    # browser will see are evidence, not a guess.
    import numpy as np

    side = 320
    name = session.get_inputs()[0].name
    probe = np.zeros((1, 3, side, side), dtype=np.float32)
    value = session.run(None, {name: probe})[0]
    print("\nreal inference at", side, "px:")
    print("  input  ", name, probe.shape, probe.dtype)
    print("  output ", session.get_outputs()[0].name, value.shape, value.dtype)
    anchors = int(value.shape[2])
    print("  anchors =", anchors, "(40^2 + 20^2 + 10^2 =", 40**2 + 20**2 + 10**2, ")")

    out = [d if isinstance(d, int) else None for d in value.shape]
    if out and len(out) == 3:
        print("channels =", out[1], "-> 4 boxes +", out[1] - 4, "classes")
        print("matches engine.js (4 + 18 =", 4 + LABELS, "):", out[1] == 4 + LABELS)
    return 0


if __name__ == "__main__":
    sys.exit(main())
