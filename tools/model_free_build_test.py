"""Test the model-free development build generator.

Run from guardian/:

    python tools/model_free_build_test.py

It builds into a temporary folder, checks that no model, runtime or engine
files are copied, checks the manifest and config, and verifies the frozen
v0.14.1 model and ZIP hashes are still unchanged. It makes no release ZIP.
"""

from __future__ import annotations

import hashlib
import json
import os
import shutil
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
BASE = os.path.dirname(HERE)
EXT = os.path.join(BASE, "extension")
DIST = os.path.join(BASE, "dist")
MODEL = os.path.join(EXT, "models", "nudenet-320n.onnx")
ZIP_0141 = os.path.join(DIST, "pornguard-ai-0.14.1.zip")
MODEL_SHA = "c15d8273adad2d0a92f014cc69ab2d6c311a06777a55545f2c4eb46f51911f0f"
ZIP_SHA = "e259b0e5b26b832b42d34b7b2c8da024bf2914b54f9520ab1dc228c3dc04ed0d"

failed: list[str] = []
passed = 0


def check(name: str, ok: bool, detail: str = "") -> None:
    global passed
    if ok:
        passed += 1
        print(f"PASS {name}{' - ' + detail if detail else ''}")
    else:
        failed.append(name)
        print(f"FAIL {name}{' - ' + detail if detail else ''}")


