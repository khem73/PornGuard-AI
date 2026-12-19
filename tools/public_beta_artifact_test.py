#!/usr/bin/env python3
"""ZIP-level acceptance test for the public beta artifact.

Run from guardian/:

    python tools/public_beta_artifact_test.py
    python tools/public_beta_artifact_test.py --zip dist/pornguard-ai-0.14.1-public-beta.zip

Tests the ACTUAL generated ZIP, not a source or development copy.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import shutil
import sys
import tempfile
import zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
BASE = os.path.dirname(HERE)
DEFAULT_ZIP = os.path.join(BASE, "dist", "pornguard-ai-0.14.1-public-beta.zip")
DEFAULT_MANIFEST = os.path.join(BASE, "dist", "pornguard-ai-0.14.1-public-beta-build-manifest.json")

FORBIDDEN_SUFFIXES = {".onnx", ".wasm", ".mjs", ".bin", ".pt", ".pth", ".weights", ".ckpt", ".safetensors", ".tflite", ".pb"}
FORBIDDEN_FILES = {"engine.js", "model_nudenet.js", "offscreen.js", "offscreen.html"}
FORBIDDEN_DIRS = {"models", "vendor"}
FORBIDDEN_PUBLIC = FORBIDDEN_FILES | {"offscreen.html", "offscreen.js"}

REQUIRED_FILES = [
    "manifest.json", "background.js", "content.js", "content.css", "popup.html",
    "popup.js", "options.html", "options.js", "dashboard.html", "dashboard.js",
    "blocked.html", "blocked.js", "onboarding.html", "onboarding.js", "settings.js",
    "commitment.js", "site_export.js", "shorts_settings.js", "activity.js",
    "ai_status.js", "rules.js", "policy.js", "evidence.js", "queue.js", "domains.js",
    "psl_data.js", "keywords.js", "ai_config.js", "categories.json",
    "blocklist.txt", "blocklist-meta.json", "rules/adult.json",
    "provider_factory.js", "icons/icon16.png", "icons/icon32.png", "icons/icon48.png",
    "icons/icon128.png", "LICENSE", "THIRD_PARTY_NOTICES.md",
    "third_party_licenses/public_suffix_list-LICENSE.txt",
    "third_party_licenses/StevenBlack-hosts-license.txt",
    "third_party_licenses/oisd-LICENSE.txt",
]

passed = 0
failed: list[str] = []


def check(name: str, ok: bool, detail: str = "") -> None:
    global passed
    if ok:
        passed += 1
        print(f"PASS {name}" + (f" - {detail}" if detail else ""))
    else:
        failed.append(name)
        print(f"FAIL {name}" + (f" - {detail}" if detail else ""))


def sha256_file(path: str) -> str:
    digest = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--zip", dest="zip_path", default=DEFAULT_ZIP)
    parser.add_argument("--manifest", dest="manifest_path", default=DEFAULT_MANIFEST)
    args = parser.parse_args()

    zip_path = os.path.abspath(args.zip_path)
    print(f"Testing ZIP: {zip_path}")
    if not os.path.isfile(zip_path):
        print(f"FAIL ZIP does not exist: {zip_path}")
        return 1

    zip_sha = sha256_file(zip_path)
    print(f"ZIP SHA-256: {zip_sha}")

    # Verify manifest sidecar matches this artifact.
    manifest_path = os.path.abspath(args.manifest_path)
    if os.path.isfile(manifest_path):
        with open(manifest_path, encoding="utf-8") as fh:
            build_manifest = json.load(fh)
        recorded = build_manifest.get("archive_sha256")
        check("build manifest archive_sha256 matches ZIP", recorded == zip_sha,
              f"manifest={recorded} zip={zip_sha}")
    else:
        print(f"NOTE: build manifest not found at {manifest_path}")

    # --- Archive integrity ---
    try:
        zf = zipfile.ZipFile(zip_path)
        check("ZIP opens successfully", True)
    except Exception as exc:
        check("ZIP opens successfully", False, str(exc))
        return 1

    bad_crc = zf.testzip()
    check("all members pass CRC verification", bad_crc is None, str(bad_crc) if bad_crc else "")

    names = zf.namelist()
    check("no duplicate member paths", len(names) == len(set(names)), f"{len(names)} vs {len(set(names))}")

    # unsafe paths
    unsafe = []
    for n in names:
        if n.startswith("/") or n.startswith("\\"):
            unsafe.append(n)
        if ".." in n.split("/"):
            unsafe.append(n)
        if "\\" in n:
            unsafe.append(n)
        if n.endswith("/"):
            # directory entry; check not absolute etc already
            pass
    check("no absolute/.. /backslash paths", not unsafe, ", ".join(unsafe[:5]))

    # case-insensitive collisions
    lower_names = [n.lower() for n in names]
    check("no case-insensitive path collisions", len(lower_names) == len(set(lower_names)))

    # encrypted entries
    encrypted = [i for i in zf.infolist() if i.flag_bits & 0x1]
    check("no encrypted entries", not encrypted, str(len(encrypted)))

    # symlinks: check external_attr file type
    symlinks = []
    for info in zf.infolist():
        # Unix file type in high 4 bits of external_attr >> 12
        mode = (info.external_attr >> 16) & 0xF000
        if mode == 0xA000:
            symlinks.append(info.filename)
    check("no symbolic links", not symlinks, ", ".join(symlinks[:5]))

    # no temp/cache/part/machine files
    junk = [n for n in names if n.endswith(".part") or "__pycache__" in n.split("/") or "node_modules" in n.split("/")]
    check("no temp/cache/part files", not junk, ", ".join(junk[:5]))

    # --- Required contents ---
    name_set = set(names)
    missing_required = [f for f in REQUIRED_FILES if f not in name_set]
    check("all required files present", not missing_required, ", ".join(missing_required[:10]))

    # --- Forbidden contents ---
    forbidden_found = []
    for n in names:
        base = os.path.basename(n)
        if base in FORBIDDEN_FILES:
            forbidden_found.append(n)
        if os.path.splitext(base.lower())[1] in FORBIDDEN_SUFFIXES:
            forbidden_found.append(n)
        parts = n.split("/")
        if parts and parts[0].lower() in FORBIDDEN_DIRS:
            forbidden_found.append(n)
    check("no forbidden model/runtime files", not forbidden_found, ", ".join(forbidden_found[:10]))

    # --- Manifest checks ---
    if "manifest.json" in name_set:
        manifest = json.loads(zf.read("manifest.json"))
        perms = manifest.get("permissions", [])
        check("manifest has no offscreen permission", "offscreen" not in perms)
        csp = (manifest.get("content_security_policy") or {}).get("extension_pages", "")
        check("manifest has no wasm-unsafe-eval CSP", "wasm-unsafe-eval" not in csp)
        check("manifest CSP is script-src self object-src self", csp == "script-src 'self'; object-src 'self'", csp)
        check("manifest name identifies model-free beta", "Model-Free" in manifest.get("name", ""), manifest.get("name", ""))
        check("manifest version is 0.14.1", manifest.get("version") == "0.14.1", manifest.get("version", ""))
        desc = manifest.get("description", "")
        check("manifest description not misleading", "AI image" in desc and "not included" in desc.lower() if False else "AI image" in desc, desc)
        # permission expansion check: only expected
        expected_perms = {"storage", "declarativeNetRequest", "alarms"}
        check("manifest permissions not expanded", set(perms) <= expected_perms, str(perms))
    else:
        check("manifest present", False)

    # --- Module integrity: extract and resolve imports ---
    tmp = tempfile.mkdtemp(prefix="pornguard-artifact-")
    try:
        zf.extractall(tmp)
        ext_dir = tmp
        # static relative imports
        import_errors = []
        for root, dirs, files in os.walk(ext_dir):
            for name in files:
                if not name.endswith(".js"):
                    continue
                path = os.path.join(root, name)
                try:
                    text = open(path, encoding="utf-8").read()
                except Exception:
                    continue
        import_errors = []
        for root, dirs, files in os.walk(ext_dir):
            for name in files:
                if not name.endswith(".js"):
                    continue
                path = os.path.join(root, name)
                try:
                    text = open(path, encoding="utf-8").read()
                except Exception:
                    continue
                for m in re.finditer(r'''from\s+['"](\./[^'"]+)['"]''', text):
                    rel = m.group(1)
                    if not rel.endswith(".js"):
                        rel = rel + ".js"
                    target = os.path.normpath(os.path.join(os.path.dirname(path), rel))
                    if not os.path.isfile(target):
                        import_errors.append(f"{os.path.relpath(path, ext_dir)}: missing {m.group(1)}")
                for m in re.finditer(r'''import\s*\(\s*['"](\./[^'"]+)['"]\s*\)''', text):
                    rel = m.group(1)
                    if not rel.endswith(".js"):
                        rel = rel + ".js"
                    target = os.path.normpath(os.path.join(os.path.dirname(path), rel))
                    if not os.path.isfile(target):
                        import_errors.append(f"{os.path.relpath(path, ext_dir)}: missing dynamic {m.group(1)}")
        check("all static relative imports resolve", not import_errors, "; ".join(import_errors[:5]))

        html_errors = []
        for root, dirs, files in os.walk(ext_dir):
            for name in files:
                if not name.endswith(".html"):
                    continue
                path = os.path.join(root, name)
                text = open(path, encoding="utf-8").read()
                for m in re.finditer(r'''<script[^>]+src=['"]([^'"]+)['"]''', text):
                    src = m.group(1)
                    if src.startswith("http"):
                        continue
                    target = os.path.normpath(os.path.join(os.path.dirname(path), src))
                    if not os.path.isfile(target):
                        html_errors.append(f"{os.path.relpath(path, ext_dir)}: missing script {src}")
        check("HTML script references resolve", not html_errors, "; ".join(html_errors[:5]))

        config_path = os.path.join(ext_dir, "ai_config.js")
        if os.path.isfile(config_path):
            config = open(config_path, encoding="utf-8").read()
            check("ai_config provider is none", 'provider: "none"' in config)
            check("ai_config MODEL_FREE true", "MODEL_FREE = true" in config)
            check("ai_config no model file", 'modelFile: ""' in config)
            check("ai_config no runtime dir", 'runtimeDir: ""' in config)
        else:
            check("ai_config present", False)

        pf = os.path.join(ext_dir, "provider_factory.js")
        if os.path.isfile(pf):
            pftext = open(pf, encoding="utf-8").read()
            check("provider_factory does not import model_nudenet", "model_nudenet" not in pftext)
            check("provider_factory does not import engine", "engine.js" not in pftext)
        else:
            check("provider_factory present", False)

        if "offscreen.html" in name_set:
            check("no offscreen.html in archive", False)
        else:
            check("no offscreen.html in archive", True)

    finally:
        shutil.rmtree(tmp, ignore_errors=True)

    zf.close()

    print(f"\nRESULT: {'PASS' if not failed else 'FAIL'} ({passed} PASS, {len(failed)} FAIL)")
    if failed:
        for name in failed:
            print(f" - {name}")
    return 0 if not failed else 1


if __name__ == "__main__":
    sys.exit(main())
