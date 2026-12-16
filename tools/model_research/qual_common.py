"""Shared helpers for the Owen XS qualification research scripts.

Research only. It builds a temporary isolated research extension outside the
repository from qual_harness, the frozen v0.14.1 ZIP (read-only) and the pinned
Owen weights folder. Production files are never changed. No network is used by
the probe: Edge maps all DNS names to 127.0.0.1 and disables background
networking. All reports are aggregate-only.
"""

from __future__ import annotations

import asyncio
import ctypes
import ctypes.wintypes as wt
import hashlib
import json
import math
import os
import shutil
import statistics
import subprocess
import sys
import tempfile
import zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
TOOLS = os.path.dirname(HERE)
BASE = os.path.dirname(TOOLS)
EVAL = os.path.join(TOOLS, "eval")
for path in (HERE, TOOLS, EVAL, BASE):
    if path not in sys.path:
        sys.path.insert(0, path)

import browser_smoke as bs  # noqa: E402
import dataset  # noqa: E402
import models  # noqa: E402
import report as report_writer  # noqa: E402
from perf_mem import _PROCESS_MEMORY_COUNTERS_EX, _PROCESSENTRY32W  # noqa: E402

QUAL_HARNESS = os.path.join(HERE, "qual_harness")
BASELINE_ZIP = os.path.join(BASE, "dist", "pornguard-ai-0.14.1.zip")
BASELINE_ZIP_SHA = "e259b0e5b26b832b42d34b7b2c8da024bf2914b54f9520ab1dc228c3dc04ed0d"
BASELINE_MODEL_SHA = "c15d8273adad2d0a92f014cc69ab2d6c311a06777a55545f2c4eb46f51911f0f"
BASELINE_MODEL_BYTES = 12150158
OWEN_SHA = "8c28c49d9075f3ad15ebdc2961f02d5b3f99be944815b848b49c9f0e6f3fb689"
OWEN_BYTES = 13137569
DEFAULT_WEIGHTS = os.path.join(tempfile.gettempdir(), "pg_owen_qualification_weights")


def sha256_file(path: str) -> str:
    digest = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def load_catalog() -> dict:
    with open(os.path.join(HERE, "catalog.json"), encoding="utf-8") as fh:
        return json.load(fh)


def owen_entry() -> dict:
    catalog = load_catalog()
    return next(item for item in catalog["candidates"] if item["id"] == "owen-xs")


def verify_owen_weights(weights_dir: str) -> str:
    folder = dataset.require_outside_repo(weights_dir)
    path = os.path.join(folder, "owen-xs.onnx")
    entry = owen_entry()
    if not os.path.isfile(path):
        raise SystemExit("FAIL missing research weight owen-xs; run fetch_models.py first")
    if os.path.getsize(path) != entry["bytes"]:
        raise SystemExit("FAIL byte size mismatch for owen-xs")
    if sha256_file(path) != entry["sha256"]:
        raise SystemExit("FAIL SHA-256 mismatch for owen-xs")
    return path


def load_catalog_baseline() -> dict:
    return load_catalog()["baseline"]


def probe_manifest_name() -> str:
    with open(os.path.join(QUAL_HARNESS, "manifest.json"), encoding="utf-8") as fh:
        return json.load(fh)["name"]


def build_qual_extension(root: str, weights_dir: str) -> str:
    """Build a temporary research extension outside the repository."""
    if not os.path.isfile(BASELINE_ZIP):
        raise SystemExit("FAIL frozen v0.14.1 ZIP is missing")
    if sha256_file(BASELINE_ZIP) != BASELINE_ZIP_SHA:
        raise SystemExit("FAIL frozen v0.14.1 ZIP hash changed")
    extract = os.path.join(root, "frozen-baseline")
    with zipfile.ZipFile(BASELINE_ZIP) as zf:
        zf.extractall(extract)
    baseline_model = os.path.join(extract, "models", "nudenet-320n.onnx")
    if sha256_file(baseline_model) != BASELINE_MODEL_SHA:
        raise SystemExit("FAIL frozen baseline model hash changed")
    if os.path.getsize(baseline_model) != BASELINE_MODEL_BYTES:
        raise SystemExit("FAIL frozen baseline model size changed")

    ext = os.path.join(root, "qual-extension")
    shutil.copytree(QUAL_HARNESS, ext)
    for name in ("engine.js", "policy.js", "offscreen.js"):
        shutil.copyfile(os.path.join(extract, name), os.path.join(ext, name))
    shutil.copytree(os.path.join(extract, "vendor", "ort"), os.path.join(ext, "vendor", "ort"))
    os.makedirs(os.path.join(ext, "models"), exist_ok=True)
    shutil.copyfile(baseline_model, os.path.join(ext, "models", "nudenet-320n.onnx"))

    owen_source = verify_owen_weights(weights_dir)
    owen_target = os.path.join(ext, "models", "owen-xs.onnx")
    shutil.copyfile(owen_source, owen_target)
    if sha256_file(owen_target) != OWEN_SHA or os.path.getsize(owen_target) != OWEN_BYTES:
        raise SystemExit("FAIL copied Owen weight does not match pinned catalog")

    # Temporary research copy only: export two existing production functions so
    # the baseline adapter can time session load and inference separately.
    with open(os.path.join(ext, "offscreen.js"), "a", encoding="utf-8") as fh:
        fh.write("\nexport { loadSession, preprocess };\n")
    return ext


