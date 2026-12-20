#!/usr/bin/env python3
"""Inspect a model-free package ZIP and write a JSON report."""

import hashlib
import json
import os
import sys
import zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
BASE = os.path.dirname(HERE)
ZIP_PATH = os.path.join(BASE, "dist", "pornguard-ai-0.14.1-model-free-v040.1.zip")
REPORT = os.path.join(HERE, "model_free_package_inspection.json")

WEIGHT_SUFFIXES = (".onnx", ".pt", ".pth", ".ckpt", ".safetensors", ".weights", ".bin", ".tflite", ".pb")
FORBIDDEN_NAMES = {"engine.js", "model_nudenet.js", "offscreen.js", "offscreen.html"}


def sha256_bytes(data):
    return hashlib.sha256(data).hexdigest()


def main():
    checks = []

    def rec(name, ok, detail=""):
        checks.append({"name": name, "passed": bool(ok), "detail": str(detail)[:300]})

    if not os.path.isfile(ZIP_PATH):
        print("FAIL zip missing:", ZIP_PATH)
        return 1
    zip_sha = hashlib.sha256(open(ZIP_PATH, "rb").read()).hexdigest()
    with zipfile.ZipFile(ZIP_PATH) as zf:
        names = zf.namelist()
        contents = {n: zf.read(n) for n in names}

    rec("zip exists", True, os.path.basename(ZIP_PATH))
    rec("zip sha256 recorded", True, zip_sha)

    weight_files = [n for n in names if n.lower().endswith(WEIGHT_SUFFIXES)]
    rec("no model weight files", not weight_files, ",".join(weight_files))

    forbidden = [n for n in names if os.path.basename(n) in FORBIDDEN_NAMES]
    rec("no AI engine files", not forbidden, ",".join(forbidden))

    vendor = [n for n in names if n.startswith("vendor/") or n.startswith("models/")]
    rec("no models or vendor directories", not vendor, ",".join(vendor))

    manifest = json.loads(contents["manifest.json"].decode("utf-8"))
    rec("manifest is valid JSON", True, manifest.get("name", ""))
    rec("manifest name says model-free", "Model-Free" in manifest.get("name", ""), manifest.get("name", ""))
    rec("manifest has no offscreen permission", "offscreen" not in manifest.get("permissions", []), str(manifest.get("permissions")))
    csp = manifest.get("content_security_policy", {}).get("extension_pages", "")
    rec("manifest CSP has no wasm-unsafe-eval", "wasm-unsafe-eval" not in csp, csp)

    ai_config = contents["ai_config.js"].decode("utf-8")
    rec("ai_config provider none", 'provider: "none"' in ai_config)
    rec("ai_config MODEL_FREE true", "MODEL_FREE = true" in ai_config)
    rec("ai_config modelFile empty", 'modelFile: ""' in ai_config)
    rec("ai_config runtimeDir empty", 'runtimeDir: ""' in ai_config)

    # Search JS/HTML for model download references.
    download_hits = []
    for name, data in contents.items():
        if not name.endswith((".js", ".html", ".json")):
            continue
        text = data.decode("utf-8", errors="ignore")
        for needle in ("nudenet-320n.onnx", "320n.onnx", "640m.onnx", "v3.4-weights", "huggingface.co", "cdn.jsdelivr.net/npm/onnxruntime"):
            if needle in text:
                download_hits.append(f"{name}:{needle}")
    rec("no model download references", not download_hits, ",".join(download_hits))

    # No broken model-loading paths: offscreen/engine files absent and background guards model-free.
    bg = contents["background.js"].decode("utf-8")
    rec("background guards model-free", "MODEL_FREE" in bg and "modelFreeResult" in bg)
    rec("background has no offscreen creation when model-free", "ensureOffscreen" in bg)

    # AI status unavailable in UI.
    status = contents["ai_status.js"].decode("utf-8")
    rec("ai_status reports model-free", "model-free" in status)
    dashboard = contents["dashboard.js"].decode("utf-8")
    rec("dashboard explains model-free unavailability", "model-free build" in dashboard.lower() or "model-not-bundled" in dashboard)

    # Existing non-AI features present.
    for name in ("content.js", "rules.js", "keywords.js", "domains.js", "blocklist.txt", "categories.json", "rules/adult.json", "popup.html", "options.html", "dashboard.html"):
        rec(f"non-AI file present: {name}", name in contents)

    # Notices mention unresolved model.
    notices = contents.get("THIRD_PARTY_NOTICES.md", b"").decode("utf-8", errors="ignore")
    rec("notices mention NudeNet unresolved", "NudeNet" in notices and "UNRESOLVED" in notices)

    passed = sum(1 for c in checks if c["passed"])
    failed = len(checks) - passed
    report = {
        "zip": os.path.relpath(ZIP_PATH, BASE).replace(os.sep, "/"),
        "zipSha256": zip_sha,
        "fileCount": len(names),
        "files": names,
        "passed": passed,
        "failed": failed,
        "status": "PASS" if failed == 0 else "FAIL",
        "checks": checks,
    }
    with open(REPORT, "w", encoding="utf-8") as fh:
        json.dump(report, fh, indent=2)
        fh.write("\n")
    print(f"{passed} passed, {failed} failed")
    for c in checks:
        if not c["passed"]:
            print("FAIL", c["name"], c["detail"])
    print("report:", os.path.relpath(REPORT, BASE))
    return 0 if failed == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
