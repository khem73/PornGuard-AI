#!/usr/bin/env python3
"""Real AI video-frame inference acceptance test on the exact model-backed ZIP.

This is a technical execution test. It proves that the packaged NotSoSafety
model actually runs frame inference from <video> elements in a clean browser
profile, in Chrome and Microsoft Edge. It is NOT an AI accuracy benchmark.

The test extracts and loads the exact verified ZIP. It never substitutes the
repository extension folder. It generates one harmless synthetic abstract
colour test-pattern video locally (Pillow frames encoded with ffmpeg), serves
it only on loopback HTTP servers with dynamically allocated ports, and
contacts no external site. No people, no sexual imagery, no third-party media.

Scenarios:
  A. Same-origin video playback and real frame inference.
  B. Pause, resume and removal lifecycle.
  C. Cross-origin frame capture without CORS (must be unavailable, never a
     successful inference) and with CORS + crossOrigin="anonymous" (frames
     must be captured and classified).
  D. Multi-video fairness (three videos on one page).

Run from the repository root:

    python tools/exact_zip_video_acceptance.py \
        --zip dist/pornguard-ai-0.14.2-model-backed.VERIFIED-5ccd83f6.zip \
        --browser chrome \
        --expected-zip-sha 5ccd83f637f28530ae410599248a32fb21a5e51f6fc41c17771658c9ea1fbea0 \
        --out evidence/sprint32_3/video_inference_chrome.json
"""

from __future__ import annotations

import argparse
import asyncio
import base64
import hashlib
import json
import math
import os
import shutil
import subprocess
import sys
import tempfile
import threading
import time
import zipfile
from http.server import BaseHTTPRequestHandler

HERE = os.path.dirname(os.path.abspath(__file__))
BASE = os.path.dirname(HERE)
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import browser_smoke as bs  # noqa: E402
import exact_zip_image_inference_test as ih  # noqa: E402

EXPECTED_ZIP_SHA = "5ccd83f637f28530ae410599248a32fb21a5e51f6fc41c17771658c9ea1fbea0"
EXPECTED_ZIP_SIZE = 27432154
EXPECTED_ZIP_FILE_COUNT = 89
EXPECTED_MODEL_SHA = "286184983a33cbb99c53ca920f6a1d08d28bda6ede994fcd7ce5827993912675"
EXPECTED_MODEL_SIZE = 19870256
MODEL_PATH = "models/notsosafety-nano.onnx"
EXTENSION_NAME = "PornGuard AI - Content Blocker"

# 10 s at 8 fps, 320 x 240, abstract shapes only.
VIDEO_WIDTH = 320
VIDEO_HEIGHT = 240
VIDEO_FPS = 8
VIDEO_FRAME_COUNT = 80


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


# ------------------------------------------------------------------ fixture


def make_synthetic_video(dirpath: str, ffmpeg: str = "ffmpeg") -> dict:
    """Build a harmless abstract colour test-pattern webm with Pillow+ffmpeg."""
    from PIL import Image, ImageDraw

    os.makedirs(dirpath, exist_ok=True)
    out_path = os.path.join(dirpath, "abstract_colour_test_pattern.webm")
    cmd = [
        ffmpeg,
        "-y",
        "-loglevel",
        "error",
        "-f",
        "rawvideo",
        "-pix_fmt",
        "rgb24",
        "-s",
        f"{VIDEO_WIDTH}x{VIDEO_HEIGHT}",
        "-r",
        str(VIDEO_FPS),
        "-i",
        "-",
        "-c:v",
        "libvpx",
        "-b:v",
        "250k",
        "-crf",
        "12",
        "-g",
        "16",
        "-pix_fmt",
        "yuv420p",
        "-an",
        "-f",
        "webm",
        out_path,
    ]
    ffmpeg_version = subprocess.run(
        [ffmpeg, "-version"], capture_output=True, text=True, check=False
    )
    version_line = (ffmpeg_version.stdout or "").splitlines()[0:1]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE, stderr=subprocess.PIPE)
    try:
        for index in range(VIDEO_FRAME_COUNT):
            t = index / max(1, VIDEO_FRAME_COUNT - 1)
            img = Image.new("RGB", (VIDEO_WIDTH, VIDEO_HEIGHT), (20, 40, 90))
            draw = ImageDraw.Draw(img)
            # Smooth abstract background gradient that drifts across the clip.
            for y in range(0, VIDEO_HEIGHT, 4):
                yt = y / max(1, VIDEO_HEIGHT - 1)
                colour = (
                    int(25 + 55 * yt),
                    int(55 + 80 * yt + 35 * t),
                    int(135 + 85 * (1 - yt)),
                )
                draw.rectangle([0, y, VIDEO_WIDTH, y + 4], fill=colour)
            # Moving dark rectangle, pale ellipse and a diagonal colour band.
            x = int(14 + (VIDEO_WIDTH - 110) * (0.5 - 0.5 * math.cos(2 * math.pi * t)))
            y = int(28 + (VIDEO_HEIGHT - 100) * t)
            draw.rectangle([x, y, x + 70, y + 68], fill=(24, 38, 76))
            cx = int(VIDEO_WIDTH - 96 - 36 * math.sin(2 * math.pi * t))
            draw.ellipse([cx, 42, cx + 58, 100], fill=(205, 225, 240))
            band = int((VIDEO_WIDTH + 80) * t) - 40
            draw.polygon(
                [(band, VIDEO_HEIGHT), (band + 28, VIDEO_HEIGHT), (band + 64, 0), (band + 36, 0)],
                fill=(160, 120, 60),
            )
            proc.stdin.write(img.tobytes())
        proc.stdin.close()
        err = proc.stderr.read().decode("utf-8", "replace")
        rc = proc.wait()
    except Exception:
        try:
            proc.kill()
        except Exception:
            pass
        raise
    if rc != 0:
        raise RuntimeError(f"ffmpeg failed rc={rc}: {err[:400]}")
    with open(out_path, "rb") as fh:
        data = fh.read()
    if len(data) < 1000:
        raise RuntimeError(f"synthetic video too small: {len(data)} bytes")
    return {
        "name": "abstract_colour_test_pattern",
        "filename": "abstract_colour_test_pattern.webm",
        "path": out_path,
        "width": VIDEO_WIDTH,
        "height": VIDEO_HEIGHT,
        "fps": VIDEO_FPS,
        "frame_count": VIDEO_FRAME_COUNT,
        "duration_s": round(VIDEO_FRAME_COUNT / VIDEO_FPS, 2),
        "codec": "VP8 (libvpx) in WebM, yuv420p",
        "has_audio": False,
        "description": "Synthetic abstract colour gradient with moving rectangle, ellipse and band. No people, no sexual imagery, no text.",
        "generator": "Pillow frames piped as rawvideo rgb24 to ffmpeg/libvpx",
        "ffmpeg_version": version_line[0] if version_line else "",
        "bytes": len(data),
        "sha256": sha256_bytes(data),
    }


# ------------------------------------------------------------------ servers


class LoopbackFixtureServer:
    def __init__(self, label: str, pages: dict[str, str], video_bytes: bytes, cors: bool, requests_log: list):
        self.label = label
        self.pages = {path: html.encode("utf-8") for path, html in pages.items()}
        self.video_bytes = video_bytes
        self.cors = cors
        self.requests_log = requests_log
        self._httpd = None
        self.port = 0

    def start(self):
        outer = self

        class Handler(BaseHTTPRequestHandler):
            protocol_version = "HTTP/1.1"

            def log_message(self, *_args):
                return

            def _cors_headers(self):
                if not outer.cors:
                    return {}
                return {
                    "Access-Control-Allow-Origin": "*",
                    "Access-Control-Allow-Methods": "GET, OPTIONS",
                    "Access-Control-Allow-Headers": "Range",
                }

            def _respond(self, status, headers, body):
                self.send_response(status)
                for key, value in headers.items():
                    self.send_header(key, value)
                self.send_header("Content-Length", str(len(body)))
                self.send_header("Connection", "close")
                self.end_headers()
                try:
                    self.wfile.write(body)
                except Exception:
                    pass

            def do_OPTIONS(self):
                outer.requests_log.append(
                    {
                        "server": outer.label,
                        "method": "OPTIONS",
                        "path": self.path,
                        "at": round(time.time(), 3),
                    }
                )
                if outer.cors:
                    self._respond(204, outer._cors_headers_for(self), b"")
                else:
                    self._respond(405, {"Content-Type": "text/plain"}, b"method not allowed")

            def do_GET(self):
                path = self.path.split("?", 1)[0]
                range_header = self.headers.get("Range")
                origin = self.headers.get("Origin")
                outer.requests_log.append(
                    {
                        "server": outer.label,
                        "method": "GET",
                        "path": path,
                        "range": range_header,
                        "origin": origin,
                        "at": round(time.time(), 3),
                    }
                )
                if path == "/video.webm":
                    body = outer.video_bytes
                    status = 200
                    extra = {"Accept-Ranges": "bytes"}
                    if range_header and range_header.startswith("bytes="):
                        spec = range_header[6:].split(",", 1)[0].strip()
                        if "-" in spec:
                            start_text, end_text = spec.split("-", 1)
                            total = len(body)
                            try:
                                if start_text == "":
                                    start = max(0, total - int(end_text))
                                    end = total - 1
                                else:
                                    start = int(start_text)
                                    end = int(end_text) if end_text else total - 1
                                end = min(end, total - 1)
                                if 0 <= start <= end < total:
                                    status = 206
                                    extra["Content-Range"] = f"bytes {start}-{end}/{total}"
                                    body = body[start : end + 1]
                                else:
                                    self._respond(
                                        416,
                                        {
                                            "Content-Type": "text/plain",
                                            "Content-Range": f"bytes */{total}",
                                            **outer._cors_headers_for(self),
                                        },
                                        b"",
                                    )
                                    return
                            except ValueError:
                                pass
                    headers = {
                        "Content-Type": "video/webm",
                        "Cache-Control": "no-store",
                        **extra,
                        **outer._cors_headers_for(self),
                    }
                    self._respond(status, headers, body)
                    return
                if path in outer.pages:
                    body = outer.pages[path]
                    headers = {
                        "Content-Type": "text/html; charset=utf-8",
                        "Cache-Control": "no-store",
                        **outer._cors_headers_for(self),
                    }
                    self._respond(200, headers, body)
                    return
                self._respond(404, {"Content-Type": "text/plain"}, b"not found")

        self._httpd = LoopbackHTTP(self, Handler)
        self.port = self._httpd.server_address[1]
        threading.Thread(target=self._httpd.serve_forever, daemon=True).start()
        return self

    def _cors_headers_for(self, handler):
        if not self.cors:
            return {}
        return {
            "Access-Control-Allow-Origin": "*",
            "Access-Control-Allow-Methods": "GET, OPTIONS",
            "Access-Control-Allow-Headers": "Range",
        }

    @property
    def origin(self) -> str:
        return f"http://127.0.0.1:{self.port}"

    def stop(self):
        if self._httpd is not None:
            try:
                self._httpd.shutdown()
                self._httpd.server_close()
            except Exception:
                pass


