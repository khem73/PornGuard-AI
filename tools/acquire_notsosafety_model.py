"""Acquire the pinned NotSoSafety v0.10-preview FP32 artifact and its notices.

This script downloads the approved model artifact plus the publisher's LICENSE,
NOTICE and CREDITS.jsonl.gz from the same immutable revision. It verifies the
model SHA-256 and exact file size before replacing any verified file. Model
weights stay outside Git.
"""

from __future__ import annotations

import hashlib
import json
import os
import shutil
import sys
import tempfile
import urllib.request

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REVISION = "2b91a4a71e722fd2029d9a6d06f63022a8750fe5"
REPOSITORY = "NotSoCompany/notsosafety-vision-nano"
RELEASE = "v0.10-preview"
EXPECTED_MODEL_SHA256 = "286184983a33cbb99c53ca920f6a1d08d28bda6ede994fcd7ce5827993912675"
EXPECTED_MODEL_SIZE = 19870256

ROOT = os.path.join(BASE, "extension")
MODEL_PATH = os.path.join(ROOT, "models", "notsosafety-nano.onnx")
NOTICE_DIR = os.path.join(ROOT, "third_party_licenses", "notsosafety")
PROVENANCE_PATH = os.path.join(ROOT, "model_provenance.json")

FILES = {
    "model": {
        "url": f"https://huggingface.co/{REPOSITORY}/resolve/{REVISION}/onnx/notsosafety-vision-nano.fp32.onnx",
        "path": MODEL_PATH,
        "expected_sha256": EXPECTED_MODEL_SHA256,
        "expected_size": EXPECTED_MODEL_SIZE,
    },
    "license": {
        "url": f"https://huggingface.co/{REPOSITORY}/resolve/{REVISION}/LICENSE",
        "path": os.path.join(NOTICE_DIR, "LICENSE"),
    },
    "notice": {
        "url": f"https://huggingface.co/{REPOSITORY}/resolve/{REVISION}/NOTICE",
        "path": os.path.join(NOTICE_DIR, "NOTICE"),
    },
    "credits": {
        "url": f"https://huggingface.co/{REPOSITORY}/resolve/{REVISION}/CREDITS.jsonl.gz",
        "path": os.path.join(NOTICE_DIR, "CREDITS.jsonl.gz"),
    },
}


def sha256_file(path: str) -> str:
    digest = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def download_verified(url: str, path: str, expected_sha256: str | None = None, expected_size: int | None = None) -> dict:
    os.makedirs(os.path.dirname(path), exist_ok=True)
    fd, tmp = tempfile.mkstemp(prefix=".part-", dir=os.path.dirname(path))
    os.close(fd)
    try:
        with urllib.request.urlopen(url, timeout=300) as resp, open(tmp, "wb") as fh:
            shutil.copyfileobj(resp, fh)
        actual_size = os.path.getsize(tmp)
        actual_sha = sha256_file(tmp)
        if actual_size <= 0:
            raise RuntimeError(f"downloaded file is empty: {url}")
        if expected_size is not None and actual_size != expected_size:
            raise RuntimeError(f"size mismatch for {url}: {actual_size} != {expected_size}")
        if expected_sha256 is not None and actual_sha.lower() != expected_sha256.lower():
            raise RuntimeError(f"SHA-256 mismatch for {url}: {actual_sha} != {expected_sha256}")
        # Do not overwrite a verified file with an unverified download.
        os.replace(tmp, path)
        return {"path": path, "sha256": actual_sha, "size": actual_size}
    finally:
        if os.path.exists(tmp):
            os.remove(tmp)


def main() -> int:
    print(f"Acquiring NotSoSafety {RELEASE} revision {REVISION}")
    results = {}
    for name, spec in FILES.items():
        print(f"  fetch {name}: {spec['url']}")
        result = download_verified(
            spec["url"],
            spec["path"],
            spec.get("expected_sha256"),
            spec.get("expected_size"),
        )
        results[name] = {
            "url": spec["url"],
            "path": os.path.relpath(spec["path"], BASE).replace(os.sep, "/"),
            "sha256": result["sha256"],
            "size": result["size"],
        }
        print(f"    verified: {result['sha256']} ({result['size']} bytes)")

    provenance = {
        "publisher": "NotSoCompany",
        "repository": REPOSITORY,
        "release": RELEASE,
        "revision": REVISION,
        "model": {
            "id": "notsosafety-nano",
            "version": "v0.10-preview",
            "trainingRun": "s1-v5.1-nano",
            "license": "Apache-2.0",
            "artifactPath": "onnx/notsosafety-vision-nano.fp32.onnx",
            "localPath": "extension/models/notsosafety-nano.onnx",
            "sha256": results["model"]["sha256"],
            "size": results["model"]["size"],
        },
        "notices": {
            "license": results["license"],
            "notice": results["notice"],
            "credits": results["credits"],
        },
    }
    with open(PROVENANCE_PATH, "w", encoding="utf-8", newline="\n") as fh:
        json.dump(provenance, fh, indent=2)
        fh.write("\n")
    print(f"  wrote {os.path.relpath(PROVENANCE_PATH, BASE)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
EOF