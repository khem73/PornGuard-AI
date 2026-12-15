"""Compare v0.13.0 and the current extension timings in the same Edge build.

Run from the guardian folder:

    python tools/browser_perf_test.py
    python tools/browser_perf_test.py --runs 3 --out tools/browser_perf_report.json

Method:
  * v0.13.0 is extracted from the preserved dist zip into a temporary folder.
    The current version is copied from extension/. Both get the same test-only
    selftest page and permission in the throw-away copy only.
  * Each run starts a new Edge process with a new temporary profile, headless,
    the same window size and the same flags as the smoke test.
  * The selftest page draws the same synthetic 640x480 picture with a canvas,
    runs one cold classification (model load + decode + resize + inference),
    then ten warm classifications of the same bytes.
  * Timings come from performance.now() inside the offscreen page around
    classifyImage(). The run order alternates to reduce drift.
  * No network request and no real picture is used.
"""

from __future__ import annotations

import argparse
import asyncio
import hashlib
import json
import os
import shutil
import statistics
import sys
import tempfile
import time
import zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)

import browser_smoke as bs  # noqa: E402

BASE = os.path.dirname(HERE)
ZIP_013 = os.path.join(BASE, "dist", "pornguard-ai-0.13.0.zip")
SELFTEST = os.path.join(BASE, "tools", "browser_selftest.js")


def sha256(path):
    digest = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def prepare_from_dir(source, root, name):
    target = os.path.join(root, name)
    if os.path.exists(target):
        shutil.rmtree(target)
    shutil.copytree(source, target)
    manifest_path = os.path.join(target, "manifest.json")
    with open(manifest_path, encoding="utf-8") as fh:
        manifest = json.load(fh)
    if "declarativeNetRequestFeedback" not in manifest["permissions"]:
        manifest["permissions"].append("declarativeNetRequestFeedback")
    with open(manifest_path, "w", encoding="utf-8") as fh:
        json.dump(manifest, fh, indent=2)
        fh.write("\n")
    shutil.copyfile(SELFTEST, os.path.join(target, "selftest.js"))
    with open(os.path.join(target, "selftest.html"), "w", encoding="utf-8") as fh:
        fh.write(
            "<!doctype html><meta charset=\"utf-8\"><title>selftest</title>"
            "<script type=\"module\" src=\"selftest.js\"></script>\n"
        )
    return target


async def one_run(ext_dir, profile_root, expected_name):
    browser = bs.new_browser(profile_root, ext_dir, True, True)
    try:
        await browser.connect()
        ext_id, _worker, _session = await browser.find_extension(expected_name)
        created = await browser.send("Target.createTarget", {"url": f"chrome-extension://{ext_id}/selftest.html"})
        target = created["targetId"]
        result = {"pending": True}
        attached = None
        for _ in range(240):
            await asyncio.sleep(0.5)
            try:
                if attached is None:
                    attached = await browser.attach(target)
                result = await browser.evaluate(
                    "window.__RESULT ? window.__RESULT : {pending: true}",
                    attached,
                    await_promise=False,
                )
            except Exception as err:  # noqa: BLE001
                if "Cannot find context" not in str(err) and "Session with given id" not in str(err):
                    result = {"error": str(err)[:300]}
            if isinstance(result, dict) and result.get("done"):
                break
        steps = {step["name"]: step for step in result.get("steps", [])}
        failed_steps = [
            {"name": step.get("name"), **{k: v for k, v in step.items() if k not in ("name", "ok")}}
            for step in result.get("steps", [])
            if not step.get("ok")
        ]
        timing_names = (
            "cold run returns a verdict",
            "ten warm runs",
            "wide picture returns a verdict",
            "tall picture returns a verdict",
        )
        timings = result.get("timings") or {}
        timing_ok = (
            all((steps.get(name) or {}).get("ok") for name in timing_names)
            and isinstance(timings.get("cold_ms"), (int, float))
            and isinstance(timings.get("warm_median_ms"), (int, float))
            and isinstance(timings.get("wide_ms"), (int, float))
            and isinstance((steps.get("tall picture returns a verdict") or {}).get("ms"), (int, float))
        )
        return {
            "ok": bool(timing_ok),
            "selftest_ok": bool(result.get("ok")),
            "failed_steps": failed_steps,
            "cold_ms": timings.get("cold_ms"),
            "warm_median_ms": timings.get("warm_median_ms"),
            "warm_max_ms": timings.get("warm_max_ms"),
            "wide_ms": timings.get("wide_ms"),
            "tall_ms": (steps.get("tall picture returns a verdict") or {}).get("ms"),
            "error": result.get("error"),
        }
    finally:
        bs.stop(browser)


