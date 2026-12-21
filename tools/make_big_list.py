"""Build the big adult domain ruleset for the package.

Run from the guardian folder:  python tools/make_big_list.py

The build reads only locally stored, hash-verified third-party snapshots.
It never downloads lists during packaging. If a snapshot is missing or its
SHA-256 differs from the recorded value, the build fails closed.

Inputs:
  third_party_data/stevenblack_hosts_porn-only.txt  (StevenBlack commit 8f043bbc...)
  third_party_data/oisd_nsfw_domainswild.txt        (OISD nsfw domainswild)

Outputs:
  extension/rules/adult.json       static declarativeNetRequest ruleset
  extension/blocklist-meta.json    count and provenance summary
  tools/blocklist_provenance.json  full provenance record (counts, hashes)
"""

from __future__ import annotations

import hashlib
import json
import os
import re
from datetime import datetime, timezone

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EXT = os.path.join(BASE, "extension")
CURATED = os.path.join(EXT, "blocklist.txt")
OUT_RULES = os.path.join(EXT, "rules", "adult.json")
OUT_META = os.path.join(EXT, "blocklist-meta.json")
PROVENANCE = os.path.join(BASE, "tools", "blocklist_provenance.json")
SOURCES_META = os.path.join(BASE, "tools", "blocklist_sources.json")

CHUNK = 1000
PRIORITY = 80

HOST_RE = re.compile(r"^[a-z0-9-]+(\.[a-z0-9-]+)+$")


def sha256_file(path: str) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def curated() -> set[str]:
    if not os.path.exists(CURATED):
        return set()
    with open(CURATED, encoding="utf-8") as fh:
        return {line.strip().lower() for line in fh if line.strip() and not line.startswith("#")}


def norm(raw: str) -> str:
    name = raw.strip().lower().rstrip(".")
    if not name or name == "localhost":
        return ""
    if not HOST_RE.match(name) or len(name) > 253:
        return ""
    return name


def parse(kind: str, text: str) -> set[str]:
    out: set[str] = set()
    for line in text.splitlines():
        line = line.strip()
        if not line or line.startswith(("#", "!", ";")):
            continue
        if kind == "hosts":
            parts = line.split()
            if len(parts) < 2 or parts[0] not in ("0.0.0.0", "127.0.0.1"):
                continue
            name = norm(parts[1])
        elif line.startswith("||"):
            name = norm(line[2:-1] if line.endswith("^") else line[2:])
        else:
            name = norm(line[2:] if line.startswith("*.") else line)
        if name:
            out.add(name)
    return out


def load_sources() -> list[dict]:
    with open(SOURCES_META, encoding="utf-8") as fh:
        data = json.load(fh)
    # Support both list and dict forms.
    if isinstance(data, dict):
        entries = []
        for key, value in data.items():
            if isinstance(value, dict):
                value = dict(value)
                value.setdefault("key", key)
                entries.append(value)
        return entries
    return data


def main() -> None:
    sources_meta = load_sources()
    known = curated()
    domains: set[str] = set()
    source_records = []

    for src in sources_meta:
        rel_path = src["path"]
        abs_path = os.path.join(BASE, rel_path)
        if not os.path.exists(abs_path):
            raise SystemExit(f"FAIL CLOSED: missing snapshot {rel_path}")

        actual_hash = sha256_file(abs_path)
        expected_hash = src["sha256"]
        if actual_hash != expected_hash:
            raise SystemExit(
                f"FAIL CLOSED: hash mismatch for {rel_path}: "
                f"expected {expected_hash}, got {actual_hash}"
            )

        with open(abs_path, encoding="utf-8", errors="replace") as fh:
            text = fh.read()

        found = parse(src["kind"], text)
        print(f"reading {src['title']}: {rel_path} -> {len(found)} domains")
        domains |= found
        source_records.append({
            "key": src.get("key"),
            "title": src["title"],
            "source_url": src["source_url"],
            "commit": src.get("commit"),
            "snapshot_version": src.get("snapshot_version"),
            "path": rel_path,
            "sha256": actual_hash,
            "acquired_utc": src["acquired_utc"],
            "kind": src["kind"],
            "parsed_domain_count": len(found),
        })

    domains -= known
    ordered = sorted(domains)

    rules = []
    for start in range(0, len(ordered), CHUNK):
        rules.append(
            {
                "id": len(rules) + 1,
                "priority": PRIORITY,
                "action": {"type": "redirect", "redirect": {"extensionPath": "/blocked.html"}},
                "condition": {
                    "requestDomains": ordered[start : start + CHUNK],
                    "resourceTypes": ["main_frame"],
                },
            }
        )

    os.makedirs(os.path.dirname(OUT_RULES), exist_ok=True)
    with open(OUT_RULES, "w", encoding="utf-8", newline="\n") as fh:
        json.dump(rules, fh, separators=(",", ":"))

    rules_sha256 = sha256_file(OUT_RULES)
    output_sha256 = rules_sha256

    meta = {
        "count": len(ordered),
        "rules": len(rules),
        "updated": datetime.now(timezone.utc).date().isoformat(),
        "sources": [s["title"] for s in source_records],
        "provenance": "tools/blocklist_provenance.json",
    }
    with open(OUT_META, "w", encoding="utf-8", newline="\n") as fh:
        json.dump(meta, fh, indent=2)
        fh.write("\n")

    provenance = {
        "generated_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "build_script": "tools/make_big_list.py",
        "curated_excluded_count": len(known),
        "final_rule_count": len(ordered),
        "rules_file": "extension/rules/adult.json",
        "rules_sha256": output_sha256,
        "rules_file_size_bytes": os.path.getsize(OUT_RULES),
        "meta_file": "extension/blocklist-meta.json",
        "sources": source_records,
        "deterministic": True,
        "live_download": False,
    }
    with open(PROVENANCE, "w", encoding="utf-8", newline="\n") as fh:
        json.dump(provenance, fh, indent=2)
        fh.write("\n")

    print(
        f"wrote {os.path.relpath(OUT_RULES, BASE)}: "
        f"{len(ordered)} domains in {len(rules)} rules, "
        f"{os.path.getsize(OUT_RULES) / 1024 / 1024:.1f} MB"
    )
    print(f"wrote {os.path.relpath(OUT_META, BASE)}")
    print(f"wrote {os.path.relpath(PROVENANCE, BASE)}")


if __name__ == "__main__":
    main()
