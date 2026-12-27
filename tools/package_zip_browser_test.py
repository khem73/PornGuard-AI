#!/usr/bin/env python3
"""Load and exercise an exact packaged PornGuard AI ZIP in a fresh browser profile."""

import argparse
import asyncio
import base64
import hashlib
import http.server
import threading
import json
import os
import shutil
import struct
import sys
import tempfile
import time
import zipfile
import zlib

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import browser_smoke as bs

ROOT = os.path.dirname(HERE)


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def make_png(width=64, height=64, rgb=(120, 80, 60)):
    raw = b"".join(b"\x00" + bytes(rgb) * width for _ in range(height))

    def chunk(tag, data):
        return struct.pack(">I", len(data)) + tag + data + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)

    return (
        b"\x89PNG\r\n\x1a\n"
        + chunk(b"IHDR", struct.pack(">IIBBBBB", width, height, 8, 2, 0, 0, 0))
        + chunk(b"IDAT", zlib.compress(raw))
        + chunk(b"IEND", b"")
    )


def extract_zip(zip_path, dest):
    if os.path.exists(dest):
        shutil.rmtree(dest)
    os.makedirs(dest)
    with zipfile.ZipFile(zip_path) as zf:
        zf.extractall(dest)
    return dest


async def read_text_page(browser, url, script, timeout=20.0):
    created = await browser.send("Target.createTarget", {"url": url})
    target_id = created["targetId"]
    session = await browser.attach(target_id)
    try:
        await browser.send("Runtime.enable", session=session)
        async def ready():
            try:
                return await browser.evaluate(script, session)
            except Exception:
                return None

        deadline = time.time() + timeout
        last = None
        while time.time() < deadline:
            last = await ready()
            if last is not None:
                break
            await asyncio.sleep(0.3)
        return last
    finally:
        try:
            await browser.send("Target.closeTarget", {"targetId": target_id})
        except Exception:
            pass




async def inspect_responsive_dashboard(browser, dashboard_url):
    """Exercise dashboard navigation and layout at desktop, tablet and phone widths."""
    results = {}
    viewports = [
        ("desktop", 1440, 1000, False),
        ("tablet", 820, 920, True),
        ("phone", 390, 844, True),
    ]
    for name, width, height, mobile in viewports:
        created = await browser.send("Target.createTarget", {"url": dashboard_url})
        target_id = created["targetId"]
        session = await browser.attach(target_id)
        try:
            await browser.send("Runtime.enable", session=session)
            await browser.send(
                "Emulation.setDeviceMetricsOverride",
                {"width": width, "height": height, "deviceScaleFactor": 1, "mobile": mobile},
                session=session,
            )
            deadline = time.time() + 15.0
            snapshot = None
            while time.time() < deadline:
                snapshot = await browser.evaluate(
                    """(() => {
                      if (document.readyState !== "complete" || !document.getElementById("mobileNavToggle")) return null;
                      return {
                        viewport: window.innerWidth,
                        documentWidth: Math.max(document.documentElement.scrollWidth, document.body.scrollWidth),
                        menuDisplay: getComputedStyle(document.getElementById("mobileNavToggle")).display,
                        navButtonCount: document.querySelectorAll("nav button[data-section]").length,
                        sectionCount: document.querySelectorAll("main section[id^='section-']").length,
                        navInitiallyHidden: document.getElementById("primaryNav").getAttribute("aria-hidden") === "true",
                        mainExists: Boolean(document.getElementById("mainContent"))
                      };
                    })()""",
                    session,
                )
                if snapshot:
                    break
                await asyncio.sleep(0.2)
            if not isinstance(snapshot, dict):
                results[name] = {"ok": False, "reason": "dashboard did not finish loading"}
                continue

            mobile_tests = None
            if mobile:
                mobile_tests = await browser.evaluate(
                    """(() => {
                      const toggle = document.getElementById("mobileNavToggle");
                      const close = document.getElementById("mobileNavClose");
                      const nav = document.getElementById("primaryNav");
                      toggle.click();
                      const open = document.body.classList.contains("nav-open")
                        && toggle.getAttribute("aria-expanded") === "true"
                        && nav.getAttribute("aria-hidden") === "false"
                        && document.activeElement === close;
                      document.dispatchEvent(new KeyboardEvent("keydown", {key:"Escape", bubbles:true}));
                      const escaped = !document.body.classList.contains("nav-open")
                        && toggle.getAttribute("aria-expanded") === "false"
                        && document.activeElement === toggle;
                      toggle.click();
                      document.getElementById("navScrim").click();
                      const scrimClosed = !document.body.classList.contains("nav-open");
                      return {open, escaped, scrimClosed};
                    })()""",
                    session,
                )
            else:
                mobile_tests = await browser.evaluate(
                    """(() => ({
                      menuHidden: getComputedStyle(document.querySelector(".mobile-topbar")).display === "none",
                      sidebarSticky: getComputedStyle(document.getElementById("primaryNav")).position === "sticky"
                    }))()""",
                    session,
                )

            navigation = await browser.evaluate(
                """(() => {
                  const results = [];
                  for (const button of document.querySelectorAll("nav button[data-section]")) {
                    const name = button.dataset.section;
                    if (window.matchMedia("(max-width: 860px)").matches) {
                      document.getElementById("mobileNavToggle").click();
                    }
                    button.click();
                    const section = document.getElementById("section-" + name);
                    const active = button.classList.contains("active")
                      && button.getAttribute("aria-current") === "page";
                    const onlyCurrentVisible = Array.from(document.querySelectorAll("main section[id^='section-']"))
                      .filter((panel) => !panel.classList.contains("hidden")).length === 1;
                    const drawerClosed = !window.matchMedia("(max-width: 860px)").matches
                      || !document.body.classList.contains("nav-open");
                    const docWidth = Math.max(document.documentElement.scrollWidth, document.body.scrollWidth);
                    results.push({
                      section: name,
                      visible: Boolean(section && !section.classList.contains("hidden")),
                      active,
                      onlyCurrentVisible,
                      drawerClosed,
                      noPageOverflow: docWidth <= window.innerWidth + 1
                    });
                  }
                  return results;
                })()""",
                session,
            )
            page_overflow = snapshot.get("documentWidth", width) <= snapshot.get("viewport", width) + 1
            section_checks = isinstance(navigation, list) and len(navigation) == 7 and all(
                isinstance(item, dict) and item.get("visible") and item.get("active")
                and item.get("onlyCurrentVisible") and item.get("drawerClosed")
                and item.get("noPageOverflow") for item in navigation
            )
            mobile_ok = (
                isinstance(mobile_tests, dict)
                and (mobile_tests.get("open") and mobile_tests.get("escaped") and mobile_tests.get("scrimClosed")
                     if mobile else mobile_tests.get("menuHidden") and mobile_tests.get("sidebarSticky"))
            )
            results[name] = {
                "ok": bool(page_overflow and section_checks and mobile_ok
                           and snapshot.get("navButtonCount") == 7
                           and snapshot.get("sectionCount") == 7),
                "viewport": width,
                "snapshot": snapshot,
                "mobile_navigation": mobile_tests,
                "section_navigation": navigation,
            }
        except Exception as exc:
            results[name] = {"ok": False, "reason": f"{type(exc).__name__}: {str(exc)[:250]}"}
        finally:
            try:
                await browser.send("Target.closeTarget", {"targetId": target_id})
            except Exception:
                pass
    return results




