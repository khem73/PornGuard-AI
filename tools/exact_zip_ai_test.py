"""Exact-ZIP real AI inference test for PornGuard AI.

Loads the unmodified extracted extension into Microsoft Edge and exercises
real ONNX inference. Does NOT modify the extracted files.

Run:
    python tools/exact_zip_ai_test.py --zip dist/pornguard-ai-0.14.2-model-backed.zip
"""
import argparse
import asyncio
import base64
import hashlib
import json
import os
import shutil
import subprocess
import sys
import tempfile
import time
import zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
BASE = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import browser_smoke as bs

EXPECTED_ZIP_SHA = "8428da501b14833b3451e7a1f41b3dda7e0981c08ee86674cd893a916afe05e7"
EXPECTED_MODEL_SHA = "286184983a33cbb99c53ca920f6a1d08d28bda6ede994fcd7ce5827993912675"
EXPECTED_MODEL_SIZE = 19870256


def sha256_file(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def make_png_b64(w=64, h=64, color=(120, 120, 120)):
    # Minimal valid PNG via zlib (no PIL dependency needed for the payload).
    import struct, zlib
    raw = b"".join(b"\x00" + bytes(color) * w for _ in range(h))

    def chunk(tag, data):
        return struct.pack(">I", len(data)) + tag + data + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)

    png = (b"\x89PNG\r\n\x1a\n"
           + chunk(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0))
           + chunk(b"IDAT", zlib.compress(raw))
           + chunk(b"IEND", b""))
    return base64.b64encode(png).decode()


