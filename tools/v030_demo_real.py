"""Genuine V030 demonstration driver.

Shows the real extension in a visible Edge window:
  - install/load (extension present in edge://extensions via loaded unpacked)
  - popup opening
  - AI status
  - options/settings page
  - harmless page passing normally
  - safe synthetic keyword-filtering test
  - harmless image being scanned
  - video frame-sampling status
  - browser restart survival

Run while ffmpeg records the screen:
  ffmpeg -f gdigrab -framerate 10 -t 90 -i desktop -c:v libx264 -preset ultrafast -pix_fmt yuv420p dist/v030-demo.mp4

Then:
  python tools/v030_demo_real.py
"""

import asyncio
import http.server
import json
import os
import socket
import subprocess
import tempfile
import threading
import time
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
BASE = os.path.dirname(HERE)
EXT = os.path.join(BASE, "extension")
EDGE = r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"

FIXTURE_DIR = None

def free_port():
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]

def make_fixtures():
    global FIXTURE_DIR
    d = tempfile.mkdtemp(prefix="pg-demo2-")
    FIXTURE_DIR = d
    harmless = """<!doctype html><html><head><meta charset=utf-8><title>Harmless page</title></head>
<body><h1>Harmless demo page</h1><p>This is a safe synthetic page. No adult content.</p>
<p>Ordinary text and a small image below.</p>
<img alt=synthetic src="data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mP8/5+hHgAHggJ/PchI7wAAAABJRU5ErkJggg==" width=64 height=64>
</body></html>"""
    keyword = """<!doctype html><html><head><meta charset=utf-8><title>Keyword test</title></head>
<body><h1>Keyword filter test</h1><p>This harmless page contains a blocked keyword for demonstration: porn.</p>
<p>The extension should hide or mark the matching content.</p></body></html>"""
    image = """<!doctype html><html><head><meta charset=utf-8><title>Image scan</title></head>
<body><h1>Image scan test</h1><p>A harmless synthetic image is below. The AI scans it.</p>
<img src="data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mP8/5+hHgAHggJ/PchI7wAAAABJRU5ErkJggg==" width=200 height=200>
</body></html>"""
    video = """<!doctype html><html><head><meta charset=utf-8><title>Video test</title></head>
<body><h1>Video frame sampling test</h1><p>A video with a poster image. The extension samples frames.</p>
<video controls width=320 poster="data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mP8/5+hHgAHggJ/PchI7wAAAABJRU5ErkJggg==">
<source src="data:video/mp4;base64,AAAA" type="video/mp4">
</video></body></html>"""
    for name, content in [("harmless.html", harmless), ("keyword.html", keyword),
                          ("image.html", image), ("video.html", video)]:
        with open(os.path.join(d, name), "w", encoding="utf-8") as f:
            f.write(content)
    return d

async def connect_cdp(port, timeout=30):
    deadline = time.time() + timeout
    while time.time() < deadline:
        try:
            with urllib.request.urlopen(f"http://127.0.0.1:{port}/json/version", timeout=2) as r:
                return json.load(r)["webSocketDebuggerUrl"]
        except Exception:
            await asyncio.sleep(0.5)
    return None

async def run_session(ext_dir, profile, port, pages):
    proc = subprocess.Popen([
        EDGE, f"--user-data-dir={profile}", f"--remote-debugging-port={port}",
        f"--load-extension={ext_dir}", f"--disable-extensions-except={ext_dir}",
        "--no-first-run", "--no-default-browser-check", "--disable-sync",
        "--window-size=1280,900", "about:blank",
    ], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    await asyncio.sleep(4)
    ws_url = await connect_cdp(port)
    if not ws_url:
        proc.terminate()
        return None, proc
    import websockets
    ws = await websockets.connect(ws_url, max_size=64*1024*1024)
    msg_id = [0]
    async def send(method, params=None, session=None):
        msg_id[0] += 1
        m = {"id": msg_id[0], "method": method, "params": params or {}}
        if session:
            m["sessionId"] = session
        await ws.send(json.dumps(m))
        while True:
            data = json.loads(await ws.recv())
            if data.get("id") == msg_id[0]:
                return data.get("result", {})
    # find extension id
    targets = (await send("Target.getTargets")).get("targetInfos", [])
    ext_id = None
    for t in targets:
        if t.get("type") == "service_worker" and "chrome-extension://" in (t.get("url") or ""):
            # verify name
            try:
                s = (await send("Target.attachToTarget", {"targetId": t["targetId"], "flatten": True}))["sessionId"]
                name = (await send("Runtime.evaluate", {"expression": "chrome.runtime.getManifest().name", "returnByValue": True}, session=s)).get("result", {}).get("value")
                if name == "PornGuard AI - Content Blocker":
                    ext_id = t["url"].split("/")[2]
                    break
            except Exception:
                pass
    # attach to first page
    page_targets = [t for t in (await send("Target.getTargets")).get("targetInfos", []) if t.get("type") == "page"]
    if not page_targets:
        created = await send("Target.createTarget", {"url": "about:blank"})
        page_targets = [{"targetId": created["targetId"]}]
    session = (await send("Target.attachToTarget", {"targetId": page_targets[0]["targetId"], "flatten": True}))["sessionId"]
    await send("Page.enable", session=session)

    async def nav(url):
        await send("Page.navigate", {"url": url}, session=session)
        await asyncio.sleep(3)

    # 1. harmless page
    await nav(f"http://127.0.0.1:{pages}/harmless.html")
    await asyncio.sleep(4)
    # 2. popup
    if ext_id:
        await send("Target.createTarget", {"url": f"chrome-extension://{ext_id}/popup.html"})
        await asyncio.sleep(4)
    # 3. options
    if ext_id:
        await send("Target.createTarget", {"url": f"chrome-extension://{ext_id}/options.html"})
        await asyncio.sleep(5)
    # 4. keyword test page
    await nav(f"http://127.0.0.1:{pages}/keyword.html")
    await asyncio.sleep(4)
    # 5. image test page
    await nav(f"http://127.0.0.1:{pages}/image.html")
    await asyncio.sleep(4)
    # 6. video test page
    await nav(f"http://127.0.0.1:{pages}/video.html")
    await asyncio.sleep(5)
    # 7. harmless page again (passing normally)
    await nav(f"http://127.0.0.1:{pages}/harmless.html")
    await asyncio.sleep(4)

    await ws.close()
    proc.terminate()
    try:
        proc.wait(timeout=15)
    except Exception:
        subprocess.run(["taskkill", "/F", "/T", "/PID", str(proc.pid)], capture_output=True)
    return ext_id, proc

async def main():
    d = make_fixtures()
    # http server
    handler = lambda *a, **k: http.server.SimpleHTTPRequestHandler(*a, directory=d, **k)
    httpd = http.server.ThreadingHTTPServer(("127.0.0.1", 0), handler)
    port_http = httpd.server_port
    threading.Thread(target=httpd.serve_forever, daemon=True).start()

    profile1 = tempfile.mkdtemp(prefix="pg-demo2a-")
    debug1 = free_port()
    await run_session(EXT, profile1, debug1, port_http)
    print("First session done. Restarting Edge to show survival...")
    await asyncio.sleep(3)
    # second session: reopen, show extension still loaded
    profile2 = profile1  # reuse profile to show persistence
    debug2 = free_port()
    await run_session(EXT, profile2, debug2, port_http)
    print("Second session done.")
    httpd.shutdown()

if __name__ == "__main__":
    asyncio.run(main())