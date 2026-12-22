"""Automatic site-exit acceptance test in a real browser.

Loads the exact-model-backed ZIP, extracts it, and loads a COPY of it with one
test-only hook appended to content.js. The hook lets the page request a verdict
for the first image, so the test can drive the real content-script gating, the
real background worker message validation, the real tab redirect, the real
block page and the real close action. This test does NOT run AI inference and is
never reported as AI acceptance evidence.

Run:
    python tools/site_exit_acceptance_test.py --zip dist/pornguard-ai-0.14.2-model-backed.zip --browser edge
"""
import argparse
import asyncio
import hashlib
import json
import os
import shutil
import sys
import tempfile
import threading
import time
import zipfile
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

HERE = os.path.dirname(os.path.abspath(__file__))
BASE = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import browser_smoke as bs

EXPECTED_ZIP_SHA = "91e0be56ea099be412eb15a5e79f4d4222a2f3247b889bc1f3b78962e8910bad"

FIXTURE = b"""<!doctype html><meta charset="utf-8"><title>site-exit fixture</title><body>
<img id="pg-target" width="120" height="120" src="data:image/svg+xml;utf8,<svg xmlns='http://www.w3.org/2000/svg' width='120' height='120'><rect width='120' height='120' fill='%23888888'/></svg>">
<p>harmless local fixture</p>
<iframe id="f" src="/frame.html" width="200" height="120"></iframe>
</body>"""

FRAME = b"""<!doctype html><meta charset="utf-8"><title>site-exit frame</title><body>
<img id="pg-target" width="120" height="120" src="data:image/svg+xml;utf8,<svg xmlns='http://www.w3.org/2000/svg' width='120' height='120'><rect width='120' height='120' fill='%23888888'/></svg>">
</body>"""

HOOK = """  window.addEventListener("pg-test-verdict", (event) => {
    try {
      const payload = JSON.parse(String(event.detail || "{}"));
      const target = document.getElementById("pg-target") || document.body;
      applyVerdict(target, payload);
    } catch (err) {}
  });

"""


class Handler(BaseHTTPRequestHandler):
    def log_message(self, *_args):
        return

    def do_GET(self):
        path = self.path.split("?", 1)[0]
        body = FRAME if path == "/frame.html" else FIXTURE
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)


