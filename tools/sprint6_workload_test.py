#!/usr/bin/env python3
"""Sprint 6 real-browser workload tests on the exact private ZIP.

Modes:
  images100 : 100-image workload (+ lazy, duplicate, dynamic, scrolling),
              removal-during-processing, queue saturation/recovery, restart.
  videos    : multiple-video fairness and lifecycle matrix.
  mixed     : 100 images + 3 simultaneous videos + saturation + removal.

Run from guardian/:
  python tools/sprint6_workload_test.py --zip dist/pornguard-ai-sprint6-private-owner-preview.zip \
      --browser edge --mode images100 --runs 3 --out tools/sprint6_edge_images100_report.json
"""

from __future__ import annotations

import argparse
import asyncio
import base64
import hashlib
import json
import os
import platform
import shutil
import statistics
import struct
import subprocess
import sys
import tempfile
import threading
import time
import urllib.parse
import zipfile
import zlib
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

HERE = os.path.dirname(os.path.abspath(__file__))
BASE = os.path.dirname(HERE)
if HERE not in sys.path:
    sys.path.insert(0, HERE)

import browser_smoke as bs  # noqa: E402

EXT_NAME = "PornGuard AI - Content Blocker"
MODEL_SHA = "c15d8273adad2d0a92f014cc69ab2d6c311a06777a55545f2c4eb46f51911f0f"
CHROME = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
EDGE = r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"
UNIQUE_IMAGES = 110
TOTAL_IMAGE_ELEMENTS = 125
PNG_CACHE: dict[str, bytes] = {}
_PNG_LOCK = threading.Lock()


def sha256_file(path: str) -> str:
    digest = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def png_bytes(name: str, width: int = 160, height: int = 160) -> bytes:
    with _PNG_LOCK:
        if name in PNG_CACHE:
            return PNG_CACHE[name]
    digest = hashlib.sha256(name.encode()).digest()
    rgb = (30 + digest[0] % 190, 30 + digest[1] % 190, 30 + digest[2] % 190)
    raw = b"".join(b"\x00" + bytes(rgb) * width for _ in range(height))

    def chunk(tag, data):
        return struct.pack(">I", len(data)) + tag + data + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)

    data = (
        b"\x89PNG\r\n\x1a\n"
        + chunk(b"IHDR", struct.pack(">IIBBBBB", width, height, 8, 2, 0, 0, 0))
        + chunk(b"IDAT", zlib.compress(raw))
        + chunk(b"IEND", b"")
    )
    with _PNG_LOCK:
        PNG_CACHE[name] = data
    return data


def ensure_webm() -> str:
    target = os.path.join(tempfile.gettempdir(), "pg_sprint6_synthetic.webm")
    if os.path.isfile(target) and os.path.getsize(target) > 1000:
        return target
    ffmpeg = shutil.which("ffmpeg")
    if ffmpeg:
        proc = subprocess.run(
            [ffmpeg, "-y", "-f", "lavfi", "-i", "testsrc=size=320x240:rate=10:duration=4",
             "-c:v", "libvpx-vp9", "-b:v", "150k", "-pix_fmt", "yuv420p", target],
            capture_output=True, text=True, check=False,
        )
        if proc.returncode == 0 and os.path.isfile(target) and os.path.getsize(target) > 1000:
            return target
    fallback = os.path.join(tempfile.gettempdir(), "pg_synthetic.webm")
    if os.path.isfile(fallback):
        return fallback
    raise RuntimeError("cannot create synthetic webm")


def percentile(values: list, p: float):
    if not values:
        return None
    ordered = sorted(values)
    if len(ordered) == 1:
        return ordered[0]
    rank = (len(ordered) - 1) * p
    lo = int(rank)
    hi = min(lo + 1, len(ordered) - 1)
    frac = rank - lo
    return round(ordered[lo] + (ordered[hi] - ordered[lo]) * frac, 1)


# --------------------------------------------------------------------- pages

def images_page_html(prepend_videos: bool = False) -> str:
    parts = [
        "<!doctype html><meta charset=utf-8><title>Sprint6 workload</title>",
        "<style>body{margin:0;font-family:sans-serif}#grid{display:flex;flex-wrap:wrap;width:900px;gap:8px;padding:8px}"
        "img{display:block;width:160px;height:160px}video{width:320px;height:240px}</style><body>",
    ]
    if prepend_videos:
        parts.append(
            "<div id='videos' style='position:sticky;top:0;background:#fff;z-index:5;display:flex;gap:8px;padding:8px'>"
            "<video id='v1' src='/vid/v1.webm' width='320' height='240' autoplay muted loop playsinline></video>"
            "<video id='v2' src='/vid/v2.webm' width='320' height='240' autoplay muted loop playsinline></video>"
            "<video id='v3' src='/vid/v3.webm' width='320' height='240' autoplay muted loop playsinline></video>"
            "</div><script>document.querySelectorAll('video').forEach(v=>v.play().catch(()=>{}));</script>"
        )
    parts.append("<div id='grid'>")
    for i in range(10):
        parts.append(f"<img id='img-{i:03d}' data-uid='u{i:03d}' src='/img/u{i:03d}.png' width='160' height='160' alt=''>")
        parts.append(f"<img id='dup-{i:03d}' data-uid='dupu{i:03d}' src='/img/u{i:03d}.png' width='160' height='160' alt=''>")
    for i in range(10, 80):
        parts.append(f"<img id='img-{i:03d}' data-uid='u{i:03d}' src='/img/u{i:03d}.png' width='160' height='160' alt=''>")
    for i in range(80, 90):
        parts.append(f"<img id='img-{i:03d}' data-uid='u{i:03d}' data-src='/img/u{i:03d}.png' width='160' height='160' alt=''>")
    for i in range(90, 100):
        parts.append(f"<img id='img-{i:03d}' data-uid='u{i:03d}' src='/img/u{i:03d}.png' loading='lazy' width='160' height='160' alt=''>")
    parts.append("</div><div id='dynamic-area' style='display:flex;flex-wrap:wrap;width:900px;gap:8px;padding:8px'></div>")
    parts.append(
        """<script>
window.__insertDynamic = function(){
  if(window.__inserted) return; window.__inserted = true;
  const area = document.getElementById('dynamic-area');
  for(let i=100;i<110;i++){
    const img=document.createElement('img'); img.id='dyn-'+i; img.dataset.uid='dynu'+i;
    img.src='/img/dynu'+i+'.png'; img.width=160; img.height=160; area.appendChild(img);
  }
  for(let i=10;i<15;i++){
    const img=document.createElement('img'); img.id='dyn-dup-'+i; img.dataset.uid='dyndup'+i;
    img.src='/img/u'+String(i).padStart(3,'0')+'.png'; img.width=160; img.height=160; area.appendChild(img);
  }
};
function revealLazy(){
  const h=window.innerHeight;
  document.querySelectorAll('img[data-src]').forEach(el=>{
    const r=el.getBoundingClientRect();
    if(!el.getAttribute('src') && r.top < h+800 && r.bottom > -800){ el.src=el.dataset.src; }
  });
}
window.addEventListener('scroll', revealLazy, {passive:true});
revealLazy();
window.__scrollTo = (y)=>{ window.scrollTo(0,y); revealLazy(); };
window.__lag={max:0,last:performance.now()};
setInterval(()=>{const n=performance.now(); const d=n-window.__lag.last-100; if(d>window.__lag.max) window.__lag.max=d; window.__lag.last=n;},100);
</script></body>"""
    )
    return "".join(parts)


def video_page_html(kind: str) -> str:
    if kind == "video1":
        return (
            "<!doctype html><meta charset=utf-8><title>Sprint6 video1</title>"
            "<body style='margin:0;background:#000'><video id='v1' src='/vid/v1.webm' width='320' height='240' "
            "autoplay muted loop playsinline></video>"
            "<script>document.getElementById('v1').play().catch(()=>{});</script></body>"
        )
    if kind == "videos3":
        vids = "".join(
            f"<video id='v{n}' src='/vid/v{n}.webm' width='320' height='240' autoplay muted loop playsinline></video>"
            for n in (1, 2, 3)
        )
        return (
            "<!doctype html><meta charset=utf-8><title>Sprint6 videos3</title>"
            f"<body style='margin:0;background:#000;display:flex;gap:4px'>{vids}"
            "<script>document.querySelectorAll('video').forEach(v=>v.play().catch(()=>{}));</script></body>"
        )
    if kind == "videomixstates":
        return (
            "<!doctype html><meta charset=utf-8><title>Sprint6 video states</title>"
            "<body style='margin:0;background:#000;display:flex;gap:4px'>"
            "<video id='v1' src='/vid/v1.webm' width='320' height='240' autoplay muted loop playsinline></video>"
            "<video id='v2' src='/vid/v2.webm' width='320' height='240' muted playsinline></video>"
            "<video id='v3' src='/vid/v3.webm' width='320' height='240' autoplay muted loop playsinline></video>"
            "<script>document.getElementById('v1').play().catch(()=>{});document.getElementById('v3').play().catch(()=>{});</script></body>"
        )
    if kind == "videonav":
        return (
            "<!doctype html><meta charset=utf-8><title>Sprint6 videonav</title>"
            "<body style='margin:0;background:#000'><video id='v1' src='/vid/v1.webm' width='320' height='240' "
            "autoplay muted loop playsinline></video>"
            "<script>document.getElementById('v1').play().catch(()=>{});</script></body>"
        )
    return "<!doctype html><meta charset=utf-8><title>plain</title><body>plain page</body>"


def removal_page_html() -> str:
    imgs = [
        f"<img id='slow-{i}' src='/slow/slow{i}.png' width='160' height='160' alt=''>" for i in range(4)
    ] + [
        f"<img id='fast-{i}' src='/img/fast{i}.png' width='160' height='160' alt=''>" for i in range(2)
    ]
    return (
        "<!doctype html><meta charset=utf-8><title>Sprint6 removal</title>"
        "<body style='margin:0;display:flex;flex-wrap:wrap;gap:8px'>" + "".join(imgs) + "</body>"
    )


def recovery_page_html(n: int, prefix: str) -> str:
    imgs = "".join(
        f"<img id='{prefix}-{i}' src='/img/{prefix}{i}.png' width='160' height='160' alt=''>" for i in range(n)
    )
    return "<!doctype html><meta charset=utf-8><title>recovery</title><body style='margin:0'>" + imgs + "</body>"


