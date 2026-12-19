#!/usr/bin/env python3
"""Create the local model-backed development build under dist/.

This does not create or overwrite any release ZIP and never touches
dist/pornguard-ai-v030.zip or the frozen pornguard-ai-0.14.1.zip.
"""

import hashlib
import json
import os
import shutil
import sys
import zipfile

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EXT = os.path.join(BASE, "extension")
DIST = os.path.join(BASE, "dist")
OUT_NAME = "pornguard-ai-v031-dev"
OUT_DIR = os.path.join(DIST, OUT_NAME)
OUT_ZIP = os.path.join(DIST, OUT_NAME + ".zip")
OUT_SHA = os.path.join(DIST, OUT_NAME + ".sha256.txt")
KEY_FILES = [
    "manifest.json",
    "background.js",
    "content.js",
    "dashboard.html",
    "dashboard.js",
    "offscreen.js",
    "activity.js",
    "ai_status.js",
    "shorts_settings.js",
    "diagnostics.js",
    "models/nudenet-320n.onnx",
    "vendor/ort/ort.wasm.min.mjs",
    "vendor/ort/ort-wasm-simd-threaded.mjs",
    "vendor/ort/ort-wasm-simd-threaded.wasm",
]


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def main():
    if not os.path.isdir(EXT):
        print("FAIL extension folder missing")
        return 1
    if os.path.isdir(OUT_DIR):
        shutil.rmtree(OUT_DIR)
    shutil.copytree(EXT, OUT_DIR, ignore=shutil.ignore_patterns("__pycache__", "*.map", "*.part"))

    count = 0
    total = 0
    files = []
    for root, dirs, names in os.walk(OUT_DIR):
        dirs[:] = sorted(d for d in dirs if d not in {"__pycache__", "node_modules"})
        for name in sorted(names):
            if name.endswith((".map", ".part")) or name.startswith("."):
                continue
            full = os.path.join(root, name)
            rel = os.path.relpath(full, OUT_DIR).replace(os.sep, "/")
            files.append((full, rel))
            count += 1
            total += os.path.getsize(full)

    if os.path.exists(OUT_ZIP):
        os.remove(OUT_ZIP)
    with zipfile.ZipFile(OUT_ZIP, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as zf:
        for full, rel in files:
            zf.write(full, rel)

    zip_sha = sha256_file(OUT_ZIP)
    with open(OUT_SHA, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(f"{zip_sha}  {OUT_NAME}.zip\n")

    details = {
        "folder": os.path.relpath(OUT_DIR, BASE).replace(os.sep, "/"),
        "zip": os.path.relpath(OUT_ZIP, BASE).replace(os.sep, "/"),
        "zipBytes": os.path.getsize(OUT_ZIP),
        "zipSha256": zip_sha,
        "files": count,
        "folderBytes": total,
        "keyFiles": {name: sha256_file(os.path.join(OUT_DIR, name)) for name in KEY_FILES},
    }
    with open(os.path.join(BASE, "tools", "final_dev_build_manifest.json"), "w", encoding="utf-8") as fh:
        json.dump(details, fh, indent=2)
        fh.write("\n")
    print(json.dumps(details, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