def edge_version() -> str:
    result = subprocess.run([bs.edge_path(), "--version"], capture_output=True, text=True, check=False)
    return (result.stdout or "").strip()


def launch_browser(root: str, ext_dir: str | None = None, headless: bool = True, extra_flags=()):
    """Start Edge with the same base flags as browser_smoke.py."""
    port = bs.free_port()
    profile = os.path.join(root, "profile")
    args = [bs.edge_path()]
    if headless:
        args.append("--headless=new")
    args += [
        f"--user-data-dir={profile}",
        f"--remote-debugging-port={port}",
    ]
    if ext_dir:
        args += [
            f"--load-extension={ext_dir}",
            f"--disable-extensions-except={ext_dir}",
            "--enable-unsafe-extension-debugging",
        ]
    args += [
        "--no-first-run",
        "--no-default-browser-check",
        "--disable-sync",
        "--disable-background-networking",
        "--disable-component-update",
        "--disable-features=Translate,MediaRouter,OptimizationHints",
        "--host-resolver-rules=MAP * 127.0.0.1",
        "--window-size=1280,900",
    ]
    args += list(extra_flags)
    args.append("about:blank")
    os.makedirs(root, exist_ok=True)
    out = open(os.path.join(root, "edge.log"), "w", encoding="utf-8")
    process = subprocess.Popen(args, stdout=out, stderr=subprocess.STDOUT)
    return bs.Browser(process, port)


async def open_probe_page(browser, expected_name: str):
    await browser.connect()
    ext_id, _worker, _worker_session = await browser.find_extension(expected_name)
    created = await browser.send(
        "Target.createTarget", {"url": f"chrome-extension://{ext_id}/qual_probe.html"}
    )
    target_id = created["targetId"]
    session = await browser.attach(target_id)
    for _ in range(160):
        await asyncio.sleep(0.25)
        try:
            ready = bool(
                await browser.evaluate(
                    "Boolean(window.__qual && window.__qual.ready)",
                    session,
                    await_promise=False,
                )
            )
        except Exception:  # noqa: BLE001
            ready = False
        if ready:
            return session, target_id, ext_id
    raise RuntimeError("qualification probe page did not become ready")


def _tree_pids(root_pid: int) -> list[int]:
    if os.name != "nt":
        return []
    kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)
    kernel32.CreateToolhelp32Snapshot.restype = wt.HANDLE
    kernel32.CloseHandle.argtypes = [wt.HANDLE]
    kernel32.Process32FirstW.argtypes = [wt.HANDLE, ctypes.POINTER(_PROCESSENTRY32W)]
    kernel32.Process32NextW.argtypes = [wt.HANDLE, ctypes.POINTER(_PROCESSENTRY32W)]
    snapshot = kernel32.CreateToolhelp32Snapshot(0x2, 0)
    if snapshot == wt.HANDLE(-1).value or not snapshot:
        return []
    table = []
    entry = _PROCESSENTRY32W()
    entry.dwSize = ctypes.sizeof(_PROCESSENTRY32W)
    ok = kernel32.Process32FirstW(snapshot, ctypes.byref(entry))
    while ok:
        table.append(
            (int(entry.th32ProcessID), int(entry.th32ParentProcessID), str(entry.szExeFile).lower())
        )
        ok = kernel32.Process32NextW(snapshot, ctypes.byref(entry))
    kernel32.CloseHandle(snapshot)
    children: dict[int, list[int]] = {}
    exe_by_pid: dict[int, str] = {}
    for pid, ppid, exe in table:
        children.setdefault(ppid, []).append(pid)
        exe_by_pid[pid] = exe
    seen: set[int] = set()
    stack = [root_pid]
    while stack:
        pid = stack.pop()
        if pid in seen:
            continue
        seen.add(pid)
        stack.extend(children.get(pid, []))
    return [pid for pid in seen if exe_by_pid.get(pid, "").startswith("msedge")]


