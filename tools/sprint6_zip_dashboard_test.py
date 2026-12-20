#!/usr/bin/env python3
"""Sprint 6 exact-ZIP package and dashboard observability test.

Extracts the exact private ZIP into a clean temp folder and starts a fresh
browser profile. Verifies package integrity, label, model/runtime files,
model-backed Ready state, dashboard counters, queue rows, page workload card,
privacy-safe telemetry and fail-safe handling of invalid inference.

Run from guardian/:
  python tools/sprint6_zip_dashboard_test.py --zip dist/pornguard-ai-sprint6-private-owner-preview.zip \
      --browser edge --out tools/sprint6_zip_dashboard_edge.json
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
import struct
import subprocess
import sys
import tempfile
import threading
import time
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
PREV_SHA = "0bf40c6afba769f7900eee7ca7691a9b16ae227e2e06f6e7c464513db0d6a13d"
CHROME = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
EDGE = r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"
LABEL = "PRIVATE DEVELOPMENT / OWNER PREVIEW ONLY \u2014 NOT FOR REDISTRIBUTION"
REQUIRED = [
    "manifest.json", "background.js", "content.js", "offscreen.js", "offscreen.html",
    "provider_factory.js", "ai_config.js", "signed_update.js", "activity.js",
    "policy.js", "evidence.js", "queue.js", "dashboard.html", "dashboard.js",
    "models/nudenet-320n.onnx", "vendor/ort/ort.wasm.min.mjs",
    "vendor/ort/ort-wasm-simd-threaded.mjs", "vendor/ort/ort-wasm-simd-threaded.wasm",
    "PRIVATE_OWNER_PREVIEW_ONLY.txt",
]


def sha256_file(path: str) -> str:
    digest = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def png_solid(rgb) -> bytes:
    width = height = 160
    raw = b"".join(b"\x00" + bytes(rgb) * width for _ in range(height))

    def chunk(tag, data):
        return struct.pack(">I", len(data)) + tag + data + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)

    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", width, height, 8, 2, 0, 0, 0))
            + chunk(b"IDAT", zlib.compress(raw)) + chunk(b"IEND", b""))


PNG_A = png_solid((30, 160, 200))
PNG_B = png_solid((200, 120, 40))


class Handler(BaseHTTPRequestHandler):
    def log_message(self, fmt, *args):
        return

    def do_GET(self):
        path = self.path.split("?", 1)[0]
        if path == "/img/a.png":
            body, ctype = PNG_A, "image/png"
        elif path == "/img/b.png":
            body, ctype = PNG_B, "image/png"
        elif path == "/page/images.html":
            body = (
                b"<!doctype html><meta charset=utf-8><title>dashboard fixture</title>"
                b"<body style='margin:0'><img id='a1' src='/img/a.png' width='160' height='160'>"
                b"<img id='a2' src='/img/a.png' width='160' height='160'>"
                b"<img id='b1' src='/img/b.png' width='160' height='160'></body>"
            )
            ctype = "text/html; charset=utf-8"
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


def has_url_like(value) -> bool:
    text = json.dumps(value)
    return any(token in text.lower() for token in ("http://", "https://", "127.0.0.1", ".png", "/img/", "/page/"))


async def run(report, args, checks):
    def rec(name, ok, detail=""):
        checks.append({"name": name, "ok": bool(ok), "detail": str(detail)[:400]})

    root = tempfile.mkdtemp(prefix=f"pg-s6-dash-{args.browser}-")
    extract = os.path.join(root, "extension")
    os.makedirs(extract)
    with zipfile.ZipFile(args.zip) as zf:
        zf.extractall(extract)
    report["zip_file"] = os.path.basename(args.zip)
    report["zip_bytes"] = os.path.getsize(args.zip)
    report["zip_sha256"] = sha256_file(args.zip)
    with zipfile.ZipFile(args.zip) as zf:
        names = zf.namelist()
    report["package_file_count"] = len(names)
    manifest = json.loads(open(os.path.join(extract, "manifest.json"), encoding="utf-8").read())
    report["manifest"] = {"name": manifest.get("name"), "version": manifest.get("version")}
    label_text = open(os.path.join(extract, "PRIVATE_OWNER_PREVIEW_ONLY.txt"), encoding="utf-8").read()
    model_sha = sha256_file(os.path.join(extract, "models", "nudenet-320n.onnx"))
    report["model_sha256"] = model_sha
    rec("label file carries PRIVATE DEVELOPMENT / OWNER PREVIEW ONLY text", LABEL in label_text, label_text[:120])
    rec("all required package and runtime files are present", all(n in names for n in REQUIRED), str([n for n in REQUIRED if n not in names]))
    rec("extracted manifest name and version match", manifest.get("name") == EXT_NAME and manifest.get("version") == "0.14.1", json.dumps(report["manifest"]))
    rec("bundled NudeNet model SHA-256 matches frozen baseline", model_sha == MODEL_SHA, model_sha)
    prev_zip = os.path.join(BASE, "dist", "pornguard-ai-v031-dev.zip")
    prev_sha = sha256_file(prev_zip) if os.path.isfile(prev_zip) else ""
    rec("previous V040.3 owner-preview ZIP is preserved unchanged", prev_sha == PREV_SHA, prev_sha)
    build_manifest_path = os.path.join(HERE, "sprint6_build_manifest.json")
    build_manifest = json.load(open(build_manifest_path, encoding="utf-8")) if os.path.isfile(build_manifest_path) else {}
    git_branch = subprocess.run(["git", "-C", BASE, "branch", "--show-current"], capture_output=True, text=True).stdout.strip()
    git_commit = subprocess.run(["git", "-C", BASE, "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip()
    report["source_branch"] = git_branch
    report["source_commit"] = git_commit
    rec("package build manifest matches exact ZIP SHA-256 and byte size",
        build_manifest.get("zipSha256") == report["zip_sha256"] and build_manifest.get("zipBytes") == report["zip_bytes"],
        f"built={build_manifest.get('zipSha256')} actual={report['zip_sha256']}")
    rec("package build manifest records final branch and exact commit",
        build_manifest.get("branch") == git_branch and build_manifest.get("commit") == git_commit,
        f"manifest={build_manifest.get('branch')}@{build_manifest.get('commit')} git={git_branch}@{git_commit}")

    server = QuietServer(("127.0.0.1", 0), Handler)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    base = f"http://127.0.0.1:{server.server_address[1]}"
    exe = CHROME if args.browser == "chrome" else EDGE
    bs.edge_path = lambda: exe
    report["browser_name"] = "Google Chrome" if args.browser == "chrome" else "Microsoft Edge"
    report["browser_executable"] = exe
    report["browser_executable_version_output"] = subprocess.run([exe, "--version"], capture_output=True, text=True, check=False).stdout.strip()
    report["operating_system"] = f"{platform.system()} {platform.release()} ({platform.version()}) {platform.machine()}"
    report["test_command"] = " ".join(sys.argv)
    report["started"] = time.strftime("%Y-%m-%d %H:%M:%S %z")
    browser = None
    try:
        profile_root = os.path.join(root, "profile-root")
        os.makedirs(profile_root, exist_ok=True)
        browser = bs.new_browser(profile_root, extract, False, True)
        await browser.connect()
        diag = await browser.send("Browser.getVersion")
        report["browser_version"] = diag.get("product", "")
        ext_id, _target, worker = await browser.find_extension(EXT_NAME, timeout=60.0)
        report["extension_id"] = ext_id
        rules = await wait_until(
            lambda: browser.evaluate(
                "(async()=>{const s=await chrome.storage.local.get(['ruleMode','ruleCount','aiMode']);return (s.ruleCount>0&&s.ruleMode==='redirect'&&s.aiMode==='model')?s:null;})()",
                worker, await_promise=True,
            ),
            timeout=30.0,
        )
        report["rules_state"] = rules or {}
        rec("rules load in redirect mode with model-backed aiMode", bool(rules), str(rules))

        created = await browser.send("Target.createTarget", {"url": f"chrome-extension://{ext_id}/dashboard.html"})
        dash_tid = created["targetId"]
        dash = await browser.attach(dash_tid)
        try:
            await browser.send("Target.activateTarget", {"targetId": dash_tid})
        except Exception:
            pass
        loaded = await wait_until(lambda: js(browser, dash, "document.readyState==='complete' && document.querySelectorAll('nav button[data-section]').length>0"), timeout=20.0)
        rec("dashboard loads with navigation sections", bool(loaded))
        await js(browser, dash, "document.querySelector('nav button[data-section=\"ai\"]').click()")
        await asyncio.sleep(0.5)
        status = await browser.evaluate("chrome.runtime.sendMessage({type:'engineStatus'})", dash, await_promise=True)
        if not (status or {}).get("ready"):
            await browser.evaluate("chrome.runtime.sendMessage({type:'warmUp'})", dash, await_promise=True)
        ready = await wait_until(
            lambda: browser.evaluate(
                "(async()=>{const s=await chrome.runtime.sendMessage({type:'engineStatus'});return s&&s.ready===true?s:null;})()",
                dash, await_promise=True,
            ),
            timeout=150.0, step=0.5,
        )
        report["engine_status_ready"] = ready
        rec("AI runtime reaches Ready with NudeNet provider", bool(ready) and (ready or {}).get("provider") == "nudenet-320n", json.dumps(ready)[:300])
        build_txt = await wait_until(lambda: js(browser, dash, "(document.getElementById('aiBuildType')?.textContent || '')"), timeout=10.0)
        state_txt = await wait_until(lambda: js(browser, dash, "(document.getElementById('aiRuntimeState')?.textContent || '')"), timeout=10.0)
        await js(browser, dash, "document.getElementById('aiRefresh')?.click()")
        await asyncio.sleep(0.8)
        build_txt = await js(browser, dash, "document.getElementById('aiBuildType')?.textContent || ''")
        state_txt = await js(browser, dash, "document.getElementById('aiRuntimeState')?.textContent || ''")
        report["dashboard_ai"] = {"build_type": build_txt, "runtime_state": state_txt}
        rec("dashboard shows model-backed build and Ready runtime", "model-backed" in build_txt and "Ready" in state_txt, json.dumps(report["dashboard_ai"]))
        cap_rows = await js(browser, dash, "Array.from(document.querySelectorAll('#aiCapabilities tr')).map(tr=>Array.from(tr.children).map(c=>c.textContent.trim()).join(' '))")
        rec("dashboard shows six available AI capabilities", len(cap_rows or []) == 6 and all("Available" in row and "Unavailable" not in row for row in (cap_rows or [])), str(cap_rows))
        rt_rows = await js(browser, dash, "Array.from(document.querySelectorAll('#aiRuntimeTable tr')).map(tr=>tr.textContent||'')")
        rt_text = " | ".join(rt_rows or [])
        rec("dashboard runtime table exposes queue wait and backpressure metrics", "Queue failures (busy)" in rt_text and "Average queue wait" in rt_text and "Average queue wait" in rt_text, rt_text[:300])

        # Reset counters and scan two unique images (three DOM elements with one duplicate URL).
        await browser.evaluate("chrome.runtime.sendMessage({type:'resetActivity'})", dash, await_promise=True)
        await asyncio.sleep(0.5)
        pt = (await browser.send("Target.createTarget", {"url": f"{base}/page/images.html"}))["targetId"]
        page = await browser.attach(pt)
        try:
            await browser.send("Target.activateTarget", {"targetId": pt})
        except Exception:
            pass
        ok = await wait_until(lambda: js(browser, page, "document.readyState==='complete' && document.querySelectorAll('img').length===3"), timeout=15.0)
        if not ok:
            raise RuntimeError("dashboard fixture page did not load")
        done = await wait_until(
            lambda: browser.evaluate(
                "(async()=>{const r=await chrome.storage.local.get(['activity','pageWorkload']);const a=r.activity||{};const w=(r.pageWorkload||{}).images||{};return (a.imagesScanned===2&&w.discovered===3&&w.completed===3&&w.deduped===1&&w.pending===0&&w.inFlight===0)?{activity:a,pageWorkload:r.pageWorkload}:null;})()",
                dash, await_promise=True,
            ),
            timeout=30.0,
        )
        rec("three image elements produce two inferences and one deduplication", bool(done), json.dumps((done or {}).get("pageWorkload"))[:300])
        stored = await browser.evaluate("chrome.storage.local.get(['activity','pageWorkload'])", dash, await_promise=True) or {}

        # Invalid classification responses must not count as safe or scanned.
        before = (stored.get("activity") or {})
        bad_data = await browser.evaluate("chrome.runtime.sendMessage({type:'classifyData',dataUrl:'data:image/png;base64,AAAA',mediaKind:'image'})", dash, await_promise=True)
        invalid_req = await browser.evaluate("chrome.runtime.sendMessage({type:'classifyData'})", dash, await_promise=True)
        after_bad = await wait_until(
            lambda: browser.evaluate(
                "(async()=>{const r=await chrome.storage.local.get('activity');const a=r.activity||{};return a.failedInference>0?a:null;})()",
                dash, await_promise=True,
            ),
            timeout=20.0,
        )
        report["fail_safe"] = {"corrupt_image": bad_data, "invalid_request": invalid_req, "activity_after": after_bad}
        rec("corrupt image returns an error and never safe or scanned", isinstance(bad_data, dict) and bool(bad_data.get("error")) and bad_data.get("verdict") is None, str(bad_data)[:200])
        rec("invalid classify request returns invalid-request", isinstance(invalid_req, dict) and invalid_req.get("error") == "invalid-request", str(invalid_req)[:200])
        rec("failed inference increments failure counter, not image success", (after_bad or {}).get("imagesScanned") == before.get("imagesScanned") and (after_bad or {}).get("failedInference", 0) > before.get("failedInference", 0), json.dumps(after_bad)[:250])

        # Dashboard activity and workload display must match stored numbers.
        await js(browser, dash, "document.querySelector('nav button[data-section=\"activity\"]').click()")
        await asyncio.sleep(0.5)
        await js(browser, dash, "document.getElementById('activityRefresh')?.click()")
        await asyncio.sleep(0.8)
        rows = await js(browser, dash, "Array.from(document.querySelectorAll('#activityTable tr')).map(tr=>[tr.children[0]?.textContent||'',tr.children[1]?.textContent||''])")
        table = {label: value for label, value in (rows or [])}
        workload_text = await js(browser, dash, "document.getElementById('pageWorkloadText')?.textContent || ''")
        final_stored = await browser.evaluate("chrome.storage.local.get(['activity','pageWorkload'])", dash, await_promise=True) or {}
        act = final_stored.get("activity") or {}
        report["dashboard_activity"] = {"table": table, "page_workload_text": workload_text, "stored_activity": act, "stored_page_workload": final_stored.get("pageWorkload")}
        rec("dashboard activity table includes queue backpressure and timeout rows", "Queue backpressure (busy)" in table and "Inference timeouts" in table, str(list(table)[:15]))
        expected = {
            "Successfully scanned images": str(act.get("imagesScanned", 0)),
            "Failed inference attempts": str(act.get("failedInference", 0)),
            "Queue backpressure (busy)": str(act.get("queueFailures", 0)),
            "Inference timeouts": str(act.get("timeouts", 0)),
        }
        mismatches = {k: (v, table.get(k)) for k, v in expected.items() if table.get(k) != v}
        rec("dashboard activity rows match stored counters", not mismatches, json.dumps(mismatches))
        rec("dashboard page workload card shows numeric scheduling state",
            all(s in workload_text for s in ("Discovered images: 3", "Completed: 3", "Deduplicated: 1", "Pending: 0", "In flight: 0")),
            workload_text[:300])
        stored_pw = final_stored.get("pageWorkload")
        rec("stored page workload telemetry contains numbers only, no URLs or media references", bool(stored_pw) and not has_url_like(stored_pw), json.dumps(stored_pw)[:250])
        try:
            await browser.send("Target.closeTarget", {"targetId": pt})
        except Exception:
            pass
        try:
            await browser.send("Target.closeTarget", {"targetId": dash_tid})
        except Exception:
            pass
    finally:
        if browser is not None:
            try:
                await browser.send("Browser.close")
            except Exception:
                pass
            try:
                browser.process.wait(timeout=15)
            except Exception:
                try:
                    bs.stop(browser)
                except Exception:
                    pass
            await asyncio.sleep(0.4)
            if browser.process.poll() is None:
                try:
                    subprocess.run(["taskkill", "/F", "/T", "/PID", str(browser.process.pid)], capture_output=True, check=False)
                except Exception:
                    pass
        try:
            server.shutdown()
            server.server_close()
        except Exception:
            pass
        shutil.rmtree(root, ignore_errors=True)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--zip", required=True)
    parser.add_argument("--browser", choices=["edge", "chrome"], required=True)
    parser.add_argument("--out", required=True)
    args = parser.parse_args()
    report = {
        "label": LABEL,
        "mode": "zip_dashboard_observability",
        "browser_name": "Google Chrome" if args.browser == "chrome" else "Microsoft Edge",
        "zip": os.path.abspath(args.zip),
    }
    checks = []
    try:
        asyncio.run(run(report, args, checks))
    except Exception as exc:
        import traceback
        report["fatal"] = repr(exc)
        report["traceback"] = traceback.format_exc()[-2000:]
        checks.append({"name": "run completed without exception", "ok": False, "detail": repr(exc)})
    passed = sum(1 for c in checks if c["ok"])
    report["checks"] = checks
    report["summary"] = {"passed": passed, "failed": len(checks) - passed, "total": len(checks), "skipped": 0}
    report["overall_result"] = "PASS" if passed == len(checks) and checks else "FAIL"
    report["finished"] = time.strftime("%Y-%m-%d %H:%M:%S %z")
    with open(args.out, "w", encoding="utf-8", newline="\n") as fh:
        json.dump(report, fh, indent=2)
        fh.write("\n")
    print(f"{passed} passed, {len(checks) - passed} failed -> {report['overall_result']}")
    for c in checks:
        if not c["ok"]:
            print("FAIL:", c["name"], "::", c["detail"][:200])
    if report.get("fatal"):
        print("FATAL:", report["fatal"])
    print("report:", args.out)
    return 0 if report["overall_result"] == "PASS" else 1


if __name__ == "__main__":
    sys.exit(main())
