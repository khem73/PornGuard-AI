"""Scan extension JS for network calls and external URLs."""

from __future__ import annotations

import os
import json

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EXT = os.path.join(ROOT, "extension")

findings = []
for name in sorted(os.listdir(EXT)):
    if not name.endswith(".js"):
        continue
    path = os.path.join(EXT, name)
    with open(path, encoding="utf-8", errors="ignore") as f:
        for i, line in enumerate(f, 1):
            if "fetch(" in line or "XMLHttpRequest" in line or "WebSocket" in line:
                findings.append({"file": name, "line": i, "text": line.strip()[:200]})

report = {"networkCallSites": len(findings), "samples": findings[:50]}
out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "privacy_network_report.json")
with open(out, "w", encoding="utf-8") as f:
    json.dump(report, f, indent=2)
print(f"network call sites: {len(findings)}")
print(f"report: {out}")