async def inspect_responsive_settings(browser, options_url):
    """Verify premium Settings at desktop/tablet/phone, including persisted preference saving."""
    results = {}
    for name, width, height, mobile in (
        ("desktop", 1440, 1000, False),
        ("tablet", 820, 920, True),
        ("phone", 390, 844, True),
    ):
        created = await browser.send("Target.createTarget", {"url": options_url})
        target_id = created["targetId"]
        session = await browser.attach(target_id)
        try:
            await browser.send("Runtime.enable", session=session)
            await browser.send(
                "Emulation.setDeviceMetricsOverride",
                {"width": width, "height": height, "deviceScaleFactor": 1, "mobile": mobile},
                session=session,
            )
            deadline = time.time() + 18.0
            snapshot = None
            while time.time() < deadline:
                snapshot = await browser.evaluate(
                    """(() => {
                      const logo = document.querySelector(".settings-brand-mark img");
                      const visibleSelects = Array.from(document.querySelectorAll("select")).filter(select => !select.closest("[hidden]"));
                      const customDropdownsReady = visibleSelects.length >= 4 && visibleSelects.every(select => select.classList.contains("custom-select-source") && select.parentElement.classList.contains("custom-select"));
                      const sidebar = document.getElementById("settingsSidebar");
                      const menuToggle = document.getElementById("settingsMenuToggle");
                      const required = [
                        "fEnabled", "fAdult", "fShorts", "fSafeSearch", "fQuotes",
                        "fSentence", "fReveal", "fAiSiteExit", "fSensitivity", "fMode",
                        "protectionProfile", "timerButtons", "redirectAdd", "redirectSave",
                        "messageAdd", "messageSave", "incognitoButton", "tabBlock", "tabAllow",
                        "listBox", "listInput", "listAdd", "bulkInput", "bulkPreview",
                        "bulkApply", "bulkExport", "diagPreview", "diagDownload",
                        "backupExport", "backupFile", "backupPreview", "backupApply"
                      ];
                      if (document.readyState !== "complete"
                          || !document.getElementById("mainContent")
                          || !document.getElementById("openDashboard")
                          || !document.getElementById("fQuotes")
                          || !document.querySelector(".section-nav")) return null;
                      const missing = required.filter(id => !document.getElementById(id));
                      const offscreen = Array.from(document.querySelectorAll(
                        "header, .page-intro, .section-nav, .card, .field, label, button, input, select, summary"
                      )).filter(el => {
                        const style = getComputedStyle(el);
                        if (style.display === "none" || style.visibility === "hidden") return false;
                        if (el.closest(".settings-sidebar") && !document.body.classList.contains("settings-nav-open")) return false;
                        const r = el.getBoundingClientRect();
                        return r.width > 0 && (r.left < -1 || r.right > window.innerWidth + 1);
                      }).map(el => ({
                        tag: el.tagName, id: el.id || "",
                        className: typeof el.className === "string" ? el.className : "",
                        left: Math.round(el.getBoundingClientRect().left),
                        right: Math.round(el.getBoundingClientRect().right)
                      })).slice(0, 12);
                      const width = Math.max(document.documentElement.scrollWidth, document.body.scrollWidth);
                      return {
                        viewport: window.innerWidth,
                        documentWidth: width,
                        controlCount: document.querySelectorAll("button, input, select, textarea").length,
                        sectionLinks: document.querySelectorAll(".section-nav a").length,
                        customDropdownsReady,
                        sidebarPresent: Boolean(sidebar),
                        menuTogglePresent: Boolean(menuToggle),
                        missingControls: missing,
                        stylesheetLoaded: Array.from(document.styleSheets).some(s => s.href && s.href.endsWith("/options.css")),
                        mascotLoaded: Boolean(logo && logo.complete && logo.naturalWidth > 0),
                        enginePanelAbsent: !document.getElementById("modelWarmBtn")
                          && !document.getElementById("modelDiagnostics")
                          && !document.getElementById("aiEngineHeading"),
                        noHorizontalOverflow: width <= window.innerWidth + 1,
                        offscreenElements: offscreen
                      };
                    })()""",
                    session,
                )
                if snapshot:
                    break
                await asyncio.sleep(0.2)
            if not isinstance(snapshot, dict):
                results[name] = {"ok": False, "reason": "Settings page did not finish loading"}
                continue
            layout_ok = (
                snapshot.get("noHorizontalOverflow") is True
                and snapshot.get("stylesheetLoaded") is True
                and snapshot.get("mascotLoaded") is True
                and snapshot.get("enginePanelAbsent") is True
                and snapshot.get("sectionLinks") == 5
                and snapshot.get("customDropdownsReady") is True
                and snapshot.get("sidebarPresent") is True
                and snapshot.get("menuTogglePresent") is True
                and snapshot.get("controlCount", 0) > 20
                and not snapshot.get("missingControls")
                and not snapshot.get("offscreenElements")
            )
            mobile_navigation = None
            if mobile:
                mobile_navigation = await browser.evaluate(
                    """(() => {
                      const toggle = document.getElementById("settingsMenuToggle");
                      const sidebar = document.getElementById("settingsSidebar");
                      const scrim = document.getElementById("settingsScrim");
                      toggle.click();
                      const opened = document.body.classList.contains("settings-nav-open")
                        && toggle.getAttribute("aria-expanded") === "true"
                        && sidebar.getAttribute("aria-hidden") === "false";
                      document.dispatchEvent(new KeyboardEvent("keydown", {key:"Escape", bubbles:true}));
                      const escaped = !document.body.classList.contains("settings-nav-open")
                        && toggle.getAttribute("aria-expanded") === "false"
                        && document.activeElement === toggle;
                      toggle.click();
                      scrim.click();
                      const scrimClosed = !document.body.classList.contains("settings-nav-open");
                      return {opened, escaped, scrimClosed};
                    })()""",
                    session,
                )
            else:
                mobile_navigation = await browser.evaluate(
                    """(() => ({
                      sidebarDocked: getComputedStyle(document.getElementById("settingsSidebar")).position === "sticky",
                      menuHidden: getComputedStyle(document.querySelector(".settings-mobile-topbar")).display === "none"
                    }))()""",
                    session,
                )
            dropdown_keyboard = await browser.evaluate(
                """(() => {
                  const trigger = document.getElementById("bulkModeCustomTrigger");
                  const select = document.getElementById("bulkMode");
                  if (!trigger || !select) return {ok:false,reason:"custom dropdown missing"};
                  const before = select.value;
                  trigger.focus();
                  trigger.dispatchEvent(new KeyboardEvent("keydown",{key:"ArrowDown",bubbles:true,cancelable:true}));
                  const menu = document.getElementById("bulkModeCustomMenu");
                  const opened = menu && !menu.hidden && trigger.getAttribute("aria-expanded") === "true";
                  const focusedOption = menu && menu.contains(document.activeElement);
                  document.activeElement.dispatchEvent(new KeyboardEvent("keydown",{key:"Escape",bubbles:true,cancelable:true}));
                  const escaped = menu.hidden && trigger.getAttribute("aria-expanded") === "false"
                    && document.activeElement === trigger;
                  trigger.click();
                  const selected = menu && menu.querySelector('[aria-selected="true"]');
                  if (selected) selected.click();
                  const selectedWithoutValueChange = select.value === before && menu.hidden;
                  return {ok:Boolean(opened && focusedOption && escaped && selectedWithoutValueChange),opened,focusedOption,escaped,selectedWithoutValueChange};
                })()""",
                session,
            )
            persistence = None
            if name == "desktop":
                initial = await browser.evaluate(
                    'chrome.storage.local.get("settings").then(({settings}) => ({longSentence:settings ? settings.longSentence === true : false, lockUntil:Number(settings && settings.lockUntil || 0)}))',
                    session,
                )
                if isinstance(initial, dict) and isinstance(initial.get("longSentence"), bool) and initial.get("lockUntil", 0) <= int(time.time() * 1000):
                    await browser.evaluate('document.getElementById("fSentence").click()', session)
                    enabled = await browser.evaluate(
                        'chrome.storage.local.get("settings").then(({settings}) => settings && settings.longSentence)',
                        session,
                    )
                    await browser.evaluate('document.getElementById("fSentence").click()', session)
                    restored = await browser.evaluate(
                        'chrome.storage.local.get("settings").then(({settings}) => settings && settings.longSentence)',
                        session,
                    )
                    persistence = {
                        "initial": initial["longSentence"],
                        "enabled": enabled,
                        "restored": restored,
                        "ok": enabled is True and restored is initial["longSentence"],
                    }
                else:
                    persistence = {"ok": False, "reason": "Settings are timer-locked in the disposable browser profile"}
            results[name] = {
                "ok": bool(layout_ok
                           and (mobile_navigation or {}).get("opened" if mobile else "sidebarDocked") is True
                           and (mobile_navigation or {}).get("escaped" if mobile else "menuHidden") is True
                           and (mobile_navigation or {}).get("scrimClosed" if mobile else "menuHidden") is True
                           and (dropdown_keyboard or {}).get("ok") is True
                           and (name != "desktop" or (persistence or {}).get("ok") is True)),
                "viewport": width,
                "snapshot": snapshot,
                "mobile_navigation": mobile_navigation,
                "custom_dropdown_keyboard": dropdown_keyboard,
                "settings_persistence": persistence,
            }
        except Exception as exc:
            results[name] = {"ok": False, "reason": f"{type(exc).__name__}: {str(exc)[:300]}"}
        finally:
            try:
                await browser.send("Target.closeTarget", {"targetId": target_id})
            except Exception:
                pass
    return results


POPUP_SCRIPT = "(() => { const t=document.getElementById('statusText'); return t ? t.textContent : null; })()"
OPTIONS_SCRIPT = "(() => { const t=document.getElementById('stateText'); return t ? t.textContent : null; })()"
ONBOARDING_SCRIPT = "(() => document.title || document.body.innerText.slice(0,200))()"
DASHBOARD_SCRIPT = "(() => document.title || document.body.innerText.slice(0,200))()"



async def accept_privacy_through_onboarding(browser, onboarding_url, popup_url):
    """Review disclosure and activate consent with real CDP mouse input."""
    created = await browser.send("Target.createTarget", {"url": onboarding_url})
    target_id = created["targetId"]
    session = await browser.attach(target_id)
    click_evidence = {"page_loaded": False, "checkbox_clicked": False, "enable_clicked": False}
    try:
        await browser.send("Runtime.enable", session=session)
        deadline = time.time() + 20.0
        disclosure = None
        while time.time() < deadline:
            try:
                disclosure = await browser.evaluate(
                    """(() => {
                      const section = document.getElementById("privacyDisclosure");
                      const version = document.getElementById("version");
                      const modelStatus = document.getElementById("modelStatus");
                      if (!section || !version || version.textContent !== "0.16.0"
                          || !modelStatus || !modelStatus.textContent.includes("Image detection is available")) {
                        return null;
                      }
                      const text = (section.innerText || "").toLowerCase();
                      const required = [
                        "website content access", "image and video access",
                        "local ai inference", "original hosts", "host metadata",
                        "local storage", "your controls", "when disabled"
                      ];
                      const missing = required.filter((item) => !text.includes(item));
                      return { text, missing };
                    })()""",
                    session,
                )
            except Exception:
                disclosure = None
            if disclosure is not None:
                break
            await asyncio.sleep(0.2)

        if not isinstance(disclosure, dict):
            return {"ok": False, "reason": "privacy disclosure did not load",
                    "click_evidence": click_evidence}
        if disclosure.get("missing"):
            return {"ok": False, "reason": "privacy disclosure text incomplete",
                    "missing": disclosure["missing"], "click_evidence": click_evidence}
        click_evidence["page_loaded"] = True

        async def click_element(element_id):
            expression = """(() => {
                  const el = document.getElementById("__ELEMENT_ID__");
                  if (!el) return null;
                  el.scrollIntoView({block:"center", inline:"center"});
                  const r = el.getBoundingClientRect();
                  return {x:r.left + r.width/2, y:r.top + r.height/2,
                          width:r.width, height:r.height,
                          disabled: !!el.disabled};
                })()""".replace("__ELEMENT_ID__", element_id)
            rect = await browser.evaluate(expression, session)
            if not isinstance(rect, dict) or rect.get("width", 0) <= 0 or rect.get("height", 0) <= 0:
                return {"ok": False, "reason": f"{element_id} has no visible hit target", "rect": rect}
            if rect.get("disabled"):
                return {"ok": False, "reason": f"{element_id} is disabled before click", "rect": rect}
            x, y = rect["x"], rect["y"]
            await browser.send("Input.dispatchMouseEvent",
                               {"type":"mouseMoved","x":x,"y":y}, session=session)
            await browser.send("Input.dispatchMouseEvent",
                               {"type":"mousePressed","x":x,"y":y,"button":"left","clickCount":1},
                               session=session)
            await browser.send("Input.dispatchMouseEvent",
                               {"type":"mouseReleased","x":x,"y":y,"button":"left","clickCount":1},
                               session=session)
            return {"ok": True, "rect": rect}

        checkbox_result = await click_element("privacyReadCheck")
        click_evidence["checkbox_clicked"] = checkbox_result.get("ok") is True
        if not checkbox_result.get("ok"):
            return {"ok": False, "reason": "privacy checkbox click failed",
                    "checkbox": checkbox_result, "click_evidence": click_evidence}

        # Wait for the checkbox's real change handler to enable the button.
        deadline = time.time() + 5.0
        enabled = False
        while time.time() < deadline:
            try:
                enabled = await browser.evaluate(
                    """(() => {
                      const check = document.getElementById("privacyReadCheck");
                      const button = document.getElementById("enableProtectionBtn");
                      return !!(check && check.checked && button && !button.disabled);
                    })()""",
                    session,
                )
            except Exception:
                enabled = False
            if enabled:
                break
            await asyncio.sleep(0.1)
        if not enabled:
            return {"ok": False, "reason": "checkbox interaction did not enable protection button",
                    "checkbox": checkbox_result, "click_evidence": click_evidence}

        button_result = await click_element("enableProtectionBtn")
        click_evidence["enable_clicked"] = button_result.get("ok") is True
        if not button_result.get("ok"):
            return {"ok": False, "reason": "enable button click failed",
                    "button": button_result, "click_evidence": click_evidence}

        # Keep the page alive for status inspection; the production handler
        # still executes acceptPrivacyDisclosure from the actual click event.
        await browser.evaluate("window.close = () => {}", session)

        deadline = time.time() + 15.0
        ui_status = ""
        while time.time() < deadline:
            try:
                ui_status = await browser.evaluate(
                    """(() => {
                      const status = document.getElementById("privacyStatus");
                      return status ? status.textContent : "";
                    })()""",
                    session,
                )
            except Exception:
                ui_status = ""
            if "Protection enabled" in (ui_status or ""):
                break
            await asyncio.sleep(0.2)
    finally:
        try:
            await browser.send("Target.closeTarget", {"targetId": target_id})
        except Exception:
            pass

    # Verify state through the extension's public status message. Never write
    # consent storage directly from this harness.
    deadline = time.time() + 15.0
    last_status = None
    while time.time() < deadline:
        try:
            last_status = await read_text_page(
                browser, popup_url,
                'chrome.runtime.sendMessage({type:"engineStatus"})',
                timeout=3.0,
            )
            if isinstance(last_status, dict) and last_status.get("privacyConsent") is True:
                return {
                    "ok": True,
                    "disclosure_items_verified": 8,
                    "checkbox_clicked": click_evidence["checkbox_clicked"],
                    "enable_button_clicked": click_evidence["enable_clicked"],
                    "status_text": ui_status,
                    "engine_status": last_status,
                }
        except Exception:
            pass
        await asyncio.sleep(0.4)
    return {
        "ok": False,
        "reason": "consent not visible in extension status after actual UI clicks",
        "click_evidence": click_evidence,
        "status_text": ui_status,
        "last_engine_status": last_status,
    }


