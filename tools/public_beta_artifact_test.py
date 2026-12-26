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
    parser.add_argument("--expected-version", default="0.14.1", help="expected extension version in the ZIP manifest")
    args = parser.parse_args()

    zip_path = os.path.abspath(args.zip_path)
    print(f"Testing ZIP: {zip_path}")
    if not os.path.isfile(zip_path):
        print(f"FAIL ZIP does not exist: {zip_path}")
        return 1

    zip_sha = sha256_file(zip_path)
    print(f"ZIP SHA-256: {zip_sha}")

    # Open archive early so manifest member checks can use it.
    try:
        zf = zipfile.ZipFile(zip_path)
        check("ZIP opens successfully", True)
    except Exception as exc:
        check("ZIP opens successfully", False, str(exc))
        return 1
    bad_crc_early = zf.testzip()
    names = zf.namelist()

    # Verify manifest sidecar matches this artifact. Missing manifest is a hard failure.
    manifest_path = os.path.abspath(args.manifest_path)
    build_manifest = None
    check("build manifest sidecar exists", os.path.isfile(manifest_path), manifest_path)
    if os.path.isfile(manifest_path):
        try:
            with open(manifest_path, encoding="utf-8") as fh:
                build_manifest = json.load(fh)
            check("build manifest parses as JSON", True)
        except Exception as exc:
            check("build manifest parses as JSON", False, str(exc))
            build_manifest = None
        if build_manifest is not None:
            recorded = build_manifest.get("archive_sha256")
            check("build manifest archive_sha256 matches ZIP", recorded == zip_sha,
                  f"manifest={recorded} zip={zip_sha}")
            check("build manifest source commit present", bool(build_manifest.get("source_commit")), str(build_manifest.get("source_commit")))
            check("build manifest branch present", bool(build_manifest.get("branch")), str(build_manifest.get("branch")))
            check("build manifest build profile present", bool(build_manifest.get("build_profile")), str(build_manifest.get("build_profile")))
            check("build manifest extension version present", bool(build_manifest.get("extension_version")), str(build_manifest.get("extension_version")))
            # member exact match
            members = build_manifest.get("members") or build_manifest.get("files") or []
            manifest_paths = [m.get("path") if isinstance(m, dict) else m for m in members]
            fc = build_manifest.get("archive_file_count")
            check("build manifest file count matches ZIP", fc == len(names),
                  f"manifest={fc} zip={len(names)}")
            check("build manifest member count matches ZIP", len(manifest_paths) == len(names),
                  f"manifest={len(manifest_paths)} zip={len(names)}")
            check("build manifest member paths match ZIP exactly",
                  sorted(manifest_paths) == sorted(names),
                  f"missing={set(names)-set(manifest_paths)} extra={set(manifest_paths)-set(names)}")
            # per-member size and sha
            by_path = {}
            for m in members:
                if isinstance(m, dict):
                    by_path[m.get("path")] = m
            member_ok = True
            detail = ""
            for info in zf.infolist() if False else []:
                pass
            for n in names:
                m = by_path.get(n)
                if not isinstance(m, dict):
                    member_ok = False
                    detail = f"missing entry for {n}"
                    break
                if m.get("size") is not None and m.get("size") != zf.getinfo(n).file_size:
                    member_ok = False
                    detail = f"size mismatch {n}"
                    break
                if m.get("sha256") is not None:
                    actual = hashlib.sha256(zf.read(n)).hexdigest()
                    if m.get("sha256") != actual:
                        member_ok = False
                        detail = f"hash mismatch {n}"
                        break
            check("build manifest per-member size and SHA-256 match ZIP", member_ok, detail)

    # --- Archive integrity ---
    bad_crc = zf.testzip()
    check("all members pass CRC verification", bad_crc is None, str(bad_crc) if bad_crc else "")

    check("no duplicate member paths", len(names) == len(set(names)), f"{len(names)} vs {len(set(names))}")

    # unsafe paths (inspect metadata before any extraction)
    unsafe = []
    for n in names:
        if n.startswith("/") or n.startswith("\\"):
            unsafe.append(n)
        if ".." in n.split("/"):
            unsafe.append(n)
        if "\\" in n:
            unsafe.append(n)
        if n == "" or n.endswith("/"):
            # directory entry allowed only if safe; still record trailing slash? keep as is
            pass
    check("no absolute/.. /backslash paths", not unsafe, ", ".join(unsafe[:5]))
    safe_to_extract = (len(unsafe) == 0)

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
        check(f"manifest version is {args.expected_version}", manifest.get("version") == args.expected_version, manifest.get("version", ""))
        desc = manifest.get("description", "")
        desc_l = desc.lower()
        check("manifest description states AI image detection unavailable",
              "image" in desc_l and "not included" in desc_l, desc)
        check("manifest description states AI video analysis unavailable",
              "video" in desc_l and "not included" in desc_l, desc)
        check("manifest does not claim model-free AI inference is active",
              "inference" not in desc_l or "not" in desc_l, desc)
        # permission expansion check: only expected
        expected_perms = {"storage", "declarativeNetRequest", "alarms"}
        check("manifest permissions not expanded", set(perms) <= expected_perms, str(perms))
    else:
        check("manifest present", False)

    # --- Module integrity: extract and resolve imports ---
    tmp = tempfile.mkdtemp(prefix="pornguard-artifact-")
    try:
        if not safe_to_extract:
            raise RuntimeError("unsafe paths present; extraction skipped")
        zf.extractall(tmp)
        # verify resolved destinations stay inside tmp
        for root, dirs, files in os.walk(tmp):
            for fn in files + dirs:
                full = os.path.join(root, fn)
                if os.path.commonpath([os.path.abspath(full), os.path.abspath(tmp)]) != os.path.abspath(tmp):
                    raise RuntimeError(f"extraction escaped temp dir: {full}")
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

        dashboard_path = os.path.join(ext_dir, "dashboard.html")
        if os.path.isfile(dashboard_path):
            dashboard = open(dashboard_path, encoding="utf-8").read()
            visible_scope_default_off = bool(re.search(
                r'<input type="checkbox" value="visible_text" class="kwScope"\s*/>',
                dashboard,
            ))
            check("visible-text keyword scope is opt-in by default", visible_scope_default_off)
            check(
                "visible-text scan warning is present beside keyword controls",
                "Visible-text scanning is off by default." in dashboard
                and "signed-in website areas" in dashboard,
            )

            accessible_fields = {
                "wbSearch": "Search blocked websites",
                "wbFilter": "Filter blocked websites by status",
                "wbScopeFilter": "Filter blocked websites by scope",
                "wbHost": "Website domain to block",
                "wbImportFile": "Import website rules file",
                "wbBulk": "Bulk website rules, one domain per line",
                "weHost": "Trusted website domain",
                "kwText": "Keyword or phrase",
                "kwMode": "Keyword matching mode",
                "sentenceInput": "Confirmation sentence",
            }
            for field_id, accessible_name in accessible_fields.items():
                field_pattern = rf'<(?:input|select|textarea)\\b[^>]*id="{re.escape(field_id)}"[^>]*aria-label="{re.escape(accessible_name)}"'
                check(f"dashboard field {field_id} has an accessible name",
                      bool(re.search(field_pattern, dashboard)))
            check("dashboard navigation landmark has an accessible name",
                  '<nav aria-label="Dashboard sections">' in dashboard)
            check("confirmation prompt uses dialog semantics",
                  bool(re.search(
                      r'<div class="modal" id="sentenceModal"[^>]*role="dialog"[^>]*aria-modal="true"[^>]*aria-labelledby="sentenceHeading"',
                      dashboard,
                  )))
        else:
            check("dashboard present for visible-text privacy checks", False)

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
