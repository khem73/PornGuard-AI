#!/usr/bin/env python3
"""Load and exercise an exact packaged PornGuard AI ZIP in a fresh browser profile."""

import argparse
import asyncio
import base64
import hashlib
import json
import os
import shutil
import struct
import sys
import tempfile
import threading
import time
import zipfile
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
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

async def clear_local_privacy_data_and_verify(browser, popup_url):
    """Exercise full local-data deletion and consent revocation in the loaded package."""
    created = await browser.send("Target.createTarget", {"url": popup_url})
    target_id = created["targetId"]
    session = await browser.attach(target_id)
    try:
        await browser.send("Runtime.enable", session=session)
        await asyncio.sleep(0.5)
        button_present = await browser.evaluate(
            '!!document.getElementById("clearLocalData")', session
        )
        result = await browser.evaluate(
            'chrome.runtime.sendMessage({type:"clearLocalPrivacyData"})', session
        )
        deadline = time.time() + 10.0
        state = None
        while time.time() < deadline:
            state = await browser.evaluate(
                'chrome.storage.local.get(null)', session
            )
            consent = await browser.evaluate(
                'chrome.runtime.sendMessage({type:"getPrivacyConsent"})', session
            )
            engine = await browser.evaluate(
                'chrome.runtime.sendMessage({type:"engineStatus"})', session
            )
            if isinstance(consent, dict) and consent.get("granted") is False:
                break
            await asyncio.sleep(0.2)
        settings = (state or {}).get("settings") or {}
        onboarding = (state or {}).get("onboarding") or {}
        disclosure = onboarding.get("privacyDisclosure") or {}
        forbidden_keys = ("mediaMemory", "activity", "stats", "pageWorkload",
                          "remoteBlocklist", "remoteStatus")
        cleared_keys = [key for key in forbidden_keys if key not in (state or {})]
        classify = await browser.evaluate(
            'chrome.runtime.sendMessage({type:"classify",url:"https://example.invalid/image.jpg"})',
            session,
        )
        return {
            "ok": bool(
                button_present
                and isinstance(result, dict) and result.get("ok") is True
                and settings.get("enabled") is False
                and settings.get("blockAdult") is False
                and disclosure.get("accepted") is False
                and isinstance(consent, dict) and consent.get("granted") is False
                and isinstance(engine, dict) and engine.get("privacyConsent") is False
                and len(cleared_keys) == len(forbidden_keys)
                and isinstance(classify, dict) and classify.get("skipped") is True
            ),
            "button_present": button_present,
            "clear_result": result,
            "settings_disabled": settings.get("enabled") is False and settings.get("blockAdult") is False,
            "consent_revoked": disclosure.get("accepted") is False and isinstance(consent, dict) and consent.get("granted") is False,
            "engine_reports_no_consent": isinstance(engine, dict) and engine.get("privacyConsent") is False,
            "cleared_storage_keys": cleared_keys,
            "classify_after_revoke": classify,
        }
    finally:
        try:
            await browser.send("Target.closeTarget", {"targetId": target_id})
        except Exception:
            pass



