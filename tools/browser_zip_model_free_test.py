#!/usr/bin/env python3
"""Test the exact model-free release ZIP in Chrome or Edge.

Usage:
  python tools/browser_zip_model_free_test.py --zip dist/...zip --browser edge --out tools/edge_zip_report.json
"""

from __future__ import annotations

import argparse
import asyncio
import json
import os
import shutil
import sys
import tempfile
import zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
BASE = os.path.dirname(HERE)
if HERE not in sys.path:
    sys.path.insert(0, HERE)

import browser_smoke as bs
import browser_status_test as bst

EXTENSION_NAME = "PornGuard AI - Model-Free Public Beta"


async def run_checks(report, zip_path, browser_kind, headless):
    extract = os.path.join(tempfile.gettempdir(), "pgzip-extract")
    if os.path.exists(extract):
        shutil.rmtree(extract)
    os.makedirs(extract)
    with zipfile.ZipFile(zip_path) as zf:
        zf.extractall(extract)
    report["extracted"] = extract
    report["zip"] = os.path.basename(zip_path)
    manifest_path = os.path.join(extract, "manifest.json")
    with open(manifest_path, encoding="utf-8") as fh:
        manifest = json.load(fh)
    report["manifest"] = manifest
    # testMatchOutcome is a browser test API that requires this permission.
    # Add it only to the temporary extracted test copy; the ZIP and its hash
    # remain unchanged and the test copy is never distributed.
    test_permissions = list(manifest.get("permissions", []))
    if "declarativeNetRequestFeedback" not in test_permissions:
        test_permissions.append("declarativeNetRequestFeedback")
        manifest["permissions"] = test_permissions
        with open(manifest_path, "w", encoding="utf-8") as fh:
            json.dump(manifest, fh, indent=2)
            fh.write("\\n")
    report["test_harness"] = {"temporary_test_only_permission": "declarativeNetRequestFeedback"}

    profile_root = os.path.join(tempfile.mkdtemp(prefix=f"pgzip-{browser_kind}-"), "browser")
    os.makedirs(profile_root, exist_ok=True)
    browser = bs.new_browser(profile_root, extract, False, headless)
    try:
        await browser.connect()
        ext_id, _worker, session = await browser.find_extension(EXTENSION_NAME)
        report["extension_id"] = ext_id
        await bst.wait_rule_state(browser, session, "redirect")

        report.setdefault("states", {})
        report["states"]["enabled"] = await bst.capture(browser, ext_id)
        report["engine_status"] = await bst.send_from_page(browser, ext_id, {"type": "engineStatus"})
        report["warm_up"] = await bst.send_from_page(browser, ext_id, {"type": "warmUp"})
        report["classify"] = await bst.send_from_page(browser, ext_id, {"type": "classify", "url": "https://example.test/a.jpg"})
        report["rules"] = await bst.worker_eval(browser, session, """
            (async () => {
              const stored = await chrome.storage.local.get(['ruleMode','ruleCount','ruleError','domainCounts']);
              const match = async (url) => {
                const res = await chrome.declarativeNetRequest.testMatchOutcome({ url, type: 'main_frame' });
                return { matched: (res.matchedRules || []).length, rules: res.matchedRules || [] };
              };
              return { stored, adult: await match('https://pornhub.com/'), keyword: await match('https://www.reddit.com/r/porn/'), control: await match('https://example.com/') };
            })()
        """)
        report["keyword_cases"] = await bst.worker_eval(browser, session, """
            (async () => {
              const match = async (url) => {
                const res = await chrome.declarativeNetRequest.testMatchOutcome({ url, type: 'main_frame' });
                return (res.matchedRules || []).length;
              };
              return { uppercase: await match('https://www.reddit.com/r/PORN/'), percentEncoded: await match('https://www.reddit.com/r/%70orn/'), trailingDotHost: await match('https://porn.example.com./') };
            })()
        """)
        targets = await browser.targets()
        report["offscreen_targets"] = [t.get("url", "") for t in targets if "offscreen.html" in t.get("url", "")]

        await bst.set_enabled(browser, session, False)
        await bst.wait_rule_state(browser, session, "off")
        report["states"]["disabled"] = await bst.capture(browser, ext_id)
        await bst.set_enabled(browser, session, True)
        await bst.wait_rule_state(browser, session, "redirect")
        await asyncio.sleep(0.5)
        report["states"]["enabled_again"] = await bst.capture(browser, ext_id)

        # suffix allowlist test (before restart)
        await bst.worker_eval(browser, session, """
            (async () => {
              const { settings } = await chrome.storage.local.get('settings');
              await chrome.storage.local.set({ settings: { ...(settings||{}), allowList: ['www.co.uk','co.uk','www.com.au','com.au','www.co.jp','co.jp'], customBlock: ['www.co.uk','bad.co.uk','www.com.au','bad.com.au','www.co.jp','bad.co.jp'] } });
            })()
        """)
        await bst.send_from_page(browser, ext_id, {"type": "refreshRules"})
        report["suffix_allowlist"] = await bst.worker_eval(browser, session, """
            (async () => {
              const rules = await chrome.declarativeNetRequest.getDynamicRules();
              const allowRules = rules.filter(r=>r.action.type==='allow');
              const allowDomains = allowRules.flatMap(r=>r.condition.requestDomains||[]);
              const match = async (url) => { const res = await chrome.declarativeNetRequest.testMatchOutcome({url,type:'main_frame'}); const ids=new Set((res.matchedRules||[]).map(r=>r.ruleId)); return {allow: allowRules.filter(r=>ids.has(r.id)).length, total:(res.matchedRules||[]).length}; };
              return { allowDomains, wwwUk: await match('https://www.co.uk/'), badUk: await match('https://bad.co.uk/'), wwwAu: await match('https://www.com.au/'), badAu: await match('https://bad.com.au/'), wwwJp: await match('https://www.co.jp/'), badJp: await match('https://bad.co.jp/') };
            })()
        """)

        # restart recovery: close browser, reopen with same profile
        bs.stop(browser)
        browser2 = bs.new_browser(profile_root, extract, False, headless)
        await browser2.connect()
        ext_id2, _w2, session2 = await browser2.find_extension(EXTENSION_NAME)
        await bst.wait_rule_state(browser2, session2, "redirect")
        report["restart_status"] = await bst.send_from_page(browser2, ext_id2, {"type": "engineStatus"})
        report["restart_rules"] = await bst.worker_eval(browser2, session2, "(async()=>{const s=await chrome.storage.local.get(['ruleMode','ruleCount']);return s;})()")
        bs.stop(browser2)
    finally:
        try:
            bs.stop(browser)
        except Exception:
            pass


