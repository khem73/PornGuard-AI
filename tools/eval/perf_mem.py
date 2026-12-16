"""M4: speed and memory against the frozen v0.14.1 baseline.

Compares the current extension worktree with the v0.14.1 package extracted
from dist/pornguard-ai-0.14.1.zip, in the same Edge build on the same machine.
Each run gets a new Edge process and a new temporary profile. Runs are
alternated to reduce drift. Three runs are the minimum.

Measures:
  * cold start (model load + decode + resize + inference)
  * warm median and warm maximum (10 warm classifications)
  * wide 1280x720 and tall 300x500 times
  * peak working set of the Edge process tree (sum of per-process peaks)
  * JS heap if performance.memory is available
  * one 500-scan stability run on the current extension

Gate: no median may be worse by more than 20% than v0.14.1.

    python tools/eval/perf_mem.py --runs 3
"""

from __future__ import annotations

import argparse
import asyncio
import ctypes
import ctypes.wintypes as wt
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
TOOLS = os.path.dirname(HERE)
BASE = os.path.dirname(TOOLS)
for path in (HERE, TOOLS, BASE):
    if path not in sys.path:
        sys.path.insert(0, path)

import browser_smoke as bs  # noqa: E402

BASELINE_ZIP = os.path.join(BASE, "dist", "pornguard-ai-0.14.1.zip")
CURRENT_DIR = os.path.join(BASE, "extension")
PERF_PROBE_JS = os.path.join(HERE, "perf_probe.js")
PERF_PROBE_HTML = (
    "<!doctype html><meta charset=\"utf-8\"><title>perf probe</title>"
    "<script type=\"module\" src=\"perf_probe.js\"></script>\n"
)
TOLERANCE = 1.20
MAX_SCAN_GROWTH_MB = 10.0
METRICS = ("cold_ms", "warm_median_ms", "warm_max_ms", "wide_ms", "tall_ms", "peak_memory_mb")


def sha256_file(path: str) -> str:
    digest = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def prepare_extension(source_dir: str, root: str, name: str) -> str:
    target = os.path.join(root, name)
    shutil.copytree(source_dir, target)
    shutil.copyfile(PERF_PROBE_JS, os.path.join(target, "perf_probe.js"))
    with open(os.path.join(target, "perf_probe.html"), "w", encoding="utf-8") as fh:
        fh.write(PERF_PROBE_HTML)
    return target


class _PROCESSENTRY32W(ctypes.Structure):
    _fields_ = [
        ("dwSize", wt.DWORD),
        ("cntUsage", wt.DWORD),
        ("th32ProcessID", wt.DWORD),
        ("th32DefaultHeapID", ctypes.c_size_t),
        ("th32ModuleID", wt.DWORD),
        ("cntThreads", wt.DWORD),
        ("th32ParentProcessID", wt.DWORD),
        ("pcPriClassBase", ctypes.c_long),
        ("dwFlags", wt.DWORD),
        ("szExeFile", wt.WCHAR * 260),
    ]


class _PROCESS_MEMORY_COUNTERS_EX(ctypes.Structure):
    _fields_ = [
        ("cb", wt.DWORD),
        ("PageFaultCount", wt.DWORD),
        ("PeakWorkingSetSize", ctypes.c_size_t),
        ("WorkingSetSize", ctypes.c_size_t),
        ("QuotaPeakPagedPoolUsage", ctypes.c_size_t),
        ("QuotaPagedPoolUsage", ctypes.c_size_t),
        ("QuotaPeakNonPagedPoolUsage", ctypes.c_size_t),
        ("QuotaNonPagedPoolUsage", ctypes.c_size_t),
        ("PagefileUsage", ctypes.c_size_t),
        ("PeakPagefileUsage", ctypes.c_size_t),
        ("PrivateUsage", ctypes.c_size_t),
    ]