class FixtureHandler(BaseHTTPRequestHandler):
    def log_message(self, fmt, *args):
        return

    def do_GET(self):
        parsed = urllib.parse.urlparse(self.path)
        path = parsed.path
        srv = self.server
        dest = (self.headers.get("Sec-Fetch-Dest", "") or "").lower()
        is_page_media = dest == "image"
        if path.startswith("/slow/") or path.startswith("/img/"):
            key = (dest, bool(self.headers.get("Referer")), (self.headers.get("Origin") or "")[:24])
            with srv.lock:
                srv.image_header_summary[str(key)] = srv.image_header_summary.get(str(key), 0) + 1
        if path.startswith("/slow/"):
            if is_page_media:
                with srv.lock:
                    srv.page_image_requests.append(path)
            else:
                # Delay only extension inference fetches so removal is deterministic.
                with srv.lock:
                    srv.slow_requests.append(path)
                    srv.image_requests.append(path)
                time.sleep(1.5)
            body, ctype = png_bytes(path.rsplit("/", 1)[-1]), "image/png"
        elif path.startswith("/img/"):
            with srv.lock:
                if is_page_media:
                    srv.page_image_requests.append(path)
                else:
                    srv.image_requests.append(path)
            body, ctype = png_bytes(path.rsplit("/", 1)[-1]), "image/png"
        elif path.startswith("/vid/"):
            with srv.lock:
                srv.video_requests.append(path)
            body, ctype = srv.video_bytes, "video/webm"
        elif path == "/recover":
            q = urllib.parse.parse_qs(parsed.query)
            n = int(q.get("n", ["5"])[0])
            prefix = q.get("prefix", ["rec"])[0]
            body, ctype = recovery_page_html(n, prefix).encode(), "text/html; charset=utf-8"
        elif path.startswith("/page/"):
            name = path[len("/page/"):]
            page = srv.pages.get(name)
            if page is None and name.endswith(".html"):
                page = srv.pages.get(name[:-5])
            if page is None:
                self.send_response(404)
                self.end_headers()
                return
            body, ctype = page.encode(), "text/html; charset=utf-8"
        else:
            self.send_response(404)
            self.end_headers()
            return
        self.send_response(200)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        try:
            self.wfile.write(body)
        except Exception:
            pass


class QuietServer(ThreadingHTTPServer):
    daemon_threads = True
    request_queue_size = 256
    allow_reuse_address = True

    def handle_error(self, request, client_address):
        return


def build_pages(video_bytes: bytes):
    return {
        "images100": images_page_html(False),
        "mixed": images_page_html(True),
        "video1": video_page_html("video1"),
        "videos3": video_page_html("videos3"),
        "videomixstates": video_page_html("videomixstates"),
        "videonav": video_page_html("videonav"),
        "plain": video_page_html("plain"),
        "removal": removal_page_html(),
    }


# ------------------------------------------------------------------- helpers

async def wait_until(fn, timeout=30.0, step=0.4):
    deadline = time.time() + timeout
    last = None
    while time.time() < deadline:
        try:
            last = await fn()
        except Exception:
            last = None
        if last:
            return last
        await asyncio.sleep(step)
    return last


async def js(browser, session, expr, await_promise=False):
    return await browser.evaluate(expr, session, await_promise=await_promise)


async def open_target(browser, url):
    created = await browser.send("Target.createTarget", {"url": url})
    tid = created["targetId"]
    sess = await browser.attach(tid)
    try:
        # A new tab can start hidden in headless mode. Content scanning is
        # paused on hidden tabs by design, so make the fixture page active.
        await browser.send("Target.activateTarget", {"targetId": tid})
    except Exception:
        pass
    return tid, sess


async def close_target(browser, tid):
    try:
        await browser.send("Target.closeTarget", {"targetId": tid})
    except Exception:
        pass


async def state_of(browser, dash):
    res = await browser.evaluate(
        "(async()=>{const r=await chrome.storage.local.get(['activity','pageWorkload','ruleMode','ruleCount']);"
        "let s={};try{s=(await chrome.runtime.sendMessage({type:'engineStatus'}))||{};}catch(e){s={error:String(e)};}"
        "return {activity:r.activity||null,pageWorkload:r.pageWorkload||null,ruleMode:r.ruleMode||'',ruleCount:r.ruleCount||0,engine:s};})()",
        dash,
        await_promise=True,
    )
    return res if isinstance(res, dict) else {}


async def reset_activity(browser, dash):
    try:
        await browser.evaluate("chrome.runtime.sendMessage({type:'resetActivity'})", dash, await_promise=True)
    except Exception:
        pass
    await asyncio.sleep(0.4)


async def heap_snapshot(browser, ext_id):
    out = {"targets": {}, "extensionJsHeapUsedBytes": 0, "method": "CDP Runtime.getHeapUsage on extension targets; excludes WASM linear memory, native model buffers and whole-browser process memory"}
    total = 0
    try:
        targets = await browser.targets()
    except Exception as exc:
        out["error"] = str(exc)[:160]
        return out
    for target in targets:
        url = target.get("url", "")
        if not url.startswith(f"chrome-extension://{ext_id}/"):
            continue
        name = url.rsplit("/", 1)[-1].split("?")[0] or url
        if name not in ("offscreen.html", "dashboard.html", "background.js"):
            continue
        try:
            sess = await browser.attach(target["targetId"])
            res = await browser.send("Runtime.getHeapUsage", {}, session=sess)
            used = res.get("usedSize")
            out["targets"][name] = {"usedBytes": used, "totalBytes": res.get("totalSize")}
            if isinstance(used, (int, float)):
                total += int(used)
        except Exception as exc:
            out["targets"][name] = {"error": str(exc)[:140]}
    out["extensionJsHeapUsedBytes"] = total
    return out


async def scroll_workload(browser, page_session, insert_dynamic=True):
    height = await js(browser, page_session, "document.documentElement.scrollHeight")
    max_y = max(int(height) - int(await js(browser, page_session, "window.innerHeight") or 900), 0)
    steps = list(range(0, max_y + 1, 500))
    if not steps or steps[-1] != max_y:
        steps.append(max_y)
    for index, y in enumerate(steps):
        await js(browser, page_session, f"window.__scrollTo && window.__scrollTo({y})")
        if insert_dynamic and index == 2:
            await js(browser, page_session, "window.__insertDynamic && window.__insertDynamic()")
        await asyncio.sleep(0.12)
    await asyncio.sleep(1.2)
    # Rapid second pass to stress repeated sweep scheduling.
    height = await js(browser, page_session, "document.documentElement.scrollHeight")
    max_y = max(int(height) - 900, 0)
    for y in range(0, max_y + 1, 900):
        await js(browser, page_session, f"window.__scrollTo && window.__scrollTo({y})")
        await asyncio.sleep(0.06)
    await js(browser, page_session, f"window.__scrollTo && window.__scrollTo({max_y})")
    await asyncio.sleep(1.2)
    await js(browser, page_session, "window.__scrollTo && window.__scrollTo(0)")
    await asyncio.sleep(0.8)


def parse_image_counts(requests):
    counts = {}
    for path in requests:
        name = path.rsplit("/", 1)[-1]
        counts[name] = counts.get(name, 0) + 1
    return counts


async def dom_image_states(browser, session, fetched_names):
    items = await js(
        browser,
        session,
        "Array.from(document.querySelectorAll('img')).map(el=>({id:el.id||'',url:el.currentSrc||el.src||'',mark:el.dataset.guardian||''}))",
    )
    states = {}
    unexplained = []
    for item in items or []:
        url = item.get("url", "")
        name = url.rsplit("/", 1)[-1] if "/" in url else url
        if "/slow/" in url:
            name = "slow/" + name
        mark = item.get("mark", "")
        if mark:
            state = "flagged_" + mark
        elif name in fetched_names:
            state = "scanned_safe_or_deduplicated_by_url"
        else:
            state = "not_processed"
            unexplained.append({"id": item.get("id"), "url": url})
        states[state] = states.get(state, 0) + 1
    return {"totalElements": len(items or []), "states": states, "unexplained": unexplained}


# ------------------------------------------------------------------- session

def log(msg):
    print(f"[{time.strftime('%H:%M:%S')}] {msg}", flush=True)


async def start_session(report, args, run_index, mode, webm_path, servers):
    log(f"start_session mode={mode} run={run_index} browser={args.browser}")
    exe = CHROME if args.browser == "chrome" else EDGE
    bs.edge_path = lambda: exe
    root = tempfile.mkdtemp(prefix=f"pg-s6-{mode}-{args.browser}-r{run_index}-")
    extract = os.path.join(root, "extension")
    os.makedirs(extract)
    with zipfile.ZipFile(args.zip) as zf:
        zf.extractall(extract)
    profile_root = os.path.join(root, "profile-root")
    os.makedirs(profile_root, exist_ok=True)
    browser = bs.new_browser(profile_root, extract, False, True)
    await browser.connect()
    diag = await browser.send("Browser.getVersion")
    log("browser connected; finding extension")
    ext_id, _worker, _ws = await browser.find_extension(EXT_NAME, timeout=60.0)
    log(f"extension found id={ext_id}")
    dash_tid, dash = await open_target(browser, f"chrome-extension://{ext_id}/dashboard.html")
    await wait_until(lambda: js(browser, dash, "document.readyState==='complete' && document.querySelectorAll('nav button[data-section]').length>0"), timeout=20.0)
    status = await state_of(browser, dash)
    if not (status.get("engine") or {}).get("ready"):
        try:
            await browser.evaluate("chrome.runtime.sendMessage({type:'warmUp'})", dash, await_promise=True)
        except Exception:
            pass
    log("waiting for runtime Ready")
    ready_engine = None
    deadline = time.time() + 150.0
    while time.time() < deadline:
        st = await state_of(browser, dash)
        eng = st.get("engine") or {}
        if eng.get("ready") is True:
            ready_engine = eng
            break
        await asyncio.sleep(0.5)
    log(f"runtime Ready={bool(ready_engine)} provider={(ready_engine or {}).get('provider')}")
    report["warmup"] = {
        "ready": bool(ready_engine),
        "provider": (ready_engine or {}).get("provider"),
        "modelFree": (ready_engine or {}).get("modelFree"),
        "runtime": (ready_engine or {}).get("runtime"),
    }
    return {
        "browser": browser,
        "root": root,
        "extract": extract,
        "profile_root": profile_root,
        "profile": os.path.join(profile_root, "profile"),
        "ext_id": ext_id,
        "dash_tid": dash_tid,
        "dash": dash,
        "exe": exe,
        "diagnostics": diag,
    }


