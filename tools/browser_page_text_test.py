"""V028 local page-text extraction browser test.

Run from guardian/:

    python tools/browser_page_text_test.py

Starts real Microsoft Edge with a temporary profile and a throw-away copy of
the extension. Serves local synthetic HTML fixtures over 127.0.0.1. Injects
the research extraction module into the page and checks extraction behavior.

No adult content, no external network, no model weights.
"""

from __future__ import annotations

import argparse
import asyncio
import json
import os
import shutil
import socket
import sys
import tempfile
import time
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
BASE = os.path.dirname(HERE)
EXT = os.path.join(BASE, "extension")
if HERE not in sys.path:
    sys.path.insert(0, HERE)

import browser_smoke as bs

REPORT = os.path.join(HERE, "browser_page_text_report.json")

FIXTURE_HTML = r'''<!doctype html>
<html lang="en">
<head><meta charset="utf-8"><title>Page Text Research Fixture</title></head>
<body>
  <h1>Visible Heading</h1>
  <p>Hello world. This is a harmless synthetic page for research.</p>
  <p>Caf\u00e9 r\u00e9sum\u00e9 na\u00efve.</p>
  <ul><li>Item one</li><li>Item two</li></ul>
  <div style="display:none">HIDDEN TEXT SHOULD NOT APPEAR</div>
  <div style="visibility:hidden">ALSO HIDDEN</div>
  <span aria-hidden="true">ARIA HIDDEN</span>
  <input type="text" value="INPUT VALUE SHOULD NOT APPEAR">
  <textarea>TEXTAREA VALUE SHOULD NOT APPEAR</textarea>
  <div contenteditable="true">CONTENTEDITABLE SHOULD NOT APPEAR</div>
  <script>var scriptSecret = "SCRIPT CONTENT SHOULD NOT APPEAR";</script>
  <style>.x{content:"STYLE CONTENT SHOULD NOT APPEAR"}</style>
  <noscript>NOSCRIPT SHOULD NOT APPEAR</noscript>
  <p class="dup">Repeated text</p>
  <p class="dup">Repeated text</p>
  <iframe srcdoc="<p>IFRAME TEXT</p>"></iframe>
</body>
</html>'''


def free_port():
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        return sock.getsockname()[1]


