#!/usr/bin/env python3
"""Real-package inference failure probe for PornGuard AI.

Runs the EXACT model-backed ZIP in a clean browser profile and sends public
messages (classify / classifyData) only. No files are modified. It induces
each reproducible failure class and reads the extension's own activity
counters to show how the failure is classified and that no failure ever
becomes a "safe" verdict.

Covered here: decode failures, fetch failures (HTTP 404/500), empty body,
oversized body (>12 MiB), and queue saturation (busy).
Not forceable without a test hook on the unmodified package: model init
failure, ai-unavailable (engine shut down mid-run), 10 s inference timeout.
Those are observed from the engine runtime counters instead.

Run:
    python tools/ai_failure_probe.py --browser edge --out evidence/sprint32_2/failure_probe_edge.json
"""
import argparse
import asyncio
import base64
import hashlib
import http.server
import json
import os
import shutil
import socketserver
import sys
import tempfile
import threading
import time
import zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
BASE = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import browser_smoke as bs

EXPECTED_ZIP_SHA = "91e0be56ea099be412eb15a5e79f4d4222a2f3247b889bc1f3b78962e8910bad"
EXPECTED_MODEL_SHA = "286184983a33cbb99c53ca920f6a1d08d28bda6ede994fcd7ce5827993912675"
EXPECTED_MODEL_SIZE = 19870256


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def make_png(w=64, h=64, color=(120, 120, 120)):
    import struct
    import zlib
    raw = b"".join(b"\x00" + bytes(color) * w for _ in range(h))

    def chunk(tag, data):
        return struct.pack(">I", len(data)) + tag + data + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)

    return (b"\x89PNG\r\n\x1a\n"
            + chunk(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0))
            + chunk(b"IDAT", zlib.compress(raw))
            + chunk(b"IEND", b""))


PNG = make_png()
LARGE = b"\x89PNG\r\n\x1a\n" + b"\x00" * (13 * 1024 * 1024)


