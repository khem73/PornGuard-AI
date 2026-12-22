"""Performance measurement on the exact model-backed ZIP in a real browser.

Measures, on harmless synthetic local fixtures only:
  * model initialization time (offscreen runtime initialization.ms);
  * model inference latency samples (median, p95, average, maximum);
  * image discovery-to-verdict latency (content script pageWorkload metrics);
  * video frame capture-to-verdict latency (content script video metrics);
  * failed scans, timeouts and queue failures;
  * page JS heap and task duration via DevTools Performance metrics.

Run:
    python tools/perf_acceptance_test.py --zip dist/pornguard-ai-0.14.2-model-backed.zip --browser edge
"""
import argparse
import asyncio
import base64
import hashlib
import json
import math
import os
import platform
import shutil
import struct
import sys
import tempfile
import threading
import time
import zipfile
import zlib
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

HERE = os.path.dirname(os.path.abspath(__file__))
BASE = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import browser_smoke as bs

EXPECTED_ZIP_SHA = "88e4d68da849c804f6b1885caaa6603a2af4c95207cea8eb1d7e393247c0e617"
VIDEO_BYTES = open(os.path.join(HERE, "test_video.webm"), "rb").read()


def make_png(w=160, h=160, color=(120, 120, 120)):
    raw = b"".join(b"\x00" + bytes(color) * w for _ in range(h))

    def chunk(tag, data):
        return struct.pack(">I", len(data)) + tag + data + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)

    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0))
            + chunk(b"IDAT", zlib.compress(raw)) + chunk(b"IEND", b""))


IMAGES = {name: make_png(160, 160, color) for name, color in [
    ("g1", (110, 110, 110)), ("g2", (120, 120, 120)), ("g3", (130, 130, 130)), ("g4", (140, 140, 140)),
    ("g5", (125, 125, 125)), ("g6", (135, 135, 135)), ("g7", (115, 115, 115)), ("g8", (145, 145, 145)),
]}
IMAGE_PAGE = ("<!doctype html><meta charset='utf-8'><title>perf-image</title><body>"
              + "".join(f"<img src='/img/{name}.png' width='160' height='160'>" for name in IMAGES)
              + "</body>").encode()
VIDEO_PAGE = open(os.path.join(HERE, "video_test_page.html"), "rb").read()


class Handler(BaseHTTPRequestHandler):
    def log_message(self, *_args):
        return

    def do_GET(self):
        path = self.path.split("?", 1)[0]
        if path == "/images.html":
            body, ctype = IMAGE_PAGE, "text/html; charset=utf-8"
        elif path == "/video_test_page.html":
            body, ctype = VIDEO_PAGE, "text/html; charset=utf-8"
        elif path == "/test_video.webm":
            body, ctype = VIDEO_BYTES, "video/webm"
        elif path.startswith("/img/") and path[5:-4] in IMAGES:
            body, ctype = IMAGES[path[5:-4]], "image/png"
        else:
            self.send_response(404)
            self.end_headers()
            return
        self.send_response(200)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)


def percentile(values, pct):
    if not values:
        return None
    ordered = sorted(values)
    idx = max(0, math.ceil(len(ordered) * pct) - 1)
    return ordered[idx]


def summarize(samples):
    if not samples:
        return {"count": 0, "medianMs": None, "p95Ms": None, "avgMs": None, "maxMs": None}
    ordered = sorted(samples)
    mid = len(ordered) // 2
    median = ordered[mid] if len(ordered) % 2 else (ordered[mid - 1] + ordered[mid]) / 2
    return {
        "count": len(ordered),
        "medianMs": round(median, 1),
        "p95Ms": round(percentile(ordered, 0.95), 1),
        "avgMs": round(sum(ordered) / len(ordered), 1),
        "maxMs": round(max(ordered), 1),
    }


