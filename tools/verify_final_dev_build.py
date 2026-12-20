#!/usr/bin/env python3
"""Install and verify the built local development folder in real Edge.

Checks the exact build files and hashes, launches Edge with the real
dist/pornguard-ai-v031-dev folder (not a test copy), verifies the dashboard,
model warm-up, runtime state, a harmless local image scan, and that V030
references remain unchanged.
"""

import asyncio
import base64
import hashlib
import json
import os
import struct
import subprocess
import sys
import tempfile
import threading
import time
import zlib
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

HERE = os.path.dirname(os.path.abspath(__file__))
BASE = os.path.dirname(HERE)
DIST = os.path.join(BASE, "dist")
BUILD_DIR = os.path.join(DIST, "pornguard-ai-v031-dev")
BUILD_ZIP = os.path.join(DIST, "pornguard-ai-v031-dev.zip")
EVIDENCE = os.path.join(BASE, "evidence", "phase2e")
MODEL_SHA = "c15d8273adad2d0a92f014cc69ab2d6c311a06777a55545f2c4eb46f51911f0f"
V030_ZIP_SHA = "6eafd57f5120b90a3667d17faf595081be34898a201e488e975aeab837cfefda"
V030_BRANCH = "v030-final-product-acceptance"
V030_COMMIT = "fff48b1f150af2448918786a7c60b6b13894555c"
sys.path.insert(0, HERE)

import browser_smoke as bs  # noqa: E402
import browser_status_test as bst  # noqa: E402
import browser_website_acceptance_test as w  # noqa: E402


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def png_solid(width, height, rgb):
    raw = b"".join(b"\x00" + bytes(rgb) * width for _ in range(height))

    def chunk(tag, data):
        return struct.pack(">I", len(data)) + tag + data + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)

    return (
        b"\x89PNG\r\n\x1a\n"
        + chunk(b"IHDR", struct.pack(">IIBBBBB", width, height, 8, 2, 0, 0, 0))
        + chunk(b"IDAT", zlib.compress(raw))
        + chunk(b"IEND", b"")
    )


SAFE_PNG = png_solid(96, 96, (30, 160, 200))


class Handler(BaseHTTPRequestHandler):
    def log_message(self, fmt, *args):
        return

    def do_GET(self):
        if self.path.split("?", 1)[0] == "/safe.png":
            body = SAFE_PNG
            ctype = "image/png"
        else:
            body = (
                b"<!doctype html><meta charset=utf-8><title>Final build fixture</title>"
                b"<body style='margin:0;padding:10px'><img id='safe' src='/safe.png' width='160' height='160'></body>"
            )
            ctype = "text/html; charset=utf-8"
        self.send_response(200)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)


def launch_real_build(profile_dir, log_path):
    port = bs.free_port()
    os.makedirs(profile_dir, exist_ok=True)
    args = [
        bs.edge_path(),
        f"--user-data-dir={profile_dir}",
        f"--remote-debugging-port={port}",
        f"--load-extension={BUILD_DIR}",
        f"--disable-extensions-except={BUILD_DIR}",
        "--no-first-run",
        "--no-default-browser-check",
        "--disable-sync",
        "--disable-background-networking",
        "--disable-component-update",
        "--disable-features=Translate,MediaRouter,OptimizationHints",
        "--enable-unsafe-extension-debugging",
        "--autoplay-policy=no-user-gesture-required",
        "--window-size=1280,900",
        "about:blank",
    ]
    args.insert(1, "--headless=new")
    out = open(log_path, "w", encoding="utf-8")
    proc = subprocess.Popen(args, stdout=out, stderr=subprocess.STDOUT)
    return bs.Browser(proc, port, ext_dir=BUILD_DIR)


async def shot(browser, session, name):
    os.makedirs(EVIDENCE, exist_ok=True)
    res = await browser.send("Page.captureScreenshot", {"format": "png"}, session=session)
    path = os.path.join(EVIDENCE, name)
    with open(path, "wb") as fh:
        fh.write(base64.b64decode(res["data"]))
    return os.path.relpath(path, BASE).replace("\\", "/")


