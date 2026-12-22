#!/usr/bin/env python3
"""Static privacy/data-flow inventory for the extension source tree.

This deliberately reports API names, file paths, line numbers and counts only.
It never prints page URLs, blocklist entries, image URLs or source-line content.
The scan is lexical, not proof of runtime network behavior.
"""

from __future__ import annotations

import hashlib
import json
import re
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
EXT = ROOT / "extension"
OUT = ROOT / "reports" / "privacy_source_scan.json"

SOURCE_SUFFIXES = {".js", ".mjs", ".html", ".css", ".json"}
EXCLUDED_DATA = {
    "rules/adult.json",
    "blocklist.txt",
    "blocklist-meta.json",
    "psl_data.js",
}
PATTERNS = {
    "chrome_storage_local": re.compile(r"chrome\\.storage\\.local"),
    "chrome_storage_sync": re.compile(r"chrome\\.storage\\.sync"),
    "chrome_storage_session": re.compile(r"chrome\\.storage\\.session"),
    "browser_storage_local": re.compile(r"browser\\.storage\\.local"),
    "browser_storage_sync": re.compile(r"browser\\.storage\\.sync"),
    "indexeddb": re.compile(r"\\bindexedDB\\b", re.IGNORECASE),
    "localstorage": re.compile(r"\\blocalStorage\\b"),
    "sessionstorage": re.compile(r"\\bsessionStorage\\b"),
    "fetch_calls": re.compile(r"\\bfetch\\s*\\("),
    "xmlhttprequest": re.compile(r"\\bXMLHttpRequest\\b"),
    "websocket": re.compile(r"\\bWebSocket\\b"),
    "send_beacon": re.compile(r"\\bsendBeacon\\b"),
    "event_source": re.compile(r"\\bEventSource\\b"),
}
URL_PATTERN = re.compile(r"https?://([^/'\"\\s)]+)", re.IGNORECASE)


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def main() -> int:
    if not EXT.is_dir():
        raise SystemExit(f"Missing extension directory: {EXT}")

    totals = {key: 0 for key in PATTERNS}
    locations: dict[str, list[dict]] = defaultdict(list)
    scanned = []
    external_url_literal_count = 0
    external_url_hosts = set()

    for path in sorted(EXT.rglob("*")):
        if not path.is_file() or path.suffix.lower() not in SOURCE_SUFFIXES:
            continue
        relative = path.relative_to(EXT).as_posix()
        if relative in EXCLUDED_DATA:
            continue
        try:
            text = path.read_text(encoding="utf-8")
        except (UnicodeDecodeError, OSError):
            continue
        lines = text.splitlines()
        scanned.append({"path": relative, "sha256": sha256(path), "bytes": path.stat().st_size})

        for key, pattern in PATTERNS.items():
            line_hits = []
            for line_number, line in enumerate(lines, start=1):
                count = len(pattern.findall(line))
                if count:
                    totals[key] += count
                    line_hits.append({"line": line_number, "count": count})
            if line_hits:
                locations[key].append({"file": relative, "hits": line_hits})

        for match in URL_PATTERN.finditer(text):
            external_url_literal_count += 1
            # Count unique host literals only; do not write host names or paths.
            external_url_hosts.add(match.group(1).split(":")[0].lower())

    manifest_path = EXT / "manifest.json"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    report = {
        "schema_version": 1,
        "status": "STATIC_SOURCE_SCAN_ONLY_NOT_RUNTIME_PRIVACY_APPROVAL",
        "scan_scope": "extension source files with suffixes .js, .mjs, .html, .css, .json; blocklist/PSL data excluded",
        "files_scanned": len(scanned),
        "source_files": scanned,
        "api_totals": totals,
        "locations": dict(locations),
        "external_url_literal_count": external_url_literal_count,
        "distinct_external_url_host_literal_count": len(external_url_hosts),
        "external_url_host_names_emitted": False,
        "manifest_permissions": manifest.get("permissions", []),
        "manifest_optional_permissions": manifest.get("optional_permissions", []),
        "manifest_host_permissions": manifest.get("host_permissions", []),
        "all_urls_host_permission": "<all_urls>" in manifest.get("host_permissions", []),
        "limitations": [
            "Lexical source scan does not observe runtime requests or redirects.",
            "Packaged ZIP must be scanned separately to establish exact package correspondence.",
            "Live Chrome and Edge network observation on clean browser profiles is still required.",
            "A zero count for an API name does not prove the absence of equivalent behavior through another API."
        ]
    }
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(report, indent=2) + "\\n", encoding="utf-8")
    print(f"privacy source scan: {len(scanned)} files")
    print("API totals: " + json.dumps(totals, sort_keys=True))
    print(f"literal external URL count: {external_url_literal_count}; distinct hosts redacted")
    print(f"<all_urls> host permission: {report['all_urls_host_permission']}")
    print(f"report: {OUT.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