async def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--zip", default=os.path.join(BASE, "dist", "pornguard-ai-0.14.2-model-backed.zip"))
    ap.add_argument("--out", default=os.path.join(HERE, "exact_zip_ai_test_report.json"))
    ap.add_argument("--browser", default="edge", choices=["edge","chrome"])
    ap.add_argument("--expected-zip-sha", default=EXPECTED_ZIP_SHA, help="expected SHA-256 of the exact ZIP under test")
    args = ap.parse_args()

    report = {"steps": [], "errors": []}
    def step(name, ok, detail=""):
        report["steps"].append({"name": name, "ok": bool(ok), "detail": str(detail)})
        print(f"{'PASS' if ok else 'FAIL'} {name}" + (f"  ({detail})" if detail else ""))

    # 1. Verify ZIP hash
    zip_sha = sha256_file(args.zip)
    step("zip sha256 matches expected", zip_sha == args.expected_zip_sha, zip_sha)

    # 2. Extract to fresh dir
    root = tempfile.mkdtemp(prefix="exactzip-")
    ext_dir = os.path.join(root, "extension")
    with zipfile.ZipFile(args.zip) as zf:
        zf.extractall(ext_dir)
    step("extracted zip", os.path.isdir(ext_dir), ext_dir)

    # 3. Verify model inside
    model_path = os.path.join(ext_dir, "models", "notsosafety-nano.onnx")
    step("model file exists", os.path.exists(model_path), model_path)
    model_sha = sha256_file(model_path) if os.path.exists(model_path) else None
    step("model sha256 matches", model_sha == EXPECTED_MODEL_SHA, model_sha)
    model_size = os.path.getsize(model_path) if os.path.exists(model_path) else 0
    step("model size matches", model_size == EXPECTED_MODEL_SIZE, str(model_size))

    # 4. Launch Edge with extracted extension
    os.makedirs(os.path.join(root, "profile"), exist_ok=True)
    bs.set_browser(args.browser)
    browser = bs.new_browser(root, ext_dir, True, False)
    await browser.connect(wait=90)
    ext_id, target, session = await browser.find_extension("PornGuard AI - Content Blocker", timeout=120)
    step("extension loaded", bool(ext_id), ext_id)

    # Open an extension page so sendMessage has a receiving context
    created = await browser.send("Target.createTarget", {"url": f"chrome-extension://{ext_id}/options.html"})
    page_tab = created["targetId"]
    page_session = None
    for _ in range(60):
        await asyncio.sleep(0.5)
        try:
            if page_session is None:
                page_session = await browser.attach(page_tab)
            val = await browser.evaluate("typeof chrome !== 'undefined' && !!chrome.runtime", page_session, await_promise=False)
            if val:
                break
        except Exception:
            page_session = None
    step("extension page opened", page_session is not None, str(page_session))

    # 5. Warm up
    warm_obj = None
    for attempt in range(5):
        await asyncio.sleep(4)
        try:
            warm = await browser.evaluate(
                'chrome.runtime.sendMessage({type:"warmUp"}).then(r=>JSON.stringify(r)).catch(e=>JSON.stringify({error:String(e)}))',
                page_session, await_promise=True)
            warm_obj = json.loads(warm) if isinstance(warm, str) else warm
            if isinstance(warm_obj, dict) and not warm_obj.get("error"):
                break
        except Exception as e:
            warm_obj = {"error": str(e)}
    step("warmUp succeeded", isinstance(warm_obj, dict) and not warm_obj.get("error"),
         json.dumps(warm_obj)[:300] if warm_obj else "")

    # 6. Engine status
    try:
        status_raw = await browser.evaluate(
            'chrome.runtime.sendMessage({type:"engineStatus"}).then(r=>JSON.stringify(r)).catch(e=>JSON.stringify({error:String(e)}))',
            page_session, await_promise=True)
        status = json.loads(status_raw) if isinstance(status_raw, str) else status_raw
        step("engine ready", bool(status and status.get("ready")), json.dumps(status)[:300])
        step("execution provider wasm", str(status.get("executionProvider", status.get("configuredExecutionProvider", ""))).lower() == "wasm",
             str(status.get("executionProvider", status.get("configuredExecutionProvider"))))
        step("modelFree false", status.get("modelFree") is False, str(status.get("modelFree")))
    except Exception as e:
        step("engine ready", False, str(e))
        status = None

    # 7. Classify a synthetic image
    png_b64 = make_png_b64()
    data_url = "data:image/png;base64," + png_b64
    try:
        await asyncio.sleep(2)
        cls_raw = await browser.evaluate(
            f'chrome.runtime.sendMessage({{type:"classifyData", dataUrl:{json.dumps(data_url)}, mediaKind:"image"}}).then(r=>JSON.stringify(r)).catch(e=>JSON.stringify({{error:String(e)}}))',
            page_session, await_promise=True)
        print("RAW CLASSIFY:", str(cls_raw)[:500])
        cls = json.loads(cls_raw) if isinstance(cls_raw, str) else cls_raw
        ev = cls.get("evidence", {}) if isinstance(cls, dict) else {}
        classes = ev.get("classes", []) if isinstance(ev, dict) else []
        scores = [c.get("score") for c in classes] if isinstance(classes, list) else []
        has_scores = len(scores) == 4 and all(isinstance(s, (int, float)) for s in scores)
        finite = has_scores and all(s == s and 0 <= s <= 1 for s in scores)
        step("classifyData returned 4 scores", has_scores, str(scores))
        step("scores finite in [0,1]", finite, "")
        step("no invented safe on failure", not (isinstance(cls, dict) and cls.get("error") and cls.get("verdict") == "safe"),
             str(cls.get("error") if isinstance(cls, dict) else ""))
        # Latency is recorded internally by the background (performance.now()-started passed to noteClassify).
        # Verify via activityStatus that inferenceCompleted and latency were recorded.
        try:
            act_raw = await browser.evaluate(
                'chrome.storage.local.get("activity").then(r=>JSON.stringify(r)).catch(e=>JSON.stringify({error:String(e)}))',
                page_session, await_promise=True)
            act = json.loads(act_raw) if isinstance(act_raw, str) else act_raw
            a = act.get("activity", {}) if isinstance(act, dict) else {}
            scanned = a.get("imagesScanned") if isinstance(a, dict) else None
            count = a.get("latencyCount") if isinstance(a, dict) else None
            total_ms = a.get("latencyTotalMs") if isinstance(a, dict) else None
            step("latency recorded", isinstance(scanned, int) and scanned >= 1 and isinstance(count, int) and count >= 1 and isinstance(total_ms, (int, float)) and total_ms > 0,
                 "imagesScanned=%s latencyCount=%s latencyTotalMs=%s" % (scanned, count, total_ms))
        except Exception as e:
            step("latency recorded", False, str(e))
        # also check verdict is a valid verdict
        step("verdict is valid", isinstance(cls, dict) and cls.get("verdict") in ("safe","explicit","suggestive","uncertain"), str(cls.get("verdict") if isinstance(cls, dict) else ""))
    except Exception as e:
        step("classifyData returned 4 scores", False, str(e))
        cls = None

    # 8. Corrupt image does not become safe
    try:
        corrupt_raw = await browser.evaluate(
            'chrome.runtime.sendMessage({type:"classifyData", dataUrl:"data:image/png;base64,AAAA", mediaKind:"image"}).then(r=>JSON.stringify(r)).catch(e=>JSON.stringify({error:String(e)}))',
            page_session, await_promise=True)
        corrupt = json.loads(corrupt_raw) if isinstance(corrupt_raw, str) else corrupt_raw
        step("corrupt image not safe", not (isinstance(corrupt, dict) and corrupt.get("verdict") == "safe"),
             str(corrupt)[:200])
    except Exception as e:
        step("corrupt image not safe", False, str(e))

    # cleanup
    bs.stop(browser)

    # summary
    passed = sum(1 for s in report["steps"] if s["ok"])
    total = len(report["steps"])
    report["summary"] = {"passed": passed, "total": total, "all_pass": passed == total}
    report["zip_sha256"] = zip_sha
    report["model_sha256"] = model_sha
    report["browser"] = args.browser
    report["expected_zip_sha256"] = args.expected_zip_sha
    with open(args.out, "w", encoding="utf-8") as f:
        json.dump(report, f, indent=2)
    print(f"\nTOTAL: {passed}/{total} passed")
    print(f"Report: {args.out}")


if __name__ == "__main__":
    asyncio.run(main())