def process_tree_memory(root_pid: int) -> dict:
    """Sum working set and per-process peak working set for the Edge tree."""
    if os.name != "nt":
        return {"status": "NOT MEASURED", "reason": "only measured on Windows"}
    try:
        kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)
        psapi = ctypes.WinDLL("psapi", use_last_error=True)
        kernel32.CreateToolhelp32Snapshot.restype = wt.HANDLE
        kernel32.OpenProcess.restype = wt.HANDLE
        kernel32.CloseHandle.argtypes = [wt.HANDLE]
        psapi.GetProcessMemoryInfo.argtypes = [
            wt.HANDLE,
            ctypes.POINTER(_PROCESS_MEMORY_COUNTERS_EX),
            wt.DWORD,
        ]
        psapi.GetProcessMemoryInfo.restype = wt.BOOL
        kernel32.Process32FirstW.argtypes = [wt.HANDLE, ctypes.POINTER(_PROCESSENTRY32W)]
        kernel32.Process32NextW.argtypes = [wt.HANDLE, ctypes.POINTER(_PROCESSENTRY32W)]

        snapshot = kernel32.CreateToolhelp32Snapshot(0x2, 0)
        if snapshot == wt.HANDLE(-1).value or not snapshot:
            return {"status": "NOT MEASURED", "reason": "process snapshot failed"}
        table = []
        entry = _PROCESSENTRY32W()
        entry.dwSize = ctypes.sizeof(_PROCESSENTRY32W)
        ok = kernel32.Process32FirstW(snapshot, ctypes.byref(entry))
        while ok:
            table.append((int(entry.th32ProcessID), int(entry.th32ParentProcessID), str(entry.szExeFile)))
            ok = kernel32.Process32NextW(snapshot, ctypes.byref(entry))
        kernel32.CloseHandle(snapshot)

        children: dict[int, list[int]] = {}
        exe_by_pid: dict[int, str] = {}
        for pid, ppid, exe in table:
            children.setdefault(ppid, []).append(pid)
            exe_by_pid[pid] = exe.lower()
        seen = set()
        stack = [root_pid]
        while stack:
            pid = stack.pop()
            if pid in seen:
                continue
            seen.add(pid)
            stack.extend(children.get(pid, []))

        working = 0
        peak = 0
        counted = 0
        for pid in seen:
            if not exe_by_pid.get(pid, "").startswith("msedge"):
                continue
            handle = kernel32.OpenProcess(0x0400 | 0x0010, False, pid)
            if not handle:
                continue
            try:
                counters = _PROCESS_MEMORY_COUNTERS_EX()
                counters.cb = ctypes.sizeof(_PROCESS_MEMORY_COUNTERS_EX)
                if psapi.GetProcessMemoryInfo(handle, ctypes.byref(counters), counters.cb):
                    working += int(counters.WorkingSetSize)
                    peak += int(counters.PeakWorkingSetSize)
                    counted += 1
            finally:
                kernel32.CloseHandle(handle)
        return {
            "status": "MEASURED",
            "processes": counted,
            "working_set_mb": round(working / (1024 * 1024), 1),
            "peak_working_set_mb": round(peak / (1024 * 1024), 1),
            "method": "sum of per-process PeakWorkingSetSize in the Edge process tree (browser PID descendants)",
        }
    except Exception as exc:  # noqa: BLE001
        return {"status": "NOT MEASURED", "reason": str(exc)[:160]}


async def open_probe_page(browser, expected_name: str):
    await browser.connect()
    ext_id, _worker, _session = await browser.find_extension(expected_name)
    created = await browser.send(
        "Target.createTarget", {"url": f"chrome-extension://{ext_id}/perf_probe.html"}
    )
    target = created["targetId"]
    session = await browser.attach(target)
    ready = False
    for _ in range(160):
        await asyncio.sleep(0.25)
        try:
            ready = bool(
                await browser.evaluate(
                    "typeof window.__run500 === 'function'", session, await_promise=False
                )
            )
        except Exception:  # noqa: BLE001
            ready = False
        if ready:
            break
    if not ready:
        raise RuntimeError("perf probe page did not load")
    return session


async def one_base_run(ext_dir: str, profile_root: str, expected_name: str) -> dict:
    browser = bs.new_browser(profile_root, ext_dir, True, True)
    try:
        session = await open_probe_page(browser, expected_name)
        result = {"done": False}
        for _ in range(240):
            await asyncio.sleep(0.5)
            result = await browser.evaluate(
                "window.__RESULT ? window.__RESULT : {done: false}", session, await_promise=False
            )
            if isinstance(result, dict) and result.get("done"):
                break
        memory = process_tree_memory(browser.process.pid)
        timings = result.get("timings") or {}
        ok = (
            bool(result.get("done"))
            and not result.get("error")
            and all(isinstance(timings.get(k), (int, float)) for k in ("cold_ms", "warm_median_ms", "warm_max_ms", "wide_ms", "tall_ms"))
        )
        return {
            "ok": ok,
            "error": result.get("error"),
            "timings": timings,
            "verdicts": result.get("verdicts"),
            "js_heap_used_mb": round(result["heap_used"] / (1024 * 1024), 2)
            if isinstance(result.get("heap_used"), (int, float))
            else None,
            "peak_memory_mb": memory.get("peak_working_set_mb"),
            "working_set_mb": memory.get("working_set_mb"),
            "memory_processes": memory.get("processes"),
            "memory_status": memory.get("status"),
        }
    finally:
        bs.stop(browser)


