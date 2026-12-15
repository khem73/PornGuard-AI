"""Write the block list as a JSON file for free hosting.

The extension can read this file from any HTTPS address every 12 hours, so a new
adult site is blocked without a new release. The packaged list always stays as
the fallback.

Usage (from the guardian folder):
    python tools/make_blocklist_json.py
It writes dist/blocklist.json.
"""

from __future__ import annotations

import datetime
import json
import os

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SOURCE = os.path.join(BASE, "blocklist.txt")
MANIFEST = os.path.join(BASE, "extension", "manifest.json")
OUT = os.path.join(BASE, "dist", "blocklist.json")


def read_domains() -> list[str]:
    domains: list[str] = []
    with open(SOURCE, encoding="utf-8") as fh:
        for line in fh:
            text = line.strip().lower()
            if not text or text.startswith("#") or "." not in text:
                continue
            if text not in domains:
                domains.append(text)
    return domains


def main() -> int:
    with open(MANIFEST, encoding="utf-8") as fh:
        version = json.load(fh).get("version", "0.0.0")

    domains = read_domains()
    payload = {
        "name": "PornGuard AI block list",
        "version": version,
        "updated": datetime.date.today().isoformat(),
        "count": len(domains),
        "domains": domains,
    }

    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w", encoding="utf-8") as fh:
        json.dump(payload, fh, indent=1)
        fh.write("\n")

    size = os.path.getsize(OUT)
    print(f"wrote {os.path.relpath(OUT, BASE)}: {len(domains)} domains, {size / 1024:.1f} KB")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
