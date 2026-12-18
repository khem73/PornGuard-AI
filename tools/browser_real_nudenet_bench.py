"""V027 real NudeNet Edge benchmark (five independent runs).

Run from guardian/:

    python tools/browser_real_nudenet_bench.py
    python tools/browser_real_nudenet_bench.py --runs 5 --warm 25

Each run starts a fresh temporary Edge profile with a throw-away copy of the
full extension (real model_nudenet.js, models/nudenet-320n.onnx and ONNX
Runtime Web WASM). Harmless synthetic JPEG/PNG fixtures are used.

Measured per run:
  * cold start to ready (including offscreen document creation + messaging)
  * provider/model load time reported by offscreen warmUp (factory + model
    fetch + ONNX Runtime session creation; excludes offscreen document start)
  * first inference after load
  * warm inference latency (provider ms): median, P95, max
  * total Edge process-tree working set (PowerShell Win32_Process tree sum)
  * JavaScript heap via CDP Runtime.getHeapUsage for offscreen/worker/probe
  * error count and output stability across warm runs

This does not claim incremental model memory from total browser memory.
"""

from __future__ import annotations

import argparse
import asyncio
import base64
import json
import os
import platform
import shutil
import statistics
import subprocess
import sys
import tempfile
import time

HERE = os.path.dirname(os.path.abspath(__file__))
BASE = os.path.dirname(HERE)
EXT = os.path.join(BASE, "extension")
if HERE not in sys.path:
    sys.path.insert(0, HERE)

import browser_smoke as bs  # noqa: E402
import browser_status_test as bst  # noqa: E402
import browser_content_test as bct  # noqa: E402

EXTENSION_NAME = "PornGuard AI - Content Blocker"
SIZES = [(640, 480), (320, 240), (1280, 720), (300, 500), (512, 512), (1024, 768), (200, 150), (800, 600)]

FIXTURES = [bs.synthetic_jpeg(w, h) for w, h in SIZES]
FIXTURE_URLS = ["data:image/jpeg;base64," + base64.b64encode(b).decode("ascii") for b in FIXTURES]


def prepare_copy(root: str) -> str:
    ext_dir = os.path.join(root, "extension")
    shutil.copytree(EXT, ext_dir)
    with open(os.path.join(ext_dir, "probe.html"), "w", encoding="utf-8") as fh:
        fh.write('<!doctype html><meta charset="utf-8"><title>probe</title><body>probe</body>\n')
    return ext_dir


def process_tree_memory(root_pid: int) -> dict:
    script = f"""
$all = Get-CimInstance Win32_Process
$ids = New-Object 'System.Collections.Generic.HashSet[int]'
[void]$ids.Add({int(root_pid)})
$changed = $true
while ($changed) {{
  $changed = $false
  foreach ($p in $all) {{
    if ($ids.Contains([int]$p.ParentProcessId) -and -not $ids.Contains([int]$p.ProcessId)) {{
      [void]$ids.Add([int]$p.ProcessId)
      $changed = $true
    }}
  }}
}}
$sum = 0
$count = 0
foreach ($p in $all) {{
  if ($ids.Contains([int]$p.ProcessId)) {{
    $sum += [int64]$p.WorkingSetSize
    $count += 1
  }}
}}
Write-Output ("{{0}} {{1}}" -f $sum, $count)
"""
    try:
        res = subprocess.run(
            ["powershell.exe", "-NoProfile", "-Command", script],
            capture_output=True,
            text=True,
            timeout=30,
            check=False,
        )
        parts = (res.stdout or "").strip().split()
        if len(parts) >= 2:
            total = int(parts[0])
            count = int(parts[1])
            return {"working_set_bytes": total, "working_set_mb": round(total / (1024 * 1024), 1), "process_count": count}
    except Exception as exc:  # noqa: BLE001
        return {"error": str(exc)[:200]}
    return {"error": (res.stderr or "no output").strip()[:200]}


async def heap_usage(browser, target_url_suffix: str) -> dict:
    for target in await browser.targets():
        if target.get("url", "").endswith(target_url_suffix):
            try:
                session = await browser.attach(target["targetId"])
                await browser.send("Runtime.enable", {}, session)
                usage = await browser.send("Runtime.getHeapUsage", {}, session)
                return {
                    "used_bytes": usage.get("usedSize"),
                    "total_bytes": usage.get("totalSize"),
                    "used_mb": round((usage.get("usedSize") or 0) / (1024 * 1024), 2),
                    "total_mb": round((usage.get("totalSize") or 0) / (1024 * 1024), 2),
                    "embedder_heap_used_mb": round((usage.get("embedderHeapUsedSize") or 0) / (1024 * 1024), 2),
                }
            except Exception as exc:  # noqa: BLE001
                return {"error": str(exc)[:200]}
    return {"error": "target-not-found"}


