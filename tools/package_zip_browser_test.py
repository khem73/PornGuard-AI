#!/usr/bin/env python3
"""Load and exercise an exact packaged PornGuard AI ZIP in a fresh browser profile."""

import argparse
import asyncio
import base64
import hashlib
import json
import os
import shutil
import struct
import sys
import tempfile
import time
import zipfile
import zlib

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import browser_smoke as bs

ROOT = os.path.dirname(HERE)


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def make_png(width=64, height=64, rgb=(120, 80, 60)):
    raw = b"".join(b"\x00" + bytes(rgb) * width for _ in range(height))

    def chunk(tag, data):
        return struct.pack(">I", len(data)) + tag + data + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)

    return (
        b"\x89PNG\r\n\x1a\n"
        + chunk(b"IHDR", struct.pack(">IIBBBBB", width, height, 8, 2, 0, 0, 0))
        + chunk(b"IDAT", zlib.compress(raw))
        + chunk(b"IEND", b"")
    )


def extract_zip(zip_path, dest):
    if os.path.exists(dest):
        shutil.rmtree(dest)
    os.makedirs(dest)
    with zipfile.ZipFile(zip_path) as zf:
        zf.extractall(dest)
    return dest


async def read_text_page(browser, url, script, timeout=20.0):
    created = await browser.send("Target.createTarget", {"url": url})
    target_id = created["targetId"]
    session = await browser.attach(target_id)
    try:
        async def ready():
            try:
                return await browser.evaluate(script, session)
            except Exception:
                return None

        deadline = time.time() + timeout
        last = None
        while time.time() < deadline:
            last = await ready()
            if last is not None:
                break
            await asyncio.sleep(0.3)
        return last
    finally:
        try:
            await browser.send("Target.closeTarget", {"targetId": target_id})
        except Exception:
            pass


POPUP_SCRIPT = "(() => { const t=document.getElementById('statusText'); return t ? t.textContent : null; })()"
OPTIONS_SCRIPT = "(() => { const t=document.getElementById('stateText'); return t ? t.textContent : null; })()"
ONBOARDING_SCRIPT = "(() => document.title || document.body.innerText.slice(0,200))()"
DASHBOARD_SCRIPT = "(() => document.title || document.body.innerText.slice(0,200))()"


