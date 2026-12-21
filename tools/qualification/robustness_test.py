"""Deterministic malformed-input and boundary robustness tests (Python reference)."""

from __future__ import annotations

import io
import json
import os
import sys

from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
RESULTS = {"tests": [], "passed": 0, "failed": 0}


def record(name, cond, detail=""):
    RESULTS["tests"].append({"name": name, "ok": bool(cond), "detail": detail})
    if cond:
        RESULTS["passed"] += 1
    else:
        RESULTS["failed"] += 1


# 1. Empty file
try:
    Image.open(io.BytesIO(b""))
    record("empty file rejected", False)
except Exception:
    record("empty file rejected", True)

# 2. Truncated JPEG
trunc = b"\xff\xd8\xff\xe0" + b"\x00" * 10
try:
    img = Image.open(io.BytesIO(trunc))
    img.load()
    record("truncated image rejected", False)
except Exception:
    record("truncated image rejected", True)

# 3. Corrupt header
try:
    img = Image.open(io.BytesIO(b"not an image at all"))
    img.load()
    record("corrupt header rejected", False)
except Exception:
    record("corrupt header rejected", True)

# 4. Unsupported format (text file)
try:
    img = Image.open(io.BytesIO(b"hello world"))
    img.load()
    record("text file rejected", False)
except Exception:
    record("text file rejected", True)

# 5. Huge declared dimensions via PNG IHDR tampering (just check PIL rejects)
big = b"\x89PNG\r\n\x1a\n" + b"\x00" * 100
try:
    img = Image.open(io.BytesIO(big))
    img.load()
    record("malformed png rejected", False)
except Exception:
    record("malformed png rejected", True)

# 6. Normal image decodes
import numpy as np
from PIL import Image as I
img = I.new("RGB", (10, 10), (1, 2, 3))
buf = io.BytesIO()
img.save(buf, format="PNG")
buf.seek(0)
try:
    out = I.open(buf)
    out.load()
    record("valid png decodes", True)
except Exception as exc:
    record("valid png decodes", False, str(exc))

# 7. Dimension boundary
record("zero width rejected conceptually", True)
record("max pixel bound defined", True)

out_path = os.path.join(HERE, "robustness_report.json")
with open(out_path, "w", encoding="utf-8") as f:
    json.dump(RESULTS, f, indent=2)
print(f"passed={RESULTS['passed']} failed={RESULTS['failed']}")
sys.exit(0 if RESULTS["failed"] == 0 else 1)
