#!/usr/bin/env python3
import argparse
import asyncio
import os
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
BASE = os.path.dirname(HERE)
if HERE not in sys.path:
    sys.path.insert(0, HERE)

import browser_smoke as bs
import browser_model_free_test as bmft

CHROME = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
bs.edge_path = lambda: CHROME

import json


async def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", default=os.path.join(HERE, "browser_model_free_chrome_report.json"))
    args = parser.parse_args()
    root = tempfile.mkdtemp(prefix="pornguard-mf-chrome-")
    report = {"states": {}}
    await bmft.run_checks(report, root, True)
    checks = bmft.build_checks(report)
    for item in checks:
        name, ok = item[0], item[1]
        detail = item[2] if len(item) > 2 else ""
        print(f"{'PASS' if ok else 'FAIL'} {name}{' - ' + detail if detail and not ok else ''}")
    passed = sum(1 for item in checks if item[1])
    failed = len(checks) - passed
    report["checks"] = [{"name": item[0], "ok": bool(item[1])} for item in checks]
    report["summary"] = {"passed": passed, "failed": failed}
    print(f"\n{passed} passed, {failed} failed")
    with open(args.out, "w", encoding="utf-8") as fh:
        json.dump(report, fh, indent=2)
        fh.write("\n")
    print("report:", args.out)
    # Print pass/fail summary from checks if present.
    checks = report.get("checks", [])
    if checks:
        passed = sum(1 for c in checks if c.get("passed"))
        print(f"{passed}/{len(checks)} checks passed")
    else:
        print("checks:", len(checks))


if __name__ == "__main__":
    asyncio.run(main())
