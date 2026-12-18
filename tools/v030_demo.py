"""V030 demonstration driver.

Run while ffmpeg records the screen:
  ffmpeg -f gdigrab -framerate 15 -i desktop -t 55 -c:v libx264 -pix_fmt yuv420p dist/v030-demo.mp4

Then:
  python tools/v030_demo.py

Launches Edge with the unpacked V030 extension and navigates to a harmless
local test page. Holds for ~45 seconds so the recording captures the UI.
"""

import asyncio
import http.server
import json
import os
import shutil
import socket
import subprocess
import sys
import tempfile
import threading
import time

HERE = os.path.dirname(os.path.abspath(__file__))
BASE = os.path.dirname(HERE)
EXT = os.path.join(BASE, "extension")

EDGE = r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"

# Serve a harmless local test page
FIXTURE = """<!doctype html>
<html><head><meta charset='utf-8'><title>PornGuard Demo Test Page</title></head>
<body>
<h1>Harmless Demo Page</h1>
<p>This is a safe synthetic page for demonstrating PornGuard AI.</p>
<p>It contains ordinary text and a small synthetic image below.</p>
<img alt='synthetic' src='data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mP8/5+hHgAHggJ/PchI7wAAAABJRU5ErkJggg==' />
<ul><li>Item one</li><li>Item two</li></ul>
</body></html>"""

def free_port():
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]

async def main():
    # http server
    handler = lambda *a, **k: http.server.SimpleHTTPRequestHandler(*a, directory=tempfile.gettempdir(), **k)
    httpd = http.server.ThreadingHTTPServer(("127.0.0.1", 0), handler)
    port = httpd.server_port
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    fixture_dir = tempfile.mkdtemp()
    with open(os.path.join(fixture_dir, "demo.html"), "w", encoding="utf-8") as f:
        f.write(FIXTURE)
    # serve from fixture_dir
    httpd.server_close()
    handler2 = lambda *a, **k: http.server.SimpleHTTPRequestHandler(*a, directory=fixture_dir, **k)
    httpd = http.server.ThreadingHTTPServer(("127.0.0.1", 0), handler2)
    port = httpd.server_port
    threading.Thread(target=httpd.serve_forever, daemon=True).start()

    profile = tempfile.mkdtemp(prefix="pg-demo-")
    debug_port = free_port()
    proc = subprocess.Popen([
        EDGE,
        f"--user-data-dir={profile}",
        f"--remote-debugging-port={debug_port}",
        f"--load-extension={EXT}",
        "about:blank",
    ], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

    import websockets, json as J, urllib.request
    # wait for devtools
    deadline = time.time() + 30
    ws_url = None
    while time.time() < deadline:
        try:
            with urllib.request.urlopen(f"http://127.0.0.1:{debug_port}/json/version", timeout=2) as r:
                ws_url = J.load(r)["webSocketDebuggerUrl"]
            break
        except Exception:
            time.sleep(0.5)
    if not ws_url:
        print("Could not connect to Edge DevTools")
        proc.terminate()
        return

    async with websockets.connect(ws_url, max_size=64*1024*1024) as ws:
        msg_id = [0]
        async def send(method, params=None, session=None):
            msg_id[0] += 1
            m = {"id": msg_id[0], "method": method, "params": params or {}}
            if session:
                m["sessionId"] = session
            await ws.send(J.dumps(m))
            while True:
                data = J.loads(await ws.recv())
                if data.get("id") == msg_id[0]:
                    return data.get("result", {})

        # attach to first page target
        targets = (await send("Target.getTargets")).get("targetInfos", [])
        page_target = None
        for t in targets:
            if t.get("type") == "page":
                page_target = t
                break
        if page_target is None:
            created = await send("Target.createTarget", {"url": "about:blank"})
            page_target = {"targetId": created["targetId"]}
        session = (await send("Target.attachToTarget", {"targetId": page_target["targetId"], "flatten": True}))["sessionId"]
        await send("Page.enable", session=session)
        await send("Page.navigate", {"url": f"http://127.0.0.1:{port}/demo.html"}, session=session)
        # wait for load
        await asyncio.sleep(4)
        # hold for recording
        print("Demo page loaded. Holding 40s for recording...")
        await asyncio.sleep(40)
        # navigate to options page if extension id found
        try:
            ext_id = None
            targets = (await send("Target.getTargets")).get("targetInfos", [])
            for t in targets:
                if "chrome-extension://" in (t.get("url") or ""):
                    ext_id = t["url"].split("/")[2]
                    break
            if ext_id:
                await send("Page.navigate", {"url": f"chrome-extension://{ext_id}/options.html"}, session=session)
                await asyncio.sleep(6)
        except Exception as e:
            print("options nav failed:", e)
        await asyncio.sleep(5)

    proc.terminate()
    httpd.shutdown()
    print("Demo driver finished.")

if __name__ == "__main__":
    asyncio.run(main())