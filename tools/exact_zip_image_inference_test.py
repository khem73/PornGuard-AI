#!/usr/bin/env python3
"""Real AI image inference test on the exact model-backed ZIP.

This is a technical execution test. It proves that the packaged NotSoSafety
model actually runs image inference in a clean browser profile, in both the
direct classifyData path and the content-script image path. It is NOT an AI
accuracy benchmark.

The test loads the extracted contents of the exact verified ZIP. It never
substitutes the repository extension folder. It creates three small synthetic
PNG fixtures with abstract coloured shapes and gradients, serves them on a
local loopback HTTP server only, and contacts no external site.

Run from the repository root:

    python tools/exact_zip_image_inference_test.py \
        --zip dist/pornguard-ai-0.14.2-model-backed.VERIFIED-5ccd83f6.zip \
        --browser chrome \
        --expected-zip-sha 5ccd83f637f28530ae410599248a32fb21a5e51f6fc41c17771658c9ea1fbea0 \
        --out evidence/sprint32_3/image_inference_chrome.json
"""

from __future__ import annotations

import argparse
import asyncio
import base64
import hashlib
import http.server
import io
import json
import os
import shutil
import subprocess
import sys
import tempfile
import threading
import time
import zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
BASE = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import browser_smoke as bs

EXPECTED_ZIP_SHA = "5ccd83f637f28530ae410599248a32fb21a5e51f6fc41c17771658c9ea1fbea0"
EXPECTED_MODEL_SHA = "286184983a33cbb99c53ca920f6a1d08d28bda6ede994fcd7ce5827993912675"
EXPECTED_MODEL_SIZE = 19870256
MODEL_PATH = "models/notsosafety-nano.onnx"
EXTENSION_NAME = "PornGuard AI - Content Blocker"
VALID_VERDICTS = ("safe", "explicit", "suggestive", "uncertain")

ACTIVITY_NUMERIC_KEYS = (
    "imagesScanned",
    "imagesFlagged",
    "videoFramesScanned",
    "videoFramesFlagged",
    "failedInference",
    "unavailableCaptures",
    "notScanned",
    "unavailableBuild",
    "queueFailures",
    "timeouts",
    "latencyCount",
    "latencyTotalMs",
    "latencyMaxMs",
    "latencyLastMs",
)

RUNTIME_COUNT_KEYS = (
    "inferenceCompleted",
    "inferenceFailed",
    "timeouts",
    "queueFailures",
    "queueWaitCount",
    "preprocessingCompleted",
    "modelInferenceCompleted",
    "rejectedLateResults",
    "stalledProviders",
    "providerRecreations",
)

RUNTIME_OPTIONAL_KEYS = (
    "avgInferenceMs",
    "maxInferenceMs",
    "avgPreprocessingMs",
    "avgModelInferenceMs",
    "queueWaitAvgMs",
    "queueWaitMaxMs",
)


def sha256_file(path: str) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


# ------------------------------------------------------------------ fixtures


def make_fixtures(dirpath: str) -> list[dict]:
    """Three harmless synthetic PNGs: gradients plus coloured geometry only."""
    from PIL import Image, ImageDraw

    os.makedirs(dirpath, exist_ok=True)
    specs = []

    # 1. Cool vertical gradient with a dark rectangle and a pale ellipse.
    w, h = 160, 120
    img = Image.new("RGB", (w, h), (20, 40, 90))
    draw = ImageDraw.Draw(img)
    for y in range(h):
        t = y / max(1, h - 1)
        colour = (int(25 + 55 * t), int(55 + 125 * t), int(135 + 85 * t))
        draw.line([(0, y), (w, y)], fill=colour)
    draw.rectangle([18, 18, 72, 94], fill=(24, 38, 76))
    draw.ellipse([88, 30, 142, 86], fill=(205, 225, 240))
    specs.append(("cool_gradient_shapes", w, h, img))

    # 2. Warm diagonal gradient with a dark triangle and a teal rectangle.
    w, h = 180, 140
    img = Image.new("RGB", (w, h), (190, 90, 40))
    draw = ImageDraw.Draw(img)
    for y in range(h):
        for x in range(0, w, 2):
            t = (x / max(1, w - 1) + y / max(1, h - 1)) / 2
            colour = (int(175 + 65 * t), int(70 + 115 * t), int(35 + 40 * t))
            draw.line([(x, y), (min(w, x + 2), y)], fill=colour)
    draw.polygon([(24, 116), (70, 26), (112, 116)], fill=(76, 42, 28))
    draw.rectangle([118, 42, 162, 108], fill=(35, 120, 118))
    specs.append(("warm_gradient_triangle", w, h, img))

    # 3. Green-to-purple gradient with a circle and a diagonal band.
    w, h = 140, 160
    img = Image.new("RGB", (w, h), (40, 110, 90))
    draw = ImageDraw.Draw(img)
    for y in range(h):
        t = y / max(1, h - 1)
        colour = (int(42 + 92 * t), int(125 - 55 * t), int(88 + 105 * t))
        draw.line([(0, y), (w, y)], fill=colour)
    draw.ellipse([22, 24, 86, 88], fill=(228, 190, 92))
    draw.polygon([(0, 132), (140, 96), (140, 126), (18, 160)], fill=(52, 46, 120))
    specs.append(("green_purple_band", w, h, img))

    fixtures = []
    for name, width, height, image in specs:
        filename = f"{name}.png"
        path = os.path.join(dirpath, filename)
        buffer = io.BytesIO()
        image.save(buffer, format="PNG", optimize=True)
        png = buffer.getvalue()
        with open(path, "wb") as fh:
            fh.write(png)
        fixtures.append(
            {
                "name": name,
                "filename": filename,
                "path": path,
                "width": width,
                "height": height,
                "bytes": len(png),
                "sha256": sha256_bytes(png),
                "data_url": "data:image/png;base64," + base64.b64encode(png).decode("ascii"),
            }
        )
    return fixtures