def kill_profile_processes(profile_root):
    """Stop only msedge/chrome processes whose command line uses this temp profile."""
    script = (
        "$ErrorActionPreference='SilentlyContinue';"
        "$t=Get-CimInstance Win32_Process -Filter \"Name='msedge.exe' OR Name='chrome.exe'\" | "
        "Where-Object { $_.CommandLine -and $_.CommandLine.Contains($env:PG_PROFILE_ROOT) };",
        "foreach($p in $t){ Stop-Process -Id $p.ProcessId -Force; Write-Output $p.ProcessId }"
    )
    env = dict(os.environ)
    env["PG_PROFILE_ROOT"] = profile_root
    try:
        res = subprocess.run(
            ["powershell.exe", "-NoProfile", "-Command", " ".join(script)],
            capture_output=True, text=True, env=env, timeout=30, check=False,
        )
        stopped = [x.strip() for x in (res.stdout or "").splitlines() if x.strip()]
        if stopped:
            log(f"profile cleanup stopped PIDs: {','.join(stopped)}")
    except Exception as exc:
        log(f"profile cleanup error: {exc!r}")


async def stop_browser_cleanly(browser, profile_root=""):
    """Stop the whole launched browser process tree and release its profile."""
    pid = browser.process.pid
    try:
        res = subprocess.run(
            ["taskkill", "/F", "/T", "/PID", str(pid)],
            capture_output=True, text=True, check=False,
        )
        log(f"taskkill pid={pid} rc={res.returncode} out={(res.stdout or '').strip()[:120]} err={(res.stderr or '').strip()[:120]}")
    except Exception as exc:
        log(f"taskkill pid={pid} error: {exc!r}")
    try:
        browser.process.wait(timeout=10)
    except Exception:
        try:
            browser.process.terminate()
            browser.process.wait(timeout=5)
        except Exception:
            pass
    if profile_root:
        kill_profile_processes(profile_root)
    await asyncio.sleep(2.0)


async def shutdown_session(ctx, servers=None):
    browser = ctx.get("browser")
    if browser is not None:
        try:
            await stop_browser_cleanly(browser, ctx.get("profile_root", ""))
        except Exception:
            pass
    for srv in servers or []:
        try:
            srv.shutdown()
            srv.server_close()
        except Exception:
            pass
    shutil.rmtree(ctx.get("root", ""), ignore_errors=True)


# ------------------------------------------------------------ images phases

async def run_images_phase(ctx, report, server, timeout_s=300.0):
    browser, dash = ctx["browser"], ctx["dash"]
    base = f"http://127.0.0.1:{server.server_address[1]}"
    await reset_activity(browser, dash)
    with server.lock:
        server.image_requests.clear()
        server.slow_requests.clear()
        server.page_image_requests.clear()
        server.image_header_summary.clear()
    heap_before = await heap_snapshot(browser, ctx["ext_id"])
    state0 = await state_of(browser, dash)
    engine0 = state0.get("engine") or {}
    t0 = time.time()
    page_tid, page = await open_target(browser, f"{base}/page/images100.html")
    loaded = await wait_until(lambda: js(browser, page, "document.readyState==='complete' && document.querySelectorAll('img').length>=105"), timeout=15.0)
    if not loaded:
        raise RuntimeError("images fixture page did not load with images")
    log("images page open")
    await asyncio.sleep(0.5)

    samples = []
    first_inference = None
    last_sample_time = 0.0

    async def sample(tag="run"):
        nonlocal last_sample_time
        st = await state_of(browser, dash)
        a = st.get("activity") or {}
        w = (st.get("pageWorkload") or {}).get("images") or {}
        eng = st.get("engine") or {}
        entry = {
            "t": round(time.time() - t0, 2),
            "imagesScanned": a.get("imagesScanned", 0),
            "videoFramesScanned": a.get("videoFramesScanned", 0),
            "failedInference": a.get("failedInference", 0),
            "queueFailures": a.get("queueFailures", 0),
            "engineQueue": eng.get("queue"),
            "scheduled": w.get("scheduled", 0),
            "completed": w.get("completed", 0),
            "deduped": w.get("deduped", 0),
            "pending": w.get("pending", 0),
            "inFlight": w.get("inFlight", 0),
            "tag": tag,
        }
        if time.time() - last_sample_time > 1.8:
            last_sample_time = time.time()
            entry["heap"] = (await heap_snapshot(browser, ctx["ext_id"])).get("extensionJsHeapUsedBytes")
        return st, entry

    # scroll with periodic samples
    height = await js(browser, page, "document.documentElement.scrollHeight")
    max_y = max(int(height) - 900, 0)
    steps = list(range(0, max_y + 1, 500))
    if not steps or steps[-1] != max_y:
        steps.append(max_y)
    for index, y in enumerate(steps):
        await js(browser, page, f"window.__scrollTo && window.__scrollTo({y})")
        if index == 2:
            await js(browser, page, "window.__insertDynamic && window.__insertDynamic()")
        await asyncio.sleep(0.12)
        if index % 3 == 0:
            st, sample_entry = await sample("scroll")
            samples.append(sample_entry)
            a = st.get("activity") or {}
            if first_inference is None and a.get("imagesScanned", 0) >= 1:
                first_inference = a.get("latencyLastMs")
    await asyncio.sleep(1.2)
    height = await js(browser, page, "document.documentElement.scrollHeight")
    max_y = max(int(height) - 900, 0)
    for y in range(0, max_y + 1, 900):
        await js(browser, page, f"window.__scrollTo && window.__scrollTo({y})")
        await asyncio.sleep(0.06)
    await js(browser, page, f"window.__scrollTo && window.__scrollTo({max_y})")
    await asyncio.sleep(1.2)
    await js(browser, page, "window.__scrollTo && window.__scrollTo(0)")
    await asyncio.sleep(0.6)
    _st_scroll = await state_of(browser, dash)
    log(f"scroll done activity={json.dumps((_st_scroll.get('activity') or {}))[:300]} workload={json.dumps(((_st_scroll.get('pageWorkload') or {}).get('images') or {}))[:300]}")

    def is_complete(st):
        a = st.get("activity") or {}
        w = (st.get("pageWorkload") or {}).get("images") or {}
        eng = st.get("engine") or {}
        return (
            a.get("imagesScanned", 0) >= UNIQUE_IMAGES
            and w.get("completed", 0) >= TOTAL_IMAGE_ELEMENTS
            and w.get("pending", 0) == 0
            and w.get("inFlight", 0) == 0
            and int(eng.get("queue") or 0) == 0
        )

    timed_out = False
    final_state = None
    deadline = time.time() + timeout_s
    last_log = 0.0
    while time.time() < deadline:
        st = await state_of(browser, dash)
        final_state = st
        a = st.get("activity") or {}
        if first_inference is None and a.get("imagesScanned", 0) >= 1:
            first_inference = a.get("latencyLastMs")
        if time.time() - last_log >= 10.0:
            last_log = time.time()
            log(f"wait t={round(time.time()-t0,1)} scanned={a.get('imagesScanned')} failed={a.get('failedInference')} qf={a.get('queueFailures')} engQueue={(st.get('engine') or {}).get('queue')} workload={json.dumps((st.get('pageWorkload') or {}).get('images') or {})[:240]}")
        if is_complete(st):
            await asyncio.sleep(0.8)
            final_state = await state_of(browser, dash)
            break
        if time.time() - last_sample_time > 1.8:
            _, sample_entry = await sample("wait")
            samples.append(sample_entry)
        await asyncio.sleep(0.4)
    else:
        timed_out = True
    log(f"wait loop ended timed_out={timed_out} t={round(time.time()-t0,1)}")
    completion_time = round(time.time() - t0, 2)
    await asyncio.sleep(0.6)
    final_state = await state_of(browser, dash)
    heap_after = await heap_snapshot(browser, ctx["ext_id"])
    lag = await js(browser, page, "window.__lag ? window.__lag.max : null")
    activity = final_state.get("activity") or {}
    workload = (final_state.get("pageWorkload") or {}).get("images") or {}
    engine = final_state.get("engine") or {}
    runtime = engine.get("runtime") or {}
    with server.lock:
        requests = list(server.image_requests)
        page_requests = list(server.page_image_requests)
        header_summary = dict(server.image_header_summary)
    counts = parse_image_counts(requests)
    fetched_names = set(counts.keys())
    dom_states = await dom_image_states(browser, page, fetched_names)
    await close_target(browser, page_tid)

    latencies = runtime.get("latencySamplesMs") or []
    duplicates = {name: count for name, count in counts.items() if count > 1}
    expected_names = {f"u{i:03d}.png" for i in range(100)} | {f"dynu{i}.png" for i in range(100, 110)}
    missing_names = sorted(expected_names - fetched_names)
    unexpected_names = sorted(fetched_names - expected_names)

    perf = {
        "cold_init_ms": ((runtime.get("initialization") or {}).get("ms")),
        "init_outcome": (runtime.get("initialization") or {}).get("outcome"),
        "first_inference_latency_ms": first_inference,
        "latency_sample_count": len(latencies),
        "latency_p50_ms": percentile(latencies, 0.50),
        "latency_p95_ms": percentile(latencies, 0.95),
        "latency_p99_ms": percentile(latencies, 0.99),
        "latency_min_ms": min(latencies) if latencies else None,
        "latency_max_ms": max(latencies) if latencies else None,
        "queue_wait_avg_ms": runtime.get("queueWaitAvgMs"),
        "queue_wait_max_ms": runtime.get("queueWaitMaxMs"),
        "queue_wait_count": runtime.get("queueWaitCount"),
        "completion_time_s": completion_time,
        "unique_scans_per_minute": round(UNIQUE_IMAGES / (completion_time / 60.0), 1) if completion_time else None,
        "engine_inference_completed": runtime.get("inferenceCompleted"),
        "engine_inference_failed": runtime.get("inferenceFailed"),
        "engine_timeouts": runtime.get("timeouts"),
        "engine_queue_failures": runtime.get("queueFailures"),
        "browser_responsiveness_max_lag_ms": lag,
    }
    phase = {
        "timed_out": timed_out,
        "completion_time_s": completion_time,
        "page_workload": workload,
        "activity": activity,
        "engine_runtime": runtime,
        "request_accounting": {
            "extension_classification_fetches": len(requests),
            "page_image_element_loads": len(page_requests),
            "total_image_http_requests": len(requests) + len(page_requests),
            "unique_urls_fetched": len(fetched_names),
            "expected_unique_urls": UNIQUE_IMAGES,
            "duplicate_fetch_urls": duplicates,
            "missing_expected_urls": missing_names,
            "unexpected_urls": unexpected_names,
            "per_url_fetch_is_one": all(v == 1 for v in counts.values()),
            "request_header_summary": header_summary,
        },
        "dom_element_states": dom_states,
        "performance": perf,
        "memory": {
            "heap_before": heap_before,
            "heap_during_samples": [s.get("heap") for s in samples if s.get("heap") is not None],
            "heap_after": heap_after,
            "heap_growth_after_minus_before_bytes": (heap_after.get("extensionJsHeapUsedBytes", 0) - heap_before.get("extensionJsHeapUsedBytes", 0)),
            "limitation": "Extension target JS heap only. Native WASM linear memory and model buffers are not exposed. Whole-browser process memory is not labeled as extension memory.",
        },
        "timeline": samples,
        "dom_unexplained_count": len(dom_states.get("unexplained") or []),
    }
    report["images_workload"] = phase
    return phase