async def restart_and_verify_privacy_revocation(browser, profile_root, ext_dir, expected_name):
    """Restart the real browser process and verify cleared consent remains revoked."""
    extension_id = browser.extension_id
    prior_console = list(browser.console_messages)
    try:
        if browser.ws is not None:
            await browser.ws.close()
    except Exception:
        pass
    bs.stop(browser)

    restarted = bs.new_browser(profile_root, ext_dir, False, True)
    try:
        await restarted.connect()
        found_id, _, _ = await restarted.find_extension(expected_name)
        if found_id != extension_id:
            raise AssertionError(
                f"extension ID changed across restart: {extension_id!r} -> {found_id!r}"
            )
        popup_url = f"chrome-extension://{found_id}/popup.html"
        created = await restarted.send("Target.createTarget", {"url": popup_url})
        target_id = created["targetId"]
        session = await restarted.attach(target_id)
        try:
            await restarted.send("Runtime.enable", session=session)
            await asyncio.sleep(1.0)
            state = await restarted.evaluate("chrome.storage.local.get(null)", session)
            consent = await restarted.evaluate(
                'chrome.runtime.sendMessage({type:"getPrivacyConsent"})', session
            )
            engine = await restarted.evaluate(
                'chrome.runtime.sendMessage({type:"engineStatus"})', session
            )
            classify = await restarted.evaluate(
                'chrome.runtime.sendMessage({type:"classify",url:"https://example.invalid/restart-check.jpg"})',
                session,
            )
            settings = (state or {}).get("settings") or {}
            onboarding = (state or {}).get("onboarding") or {}
            disclosure = onboarding.get("privacyDisclosure") or {}
            forbidden = ("mediaMemory", "activity", "stats", "pageWorkload")
            cleared = [key for key in forbidden if key not in (state or {})]
            remote_status = (state or {}).get("remoteStatus") or {}
            remote_blocklist = (state or {}).get("remoteBlocklist", [])
            remote_updates_disabled = (
                isinstance(remote_status, dict)
                and remote_status.get("ok") is False
                and remote_status.get("reason") == "disabled-pending-authentication"
                and remote_blocklist == []
            )
            result = {
                "ok": bool(
                    settings.get("enabled") is False
                    and settings.get("blockAdult") is False
                    and disclosure.get("accepted") is False
                    and isinstance(consent, dict) and consent.get("granted") is False
                    and isinstance(engine, dict) and engine.get("privacyConsent") is False
                    and len(cleared) == len(forbidden)
                    and remote_updates_disabled
                    and isinstance(classify, dict) and classify.get("skipped") is True
                ),
                "browser_process_restarted": True,
                "same_extension_id": found_id == extension_id,
                "settings_disabled": settings.get("enabled") is False and settings.get("blockAdult") is False,
                "consent_revoked": disclosure.get("accepted") is False and isinstance(consent, dict) and consent.get("granted") is False,
                "engine_reports_no_consent": isinstance(engine, dict) and engine.get("privacyConsent") is False,
                "cleared_storage_keys": cleared,
                "remote_updates_disabled_and_empty": remote_updates_disabled,
                "remote_status": remote_status,
                "remote_blocklist_count": len(remote_blocklist) if isinstance(remote_blocklist, list) else None,
                "classify_after_restart": classify,
            }
        finally:
            await restarted.send("Target.closeTarget", {"targetId": target_id})
        restarted.console_messages = prior_console + restarted.console_messages
        return restarted, result
    except Exception:
        bs.stop(restarted)
        raise


def start_controlled_media_server():
    requests = []
    image = make_png(width=128, height=128)

    class Handler(BaseHTTPRequestHandler):
        def do_GET(self):
            requests.append({
                "path": self.path,
                "cookie": self.headers.get("Cookie"),
                "referer": self.headers.get("Referer"),
            })
            if self.path == "/seed":
                body = b"<!doctype html><title>Local privacy test</title>"
                self.send_response(200)
                self.send_header("Set-Cookie", "pg_privacy_test=present; Path=/; SameSite=Lax")
                self.send_header("Content-Type", "text/html")
                self.send_header("Content-Length", str(len(body)))
                self.end_headers()
                self.wfile.write(body)
            elif self.path == "/cookie-check":
                body = b"cookie-check"
                self.send_response(200)
                self.send_header("Content-Type", "text/plain")
                self.send_header("Content-Length", str(len(body)))
                self.end_headers()
                self.wfile.write(body)
            elif self.path == "/redirect":
                self.send_response(302)
                self.send_header("Location", "/media.png")
                self.send_header("Content-Length", "0")
                self.end_headers()
            elif self.path == "/media.png":
                self.send_response(200)
                self.send_header("Content-Type", "image/png")
                self.send_header("Content-Length", str(len(image)))
                self.end_headers()
                self.wfile.write(image)
            else:
                self.send_error(404)

        def log_message(self, format, *args):
            return

    server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    return server, thread, requests, f"http://127.0.0.1:{server.server_port}"