def build_page_html(fixtures: list[dict]) -> str:
    rows = []
    for fixture in fixtures:
        rows.append(
            '<figure><img src="/{fn}" width="{w}" height="{h}" alt="abstract colour shapes" '
            'loading="eager"><figcaption>{name} {w}x{h}</figcaption></figure>'.format(
                fn=fixture["filename"],
                w=fixture["width"],
                h=fixture["height"],
                name=fixture["name"],
            )
        )
    return (
        "<!doctype html><html><head><meta charset=\"utf-8\">"
        "<title>Local abstract colour fixtures</title>"
        "<style>body{margin:20px;font-family:sans-serif;background:#f4f4f4}"
        ".row{display:flex;gap:18px;align-items:flex-start}"
        "figure{margin:0}figcaption{font-size:12px;color:#333;margin-top:4px}"
        "img{display:block}</style></head><body>"
        "<h1>Local abstract colour fixtures</h1>"
        "<div class=\"row\">" + "".join(rows) + "</div></body></html>"
    )


def start_server(fixtures: list[dict], requests_log: list[dict]):
    page = build_page_html(fixtures).encode("utf-8")
    images = {"/" + f["filename"]: open(f["path"], "rb").read() for f in fixtures}

    class Handler(http.server.BaseHTTPRequestHandler):
        def log_message(self, *args):
            pass

        def do_GET(self):
            path = self.path.split("?")[0]
            requests_log.append({"path": path, "at": round(time.time(), 3)})
            if path in ("/", "/fixtures.html", "/page.html"):
                body, ctype = page, "text/html; charset=utf-8"
            elif path in images:
                body, ctype = images[path], "image/png"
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

    class Server(http.server.ThreadingHTTPServer):
        daemon_threads = True
        allow_reuse_address = True

    httpd = Server(("127.0.0.1", 0), Handler)
    thread = threading.Thread(target=httpd.serve_forever, daemon=True)
    thread.start()
    return httpd, httpd.server_address[1]


# ------------------------------------------------------------- message helpers


async def send_msg(browser, session, msg: dict, timeout_ms: int = 60000) -> dict:
    raw = (
        "(async () => { const r = await Promise.race(["
        f"chrome.runtime.sendMessage({json.dumps(msg)}).catch(e => ({{error: String(e)}})), "
        f"new Promise(res => setTimeout(() => res({{error: 'eval-timeout'}}), {timeout_ms}))]); "
        "return JSON.stringify(r === undefined ? {error: 'no-response'} : r); })()"
    )
    out = await browser.evaluate(raw, session, await_promise=True, timeout=timeout_ms / 1000 + 10)
    if isinstance(out, str):
        try:
            return json.loads(out)
        except Exception:
            return {"error": "bad-json", "raw": out[:200]}
    if isinstance(out, dict):
        return out
    return {"error": "bad-type", "raw": str(out)[:200]}


async def read_storage_value(browser, session, key: str):
    raw = await browser.evaluate(
        f"chrome.storage.local.get({json.dumps(key)}).then(r => JSON.stringify(r[{json.dumps(key)}] === undefined ? null : r[{json.dumps(key)}]))",
        session,
        await_promise=True,
        timeout=15.0,
    )
    if isinstance(raw, str):
        try:
            return json.loads(raw)
        except Exception:
            return None
    return raw


