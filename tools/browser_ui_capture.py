"""Capture real Edge screenshots of the popup, options page and block page.

Run from the guardian folder:

    python tools/browser_ui_capture.py
    python tools/browser_ui_capture.py --out-dir V014_UI_SCREENSHOTS --report tools/browser_ui_report.json

The test uses throw-away copies of the extension and temporary profiles.
All pages are extension pages or harmless test fixtures:
  * popup and options states are set in the copy's storage only,
  * the partial state uses the real rule-refusal fallback,
  * the rules-unavailable state uses a synthetic storage state (marked below),
  * the block page shows a harmless example.test address.

It also records keyboard tab order and accessible names for the popup and
options page, and takes a focused-switch screenshot.
"""

from __future__ import annotations

import argparse
import asyncio
import base64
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

BASE = os.path.dirname(HERE)
BAD_URL = "http://[bad"


async def open_page(browser, url, width, height, ready_script, timeout=25.0, mobile=False):
    created = await browser.send("Target.createTarget", {"url": url})
    target_id = created["targetId"]
    session = await browser.attach(target_id)
    await browser.send("Page.enable", {}, session)
    await browser.send(
        "Emulation.setDeviceMetricsOverride",
        {"width": width, "height": height, "deviceScaleFactor": 1, "mobile": mobile},
        session,
    )

    async def ready():
        try:
            return await browser.evaluate(ready_script, session, await_promise=False)
        except Exception:  # noqa: BLE001
            return None

    await bst.wait_until(ready, timeout=timeout, step=0.3)
    return target_id, session


async def capture(browser, session, path, full=False):
    params = {"format": "png", "fromSurface": True}
    if full:
        metrics = await browser.send("Page.getLayoutMetrics", {}, session)
        size = metrics.get("cssContentSize") or metrics.get("contentSize")
        params["captureBeyondViewport"] = True
        params["clip"] = {
            "x": 0,
            "y": 0,
            "width": max(1, size["width"]),
            "height": max(1, size["height"]),
            "scale": 1,
        }
    result = await browser.send("Page.captureScreenshot", params, session)
    data = base64.b64decode(result["data"])
    with open(path, "wb") as fh:
        fh.write(data)
    return {"path": os.path.relpath(path, BASE).replace(os.sep, "/"), "bytes": len(data)}


async def close_target(browser, target_id):
    try:
        await browser.send("Target.closeTarget", {"targetId": target_id})
    except Exception:  # noqa: BLE001
        pass


POPUP_READY = """
(() => {
  const text = document.getElementById('statusText');
  if (!text) return false;
  const value = text.textContent || '';
  if (value.includes('Checking protection')) return false;
  return VALUE_OK(value);
})()
"""

POPUP_INFO = """
(() => {
  const text = document.getElementById('statusText');
  const dot = document.getElementById('dot');
  const box = document.querySelector('.status');
  const body = document.body;
  const style = getComputedStyle(text);
  const rect = text.getBoundingClientRect();
  return {
    statusText: text ? text.textContent : '',
    dot: dot ? dot.className : '',
    enabled: Boolean(document.getElementById('enabled') && document.getElementById('enabled').checked),
    viewport: [innerWidth, innerHeight],
    horizontalOverflow: document.documentElement.scrollWidth > innerWidth,
    statusWidth: Math.round(rect.width),
    statusHeight: Math.round(rect.height),
    lineHeight: style.lineHeight,
    statusBoxWidth: box ? Math.round(box.getBoundingClientRect().width) : 0,
    bodyHeight: Math.round(body.getBoundingClientRect().height),
  };
})()
"""

OPTIONS_READY = """
(() => {
  const text = document.getElementById('stateText');
  if (!text) return false;
  const value = text.textContent || '';
  if (value.includes('Checking protection')) return false;
  return VALUE_OK(value);
})()
"""

