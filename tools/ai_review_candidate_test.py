#!/usr/bin/env python3
"""Exact-package tests for the AI-enabled no-default-domain review candidate."""
from __future__ import annotations

import hashlib
import json
import struct
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DIST = ROOT / "dist"
NAME = "pornguard-ai-0.16.0-ai-review-candidate"
PACKAGE = DIST / f"{NAME}.zip"
SOURCE = DIST / f"{NAME}-corresponding-source.zip"
MANIFEST = DIST / f"{NAME}-manifest.json"

EXPECTED = {
    "models/notsosafety-nano.onnx": (
        "286184983a33cbb99c53ca920f6a1d08d28bda6ede994fcd7ce5827993912675",
        19870256,
    ),
    "third_party_licenses/notsosafety/LICENSE": (
        "ae9a9240cf7e39f2e71c5127f4e7b74469b8bf6145aaadfcde8e006fa23ca56d",
        11284,
    ),
    "third_party_licenses/notsosafety/NOTICE": (
        "16863a9c8d91ef60ff8313d72cd64af56695834a9e1b7e5265c0b45c754ac307",
        602,
    ),
    "third_party_licenses/notsosafety/CREDITS.jsonl": (
        "909c0d2c921c7f1044f92c5ef74e69c6dac345bd407c0b4639ed38131ed48fcf",
        23408313,
    ),
    "vendor/ort/ort.wasm.min.mjs": (
        "c21d9c326d453a4a61398270c804d5979e118540597cb0c07f7b3d64e6098234",
        53725,
    ),
    "vendor/ort/ort-wasm-simd-threaded.mjs": (
        "30ed0b5cd1182ede931fea448afb567d4dc705ec957af09f108a2be5f770dac3",
        24738,
    ),
    "vendor/ort/ort-wasm-simd-threaded.wasm": (
        "4b884c203b0fa48d057be3332c65513ff85aa3c5bddd6946acc0fab7ecda001d",
        14848852,
    ),
}

def sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()

def require(condition: bool, message: str) -> None:
    if not condition:
        raise AssertionError(message)