import http.server as _http_server  # noqa: E402


class LoopbackHTTP(_http_server.ThreadingHTTPServer):
    daemon_threads = True
    allow_reuse_address = True

    def __init__(self, owner, handler):
        self.owner = owner
        super().__init__(("127.0.0.1", 0), handler)


# ------------------------------------------------------------------- pages


def video_tag(video_id: str, src: str, crossorigin: bool = False) -> str:
    crossorigin_attr = ' crossorigin="anonymous"' if crossorigin else ""
    return (
        f'<video id="{video_id}" src="{src}"{crossorigin_attr} width="{VIDEO_WIDTH}" '
        f'height="{VIDEO_HEIGHT}" muted autoplay loop playsinline preload="auto" '
        f'style="display:block;background:#000"></video>'
    )


PAGE_STYLE = (
    "<style>body{margin:16px;background:#f4f4f4;font-family:sans-serif}"
    "h1{font-size:16px;margin:0 0 10px}video{display:block;background:#000}"
    ".row{display:flex;gap:8px;align-items:flex-start}</style>"
)


def build_same_origin_page() -> str:
    return (
        '<!doctype html><html><head><meta charset="utf-8">'
        "<title>Local abstract video fixture</title>" + PAGE_STYLE + "</head><body>"
        "<h1>Local abstract colour test pattern (same origin)</h1>"
        + video_tag("v", "/video.webm")
        + "<script>const v=document.getElementById('v');v.muted=true;"
        "const p=v.play();if(p&&p.catch)p.catch(()=>{});</script>"
        "</body></html>"
    )


def build_no_cors_page(cross_origin: str) -> str:
    return (
        '<!doctype html><html><head><meta charset="utf-8">'
        "<title>Local cross-origin video without CORS</title>" + PAGE_STYLE + "</head><body>"
        "<h1>Cross-origin video without CORS (no crossOrigin attribute)</h1>"
        + video_tag("v", cross_origin + "/video.webm")
        + "<script>const v=document.getElementById('v');v.muted=true;"
        "const p=v.play();if(p&&p.catch)p.catch(()=>{});</script>"
        "</body></html>"
    )


def build_cors_page(cross_origin: str) -> str:
    return (
        '<!doctype html><html><head><meta charset="utf-8">'
        "<title>Local cross-origin video with CORS</title>" + PAGE_STYLE + "</head><body>"
        "<h1>Cross-origin video with CORS and crossOrigin=anonymous</h1>"
        + video_tag("v", cross_origin + "/video.webm", crossorigin=True)
        + "<script>const v=document.getElementById('v');v.muted=true;"
        "const p=v.play();if(p&&p.catch)p.catch(()=>{});</script>"
        "</body></html>"
    )


def build_multi_video_page() -> str:
    return (
        '<!doctype html><html><head><meta charset="utf-8">'
        "<title>Local multi-video fixture</title>" + PAGE_STYLE + "</head><body>"
        "<h1>Three local abstract colour test-pattern videos</h1>"
        '<div class="row">'
        + video_tag("v1", "/video.webm?v=1")
        + video_tag("v2", "/video.webm?v=2")
        + video_tag("v3", "/video.webm?v=3")
        + "</div><script>document.querySelectorAll('video').forEach((v)=>{v.muted=true;"
        "const p=v.play();if(p&&p.catch)p.catch(()=>{});});</script>"
        "</body></html>"
    )


# ------------------------------------------------------------- browser side


