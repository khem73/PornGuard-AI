"""Focused Edge checks for the content script.

Run from the guardian folder:

    python tools/browser_content_test.py
    python tools/browser_content_test.py --out tools/browser_content_report.json

The test builds a temporary model-free copy, adds a small test-only message
queue to its background worker, and serves harmless local pages with a
synthetic picture and a tiny synthetic gray video. It checks:

  * video frame unavailable response stops sampling and shows the warning
  * model-free disable and enable restores the warning
  * allowlist add and remove transitions, including public-suffix safety
  * aiMode none -> model -> none transitions
  * invalid verdict strings are not treated as safe
  * an in-flight explicit result after disabling protection adds no mark

No production file is changed. No release ZIP is made.
"""

from __future__ import annotations

import argparse
import asyncio
import base64
import json
import os
import shutil
import subprocess
import sys
import tempfile
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

HERE = os.path.dirname(os.path.abspath(__file__))
BASE = os.path.dirname(HERE)
if HERE not in sys.path:
    sys.path.insert(0, HERE)

import browser_smoke as bs  # noqa: E402
bs.set_browser("edge")
bs.edge_path = bs.browser_path
import browser_status_test as bst  # noqa: E402

EXTENSION_NAME = "PornGuard AI - Model-Free Dev"

# A 1x1 transparent PNG and a 1-second 320x240 gray VP8 WebM. Both are
# harmless synthetic fixtures made for this test.
PNG_BYTES = base64.b64decode(
    "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mNk+A8AAQUBAScY42YAAAAASUVORK5CYII="
)
WEBM_BYTES = base64.b64decode(
    "GkXfo59ChoEBQveBAULygQRC84EIQoKEd2VibUKHgQJChYECGFOAZwEAAAAAAAPaEU2bdLpNu4tTq4QVSalmU6yBoU27i1OrhBZUrmtTrIHYTbuMU6uEElTDZ1OsggE1TbuMU6uEHFO7a1OsggPE7AEAAAAAAABZAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAVSalmsirXsYMPQkBNgI1MYXZmNjMuMTYuMTAwV0GNTGF2ZjYzLjE2LjEwMESJiECSwAAAAAAAFlSua9iuAQAAAAAAAE/XgQFzxYgwCQxpn0UL8pyBACK1nIN1bmSIgQCGhVZfVlA4g4EBI+ODhAX14QDgkbCCAUC6gfCagQJVsIRVuYEBVe6BAOwBAAAAAAAAAgAAElTDZ/xzc6BjwIBnyJpFo4dFTkNPREVSRIeNTGF2ZjYzLjE2LjEwMHNz1mPAi2PFiDAJDGmfRQvyZ8ihRaOHRU5DT0RFUkSHlExhdmM2My4yNC4xMDAgbGlidnB4Z8ihRaOIRFVSQVRJT05Eh5MwMDowMDowMS4yMDAwMDAwMDAAH0O2dUII54EAo0CigQAAgDASAJ0BKkAB8AAARwiFhYiFhIgCAgAGFgYde3Nk5w9k5w9k5w9k5w9k5w9k5w9k5w9k5w9k5w9k5w9k5w9k5w9k5w9k5w9k5w9k5w9k5w9k5w9k5w9k5w9k5w9k5w9k5w9k5w9k5w9k5w9k5w9k5w9k5w9k5w9k5w9k5w9k5w9k5w9k5w9k5w9k5w9k5w9k5w9k5w9k5w9k5vAA/mgAo56BAGQA0QIAARAQABgAGFgv9AAIgAQzX61yT5xzAACjnoEAyADRAgABEBAAGAAYWC/0AAiABDNfrXJPnHMAAKOegQEsANECAAEQEAAYABhYL/QACIAEM1+tck+ccwAAo56BAZAA0QIAARAQABgAGFgv9AAIgAQzX61yT5xzAACjnoEB9ADRAgABEBAAGAAYWC/0AAiABDNfrXJPnHMAAKOegQJYANECAAEQEAAYABhYL/QACIAEM1+tck+ccwAAo56BArwA0QIAARAQFGAAYWC/0AAiABDNfrXJPnHMAACjnoEDIADRAgABEBAAGAAYWC/0AAiABDNfrXJPnHMAAKOegQOEANECAAEQEAAYABhYL/QACIAEM1+tck+ccwAAo56BA+gA0QIAARAQABgAGFgv9AAIgAQzX61yT5xzAACjnoEETADRAgABEBAAGAAYWC/0AAiABDNfrXJPnHMAABxTu2uRu4+zgQC3iveBAfGCAbbwgQM="
)