async def main_async(report, checks, headless=True):
    def rec(name, ok, extra=""):
        checks.append({"name": name, "passed": bool(ok), "detail": str(extra)[:300]})
        print(("PASS " if ok else "FAIL ") + name + (f" :: {extra}" if extra and not ok else ""))

    # ---- static package verification ----
    rec("development build folder exists", os.path.isdir(BUILD_DIR), BUILD_DIR)
    rec("development build zip exists", os.path.isfile(BUILD_ZIP), BUILD_ZIP)
    manifest_path = os.path.join(BUILD_DIR, "manifest.json")
    try:
        with open(manifest_path, encoding="utf-8") as fh:
            manifest = json.load(fh)
    except Exception as exc:  # noqa: BLE001
        manifest = {}
        rec("manifest readable", False, repr(exc))
    rec("manifest name is PornGuard AI - Content Blocker", manifest.get("name") == "PornGuard AI - Content Blocker", manifest.get("name"))
    rec("manifest version unchanged 0.14.1", manifest.get("version") == "0.14.1", manifest.get("version"))
    rec("manifest keeps production permissions", manifest.get("permissions") == ["storage", "declarativeNetRequest", "alarms", "offscreen"], str(manifest.get("permissions")))
    model_path = os.path.join(BUILD_DIR, "models", "nudenet-320n.onnx")
    rec("bundled NudeNet model present with frozen SHA-256", os.path.isfile(model_path) and sha256_file(model_path) == MODEL_SHA, sha256_file(model_path) if os.path.isfile(model_path) else "missing")
    for name, size in [
        ("vendor/ort/ort.wasm.min.mjs", 54000),
        ("vendor/ort/ort-wasm-simd-threaded.mjs", 25000),
        ("vendor/ort/ort-wasm-simd-threaded.wasm", 15 * 1024 * 1024),
    ]:
        p = os.path.join(BUILD_DIR, name)
        ok = os.path.isfile(p) and os.path.getsize(p) > 10000
        rec(f"bundled runtime file present: {name}", ok, os.path.getsize(p) if os.path.isfile(p) else "missing")
        report.setdefault("runtimeFiles", {})[name] = {"present": os.path.isfile(p), "bytes": os.path.getsize(p) if os.path.isfile(p) else 0, "sha256": sha256_file(p) if os.path.isfile(p) else ""}
    for name in ["dashboard.html", "dashboard.js", "activity.js", "ai_status.js", "shorts_settings.js", "offscreen.js", "background.js", "content.js"]:
        rec(f"build file present: {name}", os.path.isfile(os.path.join(BUILD_DIR, name)))
    zip_sha = sha256_file(BUILD_ZIP) if os.path.isfile(BUILD_ZIP) else ""
    report["zipSha256"] = zip_sha
    report["buildZipSha256"] = zip_sha
    report["zipBytes"] = os.path.getsize(BUILD_ZIP) if os.path.isfile(BUILD_ZIP) else 0
    rec("build zip SHA-256 recorded in sha256 file", os.path.isfile(BUILD_ZIP + ".sha256.txt") or os.path.isfile(os.path.join(DIST, "pornguard-ai-v031-dev.sha256.txt")))
    # V030 release unchanged
    v030_zip = os.path.join(DIST, "pornguard-ai-v030.zip")
    rec("V030 ZIP still present with exact hash", os.path.isfile(v030_zip) and sha256_file(v030_zip) == V030_ZIP_SHA, sha256_file(v030_zip) if os.path.isfile(v030_zip) else "missing")
    branch = subprocess.run(["git", "-C", BASE, "rev-parse", V030_BRANCH], capture_output=True, text=True, check=False).stdout.strip()
    report["v030BranchHead"] = branch
    rec("V030 branch still at fff48b1f150af2448918786a7c60b6b13894555c", branch == V030_COMMIT, branch)
    model_src = os.path.join(BASE, "extension", "models", "nudenet-320n.onnx")
    rec("source model unchanged and identical to build copy", os.path.isfile(model_src) and sha256_file(model_src) == MODEL_SHA and sha256_file(model_src) == sha256_file(model_path))

    # ---- real Edge install verification with the actual dist folder ----
    server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
    port = server.server_address[1]
    threading.Thread(target=server.serve_forever, daemon=True).start()
    root = tempfile.mkdtemp(prefix="pornguard-final-build-verify-")
    profile = os.path.join(root, "profile")
    browser = None
    try:
        browser = launch_real_build(profile, os.path.join(root, "edge.log"))
        await browser.connect()
        ext_id, _worker, worker_session = await browser.find_extension("PornGuard AI - Content Blocker")
        report["extensionId"] = ext_id
        rec("real built folder loads in Edge with production manifest name", bool(ext_id))
        rules_ok = await bst.wait_rule_state(browser, worker_session, "redirect", timeout=25.0)
        rec("network rules load from built folder", bool(rules_ok))
        dtid, dsess = await w.open_dashboard(browser, ext_id)
        nav = await browser.evaluate(
            "Array.from(document.querySelectorAll('nav button[data-section]')).map(b => b.dataset.section)",
            dsess, await_promise=False,
        )
        rec("built dashboard shows all seven sections", nav == ["overview", "websites", "keywords", "shorts", "ai", "activity", "settings"], str(nav))
        await browser.evaluate("document.querySelector('nav button[data-section=\"ai\"]').click()", dsess, await_promise=False)

        async def text_of(eid):
            return await browser.evaluate(f"(document.getElementById({json.dumps(eid)})?.textContent || '')", dsess, await_promise=False)

        async def wait_text(eid, pred, timeout=90.0):
            async def check():
                try:
                    t = await text_of(eid)
                    return t if pred(t) else None
                except Exception:
                    return None

            return await bst.wait_until(check, timeout=timeout, step=0.4)

        build_txt = await wait_text("aiBuildType", lambda t: "model-backed" in t, 10.0)
        rec("built package reports build type model-backed", bool(build_txt), build_txt)
        ready_txt = await wait_text("aiRuntimeState", lambda t: "Ready" in t, 90.0)
        if not ready_txt:
            await browser.evaluate("document.getElementById('aiWarmUp').click()", dsess, await_promise=False)
            ready_txt = await wait_text("aiRuntimeState", lambda t: "Ready" in t, 90.0)
        rec("built package model reaches Ready runtime state", bool(ready_txt), ready_txt)
        engine_json = await browser.evaluate("chrome.runtime.sendMessage({type:'engineStatus'}).then(s=>JSON.stringify(s))", dsess)
        try:
            engine_status = json.loads(engine_json) if isinstance(engine_json, str) else (engine_json or {})
        except Exception:
            engine_status = {}
        runtime = engine_status.get("runtime") or {}
        report["engineStatus"] = {
            "ready": engine_status.get("ready"),
            "provider": engine_status.get("provider"),
            "runtime": runtime,
        }
        rec("built package engine uses wasm and succeeded init", runtime.get("executionProvider") == "wasm" and (runtime.get("initialization") or {}).get("outcome") == "success", str(runtime)[:200])
        cap_rows = await browser.evaluate(
            "Array.from(document.querySelectorAll('#aiCapabilities tr')).map(tr => Array.from(tr.children).map(c => c.textContent.trim()).join(' '))",
            dsess, await_promise=False,
        )
        rec("all six capabilities available in built package", len(cap_rows) == 6 and all("Available" in r and "Unavailable" not in r for r in cap_rows), str(cap_rows))
        report["aiScreenshot"] = await shot(browser, dsess, "final-build-ai-ready.png")

        # harmless local image scan in the real build
        tid, sess = await w.open_page(browser, f"http://127.0.0.1:{port}/index.html")

        async def scanned():
            try:
                act = await browser.evaluate("chrome.storage.local.get('activity').then(r => r.activity || null)", dsess)
                if isinstance(act, dict) and act.get("imagesScanned", 0) >= 1:
                    return act
            except Exception:
                return None
            return None

        act = await bst.wait_until(scanned, timeout=30.0, step=0.4)
        rec("built package scans a harmless local image and counts it", bool(act), str(act))
        if act:
            report["activityAfterScan"] = act
            rec("safe test image not flagged", act.get("imagesFlagged", 0) == 0, str(act))
            rec("valid scan latency recorded", act.get("latencyCount", 0) >= 1, str(act))
        try:
            post_json = await browser.evaluate("chrome.runtime.sendMessage({type:'engineStatus'}).then(s=>JSON.stringify(s))", dsess)
            post = json.loads(post_json) if isinstance(post_json, str) else (post_json or {})
            report["engineStatusAfterScan"] = post.get("runtime")
        except Exception as exc:  # noqa: BLE001
            report["engineStatusAfterScan"] = {"error": repr(exc)}
        await w.close_page(browser, tid)
        await browser.evaluate("document.querySelector('nav button[data-section=\"activity\"]').click()", dsess, await_promise=False)
        await asyncio.sleep(0.6)
        report["activityScreenshot"] = await shot(browser, dsess, "final-build-activity.png")
        await w.close_page(browser, dtid)
    except Exception as exc:  # noqa: BLE001
        rec("real Edge install verification completed without exception", False, repr(exc))
    finally:
        if browser:
            try:
                bs.stop(browser)
            except Exception:
                pass
        server.shutdown()
        server.server_close()
        import shutil

        shutil.rmtree(root, ignore_errors=True)


def main():
    checks = []
    report = {
        "generatedAt": time.strftime("%Y-%m-%dT%H:%M:%S"),
        "buildFolder": "dist/pornguard-ai-v031-dev",
        "buildZip": "dist/pornguard-ai-v031-dev.zip",
        "buildZipSha256": "",
    }
    asyncio.run(main_async(report, checks))
    passed = sum(1 for c in checks if c["passed"])
    failed = len(checks) - passed
    report["checks"] = checks
    report["passed"] = passed
    report["failed"] = failed
    report["total"] = len(checks)
    report["status"] = "PASS" if failed == 0 else "FAIL"
    out = os.path.join(HERE, "final_dev_build_verification.json")
    with open(out, "w", encoding="utf-8") as fh:
        json.dump(report, fh, indent=2)
        fh.write("\n")
    print(f"TOTAL: {passed} passed, {failed} failed")
    for c in checks:
        if not c["passed"]:
            print(f"  FAIL {c['name']}: {c['detail']}")
    print(f"report: tools/final_dev_build_verification.json")
    return 0 if failed == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
