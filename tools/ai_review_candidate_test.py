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
        require("const MAX_PAGE_URL_TEXT_CHARS = 8192;" in content,
                "page URL keyword inspection must be character-bounded")
        require("const MAX_PAGE_TITLE_CHARS = 2000;" in content,
                "page title keyword inspection must be character-bounded")
        require("const MAX_VISIBLE_TEXT_CHARS = 100000;" in content,
                "visible-text keyword inspection must have a total character budget")
        require("!privacyConsent || !settings.enabled" in content,
                "title keyword scan must require privacy consent")
        require("!privacyConsent || !settings.enabled || !document.createTreeWalker" in content,
                "visible-text scan must require privacy consent")
        require("node.substringData(0, remaining)" in content,
                "visible-text scan must read only its remaining character budget")
        require("clearLocalPrivacyData" in archive.read("message_validation.js").decode("utf-8"),
                "local-data deletion message must be registered")
        message_validation = archive.read("message_validation.js").decode("utf-8")
        require('msg.type === "clearLocalPrivacyData"' in message_validation
                and 'sender.url.startsWith("chrome-extension://")' in message_validation,
                "local-data deletion must be restricted to extension pages")
        popup = archive.read("popup.html").decode("utf-8")
        popup_js = archive.read("popup.js").decode("utf-8")
        require('id="clearLocalData"' in popup,
                "clear-local-data control missing from popup")
        require("clearLocalPrivacyData" in popup_js and "window.confirm" in popup_js,
                "clear-local-data control must require explicit confirmation")
        background = archive.read("background.js").decode("utf-8")
        # Consent revocation must survive a service-worker/browser restart:
        # clearing writes a disabled settings baseline and a default,
        # non-consented onboarding record after deleting all prior local data.
        clear_start = background.index('if (msg.type === "clearLocalPrivacyData")')
        clear_end = background.index('if (msg.type === "forgetMemory")', clear_start)
        clear_handler = background[clear_start:clear_end]
        require("await chrome.storage.local.clear();" in clear_handler,
                "clear-local-data must delete existing local storage")
        require("settings: { enabled: false, blockAdult: false }" in clear_handler,
                "clear-local-data must persist protection-disabled baseline")
        require("onboarding: defaultOnboardingState()" in clear_handler,
                "clear-local-data must persist non-consented onboarding baseline")
        require("await refreshConsentState();" in clear_handler,
                "clear-local-data must refresh in-memory consent after persisted reset")
        startup_start = background.index("chrome.runtime.onStartup.addListener")
        startup_end = background.index("chrome.alarms.onAlarm.addListener", startup_start)
        startup_handler = background[startup_start:startup_end]
        require("applyRules().catch" in startup_handler,
                "browser restart must reapply rules from persisted disabled settings")
        require("saveSettings({ enabled: true" not in clear_handler,
                "clear-local-data must not re-enable protection or grant consent")
        require('const REMOTE_BLOCKLIST_URL = "";' in background,
                "remote blocklist URL must remain empty in candidate")
        require("const REMOTE_UPDATES_ENABLED = false;" in background,
                "remote blocklist updates must remain disabled")
        require("const SIGNED_UPDATES_ENABLED = false;" in background,
                "signed updates must remain disabled")
        require('typeof url !== "string" || !url || url.length > 8192' in background,
                "media URL must have a length and type bound")
        require('!["http:", "https:"].includes(mediaUrl.protocol)' in background,
                "media fetch must reject non-HTTP(S) URL schemes")
        require("mediaUrl.username || mediaUrl.password" in background,
                "media fetch must reject credential-bearing URLs")
        require('fetch(url, { credentials: "omit", referrerPolicy: "no-referrer", cache: "no-store" })' in background,
                "media fetch must omit credentials and referrer")

        for forbidden_api in ("navigator.sendBeacon", "new WebSocket", "new EventSource"):
            for source_path in files:
                if source_path.endswith((".js", ".mjs")) and not source_path.startswith("vendor/"):
                    source_text = archive.read(source_path).decode("utf-8", "ignore")
                    require(forbidden_api not in source_text,
                            f"unexpected telemetry/stream API in {source_path}: {forbidden_api}")
        require("NudeNet" not in " ".join(files), "NudeNet path leaked into package")
        require("third_party_licenses/notsosafety/CREDITS.jsonl.gz" not in files,
                "non-required third-party model credits archive must not ship")
        model_provenance = json.loads(archive.read("model_provenance.json"))
        credits_record = model_provenance.get("notices", {}).get("credits", {})
        require(credits_record.get("included_in_candidate") is False,
                "model provenance must mark credits archive as excluded")
        require(credits_record.get("path") is None,
                "excluded model credits archive must not claim an in-package path")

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
        inactive_files = (
            "engine.js", "model_owen_xs.js",
            "provider_factory_experimental.js", "provider_factory_public.js",
            "ai_config_notsosafety_experimental.js", "ai_config_owen_xs.js",
            "candidate_adapter_experimental.js", "engine_owen_xs.js",
            "context_intelligence.js", "temporal_moderation.js",
            "bulk_import.js",
            "demo.html", "demo.js", "demo.css",
        )
        for inactive in inactive_files:
            require(inactive not in files, f"inactive candidate file shipped: {inactive}")

        status = json.loads(archive.read("DISTRIBUTION_STATUS.json"))
        model_status = json.loads(archive.read("MODEL_DISTRIBUTION_STATUS.json"))
        require(status.get("public_distribution_authorized") is False, "distribution status flag changed")
        require(model_status.get("public_distribution_authorized") is False, "model status flag changed")

        notices = archive.read("THIRD_PARTY_NOTICES.md").decode("utf-8")
        for term in ("Apache-2.0", "ONNX Runtime Web", "MPL-2.0", "AGPL-3.0",
                     "training-data review", "no bundled adult-domain data"):
            require(term.lower() in notices.lower(), f"third-party notice missing {term}")

        privacy = archive.read("PRIVACY_NOTICE.md").decode("utf-8").lower()
        for term in ("runs locally", "original media url", "30-day maximum age",
                     "media url", "not uploaded", "operator's legal identity"):
            require(term in privacy, f"privacy notice missing {term}")
        for term in ("100,000", "characters total", "8,192 characters", "remote blocklist updates and signed updates are disabled",
                     "engineering disclosure only", "not a published privacy policy"):
            require(term in privacy, f"candidate privacy disclosure missing {term}")
        for misleading in ("stevenblack domain data is included", "oisd list is included",
                           "remote blocklist updates are enabled"):
            require(misleading not in privacy, f"stale privacy claim remains: {misleading}")

        package_records = metadata.get("members", [])
        require(len(package_records) == len(infos), "member manifest count mismatch")
        records = {r.get("path"): r for r in package_records}
        require(set(records) == files, "member manifest paths do not match ZIP")
        for path in names:
            data = archive.read(path)
            record = records[path]
            require(record.get("size_bytes") == len(data), f"member size mismatch: {path}")
            require(record.get("sha256") == sha(data), f"member hash mismatch: {path}")

    # The repository's store-facing draft must describe the same candidate
    # behavior and must remain visibly unpublished until independent review.
    store_policy_path = ROOT / "store" / "privacy.html"
    require(store_policy_path.is_file(), "store privacy review draft is missing")
    store_policy = store_policy_path.read_text(encoding="utf-8").lower()
    for term in ("engineering review draft", "100,000 characters total", "8,192",
                 "30-day maximum age", "remote blocklist updates and signed updates are disabled",
                 "no default adult-domain list is bundled", "public distribution remains unauthorized"):
        require(term in store_policy, f"store privacy draft missing {term}")
    for misleading in ("stevenblack hosts is included", "domain data from stevenblack hosts is included",
                       "optional remote blocklist", "does not read page text"):
        require(misleading not in store_policy, f"stale store privacy claim remains: {misleading}")

    with zipfile.ZipFile(SOURCE) as source:
        require(source.testzip() is None, "source ZIP CRC failure")
        source_names = set(source.namelist())
        source_required = {
            "README_CORRESPONDING_SOURCE.md", "SOURCE_ARCHIVE_MANIFEST.json",
            "LICENSE", "build.py", "model_approval.json",
            "tools/build_ai_review_candidate.py", "tools/ai_review_candidate_test.py",
            "tools/generate_candidate_icons.py", "tools/update_psl_data.py",
            "vendor/public_suffix_list/public_suffix_list.dat",
            "extension/manifest.json", "extension/offscreen.js",
            "extension/vendor/public_suffix_list/LICENSE",
            "extension/model_notsosafety.js", "extension/THIRD_PARTY_NOTICES.md",
            "extension/PRIVACY_NOTICE.md", "extension/MODIFICATIONS.md",
            "extension/third_party_licenses/notsosafety/LICENSE",
            "extension/third_party_licenses/notsosafety/NOTICE",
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

        # The generated Public Suffix List derivative must ship with its
        # exact upstream source snapshot, generator, and MPL notice.
        psl_path = "vendor/public_suffix_list/public_suffix_list.dat"
        psl_snapshot = source.read(psl_path)
        require(sha(psl_snapshot) == "8fbacf569307c10b03a6e0a751722f853e88522af788ae9052b26e02ef7af0c2",
                "corresponding-source PSL snapshot hash mismatch")
        psl_generator = source.read("tools/update_psl_data.py").decode("utf-8")
        require("d55ac0cfb7319178f9a0fa26a12a5d259a553226" in psl_generator,
                "PSL generator upstream revision missing")
        require("8fbacf569307c10b03a6e0a751722f853e88522af788ae9052b26e02ef7af0c2" in psl_generator,
                "PSL generator expected source hash missing")
        require("extension/vendor/public_suffix_list/LICENSE" in source_names,
                "PSL MPL-2.0 licence text missing from corresponding source")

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
