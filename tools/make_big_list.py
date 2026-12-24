"""Build the big adult domain ruleset for the package.

Run from the guardian folder:  python tools/make_big_list.py

It downloads two free adult lists, keeps the domains, drops the 150 curated
sites (they get the block page with the site name), and writes:

  extension/rules/adult.json       a static declarativeNetRequest ruleset
  extension/blocklist-meta.json    the count, for the settings page

Why a static ruleset: Chrome allows 5000 dynamic rules and only 1000 regex
rules. A static ruleset carries these rules without any JavaScript, and the
browser compiles it at load. About 500,000 domains become about 500 rules.

Why a big list at all: a list can never hold the whole internet. The curated
list covers the sites most people meet. This list covers the long tail. The
adult words and the AI picture check cover the rest.
"""

from __future__ import annotations

import hashlib
import json
import os
import re
import urllib.request
from datetime import date, datetime, timezone

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EXT = os.path.join(BASE, "extension")
CURATED = os.path.join(EXT, "blocklist.txt")
OUT_RULES = os.path.join(EXT, "rules", "adult.json")
OUT_META = os.path.join(EXT, "blocklist-meta.json")

SOURCES = [
    (
        "StevenBlack/hosts porn-only",
        "https://raw.githubusercontent.com/StevenBlack/hosts/"
        "a32cbe1bc579091a6250b3907702669ad879bd1b/"
        "alternates/porn-only/hosts",
        "hosts",
        "a32cbe1bc579091a6250b3907702669ad879bd1b",
    ),
    (
        "oisd nsfw",
        "https://nsfw.oisd.nl/domainswild",
        "plain",
        None,  # Mutable endpoint; downloaded bytes are fingerprinted below.
    ),
]

CHUNK = 1000  # domains per rule
PRIORITY = 80  # under the curated list (100), over nothing

HOST_RE = re.compile(r"^[a-z0-9-]+(\.[a-z0-9-]+)+$")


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
    """Read a hosts file, an adblock file, or a plain domain file."""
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
        elif line.startswith("||"):  # "||site.com^"
            name = norm(line[2:-1] if line.endswith("^") else line[2:])
        else:  # a plain domain, or "*.site.com"
            name = norm(line[2:] if line.startswith("*.") else line)
        if name:
            out.add(name)
    return out


def main() -> None:
    known = curated()
    domains: set[str] = set()
    source_records = []
    for title, url, kind, revision in SOURCES:
        print(f"reading {title}: {url}")
        req = urllib.request.Request(url, headers={"User-Agent": "PornGuardAI/1.0"})
        with urllib.request.urlopen(req, timeout=180) as res:
            raw = res.read()
        source_text = raw.decode("utf-8", "replace")
        found = parse(kind, source_text)
        source_records.append(
            {
                "name": title,
                "url": url,
                "upstream_revision": revision,
                "sha256": hashlib.sha256(raw).hexdigest(),
                "bytes": len(raw),
                "parsed_domains": len(found),
            }
        )
        print(f"  {len(found)} domains; sha256={source_records[-1]['sha256']}")
        domains |= found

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

    meta = {
        "count": len(ordered),
        "rules": len(rules),
        "updated": date.today().isoformat(),
        "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        "sources": [title for title, _, _, _ in SOURCES],
        "source_records": source_records,
    }
    with open(OUT_META, "w", encoding="utf-8", newline="\n") as fh:
        json.dump(meta, fh, indent=2)
        fh.write("\n")

    print(
        f"wrote {os.path.relpath(OUT_RULES, BASE)}: "
        f"{len(ordered)} domains in {len(rules)} rules, "
        f"{os.path.getsize(OUT_RULES) / 1024 / 1024:.1f} MB"
    )
    print(f"wrote {os.path.relpath(OUT_META, BASE)}")


if __name__ == "__main__":
    main()
