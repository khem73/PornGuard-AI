#!/usr/bin/env python3
"""Cross-browser media E2E for PornGuard AI Sprint 2.

Run from the guardian folder:
    python tools/ai_media_e2e_test.py --browser edge
    python tools/ai_media_e2e_test.py --browser chrome

Builds/uses the model-backed dev build, launches the chosen browser with the
unpacked extension via CDP, serves harmless synthetic media on one or two
local origins, and verifies real frame/image inference through the content
script, background worker, offscreen runtime and ONNX model.

Writes tools/ai_media_e2e_report_<browser>.json.
"""
import argparse
import asyncio
import base64
import hashlib
import io
import json
import os
import shutil
import socket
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

MODEL_SHA = "c15d8273adad2d0a92f014cc69ab2d6c311a06777a55545f2c4eb46f51911f0f"
BUILD_DIR = os.path.join(BASE, "dist", "pornguard-ai-v031-dev")
EXT_NAME = "PornGuard AI - Content Blocker"

BROWSERS = {
    "edge": [
        r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
        r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
    ],
    "chrome": [
        r"C:\Program Files\Google\Chrome\Application\chrome.exe",
        r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
    ],
}


def browser_path(name):
    for p in BROWSERS[name]:
        if os.path.exists(p):
            return p
    raise SystemExit(f"{name} not found")


def sha256_file(p):
    h = hashlib.sha256()
    with open(p, "rb") as fh:
        for c in iter(lambda: fh.read(1024 * 1024), b""):
            h.update(c)
    return h.hexdigest()


# Load synthetic webm bytes
WEBM_PATH = os.path.join(tempfile.gettempdir(), "pg_synthetic.webm")
if not os.path.exists(WEBM_PATH):
    # fallback: generate via ffmpeg at runtime
    pass


def make_png(w, h, rgb):
    import struct, zlib
    raw = b"".join(b"\x00" + bytes(rgb) * w for _ in range(h))

    def chunk(tag, data):
        return struct.pack(">I", len(data)) + tag + data + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)

    return (
        b"\x89PNG\r\n\x1a\n"
        + chunk(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0))
        + chunk(b"IDAT", zlib.compress(raw))
        + chunk(b"IEND", b"")
    )


# Synthetic images of various sizes
SYNTH_IMAGES = {}
for (w, h, rgb, name) in [
    (64, 64, (30, 160, 200), "img64"),
    (128, 96, (200, 100, 50), "img128"),
    (320, 240, (50, 200, 100), "img320"),
    (96, 128, (100, 50, 200), "img96"),
    (200, 200, (220, 220, 80), "img200"),
    (480, 320, (80, 80, 200), "img480"),
    (160, 120, (200, 80, 80), "img160"),
    (100, 100, (10, 10, 10), "img100"),
    (256, 192, (180, 180, 180), "img256"),
    (72, 72, (255, 255, 255), "img72"),
]:
    SYNTH_IMAGES[name] = make_png(w, h, rgb)

