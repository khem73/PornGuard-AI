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
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import time
import zipfile
from urllib.parse import urlsplit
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


async def attach_with_network(browser, target_id):
    """Attach to an extension page and capture a fresh navigation's network events."""
    session = await browser.attach(target_id)
    await browser.send("Page.enable", {}, session=session)
    await browser.send("Network.enable", {}, session=session)
    # Reload after Network.enable so the page navigation and resource requests
    # are included in this session's trace, rather than only later interactions.
    await browser.send("Page.reload", {"ignoreCache": True}, session=session)
    browser.network_capture_sessions = getattr(browser, "network_capture_sessions", 0) + 1
    return session


async def read_text_page(browser, url, script, timeout=20.0):
    created = await browser.send("Target.createTarget", {"url": url})
    target_id = created["targetId"]
    session = await attach_with_network(browser, target_id)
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
    session = await attach_with_network(browser, target_id)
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

async def exercise_revoke_and_clear(browser, session):
    """Use the already-open dashboard control and verify scan data is deleted."""
    try:
        await asyncio.sleep(0.8)
        ready = await browser.evaluate(
            '!!document.getElementById("privacyDataClear")',
            session,
            await_promise=False,
        )
        if not ready:
            return {"ok": False, "reason": "dashboard deletion control missing"}

        seed = await browser.evaluate(
            """(async () => {
              const stored = await chrome.storage.local.get("settings");
              const original = stored.settings || {};
              const preserved = {
                customBlock: original.customBlock || [],
                allowList: original.allowList || [],
                customKeywords: original.customKeywords || [],
                shortsPlatforms: original.shortsPlatforms || {},
                marker: "preserve-settings-probe"
              };
              await chrome.storage.local.set({
                settings: { ...original, __privacyClearProbe: preserved.marker },
                mediaMemory: {
                  "https://example.invalid/privacy-clear-probe.png": {
                    verdict: "explicit", ts: Date.now()
                  }
                },
                activity: { version: 1, since: 1, updatedAt: 1, imagesScanned: 1 },
                stats: { scanned: 1, blocked: 1 },
                pageWorkload: { images: { discovered: 1 }, videos: [] }
              });
              document.getElementById("privacyDataClear").click();
              return { preserved };
            })()""",
            session,
        )
        if not isinstance(seed, dict):
            return {"ok": False, "reason": "could not seed local scan-data fixtures"}

        deadline = time.time() + 15.0
        state = None
        while time.time() < deadline:
            try:
                state = await browser.evaluate(
                    """(async () => {
                      const keys = ["mediaMemory", "activity", "stats", "pageWorkload"];
                      const stored = await chrome.storage.local.get([
                        ...keys, "settings", "onboarding"
                      ]);
                      const removed = keys.every((key) =>
                        !Object.prototype.hasOwnProperty.call(stored, key)
                      );
                      const settings = stored.settings || {};
                      const before = __BEFORE__;
                      const preserved = settings.__privacyClearProbe === "preserve-settings-probe"
                        && JSON.stringify(settings.customBlock || []) === JSON.stringify(before.customBlock)
                        && JSON.stringify(settings.allowList || []) === JSON.stringify(before.allowList)
                        && JSON.stringify(settings.customKeywords || []) === JSON.stringify(before.customKeywords)
                        && JSON.stringify(settings.shortsPlatforms || {}) === JSON.stringify(before.shortsPlatforms);
                      const disclosure = (stored.onboarding || {}).privacyDisclosure || {};
                      const engine = await chrome.runtime.sendMessage({ type: "engineStatus" });
                      return {
                        removed,
                        consentRevoked: disclosure.accepted === false,
                        protectionDisabled: settings.enabled === false && settings.blockAdult === false,
                        settingsPreserved: preserved,
                        engineReportsNoConsent: engine && engine.privacyConsent === false,
                        statusText: document.getElementById("privacyDataClearStatus")?.textContent || ""
                      };
                    })()""".replace("__BEFORE__", json.dumps(seed["preserved"])),
                    session,
                )
                if isinstance(state, dict) and state.get("removed") and state.get("consentRevoked"):
                    break
            except Exception:
                state = None
            await asyncio.sleep(0.2)

        expected = ("deleted" in (state or {}).get("statusText", "").lower())
        result = {
            "ok": bool(
                state
                and state.get("removed") is True
                and state.get("consentRevoked") is True
                and state.get("protectionDisabled") is True
                and state.get("settingsPreserved") is True
                and state.get("engineReportsNoConsent") is True
                and expected
            ),
            **(state or {}),
            "scope": "Extension-local media memory, activity, legacy stats and page-workload keys only. User settings and custom rules must remain.",
        }
        return result
    except Exception as exc:
        return {"ok": False, "reason": f"{type(exc).__name__}: {str(exc)[:240]}"}


