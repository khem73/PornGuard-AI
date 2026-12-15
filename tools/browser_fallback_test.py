"""Verify the real rule-refusal fallback path in Edge.

Run from the guardian folder:

    python tools/browser_fallback_test.py
    python tools/browser_fallback_test.py --out tools/browser_fallback_report.json

The test sets a custom redirect URL that passes the settings check and the
extension regex check, but that Edge refuses as a redirect target
(`http://[bad`). The real worker then:
  * fails to write the redirect rules,
  * falls back to plain block rules,
  * records `ruleMode = "block"` and the browser error,
  * the popup shows partial protection (amber),
  * the options page shows the rule banner with the error.

The test then clears the custom URL and proves redirect mode comes back.
It uses a throw-away copy of the extension and a temporary profile.
"""

from __future__ import annotations

import argparse
import asyncio
import json
import os
import shutil
import sys
import tempfile
import time

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)

import browser_smoke as bs  # noqa: E402
import browser_status_test as bst  # noqa: E402

BAD_URL = "http://[bad"


async def set_redirect_url(browser, session, value):
    await bst.worker_eval(
        browser,
        session,
        f"""
        (async () => {{
          const {{ settings }} = await chrome.storage.local.get('settings');
          await chrome.storage.local.set({{
            settings: {{ ...(settings || {{}}), enabled: true, blockAdult: true, redirectUrl: {json.dumps(value)} }},
          }});
        }})()
        """,
    )


async def navigate(browser, url, wait=4.0):
    created = await browser.send("Target.createTarget", {"url": "about:blank"})
    tab = created["targetId"]
    session = await browser.attach(tab)
    try:
        await browser.send("Page.enable", {}, session)
        nav = await browser.send("Page.navigate", {"url": url}, session)
        landed = ""
        for _ in range(int(wait / 0.25)):
            await asyncio.sleep(0.25)
            for target in await browser.targets():
                if target["targetId"] == tab:
                    landed = target.get("url", "")
            if nav.get("errorText") or "blocked.html" in landed:
                break
        return {"landed": landed, "errorText": nav.get("errorText", ""), "frameId": nav.get("frameId", "")}
    finally:
        try:
            await browser.send("Target.closeTarget", {"targetId": tab})
        except Exception:  # noqa: BLE001
            pass