class Handler(http.server.BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def do_GET(self):
        path = self.path.split("?")[0]
        if path == "/404.png":
            self.send_response(404)
            self.end_headers()
            return
        if path == "/500.png":
            self.send_response(500)
            self.end_headers()
            return
        if path == "/empty.png":
            body = b""
        elif path == "/large.bin":
            body = LARGE
        elif path == "/text.png":
            body = b"this is not an image at all"
        elif path == "/junk.png":
            body = b"\x89PNG\r\n\x1a\n\x00\x00garbage"
        elif path == "/valid.png":
            body = PNG
        elif path.startswith("/many/"):
            body = PNG
        else:
            self.send_response(404)
            self.end_headers()
            return
        self.send_response(200)
        self.send_header("Content-Type", "text/plain" if path != "/large.bin" else "image/png")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        try:
            self.wfile.write(body)
        except Exception:
            pass


def start_server():
    socketserver.TCPServer.allow_reuse_address = True
    httpd = socketserver.TCPServer(("127.0.0.1", 0), Handler)
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    return httpd, httpd.server_address[1]


async def send(browser, session, msg, timeout_ms=60000):
    raw = (
        f"(async () => {{ const r = await Promise.race(["
        f"chrome.runtime.sendMessage({json.dumps(msg)}).catch(e => ({{error: String(e)}})), "
        f"new Promise(res => setTimeout(() => res({{error: 'eval-timeout'}}), {timeout_ms}))]); "
        f"return JSON.stringify(r); }})()"
    )
    out = await browser.evaluate(raw, session, await_promise=True)
    if isinstance(out, str):
        try:
            return json.loads(out)
        except Exception:
            return {"error": "bad-json", "raw": out[:200]}
    return out if isinstance(out, dict) else {"error": "bad-type", "raw": str(out)[:200]}


async def read_activity(browser, session):
    out = await send(browser, session, {"type": "noop"})  # keep same channel warm; ignore result
    raw = await browser.evaluate(
        "chrome.storage.local.get('activity').then(r => JSON.stringify(r.activity || null))", session, await_promise=True
    )
    try:
        return json.loads(raw) if isinstance(raw, str) else (raw or {})
    except Exception:
        return {}


def counters(act):
    act = act if isinstance(act, dict) else {}
    return {
        "failedInference": act.get("failedInference", 0),
        "queueFailures": act.get("queueFailures", 0),
        "timeouts": act.get("timeouts", 0),
        "imagesScanned": act.get("imagesScanned", 0),
        "videoFramesScanned": act.get("videoFramesScanned", 0),
        "failureCodes": dict(act.get("failureCodes") or {}),
    }


def delta(before, after):
    out = {}
    for k in ("failedInference", "queueFailures", "timeouts", "imagesScanned", "videoFramesScanned"):
        out[k] = (after.get(k, 0) or 0) - (before.get(k, 0) or 0)
    codes = {}
    for code, n in (after.get("failureCodes") or {}).items():
        d = n - ((before.get("failureCodes") or {}).get(code, 0))
        if d:
            codes[code] = d
    out["failureCodes"] = codes
    return out


async def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--zip", default=os.path.join(BASE, "dist", "pornguard-ai-0.14.2-model-backed.zip"))
    ap.add_argument("--browser", default="edge", choices=["edge", "chrome"])
    ap.add_argument("--out", default=os.path.join(HERE, "ai_failure_probe_report.json"))
    ap.add_argument("--expected-zip-sha", default=EXPECTED_ZIP_SHA)
    args = ap.parse_args()

    report = {"zip_sha256": sha256_file(args.zip), "browser": args.browser, "cases": [], "errors": []}
    tmp = tempfile.mkdtemp(prefix="pgfailprobe-")
    ext_dir = os.path.join(tmp, "extension")
    with zipfile.ZipFile(args.zip) as zf:
        zf.extractall(ext_dir)
    model = os.path.join(ext_dir, "models", "notsosafety-nano.onnx")
    report["model_sha256"] = sha256_file(model) if os.path.exists(model) else None
    report["model_size"] = os.path.getsize(model) if os.path.exists(model) else None
    report["zip_matches_expected"] = report["zip_sha256"] == args.expected_zip_sha
    report["model_matches_expected"] = report["model_sha256"] == EXPECTED_MODEL_SHA and report["model_size"] == EXPECTED_MODEL_SIZE
    httpd, port = start_server()
    report["local_server"] = f"http://127.0.0.1:{port}"
    os.makedirs(os.path.join(tmp, "profile"), exist_ok=True)
    bs.set_browser(args.browser)
    browser = bs.new_browser(tmp, ext_dir, True, False)
    try:
        await browser.connect(wait=90)
        ext_id, _target, _worker = await browser.find_extension("PornGuard AI - Content Blocker", timeout=120)
        created = await browser.send("Target.createTarget", {"url": f"chrome-extension://{ext_id}/options.html"})
        tab = created["targetId"]
        session = None
        for _ in range(60):
            await asyncio.sleep(0.5)
            try:
                if session is None:
                    session = await browser.attach(tab)
                if await browser.evaluate("typeof chrome !== 'undefined' && !!chrome.runtime", session, await_promise=False):
                    break
            except Exception:
                session = None
        if session is None:
            report["errors"].append("extension page did not open")
            raise RuntimeError("extension page did not open")

        status = None
        for _ in range(30):
            await asyncio.sleep(2)
            try:
                await send(browser, session, {"type": "warmUp"})
                status = await send(browser, session, {"type": "engineStatus"})
                if status.get("ready"):
                    break
            except Exception:
                pass
        report["engine_status"] = status
        if not (status and status.get("ready")):
            report["errors"].append("engine not ready")
            raise RuntimeError("engine not ready")

        report["case_start_activity"] = counters(await read_activity(browser, session))

        base = f"http://127.0.0.1:{port}"
        valid_data_url = "data:image/png;base64," + base64.b64encode(PNG).decode()
        cases = [
            ("decode: corrupt data URL", {"type": "classifyData", "dataUrl": "data:image/png;base64,AAAA", "mediaKind": "image"}, "decode-failed"),
            ("decode: junk PNG header", {"type": "classify", "url": f"{base}/junk.png", "mediaKind": "image"}, "decode-failed"),
            ("decode: text bytes as image/png", {"type": "classify", "url": f"{base}/text.png", "mediaKind": "image"}, "decode-failed"),
            ("fetch: HTTP 404", {"type": "classify", "url": f"{base}/404.png", "mediaKind": "image"}, "fetch-failed"),
            ("fetch: HTTP 500", {"type": "classify", "url": f"{base}/500.png", "mediaKind": "image"}, "fetch-failed"),
            ("fetch: unreachable host", {"type": "classify", "url": "http://127.0.0.1:9/nope.png", "mediaKind": "image"}, "fetch-failed"),
            ("empty: 0-byte image", {"type": "classify", "url": f"{base}/empty.png", "mediaKind": "image"}, "empty"),
            ("too-large: 13 MiB body", {"type": "classify", "url": f"{base}/large.bin", "mediaKind": "image"}, "too-large"),
            ("invalid request: data URL too long", {"type": "classifyData", "dataUrl": "data:image/png;base64," + ("A" * (20 * 1024 * 1024)), "mediaKind": "image"}, "invalid-request"),
        ]
        for name, msg, expected in cases:
            before = counters(await read_activity(browser, session))
            t0 = time.time()
            resp = await send(browser, session, msg, timeout_ms=90000)
            ms = int((time.time() - t0) * 1000)
            await asyncio.sleep(0.5)  # let noteClassify finish its storage write
            after = counters(await read_activity(browser, session))
            c = {
                "case": name,
                "expected_class": expected,
                "response": {k: resp.get(k) for k in ("verdict", "error", "reason", "modelFree") if k in resp},
                "returned_safe": resp.get("verdict") == "safe",
                "activity_delta": delta(before, after),
                "elapsed_ms": ms,
            }
            c["classified_as"] = next(iter(c["activity_delta"]["failureCodes"]), None)
            if expected == "invalid-request":
                # The message boundary rejects this before inference. It is not
                # an inference attempt, so activity counters must not change.
                c["pass"] = (c["response"].get("error") == "invalid-request" and not c["returned_safe"]
                             and c["activity_delta"]["failedInference"] == 0)
            else:
                c["pass"] = (c["classified_as"] == expected) and (not c["returned_safe"])
            report["cases"].append(c)
            print(f"{'PASS' if c['pass'] else 'FAIL'} {name} -> error={c['response'].get('error')!r} code={c['classified_as']} safe={c['returned_safe']} delta={c['activity_delta']}")

        # Queue saturation: 24 concurrent real requests (queue cap is 8).
        before = counters(await read_activity(browser, session))
        t0 = time.time()
        batch = await browser.evaluate(
            """(async () => {
              const url = %s;
              const one = () => chrome.runtime.sendMessage({type:'classifyData', dataUrl: url, mediaKind:'image'})
                .then(r => ({verdict: r && r.verdict, error: r && r.error}))
                .catch(e => ({error: String(e)}));
              const res = await Promise.all(Array.from({length: 24}, one));
              return JSON.stringify(res);
            })()""" % json.dumps(valid_data_url),
            session, await_promise=True,
        )
        ms = int((time.time() - t0) * 1000)
        await asyncio.sleep(1.0)
        after = counters(await read_activity(browser, session))
        results = json.loads(batch) if isinstance(batch, str) else batch
        busy_n = sum(1 for r in results if isinstance(r, dict) and r.get("error") == "busy")
        ok_n = sum(1 for r in results if isinstance(r, dict) and r.get("verdict") in ("safe", "explicit", "suggestive"))
        c = {
            "case": "queue: 24 concurrent real requests (cap 8)",
            "requests": len(results),
            "busy_responses": busy_n,
            "completed_responses": ok_n,
            "other": [r for r in results if isinstance(r, dict) and r.get("error") not in (None, "busy")][:5],
            "activity_delta": delta(before, after),
            "elapsed_ms": ms,
        }
        c["pass"] = c["activity_delta"]["queueFailures"] == busy_n and c["activity_delta"]["failedInference"] == 0
        report["cases"].append(c)
        print(f"{'PASS' if c['pass'] else 'FAIL'} {c['case']} busy={busy_n} completed={ok_n} delta={c['activity_delta']}")

        report["engine_status_end"] = await send(browser, session, {"type": "engineStatus"})
        report["end_activity"] = counters(await read_activity(browser, session))
        report["summary"] = {
            "passed": sum(1 for c in report["cases"] if c["pass"]),
            "total": len(report["cases"]),
        }
    except Exception as exc:
        report["errors"].append(f"{type(exc).__name__}: {exc}")
        print("ERROR:", exc)
    finally:
        try:
            bs.stop(browser)
        except Exception:
            pass
        httpd.shutdown()
        shutil.rmtree(tmp, ignore_errors=True)

    os.makedirs(os.path.dirname(os.path.abspath(args.out)), exist_ok=True)
    with open(args.out, "w", encoding="utf-8", newline="\n") as fh:
        json.dump(report, fh, indent=2)
        fh.write("\n")
    print("Report:", args.out)
    return 0 if not report["errors"] and report.get("summary", {}).get("total") == report.get("summary", {}).get("passed") else 1


if __name__ == "__main__":
    sys.exit(asyncio.run(main()))