async def exercise_credential_free_media_fetch(browser, ext_id, image_url):
    """Classify a same-host synthetic image and return the extension result."""
    popup_url = f"chrome-extension://{ext_id}/popup.html"
    created = await browser.send("Target.createTarget", {"url": popup_url})
    target_id = created["targetId"]
    session = await browser.attach(target_id)
    try:
        await browser.send("Runtime.enable", session=session)
        result = await browser.evaluate(
            f'chrome.runtime.sendMessage({json.dumps({"type": "classify", "url": image_url})})',
            session,
        )
        return result
    finally:
        try:
            await browser.send("Target.closeTarget", {"targetId": target_id})
        except Exception:
            pass


async def exercise_video_frame_inference(browser, ext_id, worker_session, timeout=35.0):
    """Run benign video frames and verify credential-free local media fetching."""
    fixture_html = b"""<!doctype html><meta charset='utf-8'><title>Local video-frame fixture</title>
    <body><main id='fixture'>Synthetic benign video fixture</main></body>"""
    image_fixture = make_png()
    request_log = []
    class FixtureHandler(http.server.BaseHTTPRequestHandler):
        def do_GET(self):
            path = self.path.split("?", 1)[0]
            request_log.append({
                "path": path,
                "cookie": self.headers.get("Cookie"),
                "referer": self.headers.get("Referer"),
            })
            self.send_response(200)
            self.send_header("Cache-Control", "no-store")
            if path == "/image.png":
                self.send_header("Content-Type", "image/png")
                self.end_headers()
                self.wfile.write(image_fixture)
                return
            if path == "/video-fixture":
                self.send_header("Content-Type", "text/html; charset=utf-8")
                self.send_header("Set-Cookie", "pg_network_test=present; Path=/; SameSite=Lax")
                self.end_headers()
                self.wfile.write(fixture_html)
                return
            self.send_error(404)
        def log_message(self, *_args):
            pass

    server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), FixtureHandler)
    server_thread = threading.Thread(target=server.serve_forever, daemon=True)
    server_thread.start()
    page_target = None
    try:
        page_url = f"http://127.0.0.1:{server.server_port}/video-fixture"
        created = await browser.send("Target.createTarget", {"url": page_url})
        page_target = created["targetId"]
        page_session = await browser.attach(page_target)
        await browser.send("Runtime.enable", session=page_session)
        await browser.send("Page.bringToFront", session=page_session)
        await asyncio.sleep(0.8)
        fixture = await browser.evaluate("""(async () => {
          const canvas = document.createElement("canvas");
          canvas.width = 320; canvas.height = 240;
          canvas.style.width = "320px"; canvas.style.height = "240px";
          document.body.appendChild(canvas);
          const ctx = canvas.getContext("2d");
          let frame = 0;
          const draw = () => {
            ctx.fillStyle = frame % 2 ? "#dce8f2" : "#e8eee2";
            ctx.fillRect(0, 0, canvas.width, canvas.height);
            ctx.fillStyle = "#315b78";
            ctx.beginPath();
            ctx.arc(40 + (frame * 7) % 240, 120, 24, 0, Math.PI * 2);
            ctx.fill();
            frame += 1;
          };
          draw();
          const stream = canvas.captureStream(15);
          const video = document.createElement("video");
          video.muted = true; video.autoplay = true; video.playsInline = true;
          video.style.width = "320px"; video.style.height = "240px";
          // Give the element a real src attribute as well as the live
          // MediaStream. Content scripts run in an isolated JS world, so an
          // expando src getter installed with Object.defineProperty in this
          // page world is not visible to the extension. A real blob URL is.
          const identityUrl = URL.createObjectURL(new Blob(["synthetic-video-source"]));
          video.src = identityUrl;
          video.srcObject = stream;
          document.body.appendChild(video);
          const timer = setInterval(draw, 66);
          window.__pgVideoFixture = { video, stream, timer, canvas, identityUrl };
          try { await video.play(); } catch (error) { return { ok:false, error:String(error) }; }
          await new Promise(resolve => setTimeout(resolve, 500));
          return { ok: video.readyState >= 2, readyState: video.readyState,
                   width: video.videoWidth, height: video.videoHeight,
                   srcAttribute: video.getAttribute("src"),
                   hasFrameCallback: typeof video.requestVideoFrameCallback === "function" };
        })()""", page_session, timeout=10.0)
        if (not isinstance(fixture, dict) or fixture.get("ok") is not True
                or fixture.get("width", 0) < 96 or fixture.get("height", 0) < 96):
            return {"ok": False, "reason": "synthetic video fixture did not become playable", "fixture": fixture}
        page_cookie_present = await browser.evaluate(
            "document.cookie.split(';').some(v => v.trim() === 'pg_network_test=present')",
            page_session,
        )

        # Poll from the already-attached extension service worker. Opening a
        # popup creates/activates another target and can perturb page visibility,
        # which is exactly what the production video sampler respects.
        await browser.send("Page.bringToFront", session=page_session)
        page_state = await browser.evaluate(
            "({visibility:document.visibilityState, focused:document.hasFocus(), "
            "videoPaused:window.__pgVideoFixture.video.paused, "
            "readyState:window.__pgVideoFixture.video.readyState})",
            page_session,
        )
        deadline = time.time() + timeout
        latest = None
        while time.time() < deadline:
            latest = await browser.evaluate(
                'chrome.storage.local.get("pageWorkload").then(x => x.pageWorkload || null)',
                worker_session,
                timeout=5.0,
            )
            videos = latest.get("videos", []) if isinstance(latest, dict) else []
            matching = [v for v in videos if (v.get("framesSent", 0) or 0) > 0]
            if matching and matching[-1].get("framesCompleted", 0) >= 2:
                image_url = f"http://127.0.0.1:{server.server_port}/image.png"
                fetch_result = await exercise_credential_free_media_fetch(browser, ext_id, image_url)
                media_request = next(
                    (item for item in reversed(request_log) if item.get("path") == "/image.png"),
                    None,
                )
                media_fetch_privacy = {
                    "page_cookie_present": bool(page_cookie_present),
                    "image_request_seen": media_request is not None,
                    "cookie_header_present": bool(media_request and media_request.get("cookie")),
                    "referer_header_present": bool(media_request and media_request.get("referer")),
                    "classification_succeeded": isinstance(fetch_result, dict) and not fetch_result.get("error"),
                    "classification_result": fetch_result,
                }
                return {
                    "ok": True,
                    "fixture": fixture,
                    "page_state": page_state,
                    "video_telemetry": matching[-1],
                    "workload_updated_at": latest.get("updatedAt"),
                    "media_fetch_privacy": media_fetch_privacy,
                }
            await asyncio.sleep(0.4)
        videos = latest.get("videos", []) if isinstance(latest, dict) else []
        return {
            "ok": False,
            "reason": "no two completed video-frame inferences were observed before timeout",
            "fixture": fixture,
            "page_state": page_state,
            "page_diagnostics": await browser.evaluate(
                "({visibility:document.visibilityState, focused:document.hasFocus(), "
                "videoCount:document.querySelectorAll('video').length, "
                "paused:window.__pgVideoFixture.video.paused, "
                "readyState:window.__pgVideoFixture.video.readyState, "
                "src:window.__pgVideoFixture.video.src, "
                "currentSrc:window.__pgVideoFixture.video.currentSrc})",
                page_session,
            ),
            "video_telemetry": videos[-1] if videos else None,
            "workload": latest,
        }
    finally:
        if page_target:
            try:
                page_session = await browser.attach(page_target)
                await browser.evaluate(
                    """(() => { const f=window.__pgVideoFixture; if (!f) return;
                      clearInterval(f.timer); f.stream.getTracks().forEach(t=>t.stop());
                      f.video.pause(); f.video.srcObject=null; f.video.removeAttribute("src");
                      URL.revokeObjectURL(f.identityUrl); f.canvas.remove(); })()""",
                    page_session,
                    await_promise=False,
                    timeout=3.0,
                )
            except Exception:
                pass
            try:
                await browser.send("Target.closeTarget", {"targetId": page_target})
            except Exception:
                pass
        server.shutdown()
        server.server_close()
        server_thread.join(timeout=2.0)



