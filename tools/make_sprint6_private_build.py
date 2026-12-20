#!/usr/bin/env python3
"""Build the Sprint 6 private model-backed owner-preview package.

Never touches the previous V040.3 owner-preview ZIP or any release ZIP.
Output:
  dist/pornguard-ai-sprint6-private-owner-preview/
  dist/pornguard-ai-sprint6-private-owner-preview.zip
  dist/pornguard-ai-sprint6-private-owner-preview.zip.sha256
  tools/sprint6_build_manifest.json
"""

from __future__ import annotations

import hashlib
import json
import os
import shutil
import subprocess
import sys
import time
import zipfile

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EXT = os.path.join(BASE, "extension")
DIST = os.path.join(BASE, "dist")
OUT_NAME = "pornguard-ai-sprint6-private-owner-preview"
OUT_DIR = os.path.join(DIST, OUT_NAME)
OUT_ZIP = os.path.join(DIST, OUT_NAME + ".zip")
OUT_SHA = os.path.join(DIST, OUT_NAME + ".zip.sha256")
LABEL_NAME = "PRIVATE_OWNER_PREVIEW_ONLY.txt"
LABEL_TEXT = (
    "PRIVATE DEVELOPMENT / OWNER PREVIEW ONLY \u2014 NOT FOR REDISTRIBUTION\n"
    "This package contains the NudeNet model. Model redistribution rights and\n"
    "training-data provenance are unresolved. Do not publish, share or submit\n"
    "this package to any store.\n"
)
EXPECTED_MODEL_SHA = "c15d8273adad2d0a92f014cc69ab2d6c311a06777a55545f2c4eb46f51911f0f"
PREVIOUS_V0403_ZIP = os.path.join(DIST, "pornguard-ai-v031-dev.zip")
PREVIOUS_V0403_SHA = "0bf40c6afba769f7900eee7ca7691a9b16ae227e2e06f6e7c464513db0d6a13d"
KEY_FILES = [
    "manifest.json",
    "background.js",
    "content.js",
    "dashboard.html",
    "dashboard.js",
    "offscreen.js",
    "activity.js",
    "ai_status.js",
    "ai_config.js",
    "provider_factory.js",
    "signed_update.js",
    "models/nudenet-320n.onnx",
    "vendor/ort/ort.wasm.min.mjs",
    "vendor/ort/ort-wasm-simd-threaded.mjs",
    "vendor/ort/ort-wasm-simd-threaded.wasm",
]


def sha256_file(path: str) -> str:
    digest = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def main() -> int:
    if not os.path.isdir(EXT):
        print("FAIL extension folder missing")
        return 1
    prev_before = sha256_file(PREVIOUS_V0403_ZIP) if os.path.isfile(PREVIOUS_V0403_ZIP) else ""
    if prev_before != PREVIOUS_V0403_SHA:
        print("WARN previous V040.3 ZIP missing or changed before build:", prev_before)

    model_path = os.path.join(EXT, "models", "nudenet-320n.onnx")
    model_sha = sha256_file(model_path) if os.path.isfile(model_path) else ""
    if model_sha != EXPECTED_MODEL_SHA:
        print("FAIL model SHA-256 mismatch:", model_sha)
        return 1

    if os.path.isdir(OUT_DIR):
        shutil.rmtree(OUT_DIR)
    shutil.copytree(EXT, OUT_DIR, ignore=shutil.ignore_patterns("__pycache__", "*.map", "*.part"))
    with open(os.path.join(OUT_DIR, LABEL_NAME), "w", encoding="utf-8", newline="\n") as fh:
        fh.write(LABEL_TEXT)

    files = []
    total = 0
    for root, dirs, names in os.walk(OUT_DIR):
        dirs[:] = sorted(d for d in dirs if d not in {"__pycache__", "node_modules"})
        for name in sorted(names):
            if name.endswith((".map", ".part")) or name.startswith("."):
                continue
            full = os.path.join(root, name)
            rel = os.path.relpath(full, OUT_DIR).replace(os.sep, "/")
            files.append((full, rel))
            total += os.path.getsize(full)

    if os.path.exists(OUT_ZIP):
        os.remove(OUT_ZIP)
    with zipfile.ZipFile(OUT_ZIP, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as zf:
        for full, rel in files:
            zf.write(full, rel)

    zip_sha = sha256_file(OUT_ZIP)
    with open(OUT_SHA, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(f"{zip_sha}  {OUT_NAME}.zip\n")

    branch = subprocess.run(["git", "-C", BASE, "branch", "--show-current"], capture_output=True, text=True).stdout.strip()
    commit = subprocess.run(["git", "-C", BASE, "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip()
    details = {
        "label": "PRIVATE DEVELOPMENT / OWNER PREVIEW ONLY \u2014 NOT FOR REDISTRIBUTION",
        "builtAt": time.strftime("%Y-%m-%d %H:%M:%S %z"),
        "branch": branch,
        "commit": commit,
        "folder": os.path.relpath(OUT_DIR, BASE).replace(os.sep, "/"),
        "zip": os.path.relpath(OUT_ZIP, BASE).replace(os.sep, "/"),
        "zipBytes": os.path.getsize(OUT_ZIP),
        "zipSha256": zip_sha,
        "files": len(files),
        "folderBytes": total,
        "modelSha256": model_sha,
        "manifestSha256": sha256_file(os.path.join(OUT_DIR, "manifest.json")),
        "previousV0403ZipPreserved": os.path.isfile(PREVIOUS_V0403_ZIP) and sha256_file(PREVIOUS_V0403_ZIP) == PREVIOUS_V0403_SHA,
        "keyFiles": {name: sha256_file(os.path.join(OUT_DIR, name)) for name in KEY_FILES},
        "inventory": [{"path": rel, "bytes": os.path.getsize(full), "sha256": sha256_file(full)} for full, rel in sorted(files, key=lambda item: item[1])],
    }
    with open(os.path.join(BASE, "tools", "sprint6_build_manifest.json"), "w", encoding="utf-8", newline="\n") as fh:
        json.dump(details, fh, indent=2)
        fh.write("\n")
    print(json.dumps({k: v for k, v in details.items() if k not in ("inventory", "keyFiles")}, indent=2))
    print("inventory files:", len(details["inventory"]))
    return 0


if __name__ == "__main__":
    sys.exit(main())
