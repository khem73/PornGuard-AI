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
    "third_party_licenses/notsosafety/CREDITS.jsonl.gz": (
        "0bcfa6cd0e32cf296d7902d4d62450b60d7644369f375124665d0e66e3288cec",
        2558118,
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

DISPUTED_CONTRIBUTION_PATHS = {
    "ai_orchestrator.js",
    "background.js",
    "content.css",
    "content.js",
    "model_capabilities.js",
    "model_consensus.js",
    "moderation_policy.js",
    "offscreen.js",
    "policy.js",
    "settings.js",
    "temporal_moderation.js",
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
    provenance_manifest = metadata.get("contributor_provenance", {})
    require(provenance_manifest.get("review_status") == "UNRESOLVED",
            "manifest must disclose unresolved contributor provenance")
    require(provenance_manifest.get("public_distribution_authorized") is False,
            "contributor provenance must not imply distribution authorization")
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

        contributor_provenance = json.loads(archive.read("CONTRIBUTOR_PROVENANCE_STATUS.json"))
        require(contributor_provenance.get("review_status") == "UNRESOLVED",
                "contributor provenance must remain explicitly unresolved")
        require(contributor_provenance.get("public_distribution_authorized") is False,
                "contributor provenance must not authorize distribution")
        recorded_paths = set(contributor_provenance.get("affected_extension_paths", []))
        require(recorded_paths == DISPUTED_CONTRIBUTION_PATHS,
                "disputed contributor path inventory changed; reconcile the rights audit")
        require(recorded_paths <= files,
                f"disputed contributor files missing from candidate: {sorted(recorded_paths - files)}")

        required = {
            "manifest.json", "background.js", "content.js", "dashboard.html", "offscreen.html",
            "offscreen.js", "engine.js", "model_notsosafety.js", "ai_config.js",
            "provider_factory.js", "model_provenance.json", "blocklist.txt",
            "blocklist-meta.json", "blocklist-provenance.json",
            "rules/adult.json", "DISTRIBUTION_STATUS.json",
            "MODEL_DISTRIBUTION_STATUS.json", "CANDIDATE_ASSET_PROVENANCE.json", "CONTRIBUTOR_PROVENANCE_STATUS.json",
            "THIRD_PARTY_NOTICES.md",
            "PRIVACY_NOTICE.md", "MODIFICATIONS.md", "LICENSE",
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

        manifest = json.loads(archive.read("manifest.json"))
        host_permissions = manifest.get("host_permissions", [])
        require("<all_urls>" in host_permissions,
                "privacy notice must describe the broad all-sites host permission")
        content_scripts = manifest.get("content_scripts", [])
        require(any(
            "<all_urls>" in item.get("matches", []) and item.get("all_frames") is True
            for item in content_scripts
        ), "privacy notice must describe all-sites/all-frames content-script scope")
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
        background = archive.read("background.js").decode("utf-8")
        activity = archive.read("activity.js").decode("utf-8")
        dashboard = archive.read("dashboard.html").decode("utf-8")
        dashboard_js = archive.read("dashboard.js").decode("utf-8")
        message_validation = archive.read("message_validation.js").decode("utf-8")
        onboarding_html = archive.read("onboarding.html").decode("utf-8")
        popup = archive.read("popup.js").decode("utf-8")
        require('provider: "notsosafety-nano-experimental"' in config, "AI provider not configured")
        require('load: () => import("./model_notsosafety.js")' in factory, "AI model adapter not wired")
        require("let aiUnavailable = true;" not in content, "no-AI lock leaked into AI package")
        require("model_notsosafety.js" in files, "model adapter is missing")
        require("NudeNet" not in " ".join(files), "NudeNet path leaked into package")

        # Privacy-disclosure contract: check the packaged implementation, not
        # only the words in PRIVACY_NOTICE.md.
        require(
            'fetch(url, { credentials: "omit", referrerPolicy: "no-referrer", cache: "no-store" });'
            in background,
            "media fetch must omit browser credentials and referrer",
        )
        require('const REMOTE_UPDATES_ENABLED = false;' in background,
                "remote blocklist updates must remain disabled")
        require('const SIGNED_UPDATES_ENABLED = false;' in background,
                "signed remote updates must remain disabled")
        require('const MEMORY_LIMIT = 5000;' in background,
                "media-memory record cap changed; update and review the privacy notice")
        require('const MEMORY_MAX_AGE_MS = 30 * 24 * 60 * 60 * 1000;' in background,
                "media-memory age changed; update and review the privacy notice")
        require('await chrome.storage.local.set({ mediaMemory: keep });' in background,
                "expected local media-memory persistence path missing")
        require("never store URLs, page text, frames or matched text" in activity,
                "activity storage must remain aggregate-only; re-audit if changed")
        require(
            "without sending the browser's cookies, credentials or the page's Referer URL" in dashboard,
            "dashboard privacy disclosure contradicts the credential-free media fetch"
        )
        require("existing credentials or cookies" not in dashboard,
                "stale dashboard wording implies media fetch sends browser credentials")
        require("NudeNet" not in dashboard,
                "dashboard exposes a stale model-provider name")
        require("your site rules" in dashboard,
                "dashboard should clarify that site blocking is user-configured in this candidate")
        require('id="privacyDataClear"' in dashboard,
                "dashboard must expose the explicit consent-revocation/data-clear control")
        require("revokeAndClearPrivacyData" in dashboard_js and "revokeAndClearPrivacyData" in message_validation,
                "consent-revocation command must be wired and allowlisted")
        require('sender.url.startsWith("chrome-extension://")' in message_validation and
                '"extension-page-required"' in message_validation,
                "destructive data deletion must be restricted to extension pages")
        require("async function revokeAndClearPrivacyData()" in background and
                'chrome.storage.local.remove(clearedKeys)' in background,
                "background worker must remove all scan-derived storage keys")
        for key in ("mediaMemory", "activity", "stats", "pageWorkload"):
            require(f'"{key}"' in background,
                    f"consent revocation must clear {key}")
        require("Your saved settings, website block/allow lists and keyword rules are kept" in dashboard,
                "deletion disclosure must explain preserved user settings and rules")
        require("page-workload statistics" in onboarding_html and "delete local scan records" in onboarding_html,
                "onboarding privacy disclosure must describe the combined deletion control")
        require("if (!privacyConsent) return statsChain;" not in content and
                "bumpStats(" not in content and
                "chrome.storage.local.set({ stats" not in content,
                "content script must not create duplicate legacy scan counters")
        require('chrome.storage.local.get("activity")' in popup and "normalizeActivity" in popup,
                "popup must read consent-gated activity rather than legacy stats")
        require('chrome.storage.local.remove("stats")' in background,
                "activity reset must remove retired legacy stats key")

        blocklist = archive.read("blocklist.txt")
        rules_json = json.loads(archive.read("rules/adult.json").decode("utf-8"))
        meta = json.loads(archive.read("blocklist-meta.json"))
        provenance = json.loads(archive.read("blocklist-provenance.json"))
        require(blocklist == b"", "bundled default blocklist must be empty")
        require(rules_json == [], "bundled adult DNR rules must be empty")
        require(meta.get("count") == 0 and meta.get("rules") == 0 and meta.get("sources") == [],
                "blocklist metadata does not describe empty lists")
        require(provenance.get("default_domain_list_included") is False,
                "provenance says default domain list was included")
        require(provenance.get("third_party_domain_feeds_included") is False,
                "provenance says third-party feeds were included")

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

        status = json.loads(archive.read("DISTRIBUTION_STATUS.json"))
        model_status = json.loads(archive.read("MODEL_DISTRIBUTION_STATUS.json"))
        require(status.get("public_distribution_authorized") is False, "distribution status flag changed")
        require(model_status.get("public_distribution_authorized") is False, "model status flag changed")

        notices = archive.read("THIRD_PARTY_NOTICES.md").decode("utf-8")
        for term in ("Apache-2.0", "ONNX Runtime Web", "MPL-2.0", "AGPL-3.0",
                     "training-data review", "no bundled adult-domain data"):
            require(term.lower() in notices.lower(), f"third-party notice missing {term}")

        privacy = " ".join(archive.read("PRIVACY_NOTICE.md").decode("utf-8").split()).lower()
        for term in ("runs locally", "original media url", "30-day maximum age",
                     "media url", "not uploaded", "operator's legal identity",
                     'credentials: "omit"', 'referrerpolicy: "no-referrer"',
                     "client ip address", "failed inference",
                     "not counted as a successful clean verdict",
                     "host permission", "<all_urls>", "all frames",
                     "5,000 text nodes", "document title",
                     "query and fragment", "aggregate activity counters",
                     "no automatic age limit"):
            require(term in privacy, f"privacy notice missing {term}")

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
            "extension/third_party_licenses/notsosafety/LICENSE",
            "extension/third_party_licenses/notsosafety/NOTICE",
            "extension/vendor/ort/ort.wasm.min.mjs",
            "extension/vendor/ort/ort-wasm-simd-threaded.mjs",
            "extension/CONTRIBUTOR_PROVENANCE_STATUS.json",
        }
        require(source_required <= source_names,
                f"source archive missing: {sorted(source_required - source_names)}")
        expected_source_paths = {f"extension/{path}" for path in DISPUTED_CONTRIBUTION_PATHS}
        require(expected_source_paths <= source_names,
                f"corresponding source missing disputed contributor paths: {sorted(expected_source_paths - source_names)}")
        source_provenance = json.loads(source.read("extension/CONTRIBUTOR_PROVENANCE_STATUS.json"))
        require(source_provenance.get("review_status") == "UNRESOLVED",
                "corresponding source must preserve unresolved contributor status")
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
        "contributor_provenance_review_status": "UNRESOLVED",
        "disputed_contributor_paths_present": len(DISPUTED_CONTRIBUTION_PATHS),
    }

def main() -> int:
    result = check_package()
    print("AI REVIEW CANDIDATE EXACT-PACKAGE TEST: PASS")
    print(json.dumps(result, indent=2))
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