def process_tree_snapshot(root_pid: int) -> dict:
    """Working set, private bytes and per-process peak sum for Edge processes."""
    if os.name != "nt":
        return {"status": "NOT MEASURED", "reason": "only measured on Windows"}
    try:
        kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)
        psapi = ctypes.WinDLL("psapi", use_last_error=True)
        kernel32.OpenProcess.restype = wt.HANDLE
        kernel32.CloseHandle.argtypes = [wt.HANDLE]
        psapi.GetProcessMemoryInfo.argtypes = [
            wt.HANDLE,
            ctypes.POINTER(_PROCESS_MEMORY_COUNTERS_EX),
            wt.DWORD,
        ]
        psapi.GetProcessMemoryInfo.restype = wt.BOOL
        working = 0
        private = 0
        peak = 0
        counted = 0
        for pid in _tree_pids(root_pid):
            handle = kernel32.OpenProcess(0x0400 | 0x0010, False, pid)
            if not handle:
                continue
            try:
                counters = _PROCESS_MEMORY_COUNTERS_EX()
                counters.cb = ctypes.sizeof(_PROCESS_MEMORY_COUNTERS_EX)
                if psapi.GetProcessMemoryInfo(handle, ctypes.byref(counters), counters.cb):
                    working += int(counters.WorkingSetSize)
                    private += int(counters.PrivateUsage)
                    peak += int(counters.PeakWorkingSetSize)
                    counted += 1
            finally:
                kernel32.CloseHandle(handle)
        return {
            "status": "MEASURED",
            "processes": counted,
            "working_set_mb": round(working / (1024 * 1024), 1),
            "private_mb": round(private / (1024 * 1024), 1),
            "peak_working_set_total_mb": round(peak / (1024 * 1024), 1),
            "method": (
                "sum of WorkingSetSize, PrivateUsage and per-process PeakWorkingSetSize "
                "for live msedge processes in the browser process tree"
            ),
        }
    except Exception as exc:  # noqa: BLE001
        return {"status": "NOT MEASURED", "reason": str(exc)[:160]}


async def cdp_heap(browser, session: str) -> dict:
    try:
        res = await browser.send("Runtime.getHeapUsage", {}, session)
        return {
            "status": "MEASURED",
            "used_mb": round(float(res.get("usedSize", 0)) / (1024 * 1024), 2),
            "total_mb": round(float(res.get("totalSize", 0)) / (1024 * 1024), 2),
            "embedder_used_mb": round(float(res.get("embedderHeapUsedSize", 0)) / (1024 * 1024), 2),
        }
    except Exception as exc:  # noqa: BLE001
        return {"status": "NOT MEASURED", "reason": str(exc)[:120]}


def safe_error(exc) -> str:
    return str(exc).replace("\\", "/").replace("\n", " ")[:300]


def round1(value):
    return round(float(value), 1)


def round2(value):
    return round(float(value), 2)


def percentile_nearest_rank(values, fraction: float):
    clean = sorted(float(v) for v in values if isinstance(v, (int, float)) and math.isfinite(float(v)))
    if not clean:
        return None
    if len(clean) == 1:
        return clean[0]
    rank = math.ceil(fraction * len(clean)) - 1
    index = min(len(clean) - 1, max(0, rank))
    return clean[index]


def value_stats(values, digits: int = 2) -> dict | None:
    clean = [float(v) for v in values if isinstance(v, (int, float)) and math.isfinite(float(v))]
    if not clean:
        return None
    return {
        "runs": len(clean),
        "min": round(min(clean), digits),
        "median": round(statistics.median(clean), digits),
        "p95": round(percentile_nearest_rank(clean, 0.95), digits),
        "max": round(max(clean), digits),
        "mean": round(statistics.mean(clean), digits),
    }


def summarize_runs(runs: list[dict], keys: tuple[str, ...], digits: int = 2) -> dict:
    summary = {}
    for key in keys:
        summary[key] = value_stats([run.get(key) for run in runs], digits)
    return summary


def write_aggregate_report(report: dict, out_path: str) -> None:
    report_writer.write_reports(report, out_path)