async def run(report, root, headless):
    checks = report["checks"]

    def check(name, ok, detail=""):
        checks.append({"name": name, "ok": bool(ok), "detail": detail})
        print(f"  {'ok  ' if ok else 'FAIL'} {name}", flush=True)

    ext_dir = bs.prepare_copy(os.path.join(root, "fallback"), keep_model=True)
    browser = bs.new_browser(os.path.join(root, "fallback"), ext_dir, True, headless)
    try:
        await browser.connect()
        ext_id, _worker, session = await browser.find_extension(report["extension_name"])
        report["extension_id"] = ext_id
        await bst.wait_rule_state(browser, session, "redirect")
        await bst.warm_ai(browser, ext_id, "AI ready")

        await set_redirect_url(browser, session, BAD_URL)
        await bst.send_from_page(browser, ext_id, {"type": "refreshRules"})
        state = await bst.wait_rule_state(browser, session, "block", timeout=15.0)
        detail_state = await bst.worker_eval(
            browser,
            session,
            "(async () => chrome.storage.local.get(['ruleMode','ruleCount','ruleError']))()",
        )
        report["fallback_state"] = detail_state
        check(
            "an invalid redirect URL makes Edge refuse the redirect rules",
            state is not None and "valid URL" in str(detail_state.get("ruleError", "")),
            json.dumps(detail_state),
        )
        check(
            "the fallback writes plain block rules",
            detail_state.get("ruleMode") == "block" and detail_state.get("ruleCount", 0) > 0,
            json.dumps(detail_state),
        )

        rules = await browser.evaluate(
            "(async () => (await chrome.declarativeNetRequest.getDynamicRules()).map((r) => ({ id: r.id, type: r.action.type, condition: r.condition, redirect: r.action.redirect || null })))()",
            session,
        )
        report["dynamic_actions"] = {
            "total": len(rules),
            "types": sorted({rule["type"] for rule in rules}),
            "has_bad_redirect": any(
                (rule.get("redirect") or {}).get("url") == BAD_URL for rule in rules
            ),
        }
        check(
            "no refused redirect rule stays in the dynamic rules",
            report["dynamic_actions"]["has_bad_redirect"] is False,
            json.dumps(report["dynamic_actions"]),
        )

        matched = await browser.evaluate(
            """
            (async () => {
              const dm = chrome.declarativeNetRequest;
              const outcome = await dm.testMatchOutcome({ url: 'https://pornhub.com/', type: 'main_frame' });
              const ids = (outcome.matchedRules || []).map((r) => r.ruleId);
              const rules = await dm.getDynamicRules();
              const hit = rules.find((r) => ids.includes(r.id) && r.id > 0) || null;
              const dynamicHit = rules.find((r) => ids.includes(r.id));
              return {
                matched: outcome.matchedRules || [],
                action: dynamicHit ? dynamicHit.action : null,
                ruleId: dynamicHit ? dynamicHit.id : null,
              };
            })()
            """,
            session,
        )
        report["matched_curated"] = {
            "matched": matched.get("matched"),
            "action_type": (matched.get("action") or {}).get("type"),
            "rule_id": matched.get("ruleId"),
        }
        check(
            "a curated adult domain matches a plain block action",
            (matched.get("action") or {}).get("type") == "block",
            json.dumps(report["matched_curated"]),
        )

        # Prove the browser really blocks a navigation with the fallback rule.
        # Disable the static big ruleset for this step, so only the dynamic
        # plain block rule is under test.
        await browser.evaluate(
            "(async () => chrome.declarativeNetRequest.updateEnabledRulesets({ disableRulesetIds: ['adult'] }))()",
            session,
        )
        nav = await navigate(browser, "https://pornhub.com/")
        report["blocked_navigation"] = nav
        await browser.evaluate(
            "(async () => chrome.declarativeNetRequest.updateEnabledRulesets({ enableRulesetIds: ['adult'] }))()",
            session,
        )
        check(
            "the plain block rule blocks a real navigation without a block page",
            "ERR_BLOCKED_BY_CLIENT" in nav.get("errorText", "")
            and "blocked.html" not in nav.get("landed", ""),
            json.dumps(nav),
        )

        popup = await bst.read_page(browser, f"chrome-extension://{ext_id}/popup.html", bst.POPUP_SCRIPT)
        options = await bst.read_page(browser, f"chrome-extension://{ext_id}/options.html", bst.OPTIONS_SCRIPT)
        report["ui"] = {"popup": popup, "options": options}
        check(
            "popup shows partial protection in amber with the missing block page",
            popup
            and popup["dot"] == "dot warn"
            and "block page cannot show" in popup["text"],
            json.dumps(popup),
        )
        check(
            "options shows the refused block page banner and the browser error",
            options
            and options["dot"] == "dot warn"
            and options["ruleBannerHidden"] is False
            and "block page link" in options["ruleText"]
            and "valid URL" in options["ruleText"],
            json.dumps(options),
        )

        await set_redirect_url(browser, session, "")
        await bst.send_from_page(browser, ext_id, {"type": "refreshRules"})
        restored = await bst.wait_rule_state(browser, session, "redirect", timeout=15.0)
        restored_state = await bst.worker_eval(
            browser,
            session,
            "(async () => chrome.storage.local.get(['ruleMode','ruleCount','ruleError']))()",
        )
        report["restored_state"] = restored_state
        check(
            "clearing the custom URL restores redirect mode with no error",
            restored is not None
            and restored_state.get("ruleMode") == "redirect"
            and restored_state.get("ruleError") == "",
            json.dumps(restored_state),
        )
        popup2 = await bst.read_page(browser, f"chrome-extension://{ext_id}/popup.html", bst.POPUP_SCRIPT)
        check(
            "popup is green and operational again",
            popup2 and popup2["dot"] == "dot ok" and popup2["text"].startswith("AI ready."),
            json.dumps(popup2),
        )
    finally:
        bs.stop(browser)


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", default="")
    parser.add_argument("--headful", action="store_true")
    parser.add_argument("--keep", action="store_true")
    args = parser.parse_args()

    report = {
        "date": time.strftime("%Y-%m-%d %H:%M:%S"),
        "browser": "",
        "extension_name": "",
        "extension_version": "",
        "checks": [],
    }
    version = bs.subprocess.run([bs.edge_path(), "--version"], capture_output=True, text=True, check=False)
    report["browser"] = (version.stdout or "").strip()
    with open(os.path.join(bs.EXT, "manifest.json"), encoding="utf-8") as fh:
        manifest = json.load(fh)
    report["extension_name"] = manifest["name"]
    report["extension_version"] = manifest["version"]

    root = tempfile.mkdtemp(prefix="pornguard-fallback-")
    try:
        asyncio.run(run(report, root, not args.headful))
    finally:
        if args.keep:
            print(f"profile kept in {root}")
        else:
            shutil.rmtree(root, ignore_errors=True)

    checks = report["checks"]
    failed = [c for c in checks if not c["ok"]]
    report["summary"] = {"passed": len(checks) - len(failed), "failed": len(failed)}
    text = json.dumps(report, indent=2)
    print(text)
    if args.out:
        with open(args.out, "w", encoding="utf-8", newline="\n") as fh:
            fh.write(text + "\n")
    print(f"\n{report['summary']['passed']} passed, {report['summary']['failed']} failed")
    for item in failed:
        print(f"  FAIL {item['name']}: {item['detail']}")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
