"""Check the real popup and options status in Edge with a temporary profile.

Run from the guardian folder:

    python tools/browser_status_test.py
    python tools/browser_status_test.py --out tools/browser_status_report.json

The test copies the extension to a throw-away profile. It changes only that
copy's storage. No normal profile and no real website are used.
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
bs.set_browser("edge")
bs.edge_path = bs.browser_path


async def wait_until(fn, timeout=20.0, step=0.25):
    deadline = time.time() + timeout
    last = None
    while time.time() < deadline:
        last = await fn()
        if last:
            return last
        await asyncio.sleep(step)
    return last


async def read_page(browser, url, script, timeout=20.0):
    created = await browser.send("Target.createTarget", {"url": url})
    target_id = created["targetId"]
    session = await browser.attach(target_id)
    try:
        async def ready():
            try:
                return await browser.evaluate(script, session)
            except Exception:  # noqa: BLE001
                return None

        return await wait_until(ready, timeout=timeout)
    finally:
        try:
            await browser.send("Target.closeTarget", {"targetId": target_id})
        except Exception:  # noqa: BLE001
            pass


POPUP_SCRIPT = """
(() => {
  const dot = document.getElementById('dot');
  const text = document.getElementById('statusText');
  const enabled = document.getElementById('enabled');
  if (!dot || !text || !enabled) return null;
  const value = text.textContent || '';
  if (value.includes('Checking protection')) return null;
  return { text: value, dot: dot.className, enabled: enabled.checked };
})()
"""

OPTIONS_SCRIPT = """
(() => {
  const dot = document.getElementById('dot');
  const text = document.getElementById('stateText');
  const banner = document.getElementById('ruleBanner');
  const ruleText = document.getElementById('ruleText');
  if (!dot || !text || !banner || !ruleText) return null;
  const value = text.textContent || '';
  if (value.includes('Checking protection')) return null;
  return {
    text: value,
    dot: dot.className,
    ruleBannerHidden: banner.hidden,
    ruleText: ruleText.textContent || '',
  };
})()
"""


async def capture(browser, ext_id):
    popup = await read_page(browser, f"chrome-extension://{ext_id}/popup.html", POPUP_SCRIPT)
    options = await read_page(browser, f"chrome-extension://{ext_id}/options.html", OPTIONS_SCRIPT)
    return {"popup": popup, "options": options}


async def worker_eval(browser, session, expression):
    return await browser.evaluate(expression, session)


async def send_from_page(browser, ext_id, message):
    created = await browser.send("Target.createTarget", {"url": f"chrome-extension://{ext_id}/popup.html"})
    target = created["targetId"]
    session = await browser.attach(target)
    try:
        async def loaded():
            try:
                return await browser.evaluate(
                    "Boolean(globalThis.chrome && chrome.runtime && chrome.runtime.sendMessage && location.href.includes('popup.html'))",
                    session,
                    await_promise=False,
                )
            except Exception:  # noqa: BLE001
                return None

        await wait_until(loaded, timeout=10.0, step=0.2)
        return await browser.evaluate(
            f"chrome.runtime.sendMessage({json.dumps(message)})",
            session,
        )
    finally:
        try:
            await browser.send("Target.closeTarget", {"targetId": target})
        except Exception:  # noqa: BLE001
            pass


async def wait_rule_state(browser, session, wanted, timeout=12.0):
    async def check():
        state = await worker_eval(
            browser,
            session,
            """
            (async () => {
              const s = await chrome.storage.local.get(['ruleMode', 'ruleCount', 'ruleError']);
              return s;
            })()
            """,
        )
        return state if state.get("ruleMode") == wanted else None

    return await wait_until(check, timeout=timeout, step=0.5)


async def set_enabled(browser, session, enabled):
    await worker_eval(
        browser,
        session,
        f"""
        (async () => {{
          const {{ settings }} = await chrome.storage.local.get('settings');
          await chrome.storage.local.set({{ settings: {{ ...(settings || {{}}), enabled: {str(enabled).lower()} }} }});
        }})()
        """,
    )


async def warm_ai(browser, ext_id, wait_text, timeout=25.0):
    created = await browser.send("Target.createTarget", {"url": f"chrome-extension://{ext_id}/popup.html"})
    target = created["targetId"]
    session = await browser.attach(target)
    try:
        async def done():
            try:
                val = await browser.evaluate(POPUP_SCRIPT, session)
                return val if val and wait_text in val["text"] else None
            except Exception:  # noqa: BLE001
                return None

        return await wait_until(done, timeout=timeout, step=0.4)
    finally:
        try:
            await browser.send("Target.closeTarget", {"targetId": target})
        except Exception:  # noqa: BLE001
            pass


async def inject_rule_state(browser, session, mode, count, error):
    await worker_eval(
        browser,
        session,
        f"""
        (async () => {{
          await chrome.storage.local.set({{
            ruleMode: {json.dumps(mode)},
            ruleCount: {count},
            ruleError: {json.dumps(error)},
          }});
        }})()
        """,
    )


async def run_with_model(report, root, headless):
    ext_dir = bs.prepare_copy(os.path.join(root, "with-model"), keep_model=True)
    browser = bs.new_browser(os.path.join(root, "with-model"), ext_dir, True, headless)
    try:
        await browser.connect()
        ext_id, _worker, session = await browser.find_extension(report["extension_name"])
        report["extension_id"] = ext_id
        await wait_rule_state(browser, session, "redirect")

        await warm_ai(browser, ext_id, "AI ready")
        report["states"]["enabled_operational"] = await capture(browser, ext_id)

        await set_enabled(browser, session, False)
        await wait_rule_state(browser, session, "off")
        report["states"]["disabled"] = await capture(browser, ext_id)

        await set_enabled(browser, session, True)
        await wait_rule_state(browser, session, "redirect")
        await warm_ai(browser, ext_id, "AI ready")

        await inject_rule_state(browser, session, "failed", 0, "test rule failure")
        report["states"]["rules_failed"] = await capture(browser, ext_id)

        await inject_rule_state(browser, session, "block", 66, "The browser refused the block page link.")
        report["states"]["partial_rules"] = await capture(browser, ext_id)

        await send_from_page(browser, ext_id, {"type": "refreshRules"})
        await wait_rule_state(browser, session, "redirect")
    finally:
        bs.stop(browser)


async def run_without_model(report, root, headless):
    ext_dir = bs.prepare_copy(os.path.join(root, "no-model"), keep_model=False)
    browser = bs.new_browser(os.path.join(root, "no-model"), ext_dir, False, headless)
    try:
        await browser.connect()
        ext_id, _worker, session = await browser.find_extension(report["extension_name"])
        report["no_model_extension_id"] = ext_id
        await wait_rule_state(browser, session, "redirect")
        await warm_ai(browser, ext_id, "cannot run", timeout=20.0)
        report["states"]["ai_unavailable"] = await capture(browser, ext_id)

        await inject_rule_state(browser, session, "failed", 0, "test rule failure")
        report["states"]["rules_failed_ai_unavailable"] = await capture(browser, ext_id)

        await send_from_page(browser, ext_id, {"type": "refreshRules"})
        await wait_rule_state(browser, session, "redirect")
        await set_enabled(browser, session, False)
        await wait_rule_state(browser, session, "off")
        report["states"]["disabled_ai_unavailable"] = await capture(browser, ext_id)
    finally:
        bs.stop(browser)


def build_checks(report):
    checks = []

    def check(name, ok, detail=""):
        checks.append({"name": name, "ok": bool(ok), "detail": detail})

    states = report["states"]
    op = states["enabled_operational"]
    check("operational popup is green and says AI ready", op["popup"]["dot"] == "dot ok" and op["popup"]["text"].startswith("AI ready."), json.dumps(op["popup"]))
    check("operational options is green and says AI ready", op["options"]["dot"] == "dot ok" and op["options"]["text"].startswith("AI ready"), json.dumps(op["options"]))
    check("operational options has no rule banner", op["options"]["ruleBannerHidden"] is True)

    dis = states["disabled"]
    check(
        "disabled popup says off and is not green",
        "off" in dis["popup"]["text"].lower()
        and "ready" not in dis["popup"]["text"].lower()
        and "active" not in dis["popup"]["text"].lower()
        and dis["popup"]["dot"] == "dot"
        and dis["popup"]["enabled"] is False,
        json.dumps(dis["popup"]),
    )
    check(
        "disabled options says off and is not green",
        "off" in dis["options"]["text"].lower()
        and "ready" not in dis["options"]["text"].lower()
        and dis["options"]["dot"] == "dot",
        json.dumps(dis["options"]),
    )

    failed = states["rules_failed"]
    check(
        "failed rules popup is red and does not say AI ready",
        failed["popup"]["dot"] == "dot bad"
        and "site blocking is off" in failed["popup"]["text"].lower()
        and "ai ready" not in failed["popup"]["text"].lower(),
        json.dumps(failed["popup"]),
    )
    check(
        "failed rules options top status is red and names site blocking",
        failed["options"]["dot"] == "dot bad"
        and "site blocking is off" in failed["options"]["text"].lower()
        and "ai ready" not in failed["options"]["text"].lower(),
        json.dumps(failed["options"]),
    )
    check(
        "failed rules options keeps the rule banner",
        failed["options"]["ruleBannerHidden"] is False and "test rule failure" in failed["options"]["ruleText"],
        json.dumps(failed["options"]),
    )

    partial = states["partial_rules"]
    check(
        "partial rules popup is amber and names the missing block page",
        partial["popup"]["dot"] == "dot warn"
        and "block page" in partial["popup"]["text"].lower()
        and "active." not in partial["popup"]["text"].lower(),
        json.dumps(partial["popup"]),
    )
    check(
        "partial rules options top status is amber and names the missing block page",
        partial["options"]["dot"] == "dot warn"
        and "block page" in partial["options"]["text"].lower(),
        json.dumps(partial["options"]),
    )
    check(
        "partial rules options keeps the rule banner",
        partial["options"]["ruleBannerHidden"] is False and "block page" in partial["options"]["ruleText"].lower(),
        json.dumps(partial["options"]),
    )

    unavail = states["ai_unavailable"]
    check(
        "unavailable AI popup is red and says site blocking still works",
        unavail["popup"]["dot"] == "dot bad"
        and "ai cannot run" in unavail["popup"]["text"].lower()
        and "site blocking still works" in unavail["popup"]["text"].lower()
        and "ai ready" not in unavail["popup"]["text"].lower(),
        json.dumps(unavail["popup"]),
    )
    check(
        "unavailable AI options is red and says site blocking still works",
        unavail["options"]["dot"] == "dot bad"
        and "ai cannot run" in unavail["options"]["text"].lower()
        and "site blocking still works" in unavail["options"]["text"].lower(),
        json.dumps(unavail["options"]),
    )
    check(
        "unavailable AI options has no rule banner",
        unavail["options"]["ruleBannerHidden"] is True,
        json.dumps(unavail["options"]),
    )

    both = states["rules_failed_ai_unavailable"]
    check(
        "failed rules and unavailable AI popup says protection is not working",
        both["popup"]["dot"] == "dot bad"
        and "not working" in both["popup"]["text"].lower()
        and "site blocking still works" not in both["popup"]["text"].lower(),
        json.dumps(both["popup"]),
    )
    check(
        "failed rules and unavailable AI options says protection is not working",
        both["options"]["dot"] == "dot bad"
        and "not working" in both["options"]["text"].lower()
        and "site blocking still works" not in both["options"]["text"].lower(),
        json.dumps(both["options"]),
    )

    dis_unavail = states["disabled_ai_unavailable"]
    check(
        "disabled popup with unavailable AI says off",
        "off" in dis_unavail["popup"]["text"].lower()
        and "cannot run" not in dis_unavail["popup"]["text"].lower()
        and dis_unavail["popup"]["dot"] == "dot"
        and dis_unavail["popup"]["enabled"] is False,
        json.dumps(dis_unavail["popup"]),
    )
    check(
        "disabled options with unavailable AI says off",
        "off" in dis_unavail["options"]["text"].lower()
        and "cannot run" not in dis_unavail["options"]["text"].lower()
        and dis_unavail["options"]["dot"] == "dot",
        json.dumps(dis_unavail["options"]),
    )

    return checks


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
        "states": {},
    }
    version = bs.subprocess.run([bs.browser_path(), "--version"], capture_output=True, text=True, check=False)
    report["browser"] = (version.stdout or "").strip()
    with open(os.path.join(bs.EXT, "manifest.json"), encoding="utf-8") as fh:
        manifest = json.load(fh)
    report["extension_name"] = manifest["name"]
    report["extension_version"] = manifest["version"]

    root = tempfile.mkdtemp(prefix="pornguard-status-")
    try:
        asyncio.run(run_with_model(report, root, not args.headful))
        asyncio.run(run_without_model(report, root, not args.headful))
    finally:
        if args.keep:
            print(f"profile kept in {root}")
        else:
            shutil.rmtree(root, ignore_errors=True)

    checks = build_checks(report)
    report["checks"] = checks
    text = json.dumps(report, indent=2)
    print(text)
    if args.out:
        with open(args.out, "w", encoding="utf-8", newline="\n") as fh:
            fh.write(text + "\n")
    failed = [c for c in checks if not c["ok"]]
    print(f"\n{len(checks) - len(failed)} passed, {len(failed)} failed")
    for item in failed:
        print(f"  FAIL {item['name']}: {item['detail']}")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