WARM_JS = r"""
(async (fixtures, count) => {
  const out = { errors: 0, providerMs: [], wallMs: [], signatures: [], verdicts: {} };
  for (let i = 0; i < count; i += 1) {
    const t0 = performance.now();
    let r;
    try {
      r = await chrome.runtime.sendMessage({ type: 'classifyData', dataUrl: fixtures[i % fixtures.length] });
    } catch (err) {
      r = { error: 'send-failed' };
    }
    out.wallMs.push(Math.round((performance.now() - t0) * 10) / 10);
    if (!r || r.error || !['safe', 'explicit', 'suggestive'].includes(r.verdict)) {
      out.errors += 1;
      continue;
    }
    out.providerMs.push(r.ms);
    out.verdicts[r.verdict] = (out.verdicts[r.verdict] || 0) + 1;
    out.signatures.push(`${i % fixtures.length}::${r.verdict}|${r.explicit_score}|${r.suggestive_score}`);
  }
  return out;
})
"""


def percentile(values: list[float], pct: float) -> float:
    ordered = sorted(values)
    if not ordered:
        return 0.0
    rank = max(1, int(round((pct / 100.0) * len(ordered) + 0.4999)))
    return ordered[min(len(ordered), rank) - 1]


async def one_run(run_index: int, root: str, warm_count: int) -> dict:
    ext_dir = prepare_copy(os.path.join(root, f"run-{run_index}"))
    browser_root = os.path.join(root, f"run-{run_index}", "browser")
    os.makedirs(browser_root, exist_ok=True)
    browser = bct.new_browser_direct(browser_root, ext_dir, True)
    try:
        await browser.connect()
        ext_id, _worker, worker_session = await browser.find_extension(EXTENSION_NAME)
        await bst.wait_rule_state(browser, worker_session, "redirect")
        created = await browser.send("Target.createTarget", {"url": f"chrome-extension://{ext_id}/probe.html"})
        probe = await browser.attach(created["targetId"])

        async def loaded():
            try:
                return await browser.evaluate(
                    "Boolean(globalThis.chrome && chrome.runtime && chrome.runtime.sendMessage && location.href.startsWith('chrome-extension://'))",
                    probe,
                    await_promise=False,
                )
            except Exception:  # noqa: BLE001
                return None

        await bst.wait_until(loaded, timeout=15.0, step=0.2)
        await asyncio.sleep(0.3)
        mem_baseline = process_tree_memory(browser.process.pid)

        t0 = time.perf_counter()
        warm = await browser.evaluate("chrome.runtime.sendMessage({ type: 'warmUp' })", probe)
        cold_to_ready_wall_ms = round((time.perf_counter() - t0) * 1000, 1)
        status = await browser.evaluate("chrome.runtime.sendMessage({ type: 'engineStatus' })", probe)

        t1 = time.perf_counter()
        first = await browser.evaluate(
            f"chrome.runtime.sendMessage({json.dumps({'type': 'classifyData', 'dataUrl': FIXTURE_URLS[0]})})",
            probe,
        )
        first_wall_ms = round((time.perf_counter() - t1) * 1000, 1)

        result = await browser.evaluate(f"({WARM_JS})({json.dumps(FIXTURE_URLS)}, {int(warm_count)})", probe)
        provider_ms = [float(x) for x in (result.get("providerMs") or [])]
        wall_ms = [float(x) for x in (result.get("wallMs") or [])]

        await asyncio.sleep(0.4)
        mem_loaded = process_tree_memory(browser.process.pid)
        heaps = {
            "offscreen": await heap_usage(browser, "/offscreen.html"),
            "worker": await heap_usage(browser, "/background.js"),
            "probe": await heap_usage(browser, "/probe.html"),
        }
        signatures = result.get("signatures") or []
        sigs_by_fixture: dict[str, set[str]] = {}
        for sig in signatures:
            idx, _, rest = str(sig).partition("::")
            sigs_by_fixture.setdefault(idx, set()).add(rest)
        stable = bool(sigs_by_fixture) and all(len(v) == 1 for v in sigs_by_fixture.values())
        return {
            "run": run_index,
            "cold_to_ready_wall_ms": cold_to_ready_wall_ms,
            "provider_load_ms": (warm or {}).get("ms"),
            "warmup_ok": bool(warm and warm.get("ready")),
            "status_ready": bool(status and status.get("ready")),
            "first_inference_wall_ms": first_wall_ms,
            "first_inference_provider_ms": (first or {}).get("ms"),
            "first_verdict": (first or {}).get("verdict"),
            "warm_count": len(provider_ms),
            "warm_errors": result.get("errors"),
            "warm_median_ms": round(statistics.median(provider_ms), 1) if provider_ms else None,
            "warm_p95_ms": round(percentile(provider_ms, 95), 1) if provider_ms else None,
            "warm_max_ms": round(max(provider_ms), 1) if provider_ms else None,
            "warm_wall_median_ms": round(statistics.median(wall_ms), 1) if wall_ms else None,
            "warm_wall_max_ms": round(max(wall_ms), 1) if wall_ms else None,
            "verdicts": result.get("verdicts"),
            "fixture_signature_counts": {idx: len(vals) for idx, vals in sigs_by_fixture.items()},
            "stable_outputs": stable,
            "memory_baseline": mem_baseline,
            "memory_loaded": mem_loaded,
            "js_heap": heaps,
        }
    finally:
        try:
            await browser.send("Browser.close")
        except Exception:  # noqa: BLE001
            pass
        try:
            browser.process.wait(timeout=15)
        except Exception:  # noqa: BLE001
            bs.stop(browser)