async def main():
    results = []
    def record(name, ok, detail=""):
        results.append({"name": name, "ok": bool(ok), "detail": str(detail)})
        print(f"{'PASS' if ok else 'FAIL'} {name}" + (f" :: {detail}" if detail else ""))

    # Serve guardian root so /tools/page_text_research/*.js resolves.
    import http.server, threading
    handler = lambda *a, **k: http.server.SimpleHTTPRequestHandler(*a, directory=BASE, **k)
    httpd = http.server.ThreadingHTTPServer(("127.0.0.1", 0), handler)
    port = httpd.server_port
    t = threading.Thread(target=httpd.serve_forever, daemon=True)
    t.start()

    # Write fixture
    fixture_path = os.path.join(HERE, "_page_text_fixture.html")
    with open(fixture_path, "w", encoding="utf-8") as fh:
        fh.write(FIXTURE_HTML)

    profile = tempfile.mkdtemp(prefix="pg-pt-")
    ext_copy = os.path.join(profile, "extension")
    shutil.copytree(EXT, ext_copy)
    # remove model to keep light
    model = os.path.join(ext_copy, "models", "nudenet-320n.onnx")
    if os.path.exists(model):
        os.remove(model)

    edge = bs.edge_path()
    debug_port = free_port()
    proc = bs.launch_edge(edge, profile, ext_copy, debug_port) if hasattr(bs, "launch_edge") else None
    # Fallback launch
    if proc is None:
        import subprocess
        args = [
            edge,
            f"--user-data-dir={profile}",
            f"--remote-debugging-port={debug_port}",
            "--headless=new",
            "--disable-gpu",
            f"--load-extension={ext_copy}",
            "about:blank",
        ]
        proc = subprocess.Popen(args, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

    browser = bs.Browser(proc, debug_port)
    await browser.connect()

    # Find extension id
    await asyncio.sleep(2)
    targets = await browser.targets()
    ext_id = None
    for tgt in targets:
        if tgt.get("type") == "service_worker" and "chrome-extension://" in (tgt.get("url") or ""):
            ext_id = tgt["url"].split("/")[2]
            break

    # Open fixture page
    target_id, session = None, None
    created = await browser.send("Target.createTarget", {"url": "about:blank"})
    target_id = created["targetId"]
    session = await browser.attach(target_id)
    await browser.send("Page.enable", session=session)
    await browser.send("Page.navigate", {"url": f"http://127.0.0.1:{port}/tools/_page_text_fixture.html"}, session=session)

    async def ready():
        try:
            return await browser.evaluate("document.readyState === 'complete'", session, await_promise=False)
        except Exception:
            return None
    deadline = time.time() + 20
    while time.time() < deadline:
        if await ready():
            break
        await asyncio.sleep(0.3)

    # Inject extraction module and run it. Strip 'export' keywords for eval.
    extract_src = open(os.path.join(BASE, "tools", "page_text_research", "extract.js"), encoding="utf-8").read()
    extract_src = extract_src.replace("export const", "const").replace("export function", "function")
    # Append a global runner
    runner = extract_src + "\n" + r'''
globalThis.__ptResult = extractVisibleText(document, { maxChars: 8000, maxNodes: 200, maxTimeMs: 200 });
'''
    await browser.evaluate(runner, session, await_promise=False)
    await asyncio.sleep(0.5)
    res = await browser.evaluate("globalThis.__ptResult", session, await_promise=False)

    text = (res or {}).get("text", "") if isinstance(res, dict) else ""
    record("extraction returns text", isinstance(res, dict) and len(text) > 0, len(text))
    record("heading present", "Visible Heading" in text, text[:80])
    record("paragraph present", "Hello world" in text, "")
    record("unicode present", "Caf" in text, "")
    record("hidden excluded (display:none)", "HIDDEN TEXT SHOULD NOT APPEAR" not in text, "")
    record("hidden excluded (visibility:hidden)", "ALSO HIDDEN" not in text, "")
    record("aria-hidden excluded", "ARIA HIDDEN" not in text, "")
    record("input value excluded", "INPUT VALUE SHOULD NOT APPEAR" not in text, "")
    record("textarea excluded", "TEXTAREA VALUE SHOULD NOT APPEAR" not in text, "")
    record("contenteditable excluded", "CONTENTEDITABLE SHOULD NOT APPEAR" not in text, "")
    record("script excluded", "SCRIPT CONTENT SHOULD NOT APPEAR" not in text, "")
    record("style excluded", "STYLE CONTENT SHOULD NOT APPEAR" not in text, "")
    record("noscript excluded", "NOSCRIPT SHOULD NOT APPEAR" not in text, "")
    record("duplicate collapsed", text.count("Repeated text") == 1, text.count("Repeated text"))

    # cleanup
    try:
        await browser.send("Target.closeTarget", {"targetId": target_id})
    except Exception:
        pass
    try:
        await browser.ws.close()
    except Exception:
        pass
    try:
        proc.terminate()
    except Exception:
        pass
    httpd.shutdown()

    # Remove fixture file
    try:
        os.remove(fixture_path)
    except OSError:
        pass

    failed = [r for r in results if not r["ok"]]
    print(f"\n{len(results)-len(failed)} passed, {len(failed)} failed")
    with open(REPORT, "w", encoding="utf-8") as fh:
        json.dump({"results": results, "passed": len(results)-len(failed), "failed": len(failed)}, fh, indent=2)
    if failed:
        sys.exit(1)


if __name__ == "__main__":
    asyncio.run(main())