async def exercise_dashboard_actions(browser, ext_id):
    """Exercise dashboard refresh, diagnostics, reset, and a persisted setting in an isolated profile."""
    created = await browser.send("Target.createTarget", {"url": f"chrome-extension://{ext_id}/dashboard.html"})
    target_id = created["targetId"]
    session = await browser.attach(target_id)
    results = {
        "overview_refresh": False,
        "ai_refresh": False,
        "ai_warm_button_present": False,
        "activity_refresh": False,
        "activity_reset": False,
        "activity_reset_storage": False,
        "diagnostic_preview": False,
        "general_settings_loaded": False,
        "general_setting_saved_and_restored": False,
    }

    async def evaluate(expression):
        return await browser.evaluate(expression, session)

    async def open_section(name):
        name_json = json.dumps(name)
        return await evaluate(f"document.querySelector('nav button[data-section={name_json}]').click()")

    async def wait_value(expression, predicate, timeout=12.0):
        deadline = time.time() + timeout
        last = None
        while time.time() < deadline:
            try:
                last = await evaluate(expression)
                if predicate(last):
                    return last
            except Exception:
                pass
            await asyncio.sleep(0.2)
        return last

    try:
        await browser.send("Runtime.enable", session=session)
        dashboard_ready = await wait_value(
            """(() => document.readyState === "complete"
              && location.pathname.endsWith("/dashboard.html")
              && Boolean(document.getElementById("ovRefresh"))
              && Boolean(document.getElementById("diagnosticBuild")))()""",
            lambda value: value is True,
            timeout=20.0,
        )
        if dashboard_ready is not True:
            raise RuntimeError("Dashboard document did not finish navigating before action checks.")

        # Overview refresh.
        await evaluate('document.getElementById("ovRefresh").click()')
        overview = await wait_value(
            'document.getElementById("ovStatusText").textContent',
            lambda value: isinstance(value, str) and value.strip() not in ("", "Checking protection…", "Checking..."),
        )
        results["overview_refresh"] = bool(overview)

        # AI refresh and the actual warm-up button's availability after consent.
        await open_section("ai")
        ai_state = await wait_value(
            'document.getElementById("aiRuntimeState").textContent',
            lambda value: isinstance(value, str) and "checking" not in value.lower(),
            timeout=20.0,
        )
        await evaluate('document.getElementById("aiRefresh").click()')
        ai_refresh = await wait_value(
            'document.getElementById("aiRuntimeState").textContent',
            lambda value: isinstance(value, str) and "checking" not in value.lower(),
        )
        warm_button = await evaluate(
            '(() => { const b=document.getElementById("aiWarmUp"); return Boolean(b && !b.disabled); })()'
        )
        results["ai_refresh"] = bool(ai_state and ai_refresh)
        results["ai_warm_button_present"] = warm_button is True
        capabilities = await wait_value(
            'document.querySelectorAll("#aiCapabilities tr").length',
            lambda value: isinstance(value, int) and value >= 6,
        )
        results["ai_capabilities"] = isinstance(capabilities, int) and capabilities >= 6
        if warm_button is True:
            await evaluate('document.getElementById("aiWarmUp").click()')
            warm_message = await wait_value(
                'document.getElementById("aiStatusMsg").textContent',
                lambda value: isinstance(value, str) and "Local model ready" in value,
                timeout=30.0,
            )
            results["ai_warm_button"] = bool(warm_message)

        # Activity refresh, preview generation, and reset. This profile is disposable.
        await open_section("activity")
        await evaluate('document.getElementById("activityRefresh").click()')
        refreshed = await wait_value(
            'document.getElementById("activityStatus").textContent',
            lambda value: isinstance(value, str) and value.strip().startswith("Counters since "),
        )
        results["activity_refresh"] = bool(refreshed)

        await evaluate('document.getElementById("diagnosticBuild").click()')
        preview = await wait_value(
            'document.getElementById("diagnosticPreview").textContent',
            lambda value: isinstance(value, str) and value.strip().startswith("{"),
        )
        diagnostic_status = await evaluate('document.getElementById("diagnosticStatus").textContent')
        results["diagnostic_preview"] = bool(preview and isinstance(diagnostic_status, str) and "generated" in diagnostic_status.lower())
        await evaluate("""(() => {
          window.__pgDiagnosticCapture = {blob:null, filename:""};
          window.__pgDiagnosticCreateObjectURL = URL.createObjectURL;
          window.__pgDiagnosticAnchorClick = HTMLAnchorElement.prototype.click;
          URL.createObjectURL = (blob) => {
            window.__pgDiagnosticCapture.blob = blob;
            return window.__pgDiagnosticCreateObjectURL.call(URL, blob);
          };
          HTMLAnchorElement.prototype.click = function() {
            window.__pgDiagnosticCapture.filename = this.download;
          };
          document.getElementById("diagnosticDownload").click();
          return true;
        })()""")
        diagnostic_download = await evaluate(
            """window.__pgDiagnosticCapture.blob
              ? window.__pgDiagnosticCapture.blob.text().then(text => ({
                  filename: window.__pgDiagnosticCapture.filename,
                  validJson: (() => { try { JSON.parse(text); return true; } catch (_) { return false; } })()
                }))
              : null"""
        )
        await evaluate("""(() => {
          URL.createObjectURL = window.__pgDiagnosticCreateObjectURL;
          HTMLAnchorElement.prototype.click = window.__pgDiagnosticAnchorClick;
          return true;
        })()""")
        results["diagnostic_download"] = (
            isinstance(diagnostic_download, dict)
            and diagnostic_download.get("filename") == "pornguard-diagnostic.json"
            and diagnostic_download.get("validJson") is True
        )

        await evaluate('document.getElementById("activityReset").click()')
        reset_status = await wait_value(
            'document.getElementById("activityStatus").textContent',
            lambda value: isinstance(value, str) and "Activity was reset" in value,
        )
        reset_storage = await wait_value(
            """chrome.storage.local.get("activity").then(({activity}) => ({
              imagesScanned: Number(activity && activity.imagesScanned || 0),
              imagesFlagged: Number(activity && activity.imagesFlagged || 0),
              videoFramesScanned: Number(activity && activity.videoFramesScanned || 0),
              failedInference: Number(activity && activity.failedInference || 0),
              notScanned: Number(activity && activity.notScanned || 0)
            }))""",
            lambda value: isinstance(value, dict) and all(v == 0 for v in value.values()),
            timeout=10.0,
        )
        results["activity_reset"] = bool(reset_status)
        results["activity_reset_storage"] = isinstance(reset_storage, dict) and all(v == 0 for v in reset_storage.values())

        # Save and restore one existing general setting in this disposable browser profile.
        await open_section("settings")
        settings_notice = await wait_value(
            'document.getElementById("settingsNotice").textContent',
            lambda value: isinstance(value, str) and value.strip() != "",
        )
        settings_state = await evaluate(
            """chrome.storage.local.get("settings").then(({settings}) => ({
              safeSearch: settings && settings.safeSearch !== false,
              longSentence: settings && settings.longSentence === true,
              lockUntil: Number(settings && settings.lockUntil || 0)
            }))"""
        )
        results["general_settings_loaded"] = bool(settings_notice and isinstance(settings_state, dict))
        if (isinstance(settings_state, dict) and not settings_state.get("longSentence")
                and settings_state.get("lockUntil", 0) <= int(time.time() * 1000)):
            original = bool(settings_state.get("safeSearch"))
            await evaluate(
                'document.getElementById("setSafeSearch").click()'
            )
            changed = await wait_value(
                'chrome.storage.local.get("settings").then(({settings}) => settings && settings.safeSearch)',
                lambda value: value is (not original),
            )
            # Restore the original user setting in the isolated test profile.
            await evaluate('document.getElementById("setSafeSearch").click()')
            restored = await wait_value(
                'chrome.storage.local.get("settings").then(({settings}) => settings && settings.safeSearch)',
                lambda value: value is original,
            )
            results["general_setting_saved_and_restored"] = (changed is (not original)) and (restored is original)
    finally:
        try:
            await browser.send("Target.closeTarget", {"targetId": target_id})
        except Exception:
            pass

    return results



