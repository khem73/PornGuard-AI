"""Generate a minimal SBOM for shipped extension files."""

from __future__ import annotations

import hashlib
import json
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EXT = os.path.join(ROOT, "extension")

components = []
for dirpath, _, files in os.walk(EXT):
    for name in files:
        path = os.path.join(dirpath, name)
        rel = os.path.relpath(path, ROOT)
        h = hashlib.sha256()
        with open(path, "rb") as f:
            for chunk in iter(lambda: f.read(65536), b""):
                h.update(chunk)
        components.append({"name": rel, "sha256": h.hexdigest(), "size": os.path.getsize(path)})

sbom = {"format": "pornguard-sbom/1", "componentCount": len(components), "components": components}
out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "sbom.json")
with open(out, "w", encoding="utf-8") as f:
    json.dump(sbom, f, indent=2)
print(f"components: {len(components)}")
print(f"sbom: {out}")
