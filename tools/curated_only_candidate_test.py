#!/usr/bin/env python3
"""Fail-closed checks for the user-configured-only, model-free review candidate.

This checks the exact ZIP and corresponding-source archive produced by
tools/build_curated_only_public.py. It does not certify legal ownership,
third-party rights, AI accuracy, or distribution authorization.
"""

from __future__ import annotations

import hashlib
import json
import os
import re
import struct
import sys
import traceback
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DIST = ROOT / "dist"
sys.path.insert(0, str(ROOT))


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def load_json(data: bytes, label: str) -> dict:
    value = json.loads(data.decode("utf-8"))
    if not isinstance(value, dict):
        raise AssertionError(f"{label} must be a JSON object")
    return value


def check_png_dimensions(data: bytes, label: str) -> tuple[int, int]:
    if len(data) < 24 or data[:8] != b"\x89PNG\r\n\x1a\n":
        raise AssertionError(f"{label}: invalid PNG signature")
    width, height = struct.unpack(">II", data[16:24])
    if width != height or width not in (16, 32, 48, 128):
        raise AssertionError(f"{label}: unexpected PNG dimensions {width}x{height}")
    return width, height


def main() -> int:
    candidates = sorted(DIST.glob("pornguard-ai-*-public-beta-user-configured-only.zip"))
    if len(candidates) != 1:
        raise AssertionError(f"expected exactly one user-configured-only candidate ZIP, found {len(candidates)}")
    package = candidates[0]
    version = package.name.split("-")[2]

    package_manifest_path = DIST / f"pornguard-ai-{version}-public-beta-user-configured-only-package-manifest.json"
    source_archive_path = DIST / f"pornguard-ai-{version}-public-beta-user-configured-only-corresponding-source.zip"
    sidecar_path = Path(str(package) + ".sha256")

    assert package.is_file(), "candidate ZIP missing"
    assert package_manifest_path.is_file(), "package-to-source manifest missing"
    assert source_archive_path.is_file(), "corresponding-source archive missing"
    assert sidecar_path.is_file(), "ZIP SHA-256 sidecar missing"

    package_sha = sha256_file(package)
    sidecar_text = sidecar_path.read_text(encoding="utf-8").strip()
    assert sidecar_text.split()[0] == package_sha, "ZIP SHA-256 sidecar mismatch"

    package_manifest = json.loads(package_manifest_path.read_text(encoding="utf-8"))
    assert package_manifest.get("status") == "INSPECTION_EVIDENCE_ONLY_NOT_RELEASE_AUTHORIZATION"
    assert package_manifest.get("package_sha256") == package_sha
    assert package_manifest.get("package_name") == package.name
    assert package_manifest.get("package_bytes") == package.stat().st_size
    assert package_manifest.get("corresponding_source_archive") == source_archive_path.name
    assert package_manifest.get("corresponding_source_archive_sha256") == sha256_file(source_archive_path)

    with zipfile.ZipFile(package) as zf:
        infos = [info for info in zf.infolist() if not info.is_dir()]
        names = {info.filename for info in infos}
        assert len(names) == len(infos), "duplicate ZIP member paths are forbidden"

        required = {
            "manifest.json",
            "LICENSE",
            "THIRD_PARTY_NOTICES.md",
            "MODIFICATIONS.md",
            "PRIVACY_NOTICE.md",
            "DISTRIBUTION_STATUS.json",
            "CANDIDATE_ASSET_PROVENANCE.json",
            "blocklist.txt",
            "blocklist-meta.json",
            "blocklist-provenance.json",
            "rules/adult.json",
            "third_party_licenses/public_suffix_list-LICENSE.txt",
            "icons/icon16.png",
            "icons/icon32.png",
            "icons/icon48.png",
            "icons/icon128.png",
        }
        missing = sorted(required - names)
        assert not missing, f"required ZIP files missing: {missing}"

        forbidden_exact = {
            "MODEL_DISTRIBUTION_STATUS.json",
            "model_provenance.json",
            "third_party_licenses/oisd-LICENSE.txt",
            "third_party_licenses/StevenBlack-hosts-license.txt",
        }
        forbidden = sorted(
            name for name in names
            if name in forbidden_exact
            or name.startswith("models/")
            or name.startswith("vendor/ort/")
            or name.startswith("third_party_licenses/notsosafety/")
            or name.lower().endswith((".onnx", ".wasm"))
        )
        assert not forbidden, f"excluded model/imported-feed files remain: {forbidden}"

        manifest = load_json(zf.read("manifest.json"), "manifest")
        assert manifest.get("manifest_version") == 3
        assert "user-configured" in manifest.get("name", "").lower()
        assert "no ai" in manifest.get("name", "").lower()
        assert "no bundled adult-domain list" in manifest.get("description", "").lower()
        assert "AI media detection" in manifest.get("description", "")
        assert "offscreen" not in manifest.get("permissions", [])
        assert manifest.get("declarative_net_request", {}).get("rule_resources"), "DNR ruleset missing"
        for resource in manifest["declarative_net_request"]["rule_resources"]:
            if resource.get("id") == "adult":
                assert resource.get("enabled") is False, "adult rules must remain disabled by default"

        status = load_json(zf.read("DISTRIBUTION_STATUS.json"), "distribution status")
        assert status.get("public_distribution_authorized") is False
        assert status.get("status") == "REVIEW_CANDIDATE_ONLY"

        # The no-AI candidate must not inspect or capture media, including
        # when browser storage contains an old model-enabled setting.
        content_script = zf.read("content.js").decode("utf-8")
        assert "let aiUnavailable = true;" in content_script
        assert "aiUnavailable = false;" not in content_script
        assert "if (settings.blockAdult && !aiUnavailable)" in content_script
        assert "function applyVisibleKeywordBlocks()" in content_script
        assert "function enforceTitleKeywords()" in content_script
        assert "function customUrlText()" in content_script
        assert "function reportNotScanned()" in content_script

        background_script = zf.read("background.js").decode("utf-8")
        assert "fetch(url" not in background_script
        assert "fetch(dataUrl" not in background_script
        assert "chrome.offscreen" not in background_script
        assert "OFFSCREEN_DOCUMENT" not in background_script
        assert "classifyBytes" not in background_script

        # Classify every fetch call in packaged JavaScript. The only permitted
        # fetches in this profile are reads of packaged extension-local files.
        for info in infos:
            if not info.filename.endswith(".js"):
                continue
            source = zf.read(info.filename).decode("utf-8", errors="replace")
            for match in re.finditer(r"\bfetch\s*\(\s*([^,\n]+)", source):
                first_argument = match.group(1).strip()
                assert first_argument.startswith("chrome.runtime.getURL("), (
                    f"non-local fetch call in {info.filename}: {first_argument[:60]}"
                )
            forbidden_network_api = re.search(
                r"\bnew\s+(?:XMLHttpRequest|WebSocket|EventSource)\b|\.sendBeacon\s*\(",
                source,
            )
            assert not forbidden_network_api, f"unexpected network API in {info.filename}"

        privacy_notice = zf.read("PRIVACY_NOTICE.md").decode("utf-8").lower()
        for term in (
            "page url, hostname, path, query and fragment",
            "document.title",
            "visible text nodes",
            "does not retrieve those media urls",
            "remote blocklist updates and signed updates are disabled",
            "chrome.storage.local",
            "review candidate only",
        ):
            assert term.lower() in privacy_notice, f"privacy notice missing disclosure: {term}"

        notices = zf.read("THIRD_PARTY_NOTICES.md").decode("utf-8").lower()
        assert "oisd" not in notices and "stevenblack" not in notices
        assert "no imported third-party" in notices
        assert "ai image and video classification are unavailable" in notices
        modifications = zf.read("MODIFICATIONS.md").decode("utf-8").lower()
        assert "date: 24 december 2026" in modifications
        assert "empty placeholder" in modifications
        assert "zero bundled adult-domain rules" in modifications
        assert "historical project-curated domain inputs" in modifications
        assert "technical evidence, not a legal" in modifications


        meta = load_json(zf.read("blocklist-meta.json"), "blocklist metadata")
        provenance = load_json(zf.read("blocklist-provenance.json"), "blocklist provenance")
        assert meta.get("count") == 0
        assert meta.get("rules") == 0
        assert meta.get("sources") == []
        assert meta.get("default_domain_list_included") is False
        assert provenance.get("sources") == []
        assert provenance.get("final_rule_count") == 0
        assert provenance.get("blocklist_input_size_bytes") == 0
        assert provenance.get("blocklist_input_sha256") == sha256_bytes(b"")
        assert provenance.get("third_party_domain_feeds_included") is False
        assert provenance.get("default_domain_list_included") is False

        rules = json.loads(zf.read("rules/adult.json").decode("utf-8"))
        assert isinstance(rules, list) and rules == [], "bundled adult-domain rules must be empty"
        domains = []
        raw_list_bytes = zf.read("blocklist.txt")
        assert raw_list_bytes == b"", "bundled default blocklist must be empty"
        assert len(domains) == meta.get("count") == provenance.get("final_rule_count") == 0

        asset_record = load_json(zf.read("CANDIDATE_ASSET_PROVENANCE.json"), "candidate asset provenance")
        assert asset_record.get("generator") == "tools/generate_candidate_icons.py"
        assert len(asset_record.get("assets", [])) == 4
        for item in asset_record["assets"]:
            path = item["path"]
            assert path in names
            image_data = zf.read(path)
            assert sha256_bytes(image_data) == item["sha256"]
            check_png_dimensions(image_data, path)

        # Verify every package member against the member-level manifest.
        member_records = package_manifest.get("package_files", [])
        assert len(member_records) == len(infos), "package file manifest member count mismatch"
        record_by_path = {item.get("path"): item for item in member_records}
        assert set(record_by_path) == names, "package file manifest paths differ from ZIP"
        for info in infos:
            data = zf.read(info.filename)
            record = record_by_path[info.filename]
            assert record.get("size_bytes") == len(data), f"member size mismatch: {info.filename}"
            assert record.get("sha256") == sha256_bytes(data), f"member hash mismatch: {info.filename}"
            source_path = record.get("source_path")
            if source_path:
                source_file = ROOT / source_path
                assert source_file.is_file(), f"mapped source missing: {source_path}"
                assert record.get("source_sha256") == sha256_file(source_file), f"source hash mismatch: {source_path}"

    with zipfile.ZipFile(source_archive_path) as source_zip:
        source_names = set(source_zip.namelist())
        source_required = {
            "LICENSE",
            "build.py",
            "extension/LICENSE",
            "tools/build_curated_only_public.py",
            "tools/generate_candidate_icons.py",
            "extension/PRIVACY_NOTICE_CURATED_ONLY.md",
        }
        missing = sorted(source_required - source_names)
        assert not missing, f"corresponding source archive missing paths: {missing}"
        excluded_source_data = {
            "extension/blocklist.txt",
            "extension/rules/adult.json",
            "extension/THIRD_PARTY_NOTICES.md",
            "extension/MODIFICATIONS.md",
            "extension/third_party_licenses/oisd-LICENSE.txt",
            "extension/third_party_licenses/StevenBlack-hosts-license.txt",
            "extension/icons/icon16.png",
            "extension/icons/icon32.png",
            "extension/icons/icon48.png",
            "extension/icons/icon128.png",
        }
        assert not (excluded_source_data & source_names), "historical domain data/combined rules remain in source archive"
        assert not any(
            name.startswith("extension/third_party_licenses/notsosafety/")
            for name in source_names
        ), "model licence directory must not be in the no-AI corresponding-source archive"
        for record in package_manifest.get("package_files", []):
            source_path = record.get("source_path")
            if source_path:
                assert source_path in source_names, f"mapped source is absent from source archive: {source_path}"
            else:
                assert record.get("transformer"), f"generated package member lacks a source transformer: {record.get('path')}"

    print(json.dumps({
        "status": "PASS — INSPECTION ONLY; NOT LEGAL CLEARANCE OR DISTRIBUTION AUTHORIZATION",
        "package": package.name,
        "package_sha256": package_sha,
        "package_bytes": package.stat().st_size,
        "package_members": len(infos),
        "compiled_domain_count": len(domains),
        "compiled_rule_count": len(rules),
        "candidate_assets": asset_record.get("assets", []),
        "source_archive_file_count": len(source_names),
        "source_archive": source_archive_path.name,
        "source_archive_sha256": sha256_file(source_archive_path),
        "source_archive_bytes": source_archive_path.stat().st_size,
        "public_distribution_authorized": False,
        "training_data_cleared": False,
        "ai_accuracy_established": False,
    }, indent=2))
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except Exception as exc:
        print(f"FAIL: {type(exc).__name__}: {exc}", file=sys.stderr)
        traceback.print_exc()
        raise SystemExit(1)
