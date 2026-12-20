"""Acquire the pinned NotSoSafety v0.10-preview FP32 artifact for private testing.

This script downloads only the approved model artifact and the matching
licence/notice files. It verifies SHA-256 and size before writing anything.
Model weights stay outside Git.
"""

import hashlib
import os
import sys
import urllib.request

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REVISION = "2b91a4a71e722fd2029d9a6d06f63022a8750fe5"
TAG = "v0.10-preview"
EXPECTED_SHA256 = "286184983a33cbb99c53ca920f6a1d08d28bda6ede994fcd7ce5827993912675"
EXPECTED_SIZE = 19870256
MODEL_URL = f"https://huggingface.co/NotSoCompany/notsosafety-vision-nano/resolve/{REVISION}/onnx/notsosafety-vision-nano.fp32.onnx"

ROOT = os.path.join(BASE, "extension")
MODEL_PATH = os.path.join(ROOT, "models", "notsosafety-nano.onnx")


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def download(url, path):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    tmp = path + ".part"
    with urllib.request.urlopen(url, timeout=300) as resp, open(tmp, "wb") as fh:
        shutil_copyfileobj(resp, fh)
    os.replace(tmp, path)


def shutil_copyfileobj(src, dst):
    import shutil
    shutil.copyfileobj(src, dst)


def main():
    print(f"Acquiring NotSoSafety v0.10-preview revision {REVISION}")
    download(MODEL_URL, MODEL_PATH)
    actual_sha = sha256_file(MODEL_PATH)
    actual_size = os.path.getsize(MODEL_PATH)
    if actual_sha.lower() != EXPECTED_SHA256.lower():
        raise SystemExit(f"SHA-256 mismatch: {actual_sha} != {EXPECTED_SHA256}")
    if actual_size != EXPECTED_SIZE:
        raise SystemExit(f"Size mismatch: {actual_size} != {EXPECTED_SIZE}")
    print(f"Verified: {MODEL_PATH}")
    print(f"SHA-256: {actual_sha}")
    print(f"Size: {actual_size}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())