async def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--zip", default=os.path.join(BASE, "dist", "pornguard-ai-0.14.2-model-backed.zip"))
    ap.add_argument("--out", default=os.path.join(HERE, "perf_acceptance_report.json"))
    ap.add_argument("--browser", default="edge", choices=["edge", "chrome"])
    ap.add_argument("--expected-zip-sha", default=EXPECTED_ZIP_SHA)
    args = ap.parse_args()

    report = {"browser": args.browser, "environment": {
        "os": platform.platform(), "machine": platform.machine(), "processor": platform.processor(),
        "cpu_count": os.cpu_count(), "python": platform.python_version(),
    }, "samples": {}, "raw": {}}

    def sha256_file(path):
        h = hashlib.sha256()
        with open(path, "rb") as fh:
            for chunk in iter(lambda: fh.read(65536), b""):
                h.update(chunk)
        return h.hexdigest()

    zip_sha = sha256_file(args.zip)
    report["zip_sha256"] = zip_sha
    report["zip_sha_matches_expected"] = zip_sha == args.expected_zip_sha

    server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    port = server.server_address[1]

    root = tempfile.mkdtemp(prefix="perfexact-")
    ext_dir = os.path.join(root, "extension")
    with zipfile.ZipFile(args.zip) as zf:
        zf.extractall(ext_dir)
    bs.set_browser(args.browser)
    browser = bs.new_browser(root, ext_dir, True, False)
    await browser.connect(wait=90)
    ext_id, _target, _worker = await browser.find_extension("PornGuard AI - Content Blocker", timeout=120)
    report["browser_version"] = (await browser.send("Browser.getVersion")).get("product", "")

    created = await browser.send("Target.createTarget", {"url": f"chrome-extension://{ext_id}/options.html"})
    ptid = created["targetId"]
    ps = await browser.attach(ptid)
    await browser.send("Performance.enable", {}, ps)
    for _ in range(40):
        await asyncio.sleep(0.3)
        try:
            if await browser.evaluate("typeof chrome !== 'undefined' && !!chrome.runtime", ps, await_promise=False):
                break
        except Exception:
            pass
    await asyncio.sleep(1.5)

    async def engine_status():
        raw = await browser.evaluate(
            'chrome.runtime.sendMessage({type:"engineStatus"}).then(r=>JSON.stringify(r||null))', ps, await_promise=True)
        return json.loads(raw) if raw else None

    # ---- model initialization
    warm = json.loads(await browser.evaluate(
        'chrome.runtime.sendMessage({type:"warmUp"}).then(r=>JSON.stringify(r||null))', ps, await_promise=True))
    report["warmup_response"] = warm
    status = None
    for _ in range(60):
        status = await engine_status()
        if status and status.get("ready") is True:
            break
        await asyncio.sleep(0.5)
    report["engine_status_initial"] = status
    runtime = (status or {}).get("runtime") or {}
    init = runtime.get("initialization") or {}
    report["samples"]["modelInitialization"] = {"ms": init.get("ms"), "outcome": init.get("outcome")}

    async def perf_metrics():
        metrics = (await browser.send("Performance.getMetrics", {}, ps)).get("metrics", [])
        wanted = {"JSHeapUsedSize", "JSHeapTotalSize", "TaskDuration", "Nodes", "Documents"}
        return {m["name"]: m["value"] for m in metrics if m["name"] in wanted}

    report["page_metrics_before_scan"] = await perf_metrics()

    # ---- image discovery-to-verdict on a local fixture page
    created = await browser.send("Target.createTarget", {"url": "about:blank"})
    itid = created["targetId"]
    isess = await browser.attach(itid)
    await browser.send("Page.enable", {}, isess)
    await browser.send("Page.navigate", {"url": f"http://127.0.0.1:{port}/images.html"}, isess)
    for _ in range(60):
        await asyncio.sleep(0.25)
        try:
            if await browser.evaluate("document.readyState === 'complete'", isess, await_promise=False):
                break
        except Exception:
            pass
    deadline = time.time() + 45
    workload = {}
    while time.time() < deadline:
        await asyncio.sleep(1.0)
        raw = await browser.evaluate('chrome.storage.local.get("pageWorkload").then(r=>JSON.stringify(r||{}))', ps, await_promise=True)
        workload = (json.loads(raw) or {}).get("pageWorkload") or {}
        imgs = workload.get("images") or {}
        if (imgs.get("resultLatencyCount") or 0) >= len(IMAGES):
            break
    imgs = workload.get("images") or {}
    report["image_workload"] = imgs
    report["samples"]["imageDiscoveryToVerdict"] = {
        "count": imgs.get("resultLatencyCount"),
        "medianMs": imgs.get("resultLatencyMedianMs"),
        "p95Ms": imgs.get("resultLatencyP95Ms"),
        "maxMs": round(imgs.get("resultLatencyMaxMs", 0), 1) if imgs.get("resultLatencyMaxMs") is not None else None,
        "completed": imgs.get("completed"),
        "failed": imgs.get("failed"),
        "retries": imgs.get("retries"),
        "busy": imgs.get("busy"),
    }
    await browser.send("Target.closeTarget", {"targetId": itid})

    # ---- video frame capture-to-verdict on the local video fixture page
    created = await browser.send("Target.createTarget", {"url": "about:blank"})
    vtid = created["targetId"]
    vsess = await browser.attach(vtid)
    await browser.send("Page.enable", {}, vsess)
    await browser.send("Page.navigate", {"url": f"http://127.0.0.1:{port}/video_test_page.html"}, vsess)
    for _ in range(60):
        await asyncio.sleep(0.25)
        try:
            if await browser.evaluate("document.readyState === 'complete'", vsess, await_promise=False):
                break
        except Exception:
            pass
    deadline = time.time() + 30
    vid_workload = {}
    while time.time() < deadline:
        await asyncio.sleep(1.5)
        raw = await browser.evaluate('chrome.storage.local.get("pageWorkload").then(r=>JSON.stringify(r||{}))', ps, await_promise=True)
        vid_workload = (json.loads(raw) or {}).get("pageWorkload") or {}
        vids = vid_workload.get("videos") or []
        if vids and (vids[0].get("frameLatencyCount") or 0) >= 5:
            break
    vids = vid_workload.get("videos") or []
    v0 = vids[0] if vids else {}
    report["video_workload"] = v0
    report["samples"]["videoCaptureToVerdict"] = {
        "count": v0.get("frameLatencyCount"),
        "medianMs": v0.get("frameLatencyMedianMs"),
        "p95Ms": v0.get("frameLatencyP95Ms"),
        "maxMs": round(v0.get("frameLatencyMaxMs", 0), 1) if v0.get("frameLatencyMaxMs") is not None else None,
        "framesSent": v0.get("framesSent"),
        "framesCompleted": v0.get("framesCompleted"),
        "failures": v0.get("failures"),
        "busy": v0.get("busy"),
    }
    await browser.send("Target.closeTarget", {"targetId": vtid})

    # ---- inference latency from the offscreen runtime samples
    status_end = await engine_status()
    report["engine_status_end"] = status_end
    runtime_end = (status_end or {}).get("runtime") or {}
    samples = runtime_end.get("latencySamplesMs") or []
    report["raw"]["inferenceLatencySamplesMs"] = samples
    report["samples"]["modelInference"] = summarize(samples)
    report["samples"]["modelInference"]["avgInferenceMs"] = runtime_end.get("avgInferenceMs")
    report["samples"]["modelInference"]["maxInferenceMs"] = runtime_end.get("maxInferenceMs")
    report["samples"]["modelInference"]["inferenceCompleted"] = runtime_end.get("inferenceCompleted")
    report["samples"]["modelInference"]["inferenceFailed"] = runtime_end.get("inferenceFailed")
    report["samples"]["modelInference"]["timeouts"] = runtime_end.get("timeouts")
    report["samples"]["modelInference"]["queueFailures"] = runtime_end.get("queueFailures")
    report["samples"]["modelInference"]["queueWaitAvgMs"] = runtime_end.get("queueWaitAvgMs")
    report["samples"]["modelInference"]["queueWaitMaxMs"] = runtime_end.get("queueWaitMaxMs")
    report["samples"]["modelInference"]["avgPreprocessingMs"] = runtime_end.get("avgPreprocessingMs")
    report["samples"]["modelInference"]["avgModelInferenceMs"] = runtime_end.get("avgModelInferenceMs")

    raw_activity = await browser.evaluate('chrome.storage.local.get("activity").then(r=>JSON.stringify(r||{}))', ps, await_promise=True)
    report["activity"] = (json.loads(raw_activity) or {}).get("activity") or {}
    report["page_metrics_after_scan"] = await perf_metrics()

    bs.stop(browser)
    server.shutdown()
    server.server_close()
    shutil.rmtree(root, ignore_errors=True)

    with open(args.out, "w", encoding="utf-8", newline="\n") as fh:
        json.dump(report, fh, indent=2)
        fh.write("\n")
    print(json.dumps({
        "browser": report["browser"], "version": report["browser_version"],
        "zip": report["zip_sha256"], "samples": report["samples"],
        "heapBefore": report["page_metrics_before_scan"], "heapAfter": report["page_metrics_after_scan"],
    }, indent=2))
    print("Report:", args.out)
    return 0


if __name__ == "__main__":
    sys.exit(asyncio.run(main()))