async def verify_media_fetch_privacy(browser, popup_url):
    """Observe a controlled HTTP redirect and confirm no Cookie or Referer is sent."""
    server, thread, requests, origin = start_controlled_media_server()
    try:
        seed = await browser.send("Target.createTarget", {"url": origin + "/seed"})
        seed_id = seed["targetId"]
        seed_session = await browser.attach(seed_id)
        await browser.send("Runtime.enable", session=seed_session)
        await asyncio.sleep(0.5)
        cookie_check = await browser.evaluate(
            'fetch("/cookie-check").then((r) => r.text())', seed_session
        )
        await browser.send("Target.closeTarget", {"targetId": seed_id})

        created = await browser.send("Target.createTarget", {"url": popup_url})
        target_id = created["targetId"]
        session = await browser.attach(target_id)
        await browser.send("Runtime.enable", session=session)
        result = await browser.evaluate(
            f'chrome.runtime.sendMessage({json.dumps({"type": "classify", "url": origin + "/redirect"})})',
            session,
            timeout=45.0,
        )
        await browser.send("Target.closeTarget", {"targetId": target_id})

        redirect_requests = [r for r in requests if r["path"] == "/redirect"]
        media_requests = [r for r in requests if r["path"] == "/media.png"]
        cookie_check_requests = [r for r in requests if r["path"] == "/cookie-check"]
        observed = redirect_requests + media_requests
        no_credentials_or_referrer = bool(observed) and all(
            not r.get("cookie") and not r.get("referer") for r in observed
        )
        ok = bool(
            cookie_check == "cookie-check"
            and cookie_check_requests
            and any("pg_privacy_test=present" in (r.get("cookie") or "") for r in cookie_check_requests)
            and redirect_requests
            and media_requests
            and no_credentials_or_referrer
            and isinstance(result, dict)
            and "verdict" in result
            and not result.get("error")
        )
        return {
            "ok": ok,
            "cookie_seed_confirmed": bool(
                cookie_check_requests
                and any("pg_privacy_test=present" in (r.get("cookie") or "") for r in cookie_check_requests)
            ),
            "redirect_followed": bool(redirect_requests and media_requests),
            "credentials_omitted_on_all_hops": no_credentials_or_referrer,
            "requests": requests,
            "classification": result,
        }
    finally:
        server.shutdown()
        server.server_close()
        thread.join(timeout=3)


async def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--zip", required=True)
    parser.add_argument("--browser", choices=sorted(bs.BROWSER_PATHS), default="edge")
    parser.add_argument("--out", required=True)
    parser.add_argument("--expected-sha256", default="", help="Expected SHA-256 for this exact package ZIP.")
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
        report["results"]["onboarding"] = await read_text_page(browser, onboarding_url, ONBOARDING_SCRIPT)
        report["results"]["dashboard"] = await read_text_page(browser, dashboard_url, DASHBOARD_SCRIPT)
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

        # Exercise the explicit privacy-disclosure flow before invoking AI.
        report["results"]["privacy_consent"] = await accept_privacy_through_onboarding(
            browser, onboarding_url, popup_url
        )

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

        report["results"]["media_egress"] = await verify_media_fetch_privacy(browser, popup_url)
        report["results"]["privacy_clear"] = await clear_local_privacy_data_and_verify(browser, popup_url)
        browser, report["results"]["privacy_clear_restart"] = await restart_and_verify_privacy_revocation(
            browser, profile_root, ext_dir, report["extension_name"]
        )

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
    check("popup available", report["results"].get("popup") is not None)
    check("options available", report["results"].get("options") is not None)
    check("onboarding available", report["results"].get("onboarding") is not None)
    check("controlled media request follows redirect without Cookie or Referer", isinstance(report["results"].get("media_egress"), dict) and report["results"]["media_egress"].get("ok") is True)
    check("local data deletion and consent revocation work", isinstance(report["results"].get("privacy_clear"), dict) and report["results"]["privacy_clear"].get("ok") is True)
    check("consent revocation and disabled state survive a real browser-process restart", isinstance(report["results"].get("privacy_clear_restart"), dict) and report["results"]["privacy_clear_restart"].get("ok") is True)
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
        check("dashboard available", report["results"].get("dashboard") is not None)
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