def start_server():
    server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    return server


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def build_test_copy(root, zip_path):
    ext_dir = os.path.join(root, "extension")
    with zipfile.ZipFile(zip_path) as zf:
        zf.extractall(ext_dir)
    content_path = os.path.join(ext_dir, "content.js")
    with open(content_path, encoding="utf-8") as fh:
        text = fh.read()
    marker = "  function start() {"
    if text.count(marker) != 1:
        raise RuntimeError("content.js hook marker was not unique")
    text = text.replace(marker, HOOK + marker, 1)
    with open(content_path, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(text)
    # Test-only delay in the background copy so the navigation-race test can
    # move the tab to a new origin before the worker validates the message.
    bg_path = os.path.join(ext_dir, "background.js")
    with open(bg_path, encoding="utf-8") as fh:
        bg = fh.read()
    bg_marker = "  if (msg.type === \"aiSiteExit\") {\n    (async () => {\n"
    if bg.count(bg_marker) != 1:
        raise RuntimeError("background.js hook marker was not unique")
    bg = bg.replace(
        bg_marker,
        bg_marker + "      if (globalThis.__pgTestDelayMs) await new Promise((r) => setTimeout(r, globalThis.__pgTestDelayMs));\n",
        1,
    )
    with open(bg_path, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(bg)
    return ext_dir


async def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--zip", default=os.path.join(BASE, "dist", "pornguard-ai-0.14.2-model-backed.zip"))
    ap.add_argument("--out", default=os.path.join(HERE, "site_exit_acceptance_report.json"))
    ap.add_argument("--browser", default="edge", choices=["edge", "chrome"])
    ap.add_argument("--expected-zip-sha", default=EXPECTED_ZIP_SHA)
    args = ap.parse_args()

    report = {"steps": [], "errors": [], "browser": args.browser, "note": "Navigation-path test with a test-only verdict hook; no AI inference in this script."}

    def step(name, ok, detail=""):
        report["steps"].append({"name": name, "ok": bool(ok), "detail": str(detail)[:400]})
        print(f"{'PASS' if ok else 'FAIL'} {name}" + (f"  ({str(detail)[:300]})" if detail else ""))

    zip_sha = sha256_file(args.zip)
    step("zip sha256 matches expected", zip_sha == args.expected_zip_sha, zip_sha)
    report["zip_sha256"] = zip_sha

    root = tempfile.mkdtemp(prefix="siteexit-")
    ext_dir = build_test_copy(root, args.zip)
    server = start_server()
    port = server.server_address[1]

    def url(host, path="/"):
        return f"http://{host}:{port}{path}"

    bs.set_browser(args.browser)
    browser = bs.new_browser(root, ext_dir, True, False)
    await browser.connect(wait=90)
    ext_id, _target, _worker = await browser.find_extension("PornGuard AI - Content Blocker", timeout=120)
    step("extension loaded", bool(ext_id), ext_id)

    # Extension page for storage and runtime access
    created = await browser.send("Target.createTarget", {"url": f"chrome-extension://{ext_id}/options.html"})
    page_tab = created["targetId"]
    page_session = None
    for _ in range(60):
        await asyncio.sleep(0.5)
        try:
            if page_session is None:
                page_session = await browser.attach(page_tab)
            ok = await browser.evaluate("typeof chrome !== 'undefined' && !!chrome.runtime", page_session, await_promise=False)
            if ok:
                break
        except Exception:
            page_session = None
    step("extension page opened", page_session is not None, str(page_session))

    async def set_settings(patch):
        expr = (
            "(async () => { const cur = await chrome.storage.local.get({settings:{}});"
            f" const next = Object.assign({{}}, cur.settings || {{}}, {json.dumps(patch)});"
            " await chrome.storage.local.set({settings: next}); return JSON.stringify(next); })()"
        )
        return await browser.evaluate(expr, page_session, await_promise=True)

    async def open_fixture(host, path="/"):
        made = await browser.send("Target.createTarget", {"url": "about:blank"})
        tid = made["targetId"]
        sess = await browser.attach(tid)
        await browser.send("Page.enable", {}, sess)
        await browser.send("Page.navigate", {"url": url(host, path)}, sess)
        for _ in range(60):
            await asyncio.sleep(0.25)
            try:
                state = await browser.evaluate("document.readyState", sess, await_promise=False)
                if state == "complete":
                    break
            except Exception:
                pass
        await asyncio.sleep(1.0)
        return tid, sess

    async def target_url(tid):
        for t in await browser.targets():
            if t["targetId"] == tid:
                return t.get("url", "")
        return ""

    async def fire(sess, payload, in_frame=False):
        detail = json.dumps(payload).replace("\\", "\\\\").replace("'", "\\'")
        target = "document.getElementById('f').contentWindow" if in_frame else "window"
        expr = (
            target + ".dispatchEvent(new CustomEvent('pg-test-verdict', {detail: '" + detail + "'}))"
        )
        await browser.evaluate(expr, sess, await_promise=False)

    async def wait_for_url(tid, needle, timeout=6.0):
        end = time.time() + timeout
        last = ""
        while time.time() < end:
            try:
                last = await target_url(tid)
            except Exception:
                last = ""
            if needle in last:
                return last
            await asyncio.sleep(0.25)
        return last

    async def read_block_page(tid):
        sess = None
        for _ in range(12):
            try:
                sess = await browser.attach(tid)
                break
            except Exception:
                await asyncio.sleep(0.3)
        if sess is None:
            return None
        await asyncio.sleep(1.0)
        try:
            raw = await browser.evaluate(
                "JSON.stringify({title:(document.getElementById('blockTitle')||{}).textContent||'',"
                "desc:(document.getElementById('blockDescription')||{}).textContent||'',"
                "host:(document.getElementById('host')||{}).textContent||'',"
                "back:(document.getElementById('back')||{}).textContent||'',"
                "href:location.href})",
                sess, await_promise=False)
            return json.loads(raw)
        except Exception as err:
            return {"error": str(err)}

    async def close_target(tid):
        try:
            await browser.send("Target.closeTarget", {"targetId": tid})
        except Exception:
            pass

    try:
        # ---------- mode off ----------
        await set_settings({"enabled": True, "blockAdult": True, "aiSiteExitMode": "off", "allowList": []})
        await asyncio.sleep(0.4)
        tid, sess = await open_fixture("off-mode.test")
        u0 = await target_url(tid)
        await fire(sess, {"verdict": "explicit"})
        await asyncio.sleep(3.0)
        u1 = await target_url(tid)
        step("mode off: explicit verdict does not redirect", "blocked.html" not in u1 and u1 == u0, f"{u0} -> {u1}")
        await close_target(tid)

        # ---------- explicit_only ----------
        await set_settings({"enabled": True, "blockAdult": True, "aiSiteExitMode": "explicit_only", "allowList": []})
        await asyncio.sleep(0.4)
        tid, sess = await open_fixture("explicit-only.test")
        u0 = await target_url(tid)
        await fire(sess, {"verdict": "suggestive"})
        await asyncio.sleep(3.0)
        u1 = await target_url(tid)
        step("explicit_only: suggestive verdict does not redirect", "blocked.html" not in u1 and u1 == u0, f"{u0} -> {u1}")
        await close_target(tid)

        tid, sess = await open_fixture("explicit-only.test", "/?explicit=1")
        await browser.evaluate("document.body.insertAdjacentHTML('beforeend', '<img id=pg-target width=120 height=120 src=\"data:image/svg+xml;utf8,<svg xmlns=%27http://www.w3.org/2000/svg%27 width=%27120%27 height=%27120%27><rect width=%27120%27 height=%27120%27 fill=%27%23888888%27/></svg>\">')", sess, await_promise=False)
        await asyncio.sleep(0.5)
        await fire(sess, {"verdict": "explicit"})
        final = await wait_for_url(tid, "blocked.html")
        step("explicit_only: explicit verdict redirects to AI block page", "blocked.html?reason=ai-explicit" in final, final)
        page = await read_block_page(tid)
        step("block page explains the AI redirect",
             bool(page and "detected content matching your protection settings" in page.get("desc", "")
                  and page.get("title") == "AI Protection Triggered"
                  and "Close this tab" == page.get("back", "").strip()),
             page)
        step("block page shows the explicit category", bool(page and "Explicit" in page.get("host", "")), page and page.get("host"))
        # close action must close the tab, not return to the site
        closed_ok = False
        try:
            sess_body = await browser.attach(tid)
            await browser.evaluate("document.getElementById('back').click()", sess_body, await_promise=False)
            for _ in range(20):
                await asyncio.sleep(0.3)
                if tid not in [t["targetId"] for t in await browser.targets()]:
                    closed_ok = True
                    break
        except Exception as err:
            report["errors"].append(f"close action: {err}")
        step("AI block page close action closes the block-page tab", closed_ok, closed_ok)
        if not closed_ok:
            await close_target(tid)

        # ---------- explicit_and_suggestive ----------
        await set_settings({"enabled": True, "blockAdult": True, "aiSiteExitMode": "explicit_and_suggestive", "allowList": []})
        await asyncio.sleep(0.4)
        tid, sess = await open_fixture("both-mode.test")
        await fire(sess, {"verdict": "suggestive"})
        final = await wait_for_url(tid, "blocked.html")
        step("explicit_and_suggestive: suggestive verdict redirects", "blocked.html?reason=ai-suggestive" in final, final)
        page = await read_block_page(tid)
        step("block page shows the suggestive category", bool(page and "Suggestive" in page.get("host", "")), page and page.get("host"))
        await close_target(tid)

        # ---------- non-qualifying results never redirect ----------
        for label, payload in [
            ("safe", {"verdict": "safe"}),
            ("uncertain", {"verdict": "uncertain"}),
            ("inference failure", {"error": "ai-failed"}),
            ("invalid verdict", {"verdict": "not-a-verdict"}),
            ("model unavailable", {"modelFree": True, "reason": "model-not-bundled"}),
        ]:
            tid, sess = await open_fixture("negative.test", f"/?case={payload.get('verdict') or payload.get('error') or 'unavailable'}")
            u0 = await target_url(tid)
            await fire(sess, payload)
            await asyncio.sleep(2.5)
            u1 = await target_url(tid)
            step(f"no redirect on {label}", "blocked.html" not in u1 and u1 == u0, f"{u0} -> {u1}")
            await close_target(tid)

        # ---------- allowlist protection ----------
        await set_settings({
            "enabled": True, "blockAdult": True, "aiSiteExitMode": "explicit_and_suggestive",
            "allowList": [{"hostname": "allowed.test", "enabled": True, "includeSubdomains": True}],
        })
        await asyncio.sleep(0.5)
        tid, sess = await open_fixture("allowed.test")
        u0 = await target_url(tid)
        await fire(sess, {"verdict": "explicit"})
        await asyncio.sleep(3.0)
        u1 = await target_url(tid)
        step("allowlisted site is protected from automatic exit", "blocked.html" not in u1 and u1 == u0, f"{u0} -> {u1}")
        await close_target(tid)
        await set_settings({"allowList": []})
        await asyncio.sleep(0.4)

        # ---------- global blockAdult off ----------
        await set_settings({"enabled": True, "blockAdult": False, "aiSiteExitMode": "explicit_and_suggestive", "allowList": []})
        await asyncio.sleep(0.4)
        tid, sess = await open_fixture("adult-off.test")
        u0 = await target_url(tid)
        await fire(sess, {"verdict": "explicit"})
        await asyncio.sleep(3.0)
        u1 = await target_url(tid)
        step("blockAdult off: no automatic exit", "blocked.html" not in u1 and u1 == u0, f"{u0} -> {u1}")
        await close_target(tid)

        # ---------- nested frame ----------
        await set_settings({"enabled": True, "blockAdult": True, "aiSiteExitMode": "explicit_and_suggestive", "allowList": []})
        await asyncio.sleep(0.4)
        tid, sess = await open_fixture("frame-case.test")
        await asyncio.sleep(1.0)
        await fire(sess, {"verdict": "explicit"}, in_frame=True)
        final = await wait_for_url(tid, "blocked.html")
        step("nested frame positive redirects the originating top-level tab", "blocked.html?reason=ai-explicit" in final, final)
        await close_target(tid)

        # ---------- repeated detections: single redirect, no loop ----------
        tid, sess = await open_fixture("repeat-case.test")
        await fire(sess, {"verdict": "explicit"})
        await asyncio.sleep(0.05)
        try:
            await fire(sess, {"verdict": "explicit"})
        except Exception:
            pass
        final = await wait_for_url(tid, "blocked.html")
        await asyncio.sleep(3.0)
        after = await target_url(tid)
        blocked_targets = [t for t in await browser.targets() if t.get("type") == "page" and "blocked.html" in t.get("url", "")]
        step("repeated detections redirect once and do not loop",
             "blocked.html?reason=ai-explicit" in final and "blocked.html" in after and len(blocked_targets) == 1,
             f"after={after} blocked_tabs={len(blocked_targets)}")
        await close_target(tid)

        # ---------- navigation race (deterministic via test-only delay) ----------
        await browser.evaluate("chrome.storage.local.set({__pgTestDelayMs: 800})", page_session, await_promise=True)
        tid, sess = await open_fixture("race-case.test")
        await fire(sess, {"verdict": "explicit"})
        await asyncio.sleep(0.1)
        try:
            await browser.evaluate("location.href = '" + url("race-other.test") + "'", sess, await_promise=False)
        except Exception:
            pass
        await asyncio.sleep(3.5)
        race_url = await target_url(tid)
        step("navigation race never redirects a tab that moved to another origin",
             "race-other.test" in race_url and "blocked.html" not in race_url, race_url)
        await close_target(tid)

    finally:
        bs.stop(browser)
        server.shutdown()
        server.server_close()
        shutil.rmtree(root, ignore_errors=True)

    passed = sum(1 for s in report["steps"] if s["ok"])
    total = len(report["steps"])
    report["summary"] = {"passed": passed, "total": total, "all_pass": passed == total}
    with open(args.out, "w", encoding="utf-8", newline="\n") as fh:
        json.dump(report, fh, indent=2)
        fh.write("\n")
    print(f"\nTOTAL: {passed}/{total} passed")
    print(f"Report: {args.out}")
    return 0 if passed == total else 1


if __name__ == "__main__":
    sys.exit(asyncio.run(main()))