async def exercise_dashboard_feature_controls(browser, ext_id):
    """Exercise real website, keyword and Shorts controls in the disposable packaged-extension profile."""
    created = await browser.send("Target.createTarget", {"url": f"chrome-extension://{ext_id}/dashboard.html"})
    target_id = created["targetId"]
    session = await browser.attach(target_id)
    results = {
        "website_add": False, "website_edit": False, "website_toggle": False,
        "website_scope": False, "website_filter": False, "website_delete": False,
        "bulk_preview_apply": False, "file_import": False, "export": False,
        "trusted_add": False, "trusted_edit": False, "trusted_toggle": False,
        "trusted_scope": False, "trusted_delete": False,
        "keyword_add_scopes": False, "keyword_edit": False,
        "keyword_toggle": False, "keyword_delete": False,
        "shorts_master_toggle": False, "shorts_platform_toggle": False,
    }

    async def evaluate(expression):
        return await browser.evaluate(expression, session)

    async def wait_value(expression, predicate, timeout=12.0):
        deadline = time.time() + timeout
        last = None
        while time.time() < deadline:
            try:
                last = await evaluate(expression)
                if predicate(last):
                    return last
            except Exception:
                pass
            await asyncio.sleep(0.2)
        return last

    async def wait_settings(predicate, timeout=12.0):
        return await wait_value(
            'chrome.storage.local.get("settings").then(({settings}) => settings || ({}))',
            predicate,
            timeout=timeout,
        )

    async def click_table_button(table_id, first_cell, button_index):
        host_json = json.dumps(first_cell)
        expression = f"""(() => {{
          const row = Array.from(document.querySelectorAll("#{table_id} tr"))
            .find((tr) => tr.cells[0] && tr.cells[0].textContent.trim() === {host_json});
          if (!row) return false;
          const buttons = Array.from(row.querySelectorAll("button"));
          if (!buttons[{button_index}]) return false;
          buttons[{button_index}].click();
          return true;
        }})()"""
        return await wait_value(expression, lambda value: value is True, timeout=12.0)

    try:
        await browser.send("Runtime.enable", session=session)
        ready = await wait_value(
            """(() => document.readyState === "complete"
              && location.pathname.endsWith("/dashboard.html")
              && Boolean(document.getElementById("wbAdd"))
              && Boolean(document.getElementById("kwAdd"))
              && Boolean(document.getElementById("shortsMaster")))()""",
            lambda value: value is True,
            timeout=20.0,
        )
        if ready is not True:
            raise RuntimeError("Dashboard did not finish loading for feature-control tests.")

        # Native prompt/confirm controls are replaced only inside this disposable test tab.
        await evaluate("""(() => {
          window.confirm = () => true;
          window.prompt = (message, current) => {
            if (message === "Edit keyword") return "ui-edited browser phrase";
            if (message === "Edit hostname" && current === "ui-block.test") return "ui-block-edited.test";
            if (message === "Edit hostname" && current === "ui-trusted.test") return "ui-trusted-edited.test";
            return current || "";
          };
          return true;
        })()""")

        async def open_section(name):
            name_json = json.dumps(name)
            return await evaluate(
                f"document.querySelector('nav button[data-section={name_json}]').click()"
            )

        # Website block list: add, filter, edit, enable toggle, scope toggle, delete.
        await open_section("websites")
        await wait_value(
            'document.getElementById("wbTable").innerHTML',
            lambda value: isinstance(value, str) and value != "",
        )
        await evaluate("""(() => {
          document.getElementById("wbHost").value = "ui-block.test";
          document.getElementById("wbSub").checked = true;
          document.getElementById("wbAdd").click();
          return true;
        })()""")
        saved = await wait_settings(lambda s: any(
            isinstance(e, dict) and e.get("hostname") == "ui-block.test" and e.get("enabled") is True
            for e in (s.get("customBlock") or [])
        ))
        results["website_add"] = bool(saved)

        await evaluate("""(() => {
          const search = document.getElementById("wbSearch");
          search.value = "ui-block";
          search.dispatchEvent(new Event("input", {bubbles:true}));
          document.getElementById("wbFilter").value = "enabled";
          document.getElementById("wbFilter").dispatchEvent(new Event("change", {bubbles:true}));
          document.getElementById("wbScopeFilter").value = "sub";
          document.getElementById("wbScopeFilter").dispatchEvent(new Event("change", {bubbles:true}));
          return true;
        })()""")
        filtered = await wait_value(
            'Array.from(document.querySelectorAll("#wbTable tr")).map(tr => tr.cells[0]?.textContent.trim()).filter(Boolean)',
            lambda value: isinstance(value, list) and "ui-block.test" in value,
        )
        results["website_filter"] = isinstance(filtered, list) and filtered == ["ui-block.test"]

        await evaluate("""(() => {
          const search = document.getElementById("wbSearch");
          search.value = "";
          search.dispatchEvent(new Event("input", {bubbles:true}));
          document.getElementById("wbFilter").value = "all";
          document.getElementById("wbFilter").dispatchEvent(new Event("change", {bubbles:true}));
          document.getElementById("wbScopeFilter").value = "all";
          document.getElementById("wbScopeFilter").dispatchEvent(new Event("change", {bubbles:true}));
          return true;
        })()""")
        clicked = await click_table_button("wbTable", "ui-block.test", 0)
        edited = await wait_settings(lambda s: any(
            isinstance(e, dict) and e.get("hostname") == "ui-block-edited.test"
            for e in (s.get("customBlock") or [])
        ))
        results["website_edit"] = bool(clicked and edited)

        # Disable and re-enable the edited entry.
        await evaluate("""(() => {
          const row = Array.from(document.querySelectorAll("#wbTable tr"))
            .find(tr => tr.cells[0]?.textContent.trim() === "ui-block-edited.test");
          if (!row) return false;
          row.querySelector('input[type="checkbox"]').click();
          return true;
        })()""")
        off = await wait_settings(lambda s: any(
            isinstance(e, dict) and e.get("hostname") == "ui-block-edited.test" and e.get("enabled") is False
            for e in (s.get("customBlock") or [])
        ))
        await evaluate("""(() => {
          const row = Array.from(document.querySelectorAll("#wbTable tr"))
            .find(tr => tr.cells[0]?.textContent.trim() === "ui-block-edited.test");
          if (!row) return false;
          row.querySelector('input[type="checkbox"]').click();
          return true;
        })()""")
        on = await wait_settings(lambda s: any(
            isinstance(e, dict) and e.get("hostname") == "ui-block-edited.test" and e.get("enabled") is True
            for e in (s.get("customBlock") or [])
        ))
        results["website_toggle"] = bool(off and on)

        # Switch exact-host / subdomain scope and restore the original scope.
        await click_table_button("wbTable", "ui-block-edited.test", 1)
        exact = await wait_settings(lambda s: any(
            isinstance(e, dict) and e.get("hostname") == "ui-block-edited.test" and e.get("includeSubdomains") is False
            for e in (s.get("customBlock") or [])
        ))
        await click_table_button("wbTable", "ui-block-edited.test", 1)
        subdomains = await wait_settings(lambda s: any(
            isinstance(e, dict) and e.get("hostname") == "ui-block-edited.test" and e.get("includeSubdomains") is True
            for e in (s.get("customBlock") or [])
        ))
        results["website_scope"] = bool(exact and subdomains)

        # Bulk paste: one-domain-per-line preview must precede Apply.
        await evaluate("""(() => {
          document.getElementById("wbBulk").value = "ui-bulk-a.test\\nui-bulk-b.test";
          document.getElementById("wbBulkPreview").click();
          return {
            preview: document.getElementById("wbBulkOut").textContent,
            applyEnabled: !document.getElementById("wbBulkApply").disabled
          };
        })()""")
        preview = await evaluate('document.getElementById("wbBulkOut").textContent')
        apply_enabled = await evaluate('!document.getElementById("wbBulkApply").disabled')
        await evaluate('document.getElementById("wbBulkApply").click()')
        bulk_saved = await wait_settings(lambda s: all(
            any(isinstance(e, dict) and e.get("hostname") == host for e in (s.get("customBlock") or []))
            for host in ("ui-bulk-a.test", "ui-bulk-b.test")
        ))
        results["bulk_preview_apply"] = bool(
            isinstance(preview, str) and "Valid new: 2" in preview and apply_enabled is True and bulk_saved
        )

        # File selection populates the preview field; no real file-picker UI is needed.
        file_loaded = await evaluate("""(() => {
          const input = document.getElementById("wbImportFile");
          const transfer = new DataTransfer();
          transfer.items.add(new File(["ui-file-import.test\\n"], "ui-sites.txt", {type:"text/plain"}));
          input.files = transfer.files;
          input.dispatchEvent(new Event("change", {bubbles:true}));
          return true;
        })()""")
        file_text = await wait_value(
            'document.getElementById("wbBulk").value',
            lambda value: isinstance(value, str) and "ui-file-import.test" in value,
        )
        await evaluate('document.getElementById("wbBulkPreview").click()')
        file_preview = await evaluate('document.getElementById("wbBulkOut").textContent')
        file_apply_enabled = await evaluate('!document.getElementById("wbBulkApply").disabled')
        await evaluate('document.getElementById("wbBulkApply").click()')
        file_saved = await wait_settings(lambda s: any(
            isinstance(e, dict) and e.get("hostname") == "ui-file-import.test"
            for e in (s.get("customBlock") or [])
        ))
        results["file_import"] = bool(
            file_loaded and isinstance(file_text, str) and "ui-file-import.test" in file_text
            and isinstance(file_preview, str) and "Valid new: 1" in file_preview
            and file_apply_enabled is True and file_saved
        )

        # Export serialization and filename are checked without writing outside this test tab.
        export_capture = await evaluate("""(() => {
          window.__pgExport = {blob:null, filename:""};
          window.__pgOriginalCreateObjectURL = URL.createObjectURL;
          window.__pgOriginalAnchorClick = HTMLAnchorElement.prototype.click;
          URL.createObjectURL = (blob) => {
            window.__pgExport.blob = blob;
            return window.__pgOriginalCreateObjectURL.call(URL, blob);
          };
          HTMLAnchorElement.prototype.click = function() { window.__pgExport.filename = this.download; };
          document.getElementById("wbExportBtn").click();
          return {filename:window.__pgExport.filename, blobPresent:Boolean(window.__pgExport.blob)};
        })()""")
        export_text = await evaluate(
            'window.__pgExport.blob ? window.__pgExport.blob.text() : ""'
        )
        results["export"] = (
            isinstance(export_capture, dict)
            and export_capture.get("filename") == "blocked-websites.txt"
            and export_capture.get("blobPresent") is True
            and isinstance(export_text, str)
            and "ui-bulk-a.test" in export_text
        )

        # Remove the edited blocked site; bulk/file imports remain only in disposable storage.
        await click_table_button("wbTable", "ui-block-edited.test", 2)
        removed = await wait_settings(lambda s: not any(
            isinstance(e, dict) and e.get("hostname") == "ui-block-edited.test"
            for e in (s.get("customBlock") or [])
        ))
        results["website_delete"] = bool(removed)

        # Trusted exceptions: add, edit, toggle, scope and remove.
        await evaluate("""(() => {
          document.getElementById("weHost").value = "ui-trusted.test";
          document.getElementById("weSub").checked = true;
          document.getElementById("weAdd").click();
          return true;
        })()""")
        trusted_add = await wait_settings(lambda s: any(
            isinstance(e, dict) and e.get("hostname") == "ui-trusted.test" and e.get("enabled") is True
            for e in (s.get("allowList") or [])
        ))
        results["trusted_add"] = bool(trusted_add)

        await click_table_button("weTable", "ui-trusted.test", 0)
        trusted_edit = await wait_settings(lambda s: any(
            isinstance(e, dict) and e.get("hostname") == "ui-trusted-edited.test"
            for e in (s.get("allowList") or [])
        ))
        results["trusted_edit"] = bool(trusted_edit)

        await evaluate("""(() => {
          const row = Array.from(document.querySelectorAll("#weTable tr"))
            .find(tr => tr.cells[0]?.textContent.trim() === "ui-trusted-edited.test");
          if (!row) return false;
          row.querySelector('input[type="checkbox"]').click();
          return true;
        })()""")
        trusted_off = await wait_settings(lambda s: any(
            isinstance(e, dict) and e.get("hostname") == "ui-trusted-edited.test" and e.get("enabled") is False
            for e in (s.get("allowList") or [])
        ))
        await evaluate("""(() => {
          const row = Array.from(document.querySelectorAll("#weTable tr"))
            .find(tr => tr.cells[0]?.textContent.trim() === "ui-trusted-edited.test");
          if (!row) return false;
          row.querySelector('input[type="checkbox"]').click();
          return true;
        })()""")
        trusted_on = await wait_settings(lambda s: any(
            isinstance(e, dict) and e.get("hostname") == "ui-trusted-edited.test" and e.get("enabled") is True
            for e in (s.get("allowList") or [])
        ))
        results["trusted_toggle"] = bool(trusted_off and trusted_on)

        await click_table_button("weTable", "ui-trusted-edited.test", 1)
        trusted_exact = await wait_settings(lambda s: any(
            isinstance(e, dict) and e.get("hostname") == "ui-trusted-edited.test" and e.get("includeSubdomains") is False
            for e in (s.get("allowList") or [])
        ))
        await click_table_button("weTable", "ui-trusted-edited.test", 1)
        trusted_subs = await wait_settings(lambda s: any(
            isinstance(e, dict) and e.get("hostname") == "ui-trusted-edited.test" and e.get("includeSubdomains") is True
            for e in (s.get("allowList") or [])
        ))
        results["trusted_scope"] = bool(trusted_exact and trusted_subs)

        await click_table_button("weTable", "ui-trusted-edited.test", 2)
        trusted_removed = await wait_settings(lambda s: not any(
            isinstance(e, dict) and e.get("hostname") == "ui-trusted-edited.test"
            for e in (s.get("allowList") or [])
        ))
        results["trusted_delete"] = bool(trusted_removed)

        # Keywords: exact phrase, selected scopes, edit, enable and delete.
        await open_section("keywords")
        await wait_value(
            'document.querySelectorAll("#kwTable tr").length',
            lambda value: isinstance(value, int) and value > 0,
        )
        await evaluate("""(() => {
          document.getElementById("kwText").value = "ui browser fixture phrase";
          document.getElementById("kwMode").value = "exact_phrase";
          document.querySelectorAll(".kwScope").forEach(cb => { cb.checked = cb.value !== "visible_text"; });
          document.getElementById("kwAdd").click();
          return true;
        })()""")
        keyword_added = await wait_settings(lambda s: any(
            isinstance(k, dict) and k.get("text") == "ui browser fixture phrase"
            and k.get("matchMode") == "exact_phrase"
            and sorted(k.get("scopes") or []) == ["title", "url"]
            for k in (s.get("customKeywords") or [])
        ))
        results["keyword_add_scopes"] = bool(keyword_added)

        await click_table_button("kwTable", "ui browser fixture phrase", 0)
        keyword_edited = await wait_settings(lambda s: any(
            isinstance(k, dict) and k.get("text") == "ui-edited browser phrase"
            for k in (s.get("customKeywords") or [])
        ))
        results["keyword_edit"] = bool(keyword_edited)

        await evaluate("""(() => {
          const row = Array.from(document.querySelectorAll("#kwTable tr"))
            .find(tr => tr.cells[0]?.textContent.trim() === "ui-edited browser phrase");
          if (!row) return false;
          row.querySelector('input[type="checkbox"]').click();
          return true;
        })()""")
        keyword_off = await wait_settings(lambda s: any(
            isinstance(k, dict) and k.get("text") == "ui-edited browser phrase" and k.get("enabled") is False
            for k in (s.get("customKeywords") or [])
        ))
        await evaluate("""(() => {
          const row = Array.from(document.querySelectorAll("#kwTable tr"))
            .find(tr => tr.cells[0]?.textContent.trim() === "ui-edited browser phrase");
          if (!row) return false;
          row.querySelector('input[type="checkbox"]').click();
          return true;
        })()""")
        keyword_on = await wait_settings(lambda s: any(
            isinstance(k, dict) and k.get("text") == "ui-edited browser phrase" and k.get("enabled") is True
            for k in (s.get("customKeywords") or [])
        ))
        results["keyword_toggle"] = bool(keyword_off and keyword_on)

        await click_table_button("kwTable", "ui-edited browser phrase", 1)
        keyword_removed = await wait_settings(lambda s: not any(
            isinstance(k, dict) and k.get("text") == "ui-edited browser phrase"
            for k in (s.get("customKeywords") or [])
        ))
        results["keyword_delete"] = bool(keyword_removed)

        # Shorts/Reels master and platform preference switches save and restore.
        await open_section("shorts")
        rows = await wait_value(
            'document.querySelectorAll("#shortsTable tr").length',
            lambda value: value == 3,
        )
        before = await evaluate(
            """chrome.storage.local.get("settings").then(({settings}) => ({
              shorts: settings && settings.shorts !== false,
              shortsPlatforms: {...(settings && settings.shortsPlatforms || {})}
            }))"""
        )
        if isinstance(rows, int) and rows == 3 and isinstance(before, dict):
            original_master = bool(before.get("shorts"))
            await evaluate('document.getElementById("shortsMaster").click()')
            off_master = await wait_settings(lambda s: (s.get("shorts") is (not original_master)))
            await evaluate('document.getElementById("shortsMaster").click()')
            on_master = await wait_settings(lambda s: (s.get("shorts") is original_master))
            results["shorts_master_toggle"] = bool(off_master and on_master)

            platform_results = {}
            for platform_id in ("youtube", "instagram", "facebook"):
                platform = await evaluate(
                    """(() => {
                      const cb = document.querySelector(".shortsPlatform[data-platform='PLATFORM_ID']");
                      return cb ? {id:cb.dataset.platform, checked:cb.checked} : null;
                    })()""".replace("PLATFORM_ID", platform_id)
                )
                if not isinstance(platform, dict) or platform.get("id") != platform_id:
                    platform_results[platform_id] = False
                    continue
                original_platform = bool(platform.get("checked"))
                await evaluate(
                    """document.querySelector(".shortsPlatform[data-platform='PLATFORM_ID']").click()"""
                    .replace("PLATFORM_ID", platform_id)
                )
                platform_off = await wait_settings(lambda s:
                    bool((s.get("shortsPlatforms") or {}).get(platform_id)) is (not original_platform)
                )
                await evaluate(
                    """document.querySelector(".shortsPlatform[data-platform='PLATFORM_ID']").click()"""
                    .replace("PLATFORM_ID", platform_id)
                )
                platform_on = await wait_settings(lambda s:
                    bool((s.get("shortsPlatforms") or {}).get(platform_id)) is original_platform
                )
                platform_results[platform_id] = bool(platform_off and platform_on)
            results["shorts_platform_toggle"] = all(platform_results.values())
            results["shorts_platforms_individual"] = all(platform_results.values())
            results["shorts_platform_results"] = platform_results
    finally:
        try:
            await browser.send("Target.closeTarget", {"targetId": target_id})
        except Exception:
            pass

    return results


