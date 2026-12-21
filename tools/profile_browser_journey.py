#!/usr/bin/env python3
"""Sprint 34.5 honest profile journey runner.

This script runs the available module-level profile checks and records browser
automation status. It does not claim browser verification unless a real browser
automation dependency is available.
"""

import json
import shutil
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPORT = ROOT / "tools" / "sprint34_profile_journey_report.json"

checks = []
try:
    result = subprocess.run(
        ["bun", "tools/user_journey_check.mjs"],
        cwd=ROOT,
        capture_output=True,
        text=True,
        timeout=120,
    )
    checks.append({
        "name": "user_journey_check.mjs",
        "passed": result.returncode == 0,
        "stdout": result.stdout.strip(),
        "stderr": result.stderr.strip(),
    })
except Exception as exc:
    checks.append({"name": "user_journey_check.mjs", "passed": False, "error": str(exc)})

browsers = {
    "edge": shutil.which("msedge") or shutil.which("microsoft-edge"),
    "chrome": shutil.which("chrome") or shutil.which("google-chrome"),
}
playwright_available = False
try:
    import playwright  # noqa: F401
    playwright_available = True
except Exception:
    playwright_available = False

report = {
    "browser_automation_available": playwright_available,
    "browsers_found": browsers,
    "checks": checks,
    "status": "BROWSER_AUTOMATION_BLOCKED" if not playwright_available else "READY_FOR_BROWSER_AUTOMATION",
    "note": "Module checks are not browser verification.",
}
REPORT.write_text(json.dumps(report, indent=2), encoding="utf-8")
print(json.dumps(report, indent=2))