async def one_500_run(ext_dir: str, profile_root: str, expected_name: str) -> dict:
    browser = bs.new_browser(profile_root, ext_dir, True, True)
    try:
        session = await open_probe_page(browser, expected_name)
        # Wait for the base run to finish so the 500 scans start warm.
        for _ in range(240):
            await asyncio.sleep(0.5)
            done = await browser.evaluate(
                "Boolean(window.__RESULT && window.__RESULT.done)", session, await_promise=False
            )
            if done:
                break
        result = await browser.evaluate("window.__run500()", session, await_promise=True)
        memory = process_tree_memory(browser.process.pid)
        result["peak_memory_mb"] = memory.get("peak_working_set_mb")
        result["memory_status"] = memory.get("status")
        return result
    finally:
        bs.stop(browser)


def stats(values: list) -> dict | None:
    clean = [float(v) for v in values if isinstance(v, (int, float))]
    if not clean:
        return None
    return {
        "runs": len(clean),
        "min": round(min(clean), 2),
        "median": round(statistics.median(clean), 2),
        "max": round(max(clean), 2),
        "mean": round(statistics.mean(clean), 2),
    }


def summarize(runs: list[dict]) -> dict:
    summary = {}
    for key in ("cold_ms", "warm_median_ms", "warm_max_ms", "wide_ms", "tall_ms"):
        summary[key] = stats([run.get("timings", {}).get(key) for run in runs])
    summary["peak_memory_mb"] = stats([run.get("peak_memory_mb") for run in runs])
    summary["working_set_mb"] = stats([run.get("working_set_mb") for run in runs])
    summary["js_heap_used_mb"] = stats([run.get("js_heap_used_mb") for run in runs])
    return summary


