#!/usr/bin/env python3
"""Sprint 3 video stress test. Run from guardian folder."""
import argparse, asyncio, hashlib, json, os, shutil, subprocess, sys, tempfile, threading, time
HERE = os.path.dirname(os.path.abspath(__file__))
BASE = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import browser_smoke as bs

MODEL_SHA = "c15d8273adad2d0a92f014cc69ab2d6c311a06777a55545f2c4eb46f51911f0f"
BUILD_DIR = os.path.join(BASE, "dist", "pornguard-ai-v031-dev")
EXT_NAME = "PornGuard AI - Content Blocker"
BROWSERS = {
    "edge": [r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe", r"C:\Program Files\Microsoft\Edge\Application\msedge.exe"],
    "chrome": [r"C:\Program Files\Google\Chrome\Application\chrome.exe", r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe"],
}
def browser_path(n):
    for p in BROWSERS[n]:
        if os.path.exists(p): return p
    raise SystemExit(f"{n} not found")
def sha256_file(p):
    h = hashlib.sha256()
    with open(p, "rb") as fh:
        for c in iter(lambda: fh.read(1024*1024), b""): h.update(c)
    return h.hexdigest()

WEBM_PATH = os.path.join(tempfile.gettempdir(), "pg_synthetic.webm")
if not os.path.exists(WEBM_PATH):
    subprocess.run(["ffmpeg","-y","-f","lavfi","-i","testsrc=size=320x240:rate=10:duration=10","-c:v","libvpx-vp9","-b:v","200k","-pix_fmt","yuv420p",WEBM_PATH], capture_output=True, check=False)
VIDEO_BYTES = open(WEBM_PATH,"rb").read()

from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
class MediaHandler(BaseHTTPRequestHandler):
    def log_message(self, *a): return
    def do_GET(self):
        path = self.path.split("?")[0]
        if path == "/video.webm":
            body = VIDEO_BYTES; ctype = "video/webm"
        elif path == "/multi.html":
            body = ("""<!doctype html><meta charset=utf-8><body style=margin:0>
<video id=v1 src='/video.webm' autoplay muted loop playsinline style='width:320px;height:240px'></video>
<video id=v2 src='/video.webm' autoplay muted loop playsinline style='width:320px;height:240px'></video>
<video id=v3 src='/video.webm' autoplay muted loop playsinline style='width:320px;height:240px'></video>
<script>document.querySelectorAll('video').forEach(v=>v.play().catch(()=>{}));</script>
</body>""").encode(); ctype = "text/html; charset=utf-8"
        else:
            body = b"nf"; ctype = "text/plain"
        self.send_response(200)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

def start_server():
    srv = ThreadingHTTPServer(("127.0.0.1",0), MediaHandler)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    return srv

async def launch(bn, root, ext_dir):
    path = browser_path(bn)
    port = bs.free_port()
    profile = os.path.join(root, "profile")
    args = [path, f"--user-data-dir={profile}", f"--remote-debugging-port={port}", "--no-first-run",
            "--no-default-browser-check", "--disable-sync", "--disable-background-networking",
            "--disable-component-update", "--disable-features=Translate,MediaRouter,OptimizationHints",
            "--enable-unsafe-extension-debugging", "--headless=new", "--no-proxy-server",
            "--proxy-server=direct://", "--proxy-bypass-list=*", "--autoplay-policy=no-user-gesture-required",
            "--window-size=1280,900", "about:blank"]
    out = open(os.path.join(root,"browser.log"),"w",encoding="utf-8")
    proc = subprocess.Popen(args, stdout=out, stderr=subprocess.STDOUT)
    b = bs.Browser(proc, port, ext_dir=ext_dir)
    await b.connect()
    return b

def stop(b):
    try: b.process.terminate(); b.process.wait(timeout=15)
    except Exception: subprocess.run(["taskkill","/F","/T","/PID",str(b.process.pid)],capture_output=True,check=False)

async def get_storage(b, session, keys):
    return await b.evaluate(f"(async () => await chrome.storage.local.get({__import__('json').dumps(keys)}))()", session, await_promise=True)
async def get_activity(b, session):
    v = await b.evaluate("chrome.storage.local.get('activity').then(r=>r.activity||null)", session, await_promise=True)
    return v or {}
async def wait_until(cond, timeout=30.0, step=0.5):
    deadline = time.time() + timeout; last=None
    while time.time() < deadline:
        try: last = await cond()
        except Exception: last=None
        if last: return last
        await asyncio.sleep(step)
    return last
async def open_page(b, url):
    created = await b.send("Target.createTarget", {"url": url})
    tid = created["targetId"]; sess = await b.attach(tid)
    async def ready():
        try: return await b.evaluate("document.readyState === 'complete'", sess, await_promise=False)
        except Exception: return None
    await wait_until(ready, timeout=15.0, step=0.2)
    return tid, sess
async def close_page(b, tid):
    try: await b.send("Target.closeTarget", {"targetId": tid})
    except Exception: pass
async def reset_activity(b, session):
    await b.evaluate("(async () => { try { await chrome.runtime.sendMessage({type:'resetActivity'}); } catch(e){} })()", session, await_promise=True)
    await asyncio.sleep(0.5)

async def run(bn):
    assert os.path.isdir(BUILD_DIR)
    assert sha256_file(os.path.join(BUILD_DIR,"models","nudenet-320n.onnx")) == MODEL_SHA
    root = tempfile.mkdtemp(prefix=f"pg-vidstress-{bn}-")
    try:
        ext_dir = os.path.join(root,"ext"); shutil.copytree(BUILD_DIR, ext_dir)
        srv = start_server(); port = srv.server_address[1]; base = f"http://127.0.0.1:{port}"
        b = await launch(bn, root, ext_dir)
        try:
            ext_id, worker, session = await b.find_extension(EXT_NAME)
            for _ in range(40):
                st = await get_storage(b, session, ["ruleCount"])
                if st.get("ruleCount"): break
                await asyncio.sleep(0.5)
            await reset_activity(b, session)
            tid, page = await open_page(b, f"{base}/multi.html")
            # wait for videos ready
            await wait_until(lambda: b.evaluate("(()=>{const vs=document.querySelectorAll('video');return vs.length===3 && Array.from(vs).every(v=>v.readyState>=2 && v.videoWidth>0);})()", page, await_promise=False), timeout=20.0, step=0.3)
            # wait for at least 3 frames scanned total
            async def frames():
                a = await get_activity(b, session)
                return a.get("videoFramesScanned", 0) >= 3
            await wait_until(frames, timeout=40.0, step=0.5)
            await asyncio.sleep(2.0)
            # pause v1: other videos must keep scanning (no cross-video stop)
            await b.evaluate("document.getElementById('v1').pause()", page, await_promise=False)
            await asyncio.sleep(1.0)
            before = (await get_activity(b, session)).get("videoFramesScanned",0)
            await asyncio.sleep(3.0)
            after = (await get_activity(b, session)).get("videoFramesScanned",0)
            others_continued_on_pause = (after > before)
            # remove v2: v3 must keep scanning
            await b.evaluate("document.getElementById('v2').remove()", page, await_promise=False)
            await asyncio.sleep(1.0)
            before2 = (await get_activity(b, session)).get("videoFramesScanned",0)
            await asyncio.sleep(3.0)
            after2 = (await get_activity(b, session)).get("videoFramesScanned",0)
            others_continued_on_remove = (after2 > before2)
            act = await get_activity(b, session)
            report = {
                "browser": bn,
                "generated_at": time.strftime("%Y-%m-%dT%H:%M:%S"),
                "videos_on_page": 3,
                "video_frames_scanned": act.get("videoFramesScanned",0),
                "video_frames_flagged": act.get("videoFramesFlagged",0),
                "failed_inference": act.get("failedInference",0),
                "unavailable_captures": act.get("unavailableCaptures",0),
                "timeouts": act.get("timeouts",0),
                "queue_failures": act.get("queueFailures",0),
                "latency_count": act.get("latencyCount",0),
                "others_continued_on_pause": others_continued_on_pause,
                "others_continued_on_remove": others_continued_on_remove,
            }
            print(json.dumps(report, indent=2))
            out = os.path.join(HERE, f"ai_sprint3_video_stress_{bn}.json")
            with open(out, "w") as fh: json.dump(report, fh, indent=2)
            await close_page(b, tid)
        finally:
            stop(b)
        srv.shutdown(); srv.server_close()
    finally:
        shutil.rmtree(root, ignore_errors=True)

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--browser", choices=["edge","chrome"], default="edge")
    args = ap.parse_args()
    asyncio.run(run(args.browser))

if __name__ == "__main__":
    main()