def launch_browser(root: str, ext_dir: str, browser_name: str):
    exe = bs.browser_path(browser_name)
    port = bs.free_port()
    profile = os.path.join(root, "profile")
    os.makedirs(profile, exist_ok=True)
    args = [
        exe,
        "--headless=new",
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
    log_path = os.path.join(root, "browser.log")
    out = open(log_path, "w", encoding="utf-8")
    proc = subprocess.Popen(args, stdout=out, stderr=subprocess.STDOUT)
    browser = bs.Browser(proc, port, ext_dir=ext_dir)
    browser.log_path = log_path
    return browser, profile


async def open_page(browser, url: str):
    created = await browser.send("Target.createTarget", {"url": "about:blank"}, timeout=20.0)
    tid = created["targetId"]
    try:
        await browser.send("Target.activateTarget", {"targetId": tid}, timeout=10.0)
    except Exception:
        pass
    session = await browser.attach(tid, timeout=15.0)
    await browser.send("Page.enable", {}, session, timeout=10.0)
    await browser.send("Page.navigate", {"url": url}, session, timeout=20.0)
    ready = False
    for _ in range(80):
        await asyncio.sleep(0.2)
        try:
            state = await browser.evaluate(
                "document.readyState === 'complete'", session, await_promise=False, timeout=5.0
            )
            if state:
                ready = True
                break
        except Exception:
            pass
    return tid, session, ready


async def close_page(browser, tid: str):
    try:
        await browser.send("Target.closeTarget", {"targetId": tid}, timeout=10.0)
    except Exception:
        pass


async def target_url(browser, tid: str) -> str:
    try:
        for target in await browser.targets():
            if target["targetId"] == tid:
                return target.get("url", "")
    except Exception:
        pass
    return ""


async def video_state(browser, session, video_id: str) -> dict:
    expr = (
        "(() => { const v = document.getElementById(" + json.dumps(video_id) + ");"
        " if (!v) return null;"
        " let q = null; try { if (typeof v.getVideoPlaybackQuality === 'function') q = v.getVideoPlaybackQuality(); } catch (e) {}"
        " return { exists: true, paused: v.paused, ended: v.ended, readyState: v.readyState,"
        " currentTime: v.currentTime, videoWidth: v.videoWidth, videoHeight: v.videoHeight,"
        " muted: v.muted, autoplay: v.autoplay, loop: v.loop, crossOrigin: v.crossOrigin,"
        " currentSrc: v.currentSrc, connected: document.contains(v),"
        " visibilityState: document.visibilityState, pageUrl: location.href,"
        " totalVideoFrames: q ? q.totalVideoFrames : null,"
        " droppedVideoFrames: q ? q.droppedVideoFrames : null,"
        " guardianMark: v.getAttribute('data-guardian') }; })()"
    )
    try:
        value = await browser.evaluate(expr, session, await_promise=False, timeout=10.0)
        return value if isinstance(value, dict) else {"exists": False}
    except Exception as exc:  # noqa: BLE001
        return {"exists": False, "error": f"{type(exc).__name__}: {exc}"[:200]}


async def screenshot(browser, session, path: str) -> str:
    try:
        res = await browser.send("Page.captureScreenshot", {"format": "png"}, session=session, timeout=15.0)
        data = base64.b64decode(res.get("data", ""))
        if data:
            os.makedirs(os.path.dirname(path), exist_ok=True)
            with open(path, "wb") as fh:
                fh.write(data)
            return path
    except Exception:
        pass
    return ""


async def reset_activity(browser, session, label: str, results: dict):
    try:
        resp = await ih.send_msg(browser, session, {"type": "resetActivity"}, timeout_ms=15000)
        results[label] = resp
    except Exception as exc:  # noqa: BLE001
        results[label] = {"error": str(exc)[:200]}
    await asyncio.sleep(0.5)


async def read_workload(browser, session) -> dict:
    raw = await ih.read_storage_value(browser, session, "pageWorkload")
    return raw if isinstance(raw, dict) else {}


def workload_videos(workload: dict) -> list[dict]:
    videos = workload.get("videos") if isinstance(workload, dict) else None
    if not isinstance(videos, list):
        return []
    out = []
    for rec in videos:
        if not isinstance(rec, dict):
            continue
        out.append(
            {
                "index": rec.get("index"),
                "framesSent": rec.get("framesSent"),
                "framesCompleted": rec.get("framesCompleted"),
                "busy": rec.get("busy"),
                "failures": rec.get("failures"),
                "unusableCaptures": rec.get("unusableCaptures"),
                "pausedTicks": rec.get("pausedTicks"),
                "resumedAfterPause": rec.get("resumedAfterPause", False),
                "flagged": rec.get("flagged", False),
                "removed": rec.get("removed", False),
                "ended": rec.get("ended", False),
                "sourceChanges": rec.get("sourceChanges", 0),
                "firstFrameAt": rec.get("firstFrameAt"),
                "lastFrameAt": rec.get("lastFrameAt"),
                "frameTimes": rec.get("frameTimes") or [],
                "frameLatencyCount": rec.get("frameLatencyCount"),
                "frameLatencyTotalMs": rec.get("frameLatencyTotalMs"),
                "frameLatencyMaxMs": rec.get("frameLatencyMaxMs"),
                "frameLatencyMedianMs": rec.get("frameLatencyMedianMs"),
                "frameLatencyP95Ms": rec.get("frameLatencyP95Ms"),
            }
        )
    return out


def frame_time_gaps(frames: list) -> list[int]:
    if not isinstance(frames, list) or len(frames) < 2:
        return []
    numbers = [int(x) for x in frames if isinstance(x, (int, float))]
    return [numbers[i + 1] - numbers[i] for i in range(len(numbers) - 1)]


async def wait_for_playing(browser, session, video_id: str, timeout: float = 20.0) -> dict:
    """Wait until a video is playing with decoded data and advancing time."""
    started = time.time()
    info = {"wait_ms": 0, "playing": False, "states": [], "decoded_frames_observed": False}
    deadline = time.time() + timeout
    first_state = None
    while time.time() < deadline:
        state = await video_state(browser, session, video_id)
        info["states"].append({"t_ms": round((time.time() - started) * 1000), **state})
        if (
            state.get("exists")
            and state.get("paused") is False
            and state.get("ended") is False
            and int(state.get("readyState") or 0) >= 2
            and int(state.get("videoWidth") or 0) > 0
            and int(state.get("videoHeight") or 0) > 0
        ):
            if first_state is None:
                first_state = state
            else:
                advanced = float(state.get("currentTime") or 0) > float(first_state.get("currentTime") or 0)
                frames_ok = True
                if state.get("totalVideoFrames") is not None and first_state.get("totalVideoFrames") is not None:
                    frames_ok = int(state["totalVideoFrames"]) > int(first_state["totalVideoFrames"])
                elif state.get("totalVideoFrames") is not None:
                    frames_ok = int(state["totalVideoFrames"]) >= 1
                if advanced and frames_ok:
                    info["wait_ms"] = round((time.time() - started) * 1000)
                    info["playing"] = True
                    info["decoded_frames_observed"] = True
                    info["state_at_pass"] = state
                    return info
        else:
            first_state = None
        await asyncio.sleep(0.3)
    info["wait_ms"] = round((time.time() - started) * 1000)
    info["state_at_timeout"] = await video_state(browser, session, video_id)
    return info


def diff_workload_records(before: list[dict], after: list[dict]) -> list[dict]:
    before_by_index = {r.get("index"): r for r in before}
    out = []
    for rec in after:
        prev = before_by_index.get(rec.get("index"), {})
        out.append(
            {
                "index": rec.get("index"),
                "framesSentBefore": prev.get("framesSent"),
                "framesSentAfter": rec.get("framesSent"),
                "framesSentDelta": int(rec.get("framesSent") or 0) - int(prev.get("framesSent") or 0),
                "framesCompletedBefore": prev.get("framesCompleted"),
                "framesCompletedAfter": rec.get("framesCompleted"),
                "framesCompletedDelta": int(rec.get("framesCompleted") or 0) - int(prev.get("framesCompleted") or 0),
                "pausedTicksBefore": prev.get("pausedTicks"),
                "pausedTicksAfter": rec.get("pausedTicks"),
                "pausedTicksDelta": int(rec.get("pausedTicks") or 0) - int(prev.get("pausedTicks") or 0),
                "busy": rec.get("busy"),
                "failures": rec.get("failures"),
                "unusableCaptures": rec.get("unusableCaptures"),
                "resumedAfterPause": rec.get("resumedAfterPause", False),
                "flagged": rec.get("flagged", False),
                "removed": rec.get("removed", False),
                "frameTimes": rec.get("frameTimes") or [],
                "frameTimeGapsMs": frame_time_gaps(rec.get("frameTimes") or []),
            }
        )
    return out


def snapshot_delta(pre: dict, post: dict) -> dict:
    return {
        "runtime_counter_delta": ih.delta_runtime(pre.get("runtime_counters", {}), post.get("runtime_counters", {})),
        "activity_delta": ih.delta_activity(pre.get("activity", {}), post.get("activity", {})),
    }


# --------------------------------------------------------------------- test


async def run_test(args) -> int:
    started_epoch = time.time()
    started_at = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(started_epoch))
    out_abs = os.path.abspath(args.out)
    screenshots_dir = os.path.abspath(args.screenshots_dir)
    report = {
        "test": "exact_zip_video_acceptance",
        "purpose": (
            "Technical execution test of packaged video-frame inference on harmless synthetic video. "
            "It is not an AI accuracy benchmark and does not establish accuracy."
        ),
        "started_at": started_at,
        "browser": args.browser,
        "browser_version": "",
        "zip": {
            "path": args.zip,
            "expected_sha256": args.expected_zip_sha,
            "expected_size_bytes": EXPECTED_ZIP_SIZE,
            "expected_file_count": EXPECTED_ZIP_FILE_COUNT,
            "expected_model_sha256": EXPECTED_MODEL_SHA,
            "expected_model_size": EXPECTED_MODEL_SIZE,
        },
        "profile": {
            "type": "fresh temporary browser profile created for this run (OS temp directory)",
            "reused_existing_profile": False,
            "removed_after_run": not args.keep_temp,
        },
        "stages": [],
        "errors": [],
        "alerts": [],
        "checks": [],
        "scenarios": {},
        "verdicts": {},
    }

    def stage(name: str, detail: str = ""):
        entry = {"stage": name, "at": round(time.time(), 3)}
        if detail:
            entry["detail"] = detail
        report["stages"].append(entry)
        print(f"[stage] {name}{(' ... ' + detail) if detail else ''}", flush=True)

    tmp = tempfile.mkdtemp(prefix="pgvideo-")
    browser = None
    servers: list[LoopbackFixtureServer] = []
    requests_log: list[dict] = []
    log_out_path = os.path.splitext(out_abs)[0] + "_browser.log"
    try:
        # ------------------------------------------------------ package check
        stage("package verification")
        zip_path = os.path.abspath(args.zip)
        if not os.path.isfile(zip_path):
            raise RuntimeError(f"ZIP not found: {zip_path}")
        zip_sha = ih.sha256_file(zip_path)
        zip_size = os.path.getsize(zip_path)
        with zipfile.ZipFile(zip_path) as zf:
            zip_names = [n for n in zf.namelist() if not n.endswith("/")]
        report["zip"].update(
            {
                "sha256": zip_sha,
                "size_bytes": zip_size,
                "file_count": len(zip_names),
                "sha_matches_expected": zip_sha == args.expected_zip_sha,
                "size_matches_expected": zip_size == EXPECTED_ZIP_SIZE,
                "file_count_matches_expected": len(zip_names) == EXPECTED_ZIP_FILE_COUNT,
            }
        )
        print(
            f"zip sha256={zip_sha} size={zip_size} files={len(zip_names)}",
            flush=True,
        )
        if zip_sha != args.expected_zip_sha:
            raise RuntimeError(f"ZIP SHA-256 mismatch: {zip_sha} != {args.expected_zip_sha}")
        if zip_size != EXPECTED_ZIP_SIZE:
            raise RuntimeError(f"ZIP size mismatch: {zip_size} != {EXPECTED_ZIP_SIZE}")
        if len(zip_names) != EXPECTED_ZIP_FILE_COUNT:
            raise RuntimeError(f"ZIP file count mismatch: {len(zip_names)} != {EXPECTED_ZIP_FILE_COUNT}")

        ext_dir = os.path.join(tmp, "extension")
        with zipfile.ZipFile(zip_path) as zf:
            zf.extractall(ext_dir)
        model_path = os.path.join(ext_dir, MODEL_PATH.replace("/", os.sep))
        if not os.path.isfile(model_path):
            raise RuntimeError(f"model missing from extracted ZIP: {MODEL_PATH}")
        model_sha = ih.sha256_file(model_path)
        model_size = os.path.getsize(model_path)
        model_matches = model_sha == EXPECTED_MODEL_SHA and model_size == EXPECTED_MODEL_SIZE
        report["model"] = {
            "path": MODEL_PATH,
            "sha256": model_sha,
            "size_bytes": model_size,
            "expected_sha256": EXPECTED_MODEL_SHA,
            "expected_size_bytes": EXPECTED_MODEL_SIZE,
            "matches_expected": model_matches,
        }
        print(f"model sha256={model_sha} size={model_size} match={model_matches}", flush=True)
        if not model_matches:
            raise RuntimeError(f"model identity mismatch: sha={model_sha} size={model_size}")
        report["extension_source"] = "extracted exact verified ZIP (not the repository extension folder)"

        # --------------------------------------------------------- fixture
        stage("synthetic video fixture generation")
        fixture = make_synthetic_video(os.path.join(tmp, "fixture"))
        report["fixture"] = fixture
        print(
            f"fixture {fixture['filename']} {fixture['width']}x{fixture['height']} "
            f"{fixture['duration_s']}s {fixture['bytes']} bytes sha256={fixture['sha256']}",
            flush=True,
        )
        with open(fixture["path"], "rb") as fh:
            video_bytes = fh.read()
        if sha256_bytes(video_bytes) != fixture["sha256"]:
            raise RuntimeError("generated fixture bytes changed unexpectedly")

        # --------------------------------------------------------- servers
        stage("loopback fixture servers")
        page_pages = {"/same.html": build_same_origin_page(), "/multi.html": build_multi_video_page()}
        server_a = LoopbackFixtureServer("page_origin", page_pages, video_bytes, cors=False, requests_log=requests_log).start()
        server_b = LoopbackFixtureServer("cross_origin_no_cors", {}, video_bytes, cors=False, requests_log=requests_log).start()
        server_c = LoopbackFixtureServer("cross_origin_cors", {}, video_bytes, cors=True, requests_log=requests_log).start()
        servers = [server_a, server_b, server_c]
        # Pages that embed cross-origin videos must know the other origins.
        server_a.pages["/nocors.html"] = build_no_cors_page(server_b.origin).encode("utf-8")
        server_a.pages["/cors.html"] = build_cors_page(server_c.origin).encode("utf-8")
        report["servers"] = {
            "page_origin": server_a.origin,
            "cross_origin_no_cors": server_b.origin,
            "cross_origin_cors": server_c.origin,
            "loopback_only": True,
            "distinct_origins_for_cross_origin_tests": True,
            "cors_headers_on_cors_server": "Access-Control-Allow-Origin: *",
            "cors_headers_on_no_cors_server": "none",
        }
        print(
            f"origins: page={server_a.origin} no-cors-video={server_b.origin} cors-video={server_c.origin}",
            flush=True,
        )

        # --------------------------------------------------------- browser
        stage("browser launch and extension load")
        os.makedirs(os.path.join(tmp, "profile"), exist_ok=True)
        bs.set_browser(args.browser)
        exe = bs.browser_path(args.browser)
        version = subprocess.run([exe, "--version"], capture_output=True, text=True, check=False)
        report["browser_version"] = (version.stdout or version.stderr or "").strip()
        print(f"browser: {report['browser_version']}", flush=True)
        browser, profile_path = launch_browser(tmp, ext_dir, args.browser)
        report["profile"]["profile_dir_created"] = bool(os.path.isdir(profile_path))
        await browser.connect(wait=60)
        ext_id, created_target, session = await browser.find_extension_by_origin_page(
            EXTENSION_NAME, timeout=60.0
        )
        manifest_info = await browser.evaluate(
            """(() => {
              const m = chrome.runtime.getManifest();
              return {
                id: chrome.runtime.id,
                name: m.name,
                version: m.version,
                permissions: m.permissions,
                hostPermissions: m.host_permissions,
              };
            })()""",
            session,
            await_promise=False,
            timeout=10.0,
        )
        report["extension"] = {
            "extension_id": ext_id,
            "extension_page": f"chrome-extension://{ext_id}/options.html",
            "identity_verified_from_origin_page": True,
            "manifest": manifest_info,
            "test_only_manifest_permission_added": False,
        }
        print(f"extension id={ext_id} version={manifest_info.get('version')}", flush=True)

        # ---------------------------------------------- warmup and engine
        stage("warmUp and engine readiness")
        warmup_started = time.time()
        warmup_response = await ih.send_msg(browser, session, {"type": "warmUp"}, timeout_ms=60000)
        ready_poll = {"attempts": 0, "ready": False, "elapsed_ms": 0, "last_status": None}
        poll_started = time.time()
        deadline = time.time() + 60.0
        while time.time() < deadline:
            ready_poll["attempts"] += 1
            status = await ih.send_msg(browser, session, {"type": "engineStatus"}, timeout_ms=30000)
            ready_poll["last_status"] = status
            if status.get("ready") is True:
                ready_poll["ready"] = True
                break
            await asyncio.sleep(0.5)
        ready_poll["elapsed_ms"] = round((time.time() - poll_started) * 1000)
        report["warmup"] = {
            "response": warmup_response,
            "elapsed_ms": round((time.time() - warmup_started) * 1000),
            "ready_poll_attempts": ready_poll["attempts"],
            "ready_poll_ms": ready_poll["elapsed_ms"],
        }
        print(
            f"engine ready={ready_poll['ready']} attempts={ready_poll['attempts']} elapsed={ready_poll['elapsed_ms']}ms",
            flush=True,
        )
        if not ready_poll["ready"]:
            raise RuntimeError("engine did not become ready within 60 s")

        before_test = await ih.snapshot(browser, session)
        report["before_test"] = {
            "engine_status": before_test["engine_status"],
            "runtime_counters": before_test["runtime_counters"],
            "activity": before_test["activity"],
        }
        init_info = before_test["runtime_counters"].get("initialization") or {}
        report["engine_initialization"] = {
            "warmup_response": warmup_response,
            "ready_poll_attempts": ready_poll["attempts"],
            "ready_poll_ms": ready_poll["elapsed_ms"],
            "runtime_initialization": init_info,
            "provider": before_test["engine_status"].get("provider"),
            "model": before_test["engine_status"].get("model"),
            "model_version": before_test["engine_status"].get("modelVersion"),
            "model_sha256": before_test["engine_status"].get("modelSha256"),
            "execution_provider": before_test["engine_status"].get("executionProvider"),
        }
        print(
            f"init: {init_info.get('outcome')} {init_info.get('ms')}ms provider={before_test['engine_status'].get('executionProvider')}",
            flush=True,
        )

        reset_results = {}
        scenario_workloads = {}

        # ================================================ A + B: same-origin
        stage("scenario A: same-origin video playback and inference")
        await reset_activity(browser, session, "same_origin_start", reset_results)
        pre_a = await ih.snapshot(browser, session)
        same_url = server_a.origin + "/same.html"
        tid_a, sess_a, page_ready_a = await open_page(browser, same_url)
        print(f"same-origin page ready={page_ready_a}", flush=True)
        playing_a = await wait_for_playing(browser, sess_a, "v", timeout=20.0)
        print(
            f"playing={playing_a['playing']} decoded={playing_a['decoded_frames_observed']} wait={playing_a['wait_ms']}ms",
            flush=True,
        )
        state_a_play = playing_a.get("state_at_pass") or await video_state(browser, sess_a, "v")
        shot_a = await screenshot(
            browser, sess_a, os.path.join(screenshots_dir, f"video_same_origin_{args.browser}.png")
        )

        poll_started = time.time()
        a_samples = []
        a_target = {"vs": 0, "ic": 0, "mc": 0}
        deadline = time.time() + 45.0
        while time.time() < deadline:
            try:
                snap_now = await ih.snapshot(browser, session)
            except Exception:
                snap_now = None
            if snap_now is not None:
                vs = int(snap_now["activity"].get("videoFramesScanned", 0)) - int(
                    pre_a["activity"].get("videoFramesScanned", 0)
                )
                ic = int(snap_now["runtime_counters"].get("inferenceCompleted") or 0) - int(
                    pre_a["runtime_counters"].get("inferenceCompleted") or 0
                )
                mc = int(snap_now["runtime_counters"].get("modelInferenceCompleted") or 0) - int(
                    pre_a["runtime_counters"].get("modelInferenceCompleted") or 0
                )
                a_target = {"vs": vs, "ic": ic, "mc": mc}
                a_samples.append(
                    {
                        "t_ms": round((time.time() - poll_started) * 1000),
                        "videoFramesScannedDelta": vs,
                        "inferenceCompletedDelta": ic,
                        "modelInferenceCompletedDelta": mc,
                    }
                )
                if vs >= 3 and ic >= 3 and mc >= 3:
                    break
            await asyncio.sleep(0.5)
        # Let the debounced pageWorkload write for the third frame flush.
        await asyncio.sleep(0.9)
        post_a = await ih.snapshot(browser, session)
        workload_a_end = await read_workload(browser, session)
        videos_a_end = workload_videos(workload_a_end)
        state_a_after = await video_state(browser, sess_a, "v")
        delta_a = snapshot_delta(pre_a, post_a)
        report["scenarios"]["same_origin"] = {
            "url": same_url,
            "page_ready": page_ready_a,
            "playing": playing_a,
            "video_state_after_sampling": state_a_after,
            "screenshot": shot_a,
            "poll_samples": a_samples,
            "elapsed_ms": round((time.time() - poll_started) * 1000),
            "target_deltas": a_target,
            "workload_videos": videos_a_end,
            "workload_frame_time_gaps_ms": [
                frame_time_gaps(v.get("frameTimes") or []) for v in videos_a_end
            ],
            "activity_delta": delta_a["activity_delta"],
            "runtime_counter_delta": delta_a["runtime_counter_delta"],
            "runtime_counters_after": post_a["runtime_counters"],
            "activity_after": post_a["activity"],
        }
        if state_a_after.get("pageUrl") and "blocked.html" in str(state_a_after.get("pageUrl")):
            report["alerts"].append(
                {
                    "type": "page-redirected-by-site-exit",
                    "scenario": "same_origin",
                    "url": state_a_after.get("pageUrl"),
                    "note": "A synthetic video frame produced a site-exit redirect. Recorded for review. Settings were not changed.",
                }
            )
        print(
            f"same-origin deltas: videoFramesScanned={delta_a['activity_delta'].get('videoFramesScanned')} "
            f"inferenceCompleted={delta_a['runtime_counter_delta'].get('inferenceCompleted')} "
            f"modelInferenceCompleted={delta_a['runtime_counter_delta'].get('modelInferenceCompleted')}",
            flush=True,
        )

        # ---------------------------------------------------- B: lifecycle
        stage("scenario B: pause, resume and removal")
        # Pause
        await browser.evaluate(
            "(() => { const v=document.getElementById('v'); if (v) v.pause(); return true; })()",
            sess_a,
            await_promise=False,
        )
        await asyncio.sleep(1.3)  # allow any in-flight inference to settle
        pause_pre = await ih.snapshot(browser, session)
        pause_workload_pre = workload_videos(await read_workload(browser, session))
        pause_state_pre = await video_state(browser, sess_a, "v")
        pause_window_started = time.time()
        await asyncio.sleep(3.5)
        pause_post = await ih.snapshot(browser, session)
        pause_workload_post = workload_videos(await read_workload(browser, session))
        pause_state_post = await video_state(browser, sess_a, "v")
        delta_pause = snapshot_delta(pause_pre, pause_post)
        report["scenarios"]["lifecycle_pause"] = {
            "video_state_before_window": pause_state_pre,
            "video_state_after_window": pause_state_post,
            "quiet_window_ms": round((time.time() - pause_window_started) * 1000),
            "settle_before_window_ms": 1300,
            "activity_delta_in_window": delta_pause["activity_delta"],
            "runtime_counter_delta_in_window": delta_pause["runtime_counter_delta"],
            "workload_videos_before_window": pause_workload_pre,
            "workload_videos_after_window": pause_workload_post,
            "workload_delta_in_window": diff_workload_records(pause_workload_pre, pause_workload_post),
            "totals_after_pause": {
                "activity_videoFramesScanned": pause_post["activity"].get("videoFramesScanned"),
                "runtime_inferenceCompleted": pause_post["runtime_counters"].get("inferenceCompleted"),
            },
        }
        print(
            f"paused: window videoFramesScannedDelta={delta_pause['activity_delta'].get('videoFramesScanned')} "
            f"inferenceCompletedDelta={delta_pause['runtime_counter_delta'].get('inferenceCompleted')}",
            flush=True,
        )

        # Resume
        await browser.evaluate(
            "(() => { const v=document.getElementById('v'); if (v) { const p=v.play(); if (p&&p.catch) p.catch(()=>{}); } return true; })()",
            sess_a,
            await_promise=False,
        )
        resume_started = time.time()
        resume_pre = pause_post
        resume_ok = False
        deadline = time.time() + 15.0
        resume_samples = []
        while time.time() < deadline:
            await asyncio.sleep(0.4)
            try:
                snap_now = await ih.snapshot(browser, session)
            except Exception:
                continue
            vs = int(snap_now["activity"].get("videoFramesScanned", 0)) - int(
                resume_pre["activity"].get("videoFramesScanned", 0)
            )
            ic = int(snap_now["runtime_counters"].get("inferenceCompleted") or 0) - int(
                resume_pre["runtime_counters"].get("inferenceCompleted") or 0
            )
            resume_samples.append(
                {
                    "t_ms": round((time.time() - resume_started) * 1000),
                    "videoFramesScannedDelta": vs,
                    "inferenceCompletedDelta": ic,
                }
            )
            if vs >= 1 and ic >= 1:
                resume_ok = True
                break
        await asyncio.sleep(0.8)
        resume_state = await video_state(browser, sess_a, "v")
        resume_post = await ih.snapshot(browser, session)
        delta_resume = snapshot_delta(resume_pre, resume_post)
        resume_workload = workload_videos(await read_workload(browser, session))
        report["scenarios"]["lifecycle_resume"] = {
            "resume_observed": resume_ok,
            "time_to_resume_sample_ms": round((time.time() - resume_started) * 1000),
            "samples": resume_samples,
            "video_state_after_resume": resume_state,
            "activity_delta": delta_resume["activity_delta"],
            "runtime_counter_delta": delta_resume["runtime_counter_delta"],
            "workload_videos": resume_workload,
        }
        print(
            f"resumed={resume_ok} videoFramesScannedDelta={delta_resume['activity_delta'].get('videoFramesScanned')} "
            f"inferenceCompletedDelta={delta_resume['runtime_counter_delta'].get('inferenceCompleted')}",
            flush=True,
        )

        # Removal
        await browser.evaluate(
            "(() => { const v=document.getElementById('v'); if (v) v.remove(); return true; })()",
            sess_a,
            await_promise=False,
        )
        removal_started = time.time()
        await asyncio.sleep(1.6)  # allow any in-flight inference to settle
        remove_pre = await ih.snapshot(browser, session)
        remove_workload_pre = workload_videos(await read_workload(browser, session))
        remove_window_started = time.time()
        await asyncio.sleep(3.5)
        remove_post = await ih.snapshot(browser, session)
        remove_workload_post = workload_videos(await read_workload(browser, session))
        remove_delta = snapshot_delta(remove_pre, remove_post)
        removed_recs = [r for r in remove_workload_post if r.get("removed") is True]
        report["scenarios"]["lifecycle_removal"] = {
            "removed_after_ms": round((time.time() - removal_started) * 1000),
            "settle_before_window_ms": 1600,
            "quiet_window_ms": round((time.time() - remove_window_started) * 1000),
            "activity_delta_in_window": remove_delta["activity_delta"],
            "runtime_counter_delta_in_window": remove_delta["runtime_counter_delta"],
            "workload_videos_before_window": remove_workload_pre,
            "workload_videos_after_window": remove_workload_post,
            "workload_delta_in_window": diff_workload_records(remove_workload_pre, remove_workload_post),
            "workload_records_marked_removed": removed_recs,
            "video_element_exists_after_removal": (await video_state(browser, sess_a, "v")).get("exists"),
        }
        print(
            f"removed: window videoFramesScannedDelta={remove_delta['activity_delta'].get('videoFramesScanned')} "
            f"inferenceCompletedDelta={remove_delta['runtime_counter_delta'].get('inferenceCompleted')} "
            f"removedMarked={bool(removed_recs)}",
            flush=True,
        )
        await close_page(browser, tid_a)
        await asyncio.sleep(0.6)

        # ==================================== C1: cross-origin no CORS
        stage("scenario C1: cross-origin video without CORS")
        await reset_activity(browser, session, "cross_origin_no_cors_start", reset_results)
        pre_c1 = await ih.snapshot(browser, session)
        nocors_url = server_a.origin + "/nocors.html"
        tid_c1, sess_c1, page_ready_c1 = await open_page(browser, nocors_url)
        playing_c1 = await wait_for_playing(browser, sess_c1, "v", timeout=20.0)
        print(
            f"no-cors video playing={playing_c1['playing']} decoded={playing_c1['decoded_frames_observed']}",
            flush=True,
        )
        nocors_started = time.time()
        nocors_unavailable = 0
        deadline = time.time() + 15.0
        while time.time() < deadline:
            await asyncio.sleep(0.5)
            try:
                act_now = ih.activity_counters(await ih.read_storage_value(browser, session, "activity"))
                nocors_unavailable = int(act_now.get("unavailableCaptures", 0)) - int(
                    pre_c1["activity"].get("unavailableCaptures", 0)
                )
                wl_now = workload_videos(await read_workload(browser, session))
                if nocors_unavailable >= 1 and any(int(v.get("unusableCaptures") or 0) >= 2 for v in wl_now):
                    break
            except Exception:
                pass
        await asyncio.sleep(2.0)  # allow any stop state and workload save to settle
        post_c1 = await ih.snapshot(browser, session)
        nocors_workload = workload_videos(await read_workload(browser, session))
        nocors_state = await video_state(browser, sess_c1, "v")
        delta_c1 = snapshot_delta(pre_c1, post_c1)
        shot_c1 = await screenshot(
            browser, sess_c1, os.path.join(screenshots_dir, f"video_cross_origin_no_cors_{args.browser}.png")
        )
        report["scenarios"]["cross_origin_no_cors"] = {
            "url": nocors_url,
            "video_source_origin": server_b.origin,
            "page_ready": page_ready_c1,
            "playing": playing_c1,
            "elapsed_ms": round((time.time() - nocors_started) * 1000),
            "video_state_after": nocors_state,
            "screenshot": shot_c1,
            "workload_videos": nocors_workload,
            "activity_delta": delta_c1["activity_delta"],
            "runtime_counter_delta": delta_c1["runtime_counter_delta"],
            "unavailable_capture_recorded": nocors_unavailable >= 1,
            "note": "Inaccessible cross-origin frames are recorded as unavailable captures and must never be counted as successful inference or safe content.",
        }
        print(
            f"no-cors deltas: unavailableCaptures={delta_c1['activity_delta'].get('unavailableCaptures')} "
            f"videoFramesScanned={delta_c1['activity_delta'].get('videoFramesScanned')} "
            f"inferenceCompleted={delta_c1['runtime_counter_delta'].get('inferenceCompleted')}",
            flush=True,
        )
        await close_page(browser, tid_c1)
        await asyncio.sleep(0.6)

        # ====================================== C2: cross-origin with CORS
        stage("scenario C2: cross-origin video with CORS and crossOrigin=anonymous")
        await reset_activity(browser, session, "cross_origin_cors_start", reset_results)
        pre_c2 = await ih.snapshot(browser, session)
        cors_url = server_a.origin + "/cors.html"
        tid_c2, sess_c2, page_ready_c2 = await open_page(browser, cors_url)
        playing_c2 = await wait_for_playing(browser, sess_c2, "v", timeout=20.0)
        print(
            f"cors video playing={playing_c2['playing']} decoded={playing_c2['decoded_frames_observed']}",
            flush=True,
        )
        cors_started = time.time()
        cors_samples = []
        cors_target = {"vs": 0, "ic": 0, "mc": 0, "unavail": 0}
        deadline = time.time() + 30.0
        while time.time() < deadline:
            await asyncio.sleep(0.5)
            try:
                snap_now = await ih.snapshot(browser, session)
            except Exception:
                continue
            vs = int(snap_now["activity"].get("videoFramesScanned", 0)) - int(
                pre_c2["activity"].get("videoFramesScanned", 0)
            )
            ic = int(snap_now["runtime_counters"].get("inferenceCompleted") or 0) - int(
                pre_c2["runtime_counters"].get("inferenceCompleted") or 0
            )
            mc = int(snap_now["runtime_counters"].get("modelInferenceCompleted") or 0) - int(
                pre_c2["runtime_counters"].get("modelInferenceCompleted") or 0
            )
            unavail = int(snap_now["activity"].get("unavailableCaptures", 0)) - int(
                pre_c2["activity"].get("unavailableCaptures", 0)
            )
            cors_target = {"vs": vs, "ic": ic, "mc": mc, "unavail": unavail}
            cors_samples.append(
                {
                    "t_ms": round((time.time() - cors_started) * 1000),
                    "videoFramesScannedDelta": vs,
                    "inferenceCompletedDelta": ic,
                    "modelInferenceCompletedDelta": mc,
                    "unavailableCapturesDelta": unavail,
                }
            )
            if vs >= 2 and ic >= 2 and mc >= 2:
                break
        await asyncio.sleep(0.7)
        post_c2 = await ih.snapshot(browser, session)
        cors_workload = workload_videos(await read_workload(browser, session))
        cors_state = await video_state(browser, sess_c2, "v")
        delta_c2 = snapshot_delta(pre_c2, post_c2)
        shot_c2 = await screenshot(
            browser, sess_c2, os.path.join(screenshots_dir, f"video_cross_origin_cors_{args.browser}.png")
        )
        report["scenarios"]["cross_origin_cors"] = {
            "url": cors_url,
            "video_source_origin": server_c.origin,
            "video_cross_origin_attribute": "anonymous",
            "page_ready": page_ready_c2,
            "playing": playing_c2,
            "elapsed_ms": round((time.time() - cors_started) * 1000),
            "video_state_after": cors_state,
            "screenshot": shot_c2,
            "poll_samples": cors_samples,
            "target_deltas": cors_target,
            "workload_videos": cors_workload,
            "workload_frame_time_gaps_ms": [
                frame_time_gaps(v.get("frameTimes") or []) for v in cors_workload
            ],
            "activity_delta": delta_c2["activity_delta"],
            "runtime_counter_delta": delta_c2["runtime_counter_delta"],
        }
        print(
            f"cors deltas: videoFramesScanned={delta_c2['activity_delta'].get('videoFramesScanned')} "
            f"inferenceCompleted={delta_c2['runtime_counter_delta'].get('inferenceCompleted')} "
            f"unavailableCaptures={delta_c2['activity_delta'].get('unavailableCaptures')}",
            flush=True,
        )
        await close_page(browser, tid_c2)
        await asyncio.sleep(0.6)

        # =========================================== D: multi-video fairness
        stage("scenario D: multi-video fairness")
        await reset_activity(browser, session, "multi_video_start", reset_results)
        pre_d = await ih.snapshot(browser, session)
        multi_url = server_a.origin + "/multi.html"
        tid_d, sess_d, page_ready_d = await open_page(browser, multi_url)
        playing_d1 = await wait_for_playing(browser, sess_d, "v1", timeout=20.0)
        playing_d2 = await wait_for_playing(browser, sess_d, "v2", timeout=20.0)
        playing_d3 = await wait_for_playing(browser, sess_d, "v3", timeout=20.0)
        print(
            f"multi playing: v1={playing_d1['playing']} v2={playing_d2['playing']} v3={playing_d3['playing']}",
            flush=True,
        )
        multi_started = time.time()
        multi_target = {"vs": 0, "ic": 0, "mc": 0}
        deadline = time.time() + 45.0
        multi_initial = []
        while time.time() < deadline:
            await asyncio.sleep(0.5)
            try:
                snap_now = await ih.snapshot(browser, session)
                wl_now = workload_videos(await read_workload(browser, session))
            except Exception:
                continue
            vs = int(snap_now["activity"].get("videoFramesScanned", 0)) - int(
                pre_d["activity"].get("videoFramesScanned", 0)
            )
            ic = int(snap_now["runtime_counters"].get("inferenceCompleted") or 0) - int(
                pre_d["runtime_counters"].get("inferenceCompleted") or 0
            )
            mc = int(snap_now["runtime_counters"].get("modelInferenceCompleted") or 0) - int(
                pre_d["runtime_counters"].get("modelInferenceCompleted") or 0
            )
            multi_target = {"vs": vs, "ic": ic, "mc": mc}
            multi_initial = wl_now
            if (
                len(wl_now) >= 3
                and all(int(v.get("framesCompleted") or 0) >= 1 for v in wl_now[:3])
                and vs >= 3
                and ic >= 3
                and mc >= 3
            ):
                break
        multi_initial = await read_workload(browser, session)
        multi_initial_videos = workload_videos(multi_initial)
        shot_d_before = await screenshot(
            browser, sess_d, os.path.join(screenshots_dir, f"video_multi_before_{args.browser}.png")
        )
        print(
            f"multi initial: scannedDelta={multi_target['vs']} videos={len(multi_initial_videos)} "
            f"framesCompleted={[v.get('framesCompleted') for v in multi_initial_videos[:3]]}",
            flush=True,
        )

        # Pause v1: v2 and v3 must continue.
        await browser.evaluate(
            "(() => { const v=document.getElementById('v1'); if (v) v.pause(); return true; })()",
            sess_d,
            await_promise=False,
        )
        await asyncio.sleep(1.4)
        pause_d_pre_snap = await ih.snapshot(browser, session)
        pause_d_pre_wl = workload_videos(await read_workload(browser, session))
        states_d_pause_pre = {
            vid: await video_state(browser, sess_d, vid) for vid in ("v1", "v2", "v3")
        }
        await asyncio.sleep(4.0)
        pause_d_post_snap = await ih.snapshot(browser, session)
        pause_d_post_wl = workload_videos(await read_workload(browser, session))
        states_d_pause_post = {
            vid: await video_state(browser, sess_d, vid) for vid in ("v1", "v2", "v3")
        }
        delta_d_pause = snapshot_delta(pause_d_pre_snap, pause_d_post_snap)
        pause_diff = diff_workload_records(pause_d_pre_wl, pause_d_post_wl)
        report["scenarios"]["multi_video_pause"] = {
            "per_video_state_before_window": states_d_pause_pre,
            "per_video_state_after_window": states_d_pause_post,
            "workload_delta_in_window": pause_diff,
            "activity_delta_in_window": delta_d_pause["activity_delta"],
            "runtime_counter_delta_in_window": delta_d_pause["runtime_counter_delta"],
            "note": "v1 was paused; the record with pausedTicksDelta > 0 is the paused video. Other videos must keep sampling.",
        }
        print(
            "multi pause deltas: "
            + ", ".join(
                f"rec{r['index']}:sent+{r['framesSentDelta']}/pausedTicks+{r['pausedTicksDelta']}"
                for r in pause_diff
            ),
            flush=True,
        )

        # Remove v2: remaining playing video v3 must continue.
        await browser.evaluate(
            "(() => { const v=document.getElementById('v2'); if (v) v.remove(); return true; })()",
            sess_d,
            await_promise=False,
        )
        await asyncio.sleep(1.8)
        remove_d_pre_snap = await ih.snapshot(browser, session)
        remove_d_pre_wl = workload_videos(await read_workload(browser, session))
        await asyncio.sleep(4.0)
        remove_d_post_snap = await ih.snapshot(browser, session)
        remove_d_post_wl = workload_videos(await read_workload(browser, session))
        states_d_remove_post = {
            vid: await video_state(browser, sess_d, vid) for vid in ("v1", "v2", "v3")
        }
        delta_d_remove = snapshot_delta(remove_d_pre_snap, remove_d_post_snap)
        remove_diff = diff_workload_records(remove_d_pre_wl, remove_d_post_wl)
        shot_d_after = await screenshot(
            browser, sess_d, os.path.join(screenshots_dir, f"video_multi_after_{args.browser}.png")
        )
        report["scenarios"]["multi_video_removal"] = {
            "per_video_state_after": states_d_remove_post,
            "workload_delta_in_window": remove_diff,
            "activity_delta_in_window": delta_d_remove["activity_delta"],
            "runtime_counter_delta_in_window": delta_d_remove["runtime_counter_delta"],
            "screenshot": shot_d_after,
            "note": "v2 was removed; its record must be marked removed and stop sampling, while v3 keeps sampling.",
        }
        print(
            "multi remove deltas: "
            + ", ".join(
                f"rec{r['index']}:sent+{r['framesSentDelta']}/removed={r['removed']}"
                for r in remove_diff
            ),
            flush=True,
        )

        post_d = await ih.snapshot(browser, session)
        multi_workload_final = workload_videos(await read_workload(browser, session))
        delta_d = snapshot_delta(pre_d, post_d)
        report["scenarios"]["multi_video"] = {
            "url": multi_url,
            "page_ready": page_ready_d,
            "playing": {"v1": playing_d1, "v2": playing_d2, "v3": playing_d3},
            "elapsed_ms": round((time.time() - multi_started) * 1000),
            "screenshot_before_pause": shot_d_before,
            "screenshot_after": shot_d_after,
            "workload_videos_initial": multi_initial_videos,
            "workload_videos_final": multi_workload_final,
            "target_deltas": multi_target,
            "activity_delta": delta_d["activity_delta"],
            "runtime_counter_delta": delta_d["runtime_counter_delta"],
            "runtime_counters_after": post_d["runtime_counters"],
            "activity_after": post_d["activity"],
            "final_video_states": states_d_remove_post,
        }
        await close_page(browser, tid_d)
        await asyncio.sleep(0.4)

        # --------------------------------------------------------- final
        final_snap = await ih.snapshot(browser, session)
        total_delta = snapshot_delta(before_test, final_snap)
        report["final"] = {
            "engine_status": final_snap["engine_status"],
            "runtime_counters": final_snap["runtime_counters"],
            "activity": final_snap["activity"],
        }
        report["totals"] = {
            "runtime_counter_delta_before_test_to_final": total_delta["runtime_counter_delta"],
            "activity_delta_before_test_to_final": total_delta["activity_delta"],
            "reset_activity_responses": reset_results,
            "scenario_activity_deltas": {
                "same_origin": report["scenarios"]["same_origin"]["activity_delta"],
                "cross_origin_no_cors": report["scenarios"]["cross_origin_no_cors"]["activity_delta"],
                "cross_origin_cors": report["scenarios"]["cross_origin_cors"]["activity_delta"],
                "multi_video": report["scenarios"]["multi_video"]["activity_delta"],
            },
            "scenario_runtime_deltas": {
                "same_origin": report["scenarios"]["same_origin"]["runtime_counter_delta"],
                "cross_origin_no_cors": report["scenarios"]["cross_origin_no_cors"]["runtime_counter_delta"],
                "cross_origin_cors": report["scenarios"]["cross_origin_cors"]["runtime_counter_delta"],
                "multi_video": report["scenarios"]["multi_video"]["runtime_counter_delta"],
            },
        }
        report["server_request_counts"] = {}
        for item in requests_log:
            key = item["server"] + ":" + item.get("method", "GET") + ":" + item["path"]
            report["server_request_counts"][key] = report["server_request_counts"].get(key, 0) + 1

        # -------------------------------------------------- verdicts/alerts
        video_marks = {}
        for vid in ("v1", "v2", "v3"):
            mark = {
                "same_origin_after": report["scenarios"]["same_origin"]["video_state_after_sampling"].get(
                    "guardianMark"
                )
            }
            video_marks[vid] = mark
        report["verdicts"] = {
            "same_origin_video_marks": video_marks,
            "videoFramesFlagged_total_delta": total_delta["activity_delta"].get("videoFramesFlagged"),
            "videoFramesScanned_total_delta": total_delta["activity_delta"].get("videoFramesScanned"),
            "note": "Verdicts are the model's actual outputs for harmless synthetic abstract frames. They are recorded as-is, not forced.",
        }
        flagged_delta = int(total_delta["activity_delta"].get("videoFramesFlagged") or 0)
        if flagged_delta > 0:
            report["alerts"].append(
                {
                    "type": "synthetic-video-frames-flagged",
                    "flaggedFrames": flagged_delta,
                    "note": "Harmless synthetic abstract video frames received explicit/suggestive verdicts. Recorded for review. Thresholds were not changed.",
                }
            )
        for scenario_name in ("cross_origin_cors", "multi_video"):
            state = report["scenarios"][scenario_name].get("final_video_states") or {}
            for vid_name, st in state.items():
                if st and st.get("pageUrl") and "blocked.html" in str(st.get("pageUrl")):
                    report["alerts"].append(
                        {
                            "type": "page-redirected-by-site-exit",
                            "scenario": scenario_name,
                            "video": vid_name,
                            "url": st.get("pageUrl"),
                            "note": "A synthetic frame verdict redirected the local test page. Recorded for review. Settings were not changed.",
                        }
                    )
                    break
        if total_delta["runtime_counter_delta"].get("queueFailures"):
            report["alerts"].append(
                {
                    "type": "queue-failures-observed",
                    "queueFailuresDelta": total_delta["runtime_counter_delta"].get("queueFailures"),
                }
            )

        # ---------------------------------------------------------- checks
        so = report["scenarios"]["same_origin"]
        so_act = so["activity_delta"]
        so_rt = so["runtime_counter_delta"]
        so_state = so["playing"].get("state_at_pass") or {}
        so_videos = so["workload_videos"]
        so_primary = so_videos[0] if so_videos else {}
        so_gaps = frame_time_gaps(so_primary.get("frameTimes") or [])
        independent_samples = len(so_primary.get("frameTimes") or []) >= 3 and (
            bool(so_gaps) and min(so_gaps) >= 700
        )
        decoded_ok = bool(
            so["playing"].get("playing")
            and so["playing"].get("decoded_frames_observed")
            and int(so_state.get("readyState") or 0) >= 2
            and so_state.get("paused") is False
            and int(so_state.get("videoWidth") or 0) > 0
        )
        pause_sc = report["scenarios"]["lifecycle_pause"]
        pause_act = pause_sc["activity_delta_in_window"]
        pause_rt = pause_sc["runtime_counter_delta_in_window"]
        pause_videos_delta = pause_sc["workload_delta_in_window"]
        pause_stopped = (
            int(pause_act.get("videoFramesScanned", 0) or 0) == 0
            and int(pause_rt.get("inferenceCompleted", 0) or 0) == 0
            and any(
                int(r.get("pausedTicksDelta", 0) or 0) > 0 and int(r.get("framesSentDelta", 0) or 0) == 0
                for r in pause_videos_delta
            )
        )
        resume_sc = report["scenarios"]["lifecycle_resume"]
        resume_act = resume_sc["activity_delta"]
        resume_rt = resume_sc["runtime_counter_delta"]
        resume_ok = bool(
            resume_sc.get("resume_observed")
            and int(resume_act.get("videoFramesScanned", 0) or 0) >= 1
            and int(resume_rt.get("inferenceCompleted", 0) or 0) >= 1
            and resume_sc.get("video_state_after_resume", {}).get("paused") is False
        )
        remove_sc = report["scenarios"]["lifecycle_removal"]
        remove_act = remove_sc["activity_delta_in_window"]
        remove_rt = remove_sc["runtime_counter_delta_in_window"]
        remove_ok = bool(
            int(remove_act.get("videoFramesScanned", 0) or 0) == 0
            and int(remove_rt.get("inferenceCompleted", 0) or 0) == 0
            and len(remove_sc.get("workload_records_marked_removed") or []) >= 1
            and remove_sc.get("video_element_exists_after_removal") is False
        )
        c1 = report["scenarios"]["cross_origin_no_cors"]
        c1_act = c1["activity_delta"]
        c1_rt = c1["runtime_counter_delta"]
        c1_ok = bool(
            int(c1_act.get("unavailableCaptures", 0) or 0) >= 1
            and int(c1_act.get("videoFramesScanned", 0) or 0) == 0
            and int(c1_rt.get("inferenceCompleted", 0) or 0) == 0
            and int(c1_rt.get("modelInferenceCompleted", 0) or 0) == 0
            and any(int(v.get("unusableCaptures") or 0) >= 2 for v in c1["workload_videos"])
            and c1["playing"].get("playing") is True
        )
        c2 = report["scenarios"]["cross_origin_cors"]
        c2_act = c2["activity_delta"]
        c2_rt = c2["runtime_counter_delta"]
        c2_scanned = int(c2_act.get("videoFramesScanned", 0) or 0)
        c2_inference = int(c2_rt.get("inferenceCompleted", 0) or 0)
        c2_model = int(c2_rt.get("modelInferenceCompleted", 0) or 0)
        c2_ok = bool(
            c2["playing"].get("playing") is True
            and c2_scanned >= 1
            and c2_inference >= c2_scanned
            and c2_model >= c2_scanned
            and int(c2_act.get("unavailableCaptures", 0) or 0) == 0
            and int(c2_act.get("failedInference", 0) or 0) == 0
            and int(c2_act.get("timeouts", 0) or 0) == 0
        )
        d = report["scenarios"]["multi_video"]
        d_wl_initial = d["workload_videos_initial"]
        d_pause = report["scenarios"]["multi_video_pause"]
        d_remove = report["scenarios"]["multi_video_removal"]
        d_act = d["activity_delta"]
        d_rt = d["runtime_counter_delta"]
        multi_sampled = bool(
            len(d_wl_initial) >= 3
            and all(int(v.get("framesCompleted") or 0) >= 1 for v in d_wl_initial[:3])
            and all(int(v.get("framesSent") or 0) >= 1 for v in d_wl_initial[:3])
            and int(d_act.get("videoFramesScanned", 0) or 0) >= 3
        )
        pause_diff = d_pause["workload_delta_in_window"]
        paused_recs = [r for r in pause_diff if int(r.get("pausedTicksDelta", 0) or 0) > 0]
        continuing_recs = [
            r
            for r in pause_diff
            if r not in paused_recs and int(r.get("framesSentDelta", 0) or 0) >= 1
        ]
        pause_fairness_ok = bool(
            len(paused_recs) >= 1
            and all(int(r.get("framesSentDelta", 0) or 0) == 0 for r in paused_recs)
            and len(continuing_recs) >= 2
            and d_pause["per_video_state_after_window"].get("v1", {}).get("paused") is True
            and d_pause["per_video_state_after_window"].get("v2", {}).get("paused") is False
            and d_pause["per_video_state_after_window"].get("v3", {}).get("paused") is False
        )
        remove_diff = d_remove["workload_delta_in_window"]
        removed_recs = [r for r in remove_diff if r.get("removed") is True]
        removed_stopped = [r for r in removed_recs if int(r.get("framesSentDelta", 0) or 0) == 0]
        active_after_remove = [
            r
            for r in remove_diff
            if r.get("removed") is not True
            and int(r.get("pausedTicksDelta", 0) or 0) == 0
            and int(r.get("framesSentDelta", 0) or 0) >= 1
        ]
        remove_fairness_ok = bool(
            len(removed_recs) >= 1
            and len(removed_stopped) >= 1
            and len(active_after_remove) >= 1
            and d_remove["per_video_state_after"].get("v2", {}).get("exists") is False
            and d_remove["per_video_state_after"].get("v3", {}).get("paused") is False
        )
        multi_rt_ok = bool(
            int(d_rt.get("inferenceCompleted", 0) or 0) >= int(d_act.get("videoFramesScanned", 0) or 0)
            and int(d_rt.get("inferenceCompleted", 0) or 0) >= 3
            and int(d_rt.get("modelInferenceCompleted", 0) or 0) >= 3
            and int(d_rt.get("inferenceFailed", 0) or 0) == 0
            and int(d_rt.get("timeouts", 0) or 0) == 0
            and int(d_rt.get("queueFailures", 0) or 0) == 0
            and int(d_act.get("failedInference", 0) or 0) == 0
            and int(d_act.get("timeouts", 0) or 0) == 0
            and int(d_act.get("queueFailures", 0) or 0) == 0
            and int(d_act.get("unavailableCaptures", 0) or 0) == 0
        )
        so_failed = (
            int(so_rt.get("inferenceFailed", 0) or 0) == 0
            and int(so_rt.get("timeouts", 0) or 0) == 0
            and int(so_rt.get("queueFailures", 0) or 0) == 0
            and int(so_act.get("failedInference", 0) or 0) == 0
            and int(so_act.get("timeouts", 0) or 0) == 0
            and int(so_act.get("queueFailures", 0) or 0) == 0
        )
        no_hidden_success = bool(
            so_failed
            and c2_ok
            and c1_ok
            and int(so_act.get("unavailableCaptures", 0) or 0) == 0
            and int(d_act.get("unavailableCaptures", 0) or 0) == 0
            and int(total_delta["activity_delta"].get("failedInference", 0) or 0) == 0
            and int(total_delta["activity_delta"].get("timeouts", 0) or 0) == 0
            and int(total_delta["activity_delta"].get("queueFailures", 0) or 0) == 0
            and int(total_delta["runtime_counter_delta"].get("inferenceFailed", 0) or 0) == 0
            and int(total_delta["runtime_counter_delta"].get("timeouts", 0) or 0) == 0
            and int(total_delta["runtime_counter_delta"].get("queueFailures", 0) or 0) == 0
        )
        init_outcome = (init_info or {}).get("outcome")
        model_initialized = bool(
            ready_poll["ready"] and init_outcome == "success" and before_test["engine_status"].get("ready") is True
        )
        runtime_exposed = "modelInferenceCompleted" in (
            before_test["runtime_counters"].get("exposedKeys") or []
        )

        checks = [
            (
                "exact ZIP SHA-256 matches expected",
                report["zip"].get("sha_matches_expected") is True,
                report["zip"].get("sha256"),
            ),
            (
                "ZIP size and file count match expected",
                bool(report["zip"].get("size_matches_expected") and report["zip"].get("file_count_matches_expected")),
                f"size={report['zip'].get('size_bytes')} files={report['zip'].get('file_count')}",
            ),
            (
                "extracted model SHA-256 and size match expected",
                report["model"].get("matches_expected") is True,
                f"{report['model'].get('sha256')} / {report['model'].get('size_bytes')} bytes",
            ),
            (
                "extension loaded from extracted exact ZIP in clean profile and identity verified",
                report["extension"].get("identity_verified_from_origin_page") is True,
                ext_id,
            ),
            (
                "model initialized successfully",
                model_initialized,
                f"ready={ready_poll['ready']} outcome={init_outcome} init_ms={init_info.get('ms')}",
            ),
            (
                "same-origin video is playing and decoded frames are observed",
                decoded_ok,
                f"playing={so['playing'].get('playing')} readyState={so_state.get('readyState')} "
                f"currentTime={so_state.get('currentTime')} totalVideoFrames={so_state.get('totalVideoFrames')}",
            ),
            (
                "same-origin video: at least 3 independently sampled frames scanned",
                bool(int(so_act.get("videoFramesScanned", 0) or 0) >= 3 and independent_samples),
                f"videoFramesScannedDelta={so_act.get('videoFramesScanned')} "
                f"frameTimes={len(so_primary.get('frameTimes') or [])} gaps_ms={so_gaps}",
            ),
            (
                "same-origin video: actual model inference counters increased (inferenceCompleted and modelInferenceCompleted >= 3)",
                bool(
                    runtime_exposed
                    and int(so_rt.get("inferenceCompleted", 0) or 0) >= 3
                    and int(so_rt.get("modelInferenceCompleted", 0) or 0) >= 3
                    and int(so_rt.get("preprocessingCompleted", 0) or 0) >= 3
                    and int(so_rt.get("inferenceCompleted", 0) or 0)
                    >= int(so_act.get("videoFramesScanned", 0) or 0)
                ),
                f"inferenceCompleted={so_rt.get('inferenceCompleted')} "
                f"modelInferenceCompleted={so_rt.get('modelInferenceCompleted')} "
                f"preprocessingCompleted={so_rt.get('preprocessingCompleted')}",
            ),
            (
                "same-origin video: no inference failure, timeout, queue failure or unavailable capture",
                bool(so_failed and int(so_act.get("unavailableCaptures", 0) or 0) == 0),
                f"failedInference={so_act.get('failedInference')} timeouts={so_rt.get('timeouts')} "
                f"queueFailures={so_rt.get('queueFailures')} unavailableCaptures={so_act.get('unavailableCaptures')}",
            ),
            (
                "pause: new frame sampling stops after in-flight work settles",
                pause_stopped,
                f"window_videoFramesScannedDelta={pause_act.get('videoFramesScanned')} "
                f"window_inferenceCompletedDelta={pause_rt.get('inferenceCompleted')} "
                f"pausedTicksObserved={[r.get('pausedTicksDelta') for r in pause_videos_delta]}",
            ),
            (
                "resume: sampling resumes after play()",
                resume_ok,
                f"videoFramesScannedDelta={resume_act.get('videoFramesScanned')} "
                f"inferenceCompletedDelta={resume_rt.get('inferenceCompleted')} "
                f"paused_after={resume_sc.get('video_state_after_resume', {}).get('paused')}",
            ),
            (
                "removal: sampling stops after the video element is removed",
                remove_ok,
                f"window_videoFramesScannedDelta={remove_act.get('videoFramesScanned')} "
                f"window_inferenceCompletedDelta={remove_rt.get('inferenceCompleted')} "
                f"removedMarked={len(remove_sc.get('workload_records_marked_removed') or [])}",
            ),
            (
                "cross-origin without CORS: unavailable capture recorded, never counted as successful inference",
                c1_ok,
                f"unavailableCapturesDelta={c1_act.get('unavailableCaptures')} "
                f"videoFramesScannedDelta={c1_act.get('videoFramesScanned')} "
                f"inferenceCompletedDelta={c1_rt.get('inferenceCompleted')} "
                f"unusableCaptures={[v.get('unusableCaptures') for v in c1['workload_videos']]}",
            ),
            (
                "cross-origin with CORS and crossOrigin=anonymous: frames captured and inference counters increased",
                c2_ok,
                f"videoFramesScannedDelta={c2_scanned} inferenceCompletedDelta={c2_inference} "
                f"modelInferenceCompletedDelta={c2_model} unavailableCapturesDelta={c2_act.get('unavailableCaptures')}",
            ),
            (
                "multi-video: all three videos received sampling opportunities",
                multi_sampled,
                f"videosTracked={len(d_wl_initial)} "
                f"framesCompleted={[v.get('framesCompleted') for v in d_wl_initial[:3]]} "
                f"videoFramesScannedDelta={d_act.get('videoFramesScanned')}",
            ),
            (
                "multi-video: pausing one video stops it while the other two continue",
                pause_fairness_ok,
                f"pausedRecords={[r.get('index') for r in paused_recs]} "
                f"pausedSentDelta={[r.get('framesSentDelta') for r in paused_recs]} "
                f"continuingRecords={[r.get('index') for r in continuing_recs]} "
                f"continuingSentDelta={[r.get('framesSentDelta') for r in continuing_recs]}",
            ),
            (
                "multi-video: removing one video stops it while a remaining video continues",
                remove_fairness_ok,
                f"removedRecords={[r.get('index') for r in removed_recs]} "
                f"removedSentDelta={[r.get('framesSentDelta') for r in removed_recs]} "
                f"activeRecords={[r.get('index') for r in active_after_remove]} "
                f"activeSentDelta={[r.get('framesSentDelta') for r in active_after_remove]}",
            ),
            (
                "multi-video: inference counters increase with no failure, timeout or queue failure",
                multi_rt_ok,
                f"videoFramesScannedDelta={d_act.get('videoFramesScanned')} "
                f"inferenceCompletedDelta={d_rt.get('inferenceCompleted')} "
                f"modelInferenceCompletedDelta={d_rt.get('modelInferenceCompleted')} "
                f"inferenceFailed={d_rt.get('inferenceFailed')} timeouts={d_rt.get('timeouts')} "
                f"queueFailures={d_rt.get('queueFailures')}",
            ),
            (
                "no failure, timeout or unavailable capture is silently counted as successful inference",
                no_hidden_success,
                f"total_videoFramesScannedDelta={total_delta['activity_delta'].get('videoFramesScanned')} "
                f"total_inferenceCompletedDelta={total_delta['runtime_counter_delta'].get('inferenceCompleted')} "
                f"total_unavailableCapturesDelta={total_delta['activity_delta'].get('unavailableCaptures')} "
                f"total_failedInferenceDelta={total_delta['activity_delta'].get('failedInference')}",
            ),
        ]
        report["checks"] = [{"name": name, "ok": bool(ok), "detail": detail} for name, ok, detail in checks]
        passed = sum(1 for item in report["checks"] if item["ok"])
        report["summary"] = {
            "passed": passed,
            "total": len(report["checks"]),
            "all_pass": passed == len(report["checks"]) and not report["errors"],
        }
        for item in report["checks"]:
            print(f"{'PASS' if item['ok'] else 'FAIL'} {item['name']}  ({item['detail']})", flush=True)
        print(f"TOTAL: {passed}/{len(report['checks'])} passed", flush=True)
        print(f"ALERTS: {len(report['alerts'])}", flush=True)
        for alert in report["alerts"]:
            print(f"  ALERT {alert}", flush=True)
    except Exception as exc:  # noqa: BLE001
        report["errors"].append(f"{type(exc).__name__}: {exc}")
        print(f"ERROR: {type(exc).__name__}: {exc}", flush=True)
        report["summary"] = {
            "passed": sum(1 for item in report.get("checks", []) if item.get("ok")),
            "total": len(report.get("checks", [])),
            "all_pass": False,
        }
    finally:
        if browser is not None:
            try:
                bs.stop(browser)
            except Exception:
                pass
            try:
                if browser.log_path and os.path.isfile(browser.log_path):
                    os.makedirs(os.path.dirname(log_out_path), exist_ok=True)
                    shutil.copyfile(browser.log_path, log_out_path)
                    report["browser_log"] = log_out_path
            except Exception as exc:  # noqa: BLE001
                report["browser_log_copy_error"] = str(exc)[:200]
        for server in servers:
            server.stop()
        report["ended_at"] = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
        report["elapsed_s"] = round(time.time() - started_epoch, 2)
        os.makedirs(os.path.dirname(out_abs), exist_ok=True)
        with open(out_abs, "w", encoding="utf-8", newline="\n") as fh:
            json.dump(report, fh, indent=2)
            fh.write("\n")
        if args.keep_temp:
            print(f"temp kept: {tmp}", flush=True)
        else:
            shutil.rmtree(tmp, ignore_errors=True)
        print(f"Report: {out_abs}", flush=True)
    return 0 if report.get("summary", {}).get("all_pass") else 1


def main() -> int:
    ap = argparse.ArgumentParser(description="Exact-ZIP video-frame acceptance test")
    ap.add_argument(
        "--zip",
        default=os.path.join(BASE, "dist", "pornguard-ai-0.14.2-model-backed.VERIFIED-5ccd83f6.zip"),
    )
    ap.add_argument("--browser", default="edge", choices=["edge", "chrome"])
    ap.add_argument("--expected-zip-sha", default=EXPECTED_ZIP_SHA)
    ap.add_argument("--out", default=os.path.join(HERE, "video_inference_report.json"))
    ap.add_argument(
        "--screenshots-dir",
        default=os.path.join(BASE, "evidence", "sprint32_3", "screenshots"),
    )
    ap.add_argument("--keep-temp", action="store_true")
    args = ap.parse_args()
    return asyncio.run(run_test(args))


if __name__ == "__main__":
    sys.exit(main())