def summarize(runs: list[dict]) -> dict:
    def col(key):
        return [r[key] for r in runs if isinstance(r.get(key), (int, float))]

    def med(key):
        values = col(key)
        return round(statistics.median(values), 1) if values else None

    def rng(key):
        values = col(key)
        return {"min": min(values), "median": med(key), "max": max(values)} if values else None

    warm_median = med("warm_median_ms")
    warm_p95 = med("warm_p95_ms")
    warm_max = max(col("warm_max_ms")) if col("warm_max_ms") else None
    return {
        "runs": len(runs),
        "cold_to_ready_wall_ms": rng("cold_to_ready_wall_ms"),
        "provider_load_ms": rng("provider_load_ms"),
        "first_inference_wall_ms": rng("first_inference_wall_ms"),
        "first_inference_provider_ms": rng("first_inference_provider_ms"),
        "warm_median_ms": rng("warm_median_ms"),
        "warm_p95_ms": rng("warm_p95_ms"),
        "warm_max_ms": rng("warm_max_ms"),
        "all_warm_errors": sum(r.get("warm_errors") or 0 for r in runs),
        "all_outputs_stable": all(r.get("stable_outputs") for r in runs),
        "offscreen_heap_used_mb": rng("__offscreen_heap"),
        "process_working_set_loaded_mb": [
            (r.get("memory_loaded") or {}).get("working_set_mb") for r in runs
        ],
        "summary_warm_median_ms": warm_median,
        "summary_warm_p95_ms": warm_p95,
        "summary_warm_max_ms": warm_max,
    }


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--runs", type=int, default=5)
    parser.add_argument("--warm", type=int, default=25)
    parser.add_argument("--out", default="")
    args = parser.parse_args()

    version = subprocess.run([bs.edge_path(), "--version"], capture_output=True, text=True, check=False)
    report = {
        "date": time.strftime("%Y-%m-%d %H:%M:%S"),
        "runs_requested": args.runs,
        "warm_inferences_per_run": args.warm,
        "browser": (version.stdout or "").strip(),
        "os": f"{platform.system()} {platform.release()} {platform.machine()}",
        "processor": os.environ.get("PROCESSOR_IDENTIFIER", platform.processor()),
        "method": {
            "provider_load_ms": "offscreen warmUp ms: factory create + local model fetch + ONNX Runtime session create",
            "cold_to_ready_wall_ms": "probe warmUp wall time incl. offscreen document start and messaging",
            "inference_ms": "provider classify ms: decode + resize/preprocess + ONNX run + evidence",
            "memory": "sum WorkingSetSize of Edge process tree from browser PID via Win32_Process",
            "js_heap": "CDP Runtime.getHeapUsage per target session",
            "fixtures": "harmless synthetic JPEG/PNG only",
        },
        "runs": [],
    }
    root = tempfile.mkdtemp(prefix="pornguard-v027-bench-")
    try:
        for i in range(1, args.runs + 1):
            print(f"benchmark run {i}/{args.runs} ...", flush=True)
            run = asyncio.run(one_run(i, root, args.warm))
            report["runs"].append(run)
            print(
                f"  load={run['provider_load_ms']} ms cold_ready={run['cold_to_ready_wall_ms']} ms "
                f"first={run['first_inference_provider_ms']} ms warm_med={run['warm_median_ms']} "
                f"p95={run['warm_p95_ms']} max={run['warm_max_ms']} ms "
                f"mem={run['memory_loaded'].get('working_set_mb')} MB",
                flush=True,
            )
    finally:
        shutil.rmtree(root, ignore_errors=True)

    # flatten offscreen heap for summary
    for run in report["runs"]:
        run["__offscreen_heap"] = ((run.get("js_heap") or {}).get("offscreen") or {}).get("used_mb")
    report["summary"] = summarize(report["runs"])
    out = args.out or os.path.join(BASE, "tools", "v027_benchmark_report.json")
    with open(out, "w", encoding="utf-8") as fh:
        json.dump(report, fh, indent=2)
    print(f"\nwrote {os.path.relpath(out, BASE)}")
    print(json.dumps(report["summary"], indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