async def seed_expired_media_memory(browser, worker_session):
    """Seed one stale cache record before consent, then verify first-load cleanup."""
    script = """(async () => {
      const key = "https://expiry-fixture.invalid/expired-image.png";
      const now = Date.now();
      const entry = {
        schemaVersion: 1,
        provider: "notsosafety-nano-experimental",
        model: "notsosafety-nano",
        modelVersion: "v0.10-preview",
        explicit_score: 0.99,
        suggestive_score: 0,
        photo_score: 0.9,
        verdict: "explicit",
        moderationProfile: "balanced",
        ts: now - (31 * 24 * 60 * 60 * 1000)
      };
      await chrome.storage.local.set({mediaMemory: {[key]: entry}});
      const stored = await chrome.storage.local.get("mediaMemory");
      const saved = stored.mediaMemory && stored.mediaMemory[key];
      return {
        key,
        seeded: !!saved && saved.ts === entry.ts,
        ageMs: saved ? now - saved.ts : null
      };
    })()"""
    return await browser.evaluate(script, worker_session)


async def inspect_expired_media_memory(browser, popup_url, key):
    """Read persisted media-memory state after the consented cache load."""
    script = """chrome.storage.local.get("mediaMemory").then(({mediaMemory}) => ({
      hasExpiredEntry: Object.prototype.hasOwnProperty.call(mediaMemory || {}, "__KEY__"),
      entryCount: Object.keys(mediaMemory || {}).length
    }))""".replace("__KEY__", key)
    return await read_text_page(browser, popup_url, script)


def inspect_brand_assets(extension_dir):
    """Verify the packaged cat-mark family and its placement on branded pages."""
    import struct

    expected_sizes = {"icon16.png": 16, "icon32.png": 32, "icon48.png": 48, "icon128.png": 128}
    icons = {}
    for filename, expected in expected_sizes.items():
        path = os.path.join(extension_dir, "icons", filename)
        if not os.path.isfile(path):
            icons[filename] = {"ok": False, "reason": "missing"}
            continue
        with open(path, "rb") as fh:
            header = fh.read(24)
        valid_png = len(header) == 24 and header[:8] == b"\x89PNG\r\n\x1a\n" and header[12:16] == b"IHDR"
        dimensions = struct.unpack(">II", header[16:24]) if valid_png else (0, 0)
        icons[filename] = {
            "ok": bool(valid_png and dimensions == (expected, expected)),
            "width": dimensions[0],
            "height": dimensions[1],
        }

    surfaces = {
        "options.html": "icons/icon128.png",
        "popup.html": "icons/icon48.png",
        "blocked.html": "icons/icon128.png",
        "onboarding.html": "icons/icon128.png",
    }
    surface_results = {}
    for filename, expected_ref in surfaces.items():
        path = os.path.join(extension_dir, filename)
        content = ""
        if os.path.isfile(path):
            with open(path, encoding="utf-8") as fh:
                content = fh.read()
        surface_results[filename] = bool(expected_ref in content)

    dashboard_path = os.path.join(extension_dir, "dashboard.html")
    dashboard = ""
    if os.path.isfile(dashboard_path):
        with open(dashboard_path, encoding="utf-8") as fh:
            dashboard = fh.read()
    surface_results["dashboard.html"] = (
        'src="icons/icon128.png"' in dashboard
        and 'src="icons/icon48.png"' in dashboard
    )

    with open(os.path.join(extension_dir, "manifest.json"), encoding="utf-8") as fh:
        manifest = json.load(fh)
    manifest_icons = manifest.get("icons") or {}
    manifest_action_icons = ((manifest.get("action") or {}).get("default_icon") or {})
    manifest_results = {
        str(size): manifest_icons.get(str(size)) == f"icons/icon{size}.png"
        and manifest_action_icons.get(str(size)) == f"icons/icon{size}.png"
        for size in (16, 32, 48, 128)
    }

    design_path = os.path.join(extension_dir, "design_system.css")
    design = ""
    if os.path.isfile(design_path):
        with open(design_path, encoding="utf-8") as fh:
            design = fh.read()
    return {
        "icons": icons,
        "surfaces": surface_results,
        "manifest": manifest_results,
        "shared_navy_blue_tokens": (
            "--pg-color-bg: #080f1b" in design
            and "--pg-color-brand: #397cf6" in design
        ),
    }


async def capture_ui_screenshots(browser, dashboard_url, options_url, screenshot_dir, browser_name):
    """Capture actual extension screens at desktop and phone sizes."""
    if not screenshot_dir:
        return []
    os.makedirs(screenshot_dir, exist_ok=True)
    cases = [
        ("overview-desktop", dashboard_url, 1440, 1000, False, None),
        ("overview-mobile", dashboard_url, 390, 844, True, None),
        ("settings-desktop", options_url, 1440, 1000, False, None),
        ("settings-mobile", options_url, 390, 844, True, None),
        ("website-blocking-desktop", dashboard_url, 1440, 1000, False, "websites"),
        ("website-blocking-mobile", dashboard_url, 390, 844, True, "websites"),
    ]
    captured = []
    for name, url, width, height, mobile, section in cases:
        target_id = None
        try:
            created = await browser.send("Target.createTarget", {"url": url})
            target_id = created["targetId"]
            session = await browser.attach(target_id)
            await browser.send("Runtime.enable", session=session)
            await browser.send("Page.enable", session=session)
            await browser.send(
                "Emulation.setDeviceMetricsOverride",
                {"width": width, "height": height, "deviceScaleFactor": 1, "mobile": mobile},
                session=session,
            )
            deadline = time.time() + 20.0
            ready = False
            while time.time() < deadline:
                ready = await browser.evaluate(
                    'document.readyState === "complete" && Boolean(document.querySelector("main"))',
                    session,
                )
                if ready:
                    break
                await asyncio.sleep(0.2)
            if not ready:
                raise RuntimeError("page did not become ready")
            if url == options_url:
                status_deadline = time.time() + 6.0
                while time.time() < status_deadline:
                    status_text = await browser.evaluate(
                        'document.getElementById("stateText")?.textContent?.trim() || ""',
                        session,
                    )
                    if status_text and not status_text.lower().startswith("checking"):
                        break
                    await asyncio.sleep(0.15)
            await browser.evaluate("document.fonts && document.fonts.ready ? document.fonts.ready.then(() => true) : true", session)
            if section:
                script = (
                    "Array.from(document.querySelectorAll('nav button[data-section]'))"
                    ".find(button => button.dataset.section === '" + section + "')?.click();"
                    "window.scrollTo(0,0);"
                )
                await browser.evaluate(script, session)
                await asyncio.sleep(0.45)
            else:
                await browser.evaluate("window.scrollTo(0,0)", session)
                await asyncio.sleep(0.25)
            shot = await browser.send(
                "Page.captureScreenshot",
                {"format": "png", "fromSurface": True, "captureBeyondViewport": False},
                session=session,
            )
            data = base64.b64decode(shot.get("data", ""))
            if not data:
                raise RuntimeError("screenshot data was empty")
            filename = f"{browser_name}-{name}.png"
            path = os.path.join(screenshot_dir, filename)
            with open(path, "wb") as fh:
                fh.write(data)
            captured.append({"name": name, "path": path, "width": width, "height": height, "ok": True})
        except Exception as exc:
            captured.append({
                "name": name, "width": width, "height": height,
                "ok": False, "error": f"{type(exc).__name__}: {str(exc)[:240]}",
            })
        finally:
            if target_id:
                try:
                    await browser.send("Target.closeTarget", {"targetId": target_id})
                except Exception:
                    pass
    return captured


