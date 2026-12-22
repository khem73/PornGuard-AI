"""Lifecycle and recovery test in Edge with a temporary profile.

Run from the guardian folder:

    python tools/browser_lifecycle_test.py
    python tools/browser_lifecycle_test.py --out tools/browser_lifecycle_report.json

Scenarios:
  * fresh install: rules load and the AI becomes ready
  * offscreen page close and reopen
  * browser restart: rules, settings and valid memory survive; corrupted memory is dropped
  * extension reload: rules and AI recover
  * extension disable and enable through a temporary helper extension
  * missing model: rules still work, AI status is red, then model restore and reload recover

The helper extension adds the `management` permission only for this test copy.
It is created in the temporary folder and is not part of the release package.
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
import time

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)

import browser_smoke as bs  # noqa: E402
bs.set_browser("edge")
bs.edge_path = bs.browser_path
import browser_status_test as bst  # noqa: E402

PROBE_HTML = "<!doctype html><meta charset=\"utf-8\"><title>probe</title><body>probe</body>\n"
HELPER_NAME = "PornGuard Test Helper"


def prepare_probe_copy(root: str, keep_model: bool) -> str:
    ext_dir = bs.prepare_copy(root, keep_model=keep_model)
    with open(os.path.join(ext_dir, "probe.html"), "w", encoding="utf-8") as fh:
        fh.write(PROBE_HTML)
    return ext_dir


def make_helper(root: str) -> str:
    helper = os.path.join(root, "helper")
    os.makedirs(helper, exist_ok=True)
    manifest = {
        "manifest_version": 3,
        "name": HELPER_NAME,
        "version": "0.0.1",
        "permissions": ["management"],
        "background": {"service_worker": "helper.js"},
    }
    with open(os.path.join(helper, "manifest.json"), "w", encoding="utf-8") as fh:
        json.dump(manifest, fh, indent=2)
    with open(os.path.join(helper, "helper.js"), "w", encoding="utf-8") as fh:
        fh.write(
            "if (typeof chrome !== 'undefined' && chrome.runtime && chrome.runtime.onInstalled) {\n"
            "  chrome.runtime.onInstalled.addListener(() => {});\n"
            "}\n"
        )
    with open(os.path.join(helper, "helper.html"), "w", encoding="utf-8") as fh:
        fh.write(
            "<!doctype html><meta charset=\"utf-8\"><title>helper</title>"
            "<body>helper<script src=\"helper.js\"></script></body>\n"
        )
    return helper


def launch(root: str, profile: str, ext_dirs: list[str], tag: str, headless: bool):
    port = bs.free_port()
    ext_arg = ",".join(ext_dirs)
    args = [
        bs.edge_path(),
        f"--user-data-dir={profile}",
        f"--remote-debugging-port={port}",
        "--no-first-run",
        "--no-default-browser-check",
        "--disable-sync",
        "--disable-background-networking",
        "--disable-component-update",
        "--disable-features=Translate,MediaRouter,OptimizationHints",
        "--enable-unsafe-extension-debugging",
        "--host-resolver-rules=MAP * 127.0.0.1",
        "--window-size=1280,900",
        "about:blank",
    ]
    if headless:
        args.insert(1, "--headless=new")
    log = open(os.path.join(root, f"edge-{tag}.log"), "w", encoding="utf-8")
    process = subprocess.Popen(args, stdout=log, stderr=subprocess.STDOUT)
    browser = bs.Browser(process, port, ext_dir=ext_dirs)
    browser.log_file = log
    return browser


async def close_browser(browser) -> None:
    try:
        await browser.send("Browser.close")
    except Exception:  # noqa: BLE001
        pass
    try:
        browser.process.wait(timeout=15)
    except Exception:  # noqa: BLE001
        bs.stop(browser)
    try:
        browser.log_file.close()
    except Exception:  # noqa: BLE001
        pass


async def eval_page(browser, url: str, expression: str, timeout: float = 15.0):
    created = await browser.send("Target.createTarget", {"url": url})
    target_id = created["targetId"]
    session = await browser.attach(target_id)
    try:
        async def loaded():
            try:
                return await browser.evaluate(
                    "Boolean(globalThis.chrome && chrome.runtime && document.readyState !== 'loading' && location.href.startsWith('chrome-extension://'))",
                    session,
                    await_promise=False,
                )
            except Exception:  # noqa: BLE001
                return None

        await bst.wait_until(loaded, timeout=timeout, step=0.2)
        return await browser.evaluate(expression, session)
    finally:
        try:
            await browser.send("Target.closeTarget", {"targetId": target_id})
        except Exception:  # noqa: BLE001
            pass


async def probe_eval(browser, ext_id: str, expression: str):
    return await eval_page(browser, f"chrome-extension://{ext_id}/probe.html", expression)


async def probe_message(browser, ext_id: str, message: dict):
    return await probe_eval(
        browser,
        ext_id,
        f"chrome.runtime.sendMessage({json.dumps(message)})",
    )


async def popup_state(browser, ext_id: str, wait_text: str, timeout: float = 30.0):
    created = await browser.send("Target.createTarget", {"url": f"chrome-extension://{ext_id}/popup.html"})
    target_id = created["targetId"]
    session = await browser.attach(target_id)
    try:
        async def done():
            try:
                val = await browser.evaluate(bst.POPUP_SCRIPT, session)
                return val if val and wait_text in val["text"] else None
            except Exception:  # noqa: BLE001
                return None

        return await bst.wait_until(done, timeout=timeout, step=0.4)
    finally:
        try:
            await browser.send("Target.closeTarget", {"targetId": target_id})
        except Exception:  # noqa: BLE001
            pass


async def dnr_check(browser, session):
    return await browser.evaluate(
        """
        (async () => {
          const dm = chrome.declarativeNetRequest;
          const search = await dm.testMatchOutcome({
            url: 'https://www.google.com/search?q=weather',
            type: 'main_frame',
          });
          const control = await dm.testMatchOutcome({
            url: 'https://example.com/',
            type: 'main_frame',
          });
          return {
            rulesets: await dm.getEnabledRulesets(),
            searchMatches: (search.matchedRules || []).length,
            controlMatches: (control.matchedRules || []).length,
          };
        })()
        """,
        session,
    )


async def reload_extension(browser, ext_id: str):
    try:
        await eval_page(
            browser,
            f"chrome-extension://{ext_id}/probe.html",
            "chrome.runtime.reload()",
            timeout=10.0,
        )
    except Exception:  # noqa: BLE001
        pass
    await asyncio.sleep(2.5)


async def helper_eval(browser, helper_id: str, expression: str):
    return await eval_page(
        browser,
        f"chrome-extension://{helper_id}/helper.html",
        expression,
    )


async def run_main(report: dict, root: str, headless: bool):
    checks = report["checks"]

    def check(name: str, ok: bool, detail: str = ""):
        checks.append({"name": name, "ok": bool(ok), "detail": detail})
        print(f"  {'ok  ' if ok else 'FAIL'} {name}", flush=True)

    ext_dir = prepare_probe_copy(os.path.join(root, "lifecycle"), keep_model=True)
    helper_dir = make_helper(os.path.join(root, "helper-root"))
    profile = os.path.join(root, "profile")
    browser = launch(root, profile, [ext_dir, helper_dir], "main-1", headless)
    try:
        await browser.connect()
        ext_id, _worker, session = await browser.find_extension(report["extension_name"])
        await bst.wait_rule_state(browser, session, "redirect")
        state = await bst.worker_eval(
            browser,
            session,
            "(async () => chrome.storage.local.get(['ruleMode','ruleCount','ruleError']))()",
        )
        dnr = await dnr_check(browser, session)
        check(
            "fresh install loads redirect rules",
            state.get("ruleMode") == "redirect" and state.get("ruleCount", 0) > 0 and not state.get("ruleError"),
            json.dumps(state),
        )
        check(
            "fresh install enables the adult ruleset and safe search rule",
            "adult" in dnr["rulesets"] and dnr["searchMatches"] > 0 and dnr["controlMatches"] == 0,
            json.dumps(dnr),
        )
        popup = await popup_state(browser, ext_id, "AI ready.")
        check(
            "fresh install popup is operational",
            popup and popup["dot"] == "dot ok" and popup["text"].startswith("AI ready."),
            json.dumps(popup),
        )

        # Offscreen close and reopen.
        await probe_message(browser, ext_id, {"target": "offscreen", "type": "close"})
        async def offscreen_gone():
            count = await bst.worker_eval(
                browser,
                session,
                "(async () => (await chrome.runtime.getContexts({ contextTypes: ['OFFSCREEN_DOCUMENT'] })).length)()",
            )
            return count == 0

        gone = await bst.wait_until(offscreen_gone, timeout=10.0, step=0.3)
        status = await probe_message(browser, ext_id, {"type": "engineStatus"})
        check(
            "closed offscreen page reports not ready and not unavailable",
            gone and status and status.get("ready") is False and not status.get("unavailable"),
            json.dumps(status),
        )
        popup = await popup_state(browser, ext_id, "AI ready.")
        check(
            "popup reopens the AI after the offscreen page closes",
            popup and popup["dot"] == "dot ok" and popup["text"].startswith("AI ready."),
            json.dumps(popup),
        )

        # Persist settings and valid/corrupted memory before a full browser restart.
        seed_valid = "https://example.test/lifecycle-valid.jpg"
        seed_bad = "https://example.test/lifecycle-bad.jpg"
        await probe_eval(
            browser,
            ext_id,
            f"""
            (async () => {{
              const {{ settings }} = await chrome.storage.local.get('settings');
              await chrome.storage.local.set({{
                settings: {{ ...(settings || {{}}), sensitivity: 'high', customMessage: 'restart check' }},
                mediaMemory: {{
                  {json.dumps(seed_valid)}: {{ schemaVersion: 1, provider: 'notsosafety-nano-experimental', model: 'notsosafety-nano', modelVersion: 'v0.10-preview', explicit_score: 0.91, suggestive_score: 0.12, verdict: 'explicit', photo_score: 0.5, ts: Date.now() }},
                  {json.dumps(seed_bad)}: {{ schemaVersion: 1, provider: 'notsosafety-nano-experimental', model: 'notsosafety-nano', modelVersion: 'v0.10-preview', explicit_score: null, suggestive_score: 0.12, verdict: 'explicit', photo_score: 0.5, ts: Date.now() }},
                }},
              }});
            }})()
            """,
        )
        await asyncio.sleep(1.5)
        await bst.wait_rule_state(browser, session, "redirect")
    finally:
        await close_browser(browser)

    # Browser restart with the same temporary profile.
    browser = launch(root, profile, [ext_dir, helper_dir], "main-2", headless)
    try:
        await browser.connect()
        ext_id, _worker, session = await browser.find_extension(report["extension_name"])
        await bst.wait_rule_state(browser, session, "redirect")
        state = await bst.wait_until(
            lambda: bst.worker_eval(
                browser,
                session,
                "(async () => chrome.storage.local.get(['ruleMode','ruleCount','ruleError']))()",
            ),
            timeout=12.0,
            step=0.5,
        )
        dnr = await dnr_check(browser, session)
        check(
            "browser restart restores rules and ruleset",
            state.get("ruleMode") == "redirect" and state.get("ruleCount", 0) > 0 and "adult" in dnr["rulesets"] and dnr["searchMatches"] > 0,
            json.dumps({"state": state, "dnr": dnr}),
        )
        saved = await probe_eval(
            browser,
            ext_id,
            "(async () => { const s = await chrome.storage.local.get('settings'); return s.settings || {}; })()",
        )
        check(
            "browser restart keeps saved settings",
            saved.get("sensitivity") == "high" and saved.get("customMessage") == "restart check",
            json.dumps(saved),
        )
        cached = await probe_message(
            browser,
            ext_id,
            {"type": "cachedVerdicts", "urls": [seed_valid, seed_bad], "sensitivity": "medium"},
        )
        verdicts = (cached or {}).get("verdicts") or {}
        check(
            "browser restart keeps valid memory and drops corrupted memory",
            verdicts.get(seed_valid, {}).get("verdict") == "explicit"
            and verdicts.get(seed_valid, {}).get("memory") is True
            and seed_bad not in verdicts,
            json.dumps(verdicts),
        )
        status = await probe_message(browser, ext_id, {"type": "engineStatus"})
        check(
            "browser restart counts only the valid remembered record",
            status and status.get("remembered") == 1,
            json.dumps(status),
        )
        await asyncio.sleep(2.2)
        media = await probe_eval(
            browser,
            ext_id,
            "(async () => (await chrome.storage.local.get('mediaMemory')).mediaMemory || {})()",
        )
        check(
            "browser restart removes the corrupted record from disk",
            list(media.keys()) == [seed_valid],
            json.dumps(list(media.keys())),
        )
        popup = await popup_state(browser, ext_id, "AI ready.")
        check(
            "popup recovers the AI after a browser restart",
            popup and popup["dot"] == "dot ok" and popup["text"].startswith("AI ready."),
            json.dumps(popup),
        )

        # Extension reload.
        await reload_extension(browser, ext_id)
        ext_id, _worker, session = await browser.find_extension(report["extension_name"], timeout=120.0)
        await bst.wait_rule_state(browser, session, "redirect")
        state = await bst.wait_until(
            lambda: bst.worker_eval(
                browser,
                session,
                "(async () => chrome.storage.local.get(['ruleMode','ruleCount','ruleError']))()",
            ),
            timeout=12.0,
            step=0.5,
        )
        dnr = await dnr_check(browser, session)
        check(
            "extension reload restores rules",
            state.get("ruleMode") == "redirect" and state.get("ruleCount", 0) > 0 and "adult" in dnr["rulesets"] and dnr["searchMatches"] > 0,
            json.dumps({"state": state, "dnr": dnr}),
        )
        popup = await popup_state(browser, ext_id, "AI ready.")
        check(
            "extension reload restores the AI",
            popup and popup["dot"] == "dot ok" and popup["text"].startswith("AI ready."),
            json.dumps(popup),
        )
        status = await probe_message(browser, ext_id, {"type": "engineStatus"})
        check(
            "extension reload keeps valid memory",
            status and status.get("remembered") == 1,
            json.dumps(status),
        )

        # Disable and enable the extension through the temporary helper.
        helper_id, _helper_worker, _helper_session = await browser.find_extension(HELPER_NAME)
        report["helper_id"] = helper_id
        await helper_eval(
            browser,
            helper_id,
            f"chrome.management.setEnabled({json.dumps(ext_id)}, false)",
        )
        disabled = await bst.wait_until(
            lambda: helper_eval(
                browser,
                helper_id,
                f"chrome.management.get({json.dumps(ext_id)}).then((info) => info.enabled === false)",
            ),
            timeout=20.0,
            step=0.4,
        )
        check("helper can disable the extension", disabled is True)
        await asyncio.sleep(1.0)
        target_pages = [
            t for t in await browser.targets()
            if t.get("url", "").startswith(f"chrome-extension://{ext_id}/")
        ]
        check("disabled extension has no active targets", len(target_pages) == 0, json.dumps([t.get("url") for t in target_pages]))

        await helper_eval(
            browser,
            helper_id,
            f"chrome.management.setEnabled({json.dumps(ext_id)}, true)",
        )
        await asyncio.sleep(2.0)
        ext_id, _worker, session = await browser.find_extension(report["extension_name"], timeout=120.0)
        await bst.wait_rule_state(browser, session, "redirect")
        state = await bst.wait_until(
            lambda: bst.worker_eval(
                browser,
                session,
                "(async () => chrome.storage.local.get(['ruleMode','ruleCount','ruleError']))()",
            ),
            timeout=12.0,
            step=0.5,
        )
        dnr = await dnr_check(browser, session)
        check(
            "re-enabled extension restores rules",
            state.get("ruleMode") == "redirect" and state.get("ruleCount", 0) > 0 and "adult" in dnr["rulesets"] and dnr["searchMatches"] > 0,
            json.dumps({"state": state, "dnr": dnr}),
        )
        popup = await popup_state(browser, ext_id, "AI ready.")
        check(
            "re-enabled extension restores the AI",
            popup and popup["dot"] == "dot ok" and popup["text"].startswith("AI ready."),
            json.dumps(popup),
        )
    finally:
        await close_browser(browser)


async def run_missing_model(report: dict, root: str, headless: bool):
    checks = report["checks"]

    def check(name: str, ok: bool, detail: str = ""):
        checks.append({"name": name, "ok": bool(ok), "detail": detail})
        print(f"  {'ok  ' if ok else 'FAIL'} {name}", flush=True)

    ext_dir = prepare_probe_copy(os.path.join(root, "nomodel"), keep_model=False)
    profile = os.path.join(root, "profile-nomodel")
    browser = launch(root, profile, [ext_dir], "nomodel-1", headless)
    try:
        await browser.connect()
        ext_id, _worker, session = await browser.find_extension(report["extension_name"])
        await bst.wait_rule_state(browser, session, "redirect")
        dnr = await dnr_check(browser, session)
        check(
            "missing model still blocks with site rules",
            "adult" in dnr["rulesets"] and dnr["searchMatches"] > 0 and dnr["controlMatches"] == 0,
            json.dumps(dnr),
        )
        popup = await popup_state(browser, ext_id, "cannot run", timeout=25.0)
        check(
            "missing model popup is red and says site blocking still works",
            popup
            and popup["dot"] == "dot bad"
            and "cannot run" in popup["text"].lower()
            and "site blocking still works" in popup["text"].lower(),
            json.dumps(popup),
        )

        source_model = os.path.join(bs.EXT, "models", "notsosafety-nano.onnx")
        target_model = os.path.join(ext_dir, "models", "notsosafety-nano.onnx")
        os.makedirs(os.path.dirname(target_model), exist_ok=True)
        shutil.copyfile(source_model, target_model)
        await reload_extension(browser, ext_id)
        ext_id, _worker, session = await browser.find_extension(report["extension_name"], timeout=120.0)
        await bst.wait_rule_state(browser, session, "redirect")
        popup = await popup_state(browser, ext_id, "AI ready.", timeout=35.0)
        check(
            "restored model and reload make the popup operational",
            popup and popup["dot"] == "dot ok" and popup["text"].startswith("AI ready."),
            json.dumps(popup),
        )
        answer = await probe_eval(
            browser,
            ext_id,
            """
            (async () => {
              const canvas = document.createElement('canvas');
              canvas.width = 64;
              canvas.height = 64;
              const ctx = canvas.getContext('2d');
              ctx.fillStyle = '#3355aa';
              ctx.fillRect(0, 0, 64, 64);
              const dataUrl = canvas.toDataURL('image/jpeg', 0.8);
              return await chrome.runtime.sendMessage({ type: 'classifyData', dataUrl });
            })()
            """,
        )
        check(
            "restored model classifies a synthetic picture",
            answer and not answer.get("error") and answer.get("verdict") in ("safe", "explicit", "suggestive"),
            json.dumps(answer),
        )
    finally:
        await close_browser(browser)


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

    root = tempfile.mkdtemp(prefix="pornguard-lifecycle-")
    try:
        asyncio.run(run_main(report, root, not args.headful))
        asyncio.run(run_missing_model(report, root, not args.headful))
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