PAGE_IMAGE = """<!doctype html>
<meta charset="utf-8"><title>image fixture</title>
<body style="margin:0">
<img id="pic" src="/pic.png" style="display:block;width:320px;height:240px" alt="synthetic">
</body>
"""

PAGE_VIDEO = """<!doctype html>
<meta charset="utf-8"><title>video fixture</title>
<body style="margin:0">
<video id="vid" src="/frame.webm" autoplay muted loop playsinline
  style="display:block;width:320px;height:240px"></video>
<script>
  const v = document.getElementById('vid');
  v.play().catch(() => {});
</script>
</body>
"""


class Handler(BaseHTTPRequestHandler):
    def log_message(self, *_args):
        return

    def do_GET(self):
        path = self.path.split("?", 1)[0]
        self.server.requests.append((self.headers.get("Host"), path))
        if path == "/pic.png":
            body, kind = PNG_BYTES, "image/png"
        elif path == "/frame.webm":
            body, kind = WEBM_BYTES, "video/webm"
        elif path == "/video.html":
            body, kind = PAGE_VIDEO.encode("utf-8"), "text/html; charset=utf-8"
        else:
            body, kind = PAGE_IMAGE.encode("utf-8"), "text/html; charset=utf-8"
        self.send_response(200)
        self.send_header("Content-Type", kind)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)


def start_server():
    server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
    server.requests = []
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    return server


def new_browser_direct(root: str, ext_dir: str, headless: bool):
    """Launch Edge with local DNS and no proxy so the local fixture is reachable."""
    port = bs.free_port()
    profile = os.path.join(root, "profile")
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
        "--no-proxy-server",
        "--proxy-server=direct://",
        "--proxy-bypass-list=*",
        "--window-size=1280,900",
        "about:blank",
    ]
    if headless:
        args.insert(1, "--headless=new")
    out = open(os.path.join(root, "edge.log"), "w", encoding="utf-8")
    process = subprocess.Popen(args, stdout=out, stderr=subprocess.STDOUT)
    return bs.Browser(process, port, ext_dir=ext_dir)