OPTIONS_INFO = """
(() => {
  const state = document.getElementById('stateText');
  const dot = document.getElementById('dot');
  const banner = document.getElementById('ruleBanner');
  const ruleText = document.getElementById('ruleText');
  const lock = document.getElementById('lockBanner');
  const stateBox = state ? state.parentElement.getBoundingClientRect() : null;
  const bannerBox = banner && !banner.hidden ? banner.getBoundingClientRect() : null;
  const lockBox = lock && !lock.hidden ? lock.getBoundingClientRect() : null;
  const style = state ? getComputedStyle(state) : null;
  return {
    stateText: state ? state.textContent : '',
    dot: dot ? dot.className : '',
    ruleBannerHidden: banner ? banner.hidden : null,
    ruleText: ruleText ? ruleText.textContent : '',
    lockBannerHidden: lock ? lock.hidden : null,
    viewport: [innerWidth, innerHeight],
    horizontalOverflow: document.documentElement.scrollWidth > innerWidth,
    stateBox: stateBox ? { width: Math.round(stateBox.width), height: Math.round(stateBox.height) } : null,
    ruleBannerBox: bannerBox ? { width: Math.round(bannerBox.width), height: Math.round(bannerBox.height) } : null,
    lockBannerBox: lockBox ? { width: Math.round(lockBox.width), height: Math.round(lockBox.height) } : null,
    stateLineHeight: style ? style.lineHeight : '',
    rulesTextWrapped: ruleText ? ruleText.getBoundingClientRect().height > parseFloat(getComputedStyle(ruleText).lineHeight) * 1.4 : false,
  };
})()
"""

BLOCKED_READY = """
(() => {
  const host = document.getElementById('host');
  return Boolean(host && (host.textContent || '').includes('example.test'));
})()
"""

KEYBOARD_SCRIPT = """
(() => {
  const e = document.activeElement;
  if (!e) return null;
  const style = getComputedStyle(e);
  let name = e.getAttribute('aria-label') || e.getAttribute('title') || '';
  if (!name && e.labels && e.labels.length) {
    name = Array.from(e.labels).map((l) => l.textContent || '').join(' ').trim();
  }
  if (!name && e.placeholder) name = e.placeholder;
  if (!name) name = (e.textContent || '').trim();
  const rect = e.getBoundingClientRect();
  const visible = rect.width > 0 && rect.height > 0 && style.visibility !== 'hidden' && parseFloat(style.opacity) > 0.01;
  const next = e.nextElementSibling;
  const nextStyle = next ? getComputedStyle(next) : null;
  return {
    tag: e.tagName,
    id: e.id,
    type: e.type || '',
    className: String(e.className || ''),
    accessibleName: name,
    visible,
    opacity: style.opacity,
    outline: `${style.outlineStyle} ${style.outlineWidth} ${style.outlineColor}`,
    boxShadow: style.boxShadow,
    siblingOutline: nextStyle ? `${nextStyle.outlineStyle} ${nextStyle.outlineWidth} ${nextStyle.outlineColor}` : '',
    rect: { width: Math.round(rect.width), height: Math.round(rect.height) },
  };
})()
"""


async def press_tab(browser, session):
    for kind in ("rawKeyDown", "keyUp"):
        await browser.send(
            "Input.dispatchKeyEvent",
            {"type": kind, "key": "Tab", "code": "Tab", "windowsVirtualKeyCode": 9, "nativeVirtualKeyCode": 9},
            session,
        )
    await asyncio.sleep(0.15)


async def capture_popup(browser, ext_id, out_dir, name, value_ok, report, full_wait=25.0):
    url = f"chrome-extension://{ext_id}/popup.html"
    script = "(() => { const t = document.getElementById('statusText'); if (!t) return false; const v = t.textContent || ''; if (v.includes('Checking protection')) return false; return (" + value_ok + ")(v); })()"
    target, session = await open_page(browser, url, 300, 360, script, timeout=full_wait)
    info = await browser.evaluate(POPUP_INFO, session)
    shot = await capture(browser, session, os.path.join(out_dir, f"{name}.png"))
    report["captures"][name] = {"page": "popup", "state": info, "image": shot}
    return target, session


async def capture_options(browser, ext_id, out_dir, name, value_ok, report, width=1280, height=900, full=False, wait=25.0):
    url = f"chrome-extension://{ext_id}/options.html"
    script = "(() => { const t = document.getElementById('stateText'); if (!t) return false; const v = t.textContent || ''; if (v.includes('Checking protection')) return false; return (" + value_ok + ")(v); })()"
    target, session = await open_page(browser, url, width, height, script, timeout=wait)
    info = await browser.evaluate(OPTIONS_INFO, session)
    shot = await capture(browser, session, os.path.join(out_dir, f"{name}.png"), full=full)
    report["captures"][name] = {"page": "options", "state": info, "image": shot}
    return target, session


async def set_enabled(browser, session, enabled):
    await bst.set_enabled(browser, session, enabled)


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


async def warm_ai_text(browser, ext_id, text, timeout=30.0):
    url = f"chrome-extension://{ext_id}/popup.html"
    created = await browser.send("Target.createTarget", {"url": url})
    target = created["targetId"]
    session = await browser.attach(target)
    try:
        async def done():
            try:
                val = await browser.evaluate(bst.POPUP_SCRIPT, session)
                return val if val and text in val["text"] else None
            except Exception:  # noqa: BLE001
                return None

        return await bst.wait_until(done, timeout=timeout, step=0.4)
    finally:
        await close_target(browser, target)