def main() -> int:
    parser = argparse.ArgumentParser(description="v0.15 speed and memory comparison")
    parser.add_argument("--runs", type=int, default=3)
    parser.add_argument("--scans", type=int, default=500)
    parser.add_argument("--out", default=os.path.join(HERE, "perf_report.json"))
    parser.add_argument("--skip-scans", action="store_true")
    args = parser.parse_args()
    if args.runs < 3:
        parser.error("use at least 3 runs")
    if not os.path.exists(BASELINE_ZIP):
        print(f"FAIL baseline ZIP missing: {os.path.relpath(BASELINE_ZIP, BASE)}")
        return 1

    with open(os.path.join(CURRENT_DIR, "manifest.json"), encoding="utf-8") as fh:
        manifest_cur = json.load(fh)
    expected_name = manifest_cur["name"]

    work_root = tempfile.mkdtemp(prefix="pornguard-eval-perf-")
    report = {
        "schema": "pornguard-perf-report/1",
        "date": time.strftime("%Y-%m-%d %H:%M:%S"),
        "browser": _edge_version(),
        "os": f"{sys.platform} {os.environ.get('PROCESSOR_IDENTIFIER', '')}".strip(),
        "runs_per_version": args.runs,
        "gate": f"median must not be worse than {int((TOLERANCE - 1) * 100)}% above v0.14.1; scan heap growth <= {MAX_SCAN_GROWTH_MB} MB",
        "baseline": {
            "source": "dist/pornguard-ai-0.14.1.zip",
            "zip_sha256": sha256_file(BASELINE_ZIP),
            "model_sha256": None,
            "version": None,
        },
        "current": {
            "source": "extension/ worktree",
            "model_sha256": sha256_file(os.path.join(CURRENT_DIR, "models", "nudenet-320n.onnx")),
            "version": manifest_cur["version"],
        },
        "method": {
            "profile": "new temporary Edge profile and new Edge process for every run, headless",
            "flags": "same flags as tools/browser_smoke.py; DNS mapped to 127.0.0.1",
            "picture": "canvas-drawn 640x480 gradient and shapes, then 1280x720 and 300x500",
            "timing": "performance.now() around offscreen.js classifyImage() in the probe page",
            "memory": "sum of per-process PeakWorkingSetSize for the Edge process tree; JS heap via performance.memory when present",
            "order": "alternating baseline/current order each run",
        },
        "versions": {"v0.14.1": {"runs": [], "summary": {}}, "current": {"runs": [], "summary": {}}},
    }

    try:
        extract = os.path.join(work_root, "baseline-ext")
        with zipfile.ZipFile(BASELINE_ZIP) as zf:
            zf.extractall(extract)
        with open(os.path.join(extract, "manifest.json"), encoding="utf-8") as fh:
            manifest_base = json.load(fh)
        report["baseline"]["version"] = manifest_base["version"]
        report["baseline"]["model_sha256"] = sha256_file(
            os.path.join(extract, "models", "nudenet-320n.onnx")
        )
        ext_dirs = {
            "v0.14.1": prepare_extension(extract, work_root, "ext-baseline"),
            "current": prepare_extension(CURRENT_DIR, work_root, "ext-current"),
        }

        for index in range(args.runs):
            order = ["v0.14.1", "current"] if index % 2 == 0 else ["current", "v0.14.1"]
            for label in order:
                run_root = tempfile.mkdtemp(prefix=f"pg-perf-{index}-", dir=work_root)
                print(f"run {index + 1}/{args.runs}: {label}", flush=True)
                result = asyncio.run(one_base_run(ext_dirs[label], run_root, expected_name))
                result["run"] = index + 1
                report["versions"][label]["runs"].append(result)
                print(f"  ok={result['ok']} cold={result['timings'].get('cold_ms')} "
                      f"warm_med={result['timings'].get('warm_median_ms')} "
                      f"peak_mb={result['peak_memory_mb']}", flush=True)
                shutil.rmtree(run_root, ignore_errors=True)

        for label in report["versions"]:
            report["versions"][label]["summary"] = summarize(report["versions"][label]["runs"])

        if not args.skip_scans:
            run_root = tempfile.mkdtemp(prefix="pg-perf-scan-", dir=work_root)
            print(f"stability run: {args.scans} scans on current extension", flush=True)
            scan_result = asyncio.run(one_500_run(ext_dirs["current"], run_root, expected_name))
            scan_result["requested_scans"] = args.scans
            report["stability_scans"] = scan_result
            print(f"  scans={scan_result.get('scans')} flips={scan_result.get('flips')} "
                  f"errors={scan_result.get('errors')} heap_growth_mb={scan_result.get('heap_growth_mb')}",
                  flush=True)
            shutil.rmtree(run_root, ignore_errors=True)
    finally:
        shutil.rmtree(work_root, ignore_errors=True)

    base = report["versions"]["v0.14.1"]["summary"]
    cur = report["versions"]["current"]["summary"]
    gates = []
    for key in METRICS:
        b = (base.get(key) or {}).get("median")
        c = (cur.get(key) or {}).get("median")
        if b is None or c is None or b <= 0:
            gates.append({"name": key, "baseline": b, "current": c, "ratio": None, "status": "NOT MEASURED"})
        else:
            ratio = round(c / b, 3)
            gates.append(
                {
                    "name": key,
                    "baseline": b,
                    "current": c,
                    "ratio": ratio,
                    "status": "PASS" if ratio <= TOLERANCE else "FAIL",
                }
            )
    scans = report.get("stability_scans") or {}
    if scans:
        growth = scans.get("heap_growth_mb")
        scan_ok = (
            scans.get("errors") == 0
            and scans.get("flips") == 0
            and scans.get("scans") == args.scans
            and (growth is None or growth <= MAX_SCAN_GROWTH_MB)
        )
        gates.append(
            {
                "name": f"{args.scans}-scan stability",
                "baseline": None,
                "current": f"flips={scans.get('flips')}, errors={scans.get('errors')}, heap_growth_mb={growth}",
                "ratio": None,
                "status": "PASS" if scan_ok else "FAIL",
            }
        )
    report["gates"] = gates
    report["all_runs_ok"] = all(
        run.get("ok") for label in report["versions"] for run in report["versions"][label]["runs"]
    )
    report["overall_status"] = (
        "PASS"
        if report["all_runs_ok"] and all(g["status"] == "PASS" for g in gates)
        else "FAIL"
    )

    with open(args.out, "w", encoding="utf-8", newline="\n") as fh:
        json.dump(report, fh, indent=2)
        fh.write("\n")

    print("\nmetric            baseline   current   ratio  status")
    for gate in gates:
        print(f"{gate['name']:<16}  {str(gate['baseline']):<9}  {str(gate['current']):<8}  {str(gate['ratio']):<6} {gate['status']}")
    print(f"\noverall: {report['overall_status']}")
    print("report: tools/eval/perf_report.json")
    return 0 if report["overall_status"] == "PASS" else 1


def _edge_version() -> str:
    import subprocess

    result = subprocess.run(
        [bs.edge_path(), "--version"], capture_output=True, text=True, check=False
    )
    return (result.stdout or "").strip()


if __name__ == "__main__":
    sys.exit(main())