def activity_counters(activity) -> dict:
    activity = activity if isinstance(activity, dict) else {}
    out = {key: int(activity.get(key, 0) or 0) for key in ACTIVITY_NUMERIC_KEYS}
    out["failureCodes"] = dict(activity.get("failureCodes") or {})
    return out


def delta_activity(before: dict, after: dict) -> dict:
    before = before if isinstance(before, dict) else {}
    after = after if isinstance(after, dict) else {}
    out = {}
    for key in ACTIVITY_NUMERIC_KEYS:
        out[key] = int(after.get(key, 0) or 0) - int(before.get(key, 0) or 0)
    codes = {}
    for code, value in (after.get("failureCodes") or {}).items():
        diff = int(value or 0) - int((before.get("failureCodes") or {}).get(code, 0) or 0)
        if diff:
            codes[code] = diff
    out["failureCodes"] = codes
    count = out.get("latencyCount", 0)
    out["avgLatencyMsDelta"] = (
        round(out.get("latencyTotalMs", 0) / count, 2) if count > 0 else None
    )
    return out


def runtime_counters(status) -> dict:
    status = status if isinstance(status, dict) else {}
    runtime = status.get("runtime") if isinstance(status.get("runtime"), dict) else {}
    out = {}
    for key in RUNTIME_COUNT_KEYS:
        out[key] = runtime.get(key)
    for key in RUNTIME_OPTIONAL_KEYS:
        out[key] = runtime.get(key)
    out["latencySamplesCount"] = len(runtime.get("latencySamplesMs") or [])
    out["executionProvider"] = runtime.get("executionProvider", status.get("executionProvider"))
    out["configuredExecutionProvider"] = runtime.get("configuredExecutionProvider")
    out["confirmedExecutionProvider"] = runtime.get("confirmedExecutionProvider")
    out["initialization"] = runtime.get("initialization")
    out["exposedKeys"] = sorted(runtime.keys())
    return out


def delta_runtime(before: dict, after: dict) -> dict:
    before = before if isinstance(before, dict) else {}
    after = after if isinstance(after, dict) else {}
    out = {}
    for key in RUNTIME_COUNT_KEYS:
        if key in after or key in before:
            out[key] = int(after.get(key, 0) or 0) - int(before.get(key, 0) or 0)
    out["latencySamplesCount"] = int(after.get("latencySamplesCount", 0) or 0) - int(
        before.get("latencySamplesCount", 0) or 0
    )
    if "avgInferenceMs" in after or "avgInferenceMs" in before:
        out["avgInferenceMsAfter"] = after.get("avgInferenceMs")
        out["maxInferenceMsAfter"] = after.get("maxInferenceMs")
    if "avgModelInferenceMs" in after or "avgModelInferenceMs" in before:
        out["avgModelInferenceMsAfter"] = after.get("avgModelInferenceMs")
    if "avgPreprocessingMs" in after or "avgPreprocessingMs" in before:
        out["avgPreprocessingMsAfter"] = after.get("avgPreprocessingMs")
    return out


async def snapshot(browser, session) -> dict:
    status = await send_msg(browser, session, {"type": "engineStatus"}, timeout_ms=30000)
    activity_raw = await read_storage_value(browser, session, "activity")
    return {
        "engine_status": status,
        "runtime_counters": runtime_counters(status),
        "activity_raw": activity_raw if isinstance(activity_raw, dict) else {},
        "activity": activity_counters(activity_raw),
    }


PAGE_SNAPSHOT_JS = """(() => {
  const imgs = Array.from(document.images).map((img) => ({
    srcAttribute: img.getAttribute("src") || "",
    currentSrc: img.currentSrc || img.src || "",
    complete: img.complete,
    naturalWidth: img.naturalWidth,
    naturalHeight: img.naturalHeight,
    displayWidth: Math.round(img.getBoundingClientRect().width),
    displayHeight: Math.round(img.getBoundingClientRect().height),
    guardian: img.getAttribute("data-guardian"),
    guardianRevealed: img.getAttribute("data-guardian-revealed") || img.dataset.guardianRevealed || null,
    className: img.className,
  }));
  const chip = document.getElementById("guardian-chip");
  const marked = Array.from(document.querySelectorAll("[data-guardian]")).map((el) => ({
    tag: el.tagName,
    guardian: el.getAttribute("data-guardian"),
    className: el.className,
  }));
  return {
    url: location.href,
    title: document.title,
    visibility: document.visibilityState,
    readyState: document.readyState,
    images: imgs,
    markedElements: marked,
    chipText: chip ? chip.textContent : null,
    chipVisible: chip ? chip.classList.contains("guardian-chip-visible") : false,
  };
})()"""