def check_package() -> dict:
    for path in (PACKAGE, SOURCE, MANIFEST):
        require(path.is_file(), f"missing build output: {path.name}")
    metadata = json.loads(MANIFEST.read_text(encoding="utf-8"))
    require(metadata.get("public_distribution_authorized") is False,
            "candidate must remain unauthorized")
    require(metadata.get("model", {}).get("training_data_cleared") is False,
            "training data must remain uncleared")

    with zipfile.ZipFile(PACKAGE) as archive:
        bad = archive.testzip()
        require(bad is None, f"ZIP CRC failure: {bad}")
        infos = archive.infolist()
        names = [i.filename for i in infos]
        require(len(names) == len(set(names)), "duplicate ZIP member paths")
        files = set(names)

        required = {
            "manifest.json", "background.js", "content.js", "offscreen.html",
            "offscreen.js", "model_notsosafety.js", "ai_config.js",
            "provider_factory.js", "model_provenance.json", "blocklist.txt",
            "blocklist-meta.json", "blocklist-provenance.json",
            "rules/adult.json", "DISTRIBUTION_STATUS.json",
            "MODEL_DISTRIBUTION_STATUS.json", "CANDIDATE_ASSET_PROVENANCE.json",
            "THIRD_PARTY_NOTICES.md",
            "PRIVACY_NOTICE.md", "MODIFICATIONS.md", "PRODUCT_SCOPE.md", "LICENSE",
            "vendor/public_suffix_list/LICENSE",
            "third_party_licenses/onnxruntime-LICENSE.txt",
            "third_party_licenses/onnxruntime-ThirdPartyNotices.txt",
            "third_party_licenses/emscripten-LICENSE.txt",
            "third_party_licenses/musl-COPYRIGHT.txt",
        }
        require(required <= files, f"missing required package members: {sorted(required - files)}")
        require(not any(p.lower().endswith((".pt", ".pth", ".safetensors", ".ckpt", ".tflite")) for p in files),
                "unexpected model format found")

        for path, (expected_hash, expected_size) in EXPECTED.items():
            require(path in files, f"missing pinned artifact: {path}")
            data = archive.read(path)
            require(len(data) == expected_size, f"size mismatch: {path}")
            require(sha(data) == expected_hash, f"SHA-256 mismatch: {path}")

        # Edge Add-ons rejects compressed archives nested inside the extension ZIP.
        compressed_signatures = (
            b"\\x1f\\x8b", b"PK\\x03\\x04", b"BZh",
            b"\\xfd7zXZ\\x00", b"\\x28\\xb5\\x2f\\xfd",
        )
        compressed_suffixes = (".gz", ".zip", ".br", ".bz2", ".xz", ".zst", ".7z", ".rar")
        for info in infos:
            payload = archive.read(info.filename)
            require(not info.filename.lower().endswith(compressed_suffixes),
                    f"compressed archive filename is not Edge-compatible: {info.filename}")
            require(not any(payload.startswith(signature) for signature in compressed_signatures),
                    f"compressed archive payload is not Edge-compatible: {info.filename}")

        model_provenance = json.loads(archive.read("model_provenance.json"))
        credits = model_provenance.get("notices", {}).get("credits", {})
        credits_path = "third_party_licenses/notsosafety/CREDITS.jsonl"
        credits_data = archive.read(credits_path)
        require(credits.get("path") == "extension/" + credits_path,
                "model provenance credits path does not match the packaged JSONL")
        require(credits.get("sha256") == sha(credits_data)
                and credits.get("size") == len(credits_data),
                "model provenance credits identity does not match the packaged JSONL")
        upstream = credits.get("upstreamArchive", {})
        require(upstream.get("format") == "gzip"
                and upstream.get("sha256") == "0bcfa6cd0e32cf296d7902d4d62450b60d7644369f375124665d0e66e3288cec"
                and upstream.get("size") == 2558118,
                "model provenance must retain the pinned upstream credits archive identity")
        credit_lines = credits_data.decode("utf-8").splitlines()
        require(len(credit_lines) == 62391, "expanded credits record count mismatch")
        for line_number, line in enumerate(credit_lines, start=1):
            try:
                json.loads(line)
            except json.JSONDecodeError as exc:
                raise AssertionError(f"invalid credits JSONL at line {line_number}: {exc}") from exc

        manifest = json.loads(archive.read("manifest.json"))
        require(manifest.get("manifest_version") == 3, "manifest version must be MV3")
        require(manifest.get("version") == "0.16.0", "wrong candidate version")
        require("AI Review Candidate" in manifest.get("name", ""), "package name must identify review candidate")
        require("offscreen" in manifest.get("permissions", []), "AI offscreen permission missing")
        csp = manifest.get("content_security_policy", {}).get("extension_pages", "")
        require("wasm-unsafe-eval" in csp, "WebAssembly CSP requirement missing")
        rules = manifest.get("declarative_net_request", {}).get("rule_resources", [])
        adult = next((r for r in rules if r.get("id") == "adult"), None)
        require(adult is not None and adult.get("enabled") is False,
                "empty adult ruleset must stay disabled")

        config = archive.read("ai_config.js").decode("utf-8")
        factory = archive.read("provider_factory.js").decode("utf-8")
        content = archive.read("content.js").decode("utf-8")
        require('provider: "notsosafety-nano-experimental"' in config, "AI provider not configured")
        require('load: () => import("./model_notsosafety.js")' in factory, "AI model adapter not wired")
        require("let aiUnavailable = true;" not in content, "no-AI lock leaked into AI package")
        require("model_notsosafety.js" in files, "model adapter is missing")
        require("NudeNet" not in " ".join(files), "NudeNet path leaked into package")

        blocklist = archive.read("blocklist.txt")
        rules_json = json.loads(archive.read("rules/adult.json").decode("utf-8"))
        meta = json.loads(archive.read("blocklist-meta.json"))
        provenance = json.loads(archive.read("blocklist-provenance.json"))
        require(blocklist == b"", "bundled default blocklist must be empty")
        require(rules_json == [], "bundled adult DNR rules must be empty")
        require(meta.get("count") == 0 and meta.get("rules") == 0 and meta.get("sources") == [],
                "blocklist metadata does not describe empty lists")
        scope_text = archive.read("PRODUCT_SCOPE.md").decode("utf-8")
        scope_normalized = " ".join(scope_text.lower().split())
        require("decision: no bundled default adult-domain database" in scope_normalized,
                "packaged product-scope decision is missing")
        require("user-added blocked website entries" in scope_normalized,
                "product scope must specify user-configured website blocking")
        require("not a legal opinion" in scope_normalized and "distribution authorization" in scope_normalized,
                "product-scope disclosure must not imply release approval")
        domain_data = metadata.get("default_domain_data") or {}
        require(domain_data.get("included") is False
                and domain_data.get("domain_count") == 0
                and domain_data.get("rules") == 0
                and domain_data.get("decision") == "intentional-no-default-adult-domain-database"
                and domain_data.get("website_blocking") == "user-configured-site-and-keyword-rules-only",
                "build manifest must identify the intentional no-default-domain product decision")
        require(provenance.get("default_domain_list_included") is False,
                "provenance says default domain list was included")
        require(provenance.get("third_party_domain_feeds_included") is False,
                "provenance says third-party feeds were included")

        dashboard_html = archive.read("dashboard.html").decode("utf-8")
        dashboard_js = archive.read("dashboard.js").decode("utf-8")
        blocked_html = archive.read("blocked.html").decode("utf-8")
        options_html = archive.read("options.html").decode("utf-8")
        options_js = archive.read("options.js").decode("utf-8")
        onboarding_html = archive.read("onboarding.html").decode("utf-8")
        demo_html = archive.read("demo.html").decode("utf-8")
        dashboard_disclosure = " ".join(dashboard_html.lower().split())
        require("no default adult-domain list is included" in dashboard_disclosure,
                "dashboard must disclose the absent default domain list")
        require("only your saved website rules are applied" in dashboard_disclosure,
                "dashboard must explain that website filtering uses user-created rules")
        require('id="section-overview"' in dashboard_html and
                all(f'id="section-{name}"' in dashboard_html for name in
                    ("websites", "keywords", "shorts", "ai", "activity", "settings")),
                "redesigned dashboard must retain every existing section")
        require(all(f'id="{control}"' in dashboard_html for control in (
                    "wbSearch", "wbFilter", "wbScopeFilter", "wbTable", "weTable",
                    "wbImportBtn", "wbExportBtn", "wbBulkPreview", "wbBulkApply",
                    "kwText", "kwMode", "kwTable", "shortsMaster", "shortsTable",
                    "aiWarmUp", "aiRefresh", "aiCapabilities", "aiRuntimeTable",
                    "activityTable", "activityRefresh", "activityReset",
                    "diagnosticBuild", "diagnosticDownload", "setEnabled",
                    "setBlockAdult", "setSafeSearch", "setQuotes", "setReveal",
                    "setSensitivity", "setMode", "setProtectionProfile", "openOptions")),
                "redesigned dashboard must retain existing control targets")
        require("mobileNavToggle" in dashboard_html and "mobileNavClose" in dashboard_html
                and "navScrim" in dashboard_html,
                "responsive accessible navigation controls missing")

        require("credentials omitted and a no-referrer policy" in dashboard_disclosure,
                "dashboard must disclose the actual credential-free media-fetch behavior")
        require("may send the browser's existing credentials or cookies" not in dashboard_html,
                "stale claim that media fetch may send browser credentials remains")
        require("notsosafety nano v0.10-preview model" in dashboard_disclosure,
                "dashboard must identify the actual model")
        require("nudenet" not in dashboard_disclosure,
                "legacy NudeNet product copy remains in the model-backed candidate")
        require("each record is considered invalid after 30 days" in dashboard_disclosure,
                "dashboard must disclose the actual media-memory expiry policy")
        require("not guaranteed deletion at the exact 30-day instant" in dashboard_disclosure,
                "dashboard must not imply exact-time cache deletion")
        require('id="sentenceModal"' not in dashboard_html,
                "dashboard must not ship the full-screen sentence modal")
        require('class="modal"' not in dashboard_html,
                "dashboard must not ship a modal confirmation overlay")
        require('id="sentenceConfirm"' in dashboard_html and 'id="sentenceInput"' in dashboard_html,
                "dashboard must retain the inline Long Sentence confirmation")
        require("sentenceConfirm" in dashboard_js and "closeSentencePrompt" in dashboard_js,
                "dashboard JavaScript must use the inline confirmation panel")
        require('class="features"' not in blocked_html and "AI-Powered Protection" not in blocked_html,
                "blocked page must not show the promotional feature strip")
        require("Privacy First" not in blocked_html and "Smart Content Detection" not in blocked_html,
                "blocked page marketing claims must be removed")
        require("Stay Focused" not in blocked_html and "Browse Safe" not in blocked_html,
                "blocked page promotional tagline must be removed")
        require("Adult Content Protection" in options_html,
                "settings page must retain an accurately named content-protection control")
        require("No default adult-domain list is included" in options_html,
                "Settings must disclose the absent default domain list")
        require("Add and manage the websites you want blocked" in options_html,
                "Settings must explain user-configured website blocking")
        options_css = archive.read("options.css").decode("utf-8")
        require("AI engine" not in options_html and 'id="modelWarmBtn"' not in options_html
                and 'id="modelDiagnostics"' not in options_html,
                "standalone AI engine diagnostic panel must not appear in Settings")
        require('href="options.css"' in options_html and
                all(control in options_html for control in
                    ('id="diagPreview"', 'id="diagDownload"', 'id="backupExport"', 'id="backupApply"')),
                "premium Settings stylesheet or advanced tools are missing")
        require("color-scheme:dark" in options_css and "prefers-reduced-motion" in options_css
                and "@media(max-width:560px)" in options_css,
                "premium responsive dark Settings styling is incomplete")
        require("refreshModelStatus" not in options_js and "modelWarmBtn" not in options_js,
                "standalone AI engine panel logic remains in options.js")
        require("function showEngine()" in options_js and "function buildDiagnostic()" in options_js,
                "protection-state or diagnostic collection logic was removed")
        require('src="icons/icon128.png"' in options_html and
                'src="icons/icon128.png"' in onboarding_html and
                'src="icons/icon128.png"' in blocked_html and
                'src="icons/icon128.png"' in dashboard_html and
                'src="icons/icon128.png"' in demo_html and
                'src="icons/icon48.png"' in archive.read("popup.html").decode("utf-8"),
                "cat mascot is not applied consistently across extension pages")
        require("mascot-logo" in onboarding_html and "mascot-logo" in blocked_html,
                "onboarding or blocked page still uses the old standalone shield mark")
        require("options.css" in files and all(f"icons/icon{size}.png" in files for size in (16,32,48,128)),
                "Settings stylesheet or mascot icons missing from the candidate")
        require(all(f'id="{control}"' in options_html for control in (
                    "fEnabled","fAdult","fShorts","fSafeSearch","fQuotes","fSentence",
                    "fReveal","fAiSiteExit","fSensitivity","fMode","protectionProfile",
                    "timerButtons","redirectAdd","redirectSave","messageAdd","messageSave",
                    "incognitoButton","tabBlock","tabAllow","listBox","listInput","listAdd",
                    "bulkInput","bulkPreview","bulkApply","bulkExport","diagPreview",
                    "diagDownload","backupExport","backupFile","backupPreview","backupApply")),
                "one or more existing Settings controls were removed")
        require("Block known adult websites, even when the address is not on your list" not in options_html,
                "unsupported known-domain coverage claim remains in options page")
        require("your own blocked-site and keyword rules" in options_js,
                "protection status must explain the actual site-rule scope")
        require("does not include a preloaded adult-domain database" in onboarding_html,
                "onboarding must disclose user-configured-only website blocking")

        assets = json.loads(archive.read("CANDIDATE_ASSET_PROVENANCE.json"))
        require(assets.get("generator") == "tools/generate_candidate_icons.py",
                "candidate icon generator provenance missing")
        require(len(assets.get("assets", [])) == 4, "expected four generated icon assets")
        for asset in assets["assets"]:
            path = asset["path"]
            require(path in files, f"generated icon missing: {path}")
            data = archive.read(path)
            require(sha(data) == asset["sha256"], f"generated icon hash mismatch: {path}")
            require(data[:8] == b"\x89PNG\r\n\x1a\n", f"invalid PNG: {path}")
            width, height = struct.unpack(">II", data[16:24])
            require([width, height] == asset["dimensions"], f"icon dimensions mismatch: {path}")

        paths_lower = [p.lower() for p in files]
        require(not any("oisd-license" in p or "stevenblack-hosts-license" in p for p in paths_lower),
                "unused adult-feed licence file included")
        require(not any(p.startswith("models/nudenet") for p in paths_lower),
                "NudeNet model included")
        for inactive in ("engine.js", "model_owen_xs.js", "provider_factory_experimental.js", "provider_factory_public.js"):
            require(inactive not in files, f"dormant legacy module shipped: {inactive}")
        for member in (p for p in files if p.endswith(".js")):
            text = archive.read(member).decode("utf-8", errors="replace")
            for inactive_import in (
                "./engine.js",
                "./model_owen_xs.js",
                "./provider_factory_experimental.js",
                "./provider_factory_public.js",
            ):
                require(inactive_import not in text,
                        f"active JavaScript references excluded module {inactive_import}: {member}")

        status = json.loads(archive.read("DISTRIBUTION_STATUS.json"))
        model_status = json.loads(archive.read("MODEL_DISTRIBUTION_STATUS.json"))
        require(status.get("public_distribution_authorized") is False, "distribution status flag changed")
        require(model_status.get("public_distribution_authorized") is False, "model status flag changed")

        notices = archive.read("THIRD_PARTY_NOTICES.md").decode("utf-8")
        for term in ("Apache-2.0", "ONNX Runtime Web", "MPL-2.0", "AGPL-3.0",
                     "training-data review", "no bundled adult-domain data"):
            require(term.lower() in notices.lower(), f"third-party notice missing {term}")

        privacy = " ".join(archive.read("PRIVACY_NOTICE.md").decode("utf-8").lower().split())
        for term in (
            "runs locally",
            "original media url",
            "considered invalid after 30 days",
            "removed from the cache when it is next loaded or accessed",
            "not a guaranteed deletion at the exact",
            "clear media memory",
            "media url",
            "not uploaded",
            "operator's legal identity",
        ):
            require(term in privacy, f"privacy notice missing {term}")

        background_source = archive.read("background.js").decode("utf-8")
        policy_source = archive.read("policy.js").decode("utf-8")
        require("const MEMORY_LIMIT = 5000" in background_source,
                "media-memory entry limit is missing")
        require("maxAgeMs: MEMORY_MAX_AGE_MS" in background_source,
                "media-memory expiry is not wired into cache validation")
        require("if (age > expected.maxAgeMs)" in policy_source,
                "expired cache records are not rejected")
        require("if (dropped) scheduleSave();" in background_source,
                "expired records are not scheduled for storage cleanup after cache load")
        require('if (msg.type === "forgetMemory")' in background_source,
                "manual media-memory clearing handler is missing")
        require("Read the remote block list every 12 hours" not in background_source,
                "stale automatic remote-blocklist comment remains")

        package_records = metadata.get("members", [])
        require(len(package_records) == len(infos), "member manifest count mismatch")
        records = {r.get("path"): r for r in package_records}
        require(set(records) == files, "member manifest paths do not match ZIP")
        for path in names:
            data = archive.read(path)
            record = records[path]
            require(record.get("size_bytes") == len(data), f"member size mismatch: {path}")
            require(record.get("sha256") == sha(data), f"member hash mismatch: {path}")

    with zipfile.ZipFile(SOURCE) as source:
        require(source.testzip() is None, "source ZIP CRC failure")
        source_names = set(source.namelist())
        source_required = {
            "README_CORRESPONDING_SOURCE.md", "SOURCE_ARCHIVE_MANIFEST.json",
            "LICENSE", "build.py", "model_approval.json",
            "tools/build_ai_review_candidate.py", "tools/ai_review_candidate_test.py",
            "tools/generate_candidate_icons.py",
            "extension/manifest.json", "extension/offscreen.js",
            "extension/model_notsosafety.js", "extension/THIRD_PARTY_NOTICES.md",
            "extension/PRIVACY_NOTICE.md", "extension/MODIFICATIONS.md",
            "extension/PRODUCT_SCOPE.md",
            "extension/third_party_licenses/notsosafety/LICENSE",
            "extension/third_party_licenses/notsosafety/NOTICE",
            "extension/third_party_licenses/notsosafety/CREDITS.jsonl",
            "extension/third_party_licenses/notsosafety/CREDITS.jsonl.gz",
            "extension/vendor/ort/ort.wasm.min.mjs",
            "extension/vendor/ort/ort-wasm-simd-threaded.mjs",
        }
        require(source_required <= source_names,
                f"source archive missing: {sorted(source_required - source_names)}")
        require(not any(p.lower().endswith((".onnx", ".wasm")) for p in source_names),
                "third-party binary assets must not be represented as project source")
        require("extension/vendor/ort/ort.wasm.min.mjs" in source_names,
                "ONNX Runtime Web JavaScript loader source missing")
        require("extension/vendor/ort/ort-wasm-simd-threaded.mjs" in source_names,
                "ONNX Runtime Web threaded JavaScript loader source missing")
        require("extension/blocklist.txt" in source_names, "empty candidate blocklist source missing")
        require(source.read("extension/blocklist.txt") == b"", "source archive blocklist is not empty")

        # Verify the complete corresponding-source manifest itself.
        source_manifest = json.loads(source.read("SOURCE_ARCHIVE_MANIFEST.json"))
        source_records = {item["path"]: item for item in source_manifest.get("files", [])}
        require(set(source_records) == source_names - {"SOURCE_ARCHIVE_MANIFEST.json"},
                "source archive manifest does not enumerate every source member")
        for path, record in source_records.items():
            data = source.read(path)
            require(record.get("size_bytes") == len(data), f"source file size mismatch: {path}")
            require(record.get("sha256") == sha(data), f"source file hash mismatch: {path}")

        # Every package member must map to byte-identical corresponding source,
        # except the pinned third-party ONNX model and WASM binary.
        package_records = {item["path"]: item for item in metadata.get("members", [])}
        source_mapping = metadata.get("source_mapping", [])
        require(len(source_mapping) == len(package_records),
                "package/source mapping count mismatch")
        mapping_by_package = {item.get("package_path"): item for item in source_mapping}
        require(set(mapping_by_package) == set(package_records),
                "package/source mapping paths do not match candidate ZIP")
        external = {
            "models/notsosafety-nano.onnx": (
                "286184983a33cbb99c53ca920f6a1d08d28bda6ede994fcd7ce5827993912675",
                19870256,
            ),
            "vendor/ort/ort-wasm-simd-threaded.wasm": (
                "4b884c203b0fa48d057be3332c65513ff85aa3c5bddd6946acc0fab7ecda001d",
                14848852,
            ),
        }
        for package_path, package_record in package_records.items():
            mapping = mapping_by_package[package_path]
            kind = mapping.get("kind")
            if package_path in external:
                expected_hash, expected_size = external[package_path]
                require(kind == "separately-licensed-third-party-binary",
                        f"external binary classification mismatch: {package_path}")
                require(mapping.get("source_archive_path") is None,
                        f"external binary incorrectly maps to project source: {package_path}")
                require(package_record.get("sha256") == expected_hash,
                        f"external binary hash mismatch in package manifest: {package_path}")
                require(package_record.get("size_bytes") == expected_size,
                        f"external binary size mismatch in package manifest: {package_path}")
                require(f"extension/{package_path}" not in source_names,
                        f"external binary unexpectedly present in project source archive: {package_path}")
            else:
                source_path = f"extension/{package_path}"
                require(kind == "corresponding-project-or-vendored-source",
                        f"unexpected source mapping type: {package_path}")
                require(mapping.get("source_archive_path") == source_path,
                        f"source mapping target mismatch: {package_path}")
                require(source_path in source_names,
                        f"package member missing corresponding source: {package_path}")
                data = source.read(source_path)
                require(sha(data) == package_record.get("sha256"),
                        f"package/source hash mismatch: {package_path}")
                require(len(data) == package_record.get("size_bytes"),
                        f"package/source size mismatch: {package_path}")

    return {
        "package_sha256": sha(PACKAGE.read_bytes()),
        "package_bytes": PACKAGE.stat().st_size,
        "package_files": len(names),
        "source_sha256": sha(SOURCE.read_bytes()),
        "source_bytes": SOURCE.stat().st_size,
        "source_files": len(source_names),
        "public_distribution_authorized": False,
        "training_data_cleared": False,
    }

def main() -> int:
    result = check_package()
    print("AI REVIEW CANDIDATE EXACT-PACKAGE TEST: PASS")
    print(json.dumps(result, indent=2))
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