async def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--zip", required=True)
    parser.add_argument("--browser", choices=sorted(bs.BROWSER_PATHS), default="edge")
    parser.add_argument("--out", required=True)
    parser.add_argument("--expected-sha256", default="", help="Expected SHA-256 for this exact package ZIP.")
    parser.add_argument("--screenshots-dir", default="", help="Optional directory for desktop/mobile UI screenshots.")
    args = parser.parse_args()

    bs.set_browser(args.browser)
    zip_path = os.path.abspath(args.zip)
    zip_sha = sha256_file(zip_path)

    extract_root = tempfile.mkdtemp(prefix="pornguard-zip-test-")
    ext_dir = os.path.join(extract_root, "extension")
    os.makedirs(ext_dir, exist_ok=True)
    # ZIPs store files at root, not under extension/.
    extract_zip(zip_path, ext_dir)

    report = {
        "date": time.strftime("%Y-%m-%d %H:%M:%S"),
        "browser": "",
        "zip": os.path.basename(zip_path),
        "zip_sha256": zip_sha,
        "manifest_at_root": os.path.isfile(os.path.join(ext_dir, "manifest.json")),
        "distribution_status": None,
        "model_sha256": None,
        "model_size": None,
        "checks": [],
        "console_errors": [],
        "results": {},
    }

    # distribution status
    status_path = os.path.join(ext_dir, "DISTRIBUTION_STATUS.json")
    if os.path.isfile(status_path):
        with open(status_path, encoding="utf-8") as fh:
            report["distribution_status"] = json.load(fh)

    manifest_path = os.path.join(ext_dir, "manifest.json")
    with open(manifest_path, encoding="utf-8") as fh:
        manifest = json.load(fh)
    report["extension_name"] = manifest.get("name")
    report["extension_version"] = manifest.get("version")
    report["results"]["brand_assets"] = inspect_brand_assets(ext_dir)

    model_path = os.path.join(ext_dir, "models", "notsosafety-nano.onnx")
    if os.path.isfile(model_path):
        report["model_sha256"] = sha256_file(model_path)
        report["model_size"] = os.path.getsize(model_path)

    version = bs.subprocess.run([bs.browser_path(), "--version"], capture_output=True, text=True, check=False)
    report["browser"] = (version.stdout or "").strip()
    report["os"] = f"{sys.platform} {os.environ.get('PROCESSOR_IDENTIFIER', '')}".strip()

    profile_root = os.path.join(extract_root, "profile")
    os.makedirs(profile_root, exist_ok=True)
    browser = bs.new_browser(profile_root, ext_dir, False, True)
    try:
        await browser.connect()
        ext_id, worker, session = await browser.find_extension(report["extension_name"])
        report["extension_id"] = ext_id

        # UI surfaces
        popup_url = f"chrome-extension://{ext_id}/popup.html"
        options_url = f"chrome-extension://{ext_id}/options.html"
        onboarding_url = f"chrome-extension://{ext_id}/onboarding.html"
        dashboard_url = f"chrome-extension://{ext_id}/dashboard.html"
        report["results"]["popup"] = await read_text_page(browser, popup_url, POPUP_SCRIPT)
        report["results"]["options"] = await read_text_page(browser, options_url, OPTIONS_SCRIPT)
        report["results"]["options_responsive"] = await inspect_responsive_settings(browser, options_url)
        report["results"]["onboarding"] = await read_text_page(browser, onboarding_url, ONBOARDING_SCRIPT)
        report["results"]["dashboard"] = await read_text_page(browser, dashboard_url, DASHBOARD_SCRIPT)
        report["results"]["dashboard_responsive"] = await inspect_responsive_dashboard(browser, dashboard_url)
        report["results"]["ui_screenshots"] = await capture_ui_screenshots(
            browser, dashboard_url, options_url, args.screenshots_dir, args.browser
        )
        report["results"]["dashboard_confirmation_ui"] = await read_text_page(
            browser,
            dashboard_url,
            """(() => {
              if (document.readyState !== "complete") return null;
              const inline = document.getElementById("sentenceConfirm");
              if (!inline) return null;
              return {
                inlinePanelPresent: true,
                inlinePanelInitiallyHidden: inline.classList.contains("hidden"),
                inlinePanelPosition: getComputedStyle(inline).position,
                legacyModalAbsent: !document.getElementById("sentenceModal"),
                fixedModalCount: Array.from(document.querySelectorAll(".modal"))
                  .filter((el) => getComputedStyle(el).position === "fixed").length
              };
            })()""",
        )
        blocked_url = f"chrome-extension://{ext_id}/blocked.html?host=fixture.invalid"
        report["results"]["blocked_page_promotional_strip"] = await read_text_page(
            browser,
            blocked_url,
            """(() => {
              if (document.readyState !== "complete") return null;
              if (!document.getElementById("blockTitle")) return null;
              return {
                featureStripAbsent: !document.querySelector(".features"),
                promotionalClaimsAbsent: !/AI-Powered Protection|Privacy First|Smart Content Detection|Stay Focused|Browse Safe/.test(document.body.innerText)
              };
            })()""",
        )
        for page_name, page_url in (("popup", popup_url), ("options", options_url), ("onboarding", onboarding_url), ("dashboard", dashboard_url)):
            try:
                created = await browser.send("Target.createTarget", {"url": page_url})
                tid = created["targetId"]
                psession = await browser.attach(tid)
                await browser.send("Runtime.enable", session=psession)
                await asyncio.sleep(0.5)
                count = await browser.evaluate("document.querySelectorAll('button, input, select, textarea').length", psession)
                report["results"][f"{page_name}_controls"] = count
                await browser.send("Target.closeTarget", {"targetId": tid})
            except Exception as exc:
                report["results"][f"{page_name}_controls"] = {"error": str(exc)}

        # Seed a stale record in the isolated test profile before consent.
        # The extension must not load or persist media memory before disclosure
        # acceptance. The first consented engine-status request loads the cache,
        # rejects the 31-day-old verdict, and schedules a storage save.
        expiry_seed = await seed_expired_media_memory(browser, session)
        report["results"]["media_memory_expiry_seed"] = expiry_seed

        # Exercise the explicit privacy-disclosure flow before invoking AI.
        report["results"]["privacy_consent"] = await accept_privacy_through_onboarding(
            browser, onboarding_url, popup_url
        )
        await asyncio.sleep(2.0)  # cache cleanup is debounced by MEMORY_SAVE_MS
        expiry_state = await inspect_expired_media_memory(
            browser, popup_url, (expiry_seed or {}).get("key", "https://expiry-fixture.invalid/expired-image.png")
        )
        report["results"]["media_memory_expiry"] = {
            "seed": expiry_seed,
            "persisted_after_first_consent_load": expiry_state,
        }

        # Verify that accepting consent actually installs network rules. The
        # initial UI snapshots above are intentionally pre-consent and cannot
        # prove that protection became active.
        protection_runtime = None
        protection_deadline = time.time() + 45.0
        while time.time() < protection_deadline:
            try:
                protection_runtime = await browser.evaluate(
                    """Promise.all([
                      chrome.storage.local.get(["ruleMode","ruleError","ruleCount","blocklistSize","adultRulesetStatus"]),
                      chrome.declarativeNetRequest.getDynamicRules(),
                      chrome.declarativeNetRequest.getEnabledRulesets()
                    ]).then(([state, dynamicRules, enabledRulesets]) => ({
                      ...state,
                      actualDynamicRuleCount: Array.isArray(dynamicRules) ? dynamicRules.length : null,
                      enabledStaticRulesets: Array.isArray(enabledRulesets) ? enabledRulesets : []
                    }))""",
                    session,
                )
            except Exception:
                protection_runtime = None
            if (isinstance(protection_runtime, dict)
                    and protection_runtime.get("ruleMode") in ("redirect", "block")
                    and isinstance(protection_runtime.get("ruleCount"), int)
                    and protection_runtime.get("ruleCount", 0) > 0
                    and protection_runtime.get("actualDynamicRuleCount") == protection_runtime.get("ruleCount")):
                break
            await asyncio.sleep(0.5)
        report["results"]["protection_runtime"] = protection_runtime

        # Warm up and classify a harmless synthetic image.
        png = make_png()
        data_url = "data:image/png;base64," + base64.b64encode(png).decode("ascii")
        classify_result = None
        try:
            classify_result = await browser.evaluate(
                f'chrome.runtime.sendMessage({json.dumps({"type":"classifyData","dataUrl":data_url})})',
                (await browser.attach((await browser.send("Target.createTarget", {"url": popup_url}))["targetId"])) if False else session,
            )
        except Exception as exc:
            classify_result = {"error": str(exc)}
        # The above evaluate target may be wrong; retry via popup page message.
        try:
            created = await browser.send("Target.createTarget", {"url": popup_url})
            tid = created["targetId"]
            psession = await browser.attach(tid)
            await browser.send("Runtime.enable", session=psession)
            await asyncio.sleep(1)
            classify_result = await browser.evaluate(
                f'chrome.runtime.sendMessage({json.dumps({"type":"classifyData","dataUrl":data_url})})',
                psession,
            )
            await browser.send("Target.closeTarget", {"targetId": tid})
        except Exception as exc:
            classify_result = {"error": str(exc)}
        report["results"]["classify_synthetic"] = classify_result

        # Exercise the content-script video-frame path using only generated,
        # harmless canvas pixels served from localhost. This validates the
        # exact packaged extension, not a direct worker-only classify call.
        try:
            report["results"]["video_frame_inference"] = await exercise_video_frame_inference(
                browser, ext_id, session
            )
        except Exception as exc:
            report["results"]["video_frame_inference"] = {
                "ok": False, "reason": f"{type(exc).__name__}: {str(exc)[:300]}"
            }

        # Malformed input.
        malformed_result = None
        try:
            created = await browser.send("Target.createTarget", {"url": popup_url})
            tid = created["targetId"]
            psession = await browser.attach(tid)
            await browser.send("Runtime.enable", session=psession)
            await asyncio.sleep(1)
            malformed_result = await browser.evaluate(
                'chrome.runtime.sendMessage({type:"classifyData",dataUrl:"data:image/png;base64,not-base64!!!"})',
                psession,
            )
            await browser.send("Target.closeTarget", {"targetId": tid})
        except Exception as exc:
            malformed_result = {"error": str(exc)}
        report["results"]["classify_malformed"] = malformed_result

        # Engine status.
        engine_status_result = None
        try:
            created = await browser.send("Target.createTarget", {"url": popup_url})
            tid = created["targetId"]
            psession = await browser.attach(tid)
            await browser.send("Runtime.enable", session=psession)
            await asyncio.sleep(1)
            engine_status_result = await browser.evaluate('chrome.runtime.sendMessage({type:"engineStatus"})', psession)
            await browser.send("Target.closeTarget", {"targetId": tid})
        except Exception as exc:
            engine_status_result = {"error": str(exc)}
        report["results"]["engine_status"] = engine_status_result

        # Deeper inference: classify three distinct harmless synthetic images.
        multi_results = []
        for rgb in ((120, 80, 60), (30, 120, 200), (200, 200, 200)):
            png = make_png(rgb=rgb)
            du = "data:image/png;base64," + base64.b64encode(png).decode("ascii")
            r = None
            try:
                created = await browser.send("Target.createTarget", {"url": popup_url})
                tid = created["targetId"]
                psession = await browser.attach(tid)
                await asyncio.sleep(1)
                r = await browser.evaluate(
                    f'chrome.runtime.sendMessage({json.dumps({"type":"classifyData","dataUrl":du})})',
                    psession,
                )
                await browser.send("Target.closeTarget", {"targetId": tid})
            except Exception as exc:
                r = {"error": str(exc)}
            multi_results.append({"rgb": rgb, "result": r})
        report["results"]["classify_multi"] = multi_results

        # Model-unavailable behaviour for model-free package: warmUp should report model-free.
        try:
            created = await browser.send("Target.createTarget", {"url": popup_url})
            tid = created["targetId"]
            psession = await browser.attach(tid)
            await browser.send("Runtime.enable", session=psession)
            await asyncio.sleep(1)
            warmup_result = await browser.evaluate('chrome.runtime.sendMessage({type:"warmUp"})', psession)
            report["results"]["warmup"] = warmup_result
            await browser.send("Target.closeTarget", {"targetId": tid})
        except Exception as exc:
            report["results"]["warmup"] = {"error": str(exc)}

        try:
            report["results"]["dashboard_actions"] = await exercise_dashboard_actions(browser, ext_id)
        except Exception as exc:
            report["results"]["dashboard_actions"] = {
                "error": f"{type(exc).__name__}: {str(exc)[:300]}"
            }
        try:
            report["results"]["dashboard_feature_controls"] = await exercise_dashboard_feature_controls(browser, ext_id)
        except Exception as exc:
            report["results"]["dashboard_feature_controls"] = {
                "error": f"{type(exc).__name__}: {str(exc)[:300]}"
            }

    finally:
        bs.stop(browser)
        shutil.rmtree(extract_root, ignore_errors=True)

    # checks
    checks = []
    def check(name, ok, detail=""):
        checks.append({"name": name, "ok": bool(ok), "detail": detail})

    check("manifest at package root", report["manifest_at_root"])
    check("distribution status review candidate", (report["distribution_status"] or {}).get("status") == "REVIEW_CANDIDATE_ONLY")
    check("public distribution not authorized", (report["distribution_status"] or {}).get("public_distribution_authorized") is False)
    check("extension loaded", "extension_id" in report)
    check("privacy disclosure reviewed and accepted through onboarding UI",
          isinstance(report["results"].get("privacy_consent"), dict)
          and report["results"]["privacy_consent"].get("ok") is True)
    expiry = report["results"].get("media_memory_expiry") or {}
    expiry_seed = expiry.get("seed") or {}
    expiry_saved = expiry.get("persisted_after_first_consent_load") or {}
    check("expired media-cache record is pruned after consented first load",
          expiry_seed.get("seeded") is True
          and isinstance(report["results"].get("privacy_consent"), dict)
          and report["results"]["privacy_consent"].get("ok") is True
          and expiry_saved.get("hasExpiredEntry") is False
          and expiry_saved.get("entryCount") == 0,
          json.dumps(expiry, sort_keys=True))
    protection = report["results"].get("protection_runtime")
    check("network protection rules installed after consent",
          isinstance(protection, dict)
          and protection.get("ruleMode") in ("redirect", "block")
          and isinstance(protection.get("ruleCount"), int)
          and protection.get("ruleCount", 0) > 0,
          json.dumps(protection, sort_keys=True) if protection is not None else "no storage status")
    check("browser dynamic-rule API confirms installed rules",
          isinstance(protection, dict)
          and isinstance(protection.get("actualDynamicRuleCount"), int)
          and protection.get("actualDynamicRuleCount") == protection.get("ruleCount")
          and protection.get("actualDynamicRuleCount", 0) > 0,
          json.dumps(protection, sort_keys=True) if protection is not None else "no DNR snapshot")
    check("popup available", report["results"].get("popup") is not None)
    check("options available", report["results"].get("options") is not None)
    check("onboarding available", report["results"].get("onboarding") is not None)
    brand = report["results"].get("brand_assets") or {}
    for size, icon_result in (brand.get("icons") or {}).items():
        check(f"cat brand icon dimensions: {size}", isinstance(icon_result, dict) and icon_result.get("ok") is True, json.dumps(icon_result, sort_keys=True))
    for surface, present in (brand.get("surfaces") or {}).items():
        check(f"cat brand mark used on {surface}", present is True)
    for size, present in (brand.get("manifest") or {}).items():
        check(f"browser manifest icon mapping: {size}px", present is True)
    check("shared premium navy/blue design tokens", brand.get("shared_navy_blue_tokens") is True)
    malformed = report["results"].get("classify_malformed")
    check("malformed input not treated as safe", not (isinstance(malformed, dict) and malformed.get("verdict") == "safe" and not malformed.get("error")))

    model_backed = report.get("model_sha256") is not None
    warmup = report["results"].get("warmup")
    engine_status = report["results"].get("engine_status")
    synthetic = report["results"].get("classify_synthetic")
    multi = report["results"].get("classify_multi") or []

    expected_zip_sha = args.expected_sha256 or ("23488beebb79c27326e0f7f48ffe44f10f93af0cbb8f9576e0df6f7ea68724b7" if model_backed else "074c2c8d07427b8d5d3960d487f580244580718d32ed5f8083eb72355665f73f")
    check("exact package SHA-256 matches", report.get("zip_sha256") == expected_zip_sha)

    console_errors = []
    for msg in getattr(browser, "console_messages", []):
        method = msg.get("method")
        params = msg.get("params", {})
        if method == "Runtime.consoleAPICalled" and params.get("type") == "error":
            console_errors.append(params.get("args"))
        elif method == "Log.entryAdded" and (params.get("entry") or {}).get("level") == "error":
            console_errors.append((params.get("entry") or {}).get("text"))
    report["console_errors"] = console_errors

    if model_backed:
        check("packaged model exists", report.get("model_sha256") is not None)
        check("model SHA-256 matches pinned metadata", report.get("model_sha256") == "286184983a33cbb99c53ca920f6a1d08d28bda6ede994fcd7ce5827993912675")
        check("model size matches pinned metadata", report.get("model_size") == 19870256)
        cold = (engine_status or {}).get("runtime", {}).get("initialization", {}) if isinstance(engine_status, dict) else {}
        check("cold model initialization succeeded", isinstance(engine_status, dict) and engine_status.get("ready") is True and cold.get("outcome") == "success" and isinstance(cold.get("ms"), (int, float)) and cold.get("ms", 0) > 0)
        check("warm-up reports ready", isinstance(warmup, dict) and warmup.get("ready") is True and not warmup.get("error"))
        check("engine status reports ready and not model-free", isinstance(engine_status, dict) and engine_status.get("ready") is True and engine_status.get("modelFree") is False)
        check("exact pinned revision reported", isinstance(engine_status, dict) and engine_status.get("modelVersion") == "v0.10-preview" and isinstance(synthetic, dict) and (synthetic.get("evidence") or {}).get("provenance", {}).get("revision") == "2b91a4a71e722fd2029d9a6d06f63022a8750fe5")
        check("real inference returns a verdict", isinstance(synthetic, dict) and "verdict" in synthetic and not synthetic.get("error"))
        check("inference is not unavailable", not (isinstance(synthetic, dict) and synthetic.get("error")))
        classes = (synthetic.get("evidence") or {}).get("classes") if isinstance(synthetic, dict) else None
        expected_labels = ["vision/sexual/explicit", "vision/violence/gore", "vision/sexual/suggestive", "vision/medium/photo"]
        check("four expected labels present", isinstance(classes, list) and len(classes) == 4 and [c.get("label") for c in classes] == expected_labels)
        scores = [c.get("score") for c in classes] if isinstance(classes, list) else []
        check("all scores finite and in range", len(scores) == 4 and all(isinstance(x, (int, float)) and (x == x) and abs(x) != float("inf") and 0 <= x <= 1 for x in scores))
        check("evidence schema and provider valid", isinstance(synthetic, dict) and (synthetic.get("evidence") or {}).get("schema") == "pornguard-evidence/1" and (synthetic.get("evidence") or {}).get("provider") == "notsosafety-nano-experimental")
        check("execution provider reported", isinstance(engine_status, dict) and engine_status.get("executionProvider") == "wasm")
        check("moderation decision returned", isinstance(synthetic, dict) and synthetic.get("moderationDecision") is not None)
        check("all deeper synthetic classifications return verdicts", len(multi) == 3 and all(isinstance(x.get("result"), dict) and "verdict" in x["result"] and not x["result"].get("error") for x in multi))
        video_test = report["results"].get("video_frame_inference") or {}
        check("exact-package video frame inference completes", video_test.get("ok") is True and (video_test.get("video_telemetry") or {}).get("framesCompleted", 0) >= 2)
        fetch_privacy = video_test.get("media_fetch_privacy") or {}
        check("media host fetch omits page cookie and referrer",
              fetch_privacy.get("page_cookie_present") is True
              and fetch_privacy.get("image_request_seen") is True
              and fetch_privacy.get("cookie_header_present") is False
              and fetch_privacy.get("referer_header_present") is False
              and fetch_privacy.get("classification_succeeded") is True,
              json.dumps(fetch_privacy, sort_keys=True))
        check("dashboard available", report["results"].get("dashboard") is not None)
        dashboard_actions = report["results"].get("dashboard_actions") or {}
        for action_name in (
            "overview_refresh", "ai_refresh", "ai_warm_button_present",
            "ai_warm_button", "ai_capabilities",
            "activity_refresh", "activity_reset", "activity_reset_storage",
            "diagnostic_preview", "diagnostic_download", "general_settings_loaded",
            "general_setting_saved_and_restored",
        ):
            check(f"dashboard action: {action_name}",
                  dashboard_actions.get(action_name) is True,
                  json.dumps(dashboard_actions, sort_keys=True))
        dashboard_feature_controls = report["results"].get("dashboard_feature_controls") or {}
        for control_name in (
            "website_add", "website_edit", "website_toggle", "website_scope",
            "website_filter", "website_delete", "bulk_preview_apply",
            "file_import", "export", "trusted_add", "trusted_edit",
            "trusted_toggle", "trusted_scope", "trusted_delete",
            "keyword_add_scopes", "keyword_edit", "keyword_toggle", "keyword_delete",
            "shorts_master_toggle", "shorts_platform_toggle", "shorts_platforms_individual",
        ):
            check(f"dashboard control: {control_name}",
                  dashboard_feature_controls.get(control_name) is True,
                  json.dumps(dashboard_feature_controls, sort_keys=True))
        options_responsive = report["results"].get("options_responsive") or {}
        for viewport_name in ("desktop", "tablet", "phone"):
            check(f"Settings responsive layout, controls and mascot: {viewport_name}",
                  isinstance(options_responsive.get(viewport_name), dict)
                  and options_responsive[viewport_name].get("ok") is True,
                  json.dumps(options_responsive.get(viewport_name), sort_keys=True))
        screenshots = report["results"].get("ui_screenshots") or []
        if args.screenshots_dir:
            check("desktop/mobile Overview, Settings and Website Blocking screenshots captured",
                  len(screenshots) == 6 and all(item.get("ok") is True for item in screenshots),
                  json.dumps(screenshots, sort_keys=True))
        responsive = report["results"].get("dashboard_responsive") or {}
        for viewport_name in ("desktop", "tablet", "phone"):
            check(f"dashboard responsive layout and section navigation: {viewport_name}",
                  isinstance(responsive.get(viewport_name), dict)
                  and responsive[viewport_name].get("ok") is True,
                  json.dumps(responsive.get(viewport_name), sort_keys=True))

        confirmation_ui = report["results"].get("dashboard_confirmation_ui")
        check("dashboard protection confirmation is inline, not a modal",
              isinstance(confirmation_ui, dict)
              and confirmation_ui.get("inlinePanelPresent") is True
              and confirmation_ui.get("inlinePanelInitiallyHidden") is True
              and confirmation_ui.get("legacyModalAbsent") is True
              and confirmation_ui.get("fixedModalCount") == 0,
              json.dumps(confirmation_ui, sort_keys=True))
        blocked_ui = report["results"].get("blocked_page_promotional_strip")
        check("blocked page promotional feature strip is removed",
              isinstance(blocked_ui, dict)
              and blocked_ui.get("featureStripAbsent") is True
              and blocked_ui.get("promotionalClaimsAbsent") is True,
              json.dumps(blocked_ui, sort_keys=True))
        controls_ok = all(isinstance(report["results"].get(f"{p}_controls"), int) and report["results"].get(f"{p}_controls", 0) > 0 for p in ("popup", "options", "onboarding", "dashboard"))
        check("UI controls present", controls_ok)
        check("no unexpected console errors", len(console_errors) == 0)
    else:
        check("warmup reports model-free package", isinstance(warmup, dict) and warmup.get("modelFree") is True)
        check("engine status reports model-free package", isinstance(engine_status, dict) and engine_status.get("modelFree") is True)
        check("synthetic classification reports model-free", isinstance(synthetic, dict) and synthetic.get("modelFree") is True)
        check("all deeper synthetic classifications report model-free", len(multi) == 3 and all(isinstance(x.get("result"), dict) and x["result"].get("modelFree") is True for x in multi))
        check("no packaged model present", report.get("model_sha256") is None)
        controls_ok = all(isinstance(report["results"].get(f"{p}_controls"), int) and report["results"].get(f"{p}_controls", 0) > 0 for p in ("popup", "options", "onboarding"))
        check("UI controls present", controls_ok)
        check("no unexpected console errors", len(console_errors) == 0)

    report["checks"] = checks

    text = json.dumps(report, indent=2)
    with open(args.out, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(text + "\n")
    print(json.dumps({"zip": report["zip"], "passed": sum(c["ok"] for c in checks), "total": len(checks)}, indent=2))
    return 0 if all(c["ok"] for c in checks) else 1


if __name__ == "__main__":
    raise SystemExit(asyncio.run(main()))