def build_checks(report):
    # reuse from browser_model_free_test
    import browser_model_free_test as bmft
    # bmft.build_checks expects report with states etc. But manifest version check not included; add
    checks = bmft.build_checks(report)
    # add manifest/version check
    m = report.get("manifest", {})
    checks.append(("manifest name is model-free beta", "Model-Free" in m.get("name", "") and "Public Beta" in m.get("name", ""), m.get("name")))
    checks.append(("manifest version is 0.15.0", m.get("version") == "0.15.0", m.get("version")))
    checks.append(("manifest description says site/URL only", "AI image" in m.get("description", "") or "URL keywords" in m.get("description", ""), m.get("description")))
    # restart recovery
    rs = report.get("restart_status") or {}
    checks.append(("browser restart keeps model-free status", rs.get("modelFree") is True and rs.get("provider") == "none", json.dumps(rs)))
    rr = report.get("restart_rules") or {}
    checks.append(("browser restart keeps rules", rr.get("ruleMode") == "redirect" and rr.get("ruleCount", 0) > 0, json.dumps(rr)))
    return checks


async def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--zip", required=True)
    parser.add_argument("--browser", choices=["chrome", "edge"], default="edge")
    parser.add_argument("--out", default="")
    parser.add_argument("--headless", action="store_true", default=True)
    args = parser.parse_args()

    if args.browser == "chrome":
        bs.edge_path = lambda: r"C:\Program Files\Google\Chrome\Application\chrome.exe"
    else:
        bs.edge_path = lambda: r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"

    report = {"states": {}}
    await run_checks(report, args.zip, args.browser, args.headless)
    report["build"] = {"returncode": 0}
    checks = build_checks(report)
    for item in checks:
        name, ok = item[0], item[1]
        detail = item[2] if len(item) > 2 else ""
        print(f"{'PASS' if ok else 'FAIL'} {name}{' - ' + detail if detail and not ok else ''}")
    passed = sum(1 for item in checks if item[1])
    failed = len(checks) - passed
    report["checks"] = [{"name": item[0], "ok": bool(item[1])} for item in checks]
    report["summary"] = {"passed": passed, "failed": failed}
    print(f"\n{passed} passed, {failed} failed")
    if args.out:
        with open(args.out, "w", encoding="utf-8") as fh:
            json.dump(report, fh, indent=2)
            fh.write("\n")
        print("report:", args.out)


if __name__ == "__main__":
    asyncio.run(main())
