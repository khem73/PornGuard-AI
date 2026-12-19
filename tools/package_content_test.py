#!/usr/bin/env python3
"""Automated package-content verification for PornGuard AI V031 distributables."""
import os
import sys
import zipfile
import hashlib

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
HARDENED_ZIP = os.path.join(ROOT, "dist", "pornguard-ai-v031-hardened.zip")
MODEL_FREE_DIR = os.path.join(ROOT, "dev", "v031-hardened")

REQUIRED_HARDENED = [
    "manifest.json",
    "THIRD_PARTY_NOTICES.md",
    "LICENSE",
    "models/nudenet-320n.onnx",
    "vendor/ort/ort.wasm.min.mjs",
    "vendor/ort/ort-wasm-simd-threaded.mjs",
    "vendor/ort/ort-wasm-simd-threaded.wasm",
    "vendor/public_suffix_list/LICENSE",
    "third_party_licenses/onnxruntime-LICENSE.txt",
    "third_party_licenses/onnxruntime-ThirdPartyNotices.txt",
]
MODEL_FREE_FORBIDDEN = [
    "models/nudenet-320n.onnx",
    "vendor/ort/ort.wasm.min.mjs",
    "vendor/ort/ort-wasm-simd-threaded.wasm",
]
MODEL_FREE_REQUIRED = [
    "manifest.json",
    "THIRD_PARTY_NOTICES.md",
    "LICENSE",
]


def check_hardened():
    failures = []
    if not os.path.exists(HARDENED_ZIP):
        return ["hardened zip missing"]
    with zipfile.ZipFile(HARDENED_ZIP) as z:
        names = set(z.namelist())
        for req in REQUIRED_HARDENED:
            if req not in names:
                failures.append("hardened missing: " + req)
        if "THIRD_PARTY_NOTICES.md" in names:
            txt = z.read("THIRD_PARTY_NOTICES.md").decode("utf-8", "replace")
            for kw in ["NudeNet", "ONNX Runtime", "AGPL-3.0", "UNRESOLVED"]:
                if kw not in txt:
                    failures.append("hardened notices missing keyword: " + kw)
        if "models/nudenet-320n.onnx" in names:
            data = z.read("models/nudenet-320n.onnx")
            h = hashlib.sha256(data).hexdigest()
            if h != "c15d8273adad2d0a92f014cc69ab2d6c311a06777a55545f2c4eb46f51911f0f":
                failures.append("hardened model hash mismatch: " + h)
    return failures


def check_model_free():
    failures = []
    ext = os.path.join(MODEL_FREE_DIR, "extension")
    if not os.path.isdir(ext):
        return ["model-free extension dir missing"]
    for req in MODEL_FREE_REQUIRED:
        if not os.path.exists(os.path.join(ext, req)):
            failures.append("model-free missing: " + req)
    for forb in MODEL_FREE_FORBIDDEN:
        if os.path.exists(os.path.join(ext, forb)):
            failures.append("model-free accidentally includes: " + forb)
    for root, _, files in os.walk(ext):
        for fn in files:
            if fn.endswith(".onnx") or fn.endswith(".wasm"):
                failures.append("model-free contains forbidden binary: " + os.path.join(root, fn))
    tpl = os.path.join(ext, "third_party_licenses")
    if not os.path.isdir(tpl):
        failures.append("model-free missing third_party_licenses dir")
    return failures


def main():
    failures = []
    failures += ["[hardened] " + x for x in check_hardened()]
    failures += ["[model-free] " + x for x in check_model_free()]
    if failures:
        print("PACKAGE CONTENT TEST: FAIL")
        for f in failures:
            print(" -", f)
        return 1
    print("PACKAGE CONTENT TEST: PASS")
    print("  hardened zip: all required notices, model hash, and runtime files present")
    print("  model-free: no model weights or runtime assets; required notices present")
    return 0


if __name__ == "__main__":
    sys.exit(main())
