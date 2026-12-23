#!/usr/bin/env python3
"""Corrected exact-package inference failure probe for PornGuard AI.

Dedicated harness. It verifies the exact ZIP, extracted model and extension
manifest identity BEFORE launching a browser, then loads the unmodified
extracted ZIP in a clean temporary profile and sends public extension
messages (classify / classifyData) only.

It runs one valid harmless synthetic PNG baseline, then the required failure
cases (decode, fetch, empty, too-large, invalid-request at the message
boundary, and 24 concurrent requests against the bounded queue).

Not forceable against the unmodified package without a runtime test hook:
model initialization failure, engine shutdown during a request, and a genuine
10-second inference timeout. These are NOT faked here.

Run:
    python tools/exact_zip_failure_probe.py --browser chrome \
        --zip dist/pornguard-ai-0.14.2-model-backed.VERIFIED-5ccd83f6.zip \
        --out evidence/sprint32_3/failure_probe_chrome.json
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
import socket
import struct
import subprocess
import sys
import tempfile
import threading
import time
import zipfile
import zlib

HERE = os.path.dirname(os.path.abspath(__file__))
BASE = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import browser_smoke as bs

EXPECTED_ZIP_SHA = "5ccd83f637f28530ae410599248a32fb21a5e51f6fc41c17771658c9ea1fbea0"
EXPECTED_ZIP_SIZE = 27432154
EXPECTED_ZIP_FILES = 89
EXPECTED_MODEL_SHA = "286184983a33cbb99c53ca920f6a1d08d28bda6ede994fcd7ce5827993912675"
EXPECTED_MODEL_SIZE = 19870256
MODEL_PATH = "models/notsosafety-nano.onnx"
EXTENSION_NAME = "PornGuard AI - Content Blocker"
EXPECTED_EXTENSION_VERSION = "0.14.2"
EXPECTED_MANIFEST_VERSION = 3

VALID_STRUCTURED_VERDICTS = ("safe", "explicit", "suggestive", "uncertain")
VALID_ACTIVITY_VERDICTS = ("safe", "explicit", "suggestive")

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


def make_synthetic_png(width: int = 160, height: int = 120) -> bytes:
    """Harmless gradient plus coloured geometry only. No people, no text."""
    try:
        from PIL import Image, ImageDraw

        img = Image.new("RGB", (width, height), (20, 40, 90))
        draw = ImageDraw.Draw(img)
        for y in range(height):
            t = y / max(1, height - 1)
            colour = (int(25 + 55 * t), int(55 + 125 * t), int(135 + 85 * t))
            draw.line([(0, y), (width, y)], fill=colour)
        draw.rectangle([18, 18, 72, 94], fill=(24, 38, 76))
        draw.ellipse([88, 30, 142, 86], fill=(205, 225, 240))
        buffer = io.BytesIO()
        img.save(buffer, format="PNG", optimize=True)
        return buffer.getvalue()
    except Exception:
        # Pure-Python fallback: solid grey PNG, still harmless and synthetic.
        raw = b"".join(b"\x00" + bytes((120, 120, 120)) * width for _ in range(height))

        def chunk(tag: bytes, data: bytes) -> bytes:
            return struct.pack(">I", len(data)) + tag + data + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)

        return (
            b"\x89PNG\r\n\x1a\n"
            + chunk(b"IHDR", struct.pack(">IIBBBBB", width, height, 8, 2, 0, 0, 0))
            + chunk(b"IDAT", zlib.compress(raw))
            + chunk(b"IEND", b"")
        )


PNG_BYTES = make_synthetic_png()
LARGE_BODY = b"\x89PNG\r\n\x1a\n" + b"\x00" * (13 * 1024 * 1024)


def start_server(requests_log: list[dict]):
    class Handler(http.server.BaseHTTPRequestHandler):
        def log_message(self, *args):
            pass

        def do_GET(self):
            path = self.path.split("?")[0]
            if path == "/valid.png":
                status, ctype, body = 200, "image/png", PNG_BYTES
            elif path == "/junk.png":
                status, ctype, body = 200, "image/png", b"\x89PNG\r\n\x1a\n\x00\x00garbage"
            elif path == "/text.png":
                status, ctype, body = 200, "image/png", b"this is not an image at all"
            elif path == "/404.png":
                status, ctype, body = 404, "text/plain", b""
            elif path == "/500.png":
                status, ctype, body = 500, "text/plain", b""
            elif path == "/empty.png":
                status, ctype, body = 200, "image/png", b""
            elif path == "/large.bin":
                status, ctype, body = 200, "image/png", LARGE_BODY
            else:
                status, ctype, body = 404, "text/plain", b""
            requests_log.append({"path": path, "status": status, "bytes": len(body)})
            try:
                self.send_response(status)
                self.send_header("Content-Type", ctype)
                self.send_header("Content-Length", str(len(body)))
                self.send_header("Cache-Control", "no-store")
                self.end_headers()
                if body:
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
    out = await browser.evaluate(raw, session, await_promise=True, timeout=timeout_ms / 1000 + 15)
    if isinstance(out, str):
        try:
            return json.loads(out)
        except Exception:
            return {"error": "bad-json", "raw": out[:200]}
    if isinstance(out, dict):
        return out
    return {"error": "bad-type", "raw": str(out)[:200]}


async def send_oversized_data_url(browser, session, size: int = 20 * 1024 * 1024 + 64, timeout_ms: int = 60000) -> dict:
    raw = (
        "(async () => { const msg = { type: 'classifyData', mediaKind: 'image', "
        f"dataUrl: 'data:image/png;base64,' + 'A'.repeat({size}) }}; "
        "const r = await Promise.race(["
        "chrome.runtime.sendMessage(msg).catch(e => ({error: String(e)})), "
        f"new Promise(res => setTimeout(() => res({{error: 'eval-timeout'}}), {timeout_ms}))]); "
        "return JSON.stringify(r === undefined ? {error: 'no-response'} : r); })()"
    )
    out = await browser.evaluate(raw, session, await_promise=True, timeout=timeout_ms / 1000 + 20)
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
    out["avgLatencyMsDelta"] = round(out.get("latencyTotalMs", 0) / count, 2) if count > 0 else None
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


def describe_request(msg: dict) -> dict:
    out = {}
    if isinstance(msg, dict):
        for key in ("type", "mediaKind"):
            if key in msg:
                out[key] = msg[key]
        if "url" in msg:
            out["url"] = msg["url"]
        if "dataUrl" in msg:
            data_url = msg["dataUrl"]
            out["dataUrl_length"] = len(data_url)
            out["dataUrl_prefix"] = data_url[:40] + ("..." if len(data_url) > 40 else "")
    else:
        out["raw"] = str(msg)[:200]
    return out


def slim_response(resp) -> dict:
    if not isinstance(resp, dict):
        return {"raw": str(resp)[:200]}
    out = {}
    for key, value in resp.items():
        if key in ("evidence", "labels", "orchestration"):
            out[key + "_present"] = True
        elif isinstance(value, (str, int, float, bool)) or value is None:
            out[key] = value
        elif key in ("timing", "timings"):
            out[key] = value
        else:
            out[key] = f"<{type(value).__name__}>"
    return out


def preflight(zip_path: str, expected_zip_sha: str, report: dict, tmp: str) -> None:
    if not os.path.isfile(zip_path):
        raise RuntimeError(f"ZIP not found: {zip_path}")
    zip_sha = sha256_file(zip_path)
    zip_size = os.path.getsize(zip_path)
    with zipfile.ZipFile(zip_path) as zf:
        names = [n for n in zf.namelist() if not n.endswith("/")]
    zip_ok = zip_sha == expected_zip_sha and zip_size == EXPECTED_ZIP_SIZE and len(names) == EXPECTED_ZIP_FILES
    report["preflight"] = {
        "zip": {
            "path": zip_path,
            "sha256": zip_sha,
            "expected_sha256": expected_zip_sha,
            "size_bytes": zip_size,
            "expected_size_bytes": EXPECTED_ZIP_SIZE,
            "file_count": len(names),
            "expected_file_count": EXPECTED_ZIP_FILES,
            "matches_expected": zip_ok,
        }
    }
    print(
        f"preflight ZIP: sha={zip_sha} size={zip_size} files={len(names)} match={zip_ok}",
        flush=True,
    )
    if not zip_ok:
        raise RuntimeError(
            f"preflight ZIP identity mismatch: sha={zip_sha} size={zip_size} files={len(names)} "
            f"(expected sha={expected_zip_sha} size={EXPECTED_ZIP_SIZE} files={EXPECTED_ZIP_FILES})"
        )

    ext_dir = os.path.join(tmp, "extension")
    with zipfile.ZipFile(zip_path) as zf:
        zf.extractall(ext_dir)
    model_path = os.path.join(ext_dir, MODEL_PATH.replace("/", os.sep))
    if not os.path.isfile(model_path):
        raise RuntimeError(f"preflight model missing from extracted ZIP: {MODEL_PATH}")
    model_sha = sha256_file(model_path)
    model_size = os.path.getsize(model_path)
    model_ok = model_sha == EXPECTED_MODEL_SHA and model_size == EXPECTED_MODEL_SIZE
    report["preflight"]["model"] = {
        "path": MODEL_PATH,
        "exists": True,
        "sha256": model_sha,
        "expected_sha256": EXPECTED_MODEL_SHA,
        "size_bytes": model_size,
        "expected_size_bytes": EXPECTED_MODEL_SIZE,
        "matches_expected": model_ok,
    }
    print(f"preflight model: sha={model_sha} size={model_size} match={model_ok}", flush=True)
    if not model_ok:
        raise RuntimeError(
            f"preflight model identity mismatch: sha={model_sha} size={model_size} "
            f"(expected sha={EXPECTED_MODEL_SHA} size={EXPECTED_MODEL_SIZE})"
        )

    manifest_path = os.path.join(ext_dir, "manifest.json")
    if not os.path.isfile(manifest_path):
        raise RuntimeError("preflight manifest.json missing from extracted ZIP")
    with open(manifest_path, encoding="utf-8") as fh:
        manifest = json.load(fh)
    manifest_sha = sha256_file(manifest_path)
    manifest_ok = (
        manifest.get("name") == EXTENSION_NAME
        and manifest.get("version") == EXPECTED_EXTENSION_VERSION
        and manifest.get("manifest_version") == EXPECTED_MANIFEST_VERSION
    )
    report["preflight"]["manifest"] = {
        "path": "manifest.json",
        "sha256": manifest_sha,
        "name": manifest.get("name"),
        "version": manifest.get("version"),
        "manifest_version": manifest.get("manifest_version"),
        "permissions": manifest.get("permissions"),
        "expected_name": EXTENSION_NAME,
        "expected_version": EXPECTED_EXTENSION_VERSION,
        "expected_manifest_version": EXPECTED_MANIFEST_VERSION,
        "matches_expected": manifest_ok,
    }
    print(
        f"preflight manifest: name={manifest.get('name')!r} version={manifest.get('version')!r} "
        f"manifest_version={manifest.get('manifest_version')!r} match={manifest_ok} sha={manifest_sha}",
        flush=True,
    )
    if not manifest_ok:
        raise RuntimeError(
            "preflight extension manifest identity mismatch: "
            f"name={manifest.get('name')!r} version={manifest.get('version')!r} "
            f"manifest_version={manifest.get('manifest_version')!r}"
        )
    report["preflight"]["ok"] = True


async def run(args) -> int:
    started = time.time()
    report = {
        "test": "exact_zip_failure_probe",
        "purpose": "Exact-package inference failure classification probe. Not an AI accuracy test.",
        "started_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "browser": args.browser,
        "browser_version": "",
        "zip": {
            "path": args.zip,
            "expected_sha256": args.expected_zip_sha,
            "expected_model_sha256": EXPECTED_MODEL_SHA,
            "expected_model_size_bytes": EXPECTED_MODEL_SIZE,
        },
        "preflight": {"ok": False},
        "baseline_case": None,
        "cases": [],
        "errors": [],
    }
    out_path = os.path.abspath(args.out)
    out_dir = os.path.dirname(out_path)
    os.makedirs(out_dir, exist_ok=True)
    stem = os.path.splitext(out_path)[0]
    browser_log_path = stem + "_browser.log"

    tmp = tempfile.mkdtemp(prefix="pgfailprobe-")
    httpd = None
    browser = None
    unreachable_socket = None
    requests_log: list[dict] = []
    preflight_ok = False
    try:
        print("[stage] preflight identity verification (hard stop before browser launch)", flush=True)
        try:
            preflight(os.path.abspath(args.zip), args.expected_zip_sha, report, tmp)
            preflight_ok = True
        except Exception as exc:  # noqa: BLE001
            report["preflight"]["ok"] = False
            report["preflight_ok"] = False
            report["errors"].append(f"PREFLIGHT_ABORT: {type(exc).__name__}: {exc}")
            report["summary"] = {
                "passed": 0,
                "total": 0,
                "all_pass": False,
                "browser_launched": False,
            }
            print(f"PREFLIGHT ABORT: {exc}", flush=True)
            return finish(report, out_path, started)

        ext_dir = os.path.join(tmp, "extension")
        report["extension_source"] = "extracted exact verified ZIP (not the repository extension folder); no modifications"

        # ------------------------------------------------------- local server
        print("[stage] start loopback-only fixture server", flush=True)
        httpd, port = start_server(requests_log)
        base = f"http://127.0.0.1:{port}"
        valid_data_url = "data:image/png;base64," + base64.b64encode(PNG_BYTES).decode("ascii")
        report["local_server"] = {
            "base_url": base,
            "loopback_only": True,
            "endpoints": {
                "/valid.png": "200 image/png harmless synthetic gradient PNG",
                "/junk.png": "200 image/png invalid PNG header bytes",
                "/text.png": "200 image/png plain text bytes presented as an image",
                "/404.png": "404 text/plain",
                "/500.png": "500 text/plain",
                "/empty.png": "200 image/png empty body",
                "/large.bin": "200 image/png 13 MiB body (>12 MiB limit)",
            },
        }
        report["fixtures"] = {
            "valid_png": {
                "name": "harmless_synthetic_gradient_png",
                "width": 160,
                "height": 120,
                "bytes": len(PNG_BYTES),
                "sha256": sha256_bytes(PNG_BYTES),
            },
            "large_png_like_body": {"bytes": len(LARGE_BODY), "note": "13 MiB synthetic body"},
        }
        # A bound but non-listening loopback socket gives a deterministic refused port.
        unreachable_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        unreachable_socket.bind(("127.0.0.1", 0))
        unreachable_port = unreachable_socket.getsockname()[1]
        unreachable_url = f"http://127.0.0.1:{unreachable_port}/nope.png"
        report["unreachable_loopback"] = {"host": "127.0.0.1", "port": unreachable_port, "listening": False}

        # ------------------------------------------------------------ browser
        print("[stage] browser launch and exact-ZIP extension load", flush=True)
        os.makedirs(os.path.join(tmp, "profile"), exist_ok=True)
        bs.set_browser(args.browser)
        exe = bs.browser_path(args.browser)
        version_proc = subprocess.run([exe, "--version"], capture_output=True, text=True, check=False)
        report["browser_version"] = (version_proc.stdout or version_proc.stderr or "").strip()
        print(f"browser: {report['browser_version']}", flush=True)
        browser = bs.new_browser(tmp, ext_dir, True, True)
        await browser.connect(wait=60)
        ext_id, created_target, session = await browser.find_extension_by_origin_page(
            EXTENSION_NAME, timeout=60.0
        )
        page_manifest = await browser.evaluate(
            """(() => {
              const m = chrome.runtime.getManifest();
              return {
                id: chrome.runtime.id,
                name: m.name,
                version: m.version,
                manifest_version: m.manifest_version,
                permissions: m.permissions,
              };
            })()""",
            session,
            await_promise=False,
            timeout=10.0,
        )
        report["extension"] = {
            "extension_id": ext_id,
            "extension_page": f"chrome-extension://{ext_id}/options.html",
            "loaded_manifest": page_manifest,
            "identity_verified_from_origin_page": True,
            "loaded_manifest_matches_preflight": bool(
                isinstance(page_manifest, dict)
                and page_manifest.get("id") == ext_id
                and page_manifest.get("name") == report["preflight"]["manifest"]["name"]
                and page_manifest.get("version") == report["preflight"]["manifest"]["version"]
                and page_manifest.get("manifest_version") == report["preflight"]["manifest"]["manifest_version"]
            ),
            "test_only_manifest_permission_added": False,
        }
        print(f"extension id: {ext_id} manifest match: {report['extension']['loaded_manifest_matches_preflight']}", flush=True)
        if not report["extension"]["loaded_manifest_matches_preflight"]:
            raise RuntimeError("loaded extension manifest does not match extracted ZIP manifest")

        # ---------------------------------- default protection / adult blocking
        settings_check = None
        deadline = time.time() + 10.0
        while time.time() < deadline:
            settings_check = await browser.evaluate(
                """(async () => {
                  const f = document.getElementById('fEnabled');
                  const a = document.getElementById('fAdult');
                  const stored = await chrome.storage.local.get('settings');
                  return {
                    protectionToggleChecked: f ? Boolean(f.checked) : null,
                    adultBlockingToggleChecked: a ? Boolean(a.checked) : null,
                    storedSettingsPresent: Boolean(stored.settings),
                    storedEnabled: stored.settings ? stored.settings.enabled : null,
                    storedBlockAdult: stored.settings ? stored.settings.blockAdult : null,
                  };
                })()""",
                session,
                await_promise=True,
                timeout=10.0,
            )
            if isinstance(settings_check, dict) and settings_check.get("protectionToggleChecked") is True:
                break
            await asyncio.sleep(0.3)
        report["default_settings"] = settings_check
        protection_enabled = bool(
            isinstance(settings_check, dict)
            and settings_check.get("protectionToggleChecked") is True
            and settings_check.get("storedEnabled") is not False
        )
        adult_blocking_enabled = bool(
            isinstance(settings_check, dict)
            and settings_check.get("adultBlockingToggleChecked") is True
            and settings_check.get("storedBlockAdult") is not False
        )
        print(
            f"default settings: protection={protection_enabled} adult_blocking={adult_blocking_enabled}",
            flush=True,
        )
        if not (protection_enabled and adult_blocking_enabled):
            raise RuntimeError("default protection or adult blocking is not enabled")

        # ------------------------------------------------- warmup and readiness
        print("[stage] warmUp and engine readiness", flush=True)
        warm_started = time.time()
        warmup_response = await send_msg(browser, session, {"type": "warmUp"}, timeout_ms=60000)
        ready_poll = {"attempts": 0, "ready": False, "elapsed_ms": 0, "last_status": None}
        poll_started = time.time()
        deadline = time.time() + 60.0
        status = None
        while time.time() < deadline:
            ready_poll["attempts"] += 1
            status = await send_msg(browser, session, {"type": "engineStatus"}, timeout_ms=30000)
            ready_poll["last_status"] = status
            if isinstance(status, dict) and status.get("ready") is True:
                ready_poll["ready"] = True
                break
            await asyncio.sleep(0.5)
        ready_poll["elapsed_ms"] = round((time.time() - poll_started) * 1000)
        report["warmup"] = {
            "response": warmup_response,
            "elapsed_ms": round((time.time() - warm_started) * 1000),
        }
        report["ready_poll"] = ready_poll
        print(f"engine ready: {ready_poll['ready']} attempts={ready_poll['attempts']} elapsed={ready_poll['elapsed_ms']}ms", flush=True)
        if not ready_poll["ready"] or not isinstance(status, dict):
            raise RuntimeError("engine did not become ready within 60 s")
        init_info = (status.get("runtime") or {}).get("initialization") or {}
        report["engine_initialization"] = {
            "warmup_response": warmup_response,
            "ready_poll_attempts": ready_poll["attempts"],
            "ready_poll_ms": ready_poll["elapsed_ms"],
            "runtime_initialization": init_info,
            "provider": status.get("provider"),
            "model": status.get("model"),
            "model_version": status.get("modelVersion"),
            "model_sha256": status.get("modelSha256"),
            "execution_provider": status.get("executionProvider"),
        }
        if init_info.get("outcome") != "success" or status.get("modelSha256") != EXPECTED_MODEL_SHA:
            raise RuntimeError(
                f"model initialization failed identity check: outcome={init_info.get('outcome')} "
                f"modelSha256={status.get('modelSha256')}"
            )

        before_test = await snapshot(browser, session)
        report["before_test"] = {
            "activity": before_test["activity"],
            "activity_raw": before_test["activity_raw"],
            "runtime_counters": before_test["runtime_counters"],
        }
        print(f"initial activity: {json.dumps(before_test['activity'])}", flush=True)

        # ------------------------------------------------- positive baseline
        print("[stage] positive baseline: valid synthetic PNG over loopback", flush=True)
        baseline_before = await snapshot(browser, session)
        baseline_msg = {"type": "classify", "url": f"{base}/valid.png", "mediaKind": "image"}
        t0 = time.time()
        baseline_resp = await send_msg(browser, session, baseline_msg, timeout_ms=90000)
        baseline_ms = round((time.time() - t0) * 1000)
        await asyncio.sleep(0.7)
        baseline_after = await snapshot(browser, session)
        b_adelta = delta_activity(baseline_before["activity"], baseline_after["activity"])
        b_rdelta = delta_runtime(baseline_before["runtime_counters"], baseline_after["runtime_counters"])
        b_verdict = baseline_resp.get("verdict") if isinstance(baseline_resp, dict) else None
        b_ok = bool(
            isinstance(baseline_resp, dict)
            and not baseline_resp.get("error")
            and b_verdict in VALID_STRUCTURED_VERDICTS
            and b_adelta["imagesScanned"] == 1
            and b_adelta["failedInference"] == 0
            and b_rdelta.get("inferenceCompleted") == 1
            and b_rdelta.get("modelInferenceCompleted") == 1
            and b_rdelta.get("preprocessingCompleted") == 1
        )
        report["baseline_case"] = {
            "case": "baseline: valid harmless synthetic PNG URL",
            "request": describe_request(baseline_msg),
            "response": slim_response(baseline_resp),
            "verdict": b_verdict,
            "elapsed_ms": baseline_ms,
            "activity_delta": b_adelta,
            "runtime_delta": b_rdelta,
            "pass": b_ok,
        }
        print(
            f"{'PASS' if b_ok else 'FAIL'} baseline verdict={b_verdict!r} error={baseline_resp.get('error')!r} "
            f"activity={json.dumps(b_adelta)} runtime_completed={b_rdelta.get('inferenceCompleted')}",
            flush=True,
        )

        # ------------------------------------------------- failure cases
        failure_cases = [
            (
                "decode: corrupt data URL",
                {"type": "classifyData", "dataUrl": "data:image/png;base64,AAAA", "mediaKind": "image"},
                "decode-failed",
            ),
            (
                "decode: invalid PNG header",
                {"type": "classify", "url": f"{base}/junk.png", "mediaKind": "image"},
                "decode-failed",
            ),
            (
                "decode: text response presented as an image",
                {"type": "classify", "url": f"{base}/text.png", "mediaKind": "image"},
                "decode-failed",
            ),
            (
                "fetch: HTTP 404",
                {"type": "classify", "url": f"{base}/404.png", "mediaKind": "image"},
                "fetch-failed",
            ),
            (
                "fetch: HTTP 500",
                {"type": "classify", "url": f"{base}/500.png", "mediaKind": "image"},
                "fetch-failed",
            ),
            (
                "fetch: unreachable loopback port",
                {"type": "classify", "url": unreachable_url, "mediaKind": "image"},
                "fetch-failed",
            ),
            (
                "empty: 0-byte image response",
                {"type": "classify", "url": f"{base}/empty.png", "mediaKind": "image"},
                "empty",
            ),
            (
                "too-large: 13 MiB image response",
                {"type": "classify", "url": f"{base}/large.bin", "mediaKind": "image"},
                "too-large",
            ),
        ]

        for name, msg, expected_class in failure_cases:
            print(f"[case] {name} (expect {expected_class})", flush=True)
            before = await snapshot(browser, session)
            t0 = time.time()
            resp = await send_msg(browser, session, msg, timeout_ms=90000)
            elapsed_ms = round((time.time() - t0) * 1000)
            await asyncio.sleep(0.7)
            after = await snapshot(browser, session)
            adelta = delta_activity(before["activity"], after["activity"])
            rdelta = delta_runtime(before["runtime_counters"], after["runtime_counters"])
            observed_codes = adelta["failureCodes"]
            actual_class = next(iter(observed_codes), None) if len(observed_codes) == 1 else (sorted(observed_codes) or None)
            verdict_present = resp.get("verdict") if isinstance(resp, dict) and "verdict" in resp else None
            returned_safe = verdict_present == "safe"
            expected_runtime_inference_failed = 1 if expected_class == "decode-failed" else 0
            semantic_ok = bool(
                isinstance(resp, dict)
                and isinstance(resp.get("error"), str)
                and len(resp.get("error", "")) > 0
                and verdict_present is None
                and not returned_safe
                and observed_codes == {expected_class: 1}
                and adelta["failedInference"] == 1
                and adelta["imagesScanned"] == 0
                and adelta["videoFramesScanned"] == 0
                and adelta["queueFailures"] == 0
                and adelta["timeouts"] == 0
                and rdelta.get("inferenceCompleted") == 0
                and rdelta.get("modelInferenceCompleted") == 0
                and rdelta.get("preprocessingCompleted") == 0
                and rdelta.get("inferenceFailed") == expected_runtime_inference_failed
                and rdelta.get("queueFailures") == 0
                and rdelta.get("timeouts") == 0
            )
            case_report = {
                "case": name,
                "request": describe_request(msg),
                "response": slim_response(resp),
                "expected_error_code": expected_class,
                "actual_error_code": actual_class,
                "failure_codes_observed": observed_codes,
                "verdict_if_present": verdict_present,
                "returned_safe": returned_safe,
                "elapsed_ms": elapsed_ms,
                "activity_delta": adelta,
                "runtime_delta": rdelta,
                "browser_log": report.get("browser_log_note", "see report browser_log file"),
                "pass": semantic_ok,
            }
            report["cases"].append(case_report)
            print(
                f"{'PASS' if semantic_ok else 'FAIL'} {name} -> error={resp.get('error') if isinstance(resp, dict) else resp!r} "
                f"actual={actual_class} verdict={verdict_present!r} "
                f"activity_failed={adelta['failedInference']} runtime_completed={rdelta.get('inferenceCompleted')} "
                f"runtime_failed={rdelta.get('inferenceFailed')}",
                flush=True,
            )

        # ----------------------------------- oversized data URL (invalid-request)
        print("[case] invalid request: oversized data URL rejected at message boundary", flush=True)
        before = await snapshot(browser, session)
        t0 = time.time()
        oversized_resp = await send_oversized_data_url(browser, session)
        elapsed_ms = round((time.time() - t0) * 1000)
        await asyncio.sleep(0.7)
        after = await snapshot(browser, session)
        adelta = delta_activity(before["activity"], after["activity"])
        rdelta = delta_runtime(before["runtime_counters"], after["runtime_counters"])
        verdict_present = (
            oversized_resp.get("verdict") if isinstance(oversized_resp, dict) and "verdict" in oversized_resp else None
        )
        returned_safe = verdict_present == "safe"
        oversized_ok = bool(
            isinstance(oversized_resp, dict)
            and oversized_resp.get("error") == "invalid-request"
            and verdict_present is None
            and not returned_safe
            and adelta["failedInference"] == 0
            and adelta["imagesScanned"] == 0
            and adelta["videoFramesScanned"] == 0
            and adelta["queueFailures"] == 0
            and adelta["timeouts"] == 0
            and adelta["failureCodes"] == {}
            and rdelta.get("inferenceCompleted") == 0
            and rdelta.get("inferenceFailed") == 0
            and rdelta.get("modelInferenceCompleted") == 0
            and rdelta.get("preprocessingCompleted") == 0
            and rdelta.get("queueFailures") == 0
            and rdelta.get("timeouts") == 0
            and rdelta.get("queueWaitCount") == 0
        )
        oversized_case = {
            "case": "invalid request: oversized data URL (20 MiB + 64 bytes)",
            "request": {
                "type": "classifyData",
                "mediaKind": "image",
                "dataUrl_length": 20 * 1024 * 1024 + 64 + len("data:image/png;base64,"),
                "dataUrl_prefix": "data:image/png;base64,AAAA...",
                "note": "oversized data URL built in page context; not printed in full",
            },
            "response": slim_response(oversized_resp),
            "expected_error_code": "invalid-request",
            "actual_error_code": oversized_resp.get("error") if isinstance(oversized_resp, dict) else None,
            "failure_codes_observed": adelta["failureCodes"],
            "verdict_if_present": verdict_present,
            "returned_safe": returned_safe,
            "elapsed_ms": elapsed_ms,
            "activity_delta": adelta,
            "runtime_delta": rdelta,
            "browser_log": report.get("browser_log_note", "see report browser_log file"),
            "pass": oversized_ok,
        }
        report["cases"].append(oversized_case)
        print(
            f"{'PASS' if oversized_ok else 'FAIL'} oversized data URL -> error={oversized_resp.get('error') if isinstance(oversized_resp, dict) else oversized_resp!r} "
            f"reason={oversized_resp.get('reason') if isinstance(oversized_resp, dict) else None!r} "
            f"activity_delta={json.dumps(adelta)} runtime_completed={rdelta.get('inferenceCompleted')}",
            flush=True,
        )

        # ---------------------------------------------- queue saturation (24)
        print("[case] queue saturation: 24 concurrent classifyData requests (cap 8)", flush=True)
        before = await snapshot(browser, session)
        t0 = time.time()
        batch_raw = await browser.evaluate(
            """(async () => {
              const url = %s;
              const one = () => chrome.runtime.sendMessage({type:'classifyData', dataUrl: url, mediaKind:'image'})
                .then((r) => (r ? {verdict: r.verdict, error: r.error, reason: r.reason} : {error: 'no-response'}))
                .catch((e) => ({error: String(e)}));
              const res = await Promise.all(Array.from({length: 24}, one));
              return JSON.stringify(res);
            })()"""
            % json.dumps(valid_data_url),
            session,
            await_promise=True,
            timeout=180.0,
        )
        elapsed_ms = round((time.time() - t0) * 1000)
        await asyncio.sleep(1.0)
        after = await snapshot(browser, session)
        adelta = delta_activity(before["activity"], after["activity"])
        rdelta = delta_runtime(before["runtime_counters"], after["runtime_counters"])
        try:
            results = json.loads(batch_raw) if isinstance(batch_raw, str) else batch_raw
        except Exception:
            results = None
        if not isinstance(results, list):
            results = []
        busy = 0
        completed_struct = 0
        completed_activity = 0
        verdict_counts: dict[str, int] = {}
        other = []
        slim_results = []
        for result in results:
            if not isinstance(result, dict):
                other.append({"raw": str(result)[:120]})
                slim_results.append({"raw": str(result)[:120]})
                continue
            slim = {k: result.get(k) for k in ("verdict", "error", "reason") if k in result}
            slim_results.append(slim)
            error = result.get("error")
            verdict = result.get("verdict")
            if error == "busy":
                if verdict is not None:
                    other.append({"error": "busy", "verdict": verdict, "note": "busy response must not carry a verdict"})
                else:
                    busy += 1
            elif not error and verdict in VALID_STRUCTURED_VERDICTS:
                completed_struct += 1
                if verdict in VALID_ACTIVITY_VERDICTS:
                    completed_activity += 1
                verdict_counts[verdict] = verdict_counts.get(verdict, 0) + 1
            else:
                other.append(slim)
        accounted = len(results) == 24 and (busy + completed_struct + len(other)) == 24
        expected_invalid_verdict = completed_struct - completed_activity
        expected_codes = {"invalid-verdict": expected_invalid_verdict} if expected_invalid_verdict else {}
        activity_ok = bool(
            adelta["queueFailures"] == busy
            and adelta["failedInference"] == expected_invalid_verdict
            and adelta["timeouts"] == 0
            and adelta["imagesScanned"] == completed_activity
            and adelta["videoFramesScanned"] == 0
            and adelta["failureCodes"] == expected_codes
        )
        runtime_ok = bool(
            rdelta.get("inferenceCompleted") == completed_struct
            and rdelta.get("modelInferenceCompleted") == completed_struct
            and rdelta.get("preprocessingCompleted") == completed_struct
            and rdelta.get("inferenceFailed") == 0
            and rdelta.get("queueFailures") == busy
            and rdelta.get("timeouts") == 0
        )
        queue_ok = bool(accounted and not other and activity_ok and runtime_ok)
        queue_case = {
            "case": "queue: 24 concurrent classifyData requests (bounded queue cap 8)",
            "request": {
                "count": 24,
                "message_type": "classifyData",
                "mediaKind": "image",
                "dataUrl_fixture": "harmless synthetic gradient PNG",
                "dataUrl_length": len(valid_data_url),
            },
            "responses": slim_results,
            "requests": len(results),
            "busy_responses": busy,
            "completed_responses": completed_struct,
            "completed_activity_responses": completed_activity,
            "completed_verdict_counts": verdict_counts,
            "other_responses": other[:10],
            "expected_error_code": "valid structured verdict or explicit busy",
            "actual_error_code": {"busy": busy, "completed": completed_struct, "other": len(other)},
            "verdict_if_present": {"busy_verdict_present": any("busy" in str(x) for x in other)},
            "elapsed_ms": elapsed_ms,
            "activity_delta": adelta,
            "runtime_delta": rdelta,
            "accounted_all_24": accounted,
            "activity_consistency": activity_ok,
            "runtime_consistency": runtime_ok,
            "browser_log": report.get("browser_log_note", "see report browser_log file"),
            "pass": queue_ok,
        }
        report["cases"].append(queue_case)
        print(
            f"{'PASS' if queue_ok else 'FAIL'} queue: busy={busy} completed={completed_struct} "
            f"verdicts={verdict_counts} other={len(other)} accounted={accounted} "
            f"activity_queue={adelta['queueFailures']} runtime_completed={rdelta.get('inferenceCompleted')} "
            f"runtime_queue={rdelta.get('queueFailures')}",
            flush=True,
        )

        report["engine_status_end"] = await send_msg(browser, session, {"type": "engineStatus"}, timeout_ms=30000)
        end = await snapshot(browser, session)
        report["end_activity"] = end["activity"]
        report["end_runtime_counters"] = end["runtime_counters"]

    except Exception as exc:  # noqa: BLE001
        report["errors"].append(f"{type(exc).__name__}: {str(exc)[:500]}")
        print(f"ERROR: {type(exc).__name__}: {exc}", flush=True)
    finally:
        if unreachable_socket is not None:
            try:
                unreachable_socket.close()
            except Exception:
                pass
        if browser is not None:
            try:
                log_path = getattr(browser, "log_path", None)
                if log_path and os.path.exists(log_path):
                    shutil.copyfile(log_path, browser_log_path)
                    rel = (
                        os.path.relpath(browser_log_path, BASE).replace(os.sep, "/")
                        if browser_log_path.startswith(BASE)
                        else browser_log_path
                    )
                    report["browser_log"] = rel
                    report["browser_log_note"] = rel
                    for case in report.get("cases", []):
                        if isinstance(case, dict):
                            case["browser_log"] = rel
            except Exception as exc:  # noqa: BLE001
                report["errors"].append(f"browser log copy failed: {exc}")
            try:
                bs.stop(browser)
            except Exception:
                pass
        if httpd is not None:
            try:
                httpd.shutdown()
                httpd.server_close()
            except Exception:
                pass
        if args.keep_temp:
            print(f"temp kept: {tmp}", flush=True)
        else:
            shutil.rmtree(tmp, ignore_errors=True)

    report["preflight_ok"] = preflight_ok
    report["server_requests"] = requests_log
    failed_cases = [c for c in report.get("cases", []) if not c.get("pass")]
    baseline_ok = bool(isinstance(report.get("baseline_case"), dict) and report["baseline_case"].get("pass"))
    total = (1 if report.get("baseline_case") is not None else 0) + len(report.get("cases", []))
    passed = (1 if baseline_ok else 0) + sum(1 for c in report.get("cases", []) if c.get("pass"))
    report["summary"] = {
        "passed": passed,
        "total": total,
        "all_pass": bool(preflight_ok and total > 0 and passed == total and not report["errors"]),
        "baseline_pass": baseline_ok,
        "failed_cases": [c.get("case") for c in failed_cases],
    }
    report["not_tested_note"] = (
        "Not forceable against the unmodified exact package without a runtime test hook, so NOT tested or faked: "
        "model initialization failure, engine shutdown during a request / AI unavailable, and a genuine 10-second "
        "model inference timeout."
    )
    return finish(report, out_path, started)


def finish(report: dict, out_path: str, started: float) -> int:
    report["elapsed_s"] = round(time.time() - started, 2)
    if "summary" not in report:
        report["summary"] = {"passed": 0, "total": 0, "all_pass": False}
    with open(out_path, "w", encoding="utf-8", newline="\n") as fh:
        json.dump(report, fh, indent=2)
        fh.write("\n")
    summary = report.get("summary", {})
    print(
        f"summary: {summary.get('passed', 0)}/{summary.get('total', 0)} passed; errors={len(report.get('errors', []))}",
        flush=True,
    )
    print(f"Report: {os.path.relpath(out_path, BASE).replace(os.sep, '/')}", flush=True)
    return 0 if summary.get("all_pass") else 1


def main() -> int:
    parser = argparse.ArgumentParser(description="Corrected exact-package inference failure probe")
    parser.add_argument(
        "--zip",
        default=os.path.join(BASE, "dist", "pornguard-ai-0.14.2-model-backed.VERIFIED-5ccd83f6.zip"),
    )
    parser.add_argument("--browser", default="chrome", choices=["chrome", "edge"])
    parser.add_argument("--expected-zip-sha", default=EXPECTED_ZIP_SHA)
    parser.add_argument("--out", default=os.path.join(HERE, "exact_zip_failure_probe_report.json"))
    parser.add_argument("--keep-temp", action="store_true")
    args = parser.parse_args()
    return asyncio.run(run(args))


if __name__ == "__main__":
    sys.exit(main())