async def page_snapshot(browser, page_session) -> dict:
    try:
        value = await browser.evaluate(PAGE_SNAPSHOT_JS, page_session, await_promise=False, timeout=10.0)
        return value if isinstance(value, dict) else {"error": "bad-page-snapshot"}
    except Exception as exc:  # noqa: BLE001
        return {"error": f"{type(exc).__name__}: {exc}"[:240]}


async def run_test(args) -> int:
    started_epoch = time.time()
    started_at = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(started_epoch))
    report = {
        "test": "exact_zip_image_inference_test",
        "purpose": "Technical execution test of packaged image inference. Not an accuracy benchmark.",
        "started_at": started_at,
        "browser": args.browser,
        "browser_version": "",
        "zip": {
            "path": args.zip,
            "expected_sha256": args.expected_zip_sha,
            "expected_model_sha256": EXPECTED_MODEL_SHA,
            "expected_model_size": EXPECTED_MODEL_SIZE,
        },
        "stages": [],
        "errors": [],
        "alerts": [],
        "checks": [],
    }

    def stage(name: str, detail: str = "") -> None:
        entry = {"stage": name, "at": round(time.time(), 3)}
        if detail:
            entry["detail"] = detail
        report["stages"].append(entry)
        print(f"[stage] {name}{(' ... ' + detail) if detail else ''}", flush=True)

    tmp = tempfile.mkdtemp(prefix="pginfer-")
    httpd = None
    browser = None
    requests_log: list[dict] = []
    log_out_path = os.path.splitext(os.path.abspath(args.out))[0] + "_browser.log"
    try:
        # ------------------------------------------------------- package check
        stage("package verification")
        zip_path = os.path.abspath(args.zip)
        if not os.path.isfile(zip_path):
            raise RuntimeError(f"ZIP not found: {zip_path}")
        zip_sha = sha256_file(zip_path)
        zip_size = os.path.getsize(zip_path)
        with zipfile.ZipFile(zip_path) as zf:
            zip_names = [n for n in zf.namelist() if not n.endswith("/")]
        report["zip"].update(
            {
                "sha256": zip_sha,
                "size_bytes": zip_size,
                "file_count": len(zip_names),
                "sha_matches_expected": zip_sha == args.expected_zip_sha,
            }
        )
        print(f"zip sha256: {zip_sha}  size: {zip_size}  files: {len(zip_names)}", flush=True)
        if zip_sha != args.expected_zip_sha:
            raise RuntimeError(f"ZIP SHA-256 mismatch: {zip_sha} != {args.expected_zip_sha}")

        ext_dir = os.path.join(tmp, "extension")
        with zipfile.ZipFile(zip_path) as zf:
            zf.extractall(ext_dir)
        model_path = os.path.join(ext_dir, MODEL_PATH.replace("/", os.sep))
        if not os.path.isfile(model_path):
            raise RuntimeError(f"model missing from extracted ZIP: {MODEL_PATH}")
        model_sha = sha256_file(model_path)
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
        print(f"model sha256: {model_sha}  size: {model_size}  match: {model_matches}", flush=True)
        if not model_matches:
            raise RuntimeError(
                f"model identity mismatch: sha={model_sha} size={model_size}"
            )
        report["extension_source"] = "extracted exact verified ZIP (not the repository extension folder)"

        # ------------------------------------------------------------ fixtures
        stage("synthetic fixture generation")
        fixtures = make_fixtures(os.path.join(tmp, "fixtures"))
        for fixture in fixtures:
            fixture.pop("data_url", None)
        # Build the data URL for the direct request from the saved fixture file.
        with open(fixtures[0]["path"], "rb") as fh:
            first_png = fh.read()
        first_data_url = "data:image/png;base64," + base64.b64encode(first_png).decode("ascii")
        report["fixtures"] = [
            {
                "name": f["name"],
                "filename": f["filename"],
                "width": f["width"],
                "height": f["height"],
                "bytes": f["bytes"],
                "sha256": f["sha256"],
            }
            for f in fixtures
        ]
        print(
            "fixtures: "
            + ", ".join(f"{f['filename']} {f['width']}x{f['height']} {f['sha256'][:12]}" for f in fixtures),
            flush=True,
        )

        httpd, port = start_server(fixtures, requests_log)
        base_url = f"http://127.0.0.1:{port}"
        page_url = f"{base_url}/fixtures.html"
        report["local_server"] = {"base_url": base_url, "page_url": page_url, "loopback_only": True}

        # ------------------------------------------------------------- browser
        stage("browser launch and extension load")
        os.makedirs(os.path.join(tmp, "profile"), exist_ok=True)
        bs.set_browser(args.browser)
        exe = bs.browser_path(args.browser)
        version = subprocess.run([exe, "--version"], capture_output=True, text=True, check=False)
        report["browser_version"] = (version.stdout or version.stderr or "").strip()
        print(f"browser: {report['browser_version']}", flush=True)
        browser = bs.new_browser(tmp, ext_dir, True, True)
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
        print(f"extension id: {ext_id}  version: {manifest_info.get('version')}", flush=True)

        # Grant privacy consent through the real onboarding UI (checkbox + button).
        stage("privacy consent grant via onboarding UI")
        onb_created = await browser.send("Target.createTarget", {"url": f"chrome-extension://{ext_id}/onboarding.html"}, timeout=20.0)
        onb_target = onb_created.get("targetId")
        onb_session = await browser.attach(onb_target, timeout=15.0)
        await browser.send("Page.enable", {}, onb_session, timeout=10.0)
        for _ in range(50):
            await asyncio.sleep(0.2)
            try:
                ready = await browser.evaluate("document.readyState === 'complete' && !!document.getElementById('privacyReadCheck')", onb_session, await_promise=False, timeout=5.0)
                if ready:
                    break
            except Exception:
                pass
        await browser.evaluate("const c=document.getElementById('privacyReadCheck'); if(c){c.checked=true;c.dispatchEvent(new Event('change',{bubbles:true}));}", onb_session, await_promise=False, timeout=10.0)
        await asyncio.sleep(0.3)
        await browser.evaluate("const b=document.getElementById('enableProtectionBtn'); if(b) b.click();", onb_session, await_promise=False, timeout=10.0)
        await asyncio.sleep(2.0)
        try:
            await browser.send("Target.closeTarget", {"targetId": onb_target}, timeout=10.0)
        except Exception:
            pass
        report["consent_granted_via_ui"] = True

        # ------------------------------------------------- warmup and readiness
        stage("warmUp and engine readiness")
        warmup_started = time.time()
        warmup_response = await send_msg(browser, session, {"type": "warmUp"}, timeout_ms=60000)
        report["warmup"] = {
            "response": warmup_response,
            "elapsed_ms": round((time.time() - warmup_started) * 1000),
        }
        ready_poll = {"attempts": 0, "ready": False, "elapsed_ms": 0, "last_status": None}
        poll_started = time.time()
        deadline = time.time() + 60.0
        while time.time() < deadline:
            ready_poll["attempts"] += 1
            status = await send_msg(browser, session, {"type": "engineStatus"}, timeout_ms=30000)
            ready_poll["last_status"] = status
            if status.get("ready") is True:
                ready_poll["ready"] = True
                break
            await asyncio.sleep(0.5)
        ready_poll["elapsed_ms"] = round((time.time() - poll_started) * 1000)
        report["ready_poll"] = ready_poll
        print(
            f"engine ready: {ready_poll['ready']} attempts={ready_poll['attempts']} elapsed={ready_poll['elapsed_ms']}ms",
            flush=True,
        )
        if not ready_poll["ready"]:
            raise RuntimeError("engine did not become ready within 60 s")

        before_test = await snapshot(browser, session)
        report["before_test"] = before_test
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

        # -------------------------------------------- direct classifyData path
        stage("direct classifyData request")
        direct_fixture = fixtures[0]
        pre_direct = await snapshot(browser, session)
        direct_transport_error = None
        direct_response = None
        started = time.perf_counter()
        try:
            direct_response = await send_msg(
                browser,
                session,
                {
                    "type": "classifyData",
                    "dataUrl": first_data_url,
                    "mediaKind": "image",
                },
                timeout_ms=90000,
            )
        except Exception as exc:  # noqa: BLE001
            direct_transport_error = f"{type(exc).__name__}: {exc}"[:300]
        direct_elapsed_ms = round((time.perf_counter() - started) * 1000)
        await asyncio.sleep(0.6)
        post_direct = await snapshot(browser, session)
        direct_verdict = (
            direct_response.get("verdict") if isinstance(direct_response, dict) else None
        )
        direct_error = (
            direct_response.get("error") if isinstance(direct_response, dict) else "no-response"
        )
        if direct_transport_error:
            direct_error = direct_transport_error
        report["direct_classification"] = {
            "fixture": direct_fixture["name"],
            "fixture_sha256": direct_fixture["sha256"],
            "message_type": "classifyData",
            "media_kind": "image",
            "data_url_length": len(first_data_url),
            "elapsed_ms": direct_elapsed_ms,
            "transport_error": direct_transport_error,
            "response": direct_response,
            "verdict": direct_verdict,
            "error": direct_error,
            "engine_status_before": pre_direct["engine_status"],
            "runtime_counters_before": pre_direct["runtime_counters"],
            "engine_status_after": post_direct["engine_status"],
            "runtime_counters_after": post_direct["runtime_counters"],
            "runtime_counter_delta": delta_runtime(
                pre_direct["runtime_counters"], post_direct["runtime_counters"]
            ),
            "activity_before": pre_direct["activity"],
            "activity_after": post_direct["activity"],
            "activity_delta": delta_activity(pre_direct["activity"], post_direct["activity"]),
        }
        print(
            f"direct classifyData -> verdict={direct_verdict!r} error={direct_error!r} elapsed={direct_elapsed_ms}ms",
            flush=True,
        )

        # ------------------------------------------ content-script image path
        stage("content-script image page")
        content_baseline = post_direct
        stats_before = await read_storage_value(browser, session, "stats")
        workload_before = await read_storage_value(browser, session, "pageWorkload")
        created = await browser.send("Target.createTarget", {"url": page_url}, timeout=20.0)
        page_target = created.get("targetId")
        if not page_target:
            raise RuntimeError("could not open local fixtures page")
        page_session = await browser.attach(page_target, timeout=15.0)
        await browser.send("Target.activateTarget", {"targetId": page_target}, timeout=10.0)
        await browser.send("Page.enable", {}, page_session, timeout=10.0)

        page_ready = False
        page_ready_attempts = 0
        for _ in range(80):
            page_ready_attempts += 1
            await asyncio.sleep(0.25)
            try:
                ready = await browser.evaluate(
                    "document.readyState === 'complete' && Array.from(document.images).length > 0 && Array.from(document.images).every(i => i.complete && i.naturalWidth > 0)",
                    page_session,
                    await_promise=False,
                    timeout=5.0,
                )
                if ready:
                    page_ready = True
                    break
            except Exception:
                pass
        print(
            f"page ready: {page_ready} attempts={page_ready_attempts}",
            flush=True,
        )

        content_poll = {
            "attempts": 0,
            "elapsed_ms": 0,
            "target_scanned_delta": len(fixtures),
            "samples": [],
        }
        content_started = time.time()
        baseline_scanned = content_baseline["activity"].get("imagesScanned", 0)
        deadline = time.time() + 60.0
        final_page_url = ""
        while time.time() < deadline:
            content_poll["attempts"] += 1
            await asyncio.sleep(0.5)
            try:
                act_now = activity_counters(await read_storage_value(browser, session, "activity"))
            except Exception:
                act_now = {}
            scanned_delta = int(act_now.get("imagesScanned", 0) or 0) - baseline_scanned
            try:
                current_url = await browser.evaluate(
                    "location.href", page_session, await_promise=False, timeout=5.0
                )
            except Exception:
                current_url = ""
            final_page_url = current_url or final_page_url
            content_poll["samples"].append(
                {
                    "t_ms": round((time.time() - content_started) * 1000),
                    "imagesScannedDelta": scanned_delta,
                    "failedInference": int(act_now.get("failedInference", 0) or 0)
                    - int(content_baseline["activity"].get("failedInference", 0) or 0),
                    "pageUrl": current_url,
                }
            )
            if scanned_delta >= len(fixtures):
                break
            if "blocked.html" in current_url and scanned_delta >= 1:
                # Site exit navigated away. Give the last counter write a moment.
                await asyncio.sleep(1.0)
                break
        content_poll["elapsed_ms"] = round((time.time() - content_started) * 1000)
        report["content_script_poll"] = content_poll
        await asyncio.sleep(0.9)  # let pageWorkload debounce write finish

        content_dom = await page_snapshot(browser, page_session)
        stats_after = await read_storage_value(browser, session, "stats")
        workload_after = await read_storage_value(browser, session, "pageWorkload")
        after_content = await snapshot(browser, session)

        # Copy request log safely.
        server_requests = list(requests_log)
        request_counts = {}
        for item in server_requests:
            request_counts[item["path"]] = request_counts.get(item["path"], 0) + 1
        report["local_server"]["requests"] = server_requests
        report["local_server"]["request_counts"] = request_counts

        content_activity_delta = delta_activity(
            content_baseline["activity"], after_content["activity"]
        )
        total_activity_delta = delta_activity(
            before_test["activity"], after_content["activity"]
        )
        total_runtime_delta = delta_runtime(
            before_test["runtime_counters"], after_content["runtime_counters"]
        )
        stats_before = stats_before if isinstance(stats_before, dict) else {}
        stats_after = stats_after if isinstance(stats_after, dict) else {}
        stats_delta = {
            "scanned": int(stats_after.get("scanned", 0) or 0)
            - int(stats_before.get("scanned", 0) or 0),
            "blocked": int(stats_after.get("blocked", 0) or 0)
            - int(stats_before.get("blocked", 0) or 0),
        }
        report["content_script"] = {
            "page_url": page_url,
            "target_id": page_target,
            "page_ready": page_ready,
            "page_ready_attempts": page_ready_attempts,
            "final_url": content_dom.get("url") or final_page_url,
            "page_redirected": "blocked.html" in str(content_dom.get("url") or final_page_url or ""),
            "dom": content_dom,
            "stats_before": stats_before,
            "stats_after": stats_after,
            "stats_delta": stats_delta,
            "page_workload_before": workload_before,
            "page_workload_after": workload_after,
            "engine_status_after": after_content["engine_status"],
            "runtime_counters_after": after_content["runtime_counters"],
            "activity_before": content_baseline["activity"],
            "activity_after": after_content["activity"],
            "activity_delta": content_activity_delta,
        }

        report["final"] = {
            "engine_status": after_content["engine_status"],
            "runtime_counters": after_content["runtime_counters"],
            "activity": after_content["activity"],
        }
        report["totals"] = {
            "runtime_counter_delta_before_test_to_final": total_runtime_delta,
            "activity_delta_before_test_to_final": total_activity_delta,
            "activity_delta_content_path_only": content_activity_delta,
            "engine_runtime_counter_delta_before_test_to_final": total_runtime_delta,
            "direct_engine_runtime_counter_delta": delta_runtime(
                pre_direct["runtime_counters"], post_direct["runtime_counters"]
            ),
        }

        # -------------------------------------------------- verdicts and alerts
        dom_images = content_dom.get("images") if isinstance(content_dom.get("images"), list) else []
        by_filename = {}
        for item in dom_images:
            if not isinstance(item, dict):
                continue
            for key in ("srcAttribute", "currentSrc"):
                value = str(item.get(key) or "")
                for fixture in fixtures:
                    if fixture["filename"] in value:
                        by_filename[fixture["filename"]] = item
        content_verdicts = {}
        content_processed = int(content_activity_delta.get("imagesScanned", 0) or 0)
        content_failures = int(content_activity_delta.get("failedInference", 0) or 0)
        for fixture in fixtures:
            dom_item = by_filename.get(fixture["filename"])
            if dom_item and dom_item.get("guardian"):
                verdict = dom_item.get("guardian")
                basis = "DOM data-guardian attribute"
            elif (
                dom_item is not None
                and content_processed >= len(fixtures)
                and content_failures == 0
                and not report["content_script"]["page_redirected"]
            ):
                verdict = "safe"
                basis = "unmarked after processed; the safe path adds no data-guardian attribute"
            else:
                verdict = "not-observed"
                basis = "no matching marked DOM element or incomplete content processing"
            content_verdicts[fixture["name"]] = {
                "verdict": verdict,
                "basis": basis,
                "dom": dom_item,
                "server_request_count": request_counts.get("/" + fixture["filename"], 0),
            }
        report["verdicts"] = {
            "direct": {
                direct_fixture["name"]: {
                    "verdict": direct_verdict,
                    "error": direct_error,
                    "response_verdict": direct_verdict,
                }
            },
            "content_script": content_verdicts,
            "note": "Verdicts are the model's actual outputs for harmless synthetic geometric fixtures. They are recorded as-is, not forced.",
        }

        if direct_verdict in ("explicit", "suggestive", "uncertain"):
            report["alerts"].append(
                {
                    "type": "synthetic-fixture-non-safe-verdict",
                    "path": "direct classifyData",
                    "fixture": direct_fixture["name"],
                    "verdict": direct_verdict,
                    "note": "Harmless geometric fixture received a non-safe verdict. Recorded for review. Thresholds were not changed.",
                }
            )
        for name, item in content_verdicts.items():
            if item["verdict"] in ("explicit", "suggestive", "uncertain"):
                report["alerts"].append(
                    {
                        "type": "synthetic-fixture-non-safe-verdict",
                        "path": "content-script image scan",
                        "fixture": name,
                        "verdict": item["verdict"],
                        "note": "Harmless geometric fixture received a non-safe verdict. Recorded for review. Thresholds were not changed.",
                    }
                )
        if report["content_script"]["page_redirected"]:
            report["alerts"].append(
                {
                    "type": "page-redirected-by-site-exit",
                    "final_url": report["content_script"]["final_url"],
                    "note": "An AI-positive result redirected the local fixture page. Recorded for review.",
                }
            )
        if int(total_activity_delta.get("queueFailures", 0) or 0) > 0:
            report["alerts"].append(
                {
                    "type": "queue-failures-observed",
                    "queueFailuresDelta": total_activity_delta.get("queueFailures"),
                }
            )

        # ------------------------------------------------------------- checks
        direct_runtime_delta = report["direct_classification"]["runtime_counter_delta"]
        runtime_exposed = "modelInferenceCompleted" in (
            report["before_test"]["runtime_counters"].get("exposedKeys") or []
        )
        direct_structured_ok = (
            direct_transport_error is None
            and isinstance(direct_response, dict)
            and not direct_response.get("error")
            and direct_response.get("verdict") in VALID_VERDICTS
            and direct_response.get("error") != "eval-timeout"
        )
        init_outcome = (init_info or {}).get("outcome")
        model_initialized = bool(
            ready_poll["ready"]
            and init_outcome == "success"
            and before_test["engine_status"].get("ready") is True
        )
        content_path_ok = (
            content_processed >= len(fixtures)
            and stats_delta.get("scanned", 0) >= len(fixtures)
        )
        no_failures = (
            int(total_runtime_delta.get("inferenceFailed", 0) or 0) == 0
            and int(total_runtime_delta.get("timeouts", 0) or 0) == 0
            and int(total_activity_delta.get("failedInference", 0) or 0) == 0
            and int(total_activity_delta.get("timeouts", 0) or 0) == 0
            and not direct_response.get("error")
            if isinstance(direct_response, dict)
            else False
        )
        checks = [
            (
                "exact ZIP SHA-256 matches expected",
                report["zip"].get("sha_matches_expected") is True,
                report["zip"].get("sha256"),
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
                "direct classifyData returned structured verdict without transport error or timeout",
                direct_structured_ok,
                f"verdict={direct_verdict!r} error={direct_error!r}",
            ),
            (
                "direct request inferenceCompleted increased by at least 1",
                int(direct_runtime_delta.get("inferenceCompleted", 0) or 0) >= 1,
                direct_runtime_delta.get("inferenceCompleted"),
            ),
            (
                "modelInferenceCompleted exposed and increased by at least 1 for direct request",
                runtime_exposed
                and int(direct_runtime_delta.get("modelInferenceCompleted", 0) or 0) >= 1,
                f"exposed={runtime_exposed} delta={direct_runtime_delta.get('modelInferenceCompleted')}",
            ),
            (
                "content-script image path processed all local fixtures and recorded image activity",
                content_path_ok,
                f"activity_imagesScanned_delta={content_processed} stats_scanned_delta={stats_delta.get('scanned')}",
            ),
            (
                "no inference failures or timeouts",
                bool(no_failures),
                f"runtime_inferenceFailed={total_runtime_delta.get('inferenceFailed')} runtime_timeouts={total_runtime_delta.get('timeouts')} activity_failedInference={total_activity_delta.get('failedInference')} activity_timeouts={total_activity_delta.get('timeouts')}",
            ),
        ]
        report["checks"] = [
            {"name": name, "ok": bool(ok), "detail": detail} for name, ok, detail in checks
        ]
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
        if httpd is not None:
            try:
                httpd.shutdown()
                httpd.server_close()
            except Exception:
                pass
        report["ended_at"] = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
        report["elapsed_s"] = round(time.time() - started_epoch, 2)
        os.makedirs(os.path.dirname(os.path.abspath(args.out)), exist_ok=True)
        with open(args.out, "w", encoding="utf-8", newline="\n") as fh:
            json.dump(report, fh, indent=2)
            fh.write("\n")
        if args.keep_temp:
            print(f"temp kept: {tmp}", flush=True)
        else:
            shutil.rmtree(tmp, ignore_errors=True)
        print(f"Report: {args.out}", flush=True)

    return 0 if report.get("summary", {}).get("all_pass") else 1


def main() -> int:
    ap = argparse.ArgumentParser(description="Real image inference test on the exact model-backed ZIP")
    ap.add_argument(
        "--zip",
        default=os.path.join(BASE, "dist", "pornguard-ai-0.14.2-model-backed.VERIFIED-5ccd83f6.zip"),
    )
    ap.add_argument("--browser", default="edge", choices=["edge", "chrome"])
    ap.add_argument("--expected-zip-sha", default=EXPECTED_ZIP_SHA)
    ap.add_argument("--out", default=os.path.join(HERE, "image_inference_report.json"))
    ap.add_argument("--keep-temp", action="store_true")
    args = ap.parse_args()
    return asyncio.run(run_test(args))


if __name__ == "__main__":
    sys.exit(main())
