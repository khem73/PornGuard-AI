"""Licensing and package-content tests for PornGuard AI.

Run from guardian/:

    python tools/licensing_package_test.py
"""

from __future__ import annotations

import hashlib
import json
import os
import subprocess
import sys
import tempfile
import zipfile

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MODEL_SHA = "286184983a33cbb99c53ca920f6a1d08d28bda6ede994fcd7ce5827993912675"
MODEL_SIZE = 19870256

failed = []
passed = 0


def check(name, ok, detail=""):
    global passed
    if ok:
        passed += 1
        print(f"PASS {name}{' - ' + detail if detail else ''}")
    else:
        failed.append(name)
        print(f"FAIL {name}{' - ' + detail if detail else ''}")


def sha256_file(path):
    digest = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def zip_names(path):
    with zipfile.ZipFile(path) as zf:
        return set(zf.namelist())


def main():
    # Model-free profile must not contain model weights or ONNX Runtime files.
    root = tempfile.mkdtemp(prefix="pg-license-test-")
    out = os.path.join(root, "model-free")
    result = subprocess.run(
        [sys.executable, os.path.join(BASE, "build.py"), "dev", "--out", out],
        cwd=BASE, capture_output=True, text=True, check=False,
    )
    check("model-free dev build exits 0", result.returncode == 0, (result.stderr or result.stdout).strip()[:120])
    ext_out = os.path.join(out, "extension")
    names = []
    for folder, _, files in os.walk(ext_out):
        for name in files:
            names.append(os.path.relpath(os.path.join(folder, name), ext_out).replace(os.sep, "/"))
    check("model-free has no onnx", not any(n.endswith(".onnx") for n in names))
    check("model-free has no wasm", not any(n.endswith(".wasm") for n in names))
    check("model-free has no mjs", not any(n.endswith(".mjs") for n in names))
    check("model-free has no model_nudenet.js", "model_nudenet.js" not in names)
    check("model-free has no model_notsosafety.js", "model_notsosafety.js" not in names)
    check("model-free has AGPL licence", os.path.isfile(os.path.join(ext_out, "LICENSE")))

    # Model-backed candidate profile.
    result = subprocess.run(
        [sys.executable, os.path.join(BASE, "build.py"), "zip", "--profile", "model-backed"],
        cwd=BASE, capture_output=True, text=True, check=False,
    )
    check("model-backed zip exits 0", result.returncode == 0, (result.stderr or result.stdout).strip()[:120])
    zip_path = None
    for name in os.listdir(os.path.join(BASE, "dist")):
        if name.endswith("-model-backed.zip"):
            zip_path = os.path.join(BASE, "dist", name)
    check("model-backed zip exists", zip_path is not None and os.path.isfile(zip_path))
    if zip_path is None:
        return 1
    members = zip_names(zip_path)
    check("zip contains model", "models/notsosafety-nano.onnx" in members)
    check("zip has no nudenet model", not any("nudenet" in n.lower() and n.endswith(".onnx") for n in members))
    check("zip has no nudenet loader", "model_nudenet.js" not in members)
    check("zip has AGPL licence", "LICENSE" in members)
    check("zip has NotSoSafety licence", "third_party_licenses/notsosafety/LICENSE" in members)
    check("zip has NotSoSafety notice", "third_party_licenses/notsosafety/NOTICE" in members)
    check("zip has credits", "third_party_licenses/notsosafety/CREDITS.jsonl.gz" in members)
    check("zip has model provenance", "model_provenance.json" in members)
    check("zip has ORT files", "vendor/ort/ort.wasm.min.mjs" in members)

    # Verify model hash/size inside zip.
    with zipfile.ZipFile(zip_path) as zf:
        data = zf.read("models/notsosafety-nano.onnx")
    model_tmp = os.path.join(root, "model.onnx")
    with open(model_tmp, "wb") as fh:
        fh.write(data)
    check("model hash matches", sha256_file(model_tmp) == MODEL_SHA)
    check("model size matches", os.path.getsize(model_tmp) == MODEL_SIZE)

    # Manifest consistency.
    manifest_path = os.path.join(BASE, "extension", "model_provenance.json")
    if os.path.isfile(manifest_path):
        prov = json.load(open(manifest_path, encoding="utf-8"))
        check("provenance revision correct", prov.get("revision") == "2b91a4a71e722fd2029d9a6d06f63022a8750fe5")
        check("provenance sha correct", prov.get("model", {}).get("sha256") == MODEL_SHA)

    print(f"\nRESULT: {'PASS' if not failed else 'FAIL'} ({passed} PASS, {len(failed)} FAIL)")
    if failed:
        for name in failed:
            print(f" - {name}")
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
PY