async def keyboard_probe(browser, ext_id, page, out_dir, report):
    if page == "popup":
        url = f"chrome-extension://{ext_id}/popup.html"
        width, height = 300, 360
        ready = "(() => Boolean(document.getElementById('enabled')))()"
    else:
        url = f"chrome-extension://{ext_id}/options.html"
        width, height = 1280, 900
        ready = "(() => Boolean(document.getElementById('fEnabled')))()"
    target, session = await open_page(browser, url, width, height, ready)
    await asyncio.sleep(0.5)
    steps = []
    for index in range(6):
        await press_tab(browser, session)
        info = await browser.evaluate(KEYBOARD_SCRIPT, session)
        steps.append({"step": index + 1, "focused": info})
        if page == "popup" and index == 0:
            shot = await capture(browser, session, os.path.join(out_dir, "popup_focus_switch.png"))
            report["captures"]["popup_focus_switch"] = {"page": "popup", "state": {"focus": info}, "image": shot}
        if page == "options" and index == 0:
            shot = await capture(browser, session, os.path.join(out_dir, "options_focus_switch.png"))
            report["captures"]["options_focus_switch"] = {"page": "options", "state": {"focus": info}, "image": shot}
    report["keyboard"][page] = steps
    await close_target(browser, target)


async def run_with_model(report, root, out_dir, headless):
    ext_dir = bs.prepare_copy(os.path.join(root, "with-model"), keep_model=True)
    browser = bs.new_browser(os.path.join(root, "with-model"), ext_dir, True, headless)
    try:
        await browser.connect()
        ext_id, _worker, session = await browser.find_extension(report["extension_name"])
        report["extension_id"] = ext_id
        await bst.wait_rule_state(browser, session, "redirect")
        await warm_ai_text(browser, ext_id, "AI ready")

        target, _s = await capture_popup(browser, ext_id, out_dir, "popup_operational", "v => v.startsWith('AI ready.')", report)
        await close_target(browser, target)
        target, _s = await capture_options(browser, ext_id, out_dir, "options_operational", "v => v.startsWith('AI ready')", report)
        await close_target(browser, target)
        target, _s = await capture_options(browser, ext_id, out_dir, "options_operational_full", "v => v.startsWith('AI ready')", report, full=True)
        await close_target(browser, target)

        await keyboard_probe(browser, ext_id, "popup", out_dir, report)
        await keyboard_probe(browser, ext_id, "options", out_dir, report)

        await set_enabled(browser, session, False)
        await bst.wait_rule_state(browser, session, "off")
        target, _s = await capture_popup(browser, ext_id, out_dir, "popup_disabled", "v => v.includes('Protection is off')", report)
        await close_target(browser, target)
        target, _s = await capture_options(browser, ext_id, out_dir, "options_disabled", "v => v.includes('Protection is off')", report)
        await close_target(browser, target)

        await set_enabled(browser, session, True)
        await bst.wait_rule_state(browser, session, "redirect")
        await warm_ai_text(browser, ext_id, "AI ready")

        # Real rule-refusal fallback: partial protection in amber.
        await set_redirect_url(browser, session, BAD_URL)
        await bst.send_from_page(browser, ext_id, {"type": "refreshRules"})
        await bst.wait_rule_state(browser, session, "block", timeout=15.0)
        target, _s = await capture_popup(browser, ext_id, out_dir, "popup_partial", "v => v.includes('block page cannot show')", report)
        await close_target(browser, target)
        target, _s = await capture_options(browser, ext_id, out_dir, "options_partial", "v => v.includes('block page cannot show')", report)
        await close_target(browser, target)

        await set_redirect_url(browser, session, "")
        await bst.send_from_page(browser, ext_id, {"type": "refreshRules"})
        await bst.wait_rule_state(browser, session, "redirect", timeout=15.0)
        await warm_ai_text(browser, ext_id, "AI ready")

        # Synthetic failed-rules state for the screenshot only (marked in report).
        await bst.inject_rule_state(browser, session, "failed", 0, "test rule failure")
        target, _s = await capture_popup(browser, ext_id, out_dir, "popup_rules_unavailable", "v => v.includes('Site blocking is off')", report)
        await close_target(browser, target)
        target, _s = await capture_options(browser, ext_id, out_dir, "options_rules_unavailable", "v => v.includes('Site blocking is off')", report)
        await close_target(browser, target)
        target, _s = await capture_options(browser, ext_id, out_dir, "options_rules_unavailable_narrow", "v => v.includes('Site blocking is off')", report, width=760, height=900)
        await close_target(browser, target)
        await bst.send_from_page(browser, ext_id, {"type": "refreshRules"})
        await bst.wait_rule_state(browser, session, "redirect", timeout=15.0)

        # Blocked page with a harmless test address.
        url = f"chrome-extension://{ext_id}/blocked.html?u=https%3A%2F%2Fexample.test%2F"
        for name, width, height in (("blocked_desktop", 1280, 900), ("blocked_mobile", 390, 844)):
            target, session_tab = await open_page(browser, url, width, height, BLOCKED_READY, mobile=width < 500)
            await asyncio.sleep(0.4)
            shot = await capture(browser, session_tab, os.path.join(out_dir, f"{name}.png"))
            info = await browser.evaluate(
                """
                (() => {
                  const host = document.getElementById('host');
                  const quote = document.getElementById('quote');
                  return {
                    host: host ? host.textContent : '',
                    quoteHidden: quote ? quote.hidden : null,
                    quote: quote ? quote.textContent : '',
                    viewport: [innerWidth, innerHeight],
                    horizontalOverflow: document.documentElement.scrollWidth > innerWidth,
                    bodyHeight: Math.round(document.body.getBoundingClientRect().height),
                  };
                })()
                """,
                session_tab,
            )
            report["captures"][name] = {"page": "blocked", "state": info, "image": shot}
            await close_target(browser, target)
    finally:
        bs.stop(browser)