async def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--zip", required=True)
    parser.add_argument("--browser", choices=sorted(bs.BROWSER_PATHS), default="edge")
    parser.add_argument("--out", required=True)
    args = parser.parse_args()

    bs.set_browser(args.browser)
    zip_path = os.path.abspath(args.zip)
    zip_sha = sha256_file(zip_path)

    extract_root = tempfile.mkdtemp(prefix="pornguard-zip-test-")
    ext_dir = os.path.join(extract_root, "extension")
    os.makedirs(ext_dir, exist_ok=True)
    # ZIPs store files at root, not under extension/.
    extract_zip(zip_path, ext_dir)

    report = {
        "date": time.strftime("%Y-%m-%d %H:%M:%S"),
        "browser": "",
        "zip": os.path.basename(zip_path),
        "zip_sha256": zip_sha,
        "manifest_at_root": os.path.isfile(os.path.join(ext_dir, "manifest.json")),
        "distribution_status": None,
        "model_sha256": None,
        "checks": [],
        "console_errors": [],
        "results": {},
    }

    # distribution status
    status_path = os.path.join(ext_dir, "DISTRIBUTION_STATUS.json")
    if os.path.isfile(status_path):
        with open(status_path, encoding="utf-8") as fh:
            report["distribution_status"] = json.load(fh)

    manifest_path = os.path.join(ext_dir, "manifest.json")
    with open(manifest_path, encoding="utf-8") as fh:
        manifest = json.load(fh)
    report["extension_name"] = manifest.get("name")
    report["extension_version"] = manifest.get("version")

    model_path = os.path.join(ext_dir, "models", "notsosafety-nano.onnx")
    if os.path.isfile(model_path):
        report["model_sha256"] = sha256_file(model_path)

    version = bs.subprocess.run([bs.browser_path(), "--version"], capture_output=True, text=True, check=False)
    report["browser"] = (version.stdout or "").strip()
    report["os"] = f"{sys.platform} {os.environ.get('PROCESSOR_IDENTIFIER', '')}".strip()

    profile_root = os.path.join(extract_root, "profile")
    os.makedirs(profile_root, exist_ok=True)
    browser = bs.new_browser(profile_root, ext_dir, False, True)
    try:
        await browser.connect()
        ext_id, worker, session = await browser.find_extension(report["extension_name"])
        report["extension_id"] = ext_id

        # UI surfaces
        popup_url = f"chrome-extension://{ext_id}/popup.html"
        options_url = f"chrome-extension://{ext_id}/options.html"
        onboarding_url = f"chrome-extension://{ext_id}/onboarding.html"
        dashboard_url = f"chrome-extension://{ext_id}/dashboard.html"
        report["results"]["popup"] = await read_text_page(browser, popup_url, POPUP_SCRIPT)
        report["results"]["options"] = await read_text_page(browser, options_url, OPTIONS_SCRIPT)
        report["results"]["onboarding"] = await read_text_page(browser, onboarding_url, ONBOARDING_SCRIPT)
        report["results"]["dashboard"] = await read_text_page(browser, dashboard_url, DASHBOARD_SCRIPT)

        # Warm up and classify a harmless synthetic image.
        png = make_png()
        data_url = "data:image/png;base64," + base64.b64encode(png).decode("ascii")
        classify_result = None
        try:
            classify_result = await browser.evaluate(
                f'chrome.runtime.sendMessage({json.dumps({"type":"classifyData","dataUrl":data_url})})',
                (await browser.attach((await browser.send("Target.createTarget", {"url": popup_url}))["targetId"])) if False else session,
            )
        except Exception as exc:
            classify_result = {"error": str(exc)}
        # The above evaluate target may be wrong; retry via popup page message.
        try:
            created = await browser.send("Target.createTarget", {"url": popup_url})
            tid = created["targetId"]
            psession = await browser.attach(tid)
            await asyncio.sleep(1)
            classify_result = await browser.evaluate(
                f'chrome.runtime.sendMessage({json.dumps({"type":"classifyData","dataUrl":data_url})})',
                psession,
            )
            await browser.send("Target.closeTarget", {"targetId": tid})
        except Exception as exc:
            classify_result = {"error": str(exc)}
        report["results"]["classify_synthetic"] = classify_result

        # Malformed input.
        malformed_result = None
        try:
            created = await browser.send("Target.createTarget", {"url": popup_url})
            tid = created["targetId"]
            psession = await browser.attach(tid)
            await asyncio.sleep(1)
            malformed_result = await browser.evaluate(
                'chrome.runtime.sendMessage({type:"classifyData",dataUrl:"data:image/png;base64,not-base64!!!"})',
                psession,
            )
            await browser.send("Target.closeTarget", {"targetId": tid})
        except Exception as exc:
            malformed_result = {"error": str(exc)}
        report["results"]["classify_malformed"] = malformed_result

        # Engine status.
        engine_status_result = None
        try:
            created = await browser.send("Target.createTarget", {"url": popup_url})
            tid = created["targetId"]
            psession = await browser.attach(tid)
            await asyncio.sleep(1)
            engine_status_result = await browser.evaluate('chrome.runtime.sendMessage({type:"engineStatus"})', psession)
            await browser.send("Target.closeTarget", {"targetId": tid})
        except Exception as exc:
            engine_status_result = {"error": str(exc)}
        report["results"]["engine_status"] = engine_status_result

        # Deeper inference: classify three distinct harmless synthetic images.
        multi_results = []
        for rgb in ((120, 80, 60), (30, 120, 200), (200, 200, 200)):
            png = make_png(rgb=rgb)
            du = "data:image/png;base64," + base64.b64encode(png).decode("ascii")
            r = None
            try:
                created = await browser.send("Target.createTarget", {"url": popup_url})
                tid = created["targetId"]
                psession = await browser.attach(tid)
                await asyncio.sleep(1)
                r = await browser.evaluate(
                    f'chrome.runtime.sendMessage({json.dumps({"type":"classifyData","dataUrl":du})})',
                    psession,
                )
                await browser.send("Target.closeTarget", {"targetId": tid})
            except Exception as exc:
                r = {"error": str(exc)}
            multi_results.append({"rgb": rgb, "result": r})
        report["results"]["classify_multi"] = multi_results

        # Model-unavailable behaviour for model-free package: warmUp should report model-free.
        try:
            created = await browser.send("Target.createTarget", {"url": popup_url})
            tid = created["targetId"]
            psession = await browser.attach(tid)
            await asyncio.sleep(1)
            warmup_result = await browser.evaluate('chrome.runtime.sendMessage({type:"warmUp"})', psession)
            report["results"]["warmup"] = warmup_result
            await browser.send("Target.closeTarget", {"targetId": tid})
        except Exception as exc:
            report["results"]["warmup"] = {"error": str(exc)}

    finally:
        bs.stop(browser)
        shutil.rmtree(extract_root, ignore_errors=True)

    # checks
    checks = []
    def check(name, ok, detail=""):
        checks.append({"name": name, "ok": bool(ok), "detail": detail})

    check("manifest at package root", report["manifest_at_root"])
    check("distribution status review candidate", (report["distribution_status"] or {}).get("status") == "REVIEW_CANDIDATE_ONLY")
    check("public distribution not authorized", (report["distribution_status"] or {}).get("public_distribution_authorized") is False)
    check("extension loaded", "extension_id" in report)
    check("popup available", report["results"].get("popup") is not None)
    check("options available", report["results"].get("options") is not None)
    check("onboarding available", report["results"].get("onboarding") is not None)
    check("dashboard available", report["results"].get("dashboard") is not None)
    malformed = report["results"].get("classify_malformed")
    check("malformed input not treated as safe", not (isinstance(malformed, dict) and malformed.get("verdict") == "safe" and not malformed.get("error")))

    model_backed = report.get("model_sha256") is not None
    warmup = report["results"].get("warmup")
    engine_status = report["results"].get("engine_status")
    synthetic = report["results"].get("classify_synthetic")
    multi = report["results"].get("classify_multi") or []

    if model_backed:
        check("warmup ready for model-backed package", isinstance(warmup, dict) and warmup.get("ready") is True and not warmup.get("error"))
        check("engine status ready for model-backed package", isinstance(engine_status, dict) and engine_status.get("ready") is True and engine_status.get("modelFree") is False)
        check("synthetic classification returns verdict", isinstance(synthetic, dict) and "verdict" in synthetic and not synthetic.get("error"))
        check("all deeper synthetic classifications return verdicts", len(multi) == 3 and all(isinstance(x.get("result"), dict) and "verdict" in x["result"] and not x["result"].get("error") for x in multi))
    else:
        check("warmup reports model-free package", isinstance(warmup, dict) and warmup.get("modelFree") is True)
        check("engine status reports model-free package", isinstance(engine_status, dict) and engine_status.get("modelFree") is True)
        check("synthetic classification reports model-free", isinstance(synthetic, dict) and synthetic.get("modelFree") is True)
        check("all deeper synthetic classifications report model-free", len(multi) == 3 and all(isinstance(x.get("result"), dict) and x["result"].get("modelFree") is True for x in multi))

    report["checks"] = checks

    text = json.dumps(report, indent=2)
    with open(args.out, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(text + "\n")
    print(json.dumps({"zip": report["zip"], "passed": sum(c["ok"] for c in checks), "total": len(checks)}, indent=2))
    return 0 if all(c["ok"] for c in checks) else 1


if __name__ == "__main__":
    raise SystemExit(asyncio.run(main()))

