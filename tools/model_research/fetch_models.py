"""Download the pinned candidate ONNX files for LOCAL RESEARCH ONLY.

This script is the only research file that uses the network, and only when you
run it explicitly. It downloads the exact pinned revisions from catalog.json
into a folder outside the guardian/ Git repository, checks the byte size and
SHA-256 against the catalog, and refuses any other destination.

Local research use is supported by the declared MIT (OwenElliott) and declared
Apache-2.0 (Marqo export) terms. Redistribution approval is a separate decision
and is NOT granted by this script.

    python tools/model_research/fetch_models.py --dest C:/Temp/pg-model-weights
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import sys
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
TOOLS = os.path.dirname(HERE)
EVAL = os.path.join(TOOLS, "eval")
for path in (HERE, EVAL):
    if path not in sys.path:
        sys.path.insert(0, path)

import dataset  # noqa: E402

LOCAL_NAMES = {"owen-xs": "owen-xs.onnx", "marqo-384": "marqo-384.onnx"}


def sha256_file(path: str) -> str:
    digest = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def download(url: str, target: str) -> None:
    request = urllib.request.Request(url, headers={"User-Agent": "PornGuard-model-research/1"})
    part = target + ".part"
    with urllib.request.urlopen(request, timeout=180) as response, open(part, "wb") as fh:
        while True:
            chunk = response.read(1024 * 256)
            if not chunk:
                break
            fh.write(chunk)
    os.replace(part, target)


def main() -> int:
    parser = argparse.ArgumentParser(description="Download pinned research ONNX files outside the repository")
    parser.add_argument("--dest", required=True, help="Folder outside guardian/ for downloaded weights")
    parser.add_argument("--models", nargs="*", default=["owen-xs", "marqo-384"])
    args = parser.parse_args()

    dest = dataset.require_outside_repo(args.dest)
    os.makedirs(dest, exist_ok=True)
    with open(os.path.join(HERE, "catalog.json"), encoding="utf-8") as fh:
        catalog = json.load(fh)
    by_id = {item["id"]: item for item in catalog["candidates"]}
    failures = 0
    for model_id in args.models:
        if model_id not in by_id:
            print(f"FAIL unknown model id: {model_id}")
            failures += 1
            continue
        entry = by_id[model_id]
        target = os.path.join(dest, LOCAL_NAMES[model_id])
        if os.path.isfile(target):
            size_ok = os.path.getsize(target) == entry["bytes"]
            hash_ok = sha256_file(target) == entry["sha256"]
            if size_ok and hash_ok:
                print(f"OK already present and verified: {model_id} ({entry['bytes']} bytes)")
                continue
            print(f"FAIL existing file does not match catalog: {model_id}; remove it and retry")
            failures += 1
            continue
        print(f"Downloading {model_id} revision {entry['source_revision']} ...", flush=True)
        download(entry["source_url"], target)
        size = os.path.getsize(target)
        digest = sha256_file(target)
        if size != entry["bytes"] or digest != entry["sha256"]:
            os.remove(target)
            print(f"FAIL verification failed for {model_id}: size={size} sha256={digest}")
            failures += 1
            continue
        print(f"OK {model_id}: {size} bytes sha256={digest}")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
