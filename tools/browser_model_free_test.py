"""Edge check for the model-free development build.

Run from the guardian folder:

    python tools/browser_model_free_test.py
    python tools/browser_model_free_test.py --out tools/browser_model_free_report.json

It builds an unpacked model-free copy into a temporary folder, starts Edge
with a temporary profile, and checks:

  * the extension starts and rules load with site and keyword blocking
  * the popup and settings page say AI image detection is unavailable
  * warmUp and classify return an unavailable error, never a safe verdict
  * no offscreen AI page is created
  * disable and enable update the status again

It does not create a release ZIP and does not touch the frozen v0.14.1 files.
"""

from __future__ import annotations

import argparse
import asyncio
import json
import os
import shutil
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
BASE = os.path.dirname(HERE)
if HERE not in sys.path:
    sys.path.insert(0, HERE)

import browser_smoke as bs  # noqa: E402
import browser_status_test as bst  # noqa: E402

EXTENSION_NAME = "PornGuard AI - Model-Free Dev"


async def run_checks(report: dict, root: str, headless: bool) -> None:
    out = os.path.join(root, "dev-out")
    build = subprocess.run(
        [sys.executable, os.path.join(BASE, "build.py"), "dev", "--out", out],
        cwd=BASE,
        capture_output=True,
        text=True,
        check=False,
    )
    report["build"] = {"returncode": build.returncode, "stdout": (build.stdout or "").strip()[-300:]}
    if build.returncode != 0:
        return
    ext_dir = os.path.join(out, "extension")
    browser_root = os.path.join(root, "browser")
    os.makedirs(browser_root, exist_ok=True)
    browser = bs.new_browser(browser_root, ext_dir, False, headless)
    try:
        await browser.connect()
        ext_id, _worker, session = await browser.find_extension(EXTENSION_NAME)
        report["extension_id"] = ext_id
        await bst.wait_rule_state(browser, session, "redirect")

        report["states"]["enabled"] = await bst.capture(browser, ext_id)
        report["engine_status"] = await bst.send_from_page(browser, ext_id, {"type": "engineStatus"})
        report["warm_up"] = await bst.send_from_page(browser, ext_id, {"type": "warmUp"})
        report["classify"] = await bst.send_from_page(
            browser, ext_id, {"type": "classify", "url": "https://example.test/a.jpg"}
        )
        report["rules"] = await bst.worker_eval(
            browser,
            session,
            """
            (async () => {
              const stored = await chrome.storage.local.get([
                "ruleMode", "ruleCount", "ruleError", "domainCounts",
              ]);
              const match = async (url) => {
                const res = await chrome.declarativeNetRequest.testMatchOutcome({
                  url,
                  type: "main_frame",
                });
                return { matched: (res.matchedRules || []).length, rules: res.matchedRules || [] };
              };
              return {
                stored,
                adult: await match("https://pornhub.com/"),
                keyword: await match("https://www.reddit.com/r/porn/"),
                control: await match("https://example.com/"),
              };
            })()
            """,
        )
        report["keyword_cases"] = await bst.worker_eval(
            browser,
            session,
            """
            (async () => {
              const match = async (url) => {
                const res = await chrome.declarativeNetRequest.testMatchOutcome({ url, type: 'main_frame' });
                return (res.matchedRules || []).length;
              };
              return {
                uppercase: await match('https://www.reddit.com/r/PORN/'),
                percentEncoded: await match('https://www.reddit.com/r/%70orn/'),
                trailingDotHost: await match('https://porn.example.com./'),
              };
            })()
            """,
        )
        targets = await browser.targets()
        report["offscreen_targets"] = [
            target.get("url", "") for target in targets if "offscreen.html" in target.get("url", "")
        ]

        await bst.set_enabled(browser, session, False)
        await bst.wait_rule_state(browser, session, "off")
        report["states"]["disabled"] = await bst.capture(browser, ext_id)
        await bst.set_enabled(browser, session, True)
        await bst.wait_rule_state(browser, session, "redirect")
        await asyncio.sleep(0.5)
        report["states"]["enabled_again"] = await bst.capture(browser, ext_id)

        # Public-suffix allowlist behavior in the real browser DNR engine.
        await bst.worker_eval(
            browser,
            session,
            """
            (async () => {
              const { settings } = await chrome.storage.local.get('settings');
              await chrome.storage.local.set({
                settings: {
                  ...(settings || {}),
                  allowList: ['www.co.uk', 'co.uk', 'www.com.au', 'com.au', 'www.co.jp', 'co.jp'],
                  customBlock: ['www.co.uk', 'bad.co.uk', 'www.com.au', 'bad.com.au', 'www.co.jp', 'bad.co.jp'],
                },
              });
            })()
            """,
        )
        await bst.send_from_page(browser, ext_id, {"type": "refreshRules"})
        report["suffix_allowlist"] = await bst.worker_eval(
            browser,
            session,
            """
            (async () => {
              const rules = await chrome.declarativeNetRequest.getDynamicRules();
              const allowRules = rules.filter((rule) => rule.action.type === 'allow');
              const allowDomains = allowRules.flatMap((rule) => rule.condition.requestDomains || []);
              const match = async (url) => {
                const res = await chrome.declarativeNetRequest.testMatchOutcome({ url, type: 'main_frame' });
                const ids = new Set((res.matchedRules || []).map((rule) => rule.ruleId));
                return {
                  allow: allowRules.filter((rule) => ids.has(rule.id)).length,
                  total: (res.matchedRules || []).length,
                };
              };
              return {
                allowDomains,
                wwwUk: await match('https://www.co.uk/'),
                badUk: await match('https://bad.co.uk/'),
                wwwAu: await match('https://www.com.au/'),
                badAu: await match('https://bad.com.au/'),
                wwwJp: await match('https://www.co.jp/'),
                badJp: await match('https://bad.co.jp/'),
              };
            })()
            """,
        )
    finally:
        bs.stop(browser)