# JPEG via PIL if available
try:
    from PIL import Image, ImageDraw
    import io as _io

    def make_jpeg(w, h, rgb):
        im = Image.new("RGB", (w, h), rgb)
        d = ImageDraw.Draw(im)
        d.ellipse([w//4, h//4, 3*w//4, 3*h//4], fill=(255-rgb[0], 255-rgb[1], 255-rgb[2]))
        buf = _io.BytesIO()
        im.save(buf, format="JPEG", quality=80)
        return buf.getvalue()
    HAS_PIL = True
except Exception:
    HAS_PIL = False


# HTTP server factory
class MediaHandler(BaseHTTPRequestHandler):
    def log_message(self, *a):
        return

    def do_GET(self):
        path = self.path.split("?", 1)[0]
        host = self.headers.get("Host", "")
        self.server.requests.append((host, path))
        # CORS handling based on server's cors_mode
        cors = getattr(self.server, "cors_mode", "none")
        origin = self.headers.get("Origin", "*")
        if path == "/video.webm" or path == "/cross.webm":
            body = self.server.video_bytes
            ctype = "video/webm"
        elif path.startswith("/img/"):
            name = path.split("/")[-1]
            if name.endswith(".png"):
                key = name.replace(".png", "")
                body = SYNTH_IMAGES.get(key, SYNTH_IMAGES["img64"])
                ctype = "image/png"
            elif name.endswith(".jpg") and HAS_PIL:
                # parse dims from name like 100x80.jpg
                stem = name.replace(".jpg", "")
                try:
                    w, h = stem.split("x")
                    body = make_jpeg(int(w), int(h), (120, 80, 200))
                except Exception:
                    body = SYNTH_IMAGES["img64"]
                ctype = "image/jpeg"
            else:
                body = SYNTH_IMAGES["img64"]
                ctype = "image/png"
        elif path == "/index.html":
            body = self.server.index_html.encode("utf-8")
            ctype = "text/html; charset=utf-8"
        elif path == "/video.html":
            body = self.server.video_html.encode("utf-8")
            ctype = "text/html; charset=utf-8"
        elif path == "/image.html":
            body = self.server.image_html.encode("utf-8")
            ctype = "text/html; charset=utf-8"
        else:
            body = b"not found"
            ctype = "text/plain"
            self.send_response(404)
            self.send_header("Content-Type", ctype)
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
            return

        self.send_response(200)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        if cors == "allow" and origin:
            self.send_header("Access-Control-Allow-Origin", origin if origin != "" else "*")
            self.send_header("Access-Control-Allow-Methods", "GET")
        self.end_headers()
        self.wfile.write(body)


def start_server(video_bytes, index_html, video_html, image_html, cors_mode="none"):
    srv = ThreadingHTTPServer(("127.0.0.1", 0), MediaHandler)
    srv.requests = []
    srv.video_bytes = video_bytes
    srv.index_html = index_html
    srv.video_html = video_html
    srv.image_html = image_html
    srv.cors_mode = cors_mode
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    return srv


# HTML templates
VIDEO_HTML_TMPL = """<!doctype html>
<meta charset="utf-8"><title>video fixture</title>
<body style="margin:0;background:#000">
<video id="vid" __ATTRS__ style="display:block;width:320px;height:240px"></video>
<script>
  const v = document.getElementById('vid');
  __SETUP__
  v.play().catch(()=>{});
</script>
</body>
"""

IMAGE_HTML = """<!doctype html>
<meta charset="utf-8"><title>image fixture</title>
<body style="margin:0">
<img id="i1" src="/img/img64.png" style="width:64px;height:64px" alt="a">
<img id="i2" src="/img/img128.png" style="width:128px;height:96px" alt="b">
<img id="i3" src="/img/img320.png" style="width:320px;height:240px" alt="c">
<img id="i4" src="/img/img96.png" loading="lazy" style="width:96px;height:128px" alt="d">
<img id="i5" src="/img/img200.png" srcset="/img/img64.png 1x, /img/img128.png 2x" style="width:200px;height:200px" alt="e">
<picture>
  <source srcset="/img/img256.png" type="image/png">
  <img id="i6" src="/img/img160.png" style="width:160px;height:120px" alt="f">
</picture>
<div id="bg" style="width:100px;height:100px;background-image:url('/img/img100.png')"></div>
</body>
"""

# 10 distinct image URLs for image E2E
IMAGE_URLS = [f"/img/img{n}.png" for n in ["64","128","320","96","200","480" if False else "200","160","100","256","72"]]
IMAGE_URLS = ["/img/img64.png","/img/img128.png","/img/img320.png","/img/img96.png","/img/img200.png",
              "/img/img160.png","/img/img100.png","/img/img256.png","/img/img72.png","/img/img64.png"]


async def get_storage(browser, session, keys):
    return await browser.evaluate(
        f"(async () => await chrome.storage.local.get({json.dumps(keys)}))()",
        session, await_promise=True)


async def worker_eval(browser, session, expr):
    # evaluate in worker context via a tab? Use chrome.runtime in page? 
    # We'll use page context with chrome.runtime (content script has chrome.runtime)
    return await browser.evaluate(expr, session, await_promise=True)


async def wait_until(cond, timeout=20.0, step=0.4):
    deadline = time.time() + timeout
    last = None
    while time.time() < deadline:
        try:
            last = await cond()
        except Exception as e:
            last = None
        if last:
            return last
        await asyncio.sleep(step)
    return last


async def launch(browser_name, root, ext_dir):
    path = browser_path(browser_name)
    port = bs.free_port()
    profile = os.path.join(root, "profile")
    args = [
        path,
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
        "--autoplay-policy=no-user-gesture-required",
        "--window-size=1280,900",
        "about:blank",
    ]
    args.insert(1, "--headless=new")
    out = open(os.path.join(root, "browser.log"), "w", encoding="utf-8")
    proc = subprocess.Popen(args, stdout=out, stderr=subprocess.STDOUT)
    b = bs.Browser(proc, port, ext_dir=ext_dir)
    await b.connect()
    return b


def stop(b):
    try:
        b.process.terminate()
        b.process.wait(timeout=15)
    except Exception:
        subprocess.run(["taskkill", "/F", "/T", "/PID", str(b.process.pid)], capture_output=True, check=False)


async def reset_activity(browser, session):
    await browser.evaluate("(async () => { try { await chrome.runtime.sendMessage({type:'resetActivity'}); } catch(e){} })()", session, await_promise=True)
    await asyncio.sleep(0.5)


async def get_activity(browser, session):
    v = await browser.evaluate("chrome.storage.local.get('activity').then(r=>r.activity||null)", session, await_promise=True)
    return v or {}



import base64 as _b64
async def screenshot(browser, session, name):
    try:
        res = await browser.send("Page.captureScreenshot", {"format": "png"}, session=session)
        path = os.path.join(BASE, "evidence", "phase2e", name)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "wb") as fh:
            fh.write(_b64.b64decode(res["data"]))
        return path
    except Exception as e:
        return f"err: {e}"

async def open_page(browser, url):
    created = await browser.send("Target.createTarget", {"url": url})
    tid = created["targetId"]
    sess = await browser.attach(tid)
    async def ready():
        try:
            return await browser.evaluate(
                "document.readyState === 'complete' && location.href.startsWith('http')",
                sess, await_promise=False)
        except Exception:
            return None
    await wait_until(ready, timeout=15.0, step=0.2)
    return tid, sess


async def close_page(browser, tid):
    try:
        await browser.send("Target.closeTarget", {"targetId": tid})
    except Exception:
        pass


async def run_scenario(browser_name, report):
    # Build check
    assert os.path.isdir(BUILD_DIR), "build missing"
    assert sha256_file(os.path.join(BUILD_DIR, "models", "nudenet-320n.onnx")) == MODEL_SHA

    # synthetic video bytes
    video_bytes = open(WEBM_PATH, "rb").read() if os.path.exists(WEBM_PATH) else None
    if video_bytes is None:
        # generate
        subprocess.run(["ffmpeg", "-y", "-f", "lavfi", "-i", "testsrc=size=320x240:rate=10:duration=10",
                        "-c:v", "libvpx-vp9", "-b:v", "200k", "-pix_fmt", "yuv420p", WEBM_PATH],
                       capture_output=True, check=False)
        video_bytes = open(WEBM_PATH, "rb").read()

    root = tempfile.mkdtemp(prefix=f"pg-e2e-{browser_name}-")
    try:
        ext_dir = os.path.join(root, "ext")
        shutil.copytree(BUILD_DIR, ext_dir)
        # inject a flag so we can identify; no code changes needed (model-backed)

        # Servers
        video_html_same = VIDEO_HTML_TMPL.replace('__ATTRS__', 'src="/video.webm" autoplay muted loop playsinline').replace('__SETUP__', '')
        # cross-origin no-cors: point src to other origin, no crossOrigin
        # cross-origin cors: set crossOrigin='anonymous'

        srv_same = start_server(video_bytes, "", video_html_same, IMAGE_HTML, cors_mode="none")
        port_same = srv_same.server_address[1]
        base_same = f"http://127.0.0.1:{port_same}"

        # browser
        b = await launch(browser_name, root, ext_dir)
        try:
            ext_id, _worker, session = await b.find_extension(EXT_NAME)
            report["extension_id"] = ext_id
            report["browser_version"] = subprocess.run([browser_path(browser_name), "--version"],
                                                       capture_output=True, text=True).stdout.strip()

            # wait rules
            for _ in range(40):
                st = await get_storage(b, session, ["ruleCount", "aiMode"])
                if st.get("ruleCount"):
                    break
                await asyncio.sleep(0.5)
            report["aiMode"] = (await get_storage(b, session, ["aiMode"])).get("aiMode")

            # ---- Same-origin video ----
            await reset_activity(b, session)
            vid_html = VIDEO_HTML_TMPL.replace('__ATTRS__', 'id="vid" src="/video.webm" autoplay muted loop playsinline').replace('__SETUP__', 'v.play().catch(()=>{});')
            srv_same.video_html = vid_html
            tid, page = await open_page(b, f"{base_same}/video.html")
            # wait for video playing
            await wait_until(lambda: b.evaluate(
                "(() => { const v=document.getElementById('vid'); return !!(v && v.readyState>=2 && !v.paused && v.videoWidth>0); })()",
                page, await_promise=False), timeout=15.0, step=0.3)
            # wait for >=3 video frames scanned
            async def frames():
                a = await get_activity(b, session)
                return a.get("videoFramesScanned", 0) >= 3
            ok = await wait_until(frames, timeout=40.0, step=0.5)
            act = await get_activity(b, session)
            report["same_origin_video"] = {
                "frames_scanned": act.get("videoFramesScanned", 0),
                "frames_flagged": act.get("videoFramesFlagged", 0),
                "latency_count": act.get("latencyCount", 0),
                "passed_3_frames": bool(ok),
            }
            try:
                await screenshot(b, page, f"ai-video-activity-{browser_name}.png")
            except Exception:
                pass
            # lifecycle: pause
            await b.evaluate("document.getElementById('vid').pause()", page, await_promise=False)
            await asyncio.sleep(1.5)
            before = (await get_activity(b, session)).get("videoFramesScanned", 0)
            await asyncio.sleep(3.0)
            after = (await get_activity(b, session)).get("videoFramesScanned", 0)
            report["lifecycle_pause"] = {"frames_before": before, "frames_after": after, "stopped": after == before}
            # resume
            await b.evaluate("document.getElementById('vid').play().catch(()=>{})", page, await_promise=False)
            await asyncio.sleep(3.0)
            resumed = (await get_activity(b, session)).get("videoFramesScanned", 0)
            report["lifecycle_resume"] = {"frames_after_resume": resumed, "resumed": resumed > after}
            # remove element
            await b.evaluate("const _v=document.getElementById('vid'); if(_v) _v.remove();", page, await_promise=False)
            await asyncio.sleep(1.0)
            before_rm = (await get_activity(b, session)).get("videoFramesScanned", 0)
            await asyncio.sleep(3.0)
            after_rm = (await get_activity(b, session)).get("videoFramesScanned", 0)
            report["lifecycle_remove"] = {"before": before_rm, "after": after_rm, "stopped": after_rm == before_rm}
            try:
                await screenshot(b, page, f"ai-video-cleanup-{browser_name}.png")
            except Exception:
                pass
            await close_page(b, tid)
            await asyncio.sleep(1)

            # ---- Cross-origin NO CORS ----
            # second server without CORS
            srv_cross = start_server(video_bytes, "", video_html_same, IMAGE_HTML, cors_mode="none")
            port_cross = srv_cross.server_address[1]
            # video element pointing to cross origin, no crossOrigin attr
            cross_html = VIDEO_HTML_TMPL.replace('__ATTRS__', f'id="vid" src="http://127.0.0.1:{port_cross}/video.webm" autoplay muted loop playsinline').replace('__SETUP__', 'v.play().catch(()=>{});')
            srv_cross.video_html = cross_html
            await reset_activity(b, session)
            tid, page = await open_page(b, f"{base_same}/x.html" if False else f"http://127.0.0.1:{port_same}/placeholder.html")
            # We need a page on same origin hosting a video pointing cross-origin.
            # Serve a page on same origin that embeds cross-origin video.
            # Use data URL page via navigation to a constructed URL? Instead, inject.
            await close_page(b, tid)
            # Create a local html file content served by same server with cross-origin video
            cross_page_html = f'''<!doctype html><meta charset="utf-8"><body style="margin:0">
<video id="vid" src="http://127.0.0.1:{port_cross}/video.webm" autoplay muted loop playsinline style="width:320px;height:240px"></video>
<script>document.getElementById('vid').play().catch(()=>{{}});</script>
</body>'''
            srv_same_crosspage = srv_same
            # temporarily override handler by adding route via query? Simpler: write to a temp and serve via file? 
            # We'll inject via page evaluate after loading any page.
            base_act = await get_activity(b, session)
            base_frames = base_act.get("videoFramesScanned", 0)
            base_unavail = base_act.get("unavailableCaptures", 0)
            base_failed = base_act.get("failedInference", 0)
            tid, page = await open_page(b, f"{base_same}/image.html")
            # inject video element
            await b.evaluate(f'''(() => {{
              const v = document.createElement('video');
              v.id = 'crossvid';
              v.src = 'http://127.0.0.1:{port_cross}/video.webm';
              v.autoplay = true; v.muted = true; v.loop = true; v.playsInline = true;
              v.style.width='320px'; v.style.height='240px';
              document.body.appendChild(v);
              v.play().catch(()=>{{}});
            }})()''', page, await_promise=False)
            await wait_until(lambda: b.evaluate(
                "(() => { const v=document.getElementById('crossvid'); return !!(v && v.readyState>=2); })()",
                page, await_promise=False), timeout=15.0, step=0.3)
            await asyncio.sleep(6.0)
            try:
                await screenshot(b, page, f"ai-cross-origin-failure-{browser_name}.png")
            except Exception:
                pass
            act = await get_activity(b, session)
            report["cross_origin_no_cors"] = {
                "unavailable_captures": act.get("unavailableCaptures", 0) - base_unavail,
                "video_frames_scanned_delta": act.get("videoFramesScanned", 0) - base_frames,
                "failed_inference_delta": act.get("failedInference", 0) - base_act.get("failedInference",0),
                "passed_no_count": (act.get("videoFramesScanned", 0) - base_frames) == 0 and (act.get("unavailableCaptures", 0) - base_unavail) >= 1,
            }
            await close_page(b, tid)
            await asyncio.sleep(1)
            srv_cross.shutdown(); srv_cross.server_close()

            # ---- Cross-origin WITH CORS ----
            srv_cross2 = start_server(video_bytes, "", video_html_same, IMAGE_HTML, cors_mode="allow")
            port_cross2 = srv_cross2.server_address[1]
            await reset_activity(b, session)
            tid, page = await open_page(b, f"{base_same}/image.html")
            await b.evaluate(f'''(() => {{
              const v = document.createElement('video');
              v.id = 'corsvid';
              v.crossOrigin = 'anonymous';
              v.src = 'http://127.0.0.1:{port_cross2}/video.webm';
              v.autoplay = true; v.muted = true; v.loop = true; v.playsInline = true;
              v.style.width='320px'; v.style.height='240px';
              document.body.appendChild(v);
              v.play().catch(()=>{{}});
            }})()''', page, await_promise=False)
            await wait_until(lambda: b.evaluate(
                "(() => { const v=document.getElementById('corsvid'); return !!(v && v.readyState>=2 && v.videoWidth>0); })()",
                page, await_promise=False), timeout=15.0, step=0.3)
            async def cors_frames():
                a = await get_activity(b, session)
                return a.get("videoFramesScanned", 0) >= 1
            okc = await wait_until(cors_frames, timeout=30.0, step=0.5)
            act = await get_activity(b, session)
            report["cross_origin_cors"] = {
                "frames_scanned": act.get("videoFramesScanned", 0),
                "passed_inference": bool(okc),
            }
            await close_page(b, tid)
            srv_cross2.shutdown(); srv_cross2.server_close()

            # ---- Image E2E ----
            await reset_activity(b, session)
            tid, page = await open_page(b, f"{base_same}/image.html")
            # wait for at least a few images scanned
            async def imgs():
                a = await get_activity(b, session)
                return a.get("imagesScanned", 0) >= 3
            await wait_until(imgs, timeout=30.0, step=0.5)
            await asyncio.sleep(2.0)
            try:
                await screenshot(b, page, f"ai-image-activity-{browser_name}.png")
            except Exception:
                pass
            act = await get_activity(b, session)
            report["image_e2e"] = {
                "images_scanned": act.get("imagesScanned", 0),
                "images_flagged": act.get("imagesFlagged", 0),
                "failed_inference": act.get("failedInference", 0),
                "latency_count": act.get("latencyCount", 0),
            }
            # dynamic insert
            await b.evaluate('''(() => {
              const img = document.createElement('img');
              img.src = '/img/img128.png?dynamic=1';
              img.style.width='128px'; img.style.height='96px';
              document.body.appendChild(img);
            })()''', page, await_promise=False)
            await asyncio.sleep(6.0)
            act2 = await get_activity(b, session)
            report["image_dynamic"] = {
                "images_scanned_before": act.get("imagesScanned", 0),
                "images_scanned_after": act2.get("imagesScanned", 0),
            }
            await close_page(b, tid)

            # ---- Disable / re-enable ----
            await reset_activity(b, session)
            tid, page = await open_page(b, f"{base_same}/image.html")
            await asyncio.sleep(2.0)
            await b.evaluate("chrome.storage.local.set({settings: Object.assign((await chrome.storage.local.get('settings')).settings||{}, {enabled:false})})", page, await_promise=True) if False else None
            # use worker set via page? simpler: evaluate chrome.storage in page (content script reads storage change)
            await b.evaluate("(async () => { const s = await chrome.storage.local.get('settings'); const ns = Object.assign({}, s.settings||{}, {enabled:false}); await chrome.storage.local.set({settings: ns}); })()", session, await_promise=True)
            await asyncio.sleep(1.5)
            disabled_state = await b.evaluate("document.querySelector('#guardian-chip')?.classList.contains('guardian-chip-visible')", page, await_promise=False)
            await b.evaluate("(async () => { const s = await chrome.storage.local.get('settings'); const ns = Object.assign({}, s.settings||{}, {enabled:true}); await chrome.storage.local.set({settings: ns}); })()", session, await_promise=True)
            await asyncio.sleep(2.0)
            report["disable_reenable"] = {"disabled_chip_visible": bool(disabled_state)}
            await close_page(b, tid)

            # memory snapshot (offscreen heap not accessible easily; record process tree via psutil if available)
            try:
                import psutil
                total_rss = sum(p.info["rss"] for p in psutil.process_iter(["name","rss"]) if browser_name in (p.info["name"] or "").lower() or "chrome" in (p.info["name"] or "").lower())
                report["memory_process_tree_rss_mb"] = round(total_rss / (1024*1024), 1)
            except Exception as e:
                report["memory_process_tree_rss_mb"] = f"psutil unavailable: {e}"

        finally:
            stop(b)
        srv_same.shutdown(); srv_same.server_close()
    finally:
        shutil.rmtree(root, ignore_errors=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--browser", choices=["edge", "chrome"], default="edge")
    ap.add_argument("--out", default="")
    args = ap.parse_args()
    report = {
        "browser": args.browser,
        "generated_at": time.strftime("%Y-%m-%dT%H:%M:%S"),
        "model_sha256": MODEL_SHA,
    }
    asyncio.run(run_scenario(args.browser, report))
    out = args.out or os.path.join(HERE, f"ai_media_e2e_report_{args.browser}.json")
    with open(out, "w", encoding="utf-8") as fh:
        json.dump(report, fh, indent=2)
        fh.write("\n")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
