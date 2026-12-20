"""V027 inference timeout and recovery test in real Edge.

Run from guardian/:

    python tools/browser_timeout_recovery_test.py

This uses an isolated temporary extension copy: models/vendor are omitted and
model_nudenet.js is replaced by the deterministic test provider from
tools/browser_provider_pipeline_test.py, extended here with hang/late
scenarios. The production offscreen.js timeout value (INFERENCE_TIMEOUT_MS =
10000) is used unchanged.

Checks:
  * hang request returns inference-timeout near the deadline, never SAFE
  * a request during stalled work returns inference-timeout/provider-stalled
    immediately and does not run a second inference
  * offscreen close/reopen recovers from a hung call
  * late result after timeout is ignored and not cached; provider is retired
    and the next request uses a fresh provider instance
  * safe and fast inference still work

No production file is changed; the injected test provider never ships.
"""

from __future__ import annotations

import argparse
import asyncio
import base64
import json
import os
import platform
import shutil
import subprocess
import sys
import tempfile
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

HERE = os.path.dirname(os.path.abspath(__file__))
BASE = os.path.dirname(HERE)
EXT = os.path.join(BASE, "extension")
if HERE not in sys.path:
    sys.path.insert(0, HERE)

import browser_smoke as bs  # noqa: E402
import browser_status_test as bst  # noqa: E402
import browser_content_test as bct  # noqa: E402
import browser_provider_pipeline_test as bpp  # noqa: E402

EXTENSION_NAME = "PornGuard AI - Content Blocker"
TIMEOUT_MS = 10000
LATE_MS = 12000
CHROME = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
EDGE = r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"

TEST_PROVIDER_SOURCE = bpp.TEST_PROVIDER_SOURCE.replace(
    '    if (scenario === "slow") await sleep(350);',
    '    if (scenario === "slow") await sleep(350);\n'
    '    if (scenario === "hang") await new Promise(() => {});\n'
    '    if (scenario === "late") { await sleep(12000); return build("safe", sensitivity); }',
)
if "scenario === \"hang\"" not in TEST_PROVIDER_SOURCE:
    raise SystemExit("test provider patch failed")


class Handler(BaseHTTPRequestHandler):
    def log_message(self, *_args):
        return

    def do_GET(self):
        path = self.path.split("?", 1)[0]
        self.server.requests.append(path)
        if path == "/img/late.png":
            body, kind = bct.PNG_BYTES + b"PG:late", "image/png"
        elif path == "/page.html":
            body, kind = b"<!doctype html><meta charset=\"utf-8\"><title>timeout fixture</title><body>timeout fixture</body>", "text/html; charset=utf-8"
        else:
            body, kind = bct.PNG_BYTES + b"PG:safe", "image/png"
        self.send_response(200)
        self.send_header("Content-Type", kind)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)


def start_server():
    server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
    server.requests = []
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    return server


def data_url(scenario: str) -> str:
    raw = bct.PNG_BYTES + ("PG:" + scenario).encode("ascii")
    return "data:image/png;base64," + base64.b64encode(raw).decode("ascii")


async def open_probe(browser, ext_id: str):
    created = await browser.send("Target.createTarget", {"url": f"chrome-extension://{ext_id}/probe.html"})
    target_id = created["targetId"]
    session = await browser.attach(target_id)

    async def loaded():
        try:
            return await browser.evaluate(
                "Boolean(globalThis.chrome && chrome.runtime && chrome.runtime.sendMessage && location.href.startsWith('chrome-extension://'))",
                session,
                await_promise=False,
            )
        except Exception:  # noqa: BLE001
            return None

    await bst.wait_until(loaded, timeout=15.0, step=0.2)
    return target_id, session