def build_checks(report: dict) -> list[tuple[str, bool, str]]:
    states = report.get("states", {})
    enabled = states.get("enabled", {})
    popup = enabled.get("popup") or {}
    options = enabled.get("options") or {}
    status = report.get("engine_status") or {}
    warm = report.get("warm_up") or {}
    classified = report.get("classify") or {}
    rules = report.get("rules") or {}
    stored = rules.get("stored") or {}
    disabled = (states.get("disabled") or {}).get("popup") or {}
    again = (states.get("enabled_again") or {}).get("popup") or {}
    suffix = report.get("suffix_allowlist") or {}
    checks = [
        ("model-free build is made", report.get("build", {}).get("returncode") == 0),
        (
            "popup clearly says AI media checks are unavailable",
            (
                "ai unavailable in this beta" in popup.get("text", "").lower()
                or (
                    "ai image detection is unavailable" in popup.get("text", "").lower()
                    and "site and keyword filtering still work" in popup.get("text", "").lower()
                )
            ),
            json.dumps(popup),
        ),
        ("popup status dot is red", popup.get("dot") == "dot bad", popup.get("dot", "")),
        (
            "options page says AI image detection is unavailable",
            "ai image detection is unavailable" in options.get("text", "").lower()
            and "site and keyword filtering still work" in options.get("text", "").lower(),
            json.dumps(options),
        ),
        (
            "engine status is model-free",
            status.get("modelFree") is True
            and status.get("provider") == "none"
            and status.get("ready") is False
            and status.get("unavailable") == "model-not-bundled",
            json.dumps(status),
        ),
        (
            "warmUp returns unavailable",
            warm.get("error") == "ai-unavailable" and warm.get("modelFree") is True,
            json.dumps(warm),
        ),
        (
            "classify returns unavailable and no verdict",
            classified.get("error") == "ai-unavailable"
            and "verdict" not in classified
            and classified.get("modelFree") is True,
            json.dumps(classified),
        ),
        (
            "rules load in redirect mode",
            stored.get("ruleMode") == "redirect" and stored.get("ruleCount", 0) > 0 and not stored.get("ruleError"),
            json.dumps(stored),
        ),
        ("curated adult domain is blocked", (rules.get("adult") or {}).get("matched", 0) > 0, json.dumps(rules.get("adult"))),
        ("keyword URL is blocked", (rules.get("keyword") or {}).get("matched", 0) > 0, json.dumps(rules.get("keyword"))),
        ("control domain is not blocked", (rules.get("control") or {}).get("matched", -1) == 0, json.dumps(rules.get("control"))),
        ("no offscreen AI page is created", report.get("offscreen_targets") == [], json.dumps(report.get("offscreen_targets"))),
        (
            "disabled popup says protection is off",
            "off" in disabled.get("text", "").lower() and disabled.get("enabled") is False,
            json.dumps(disabled),
        ),
        (
            "enabled again says AI media checks are unavailable",
            (
                "ai unavailable in this beta" in again.get("text", "").lower()
                or "ai image detection is unavailable" in again.get("text", "").lower()
            ),
            json.dumps(again),
        ),
        (
            "DNR allow rules keep only registrable public-suffix entries",
            suffix.get("allowDomains") == ["www.co.uk", "www.com.au", "www.co.jp"],
            json.dumps(suffix),
        ),
        (
            "DNR allows www.co.uk but not unrelated co.uk sites",
            (suffix.get("wwwUk") or {}).get("allow", 0) > 0
            and (suffix.get("badUk") or {}).get("allow", -1) == 0,
            json.dumps(suffix),
        ),
        (
            "DNR allows www.com.au but not unrelated com.au sites",
            (suffix.get("wwwAu") or {}).get("allow", 0) > 0
            and (suffix.get("badAu") or {}).get("allow", -1) == 0,
            json.dumps(suffix),
        ),
        (
            "DNR allows www.co.jp but not unrelated co.jp sites",
            (suffix.get("wwwJp") or {}).get("allow", 0) > 0
            and (suffix.get("badJp") or {}).get("allow", -1) == 0,
            json.dumps(suffix),
        ),
        (
            "DNR keyword rule is case-insensitive",
            (report.get("keyword_cases") or {}).get("uppercase", 0) > 0,
            json.dumps(report.get("keyword_cases")),
        ),
        (
            "DNR keyword rule does not decode percent encoding",
            (report.get("keyword_cases") or {}).get("percentEncoded", -1) == 0,
            json.dumps(report.get("keyword_cases")),
        ),
    ]
    return checks


async def main_async(report: dict, root: str, headless: bool) -> None:
    await run_checks(report, root, headless)


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", default="")
    args = parser.parse_args()
    report: dict = {"states": {}}
    root = tempfile.mkdtemp(prefix="pornguard-nomodel-edge-")
    try:
        asyncio.run(main_async(report, root, True))
    finally:
        shutil.rmtree(root, ignore_errors=True)

    checks = build_checks(report)
    for item in checks:
        name, ok = item[0], item[1]
        detail = item[2] if len(item) > 2 else ""
        print(f"{'PASS' if ok else 'FAIL'} {name}{' - ' + detail if detail and not ok else ''}")
    passed = sum(1 for item in checks if item[1])
    failed = len(checks) - passed
    report["checks"] = [{"name": item[0], "ok": bool(item[1])} for item in checks]
    report["summary"] = {"passed": passed, "failed": failed}
    if args.out:
        with open(args.out, "w", encoding="utf-8", newline="\n") as fh:
            json.dump(report, fh, indent=2)
            fh.write("\n")
    print(f"\n{passed} passed, {failed} failed")
    return 0 if failed == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