def instrument_background(ext_dir: str) -> None:
    path = os.path.join(ext_dir, "background.js")
    with open(path, encoding="utf-8") as fh:
        text = fh.read()
    old = """  if (msg.type === "classify") {
    if (typeof msg.url !== "string" || msg.url.length === 0 || msg.url.length > 8192) {
      sendResponse({ error: "invalid-request" });
      return false;
    }
    classifyUrl(msg.url, msg.mediaKind === "video_frame" ? "video_frame" : "image").then(sendResponse);
    return true;
  }
  if (msg.type === "classifyData") {
    if (
      typeof msg.dataUrl !== "string" ||
      !msg.dataUrl.startsWith("data:image/") ||
      msg.dataUrl.length > 20 * 1024 * 1024
    ) {
      sendResponse({ error: "invalid-request" });
      return false;
    }
    classifyDataUrl(msg.dataUrl, msg.mediaKind === "video_frame" ? "video_frame" : "image").then(sendResponse);
    return true;
  }"""
    new = """  if (msg.type === "classify" || msg.type === "classifyData") {
    const key = msg.type === "classify" ? "testClassifyQueue" : "testDataQueue";
    (async () => {
      const stored = await chrome.storage.local.get([key, "testCalls"]);
      const calls = stored.testCalls || { classify: 0, classifyData: 0 };
      calls[msg.type] = (calls[msg.type] || 0) + 1;
      await chrome.storage.local.set({ testCalls: calls });
      const queue = Array.isArray(stored[key]) ? [...stored[key]] : [];
      if (queue.length) {
        const next = queue.shift();
        await chrome.storage.local.set({ [key]: queue });
        if (next && next.delayMs) await new Promise((resolve) => setTimeout(resolve, next.delayMs));
        sendResponse(next && Object.hasOwn(next, "response") ? next.response : next);
        return;
      }
      const kind = msg.mediaKind === "video_frame" ? "video_frame" : "image";
      if (msg.type === "classify") classifyUrl(msg.url, kind).then(sendResponse);
      else classifyDataUrl(msg.dataUrl, kind).then(sendResponse);
    })().catch((err) => sendResponse({ error: "test-harness", reason: String(err) }));
    return true;
  }"""
    if old not in text:
        raise RuntimeError("background.js test hook target was not found")
    text = text.replace(old, new, 1)
    # Test-only override: let a scenario force aiMode without fighting applyRules.
    ai_old = "    aiMode: MODEL_FREE || AI_CONFIG.provider === \"none\" ? \"none\" : \"model\",\n"
    ai_new = "    aiMode: (await chrome.storage.local.get(\"__testAiMode\")).__testAiMode || (MODEL_FREE || AI_CONFIG.provider === \"none\" ? \"none\" : \"model\"),\n"
    if ai_old not in text:
        raise RuntimeError("background.js aiMode target was not found")
    text = text.replace(ai_old, ai_new, 1)
    listener = "chrome.runtime.onMessage.addListener((msg, sender, sendResponse) => {"
    if listener not in text:
        raise RuntimeError("background.js listener target was not found")
    text = text.replace(
        listener,
        listener
        + "\n  globalThis.__testMessages = globalThis.__testMessages || {};"
        + "\n  if (msg && msg.type) globalThis.__testMessages[msg.type] = (globalThis.__testMessages[msg.type] || 0) + 1;",
        1,
    )
    with open(path, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(text)


async def worker_set(browser, session, values: dict) -> None:
    await bst.worker_eval(
        browser,
        session,
        f"(async () => {{ await chrome.storage.local.set({json.dumps(values)}); }})()",
    )


async def set_settings(browser, session, patch: dict) -> None:
    await bst.worker_eval(
        browser,
        session,
        f"""
        (async () => {{
          const {{ settings }} = await chrome.storage.local.get('settings');
          await chrome.storage.local.set({{ settings: {{ ...(settings || {{}}), ...{json.dumps(patch)} }} }});
        }})()
        """,
    )


async def get_storage(browser, session, keys: list[str]) -> dict:
    return await bst.worker_eval(
        browser,
        session,
        f"(async () => await chrome.storage.local.get({json.dumps(keys)}))()",
    )


async def calls_at_least(browser, session, kind: str, count: int) -> bool:
    stored = await get_storage(browser, session, ["testCalls"])
    return ((stored.get("testCalls") or {}).get(kind, 0)) >= count


async def open_page(browser, url: str):
    created = await browser.send("Target.createTarget", {"url": url})
    target_id = created["targetId"]
    session = await browser.attach(target_id)

    async def ready():
        try:
            return await browser.evaluate(
                "document.readyState === 'complete' && location.href.startsWith('http') && Boolean(document.body && document.body.children.length > 0)",
                session,
                await_promise=False,
            )
        except Exception:  # noqa: BLE001
            return None

    await bst.wait_until(ready, timeout=15.0, step=0.2)
    return target_id, session


async def close_page(browser, target_id: str) -> None:
    try:
        await browser.send("Target.closeTarget", {"targetId": target_id})
    except Exception:  # noqa: BLE001
        pass


STATE_SCRIPT = """
(() => {
  const chip = document.getElementById('guardian-chip');
  const img = document.getElementById('pic');
  const video = document.getElementById('vid');
  return {
    chipVisible: Boolean(chip && chip.classList.contains('guardian-chip-visible')),
    chipText: chip ? chip.textContent : '',
    imgMark: img ? (img.getAttribute('data-guardian') || '') : '',
    imgExplicit: img ? img.classList.contains('guardian-explicit') : false,
    imgRetry: img ? (img.dataset.guardianRetry || '') : '',
    videoMark: video ? (video.getAttribute('data-guardian') || '') : '',
    videoPaused: video ? video.paused : null,
    videoReady: video ? video.readyState : null,
    videoWidth: video ? video.videoWidth : null,
    videoEnded: video ? video.ended : null,
  };
})()
"""


async def page_state(browser, session) -> dict:
    return await browser.evaluate(STATE_SCRIPT, session, await_promise=False)


async def wait_for(fn, timeout=10.0, step=0.2):
    deadline = time.time() + timeout
    last = None
    while time.time() < deadline:
        last = await fn()
        if last:
            return last
        await asyncio.sleep(step)
    return last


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
    ext_dir = os.path.join(root, "ext")
    shutil.copytree(os.path.join(out, "extension"), ext_dir)
    instrument_background(ext_dir)

    server = start_server()
    port = server.server_address[1]
    base_url = f"http://127.0.0.1:{port}"
    browser_root = os.path.join(root, "browser")
    os.makedirs(browser_root, exist_ok=True)
    browser = new_browser_direct(browser_root, ext_dir, headless)
    try:
        await browser.connect()
        ext_id, _worker, session = await browser.find_extension(EXTENSION_NAME)
        report["extension_id"] = ext_id
        await bst.wait_rule_state(browser, session, "redirect")

        # 1. Video unavailable response stops sampling and shows the warning.
        await set_settings(browser, session, {"enabled": True, "blockAdult": True, "allowList": []})
        await asyncio.sleep(0.6)
        await worker_set(
            browser,
            session,
            {"aiMode": "model", "__testAiMode": "model", "testCalls": {"classify": 0, "classifyData": 0}, "testDataQueue": []},
        )
        await asyncio.sleep(0.6)
        target, page = await open_page(browser, f"{base_url}/video.html")
        try:
            report["first_page_debug"] = await browser.evaluate(
                "({ href: location.href, title: document.title, html: document.body ? document.body.innerHTML.slice(0, 200) : null })",
                page,
                await_promise=False,
            )
            await wait_for(
                lambda: browser.evaluate(
                    "(() => { const v = document.getElementById('vid'); return Boolean(v && v.readyState >= 2 && !v.paused && v.videoWidth > 0); })()",
                    page,
                    await_promise=False,
                ),
                timeout=10.0,
            )
            report["video_capture_debug"] = await browser.evaluate(
                """(() => {
                  const v = document.getElementById('vid');
                  try {
                    const c = document.createElement('canvas');
                    c.width = 320; c.height = 240;
                    const ctx = c.getContext('2d');
                    ctx.drawImage(v, 0, 0, 320, 240);
                    const data = c.toDataURL('image/jpeg', 0.7);
                    return { ok: true, len: data.length, currentSrc: v.currentSrc, visibility: document.visibilityState };
                  } catch (err) {
                    return { ok: false, error: String(err), currentSrc: v.currentSrc, visibility: document.visibilityState };
                  }
                })()""",
                page,
                await_promise=False,
            )
            await wait_for(
                lambda: calls_at_least(browser, session, "classifyData", 1),
                timeout=12.0,
                step=0.3,
            )
            await asyncio.sleep(3.2)
            calls = await get_storage(browser, session, ["testCalls", "aiMode"])
            state = await page_state(browser, page)
            messages = await bst.worker_eval(browser, session, "globalThis.__testMessages || {}")
            rect = await browser.evaluate(
                "(() => { const v = document.getElementById('vid'); const r = v.getBoundingClientRect(); return { w: r.width, h: r.height, top: r.top, bottom: r.bottom, inner: innerHeight }; })()",
                page,
                await_promise=False,
            )
            report["video_unavailable"] = {
                "calls": calls.get("testCalls"),
                "state": state,
                "aiMode": calls.get("aiMode"),
                "messages": messages,
                "rect": rect,
            }
        finally:
            await close_page(browser, target)
        await worker_set(browser, session, {"__testAiMode": None})

        # 2. Model-free disable/enable and allowlist transitions.
        await set_settings(browser, session, {"enabled": True, "blockAdult": True, "allowList": []})
        await worker_set(
            browser,
            session,
            {"aiMode": "none", "testCalls": {"classify": 0, "classifyData": 0}, "testClassifyQueue": []},
        )
        target, page = await open_page(browser, f"{base_url}/image.html")
        try:
            await asyncio.sleep(0.8)
            initial = await page_state(browser, page)
            await set_settings(browser, session, {"enabled": False})
            await asyncio.sleep(0.5)
            disabled = await page_state(browser, page)
            await set_settings(browser, session, {"enabled": True})
            await asyncio.sleep(0.8)
            enabled = await page_state(browser, page)
            await set_settings(browser, session, {"allowList": ["https://WWW.127.0.0.1./"]})
            await asyncio.sleep(0.8)
            allowed = await page_state(browser, page)
            await set_settings(browser, session, {"allowList": []})
            await asyncio.sleep(0.8)
            unallowed = await page_state(browser, page)
            calls = await get_storage(browser, session, ["testCalls"])
            report["model_free_lifecycle"] = {
                "initial": initial,
                "disabled": disabled,
                "enabled": enabled,
                "allowed": allowed,
                "unallowed": unallowed,
                "calls": calls.get("testCalls"),
            }
        finally:
            await close_page(browser, target)

        # 3. Public-suffix allowlist in the content script.
        await set_settings(browser, session, {"enabled": True, "allowList": ["www.co.uk"]})
        target, page = await open_page(browser, f"http://bad.co.uk:{port}/image.html")
        try:
            await asyncio.sleep(0.8)
            bad = await page_state(browser, page)
        finally:
            await close_page(browser, target)
        target, page = await open_page(browser, f"http://www.co.uk:{port}/image.html")
        try:
            await asyncio.sleep(0.8)
            own = await page_state(browser, page)
        finally:
            await close_page(browser, target)
        report["content_public_suffix"] = {"bad": bad, "own": own}

        # 4. aiMode none -> model -> none.
        await worker_set(browser, session, {"__testAiMode": None})
        await set_settings(browser, session, {"enabled": True, "allowList": []})
        await worker_set(
            browser,
            session,
            {
                "aiMode": "none",
                "testCalls": {"classify": 0, "classifyData": 0},
                "testClassifyQueue": [{"response": {"verdict": "safe", "score": 0}}],
            },
        )
        target, page = await open_page(browser, f"{base_url}/image.html")
        try:
            await asyncio.sleep(0.8)
            none_state = await page_state(browser, page)
            await worker_set(browser, session, {"aiMode": "model"})
            await asyncio.sleep(1.0)
            model_state = await page_state(browser, page)
            model_calls = await get_storage(browser, session, ["testCalls"])
            await worker_set(browser, session, {"aiMode": "none"})
            await asyncio.sleep(0.8)
            none_again = await page_state(browser, page)
            report["ai_mode_transition"] = {
                "none": none_state,
                "model": model_state,
                "none_again": none_again,
                "calls": model_calls.get("testCalls"),
            }
        finally:
            await close_page(browser, target)

        # 5. Invalid verdict string is not treated as safe.
        await worker_set(
            browser,
            session,
            {
                "aiMode": "model",
                "stats": {"scanned": 0, "blocked": 0},
                "testCalls": {"classify": 0, "classifyData": 0},
                "testClassifyQueue": [{"response": {"verdict": "unknown"}}],
            },
        )
        target, page = await open_page(browser, f"{base_url}/image.html")
        try:
            await wait_for(
                lambda: calls_at_least(browser, session, "classify", 1),
                timeout=8.0,
            )
            await asyncio.sleep(0.4)
            state = await page_state(browser, page)
            stored = await get_storage(browser, session, ["stats", "testCalls"])
            report["invalid_verdict"] = {"state": state, "stored": stored}
        finally:
            await close_page(browser, target)

        # 6. In-flight explicit result after disabling protection adds no mark.
        await worker_set(
            browser,
            session,
            {
                "aiMode": "model",
                "testCalls": {"classify": 0, "classifyData": 0},
                "testClassifyQueue": [
                    {"response": {"verdict": "explicit", "score": 0.9}, "delayMs": 1500}
                ],
            },
        )
        target, page = await open_page(browser, f"{base_url}/image.html")
        try:
            await wait_for(
                lambda: calls_at_least(browser, session, "classify", 1),
                timeout=8.0,
            )
            await set_settings(browser, session, {"enabled": False})
            await asyncio.sleep(2.0)
            state = await page_state(browser, page)
            stored = await get_storage(browser, session, ["stats", "testCalls"])
            report["inflight_after_disable"] = {"state": state, "stored": stored}
        finally:
            await close_page(browser, target)
    finally:
        report["server_requests"] = list(server.requests)
        bs.stop(browser)
        server.shutdown()
        server.server_close()


def build_checks(report: dict) -> list[tuple[str, bool, str]]:
    checks = []
    video = report.get("video_unavailable") or {}
    vstate = video.get("state") or {}
    vcalls = (video.get("calls") or {}).get("classifyData", 0)
    checks.append(("video unavailable sends one frame", vcalls == 1, json.dumps(video)))
    checks.append(
        (
            "video unavailable shows AI warning",
            "image and video checks are unavailable" in (vstate.get("chipText") or "").lower()
            and vstate.get("chipVisible") is True,
            json.dumps(video),
        )
    )
    checks.append(("video unavailable adds no mark", not vstate.get("videoMark"), json.dumps(video)))

    life = report.get("model_free_lifecycle") or {}
    checks.append(("model-free warning visible on load", (life.get("initial") or {}).get("chipVisible") is True, json.dumps(life)))
    checks.append(("model-free warning hidden when disabled", (life.get("disabled") or {}).get("chipVisible") is False, json.dumps(life)))
    checks.append(("model-free warning returns after enable", (life.get("enabled") or {}).get("chipVisible") is True, json.dumps(life)))
    checks.append(("normalized allowlist hides warning", (life.get("allowed") or {}).get("chipVisible") is False, json.dumps(life)))
    checks.append(("removing allowlist restores warning", (life.get("unallowed") or {}).get("chipVisible") is True, json.dumps(life)))
    checks.append(("model-free lifecycle sends no scan", (life.get("calls") or {}).get("classify", 0) == 0, json.dumps(life)))

    suffix = report.get("content_public_suffix") or {}
    checks.append(("content www.co.uk allowlist does not allow bad.co.uk", (suffix.get("bad") or {}).get("chipVisible") is True, json.dumps(suffix)))
    checks.append(("content www.co.uk allowlist allows www.co.uk", (suffix.get("own") or {}).get("chipVisible") is False, json.dumps(suffix)))

    mode = report.get("ai_mode_transition") or {}
    checks.append(("none mode shows warning and no scan", (mode.get("none") or {}).get("chipVisible") is True, json.dumps(mode)))
    checks.append(("model mode hides warning and scans", (mode.get("model") or {}).get("chipVisible") is False and (mode.get("calls") or {}).get("classify", 0) == 1, json.dumps(mode)))
    checks.append(("return to none shows warning", (mode.get("none_again") or {}).get("chipVisible") is True, json.dumps(mode)))

    invalid = report.get("invalid_verdict") or {}
    istate = invalid.get("state") or {}
    istored = invalid.get("stored") or {}
    checks.append(
        (
            "invalid verdict is not marked or counted as safe",
            not istate.get("imgMark")
            and istate.get("imgExplicit") is False
            and istate.get("imgRetry") == "1"
            and (istored.get("stats") or {}).get("scanned", 0) == 0,
            json.dumps(invalid),
        )
    )

    inflight = report.get("inflight_after_disable") or {}
    fstate = inflight.get("state") or {}
    fstored = inflight.get("stored") or {}
    checks.append(
        (
            "in-flight explicit result after disable adds no mark",
            not fstate.get("imgMark")
            and fstate.get("imgExplicit") is False
            and (fstored.get("stats") or {}).get("blocked", 0) == 0,
            json.dumps(inflight),
        )
    )
    return checks


async def main_async(report: dict, root: str, headless: bool) -> None:
    await run_checks(report, root, headless)


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", default="")
    args = parser.parse_args()
    report: dict = {}
    root = tempfile.mkdtemp(prefix="pornguard-content-edge-")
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
