"""Phase 2D real-Edge acceptance: AI Protection dashboard, runtime status,
activity statistics, diagnostics privacy, model-free and model-backed builds.

Run from the guardian folder:
    python tools/browser_ai_acceptance_test.py --out tools/browser_ai_acceptance_report.json
"""

import argparse
import asyncio
import base64
import json
import os
import shutil
import struct
import subprocess
import sys
import tempfile
import threading
import time
import zlib
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

HERE = os.path.dirname(os.path.abspath(__file__))
BASE = os.path.dirname(HERE)
SOURCE_EXT = os.path.join(BASE, "extension")
EVIDENCE = os.path.join(BASE, "evidence", "phase2d")
EXTENSION_FREE = "PornGuard AI - Model-Free Dev"
EXTENSION_FULL = "PornGuard AI - Content Blocker"
sys.path.insert(0, HERE)

import browser_smoke as bs  # noqa: E402
bs.set_browser("edge")
bs.edge_path = bs.browser_path
import browser_status_test as bst  # noqa: E402
import browser_website_acceptance_test as w  # noqa: E402


def png_solid(width, height, rgb):
    raw = b"".join(b"\x00" + bytes(rgb) * width for _ in range(height))

    def chunk(tag, data):
        return struct.pack(">I", len(data)) + tag + data + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)

    return (
        b"\x89PNG\r\n\x1a\n"
        + chunk(b"IHDR", struct.pack(">IIBBBBB", width, height, 8, 2, 0, 0, 0))
        + chunk(b"IDAT", zlib.compress(raw))
        + chunk(b"IEND", b"")
    )


SAFE_PNG = png_solid(96, 96, (40, 180, 90))
CLIP_PATH = ""


class FixtureState:
    port = 0
    cross_port = 0


class Handler(BaseHTTPRequestHandler):
    def log_message(self, fmt, *args):
        return

    def _send(self, code, ctype, body):
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        path = self.path.split("?", 1)[0]
        p = FixtureState.port
        if path in ("/safe.png", "/safe2.png"):
            return self._send(200, "image/png", SAFE_PNG)
        if path == "/bad.png":
            return self._send(200, "image/png", b"this is not an image file at all")
        if path == "/clip.webm":
            with open(CLIP_PATH, "rb") as fh:
                return self._send(200, "video/webm", fh.read())
        if path == "/index.html":
            html = f"""<!doctype html><meta charset=utf-8><title>Fixture images</title>
<body style="margin:0;padding:10px">
<img id="a" src="http://fixture.test:{p}/safe.png" width="160" height="160">
<img id="b" src="http://fixture.test:{p}/safe2.png" width="160" height="160">
</body>"""
            return self._send(200, "text/html; charset=utf-8", html.encode())
        if path == "/good.html":
            html = f"""<!doctype html><meta charset=utf-8><title>Good image fixture</title>
<body style="margin:0;padding:10px">
<img id="good" src="http://fixture.test:{p}/safe.png?good=1" width="160" height="160">
</body>"""
            return self._send(200, "text/html; charset=utf-8", html.encode())
        if path == "/mixed.html":
            html = f"""<!doctype html><meta charset=utf-8><title>Mixed image fixture</title>
<body style="margin:0;padding:10px">
<img id="good" src="http://fixture.test:{p}/safe.png?mixed=1" width="160" height="160">
<img id="bad" src="http://fixture.test:{p}/bad.png" width="160" height="160">
</body>"""
            return self._send(200, "text/html; charset=utf-8", html.encode())
        if path == "/video.html":
            html = f"""<!doctype html><meta charset=utf-8><title>Same-origin video fixture</title>
<body style="margin:0;padding:10px">
<video id="v" src="http://fixture.test:{p}/clip.webm" width="240" height="180" muted autoplay loop playsinline></video>
<script>const v=document.getElementById('v'); v.muted=true; v.play().catch(()=>{{}});</script>
</body>"""
            return self._send(200, "text/html; charset=utf-8", html.encode())
        if path == "/cross.html":
            html = f"""<!doctype html><meta charset=utf-8><title>Cross-origin video fixture</title>
<body style="margin:0;padding:10px">
<video id="v" src="http://127.0.0.1:{FixtureState.cross_port}/clip.webm" width="240" height="180" muted autoplay loop playsinline></video>
<script>const v=document.getElementById('v'); v.muted=true; v.play().catch(()=>{{}});</script>
</body>"""
            return self._send(200, "text/html; charset=utf-8", html.encode())
        return self._send(200, "text/html; charset=utf-8", b"<!doctype html><meta charset=utf-8><title>Fixture</title><body><p>ok</p></body>")


def start_fixture_servers():
    s2 = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
    FixtureState.cross_port = s2.server_address[1]
    threading.Thread(target=s2.serve_forever, daemon=True).start()
    s1 = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
    FixtureState.port = s1.server_address[1]
    threading.Thread(target=s1.serve_forever, daemon=True).start()
    return s1, s2


def launch_ai_browser(profile_dir, ext_dir, headless, log_path):
    port = bs.free_port()
    os.makedirs(profile_dir, exist_ok=True)
    args = [
        bs.edge_path(),
        f"--user-data-dir={profile_dir}",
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
        "--autoplay-policy=no-user-gesture-required",
        "--window-size=1280,900",
        "about:blank",
    ]
    if headless:
        args.insert(1, "--headless=new")
    out = open(log_path, "w", encoding="utf-8")
    proc = subprocess.Popen(args, stdout=out, stderr=subprocess.STDOUT)
    return bs.Browser(proc, port, ext_dir=ext_dir)