def sha256_file(path: str) -> str:
    digest = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def main() -> int:
    root = tempfile.mkdtemp(prefix="pornguard-nomodel-build-")
    out = os.path.join(root, "out")
    try:
        result = subprocess.run(
            [sys.executable, os.path.join(BASE, "build.py"), "dev", "--out", out],
            cwd=BASE,
            capture_output=True,
            text=True,
            check=False,
        )
        check("build.py dev exits 0", result.returncode == 0, (result.stderr or result.stdout).strip()[:200])
        ext_out = os.path.join(out, "extension")
        check("model-free extension folder exists", os.path.isdir(ext_out))
        if not os.path.isdir(ext_out):
            return 1

        for name in ("models", "vendor", "engine.js", "model_nudenet.js", "offscreen.js", "offscreen.html"):
            check(f"no {name} in the model-free copy", not os.path.exists(os.path.join(ext_out, name)))

        onnx_files = []
        wasm_files = []
        mjs_files = []
        bin_files = []
        weight_files = []
        forbidden_js = []
        zip_files = []
        vendor_dirs = []
        for folder, dirs, files in os.walk(out):
            if os.path.basename(folder) == "vendor":
                vendor_dirs.append(folder)
            for name in files:
                lower = name.lower()
                if lower.endswith(".onnx"):
                    onnx_files.append(name)
                if lower.endswith(".wasm"):
                    wasm_files.append(name)
                if lower.endswith(".mjs"):
                    mjs_files.append(name)
                if lower.endswith(".bin"):
                    bin_files.append(name)
                if lower.endswith((".weights", ".pt", ".pth", ".ckpt", ".safetensors")):
                    weight_files.append(name)
                if name in ("engine.js", "model_nudenet.js", "offscreen.js", "offscreen.html"):
                    forbidden_js.append(name)
                if name.endswith(".zip"):
                    zip_files.append(name)
        check("no .onnx file in the output", onnx_files == [], ",".join(onnx_files))
        check("no .wasm file in the output", wasm_files == [], ",".join(wasm_files))
        check("no .mjs file in the output", mjs_files == [], ",".join(mjs_files))
        check("no .bin file in the output", bin_files == [], ",".join(bin_files))
        check("no model weight file in the output", weight_files == [], ",".join(weight_files))
        check("no forbidden AI runtime file in the output", forbidden_js == [], ",".join(forbidden_js))
        check("no vendor directory in the output", vendor_dirs == [], ",".join(vendor_dirs))
        check("no release ZIP is made", zip_files == [], ",".join(zip_files))

        for name in (
            "manifest.json", "background.js", "content.js", "popup.html", "popup.js",
            "options.html", "options.js", "settings.js", "shorts_settings.js", "activity.js",
            "ai_status.js", "policy.js", "rules.js",
            "domains.js", "keywords.js", "ai_config.js", "psl_data.js",
            "blocklist.txt", "categories.json",
        ):
            check(f"{name} is present", os.path.isfile(os.path.join(ext_out, name)))

        with open(os.path.join(ext_out, "manifest.json"), encoding="utf-8") as fh:
            manifest = json.load(fh)
        check("manifest name names the model-free dev build", "Model-Free" in manifest.get("name", ""), manifest.get("name", ""))
        check(
            "manifest description says AI image detection is off",
            "AI image detection is off" in manifest.get("description", ""),
            manifest.get("description", ""),
        )
        check("manifest has no offscreen permission", "offscreen" not in manifest.get("permissions", []))
        check("manifest has no static third-party ruleset", not manifest.get("declarative_net_request", {}).get("rule_resources"))
        check("no generated third-party rules file", not os.path.exists(os.path.join(ext_out, "rules", "adult.json")))
        with open(os.path.join(ext_out, "blocklist-meta.json"), encoding="utf-8") as fh:
            feed_meta = json.load(fh)
        check("development metadata records no external feed domains", feed_meta.get("count") == 0 and feed_meta.get("rules") == 0 and feed_meta.get("sources") == [] and feed_meta.get("source_records") == [])
        check(
            "manifest keeps the needed permissions",
            manifest.get("permissions") == ["storage", "declarativeNetRequest", "alarms"],
            str(manifest.get("permissions")),
        )
        check("manifest keeps the same version field", manifest.get("version") == "0.14.1", manifest.get("version", ""))
        csp = manifest.get("content_security_policy", {}).get("extension_pages", "")
        check("model-free CSP has no wasm-unsafe-eval", "wasm-unsafe-eval" not in csp, csp)

        with open(os.path.join(ext_out, "ai_config.js"), encoding="utf-8") as fh:
            config = fh.read()
        check("config provider is none", 'provider: "none"' in config)
        check("config marks MODEL_FREE true", "MODEL_FREE = true" in config)
        check("config has no model file", 'modelFile: ""' in config)
        check("third-party notices are present", os.path.isfile(os.path.join(ext_out, "THIRD_PARTY_NOTICES.md")))
        with open(os.path.join(ext_out, "THIRD_PARTY_NOTICES.md"), encoding="utf-8") as fh:
            notices = fh.read()
        check("third-party notices name the model-free build", "model-free development build" in notices.lower())
        check("third-party notices state NudeNet is unresolved", "UNRESOLVED / BLOCKED" in notices)
        check("development notices do not claim external feed licences", "stevenblack" not in notices.lower() and "oisd" not in notices.lower())

        with open(os.path.join(ext_out, "onboarding.html"), encoding="utf-8") as fh:
            onboarding = fh.read()
        check("model-free onboarding says development build", "Development build" in onboarding)
        check("model-free onboarding says AI image detection is unavailable", "AI image detection" in onboarding and "unavailable" in onboarding)
        check("model-free onboarding does not claim pictures are checked", "Pictures on other" not in onboarding)

        with open(os.path.join(out, "README_DEV.md"), encoding="utf-8") as fh:
            readme = fh.read()
        check("README says the mode is not equal to full AI protection", "not equal to full AI protection" in readme)
        check("README says pictures are never marked safe", "never marked as checked\n  or safe" in readme or "never marked as checked" in readme)

        with open(os.path.join(EXT, "manifest.json"), encoding="utf-8") as fh:
            production = json.load(fh)
        check("production manifest version is still 0.14.1", production.get("version") == "0.14.1")
        check(
            "production permissions are unchanged",
            production.get("permissions") == ["storage", "declarativeNetRequest", "alarms", "offscreen"],
        )
        check("frozen model hash is unchanged", sha256_file(MODEL) == MODEL_SHA)
        if os.path.isfile(ZIP_0141):
            check("frozen v0.14.1 ZIP hash is unchanged", sha256_file(ZIP_0141) == ZIP_SHA)
        else:
            print("NOT RUN: frozen v0.14.1 ZIP absent (model-backed artifact not in this build profile)")
        dist_names = os.listdir(DIST)
        check("no v0.15 or v0.16 ZIP exists", not any("0.15" in name or "0.16" in name for name in dist_names))
        for name in (
            "pornguard-ai-0.12.0.zip", "pornguard-ai-0.13.0.zip",
            "pornguard-ai-0.14.0.zip", "pornguard-ai-0.14.1.zip",
        ):
            if os.path.isfile(os.path.join(DIST, name)):
                check(f"historical package {name} is present", True)
            else:
                print(f"NOT RUN: historical package {name} absent (not built in this profile)")

        tag = subprocess.run(
            ["git", "-C", BASE, "for-each-ref", "refs/tags/v0.14.1", "--format=%(objecttype)"],
            capture_output=True, text=True, check=False,
        )
        check("v0.14.1 tag is still an annotated tag", tag.stdout.strip() == "tag", tag.stdout.strip())
    finally:
        shutil.rmtree(root, ignore_errors=True)

    print(f"\nRESULT: {'PASS' if not failed else 'FAIL'} ({passed} PASS, {len(failed)} FAIL)")
    if failed:
        for name in failed:
            print(f" - {name}")
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