async def exercise_media_fetch_privacy(browser, storage_session):
    """Exercise classifyUrl() against a local-only HTTP fixture requiring a cookie."""
    png = make_png()

    class Handler(BaseHTTPRequestHandler):
        def log_message(self, *args):
            return

        def do_GET(self):
            path = self.path.split("?", 1)[0]
            cookie = self.headers.get("Cookie", "")
            record = {
                "path": path,
                "has_cookie": bool(cookie),
                "has_referer": bool(self.headers.get("Referer")),
                "status": None,
            }
            self.server.requests.append(record)

            if path == "/page.html":
                body = (
                    b"<!doctype html><meta charset='utf-8'><title>Local privacy fixture</title>"
                    b"<body><p>Local credential/referrer fixture</p></body>"
                )
                self.send_response(200)
                self.send_header("Set-Cookie", "pg_privacy_probe=1; Path=/; SameSite=Lax")
                self.send_header("Content-Type", "text/html; charset=utf-8")
                self.send_header("Cache-Control", "no-store")
                self.send_header("Content-Length", str(len(body)))
                self.end_headers()
                record["status"] = 200
                self.wfile.write(body)
                return

            if path == "/redirect.png":
                self.send_response(302)
                self.send_header("Location", "/auth.png")
                self.send_header("Cache-Control", "no-store")
                self.send_header("Content-Length", "0")
                self.end_headers()
                record["status"] = 302
                return

            if path in {"/media.png", "/auth.png"}:
                if "pg_privacy_probe=1" not in cookie:
                    body = b"authentication required"
                    self.send_response(401)
                    self.send_header("Content-Type", "text/plain")
                    self.send_header("Cache-Control", "no-store")
                    self.send_header("Content-Length", str(len(body)))
                    self.end_headers()
                    record["status"] = 401
                    self.wfile.write(body)
                    return
                self.send_response(200)
                self.send_header("Content-Type", "image/png")
                self.send_header("Cache-Control", "no-store")
                self.send_header("Content-Length", str(len(png)))
                self.end_headers()
                record["status"] = 200
                self.wfile.write(png)
                return

            body = b"not found"
            self.send_response(404)
            self.send_header("Content-Type", "text/plain")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            record["status"] = 404
            self.wfile.write(body)

    server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
    server.daemon_threads = True
    server.requests = []
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    target_id = None
    try:
        port = server.server_address[1]
        page_url = f"http://127.0.0.1:{port}/page.html"
        created = await browser.send("Target.createTarget", {"url": page_url})
        target_id = created["targetId"]
        page_session = await attach_with_network(browser, target_id)
        await browser.send("Runtime.enable", session=page_session)

        deadline = time.time() + 12.0
        page_state = None
        while time.time() < deadline:
            try:
                page_state = await browser.evaluate(
                    """(() => ({
                      ready: document.readyState === "complete",
                      cookie: document.cookie.includes("pg_privacy_probe=1"),
                      imageCount: document.images.length
                    }))()""",
                    page_session,
                    await_promise=False,
                )
                if page_state and page_state.get("ready") and page_state.get("cookie"):
                    break
            except Exception:
                page_state = None
            await asyncio.sleep(0.2)

        # First prove that a normal same-origin page request carries its
        # own cookie and Referer. Then invoke the production classify message
        # directly from an extension page so this test covers classifyUrl()
        # without relying on content-script discovery timing.
        page_fetch = await browser.evaluate(
            """(async () => {
              const plain = await fetch("/media.png", { cache: "no-store" });
              const redirected = await fetch("/redirect.png", { cache: "no-store" });
              return {
                plainStatus: plain.status,
                redirectFinalStatus: redirected.status,
                cookieVisible: document.cookie.includes("pg_privacy_probe=1")
              };
            })()""",
            page_session,
        )
        media_urls = [
            f"http://127.0.0.1:{port}/media.png",
            f"http://127.0.0.1:{port}/redirect.png",
            f"http://127.0.0.1:{port}/auth.png",
        ]
        classify_replies = await browser.evaluate(
            "(async () => Promise.all(" + json.dumps(media_urls) +
            ".map((url) => chrome.runtime.sendMessage({ type: \"classify\", url }))))()",
            storage_session,
        )

        # Verify server-observed page requests and the extension's direct
        # background fetch requests, including the redirect hop.
        deadline = time.time() + 15.0
        checks = {}
        activity = {}
        while time.time() < deadline:
            records = list(server.requests)
            no_headers = lambda path: any(
                item["path"] == path and not item["has_cookie"]
                and not item["has_referer"]
                for item in records
            )
            checks = {
                "page_cookie_seen": page_fetch.get("cookieVisible") is True,
                "normal_page_media_request_has_cookie_and_referer": any(
                    item["path"] == "/media.png" and item["has_cookie"]
                    and item["has_referer"] and item["status"] == 200
                    for item in records
                ),
                "normal_page_redirect_has_cookie_and_referer": any(
                    item["path"] == "/redirect.png" and item["has_cookie"]
                    and item["has_referer"] and item["status"] == 302
                    for item in records
                ),
                "normal_page_redirect_followup_has_cookie_and_referer": any(
                    item["path"] == "/auth.png" and item["has_cookie"]
                    and item["has_referer"] and item["status"] == 200
                    for item in records
                ),
                "extension_plain_media_fetch_omits_cookie_and_referer": any(
                    item["path"] == "/media.png" and not item["has_cookie"]
                    and not item["has_referer"] and item["status"] == 401
                    for item in records
                ),
                "extension_redirect_fetch_omits_cookie_and_referer": any(
                    item["path"] == "/redirect.png" and not item["has_cookie"]
                    and not item["has_referer"] and item["status"] == 302
                    for item in records
                ),
                "extension_redirect_followup_omits_cookie_and_referer": any(
                    item["path"] == "/auth.png" and not item["has_cookie"]
                    and not item["has_referer"] and item["status"] == 401
                    for item in records
                ),
                "page_authenticated_fetch_succeeds": page_fetch.get("plainStatus") == 200
                    and page_fetch.get("redirectFinalStatus") == 200,
                "extension_fetch_results_are_failures": isinstance(classify_replies, list)
                    and len(classify_replies) == 3
                    and all(isinstance(item, dict) and item.get("error") == "fetch-failed"
                            for item in classify_replies),
            }
            try:
                activity = await browser.evaluate(
                    'chrome.storage.local.get("activity").then((v) => v.activity || {})',
                    storage_session,
                )
            except Exception:
                activity = {}
            failed_codes = (activity or {}).get("failureCodes") or {}
            if all(checks.values()) and failed_codes.get("fetch-failed", 0) >= 1:
                break
            await asyncio.sleep(0.25)

        failed_codes = (activity or {}).get("failureCodes") or {}
        ok = bool(
            page_state and page_state.get("cookie") and page_state.get("imageCount") == 0
            and all(checks.values())
            and failed_codes.get("fetch-failed", 0) >= 1
            and (activity or {}).get("failedInference", 0) >= 1
        )
        return {
            "ok": ok,
            "checks": checks,
            "fetch_failed_count": (activity or {}).get("failedInference", 0),
            "fetch_failed_code_count": failed_codes.get("fetch-failed", 0),
            "server_request_count": len(server.requests),
            "scope": "Loopback-only benign fixtures. It tests the real extension classifyUrl() path, credential/referrer omission, redirect behavior and authenticated-media failure; no third-party websites are contacted.",
        }
    finally:
        if target_id:
            try:
                await browser.send("Target.closeTarget", {"targetId": target_id})
            except Exception:
                pass
        server.shutdown()
        server.server_close()
        thread.join(timeout=2.0)