async def run_removal_phase(ctx, report, server, baselines):
    browser, dash = ctx["browser"], ctx["dash"]
    base = f"http://127.0.0.1:{server.server_address[1]}"
    await reset_activity(browser, dash)
    with server.lock:
        server.slow_requests.clear()
        server.image_requests.clear()
        server.page_image_requests.clear()
        server.image_header_summary.clear()
    tid, page = await open_target(browser, f"{base}/page/removal.html")
    loaded = await wait_until(lambda: js(browser, page, "document.readyState!=='loading' && document.querySelectorAll('img').length===6"), timeout=15.0)
    if not loaded:
        raise RuntimeError("removal fixture page did not load")
    # Wait until delayed extension fetches are in flight, then remove two slow elements.
    await wait_until(lambda: _slow_started(server), timeout=10.0, step=0.05)
    await asyncio.sleep(0.15)
    await js(browser, page, "['slow-0','slow-1'].forEach(id=>{const el=document.getElementById(id); if(el) el.remove();});")
    await wait_until(lambda: _removal_done(browser, dash), timeout=40.0, step=0.4)
    await asyncio.sleep(1.0)
    st = await state_of(browser, dash)
    w = (st.get("pageWorkload") or {}).get("images") or {}
    a = st.get("activity") or {}
    marks = await js(browser, page, "Array.from(document.querySelectorAll('img')).map(el=>({id:el.id, mark:el.dataset.guardian||'', cls:el.className||''}))")
    await close_target(browser, tid)
    phase = {"page_workload": w, "activity": a, "remaining_element_marks": marks}
    report["removal_phase"] = phase
    return phase


async def _slow_started(server):
    with server.lock:
        return len(server.slow_requests) > 0


async def _workload_idle(browser, dash):
    st = await state_of(browser, dash)
    w = (st.get("pageWorkload") or {}).get("images") or {}
    eng = st.get("engine") or {}
    return w.get("pending", 0) == 0 and w.get("inFlight", 0) == 0 and int(eng.get("queue") or 0) == 0


async def _removal_done(browser, dash):
    st = await state_of(browser, dash)
    w = (st.get("pageWorkload") or {}).get("images") or {}
    if w.get("discovered") != 6 or w.get("scheduled") != 6:
        return None
    total = (w.get("completed", 0) + w.get("removedBeforeDispatch", 0)
             + w.get("removedDuringProcessing", 0) + w.get("failed", 0) + w.get("terminalFailures", 0))
    if w.get("pending", 0) == 0 and w.get("inFlight", 0) == 0 and total == 6:
        return w
    return None


async def run_saturation_phase(ctx, report, server):
    browser, dash = ctx["browser"], ctx["dash"]
    base = f"http://127.0.0.1:{server.server_address[1]}"
    before = await state_of(browser, dash)
    a0 = before.get("activity") or {}
    data_url = "data:image/png;base64," + base64.b64encode(png_bytes("burst")).decode()
    burst = await browser.evaluate(
        f"(async()=>{{const dataUrl={json.dumps(data_url)};const jobs=Array.from({{length:24}},()=>chrome.runtime.sendMessage({{type:'classifyData',dataUrl,mediaKind:'image'}}).catch(e=>({{error:'send-failed',reason:String(e)}})));const out=await Promise.all(jobs);return out.map(r=>({{error:r&&r.error||'',verdict:r&&r.verdict||'',reason:r&&r.reason||''}}));}})()",
        dash,
        await_promise=True,
    ) or []
    busy = sum(1 for r in burst if r.get("error") == "busy")
    ok = sum(1 for r in burst if r.get("verdict") == "safe")
    other = [r for r in burst if r.get("error") not in ("busy", "") or r.get("verdict") not in ("safe", "")]
    # wait queue drains
    await wait_until(lambda: _engine_queue_empty(browser, dash), timeout=30.0, step=0.3)
    await asyncio.sleep(0.8)
    after_burst = await state_of(browser, dash)
    a1 = after_burst.get("activity") or {}
    runtime = (after_burst.get("engine") or {}).get("runtime") or {}

    # recovery: fresh page with 8 new images after saturation
    await reset_activity(browser, dash)
    tid, page = await open_target(browser, f"{base}/recover?n=8&prefix=rec")
    await wait_until(lambda: _recovery_done(browser, dash, 8), timeout=30.0, step=0.4)
    await asyncio.sleep(0.6)
    st = await state_of(browser, dash)
    w = (st.get("pageWorkload") or {}).get("images") or {}
    a2 = st.get("activity") or {}
    await close_target(browser, tid)
    phase = {
        "burst_requests": len(burst),
        "busy_responses": busy,
        "safe_responses": ok,
        "other_responses": other[:5],
        "activity_queue_failures_delta": a1.get("queueFailures", 0) - a0.get("queueFailures", 0),
        "activity_failed_inference_delta": a1.get("failedInference", 0) - a0.get("failedInference", 0),
        "runtime_busy_counter": runtime.get("queueFailures"),
        "runtime_queue_wait_max_ms": runtime.get("queueWaitMaxMs"),
        "recovery_page": {"page_workload": w, "activity": a2},
    }
    report["saturation_phase"] = phase
    return phase


async def _engine_queue_empty(browser, dash):
    st = await state_of(browser, dash)
    return int((st.get("engine") or {}).get("queue") or 0) == 0


async def _recovery_done(browser, dash, expected):
    st = await state_of(browser, dash)
    w = (st.get("pageWorkload") or {}).get("images") or {}
    a = st.get("activity") or {}
    return a.get("imagesScanned", 0) >= expected and w.get("completed", 0) >= expected and w.get("pending", 0) == 0 and w.get("inFlight", 0) == 0


async def run_restart_phase(ctx, report):
    browser = ctx["browser"]
    base_url = report.get("base_url", "")
    await stop_browser_cleanly(browser, ctx["profile_root"])
    browser2 = None
    for attempt in (1, 2, 3):
        browser2 = bs.new_browser(ctx["profile_root"], ctx["extract"], False, True)
        log(f"restart browser launched attempt={attempt}")
        try:
            await browser2.connect()
            diag = await browser2.send("Browser.getVersion")
            ext_id, _worker_target, worker = await browser2.find_extension(EXT_NAME, timeout=45.0)
            if attempt > 1:
                report["restart_attempts_used"] = attempt
            break
        except Exception as exc:
            log(f"restart attempt {attempt} failed: {exc!r}")
            await stop_browser_cleanly(browser2, ctx["profile_root"])
            await asyncio.sleep(2.0)
            if attempt == 3:
                raise
    if browser2 is None:
        raise RuntimeError("restart browser failed to start")
    dash_tid, dash = await open_target(browser2, f"chrome-extension://{ext_id}/dashboard.html")
    await wait_until(lambda: js(browser2, dash, "document.readyState==='complete' && document.querySelectorAll('nav button[data-section]').length>0"), timeout=20.0)
    ctx["browser"] = browser2
    ctx["ext_id"] = ext_id
    ctx["dash"] = dash
    ctx["dash_tid"] = dash_tid
    rules = await wait_until(lambda: _rules_ready(browser2, dash), timeout=30.0, step=0.5)
    st = await state_of(browser2, dash)
    if not (st.get("engine") or {}).get("ready"):
        try:
            await browser2.evaluate("chrome.runtime.sendMessage({type:'warmUp'})", dash, await_promise=True)
        except Exception:
            pass
    ready = await wait_until(lambda: _engine_ready(browser2, dash), timeout=120.0, step=0.5)
    await reset_activity(browser2, dash)
    tid, page = await open_target(browser2, f"{base_url}/recover?n=5&prefix=restart")
    await wait_until(lambda: _recovery_done(browser2, dash, 5), timeout=30.0, step=0.4)
    await asyncio.sleep(0.6)
    st2 = await state_of(browser2, dash)
    w = (st2.get("pageWorkload") or {}).get("images") or {}
    a = st2.get("activity") or {}
    await close_target(browser2, tid)
    phase = {
        "browser_version_after_restart": diag.get("product"),
        "extension_id_after_restart": ext_id,
        "rules_after_restart": rules,
        "engine_ready_after_restart": bool(ready),
        "recovery_page": {"page_workload": w, "activity": a},
    }
    report["restart_phase"] = phase
    return phase


async def _engine_ready(browser, dash):
    st = await state_of(browser, dash)
    return (st.get("engine") or {}).get("ready") is True


async def _rules_ready(browser, dash):
    st = await state_of(browser, dash)
    if int(st.get("ruleCount") or 0) > 0:
        return {"ruleMode": st.get("ruleMode"), "ruleCount": st.get("ruleCount")}
    return None


# ------------------------------------------------------------ videos phases