async def run_checks(report: dict, root: str, headless: bool, browser_choice: str = "edge") -> None:
    exe = CHROME if browser_choice == "chrome" else EDGE
    bs.edge_path = lambda: exe
    report["browser_name"] = "Google Chrome" if browser_choice == "chrome" else "Microsoft Edge"
    report["browser_executable"] = exe
    report["browser_executable_version_output"] = subprocess.run([exe, "--version"], capture_output=True, text=True, check=False).stdout.strip()
    report["operating_system"] = f"{platform.system()} {platform.release()} ({platform.version()}) {platform.machine()}"
    report["test_command"] = " ".join(sys.argv)
    report["started"] = time.strftime("%Y-%m-%d %H:%M:%S %z")
    ext_dir = os.path.join(root, "extension")
    shutil.copytree(EXT, ext_dir, ignore=shutil.ignore_patterns("models", "vendor"))
    with open(os.path.join(ext_dir, "model_nudenet.js"), "w", encoding="utf-8") as fh:
        fh.write(TEST_PROVIDER_SOURCE)
    with open(os.path.join(ext_dir, "probe.html"), "w", encoding="utf-8") as fh:
        fh.write('<!doctype html><meta charset="utf-8"><title>probe</title><body>probe</body>\n')

    server = start_server()
    port = server.server_address[1]
    base_url = f"http://127.0.0.1:{port}"
    browser_root = os.path.join(root, "browser")
    os.makedirs(browser_root, exist_ok=True)
    browser = bct.new_browser_direct(browser_root, ext_dir, headless)
    report["checks"] = []
    checks = report["checks"]

    def check(name: str, ok: bool, detail: str = "") -> None:
        checks.append({"name": name, "ok": bool(ok), "detail": str(detail)[:400]})
        print(f"  {'ok  ' if ok else 'FAIL'} {name}" + (f" -- {str(detail)[:200]}" if detail and not ok else ""), flush=True)

    try:
        await browser.connect()
        ext_id, _worker, worker_session = await browser.find_extension(EXTENSION_NAME)
        await bst.wait_rule_state(browser, worker_session, "redirect")
        await bct.set_settings(
            browser,
            worker_session,
            {"enabled": True, "blockAdult": True, "sensitivity": "medium", "mode": "blur", "revealSuggestive": True, "shorts": False, "allowList": []},
        )
        probe_target, probe = await open_probe(browser, ext_id)

        async def send(message: dict):
            return await browser.evaluate(f"chrome.runtime.sendMessage({json.dumps(message)})", probe)

        warm = await send({"type": "warmUp"})
        check("injected test provider becomes ready", bool(warm and warm.get("ready")), json.dumps(warm))
        safe = await send({"type": "classifyData", "dataUrl": data_url("safe")})
        check("fast inference returns safe before timeout tests", bool(safe and safe.get("verdict") == "safe"), json.dumps(safe)[:300])

        print("v027 timeout: hung inference returns explicit timeout error", flush=True)
        t0 = time.perf_counter()
        hung = await send({"type": "classifyData", "dataUrl": data_url("hang")})
        elapsed = (time.perf_counter() - t0) * 1000
        report["hang"] = {"elapsed_ms": round(elapsed, 1), "response": hung}
        check("hung request returns inference-timeout", bool(isinstance(hung, dict) and hung.get("error") == "inference-timeout" and hung.get("verdict") is None), json.dumps(hung)[:300])
        check("timeout fires near the production deadline", TIMEOUT_MS - 500 <= elapsed <= TIMEOUT_MS + 2500, f"{elapsed:.0f} ms")
        check("timed-out response is never safe/explicit/suggestive", bool(hung and hung.get("verdict") is None), json.dumps(hung)[:300])

        t1 = time.perf_counter()
        stalled = await send({"type": "classifyData", "dataUrl": data_url("safe")})
        elapsed_stalled = (time.perf_counter() - t1) * 1000
        report["stalled"] = {"elapsed_ms": round(elapsed_stalled, 1), "response": stalled}
        check("work during stalled inference is refused immediately", bool(isinstance(stalled, dict) and stalled.get("error") == "inference-timeout" and stalled.get("reason") == "provider-stalled"), json.dumps(stalled)[:300])
        check("stalled refusal is fast", elapsed_stalled < 1500, f"{elapsed_stalled:.0f} ms")

        print("v027 timeout: close/reopen recovers from hung work", flush=True)
        await send({"target": "offscreen", "type": "close"})

        async def offscreen_closed():
            count = await bst.worker_eval(
                browser,
                worker_session,
                "(async () => (await chrome.runtime.getContexts({ contextTypes: ['OFFSCREEN_DOCUMENT'] })).length)()",
            )
            return count == 0

        closed = await bst.wait_until(offscreen_closed, timeout=10.0, step=0.3)
        check("offscreen closes after hung work", bool(closed), str(closed))
        after_close = await send({"type": "classifyData", "dataUrl": data_url("safe")})
        report["after_close"] = after_close
        check("offscreen reopen after hung work returns safe", bool(after_close and after_close.get("verdict") == "safe"), json.dumps(after_close)[:300])

        print("v027 timeout: late result after timeout is ignored", flush=True)
        t2 = time.perf_counter()
        late = await send({"type": "classify", "url": base_url + "/img/late.png"})
        elapsed_late = (time.perf_counter() - t2) * 1000
        report["late"] = {"elapsed_ms": round(elapsed_late, 1), "response": late}
        check("late URL request returns inference-timeout", bool(isinstance(late, dict) and late.get("error") == "inference-timeout" and late.get("verdict") is None), json.dumps(late)[:300])
        check("late request times out near the deadline", TIMEOUT_MS - 500 <= elapsed_late <= TIMEOUT_MS + 3000, f"{elapsed_late:.0f} ms")

        # Wait for the 12 s provider call to settle after the 10 s deadline.
        await asyncio.sleep((LATE_MS - TIMEOUT_MS) / 1000.0 + 1.5)
        cached = await send({"type": "cachedVerdicts", "urls": [base_url + "/img/late.png"], "sensitivity": "medium"})
        report["late_cached"] = cached
        check("late result wrote no cache entry", bool(isinstance(cached, dict) and not (cached.get("verdicts") or {})), json.dumps(cached)[:300])
        after_late = await send({"type": "classifyData", "dataUrl": data_url("safe")})
        report["after_late"] = after_late
        init_count = (((after_late or {}).get("evidence") or {}).get("provenance") or {}).get("initCount")
        check("request after late result returns safe", bool(after_late and after_late.get("verdict") == "safe"), json.dumps(after_late)[:300])
        check("late result retired the provider and reloaded a fresh instance", isinstance(init_count, int) and init_count >= 2, str(init_count))

        report["pipeline"] = {
            "provider": "deterministic test provider injected in temporary copy only",
            "offscreen_timeout": "production INFERENCE_TIMEOUT_MS=10000",
            "background_listener": "real",
            "offscreen_runtime": "real",
            "evidence_policy": "real",
            "fixtures": "harmless synthetic PNG marker bytes",
            "browser": f"real {report.get('browser_name')} with temporary profile",
        }
        try:
            await browser.send("Target.closeTarget", {"targetId": probe_target})
        except Exception:  # noqa: BLE001
            pass
    finally:
        try:
            await browser.send("Browser.close")
        except Exception:  # noqa: BLE001
            pass
        try:
            browser.process.wait(timeout=15)
        except Exception:  # noqa: BLE001
            bs.stop(browser)
        server.shutdown()
        server.server_close()


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", default="")
    parser.add_argument("--out-dir", default="")
    parser.add_argument("--browser", choices=["edge", "chrome"], default="edge")
    parser.add_argument("--headful", action="store_true")
    parser.add_argument("--keep", action="store_true")
    args = parser.parse_args()
    report = {"extension_name": EXTENSION_NAME, "tests": "v027_browser_timeout_recovery", "checks": []}
    root = args.out_dir or tempfile.mkdtemp(prefix="pornguard-v027-timeout-")
    try:
        asyncio.run(run_checks(report, root, not args.headful, args.browser))
    finally:
        failed_early = [c["name"] for c in report["checks"] if not c["ok"]]
        report["passed"] = len(report["checks"]) - len(failed_early)
        report["failed"] = len(failed_early)
        report["skipped"] = 0
        report["finished"] = time.strftime("%Y-%m-%d %H:%M:%S %z")
        report["overall_result"] = "PASS" if not failed_early else "FAIL"
        out = args.out or os.path.join(BASE, "tools", "browser_timeout_recovery_report.json")
        with open(out, "w", encoding="utf-8") as fh:
            json.dump(report, fh, indent=2)
        print(f"\n{report['passed']} passed, {report['failed']} failed")
        if not args.keep and not args.out_dir:
            shutil.rmtree(root, ignore_errors=True)
    failed = [c["name"] for c in report["checks"] if not c["ok"]]
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
