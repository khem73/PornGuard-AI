"""Package the extension directory into a zip for local inspection.

Run from the guardian folder:
    python tools/package_extension.py

Output: dist/pornGuard-ai-<version>.zip
"""
import os
import sys
import zipfile
import json

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EXT = os.path.join(BASE, "extension")
DIST = os.path.join(BASE, "dist")

manifest = json.load(open(os.path.join(EXT, "manifest.json")))
version = manifest.get("version", "0.0.0")
name = manifest.get("name", "extension").replace(" ", "-").lower()
out_name = f"{name}-{version}.zip"
out_path = os.path.join(DIST, out_name)

os.makedirs(DIST, exist_ok=True)

count = 0
with zipfile.ZipFile(out_path, "w", zipfile.ZIP_DEFLATED) as zf:
    for root, _, files in os.walk(EXT):
        for fn in files:
            full = os.path.join(root, fn)
            arc = os.path.relpath(full, EXT)
            zf.write(full, arc)
            count += 1

print(f"Packaged {count} files into {out_path}")
print(f"Size: {os.path.getsize(out_path)} bytes")