def video_summary(state):
    vids = (state.get("pageWorkload") or {}).get("videos") or []
    return vids


async def wait_videos(browser, dash, predicate, timeout=30.0, step=0.4):
    async def check():
        st = await state_of(browser, dash)
        vids = video_summary(st)
        return vids if predicate(vids, st) else None
    return await wait_until(check, timeout=timeout, step=step)


async def run_videos_mode(ctx, report, server):
    browser, dash = ctx["browser"], ctx["dash"]
    base = f"http://127.0.0.1:{server.server_address[1]}"
    phases = {}

    # 1. One playing video
    await reset_activity(browser, dash)
    tid, page = await open_target(browser, f"{base}/page/video1.html")
    vids = await wait_videos(browser, dash, lambda v, s: v and v[0].get("framesCompleted", 0) >= 2, timeout=25.0)
    await asyncio.sleep(2.5)
    st = await state_of(browser, dash)
    phases["single_video"] = {"videos": video_summary(st), "activity": st.get("activity") or {}}
    await close_target(browser, tid)

    # 2. Three simultaneous videos + pause/resume/remove/source change
    await reset_activity(browser, dash)
    tid, page = await open_target(browser, f"{base}/page/videos3.html")
    await wait_videos(browser, dash, lambda v, s: len(v) >= 3 and all(x.get("framesCompleted", 0) >= 2 for x in v[:3]), timeout=30.0)
    st = await state_of(browser, dash)
    three_initial = video_summary(st)
    # pause v2
    await js(browser, page, "document.getElementById('v2').pause()")
    await asyncio.sleep(1.0)
    st_p0 = await state_of(browser, dash)
    await asyncio.sleep(6.0)
    st_p1 = await state_of(browser, dash)
    paused_counts = {"before": video_summary(st_p0), "after": video_summary(st_p1)}
    # resume v2
    await js(browser, page, "document.getElementById('v2').play().catch(()=>{})")
    await asyncio.sleep(1.0)
    st_r0 = await state_of(browser, dash)
    resumed = await wait_videos(
        browser, dash,
        lambda v, s: any(x.get("resumedAfterPause") and x.get("framesSent", 0) > _find_paused(v).get("framesSent", 10**9) for x in v),
        timeout=16.0,
    )
    await asyncio.sleep(0.5)
    st_r1 = await state_of(browser, dash)
    # remove v3
    await js(browser, page, "document.getElementById('v3').remove()")
    await asyncio.sleep(1.2)
    st_rm0 = await state_of(browser, dash)
    await asyncio.sleep(5.5)
    st_rm1 = await state_of(browser, dash)
    # source change on v1
    await js(browser, page, "(()=>{const v=document.getElementById('v1'); v.src='/vid/changed.webm'; v.load(); v.play().catch(()=>{});})()")
    await asyncio.sleep(8.0)
    st_sc = await state_of(browser, dash)
    phases["three_videos"] = {
        "initial": three_initial,
        "paused_window": paused_counts,
        "resume_window": {"before": video_summary(st_r0), "after": video_summary(st_r1)},
        "remove_window": {"before": video_summary(st_rm0), "after": video_summary(st_rm1)},
        "source_change": video_summary(st_sc),
        "activity": st_sc.get("activity") or {},
    }
    await close_target(browser, tid)

    # 3. Different playback states (one paused from the start)
    await reset_activity(browser, dash)
    tid, page = await open_target(browser, f"{base}/page/videomixstates.html")
    await wait_videos(browser, dash, lambda v, s: sum(1 for x in v if x.get("framesCompleted", 0) >= 1) >= 2, timeout=25.0)
    await asyncio.sleep(4.0)
    st = await state_of(browser, dash)
    phases["mixed_states"] = {"videos": video_summary(st), "activity": st.get("activity") or {}}
    await close_target(browser, tid)

    # 4. Tab hidden and restored
    await reset_activity(browser, dash)
    tid, page = await open_target(browser, f"{base}/page/video1.html")
    await wait_videos(browser, dash, lambda v, s: v and v[0].get("framesCompleted", 0) >= 1, timeout=20.0)
    other_tid, _other = await open_target(browser, f"{base}/page/plain.html")
    try:
        await browser.send("Target.activateTarget", {"targetId": other_tid})
    except Exception:
        pass
    await asyncio.sleep(0.8)
    vis_hidden = await js(browser, page, "document.visibilityState")
    await js(browser, page, "document.getElementById('v1').play().catch(()=>{})")
    await asyncio.sleep(0.5)
    st_h0 = await state_of(browser, dash)
    await asyncio.sleep(6.0)
    st_h1 = await state_of(browser, dash)
    try:
        await browser.send("Target.activateTarget", {"targetId": tid})
    except Exception:
        pass
    await asyncio.sleep(0.8)
    vis_visible = await js(browser, page, "document.visibilityState")
    await js(browser, page, "document.getElementById('v1').play().catch(()=>{})")
    st_v1 = await wait_videos(browser, dash, lambda v, s: v and v[0].get("framesCompleted", 0) > ((st_h1.get("pageWorkload") or {}).get("videos") or [{}])[0].get("framesCompleted", 0), timeout=16.0)
    phases["hidden_restored"] = {
        "visibility_when_other_tab_active": vis_hidden,
        "visibility_when_restored": vis_visible,
        "before_window": video_summary(st_h0),
        "after_hidden_window": video_summary(st_h1),
        "after_restore": video_summary(await state_of(browser, dash)),
        "resumed_after_restore": bool(st_v1),
    }

    # 5. Disable and re-enable protection on the same page
    await browser.evaluate(
        "(async()=>{const r=await chrome.storage.local.get('settings');const s=Object.assign({},r.settings||{},{enabled:false});await chrome.storage.local.set({settings:s});})()",
        dash,
        await_promise=True,
    )
    await asyncio.sleep(1.0)
    st_d0 = await state_of(browser, dash)
    await asyncio.sleep(4.5)
    st_d1 = await state_of(browser, dash)
    await browser.evaluate(
        "(async()=>{const r=await chrome.storage.local.get('settings');const s=Object.assign({},r.settings||{},{enabled:true});await chrome.storage.local.set({settings:s});})()",
        dash,
        await_promise=True,
    )
    restored = await wait_videos(browser, dash, lambda v, s: v and v[0].get("framesCompleted", 0) >= 1, timeout=22.0)
    st_e = await state_of(browser, dash)
    phases["disable_enable"] = {
        "disabled_before": video_summary(st_d0),
        "disabled_after": video_summary(st_d1),
        "disabled_activity": st_d1.get("activity") or {},
        "enabled_after": video_summary(st_e),
        "enabled_activity": st_e.get("activity") or {},
        "resumed_after_enable": bool(restored),
    }
    await close_target(browser, tid)
    await close_target(browser, other_tid)

    # 6. Cross-origin video capture unavailable, never safe
    srv_b = QuietServer(("127.0.0.1", 0), FixtureHandler)
    srv_b.lock = threading.Lock()
    srv_b.image_requests, srv_b.slow_requests, srv_b.video_requests = [], [], []
    srv_b.page_image_requests = []
    srv_b.image_header_summary = {}
    srv_b.pages = server.pages
    srv_b.video_bytes = server.video_bytes
    threading.Thread(target=srv_b.serve_forever, daemon=True).start()
    base_b = f"http://127.0.0.1:{srv_b.server_address[1]}"
    await reset_activity(browser, dash)
    tid, page = await open_target(browser, f"{base}/page/plain.html")
    await wait_until(lambda: js(browser, page, "document.readyState==='complete' && !!document.body"), timeout=10.0)
    await js(
        browser, page,
        f"(()=>{{const v=document.createElement('video');v.id='crossvid';v.src='{base_b}/vid/cross.webm';v.muted=true;v.autoplay=true;v.loop=true;v.playsInline=true;v.style.width='320px';v.style.height='240px';document.body.appendChild(v);v.play().catch(()=>{{}});}})()",
    )
    await wait_until(lambda: js(browser, page, "(()=>{const v=document.getElementById('crossvid');return !!(v&&v.readyState>=2&&v.videoWidth>0);})()"), timeout=15.0)
    await asyncio.sleep(8.0)
    st_cross = await state_of(browser, dash)
    marks_cross = await js(browser, page, "(()=>{const v=document.getElementById('crossvid');return v?{mark:v.dataset.guardian||'',cls:v.className||''}:null;})()")
    phases["cross_origin_unavailable"] = {
        "videos": video_summary(st_cross),
        "activity": st_cross.get("activity") or {},
        "video_marks": marks_cross,
    }
    await close_target(browser, tid)
    srv_b.shutdown()
    srv_b.server_close()

    # 7. Page navigation stops old video work
    await reset_activity(browser, dash)
    tid, page = await open_target(browser, f"{base}/page/videonav.html")
    await wait_videos(browser, dash, lambda v, s: v and v[0].get("framesCompleted", 0) >= 1, timeout=20.0)
    st_n0 = await state_of(browser, dash)
    await browser.send("Page.navigate", {"url": f"{base}/page/plain.html"}, session=page)
    await asyncio.sleep(1.5)
    st_n1 = await state_of(browser, dash)
    await asyncio.sleep(4.5)
    st_n2 = await state_of(browser, dash)
    phases["navigation"] = {
        "before": st_n0.get("activity") or {},
        "after_1s": st_n1.get("activity") or {},
        "after_5s": st_n2.get("activity") or {},
        "page_after_navigation": st_n2.get("pageWorkload"),
    }
    await close_target(browser, tid)

    report["video_phases"] = phases
    return phases


def _find_paused(videos):
    paused = [v for v in videos if v.get("pausedTicks", 0) > 0]
    if paused:
        return paused[0]
    return {}