def summarize_network_events(events, browser):
    """Return a privacy-minimized summary of CDP network events."""
    requests = []
    redirect_count = 0
    failed_count = 0
    hosts = set()
    for event in events:
        method = event.get("method")
        params = event.get("params") or {}
        if method == "Network.requestWillBeSent":
            request = params.get("request") or {}
            raw_url = request.get("url") or ""
            parsed = urlsplit(raw_url)
            scheme = (parsed.scheme or "").lower()
            if scheme not in {"http", "https"}:
                continue
            host = (parsed.hostname or "").lower()
            if not host:
                continue
            hosts.add(host)
            redirect = params.get("redirectResponse")
            if isinstance(redirect, dict):
                redirect_count += 1
            requests.append({
                "scheme": scheme,
                "host": host,
                "resource_type": params.get("type", "unknown"),
                "redirect_status": redirect.get("status") if isinstance(redirect, dict) else None,
            })
        elif method == "Network.loadingFailed":
            failed_count += 1

    local_hosts = {"localhost", "127.0.0.1", "::1"}
    external_hosts = sorted(host for host in hosts if host not in local_hosts)
    return {
        "capture_method": "Chrome DevTools Protocol Network domain",
        "capture_session_count": getattr(browser, "network_capture_sessions", 0),
        "http_request_count": len(requests),
        "external_http_request_count": sum(1 for item in requests if item["host"] not in local_hosts),
        "external_hosts": external_hosts,
        "redirect_count": redirect_count,
        "loading_failed_count": failed_count,
        "request_samples": requests[:30],
        "redaction": "Only scheme, hostname, resource type and redirect status are retained; paths, queries, fragments, headers, cookies and IP addresses are omitted.",
        "scope_limit": "Synthetic extension pages plus a local loopback HTTP media fixture. The fixture tests credential/referrer behavior for a benign PNG, redirect and authentication-required endpoint, but not real third-party websites, external CDN behavior, all service-worker lifetimes or every possible network path; browser test flags also prevent outbound DNS resolution.",
    }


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
    checks = []
    def check(name, ok, detail=""):
        checks.append({"name": name, "ok": bool(ok), "detail": detail})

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
        dashboard_target_id = None
        dashboard_session = None
        for page_name, page_url in (("popup", popup_url), ("options", options_url), ("onboarding", onboarding_url), ("dashboard", dashboard_url)):
            try:
                created = await browser.send("Target.createTarget", {"url": page_url})
                tid = created["targetId"]
                psession = await attach_with_network(browser, tid)
                await browser.send("Runtime.enable", session=psession)
                await asyncio.sleep(0.5)
                count = await browser.evaluate("document.querySelectorAll('button, input, select, textarea').length", psession)
                report["results"][f"{page_name}_controls"] = count
                if page_name == "dashboard":
                    dashboard_target_id = tid
                    dashboard_session = psession
                else:
                    await browser.send("Target.closeTarget", {"targetId": tid})
            except Exception as exc:
                report["results"][f"{page_name}_controls"] = {"error": str(exc)}

        # Exercise the explicit privacy-disclosure flow before invoking AI.
        report["results"]["privacy_consent"] = await accept_privacy_through_onboarding(
            browser, onboarding_url, popup_url
        )

        # Exercise the actual remote-media fetch path before any revocation.
        report["results"]["media_fetch_privacy"] = await exercise_media_fetch_privacy(
            browser, session
        )
        media_fetch = report["results"]["media_fetch_privacy"]
        check(
            "real media fetch omits cookies/referrer and treats auth failure as failed inference",
            media_fetch.get("ok") is True,
            json.dumps(media_fetch),
        )

        # Warm up and classify a harmless synthetic image.
        png = make_png()
        data_url = "data:image/png;base64," + base64.b64encode(png).decode("ascii")
        classify_result = None
        try:
            classify_result = await browser.evaluate(
                f'chrome.runtime.sendMessage({json.dumps({"type":"classifyData","dataUrl":data_url})})',
                (await attach_with_network(browser, (await browser.send("Target.createTarget", {"url": popup_url}))["targetId"])) if False else session,
            )
        except Exception as exc:
            classify_result = {"error": str(exc)}
        # The above evaluate target may be wrong; retry via popup page message.
        try:
            created = await browser.send("Target.createTarget", {"url": popup_url})
            tid = created["targetId"]
            psession = await attach_with_network(browser, tid)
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
            psession = await attach_with_network(browser, tid)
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
            psession = await attach_with_network(browser, tid)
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
                psession = await attach_with_network(browser, tid)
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
            psession = await attach_with_network(browser, tid)
            await browser.send("Runtime.enable", session=psession)
            await asyncio.sleep(1)
            warmup_result = await browser.evaluate('chrome.runtime.sendMessage({type:"warmUp"})', psession)
            report["results"]["warmup"] = warmup_result
            await browser.send("Target.closeTarget", {"targetId": tid})
        except Exception as exc:
            report["results"]["warmup"] = {"error": str(exc)}

        # Run dashboard deletion acceptance while the browser/CDP connection
        # is still alive. Previously this ran after bs.stop(browser), so the
        # test always failed with ConnectionClosedError in both browsers.
        if not dashboard_session:
            report["results"]["privacy_data_deletion"] = {
                "ok": False, "reason": "dashboard session unavailable"
            }
        else:
            report["results"]["privacy_data_deletion"] = await exercise_revoke_and_clear(
                browser, dashboard_session
            )

    finally:
        bs.stop(browser)
        shutil.rmtree(extract_root, ignore_errors=True)

    # checks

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

    deletion = report["results"].get("privacy_data_deletion") or {
        "ok": False, "reason": "deletion acceptance was not executed"
    }
    report["results"]["privacy_data_deletion"] = deletion
    check(
        "consent revocation deletes local scan data and preserves settings",
        deletion.get("ok") is True,
        json.dumps(deletion),
    )

    network_trace = summarize_network_events(browser.console_messages, browser)
    report["results"]["network_trace"] = network_trace
    print("REDACTED NETWORK TRACE SUMMARY:")
    print(json.dumps(network_trace, indent=2))
    check(
        "network capture enabled on all instrumented sessions",
        network_trace["capture_session_count"] >= 1,
        str(network_trace["capture_session_count"]),
    )
    check(
        "no external HTTP(S) requests during synthetic fixture flow",
        network_trace["external_http_request_count"] == 0,
        json.dumps({
            "external_hosts": network_trace["external_hosts"],
            "request_count": network_trace["http_request_count"],
            "capture_sessions": network_trace["capture_session_count"],
        }),
    )

    report["checks"] = checks

    text = json.dumps(report, indent=2)
    with open(args.out, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(text + "\n")
    print(json.dumps({"zip": report["zip"], "passed": sum(c["ok"] for c in checks), "total": len(checks)}, indent=2))
    return 0 if all(c["ok"] for c in checks) else 1


if __name__ == "__main__":
    raise SystemExit(asyncio.run(main()))

