#!/usr/bin/env python3
"""Generate a lightweight JSON SBOM from a package inventory."""

import argparse
import hashlib
import json
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def load_inventory(path):
    with open(path, encoding="utf-8") as fh:
        return json.load(fh)


def make_sbom(profile, inventory):
    components = []
    # Project itself
    components.append({
        "name": "PornGuard AI",
        "version": "0.14.1",
        "type": "application",
        "licenses": [{"license": {"name": "AGPL-3.0"}}],
        "supplier": {"name": "PornGuard AI project"},
    })
    # Model artifact if present
    model_entry = next((f for f in inventory["files"] if f["path"] == "models/notsosafety-nano.onnx"), None)
    if model_entry:
        components.append({
            "name": "NotSoSafety vision nano",
            "version": "v0.10-preview",
            "type": "machine-learning-model",
            "licenses": [{"license": {"name": "Apache-2.0"}}],
            "purl": "pkg:huggingface/NotSoCompany/notsosafety-vision-nano@2b91a4a71e722fd2029d9a6d06f63022a8750fe5",
            "hashes": [{"alg": "SHA-256", "content": model_entry["sha256"]}],
            "properties": [
                {"name": "revision", "value": "2b91a4a71e722fd2029d9a6d06f63022a8750fe5"},
                {"name": "size", "value": str(model_entry["size"])},
            ],
        })
    # ONNX Runtime files
    for ort_name in ("ort.wasm.min.mjs", "ort-wasm-simd-threaded.mjs", "ort-wasm-simd-threaded.wasm"):
        entry = next((f for f in inventory["files"] if f["path"] == f"vendor/ort/{ort_name}"), None)
        if entry:
            components.append({
                "name": "onnxruntime-web",
                "version": "1.31.1",
                "type": "library",
                "licenses": [{"license": {"name": "MIT"}}],
                "scope": "required",
                "hashes": [{"alg": "SHA-256", "content": entry["sha256"]}],
                "properties": [{"name": "file", "value": entry["path"]}],
            })
    # NotSoSafety license/notice/credits
    for p in ("third_party_licenses/notsosafety/LICENSE", "third_party_licenses/notsosafety/NOTICE", "third_party_licenses/notsosafety/CREDITS.jsonl.gz"):
        entry = next((f for f in inventory["files"] if f["path"] == p), None)
        if entry:
            components.append({
                "name": "NotSoSafety license bundle",
                "version": "v0.10-preview",
                "type": "file",
                "licenses": [{"license": {"name": "Apache-2.0"}}],
                "hashes": [{"alg": "SHA-256", "content": entry["sha256"]}],
                "properties": [{"name": "file", "value": entry["path"]}],
            })
    # Public Suffix List
    entry = next((f for f in inventory["files"] if f["path"] == "vendor/public_suffix_list/LICENSE"), None)
    if entry:
        components.append({
            "name": "Public Suffix List",
            "version": "d55ac0cfb7319178f9a0fa26a12a5d259a553226",
            "type": "file",
            "licenses": [{"license": {"name": "MPL-2.0"}}],
            "hashes": [{"alg": "SHA-256", "content": entry["sha256"]}],
        })
    # License files present
    for lic in ("LICENSE", "THIRD_PARTY_NOTICES.md"):
        entry = next((f for f in inventory["files"] if f["path"] == lic), None)
        if entry:
            components.append({
                "name": lic,
                "type": "file",
                "hashes": [{"alg": "SHA-256", "content": entry["sha256"]}],
            })
    # Python dev dependencies (development only)
    req_path = os.path.join(ROOT, "requirements.txt")
    if os.path.isfile(req_path):
        with open(req_path, encoding="utf-8") as fh:
            for line in fh:
                line = line.strip()
                if not line or line.startswith("#"):
                    continue
                components.append({
                    "name": line,
                    "type": "library",
                    "scope": "optional",
                    "properties": [{"name": "development-only", "value": "true"}],
                })
    # Domain list sources are documented but not individually hashed here beyond package files.
    sbom = {
        "bomFormat": "CycloneDX",
        "specVersion": "1.5",
        "version": 1,
        "metadata": {
            "component": {
                "name": "PornGuard AI",
                "version": "0.14.1",
                "type": "application",
            },
            "properties": [
                {"name": "profile", "value": profile},
                {"name": "package_sha256", "value": inventory["zip_sha256"]},
            ],
        },
        "components": components,
    }
    return sbom


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--profile", required=True)
    parser.add_argument("--inventory", required=True)
    parser.add_argument("--out", required=True)
    args = parser.parse_args()
    inventory = load_inventory(args.inventory)
    sbom = make_sbom(args.profile, inventory)
    with open(args.out, "w", encoding="utf-8", newline="\n") as fh:
        json.dump(sbom, fh, indent=2)
        fh.write("\n")
    print(f"wrote {args.out}")


if __name__ == "__main__":
    raise SystemExit(main())