async def run_videos_fairness_primary(ctx, report, server):
    """Focused three-video fairness run with per-video frame counts and intervals."""
    browser, dash = ctx["browser"], ctx["dash"]
    base = f"http://127.0.0.1:{server.server_address[1]}"
    await reset_activity(browser, dash)
    tid, page = await open_target(browser, f"{base}/page/videos3.html")
    await wait_videos(browser, dash, lambda v, s: len(v) >= 3 and all(x.get("framesCompleted", 0) >= 2 for x in v[:3]), timeout=35.0)
    await asyncio.sleep(5.0)
    st = await state_of(browser, dash)
    await close_target(browser, tid)
    vids = video_summary(st)
    metrics = []
    for v in vids:
        times = v.get("frameTimes") or []
        intervals = [b - a for a, b in zip(times, times[1:])]
        metrics.append({
            "index": v.get("index"),
            "framesSent": v.get("framesSent", 0),
            "framesCompleted": v.get("framesCompleted", 0),
            "busy": v.get("busy", 0),
            "failures": v.get("failures", 0),
            "firstFrameAt": v.get("firstFrameAt"),
            "lastFrameAt": v.get("lastFrameAt"),
            "meanIntervalMs": round(statistics.mean(intervals), 1) if intervals else None,
            "maxIntervalMs": max(intervals) if intervals else None,
            "schedulingDelaySamplesMs": intervals[:10],
        })
    completed = [m["framesCompleted"] for m in metrics]
    fairness = {
        "perVideo": metrics,
        "activity": st.get("activity") or {},
        "allVideosAtLeastTwoFrames": bool(completed) and all(c >= 2 for c in completed),
        "maxMinusMinFrames": (max(completed) - min(completed)) if completed else None,
        "maxOverMinFrames": (round(max(completed) / min(completed), 2) if completed and min(completed) > 0 else None),
        "allVideosCompletedSameOrderOfMagnitude": bool(completed) and min(completed) > 0 and max(completed) <= 2 * min(completed) + 1,
    }
    report["video_fairness_primary"] = fairness
    return fairness


# ------------------------------------------------------------- mixed phase

async def run_mixed_mode(ctx, report, server):
    browser, dash = ctx["browser"], ctx["dash"]
    base = f"http://127.0.0.1:{server.server_address[1]}"
    await reset_activity(browser, dash)
    with server.lock:
        server.image_requests.clear()
        server.slow_requests.clear()
    heap_before = await heap_snapshot(browser, ctx["ext_id"])
    t0 = time.time()
    tid, page = await open_target(browser, f"{base}/page/mixed.html")
    loaded = await wait_until(lambda: js(browser, page, "document.readyState==='complete' && document.querySelectorAll('img').length>=105 && document.querySelectorAll('video').length===3"), timeout=15.0)
    if not loaded:
        raise RuntimeError("mixed fixture page did not load")
    await asyncio.sleep(0.5)
    samples = []
    first_inference = None

    async def sample(tag):
        st = await state_of(browser, dash)
        a = st.get("activity") or {}
        w = (st.get("pageWorkload") or {}).get("images") or {}
        vids = (st.get("pageWorkload") or {}).get("videos") or []
        return st, {
            "t": round(time.time() - t0, 2), "tag": tag,
            "imagesScanned": a.get("imagesScanned", 0), "videoFramesScanned": a.get("videoFramesScanned", 0),
            "failedInference": a.get("failedInference", 0), "queueFailures": a.get("queueFailures", 0),
            "imagesCompleted": w.get("completed", 0), "pending": w.get("pending", 0), "inFlight": w.get("inFlight", 0),
            "videos": [{"i": v.get("index"), "sent": v.get("framesSent", 0), "done": v.get("framesCompleted", 0), "busy": v.get("busy", 0), "paused": v.get("pausedTicks", 0), "removed": v.get("removed", False)} for v in vids],
        }

    height = await js(browser, page, "document.documentElement.scrollHeight")
    max_y = max(int(height) - 900, 0)
    steps = list(range(0, max_y + 1, 500))
    if not steps or steps[-1] != max_y:
        steps.append(max_y)
    for index, y in enumerate(steps):
        await js(browser, page, f"window.__scrollTo && window.__scrollTo({y})")
        if index == 2:
            await js(browser, page, "window.__insertDynamic && window.__insertDynamic()")
        await asyncio.sleep(0.12)
        if index % 3 == 0:
            st, entry = await sample("scroll")
            samples.append(entry)
            if first_inference is None and (st.get("activity") or {}).get("imagesScanned", 0) >= 1:
                first_inference = (st.get("activity") or {}).get("latencyLastMs")
    await asyncio.sleep(1.0)
    # Pause v2, then resume; remove v3 while workload runs.
    await js(browser, page, "document.getElementById('v2').pause()")
    await asyncio.sleep(4.0)
    st_paused, entry = await sample("v2_paused")
    samples.append(entry)
    await js(browser, page, "document.getElementById('v2').play().catch(()=>{})")
    await asyncio.sleep(4.0)
    await js(browser, page, "document.getElementById('v3').remove()")
    await asyncio.sleep(1.2)
    # Temporary slowdown / saturation: 24 direct requests at once.
    data_url = "data:image/png;base64," + base64.b64encode(png_bytes("mixedburst")).decode()
    burst = await browser.evaluate(
        f"(async()=>{{const dataUrl={json.dumps(data_url)};const jobs=Array.from({{length:24}},()=>chrome.runtime.sendMessage({{type:'classifyData',dataUrl,mediaKind:'image'}}).catch(e=>({{error:'send-failed',reason:String(e)}})));const out=await Promise.all(jobs);return out.map(r=>({{error:r&&r.error||'',verdict:r&&r.verdict||''}}));}})()",
        dash, await_promise=True,
    ) or []
    busy_burst = sum(1 for r in burst if r.get("error") == "busy")
    st_burst, entry = await sample("after_burst")
    samples.append(entry)

    def mixed_complete(st):
        a = st.get("activity") or {}
        w = (st.get("pageWorkload") or {}).get("images") or {}
        eng = st.get("engine") or {}
        return (
            a.get("imagesScanned", 0) >= UNIQUE_IMAGES + 1 + sum(1 for r in burst if r.get("verdict") == "safe") - 1
            and w.get("completed", 0) >= TOTAL_IMAGE_ELEMENTS
            and w.get("pending", 0) == 0 and w.get("inFlight", 0) == 0 and int(eng.get("queue") or 0) == 0
        )

    timed_out = False
    deadline = time.time() + 300.0
    last_sample = time.time()
    while time.time() < deadline:
        st = await state_of(browser, dash)
        a = st.get("activity") or {}
        if first_inference is None and a.get("imagesScanned", 0) >= 1:
            first_inference = a.get("latencyLastMs")
        # image completion condition ignores burst successes via pageWorkload completion and unique images plus burst safe count
        w = (st.get("pageWorkload") or {}).get("images") or {}
        eng = st.get("engine") or {}
        burst_safe = sum(1 for r in burst if r.get("verdict") == "safe")
        if (
            a.get("imagesScanned", 0) >= UNIQUE_IMAGES + burst_safe
            and w.get("completed", 0) >= TOTAL_IMAGE_ELEMENTS
            and w.get("pending", 0) == 0 and w.get("inFlight", 0) == 0 and int(eng.get("queue") or 0) == 0
        ):
            await asyncio.sleep(0.8)
            break
        if time.time() - last_sample > 2.0:
            last_sample = time.time()
            _, entry = await sample("wait")
            samples.append(entry)
        await asyncio.sleep(0.4)
    else:
        timed_out = True
    completion_time = round(time.time() - t0, 2)
    final_state = await state_of(browser, dash)
    heap_after = await heap_snapshot(browser, ctx["ext_id"])
    lag = await js(browser, page, "window.__lag ? window.__lag.max : null")
    with server.lock:
        requests = list(server.image_requests)
    counts = parse_image_counts(requests)
    fetched_names = set(counts.keys())
    dom_states = await dom_image_states(browser, page, fetched_names)
    activity_final = final_state.get("activity") or {}
    workload_final = (final_state.get("pageWorkload") or {})
    videos_final = workload_final.get("videos") or []

    # Navigation cleanup: activity video frames must stop increasing after navigation.
    await browser.send("Page.navigate", {"url": f"{base}/page/plain.html"}, session=page)
    await asyncio.sleep(1.5)
    st_nav1 = await state_of(browser, dash)
    await asyncio.sleep(4.0)
    st_nav2 = await state_of(browser, dash)
    heap_after_nav = await heap_snapshot(browser, ctx["ext_id"])
    await close_target(browser, tid)

    runtime = (final_state.get("engine") or {}).get("runtime") or {}
    latencies = runtime.get("latencySamplesMs") or []
    burst_safe = sum(1 for r in burst if r.get("verdict") == "safe")
    expected_names = {f"u{i:03d}.png" for i in range(100)} | {f"dynu{i}.png" for i in range(100, 110)}
    missing_names = sorted(expected_names - fetched_names)
    report["mixed"] = {
        "timed_out": timed_out,
        "completion_time_s": completion_time,
        "completion_time_basis": "from fixture page open to all 125 image elements completed, including a 24-request saturation burst mid-workload; excludes restart",
        "page_workload": workload_final,
        "videos_final": videos_final,
        "activity": activity_final,
        "burst": {"requests": len(burst), "busy": busy_burst, "safe": burst_safe},
        "request_accounting": {
            "total_image_http_requests": len(requests),
            "unique_urls_fetched": len(fetched_names),
            "expected_unique_urls": UNIQUE_IMAGES,
            "duplicate_fetch_urls": {k: v for k, v in counts.items() if v > 1},
            "missing_expected_urls": missing_names,
            "per_url_fetch_is_one": all(v == 1 for v in counts.values()),
        },
        "dom_element_states": dom_states,
        "performance": {
            "cold_init_ms": ((runtime.get("initialization") or {}).get("ms")),
            "first_inference_latency_ms": first_inference,
            "latency_sample_count": len(latencies),
            "latency_p50_ms": percentile(latencies, 0.50),
            "latency_p95_ms": percentile(latencies, 0.95),
            "latency_p99_ms": percentile(latencies, 0.99),
            "queue_wait_avg_ms": runtime.get("queueWaitAvgMs"),
            "queue_wait_max_ms": runtime.get("queueWaitMaxMs"),
            "engine_inference_completed": runtime.get("inferenceCompleted"),
            "engine_inference_failed": runtime.get("inferenceFailed"),
            "engine_queue_failures": runtime.get("queueFailures"),
            "browser_responsiveness_max_lag_ms": lag,
        },
        "memory": {
            "heap_before": heap_before,
            "heap_after": heap_after,
            "heap_after_navigation": heap_after_nav,
            "heap_growth_after_minus_before_bytes": heap_after.get("extensionJsHeapUsedBytes", 0) - heap_before.get("extensionJsHeapUsedBytes", 0),
            "heap_growth_after_navigation_minus_after_bytes": heap_after_nav.get("extensionJsHeapUsedBytes", 0) - heap_after.get("extensionJsHeapUsedBytes", 0),
            "limitation": "Extension target JS heap only. Native WASM linear memory and model buffers are not exposed. Whole-browser process memory is not labeled as extension memory.",
        },
        "navigation_cleanup": {
            "activity_after_1_5s": st_nav1.get("activity") or {},
            "activity_after_5_5s": st_nav2.get("activity") or {},
            "video_frames_stopped": (st_nav2.get("activity") or {}).get("videoFramesScanned", 0) == (st_nav1.get("activity") or {}).get("videoFramesScanned", 0),
            "page_after_navigation": st_nav2.get("pageWorkload"),
        },
        "timeline": samples,
    }
    return report["mixed"]


