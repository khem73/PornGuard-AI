#!/usr/bin/env python3
"""Lexically scan the exact packaged extension ZIP for privacy/data-flow APIs.

The report contains file paths, line numbers and counts only. It does not emit
URL values, host names, page text, blocklist entries or source-line contents.
This is not a runtime network capture or a legal privacy approval.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import zipfile
from collections import defaultdict
from pathlib import PurePosixPath

PATTERNS = {
    "chrome_storage_local": re.compile(r"chrome\.storage\.local"),
    "chrome_storage_sync": re.compile(r"chrome\.storage\.sync"),
    "chrome_storage_session": re.compile(r"chrome\.storage\.session"),
    "browser_storage_local": re.compile(r"browser\.storage\.local"),
    "browser_storage_sync": re.compile(r"browser\.storage\.sync"),
    "indexeddb": re.compile(r"\bindexedDB\b", re.IGNORECASE),
    "localstorage": re.compile(r"\blocalStorage\b"),
    "sessionstorage": re.compile(r"\bsessionStorage\b"),
    "fetch_calls": re.compile(r"\bfetch\s*\("),
    "xmlhttprequest": re.compile(r"\bXMLHttpRequest\b"),
    "websocket": re.compile(r"\bWebSocket\b"),
    "send_beacon": re.compile(r"\bsendBeacon\b"),
    "event_source": re.compile(r"\bEventSource\b"),
}
URL_PATTERN = re.compile(r"https?://([^/'\"\s)]+)", re.IGNORECASE)
SOURCE_SUFFIXES = {".js", ".mjs", ".html", ".css", ".json"}


def digest(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("archive", help="exact extension ZIP to scan")
    parser.add_argument("--output", default="reports/privacy_package_scan.json")
    args = parser.parse_args()

    totals = {key: 0 for key in PATTERNS}
    locations: dict[str, list[dict]] = defaultdict(list)
    source_files = []
    url_literal_count = 0
    url_hosts = set()

    with zipfile.ZipFile(args.archive) as zf:
        names = set(zf.namelist())
        for name in sorted(names):
            path = PurePosixPath(name)
            if path.suffix.lower() not in SOURCE_SUFFIXES:
                continue
            try:
                text = zf.read(name).decode("utf-8")
            except (UnicodeDecodeError, KeyError):
                continue
            lines = text.splitlines()
            raw = text.encode("utf-8")
            source_files.append({"path": name, "sha256": digest(raw), "bytes": len(raw)})
            for key, pattern in PATTERNS.items():
                hits = []
                for line_no, line in enumerate(lines, start=1):
                    count = len(pattern.findall(line))
                    if count:
                        totals[key] += count
                        hits.append({"line": line_no, "count": count})
                if hits:
                    locations[key].append({"file": name, "hits": hits})
            for match in URL_PATTERN.finditer(text):
                url_literal_count += 1
                url_hosts.add(match.group(1).split(":")[0].lower())

        if "manifest.json" not in names:
            raise SystemExit("package has no manifest.json")
        manifest = json.loads(zf.read("manifest.json").decode("utf-8"))
        if "options.html" not in names or "options.js" not in names:
            raise SystemExit("package is missing options UI source")

        options_html = zf.read("options.html").decode("utf-8")
        options_js = zf.read("options.js").decode("utf-8")
        if "AI model (experimental)" in options_html or "verifyAndStore" in options_js:
            raise SystemExit("model upload UI/handler is present in model-free package")
        if "local_model_loader.js" in names or "notsosafety_manifest.js" in names:
            raise SystemExit("model storage helper or model manifest is present in model-free package")
        if totals["indexeddb"]:
            raise SystemExit("IndexedDB API remains in model-free candidate package")
        if "third_party_licenses/oisd-LICENSE.txt" in names:
            raise SystemExit("excluded OISD licence file is present")
        if any(p.startswith("models/") or p.startswith("vendor/ort/") for p in names):
            raise SystemExit("model/runtime assets are present in model-free package")

        distribution = json.loads(zf.read("DISTRIBUTION_STATUS.json").decode("utf-8"))
        if distribution.get("public_distribution_authorized") is not False:
            raise SystemExit("public_distribution_authorized must remain false")

        # Verify explicit transformation notice and candidate-generated asset provenance.
        if "MODIFICATIONS.md" not in names:
            raise SystemExit("candidate modification notice is missing")
        if "CANDIDATE_ASSET_PROVENANCE.json" not in names:
            raise SystemExit("candidate asset provenance is missing")
        asset_record = json.loads(zf.read("CANDIDATE_ASSET_PROVENANCE.json").decode("utf-8"))
        if asset_record.get("generator") != "tools/generate_candidate_icons.py":
            raise SystemExit("unexpected candidate icon generator")
        assets = asset_record.get("assets", [])
        if len(assets) != 4:
            raise SystemExit("expected four candidate-generated icons")
        for item in assets:
            icon_path = item.get("path", "")
            if icon_path not in names:
                raise SystemExit(f"generated icon missing from ZIP: {icon_path}")
            if digest(zf.read(icon_path)) != item.get("sha256"):
                raise SystemExit(f"generated icon hash mismatch: {icon_path}")

        notices = zf.read("THIRD_PARTY_NOTICES.md").decode("utf-8")
        required_notice_terms = (
            "BigDargon", "brijrajparmar27", "Clefspeare13",
            "Sinfonietta", "Tiuxo", "creativecommons.org/licenses/by/4.0"
        )
        for term in required_notice_terms:
            if term.lower() not in notices.lower():
                raise SystemExit(f"upstream attribution notice is missing: {term}")

    archive_path = args.archive
    with open(archive_path, "rb") as fh:
        archive_sha = digest(fh.read())
    report = {
        "schema_version": 1,
        "status": "STATIC_EXACT_PACKAGE_SCAN_ONLY_NOT_RUNTIME_PRIVACY_APPROVAL",
        "archive": archive_path,
        "archive_sha256": archive_sha,
        "archive_file_count": len(names),
        "source_files_scanned": len(source_files),
        "source_files": source_files,
        "api_totals": totals,
        "locations": dict(locations),
        "external_url_literal_count": url_literal_count,
        "distinct_external_url_host_literal_count": len(url_hosts),
        "external_url_host_names_emitted": False,
        "manifest_permissions": manifest.get("permissions", []),
        "manifest_host_permissions": manifest.get("host_permissions", []),
        "all_urls_host_permission": "<all_urls>" in manifest.get("host_permissions", []),
        "limitations": [
            "Lexical scan of the ZIP does not observe runtime requests or redirects.",
            "A fetch call can target a local extension resource or an external URL; call sites require classification.",
            "Live Chrome and Edge network observation on clean profiles remains required.",
            "A zero count for one API name does not prove equivalent behavior is absent through another API."
        ]
    }
    output = args.output
    from pathlib import Path
    out = Path(output)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(f"exact-package privacy scan: {len(source_files)} source files")
    print("API totals: " + json.dumps(totals, sort_keys=True))
    print(f"archive_sha256={archive_sha}")
    print(f"host_permissions_all_urls={report['all_urls_host_permission']}")
    print(f"report={output}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
