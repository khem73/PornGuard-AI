#!/usr/bin/env python3
import hashlib, json, os, sys, zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
BASE = os.path.dirname(HERE)
ZIP_PATH = os.path.join(BASE, "dist", "pornguard-ai-0.15.0-model-free-public-beta.zip")
REPORT = os.path.join(HERE, "model_free_package_inspection_v0402.json")

WEIGHT_SUFFIXES = (".onnx", ".pt", ".pth", ".ckpt", ".safetensors", ".weights", ".bin", ".tflite", ".pb", ".wasm", ".mjs")
FORBIDDEN_NAMES = {"engine.js", "model_nudenet.js", "offscreen.js", "offscreen.html"}


def main():
    checks = []
    def rec(name, ok, detail=""):
        checks.append({"name": name, "passed": bool(ok), "detail": str(detail)[:300]})

    zip_sha = hashlib.sha256(open(ZIP_PATH, "rb").read()).hexdigest()
    with zipfile.ZipFile(ZIP_PATH) as zf:
        names = zf.namelist()
        contents = {n: zf.read(n) for n in names}

    rec("zip exists", True, os.path.basename(ZIP_PATH))
    weight_files = [n for n in names if n.lower().endswith(WEIGHT_SUFFIXES)]
    rec("no model/runtime files", not weight_files, ",".join(weight_files))
    forbidden = [n for n in names if os.path.basename(n) in FORBIDDEN_NAMES]
    rec("no AI engine files", not forbidden, ",".join(forbidden))
    vendor = [n for n in names if n.startswith("models/") or n.startswith("vendor/ort/")]
    rec("no models or ort runtime dirs", not vendor, ",".join(vendor))

    manifest = json.loads(contents["manifest.json"].decode("utf-8"))
    rec("manifest name is model-free beta", "Model-Free" in manifest.get("name", "") and "Public Beta" in manifest.get("name", ""), manifest.get("name"))
    rec("manifest version is 0.15.0", manifest.get("version") == "0.15.0", manifest.get("version"))
    rec("manifest description mentions site/URL only", "AI image" in manifest.get("description", "") or "URL keywords" in manifest.get("description", ""), manifest.get("description"))
    rec("no offscreen permission", "offscreen" not in manifest.get("permissions", []), str(manifest.get("permissions")))
    csp = manifest.get("content_security_policy", {}).get("extension_pages", "")
    rec("no wasm-unsafe-eval", "wasm-unsafe-eval" not in csp, csp)

    ai_config = contents["ai_config.js"].decode("utf-8")
    rec("ai_config provider none", 'provider: "none"' in ai_config)
    rec("ai_config MODEL_FREE true", "MODEL_FREE = true" in ai_config)

    download_hits = []
    for name, data in contents.items():
        if not name.endswith((".js", ".html", ".json")):
            continue
        text = data.decode("utf-8", errors="ignore")
        for needle in ("nudenet-320n.onnx", "320n.onnx", "640m.onnx", "v3.4-weights", "huggingface.co", "cdn.jsdelivr.net/npm/onnxruntime", "ort-wasm"):
            if needle in text:
                download_hits.append(f"{name}:{needle}")
    rec("no model download references", not download_hits, ",".join(download_hits))

    bg = contents["background.js"].decode("utf-8")
    rec("background guards model-free", "MODEL_FREE" in bg and "modelFreeResult" in bg)

    for name in ("content.js", "rules.js", "keywords.js", "domains.js", "blocklist.txt", "categories.json", "rules/adult.json", "popup.html", "options.html", "dashboard.html", "THIRD_PARTY_NOTICES.md", "LICENSE"):
        rec(f"file present: {name}", name in contents)

    notices = contents.get("THIRD_PARTY_NOTICES.md", b"").decode("utf-8", errors="ignore")
    rec("notices mention NudeNet unresolved", "NudeNet" in notices and "UNRESOLVED" in notices)

    passed = sum(1 for c in checks if c["passed"])
    failed = len(checks) - passed
    report = {"zip": os.path.relpath(ZIP_PATH, BASE).replace(os.sep, "/"), "zipSha256": zip_sha, "fileCount": len(names), "passed": passed, "failed": failed, "status": "PASS" if failed == 0 else "FAIL", "checks": checks}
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