def summarize(runs):
    def values(key):
        return [run[key] for run in runs if isinstance(run.get(key), (int, float))]

    def stats(values_list):
        if not values_list:
            return None
        return {
            "min": round(min(values_list), 1),
            "median": round(statistics.median(values_list), 1),
            "max": round(max(values_list), 1),
            "mean": round(statistics.mean(values_list), 1),
        }

    return {
        key: stats(values(key))
        for key in ("cold_ms", "warm_median_ms", "warm_max_ms", "wide_ms", "tall_ms")
    }


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--runs", type=int, default=3)
    parser.add_argument("--out", default=os.path.join(HERE, "browser_perf_report.json"))
    args = parser.parse_args()

    version = bs.subprocess.run([bs.edge_path(), "--version"], capture_output=True, text=True, check=False)
    report = {
        "date": time.strftime("%Y-%m-%d %H:%M:%S"),
        "browser": (version.stdout or "").strip(),
        "os": f"{sys.platform} {os.environ.get('PROCESSOR_IDENTIFIER', '')}".strip(),
        "runs_per_version": args.runs,
        "method": {
            "profile": "new temporary profile and new Edge process for every run, headless",
            "same_flags": "same flags and window size as tools/browser_smoke.py",
            "picture": "synthetic 640x480 canvas picture (gradient and shapes), then 1280x720 and 300x500",
            "timing": "performance.now() inside offscreen.js classifyImage(); cold includes model load + decode + resize + inference",
            "order": "alternating order each run to reduce drift",
            "v0_13_source": "extracted from preserved dist/pornguard-ai-0.13.0.zip into a temporary folder",
            "current_source": "extension/ worktree (model, engine and policy math unchanged from 0.14.0)",
            "network": "DNS mapped to 127.0.0.1; no real site or picture used",
            "gate": "the four timing steps and numeric timings must pass; the selftest's last status check can see queue=1 while the last message answer is still being delivered, so it is recorded but not used as a timing gate",
        },
        "model_sha256": {
            "current": sha256(os.path.join(bs.EXT, "models", "nudenet-320n.onnx")),
        },
        "versions": {},
    }

    root = tempfile.mkdtemp(prefix="pornguard-perf-")
    try:
        extract_013 = os.path.join(root, "zip-013")
        with zipfile.ZipFile(ZIP_013) as zf:
            zf.extractall(extract_013)
        with open(os.path.join(extract_013, "manifest.json"), encoding="utf-8") as fh:
            manifest_013 = json.load(fh)
        with open(os.path.join(bs.EXT, "manifest.json"), encoding="utf-8") as fh:
            manifest_cur = json.load(fh)
        report["model_sha256"]["v0.13.0"] = sha256(os.path.join(extract_013, "models", "nudenet-320n.onnx"))
        versions = [
            ("v0.13.0", prepare_from_dir(extract_013, root, "ext-013"), manifest_013["version"]),
            ("current", prepare_from_dir(bs.EXT, root, "ext-current"), manifest_cur["version"]),
        ]
        report["extension_versions"] = {name: ver for name, _dir, ver in versions}
        expected_name = manifest_cur["name"]
        for label, _dir, _ver in versions:
            report["versions"][label] = {"runs": [], "summary": {}}

        for index in range(args.runs):
            order = versions if index % 2 == 0 else list(reversed(versions))
            for label, ext_dir, _ver in order:
                run_root = os.path.join(root, f"run-{index}-{label.replace('.', '')}")
                os.makedirs(run_root, exist_ok=True)
                print(f"run {index + 1}/{args.runs}: {label} ({report['extension_versions'][label]})", flush=True)
                result = asyncio.run(one_run(ext_dir, run_root, expected_name))
                result["run"] = index + 1
                report["versions"][label]["runs"].append(result)
                print(f"  {result}", flush=True)
                shutil.rmtree(run_root, ignore_errors=True)

        for label in report["versions"]:
            report["versions"][label]["summary"] = summarize(report["versions"][label]["runs"])

        all_ok = all(
            run.get("ok") for label in report["versions"] for run in report["versions"][label]["runs"]
        )
        report["all_runs_ok"] = all_ok
    finally:
        shutil.rmtree(root, ignore_errors=True)

    text = json.dumps(report, indent=2)
    with open(args.out, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(text + "\n")
    print(text)
    print(f"\nreport: {os.path.relpath(args.out, BASE)}")
    return 0 if report.get("all_runs_ok") else 1


if __name__ == "__main__":
    sys.exit(main())