# ------------------------------------------------------------------- checks

def add_checks_images(rep):
    checks = []
    def rec(name, ok, detail=""):
        checks.append({"name": name, "ok": bool(ok), "detail": str(detail)[:300]})
    ph = rep.get("images_workload") or {}
    w = ph.get("page_workload") or {}
    a = ph.get("activity") or {}
    req = ph.get("request_accounting") or {}
    perf = ph.get("performance") or {}
    rec("100-image workload completed within 5 minutes", (not ph.get("timed_out")) and (ph.get("completion_time_s") or 999) <= 300, f"timed_out={ph.get('timed_out')} time={ph.get('completion_time_s')}")
    rec("110 unique synthetic images were inferred", a.get("imagesScanned") == UNIQUE_IMAGES, f"imagesScanned={a.get('imagesScanned')}")
    rec("all 125 image elements are accounted as completed", w.get("completed") == TOTAL_IMAGE_ELEMENTS, json.dumps(w))
    rec("no image terminal failures", w.get("terminalFailures", 0) == 0 and w.get("failed", 0) == 0 and a.get("failedInference", 0) == 0, json.dumps({"w": w.get("terminalFailures"), "a": a.get("failedInference")}))
    rec("no pending or in-flight images at end", w.get("pending", 0) == 0 and w.get("inFlight", 0) == 0, f"pending={w.get('pending')} inflight={w.get('inFlight')}")
    rec("15 duplicate DOM images were deduplicated", w.get("deduped", 0) == 15, f"deduped={w.get('deduped')}")
    rec("all 110 unique URLs fetched exactly once", req.get("unique_urls_fetched") == UNIQUE_IMAGES and req.get("per_url_fetch_is_one") and not req.get("missing_expected_urls") and not req.get("unexpected_urls"), json.dumps(req)[:280])
    dom = ph.get("dom_element_states") or {}
    rec("every discovered image element has an explainable state", len(dom.get("unexplained") or []) == 0 and dom.get("totalElements") == TOTAL_IMAGE_ELEMENTS, json.dumps(dom)[:280])
    rec("bounded scheduler reported pending/in-flight work in telemetry", "pending" in w and "inFlight" in w and "scheduled" in w, json.dumps(w))
    rec("runtime stayed Ready after workload", ((ph.get("engine_runtime") or {}).get("initialization") or {}).get("outcome") == "success", json.dumps((ph.get("engine_runtime") or {}).get("initialization")))
    rec("latency sample count covers workload", (perf.get("latency_sample_count") or 0) >= UNIQUE_IMAGES, str(perf.get("latency_sample_count")))
    rec("queue wait was measured", perf.get("queue_wait_count") is not None, str(perf.get("queue_wait_count")))

    rm = rep.get("removal_phase") or {}
    rw = rm.get("page_workload") or {}
    rec("removal phase: removed images are accounted, not lost", rw.get("discovered") == 6 and rw.get("eligible") == 6 and (rw.get("removedDuringProcessing", 0) + rw.get("removedBeforeDispatch", 0)) >= 2 and (rw.get("completed", 0) + rw.get("removedDuringProcessing", 0) + rw.get("removedBeforeDispatch", 0)) == rw.get("discovered"), json.dumps(rw))
    rec("removal phase: no failed inference or pending work", (rm.get("activity") or {}).get("failedInference", 0) == 0 and rw.get("pending", 0) == 0 and rw.get("inFlight", 0) == 0, json.dumps({"w": rw, "failed": (rm.get("activity") or {}).get("failedInference")}))

    sat = rep.get("saturation_phase") or {}
    rec("saturation burst produced busy backpressure responses", sat.get("busy_responses", 0) >= 1, json.dumps({k: sat.get(k) for k in ("burst_requests", "busy_responses", "safe_responses")}))
    rec("busy responses are not counted as failed inference", sat.get("activity_failed_inference_delta", 0) == 0, str(sat.get("activity_failed_inference_delta")))
    rec("all non-busy burst requests returned safe verdicts", sat.get("safe_responses", 0) + sat.get("busy_responses", 0) == sat.get("burst_requests", -1) and not sat.get("other_responses"), str(sat.get("other_responses")))
    rec("queue recovered after saturation", ((sat.get("recovery_page") or {}).get("activity") or {}).get("imagesScanned", 0) >= 8 and ((sat.get("recovery_page") or {}).get("page_workload") or {}).get("completed", 0) >= 8, json.dumps(sat.get("recovery_page"))[:280])

    rs = rep.get("restart_phase") or {}
    rec("browser restart recovers rules, runtime and scanning", bool(rs.get("rules_after_restart")) and rs.get("engine_ready_after_restart") is True and ((rs.get("recovery_page") or {}).get("activity") or {}).get("imagesScanned", 0) >= 5 and ((rs.get("recovery_page") or {}).get("page_workload") or {}).get("completed", 0) >= 5, json.dumps(rs)[:300])
    rep["checks"] = checks
    passed = sum(1 for c in checks if c["ok"])
    rep["summary"] = {"passed": passed, "failed": len(checks) - passed, "total": len(checks)}
    rep["overall_result"] = "PASS" if passed == len(checks) else "FAIL"


def add_checks_videos(rep):
    checks = []
    def rec(name, ok, detail=""):
        checks.append({"name": name, "ok": bool(ok), "detail": str(detail)[:300]})
    fp = rep.get("video_fairness_primary") or {}
    per = fp.get("perVideo") or []
    rec("three simultaneous videos all receive frames", fp.get("allVideosAtLeastTwoFrames") is True and len(per) >= 3, json.dumps(per))
    rec("no video starves another video", fp.get("allVideosCompletedSameOrderOfMagnitude") is True, f"maxOverMin={fp.get('maxOverMinFrames')} spread={fp.get('maxMinusMinFrames')}")
    rec("no busy or failed video frames in fairness run", all(v.get("busy", 0) == 0 and v.get("failures", 0) == 0 for v in per), json.dumps(per))
    rec("per-video scheduling intervals recorded", all(v.get("meanIntervalMs") is not None for v in per), json.dumps([v.get("meanIntervalMs") for v in per]))
    phases = rep.get("video_phases") or {}
    single = (phases.get("single_video") or {}).get("videos") or []
    rec("single video processes frames", len(single) >= 1 and single[0].get("framesCompleted", 0) >= 2, json.dumps(single)[:280])
    tv = phases.get("three_videos") or {}
    initial = tv.get("initial") or []
    rec("three-video phase starts with all videos active", len(initial) >= 3 and all(v.get("framesCompleted", 0) >= 2 for v in initial[:3]), json.dumps(initial)[:280])
    pause_before = (tv.get("paused_window") or {}).get("before") or []
    pause_after = (tv.get("paused_window") or {}).get("after") or []
    paused_rec = _find_paused(pause_after)
    others_before = [v.get("framesSent", 0) for v in pause_before if v.get("index") != paused_rec.get("index")]
    others_after = [v.get("framesSent", 0) for v in pause_after if v.get("index") != paused_rec.get("index")]
    rec("paused video stops generating work while others continue", bool(paused_rec) and paused_rec.get("framesSent", -1) == next((v.get("framesSent") for v in pause_before if v.get("index") == paused_rec.get("index")), None) and all(b > a for a, b in zip(others_before, others_after)) and len(others_before) == 2, json.dumps({"paused": paused_rec, "others_before": others_before, "others_after": others_after})[:280])
    resume_after = (tv.get("resume_window") or {}).get("after") or []
    resumed_rec = next((v for v in resume_after if v.get("resumedAfterPause")), None)
    rec("paused video resumes and continues processing", resumed_rec is not None, json.dumps(resume_after)[:280])
    rm_before = (tv.get("remove_window") or {}).get("before") or []
    rm_after = (tv.get("remove_window") or {}).get("after") or []
    removed_rec = next((v for v in rm_after if v.get("removed")), None)
    removed_before = next((v for v in rm_before if v.get("index") == (removed_rec or {}).get("index")), None)
    rec("removed video stops generating work", removed_rec is not None and removed_before is not None and removed_rec.get("framesSent", -1) == removed_before.get("framesSent"), json.dumps({"removed": removed_rec, "before": removed_before})[:280])
    sc = tv.get("source_change") or []
    rec("video source change is tracked and continues scanning", any(v.get("sourceChanges", 0) >= 1 for v in sc), json.dumps(sc)[:280])
    ms = phases.get("mixed_states") or {}
    mv = ms.get("videos") or []
    paused_mix = [v for v in mv if v.get("pausedTicks", 0) > 0]
    active_mix = [v for v in mv if v.get("pausedTicks", 0) == 0 and v.get("framesCompleted", 0) >= 1]
    rec("videos with different playback states behave correctly", len(paused_mix) == 1 and paused_mix[0].get("framesSent", -1) == 0 and len(active_mix) == 2, json.dumps(mv)[:280])
    hr = phases.get("hidden_restored") or {}
    hidden_ok = hr.get("visibility_when_other_tab_active") == "hidden"
    hidden_stopped = False
    if hidden_ok:
        hb = (hr.get("before_window") or [{}])[0]
        ha = (hr.get("after_hidden_window") or [{}])[0]
        hidden_stopped = hb.get("framesSent") == ha.get("framesSent")
    rec("tab hidden stops video work and restore resumes it", hidden_ok and hidden_stopped and hr.get("resumed_after_restore") is True, json.dumps(hr)[:280])
    de = phases.get("disable_enable") or {}
    rec("protection disable stops video work, enable resumes it", de.get("disabled_after") == [] and de.get("resumed_after_enable") is True, json.dumps(de)[:280])
    cr = phases.get("cross_origin_unavailable") or {}
    cv = cr.get("videos") or []
    rec("unavailable cross-origin video capture is counted and never safe", len(cv) >= 1 and cv[0].get("unusableCaptures", 0) >= 1 and cv[0].get("framesSent", 0) == 0 and (cr.get("video_marks") or {}).get("mark") == "" and (cr.get("activity") or {}).get("unavailableCaptures", 0) >= 1, json.dumps(cr)[:280])
    nav = phases.get("navigation") or {}
    rec("page navigation stops old video work", (nav.get("after_1s") or {}).get("videoFramesScanned", 0) == (nav.get("after_5s") or {}).get("videoFramesScanned", 0), json.dumps(nav)[:280])
    rep["checks"] = checks
    passed = sum(1 for c in checks if c["ok"])
    rep["summary"] = {"passed": passed, "failed": len(checks) - passed, "total": len(checks)}
    rep["overall_result"] = "PASS" if passed == len(checks) else "FAIL"