def add_flags(ext_dir):
    manifest_path = os.path.join(ext_dir, "manifest.json")
    with open(manifest_path, encoding="utf-8") as fh:
        manifest = json.load(fh)
    if "declarativeNetRequestFeedback" not in manifest["permissions"]:
        manifest["permissions"].append("declarativeNetRequestFeedback")
    with open(manifest_path, "w", encoding="utf-8", newline="\n") as fh:
        json.dump(manifest, fh, indent=2)
        fh.write("\n")
    bg_path = os.path.join(ext_dir, "background.js")
    with open(bg_path, encoding="utf-8") as fh:
        text = fh.read()
    target = "async function writeRules(rules) {\n  const existing = await chrome.declarativeNetRequest.getDynamicRules();"
    if target not in text:
        raise RuntimeError("background.js writeRules hook target was not found")
    text = text.replace(
        target,
        "async function writeRules(rules) {\n"
        "  if (globalThis.__testFailRules) throw new Error(\"test forced rule update failure\");\n"
        "  const existing = await chrome.declarativeNetRequest.getDynamicRules();",
        1,
    )
    with open(bg_path, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(text)


def build_model_free_test_copy(root):
    ext_dir = w.build_test_copy(root)
    return ext_dir


def build_model_backed_copy(root):
    ext_dir = os.path.join(root, "ext-model-backed")
    shutil.copytree(SOURCE_EXT, ext_dir, ignore=shutil.ignore_patterns("__pycache__", "*.map", "*.part"))
    add_flags(ext_dir)
    return ext_dir


async def connect_ai(report, root, ext_dir, profile_dir, headless, log_name, extension_name):
    browser = launch_ai_browser(profile_dir, ext_dir, headless, os.path.join(root, log_name))
    await browser.connect()
    ext_id, _worker, session = await browser.find_extension(extension_name)
    report["extension_id"] = ext_id
    await bst.wait_rule_state(browser, session, "redirect", timeout=25.0)
    return browser, ext_id, session


async def shot(browser, session, name):
    os.makedirs(EVIDENCE, exist_ok=True)
    try:
        res = await browser.send("Page.captureScreenshot", {"format": "png"}, session=session)
        path = os.path.join(EVIDENCE, name)
        with open(path, "wb") as fh:
            fh.write(base64.b64decode(res["data"]))
        return os.path.relpath(path, BASE).replace("\\", "/")
    except Exception as exc:  # noqa: BLE001
        return f"capture failed: {exc}"


async def go_section(browser, session, name):
    await browser.evaluate(
        f"document.querySelector('nav button[data-section={json.dumps(name)}]').click()",
        session, await_promise=False,
    )

    async def shown():
        try:
            return await browser.evaluate(
                f"!document.getElementById('section-{name}').classList.contains('hidden')",
                session, await_promise=False,
            )
        except Exception:
            return None

    return await bst.wait_until(shown, timeout=8.0, step=0.15)


async def text_of(browser, session, element_id):
    return await browser.evaluate(
        f"(document.getElementById({json.dumps(element_id)})?.textContent || '')",
        session, await_promise=False,
    )


async def wait_text(browser, session, element_id, predicate, timeout=15.0):
    async def check():
        try:
            text = await text_of(browser, session, element_id)
            return text if predicate(text) else None
        except Exception:
            return None

    return await bst.wait_until(check, timeout=timeout, step=0.25)


async def storage_get(browser, session, key):
    return await browser.evaluate(
        f"chrome.storage.local.get({json.dumps(key)}).then((r) => r[{json.dumps(key)}])",
        session,
    )


async def wait_activity(browser, session, predicate, timeout=20.0):
    async def check():
        try:
            act = await storage_get(browser, session, "activity")
            if isinstance(act, dict) and predicate(act):
                return act
            return None
        except Exception:
            return None

    return await bst.wait_until(check, timeout=timeout, step=0.3)


async def table_text(browser, session, element_id):
    return await browser.evaluate(
        f"Array.from(document.querySelectorAll('#{element_id} tr')).map(tr => Array.from(tr.children).map(c => c.textContent.trim()).join(' '))",
        session, await_promise=False,
    )


async def wait_ui_table(browser, session, element_id, needle, timeout=15.0):
    async def check():
        try:
            rows = await table_text(browser, session, element_id)
            return rows if any(needle in r for r in rows) else None
        except Exception:
            return None

    return await bst.wait_until(check, timeout=timeout, step=0.3)


async def cross_block_check(browser, port, host="hqporner.com"):
    tid, sess = await w.open_page(browser, f"http://{host}:{port}/")
    try:
        async def outcome():
            try:
                loc = await browser.evaluate("location.href", sess, await_promise=False)
                return loc if loc and loc != "about:blank" else None
            except Exception:
                return None

        loc = await bst.wait_until(outcome, timeout=8.0, step=0.25)
        return loc or ""
    finally:
        await w.close_page(browser, tid)


async def run_model_free(report, root, headless, checks):
    ext_dir = build_model_free_test_copy(root)
    profile = os.path.join(root, "profile-free")
    browser, ext_id, worker = await connect_ai(report, root, ext_dir, profile, headless, "edge-ai-free-1.log", EXTENSION_FREE)
    evidence = report.setdefault("evidence", {})

    def rec(name, ok, extra=""):
        checks.append((name, bool(ok), str(extra)[:300]))
        print(("PASS " if ok else "FAIL ") + name + (f" :: {extra}" if extra and not ok else ""))

    try:
        dtid, dsess = await w.open_dashboard(browser, ext_id)
        await asyncio.sleep(0.8)

        # --- seven sections ---
        nav = await browser.evaluate(
            "Array.from(document.querySelectorAll('nav button[data-section]')).map(b => b.dataset.section)",
            dsess, await_promise=False,
        )
        expected = ["overview", "websites", "keywords", "shorts", "ai", "activity", "settings"]
        rec("dashboard has all seven sections in order", nav == expected, str(nav))
        ok_all = True
        for name in expected:
            shown = await go_section(browser, dsess, name)
            visible = await browser.evaluate(
                "Array.from(document.querySelectorAll('main section')).filter(s => !s.classList.contains('hidden')).map(s => s.id)",
                dsess, await_promise=False,
            )
            if not shown or visible != [f"section-{name}"]:
                ok_all = False
        rec("each sidebar button shows only its section", ok_all)
        body_text = await browser.evaluate("document.body.textContent", dsess, await_promise=False)
        for phrase in ["Some sections are still being migrated", "No changes in this phase", "Diagnostics are available on the legacy settings page", "General settings are on the legacy settings page"]:
            rec(f"placeholder text removed: {phrase}", phrase not in body_text)
        rec("accuracy is explicitly NOT MEASURED", "Accuracy: NOT MEASURED" in body_text)

        # --- overview model-free ---
        await go_section(browser, dsess, "overview")
        ov_ai = await wait_text(browser, dsess, "ovAiText", lambda t: "Model-free" in t and "Unavailable" in t, 8)
        rec("overview shows model-free build and Unavailable runtime", bool(ov_ai), ov_ai)
        ov_status = await wait_text(browser, dsess, "ovStatusText", lambda t: "AI image detection is unavailable" in t, 8)
        rec("overview protection state matches model-free limitation", bool(ov_status), ov_status)
        ov_kw = await wait_text(browser, dsess, "ovKeywordsText", lambda t: "Custom keywords:" in t, 5)
        rec("overview shows keyword count", bool(ov_kw), ov_kw)
        evidence["overview_model_free"] = await shot(browser, dsess, "overview-model-free.png")

        # --- AI section model-free ---
        await go_section(browser, dsess, "ai")
        build_txt = await wait_text(browser, dsess, "aiBuildType", lambda t: "model-free" in t, 10)
        state_txt = await wait_text(browser, dsess, "aiRuntimeState", lambda t: "Unavailable" in t, 10)
        rec("AI section separates build type: model-free", bool(build_txt), build_txt)
        rec("AI section runtime state: Unavailable", bool(state_txt), state_txt)
        reason = await text_of(browser, dsess, "aiRuntimeReason")
        rec("AI section explains model-not-bundled", "does not include the AI model" in reason, reason)
        cap_rows = await wait_ui_table(browser, dsess, "aiCapabilities", "Website filtering", 8)
        cap_map = {}
        for row in cap_rows or []:
            for label in ["Website filtering", "URL keyword blocking", "Page-title and visible-text matching", "Image scanning", "Video poster scanning", "Video frame sampling"]:
                if row.startswith(label):
                    cap_map[label] = row
        rec("capability rows list six capabilities", len(cap_map) == 6, str(cap_rows))
        rec("model-free website filtering available", "Available" in cap_map.get("Website filtering", "") and "Unavailable" not in cap_map.get("Website filtering", ""), cap_map.get("Website filtering", ""))
        rec("model-free URL keyword blocking available", "Available" in cap_map.get("URL keyword blocking", "") and "Unavailable" not in cap_map.get("URL keyword blocking", ""), cap_map.get("URL keyword blocking", ""))
        rec("model-free page title/text matching available", "Available" in cap_map.get("Page-title and visible-text matching", "") and "Unavailable" not in cap_map.get("Page-title and visible-text matching", ""), cap_map.get("Page-title and visible-text matching", ""))
        for label in ["Image scanning", "Video poster scanning", "Video frame sampling"]:
            rec(f"model-free {label} unavailable", "Unavailable" in cap_map.get(label, ""), cap_map.get(label, ""))
        rt_rows = await wait_ui_table(browser, dsess, "aiRuntimeTable", "ONNX execution provider", 8) or []
        rt_text = " | ".join(rt_rows)
        rec("model-free provider is None", "None (model-free build)" in rt_text, rt_text)
        rec("runtime table has no invented latency", "No data yet" in rt_text, rt_text)
        accuracy = await text_of(browser, dsess, "aiAccuracy")
        rec("accuracy marked NOT MEASURED", "NOT MEASURED" in accuracy, accuracy)
        evidence["ai_model_free"] = await shot(browser, dsess, "ai-model-free.png")
        await browser.evaluate("document.getElementById('aiWarmUp').click()", dsess, await_promise=False)
        await asyncio.sleep(1.2)
        state_after = await text_of(browser, dsess, "aiRuntimeState")
        msg_after = await text_of(browser, dsess, "aiStatusMsg")
        rec("warm-up in model-free build stays Unavailable", "Unavailable" in state_after and "ready" not in state_after.lower(), f"{state_after} / {msg_after}")

        # --- General settings ---
        await go_section(browser, dsess, "settings")

        async def wait_setting(pred, timeout=10.0):
            async def check():
                try:
                    s = await storage_get(browser, dsess, "settings")
                    return s if isinstance(s, dict) and pred(s) else None
                except Exception:
                    return None

            return await bst.wait_until(check, timeout=timeout, step=0.25)

        await bst.wait_until(
            lambda: browser.evaluate("document.getElementById('setEnabled').checked === true", dsess, await_promise=False),
            timeout=8.0, step=0.2,
        )
        rec("settings section loads saved values", await browser.evaluate(
            "document.getElementById('setEnabled').checked === true && document.getElementById('setBlockAdult').checked === true && document.getElementById('setSensitivity').value === 'medium' && document.getElementById('setMode').value === 'blur'",
            dsess, await_promise=False,
        ))

        # enabled switch -> real website blocking engine
        port = FixtureState.port
        before_loc = await cross_block_check(browser, port)
        rec("adult site is blocked while protection is on", "blocked.html" in before_loc or "chrome-extension://" in before_loc, before_loc)
        async def wait_rule_mode(wanted, timeout=12.0):
            async def check():
                try:
                    got = await browser.evaluate(
                        "chrome.storage.local.get({ ruleMode: '' }).then(r => r.ruleMode)", dsess)
                    return got == wanted
                except Exception:
                    return None

            return await bst.wait_until(check, timeout=timeout, step=0.2)

        await browser.evaluate("document.getElementById('setEnabled').click()", dsess, await_promise=False)
        saved = await wait_setting(lambda s: s.get("enabled") is False)
        rec("protection master switch saves enabled=false", bool(saved))
        rec("protection off clears network rules in engine", bool(await wait_rule_mode("off")))
        off_loc = await cross_block_check(browser, port)
        rec("protection master switch off stops website blocking in engine", "chrome-extension://" not in off_loc and "hqporner.com" in off_loc, off_loc)
        await browser.evaluate("document.getElementById('setEnabled').click()", dsess, await_promise=False)
        saved = await wait_setting(lambda s: s.get("enabled") is True)
        rec("protection master switch saves enabled=true", bool(saved))
        rec("protection on restores network rules in engine", bool(await wait_rule_mode("redirect")))
        on_loc = await cross_block_check(browser, port)
        rec("protection master switch on restores website blocking", "chrome-extension://" in on_loc, on_loc)

        # blockAdult switch -> adult-site rules in engine
        await browser.evaluate("document.getElementById('setBlockAdult').click()", dsess, await_promise=False)
        saved = await wait_setting(lambda s: s.get("blockAdult") is False)
        rec("blockAdult switch saves false", bool(saved))
        await asyncio.sleep(1.0)
        no_adult_loc = await cross_block_check(browser, port)
        rec("blockAdult off stops adult-site rule in engine", "chrome-extension://" not in no_adult_loc and "hqporner.com" in no_adult_loc, no_adult_loc)
        await browser.evaluate("document.getElementById('setBlockAdult').click()", dsess, await_promise=False)
        await wait_setting(lambda s: s.get("blockAdult") is True)
        await asyncio.sleep(1.0)
        adult_loc = await cross_block_check(browser, port)
        rec("blockAdult on restores adult-site blocking", "chrome-extension://" in adult_loc, adult_loc)

        # other switches persist and request rule refresh
        for element_id, key, value in [
            ("setSafeSearch", "safeSearch", False),
            ("setQuotes", "quotes", False),
            ("setReveal", "revealSuggestive", False),
        ]:
            await browser.evaluate(f"document.getElementById('{element_id}').click()", dsess, await_promise=False)
            ok = await wait_setting(lambda s, k=key: s.get(k) is False)
            rec(f"switch {element_id} saves {key}=false", bool(ok))
            await browser.evaluate(f"document.getElementById('{element_id}').click()", dsess, await_promise=False)
            ok = await wait_setting(lambda s, k=key: s.get(k) is True)
            rec(f"switch {element_id} saves {key}=true again", bool(ok))
        await browser.evaluate(
            "(() => { const s = document.getElementById('setSensitivity'); s.value = 'high'; s.dispatchEvent(new Event('change')); "
            "const m = document.getElementById('setMode'); m.value = 'hide'; m.dispatchEvent(new Event('change')); })()",
            dsess, await_promise=False,
        )
        saved = await wait_setting(lambda s: s.get("sensitivity") == "high" and s.get("mode") == "hide")
        rec("sensitivity and block style selects save", bool(saved))
        await browser.evaluate(
            "(() => { const s = document.getElementById('setSensitivity'); s.value = 'medium'; s.dispatchEvent(new Event('change')); "
            "const m = document.getElementById('setMode'); m.value = 'blur'; m.dispatchEvent(new Event('change')); })()",
            dsess, await_promise=False,
        )
        await wait_setting(lambda s: s.get("sensitivity") == "medium" and s.get("mode") == "blur")
        evidence["settings"] = await shot(browser, dsess, "settings.png")
        await w.close_page(browser, dtid)

        # --- model-free activity: items not scanned, never clean ---
        ftid, fsess = await w.open_page(browser, f"http://fixture.test:{FixtureState.port}/index.html")
        # Read activity through an extension page (the previous dashboard target was closed).
        dtid, dsess = await w.open_dashboard(browser, ext_id)
        act = await wait_activity(browser, dsess, lambda a: a.get("notScanned", 0) >= 2, timeout=15.0)
        rec("model-free page reports media as not scanned", bool(act) and act.get("notScanned", 0) >= 2, str(act))
        if act:
            rec("not scanned is never counted as clean image", act.get("imagesScanned", 0) == 0, str(act))
            rec("not scanned is not counted as failed inference", act.get("failedInference", 0) == 0, str(act))
        await go_section(browser, dsess, "activity")
        rows = await wait_ui_table(browser, dsess, "activityTable", "Items not scanned", 8) or []
        row_map = {r.split(" ", 1)[0]: r for r in rows}
        not_scanned_row = next((r for r in rows if r.startswith("Items not scanned")), "")
        rec("activity table shows Items not scanned at least 2", "Items not scanned 2" in not_scanned_row or "Items not scanned 3" in not_scanned_row or (not_scanned_row and int(not_scanned_row.split()[3]) >= 2), not_scanned_row)
        scanned_row = next((r for r in rows if r.startswith("Successfully scanned images")), "")
        rec("activity table shows zero scanned images in model-free", "Successfully scanned images 0" in scanned_row, scanned_row)
        definitions_ok = len(rows) >= 9 and all(len(r) > 30 for r in rows)
        rec("activity table includes labels and definitions", definitions_ok, str(len(rows)))
        unit_text = await text_of(browser, dsess, "activityUnit")
        rec("activity unit says scan attempts, not unique media", "scan attempts" in unit_text and "not unique media items" in unit_text, unit_text)
        avg_row = next((r for r in rows if r.startswith("Average inference latency")), "")
        rec("average latency has no data yet", "No data" in avg_row, avg_row)
        evidence["activity_model_free"] = await shot(browser, dsess, "activity-model-free.png")

        # --- privacy-safe diagnostic export with sentinels ---
        sentinels = ["PRIVATE_SITE_SENTINEL.test", "PRIVATE_KEYWORD_SENTINEL", "PRIVATE_MESSAGE_SENTINEL", "https://PRIVATE_REDIRECT_SENTINEL.test/x"]
        await browser.evaluate(
            """(async () => {
              const got = await chrome.storage.local.get('settings');
              const s = got.settings || {};
              s.customBlock = [{ id: 'p1', hostname: 'PRIVATE_SITE_SENTINEL.test', enabled: true, includeSubdomains: true, createdAt: 1 }];
              s.customKeywords = [{ id: 'k1', text: 'PRIVATE_KEYWORD_SENTINEL', enabled: true, scopes: ['url','title','visible_text'], matchMode: 'exact_phrase' }];
              s.customMessage = 'PRIVATE_MESSAGE_SENTINEL';
              s.redirectUrl = 'https://PRIVATE_REDIRECT_SENTINEL.test/x';
              await chrome.storage.local.set({ settings: s });
            })()""",
            dsess,
        )
        await browser.evaluate("document.getElementById('diagnosticBuild').click()", dsess, await_promise=False)
        preview = await wait_text(browser, dsess, "diagnosticPreview", lambda t: "generatedAt" in t, 10)
        rec("diagnostic preview generated", bool(preview), str(preview)[:80])
        diag_ok = bool(preview)
        try:
            diag = json.loads(preview) if preview else {}
        except Exception:
            diag = {}
        rec("diagnostic buildType is model-free", diag.get("buildType") == "model-free", diag.get("buildType"))
        rec("diagnostic runtimeState is unavailable", diag.get("runtimeState") == "unavailable", diag.get("runtimeState"))
        rec("diagnostic capabilities encode model-free limits", diag.get("capabilities", {}).get("websiteFiltering") is True and diag.get("capabilities", {}).get("imageScanning") is False, str(diag.get("capabilities")))
        rec("diagnostic activity counts not scanned", diag.get("activity", {}).get("notScanned", 0) >= 2, str(diag.get("activity")))
        rec("diagnostic accuracy NOT MEASURED", diag.get("activity", {}).get("accuracy") == "NOT MEASURED")
        for s in sentinels:
            rec(f"diagnostic contains no sentinel: {s}", s not in preview)
        act_raw = await storage_get(browser, dsess, "activity")
        rec("stored activity has no private strings", all(s not in json.dumps(act_raw) for s in sentinels) and "PRIVATE" not in json.dumps(act_raw), str(act_raw)[:100])
        allowed_keys = {"version", "since", "updatedAt", "unit", "imagesScanned", "imagesFlagged", "videoFramesScanned", "videoFramesFlagged", "failedInference", "failureCodes", "unavailableCaptures", "notScanned", "unavailableBuild", "queueFailures", "timeouts", "latencyCount", "latencyTotalMs", "latencyMaxMs", "latencyLastMs"}
        rec("stored activity contains counters and timestamps only", set(act_raw.keys()).issubset(allowed_keys) if isinstance(act_raw, dict) else False, str(list(act_raw.keys()) if isinstance(act_raw, dict) else act_raw))
        import re
        _fc = act_raw.get("failureCodes", {}) if isinstance(act_raw, dict) else {}
        rec("failureCodes contains only normalized error categories", isinstance(_fc, dict) and all(re.fullmatch(r"[a-z0-9-]{1,40}", str(k)) for k in _fc.keys()), str(list(_fc.keys())))
        await w.close_page(browser, ftid)
    except Exception as exc:  # noqa: BLE001
        rec("model-free flow completed without exception", False, repr(exc))
    finally:
        try:
            await w.close_page(browser, dtid)
        except Exception:
            pass

    # --- restart persistence then reset ---
    browser2 = None
    try:
        bs.stop(browser)
    except Exception:
        pass
    try:
        browser2, ext_id2, worker2 = await connect_ai(report, root, ext_dir, profile, headless, "edge-ai-free-2.log", EXTENSION_FREE)
        try:
            dtid2, dsess2 = await w.open_dashboard(browser2, ext_id2)
            await go_section(browser2, dsess2, "activity")
            act2 = await wait_activity(browser2, dsess2, lambda a: a.get("notScanned", 0) >= 2, timeout=8.0)
            rec("activity counters survive browser restart", bool(act2) and act2.get("notScanned", 0) >= 2, str(act2))
            rows2 = await wait_ui_table(browser2, dsess2, "activityTable", "Items not scanned", 8) or []
            rec("dashboard after restart still shows not scanned", any(r.startswith("Items not scanned") and " 0 " not in r for r in rows2), str(rows2[:2]))
            await browser2.evaluate("document.getElementById('activityReset').click()", dsess2, await_promise=False)
            reset = await wait_activity(browser2, dsess2, lambda a: all(a.get(k, 0) == 0 for k in ["imagesScanned", "notScanned", "failedInference", "unavailableBuild", "unavailableCaptures"]), timeout=8.0)
            rec("activity reset clears counters", bool(reset), str(reset)[:120])
            await asyncio.sleep(0.5)
            rows3 = await table_text(browser2, dsess2, "activityTable")
            rec("activity reset refreshes dashboard", any(r.startswith("Items not scanned 0") for r in rows3), str(rows3[:3]))
            status3 = await text_of(browser2, dsess2, "activityStatus")
            rec("activity reset status shown", "reset" in status3.lower(), status3)
        finally:
            if browser2:
                bs.stop(browser2)
    except Exception as exc:  # noqa: BLE001
        rec("model-free restart flow completed without exception", False, repr(exc))


async def run_model_backed(report, root, headless, checks):
    ext_dir = build_model_backed_copy(root)
    profile = os.path.join(root, "profile-backed")
    browser, ext_id, worker = await connect_ai(report, root, ext_dir, profile, headless, "edge-ai-backed.log", EXTENSION_FULL)
    evidence = report.setdefault("evidence", {})
    dtid = None

    def rec(name, ok, extra=""):
        checks.append((name, bool(ok), str(extra)[:300]))
        print(("PASS " if ok else "FAIL ") + name + (f" :: {extra}" if extra and not ok else ""))

    try:
        dtid, dsess = await w.open_dashboard(browser, ext_id)
        await go_section(browser, dsess, "ai")
        build_txt = await wait_text(browser, dsess, "aiBuildType", lambda t: "model-backed" in t, 10)
        rec("model-backed package reports build type model-backed", bool(build_txt), build_txt)
        # Auto warm-up starts when AI section opens or button click starts it.
        ready_txt = await wait_text(browser, dsess, "aiRuntimeState", lambda t: "Ready" in t, timeout=75.0)
        if not ready_txt:
            await browser.evaluate("document.getElementById('aiWarmUp').click()", dsess, await_promise=False)
            ready_txt = await wait_text(browser, dsess, "aiRuntimeState", lambda t: "Ready" in t, timeout=75.0)
        rec("model-backed runtime becomes Ready", bool(ready_txt), ready_txt)
        await asyncio.sleep(0.8)
        engine_json = await browser.evaluate(
            "chrome.runtime.sendMessage({ type: 'engineStatus' }).then(s => JSON.stringify(s))",
            dsess,
        )
        try:
            engine_status = json.loads(engine_json) if isinstance(engine_json, str) else (engine_json or {})
        except Exception:
            engine_status = {}
        runtime = engine_status.get("runtime") if isinstance(engine_status, dict) else None
        report["engine_runtime"] = runtime
        rec("engine reports ready and wasm provider", bool(engine_status.get("ready")) and isinstance(runtime, dict) and runtime.get("executionProvider") == "wasm", str(engine_status)[:250])
        init = (runtime or {}).get("initialization") or {}
        rec("model initialization succeeded with measured time", init.get("outcome") == "success" and isinstance(init.get("ms"), (int, float)), str(init))
        rt_rows = await wait_ui_table(browser, dsess, "aiRuntimeTable", "ONNX execution provider", 10) or []
        rt_text = " | ".join(rt_rows)
        rec("runtime table shows wasm provider", "wasm" in rt_text, rt_text)
        rec("runtime table shows initialization success", "success" in rt_text, rt_text)
        cap_rows = await wait_ui_table(browser, dsess, "aiCapabilities", "Image scanning", 8) or []
        image_row = next((r for r in cap_rows if r.startswith("Image scanning")), "")
        recc = all("Unavailable" not in r and "Available" in r for r in cap_rows)
        rec("all capabilities available when model ready and rules work", recc and len(cap_rows) == 6, str(cap_rows))
        rec("accuracy still NOT MEASURED", "NOT MEASURED" in await text_of(browser, dsess, "aiAccuracy"))
        evidence["ai_model_backed_ready"] = await shot(browser, dsess, "ai-model-backed-ready.png")

        # --- image scanning: one safe image ---
        tid1, s1 = await w.open_page(browser, f"http://fixture.test:{FixtureState.port}/good.html")
        act = await wait_activity(browser, dsess, lambda a: a.get("imagesScanned", 0) >= 1, timeout=25.0)
        rec("model-backed image scan returns a verdict and is counted", bool(act) and act.get("imagesScanned", 0) >= 1, str(act))
        if act:
            rec("safe image is not flagged", act.get("imagesFlagged", 0) == 0, str(act))
            rec("latency recorded for valid scan", act.get("latencyCount", 0) >= 1 and act.get("latencyTotalMs", 0) > 0, str(act))
        await w.close_page(browser, tid1)
        await go_section(browser, dsess, "activity")
        rows = await wait_ui_table(browser, dsess, "activityTable", "Successfully scanned images", 8) or []
        scanned_row = next((r for r in rows if r.startswith("Successfully scanned images")), "")
        rec("activity table shows scanned image count", scanned_row and not scanned_row.startswith("Successfully scanned images 0 "), scanned_row)
        avg_row = next((r for r in rows if r.startswith("Average inference latency")), "")
        rec("activity table shows measured average latency", "ms" in avg_row and "No data" not in avg_row, avg_row)
        rate_row = next((r for r in rows if r.startswith("Successful scan rate")), "")
        rec("successful scan rate is shown as rate, not accuracy", "%" in rate_row and "accuracy" not in rate_row.split("Successful scan rate", 1)[1].split("Successful valid", 1)[0].lower(), rate_row)

        # --- failed inference: corrupt image must not count as clean ---
        before = await storage_get(browser, dsess, "activity")
        tid2, s2 = await w.open_page(browser, f"http://fixture.test:{FixtureState.port}/mixed.html")
        failed = await wait_activity(
            browser,
            dsess,
            lambda a: a.get("failedInference", 0) >= before.get("failedInference", 0) + 1,
            timeout=25.0,
        )
        rec("failed inference is counted separately", bool(failed), str(failed))
        if failed:
            rec("failed inference still leaves scanned count only for valid images", failed.get("imagesScanned", 0) >= before.get("imagesScanned", 0) + 1, f"{before.get('imagesScanned')} -> {failed.get('imagesScanned')}")
            rate = round((failed.get("imagesScanned", 0) / max(1, failed.get("imagesScanned", 0) + failed.get("failedInference", 0))) * 1000) / 10
            rec("successful scan rate drops below 100 after failure", rate < 100, str(rate))
        await w.close_page(browser, tid2)

        # --- video frame scanning: same-origin playing video ---
        before = await storage_get(browser, dsess, "activity")
        tid3, s3 = await w.open_page(browser, f"http://fixture.test:{FixtureState.port}/video.html")
        vid = await wait_activity(
            browser,
            dsess,
            lambda a: a.get("videoFramesScanned", 0) >= before.get("videoFramesScanned", 0) + 1,
            timeout=25.0,
        )
        rec("same-origin video frame captured, scanned and counted separately", bool(vid), str(vid))
        if vid:
            rec("video frames are not added to image totals", vid.get("imagesScanned", 0) == before.get("imagesScanned", 0), f"images {before.get('imagesScanned')} -> {vid.get('imagesScanned')}")
        await w.close_page(browser, tid3)

        # --- cross-origin video capture unavailable ---
        before = await storage_get(browser, dsess, "activity")
        tid4, s4 = await w.open_page(browser, f"http://fixture.test:{FixtureState.port}/cross.html")
        unavailable = await wait_activity(
            browser,
            dsess,
            lambda a: a.get("unavailableCaptures", 0) >= before.get("unavailableCaptures", 0) + 1,
            timeout=22.0,
        )
        rec("cross-origin video capture is counted as unavailable", bool(unavailable), str(unavailable)[:200])
        if unavailable:
            rec("unavailable capture never counted as scanned or clean", unavailable.get("videoFramesScanned", 0) == before.get("videoFramesScanned", 0), f"{before.get('videoFramesScanned')} -> {unavailable.get('videoFramesScanned')}")
        await w.close_page(browser, tid4)

        # --- activity dashboard, diagnostics, reset ---
        await go_section(browser, dsess, "activity")
        rows = await wait_ui_table(browser, dsess, "activityTable", "Unavailable captures", 8) or []
        row_text = " | ".join(rows)
        rec("activity dashboard shows unavailable captures at least 1", "Unavailable captures 1" in row_text or any(r.startswith("Unavailable captures") and not r.startswith("Unavailable captures 0") for r in rows), row_text)
        rec("activity dashboard shows failed inference at least 1", any(r.startswith("Failed inference attempts") and not r.startswith("Failed inference attempts 0") for r in rows), row_text)
        rec("activity dashboard shows video frames scanned", any(r.startswith("Successfully captured and scanned video frames") and not r.startswith("Successfully captured and scanned video frames 0") for r in rows), row_text)
        evidence["activity_model_backed"] = await shot(browser, dsess, "activity-model-backed.png")
        await browser.evaluate("document.getElementById('diagnosticBuild').click()", dsess, await_promise=False)
        preview = await wait_text(browser, dsess, "diagnosticPreview", lambda t: "generatedAt" in t, 10)
        try:
            diag = json.loads(preview) if preview else {}
        except Exception:
            diag = {}
        rec("model-backed diagnostic generated", bool(preview), str(preview)[:80])
        rec("diagnostic buildType model-backed", diag.get("buildType") == "model-backed", diag.get("buildType"))
        rec("diagnostic capabilities include image scanning", diag.get("capabilities", {}).get("imageScanning") is True, str(diag.get("capabilities")))
        er = diag.get("engineRuntime") or {}
        rec("diagnostic runtime reports wasm and init success", er.get("executionProvider") == "wasm" and er.get("initializationOutcome") == "success" and isinstance(er.get("initializationMs"), (int, float)), str(er))
        rec("diagnostic runtime reports inference latency measurements", isinstance(er.get("inferenceCompleted"), int) and er.get("inferenceCompleted", 0) >= 1 and isinstance(er.get("averageInferenceMs"), (int, float)), str(er))
        rec("diagnostic runtime reports failures/timeouts/queue", "inferenceFailed" in er and "timeouts" in er and "queueFailures" in er, str(er))
        act_summary = diag.get("activity") or {}
        rec("diagnostic activity counts scanned images/frames/failures/captures", act_summary.get("imagesScanned", 0) >= 2 and act_summary.get("videoFramesScanned", 0) >= 1 and act_summary.get("failedInference", 0) >= 1 and act_summary.get("unavailableCaptures", 0) >= 1, str(act_summary))
        evidence["diagnostic_model_backed"] = await shot(browser, dsess, "diagnostic-model-backed.png")

        # Capture final runtime and activity totals before reset for the report.
        try:
            final_engine_json = await browser.evaluate(
                "chrome.runtime.sendMessage({ type: 'engineStatus' }).then(s => JSON.stringify(s))",
                dsess,
            )
            final_engine = json.loads(final_engine_json) if isinstance(final_engine_json, str) else (final_engine_json or {})
            report["engine_runtime"] = final_engine.get("runtime")
            report["activity_before_reset"] = await storage_get(browser, dsess, "activity")
        except Exception as exc:  # noqa: BLE001
            report["final_measurement_error"] = repr(exc)

        # reset activity leaves engine ready
        await browser.evaluate("document.getElementById('activityReset').click()", dsess, await_promise=False)
        reset = await wait_activity(browser, dsess, lambda a: all(a.get(k, 0) == 0 for k in ["imagesScanned", "videoFramesScanned", "failedInference", "unavailableCaptures", "notScanned"]), timeout=8.0)
        rec("model-backed activity reset clears all counters", bool(reset), str(reset)[:150])
        await go_section(browser, dsess, "ai")
        await browser.evaluate("document.getElementById('aiRefresh').click()", dsess, await_promise=False)
        ready_after = await wait_text(browser, dsess, "aiRuntimeState", lambda t: "Ready" in t, 10)
        rec("engine runtime still Ready after activity reset", bool(ready_after), ready_after)
    except Exception as exc:  # noqa: BLE001
        rec("model-backed flow completed without exception", False, repr(exc))
    finally:
        try:
            if dtid:
                await w.close_page(browser, dtid)
        except Exception:
            pass
        bs.stop(browser)


async def main_async(args, root):
    report = {
        "generatedAt": time.strftime("%Y-%m-%dT%H:%M:%S"),
        "edge": bs.edge_version() if hasattr(bs, "edge_version") else "",
        "browser": "Microsoft Edge (real browser)",
        "checks": [],
    }
    checks = []
    global CLIP_PATH
    CLIP_PATH = os.path.join(root, "clip.webm")
    subprocess.run(
        ["ffmpeg", "-y", "-loglevel", "error", "-f", "lavfi", "-i", "testsrc=size=160x120:rate=10", "-t", "3", "-c:v", "libvpx", "-b:v", "120k", CLIP_PATH],
        check=True,
    )
    s1, s2 = start_fixture_servers()
    try:
        await run_model_free(report, root, args.headless, checks)
        await run_model_backed(report, root, args.headless, checks)
    finally:
        s1.shutdown()
        s2.shutdown()
        s1.server_close()
        s2.server_close()
    passed = sum(1 for _, ok, _ in checks if ok)
    failed = len(checks) - passed
    report["checks"] = [{"name": n, "passed": ok, "detail": d} for n, ok, d in checks]
    report["passed"] = passed
    report["failed"] = failed
    report["total"] = len(checks)
    if args.out:
        with open(args.out, "w", encoding="utf-8") as fh:
            json.dump(report, fh, indent=2)
    print(f"TOTAL: {passed} passed, {failed} failed")
    for n, ok, d in checks:
        if not ok:
            print(f"  FAIL {n}: {d}")
    if args.out:
        print(f"report: {args.out}")
    return 0 if failed == 0 else 1


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", default="")
    parser.add_argument("--headless", action="store_true", default=True)
    parser.add_argument("--headed", dest="headless", action="store_false")
    parser.add_argument("--keep", action="store_true")
    args = parser.parse_args()
    root = tempfile.mkdtemp(prefix="pornguard-ai-phase2d-")
    try:
        code = asyncio.run(main_async(args, root))
    finally:
        if not args.keep:
            shutil.rmtree(root, ignore_errors=True)
    sys.exit(code)


if __name__ == "__main__":
    main()