async def run_without_model(report, root, out_dir, headless):
    ext_dir = bs.prepare_copy(os.path.join(root, "no-model"), keep_model=False)
    browser = bs.new_browser(os.path.join(root, "no-model"), ext_dir, False, headless)
    try:
        await browser.connect()
        ext_id, _worker, session = await browser.find_extension(report["extension_name"])
        report["no_model_extension_id"] = ext_id
        await bst.wait_rule_state(browser, session, "redirect")
        await warm_ai_text(browser, ext_id, "cannot run", timeout=20.0)
        target, _s = await capture_popup(browser, ext_id, out_dir, "popup_ai_unavailable", "v => v.includes('AI cannot run')", report)
        await close_target(browser, target)
        target, _s = await capture_options(browser, ext_id, out_dir, "options_ai_unavailable", "v => v.includes('AI cannot run')", report)
        await close_target(browser, target)
    finally:
        bs.stop(browser)


def build_checks(report):
    checks = []

    def check(name, ok, detail=""):
        checks.append({"name": name, "ok": bool(ok), "detail": detail})

    cap = report["captures"]
    op = cap["popup_operational"]["state"]
    check("operational popup is green and has no overflow", op["dot"] == "dot ok" and not op["horizontalOverflow"], json.dumps(op))
    opt = cap["options_operational"]["state"]
    check("operational options is green and has no overflow", opt["dot"] == "dot ok" and not opt["horizontalOverflow"], json.dumps(opt))

    for name, state_key, dot, text_part in (
        ("popup_disabled", "popup", "dot", "Protection is off"),
        ("options_disabled", "options", "dot", "Protection is off"),
        ("popup_ai_unavailable", "popup", "dot bad", "AI cannot run"),
        ("options_ai_unavailable", "options", "dot bad", "AI cannot run"),
        ("popup_rules_unavailable", "popup", "dot bad", "Site blocking is off"),
        ("options_rules_unavailable", "options", "dot bad", "Site blocking is off"),
        ("popup_partial", "popup", "dot warn", "block page cannot show"),
        ("options_partial", "options", "dot warn", "block page cannot show"),
    ):
        state = cap[name]["state"]
        text = state["statusText"] if state_key == "popup" else state["stateText"]
        check(
            f"{name} shows the right dot and text",
            state["dot"] == dot and text_part in text and not state["horizontalOverflow"],
            json.dumps(state),
        )
        if state_key == "options":
            banner_ok = (state["ruleBannerHidden"] is False) if name in ("options_rules_unavailable", "options_partial") else (state["ruleBannerHidden"] is True)
            check(f"{name} shows the correct rule banner", banner_ok, json.dumps(state))

    narrow = cap["options_rules_unavailable_narrow"]["state"]
    check(
        "options narrow layout wraps the long rule text without horizontal overflow",
        not narrow["horizontalOverflow"],
        json.dumps(narrow),
    )
    for name in ("blocked_desktop", "blocked_mobile"):
        state = cap[name]["state"]
        check(
            f"{name} shows the harmless host and no overflow",
            "example.test" in state["host"] and not state["horizontalOverflow"],
            json.dumps(state),
        )

    # Keyboard: switches must be reachable, but check what a keyboard user sees.
    popup_keys = report["keyboard"]["popup"]
    options_keys = report["keyboard"]["options"]
    check(
        "popup switch is in the tab order",
        bool(popup_keys and popup_keys[0]["focused"] and popup_keys[0]["focused"]["id"] == "enabled"),
        json.dumps(popup_keys[:2]),
    )
    check(
        "options first switch is in the tab order",
        bool(options_keys and options_keys[0]["focused"] and options_keys[0]["focused"]["id"] == "fEnabled"),
        json.dumps(options_keys[:2]),
    )
    popup_focus = popup_keys[0]["focused"] if popup_keys else None
    options_focus = options_keys[0]["focused"] if options_keys else None
    check(
        "popup switch has a visible focus outline",
        bool(popup_focus and popup_focus.get("siblingOutline", "").startswith("solid")),
        json.dumps(popup_focus),
    )
    check(
        "popup switch has an accessible name",
        bool(popup_focus and popup_focus["accessibleName"]),
        json.dumps(popup_focus),
    )
    check(
        "options switch has a visible focus outline",
        bool(options_focus and options_focus.get("siblingOutline", "").startswith("solid")),
        json.dumps(options_focus),
    )
    check(
        "options switch has an accessible name",
        bool(options_focus and options_focus["accessibleName"]),
        json.dumps(options_focus),
    )
    check(
        "options hidden banners are not visible",
        cap["options_operational"]["state"]["ruleBannerBox"] is None
        and cap["options_operational"]["state"]["lockBannerBox"] is None
        and cap["options_disabled"]["state"]["ruleBannerBox"] is None
        and cap["options_disabled"]["state"]["lockBannerBox"] is None,
        json.dumps({
            "operational_rule": cap["options_operational"]["state"]["ruleBannerBox"],
            "operational_lock": cap["options_operational"]["state"]["lockBannerBox"],
            "disabled_rule": cap["options_disabled"]["state"]["ruleBannerBox"],
            "disabled_lock": cap["options_disabled"]["state"]["lockBannerBox"],
        }),
    )
    return checks


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--out-dir", default=os.path.join(BASE, "V014_UI_SCREENSHOTS"))
    parser.add_argument("--report", default=os.path.join(HERE, "browser_ui_report.json"))
    parser.add_argument("--browser", default="edge", choices=["edge", "chrome"])
    parser.add_argument("--headful", action="store_true")
    parser.add_argument("--keep", action="store_true")
    args = parser.parse_args()
    bs.set_browser(args.browser)

    out_dir = os.path.abspath(args.out_dir)
    os.makedirs(out_dir, exist_ok=True)

    report = {
        "date": time.strftime("%Y-%m-%d %H:%M:%S"),
        "browser": "",
        "extension_name": "",
        "extension_version": "",
        "notes": {
            "partial": "Real rule-refusal fallback: custom redirect URL 'http://[bad' is refused by Edge.",
            "rules_unavailable": "Synthetic storage state (ruleMode 'failed', ruleError 'test rule failure') for the screenshot only.",
            "blocked_page": "Harmless example.test address; default settings.",
        },
        "captures": {},
        "keyboard": {},
        "checks": [],
    }
    version = bs.subprocess.run([bs.browser_path(), "--version"], capture_output=True, text=True, check=False)
    report["browser"] = (version.stdout or "").strip()
    with open(os.path.join(bs.EXT, "manifest.json"), encoding="utf-8") as fh:
        manifest = json.load(fh)
    report["extension_name"] = manifest["name"]
    report["extension_version"] = manifest["version"]

    root = tempfile.mkdtemp(prefix="pornguard-ui-")
    try:
        asyncio.run(run_with_model(report, root, out_dir, not args.headful))
        asyncio.run(run_without_model(report, root, out_dir, not args.headful))
    finally:
        if args.keep:
            print(f"profile kept in {root}")
        else:
            shutil.rmtree(root, ignore_errors=True)

    checks = build_checks(report)
    report["checks"] = checks
    text = json.dumps(report, indent=2)
    print(text)
    if args.report:
        with open(args.report, "w", encoding="utf-8", newline="\n") as fh:
            fh.write(text + "\n")
    failed = [c for c in checks if not c["ok"]]
    print(f"\n{len(checks) - len(failed)} passed, {len(failed)} failed")
    for item in failed:
        print(f"  FAIL {item['name']}: {item['detail']}")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