def add_checks_mixed(rep):
    checks = []
    def rec(name, ok, detail=""):
        checks.append({"name": name, "ok": bool(ok), "detail": str(detail)[:300]})
    m = rep.get("mixed") or {}
    w = m.get("page_workload") or {}
    imgs = w.get("images") or {}
    vids = m.get("videos_final") or []
    req = m.get("request_accounting") or {}
    rec("mixed workload completes all images within 5 minutes", (not m.get("timed_out")) and (m.get("completion_time_s") or 999) <= 300, f"time={m.get('completion_time_s')} timed_out={m.get('timed_out')}")
    rec("mixed workload all 125 image elements completed", imgs.get("completed") == TOTAL_IMAGE_ELEMENTS and imgs.get("pending", 0) == 0 and imgs.get("inFlight", 0) == 0, json.dumps(imgs))
    rec("mixed workload no image failures", imgs.get("failed", 0) == 0 and imgs.get("terminalFailures", 0) == 0, json.dumps(imgs))
    rec("mixed workload duplicate DOM images deduplicated", imgs.get("deduped", 0) == 15, str(imgs.get("deduped")))
    rec("mixed workload unique URLs fetched once", req.get("unique_urls_fetched") == UNIQUE_IMAGES and req.get("per_url_fetch_is_one") and not req.get("missing_expected_urls"), json.dumps(req)[:280])
    dom = m.get("dom_element_states") or {}
    rec("mixed workload every image element has explainable state", len(dom.get("unexplained") or []) == 0 and dom.get("totalElements") == TOTAL_IMAGE_ELEMENTS, json.dumps(dom)[:280])
    rec("videos were tracked during mixed workload", len(vids) >= 3, json.dumps(vids)[:280])
    removed = [v for v in vids if v.get("removed")]
    paused = [v for v in vids if v.get("pausedTicks", 0) > 0]
    rec("individual video pause/resume recorded during mixed workload", len(paused) >= 1 and any(v.get("resumedAfterPause") for v in vids), json.dumps(vids)[:280])
    rec("video removal recorded during mixed workload", len(removed) >= 1, json.dumps(removed)[:280])
    playing = [v for v in vids if not v.get("removed")]
    rec("images and videos both made progress (no starvation)", all(v.get("framesCompleted", 0) >= 2 for v in playing) and imgs.get("completed") == TOTAL_IMAGE_ELEMENTS, json.dumps([{ "i": v.get("index"), "done": v.get("framesCompleted")} for v in vids])[:280])
    burst = m.get("burst") or {}
    rec("temporary saturation produced busy responses", burst.get("busy", 0) >= 1, json.dumps(burst))
    nav = m.get("navigation_cleanup") or {}
    rec("navigation and video removal stop old work", nav.get("video_frames_stopped") is True, json.dumps(nav)[:280])
    mem = m.get("memory") or {}
    rec("memory measured before, after and after navigation", bool(mem.get("heap_before")) and bool(mem.get("heap_after")) and bool(mem.get("heap_after_navigation")), json.dumps({k: (v or {}).get("extensionJsHeapUsedBytes") if isinstance(v, dict) else v for k, v in mem.items() if k.startswith("heap")})[:280])
    rep["checks"] = checks
    passed = sum(1 for c in checks if c["ok"])
    rep["summary"] = {"passed": passed, "failed": len(checks) - passed, "total": len(checks)}
    rep["overall_result"] = "PASS" if passed == len(checks) else "FAIL"


# --------------------------------------------------------------------- main

async def run_mode_once(args, run_index, webm_path):
    exe = CHROME if args.browser == "chrome" else EDGE
    version_proc = subprocess.run([exe, "--version"], capture_output=True, text=True, check=False)
    report = {
        "label": "PRIVATE DEVELOPMENT / OWNER PREVIEW ONLY \u2014 NOT FOR REDISTRIBUTION",
        "mode": args.mode,
        "run": run_index,
        "browser_name": "Google Chrome" if args.browser == "chrome" else "Microsoft Edge",
        "browser_executable": exe,
        "browser_executable_version_output": (version_proc.stdout or "").strip(),
        "operating_system": f"{platform.system()} {platform.release()} ({platform.version()}) {platform.machine()}",
        "zip": os.path.abspath(args.zip),
        "zip_file": os.path.basename(args.zip),
        "zip_bytes": os.path.getsize(args.zip),
        "zip_sha256": sha256_file(args.zip),
        "test_command": " ".join(sys.argv),
        "started": time.strftime("%Y-%m-%d %H:%M:%S %z"),
    }
    video_bytes = open(webm_path, "rb").read()
    server = QuietServer(("127.0.0.1", 0), FixtureHandler)
    server.lock = threading.Lock()
    server.image_requests, server.slow_requests, server.video_requests = [], [], []
    server.page_image_requests = []
    server.image_header_summary = {}
    server.pages = build_pages(video_bytes)
    server.video_bytes = video_bytes
    threading.Thread(target=server.serve_forever, daemon=True).start()
    report["base_url"] = f"http://127.0.0.1:{server.server_address[1]}"
    ctx = None
    try:
        ctx = await start_session(report, args, run_index, args.mode, webm_path, [server])
        report["browser_version"] = (ctx["diagnostics"] or {}).get("product", "")
        report["extension_id"] = ctx["ext_id"]
        if not report["warmup"].get("ready"):
            report["fatal"] = "model did not reach Ready before workload"
        elif args.mode == "images100":
            log("phase: images workload")
            await run_images_phase(ctx, report, server)
            log(f"phase done: images timed_out={report['images_workload'].get('timed_out')} time={report['images_workload'].get('completion_time_s')} workload={report['images_workload'].get('page_workload')}")
            log("phase: removal")
            await run_removal_phase(ctx, report, server, {})
            log(f"phase done: removal workload={report['removal_phase'].get('page_workload')}")
            log("phase: saturation")
            await run_saturation_phase(ctx, report, server)
            log(f"phase done: saturation {json.dumps(report['saturation_phase'])[:400]}")
            log("phase: restart")
            await run_restart_phase(ctx, report)
            log(f"phase done: restart {json.dumps(report['restart_phase'])[:400]}")
            add_checks_images(report)
        elif args.mode == "videos":
            log("phase: videos mode")
            await run_videos_mode(ctx, report, server)
            log("phase: video fairness primary")
            await run_videos_fairness_primary(ctx, report, server)
            add_checks_videos(report)
        elif args.mode == "mixed":
            log("phase: mixed mode")
            await run_mixed_mode(ctx, report, server)
            add_checks_mixed(report)
    except Exception as exc:  # noqa: BLE001
        import traceback
        report["fatal"] = repr(exc)
        report["traceback"] = traceback.format_exc()[-2000:]
        report.setdefault("checks", []).append({"name": "run completed without exception", "ok": False, "detail": repr(exc)})
        report["summary"] = {"passed": 0, "failed": 1, "total": 1}
        report["overall_result"] = "FAIL"
    finally:
        if ctx is not None:
            await shutdown_session(ctx, [server])
    report["finished"] = time.strftime("%Y-%m-%d %H:%M:%S %z")
    return report


async def main_async(args):
    webm_path = ensure_webm()
    runs = []
    for index in range(1, args.runs + 1):
        rep = await run_mode_once(args, index, webm_path)
        runs.append(rep)
        print(f"run {index}: {rep.get('overall_result')} {rep.get('summary')}")
        for check in rep.get("checks", []):
            if not check.get("ok"):
                print("  FAIL:", check.get("name"), "::", check.get("detail", "")[:200])
        if rep.get("fatal"):
            print("  FATAL:", rep.get("fatal"))
    aggregate = {
        "label": "PRIVATE DEVELOPMENT / OWNER PREVIEW ONLY \u2014 NOT FOR REDISTRIBUTION",
        "mode": args.mode,
        "browser_name": runs[0].get("browser_name") if runs else args.browser,
        "browser_executable": runs[0].get("browser_executable") if runs else "",
        "browser_version": runs[0].get("browser_version") if runs else "",
        "operating_system": runs[0].get("operating_system") if runs else "",
        "zip_file": runs[0].get("zip_file") if runs else "",
        "zip_sha256": runs[0].get("zip_sha256") if runs else "",
        "runs_requested": args.runs,
        "runs_completed": len(runs),
        "runs": runs,
        "allRunsPassed": all(r.get("overall_result") == "PASS" for r in runs),
    }
    with open(args.out, "w", encoding="utf-8", newline="\n") as fh:
        json.dump(aggregate, fh, indent=2)
        fh.write("\n")
    print("report:", args.out)
    print("ALL RUNS PASSED:", aggregate["allRunsPassed"])
    return 0 if aggregate["allRunsPassed"] else 1


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--zip", required=True)
    parser.add_argument("--browser", choices=["chrome", "edge"], required=True)
    parser.add_argument("--mode", choices=["images100", "videos", "mixed"], required=True)
    parser.add_argument("--runs", type=int, default=1)
    parser.add_argument("--out", required=True)
    args = parser.parse_args()
    sys.exit(asyncio.run(main_async(args)))


if __name__ == "__main__":
    main()
