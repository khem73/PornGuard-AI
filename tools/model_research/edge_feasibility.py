"""Run candidate models in real Microsoft Edge (headless) for feasibility.

Research only. It builds a temporary copy of the isolated research probe
extension in a folder outside the repository, copies ONNX Runtime Web from the
frozen extension tree and the candidate weights from the temporary weights
folder, then drives the probe page over local Edge DevTools.

Measured here:
  * model load success and load time;
  * cold start (model load + decode + preprocess + inference);
  * warm median and warm maximum (10 repeated scans of a 640x480 synthetic image);
  * wide (1280x720) and tall (300x500) times using the same synthetic picture
    generator as tools/eval/perf_probe.js;
  * peak working set of the Edge process tree and JS heap where available;
  * approximate CPU time for a warm batch of 20 scans;
  * 100-scan stability (verdict flips, errors, heap growth);
  * false-positive behaviour on the 120 harmless synthetic fixtures, 3 runs each.

Harmless synthetic fixtures only. Precision, recall, TP, FN and FNR stay
NOT MEASURED. No approved classifier threshold exists; the reported thresholds
are illustrative only. No network is needed for inference: Edge runs with all
DNS names mapped to 127.0.0.1 and background networking disabled.

    python tools/model_research/edge_feasibility.py --weights-dir C:/Temp/pg-model-weights
"""

from __future__ import annotations

import argparse
import asyncio
import base64
import ctypes
import ctypes.wintypes as wt
import json
import os
import shutil
import statistics
import subprocess
import sys
import tempfile
import time

HERE = os.path.dirname(os.path.abspath(__file__))
TOOLS = os.path.dirname(HERE)
BASE = os.path.dirname(TOOLS)
EVAL = os.path.join(TOOLS, "eval")
for path in (HERE, TOOLS, EVAL):
    if path not in sys.path:
        sys.path.insert(0, path)

import browser_smoke as bs  # noqa: E402
import dataset  # noqa: E402
import make_synthetic as synthetic  # noqa: E402
import metrics  # noqa: E402
import models  # noqa: E402
import report as report_writer  # noqa: E402
from perf_mem import _PROCESSENTRY32W, process_tree_memory  # noqa: E402

HARNESS = os.path.join(HERE, "edge_harness")
LOCAL_NAMES = {"owen-xs": "owen-xs.onnx", "marqo-384": "marqo-384.onnx"}
THRESHOLDS = (0.2, 0.3, 0.5, 0.7)
DEFAULT_WEIGHTS = os.path.join(tempfile.gettempdir(), "pg_model_research_weights")
DEFAULT_OUT = os.path.join(HERE, "edge_feasibility_report.json")


class _FILETIME(ctypes.Structure):
    _fields_ = [("dwLowDateTime", wt.DWORD), ("dwHighDateTime", wt.DWORD)]


def _ft_seconds(value: _FILETIME) -> float:
    return ((int(value.dwHighDateTime) << 32) | int(value.dwLowDateTime)) / 1e7


def _msedge_tree_pids(root_pid: int) -> list[int]:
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
        table.append((int(entry.th32ProcessID), int(entry.th32ParentProcessID), str(entry.szExeFile).lower()))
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


def process_tree_cpu_seconds(root_pid: int) -> float | None:
    """Sum kernel+user CPU time of live msedge processes in the browser tree."""
    if os.name != "nt":
        return None
    try:
        kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)
        kernel32.OpenProcess.restype = wt.HANDLE
        kernel32.CloseHandle.argtypes = [wt.HANDLE]
        kernel32.GetProcessTimes.argtypes = [
            wt.HANDLE,
            ctypes.POINTER(_FILETIME),
            ctypes.POINTER(_FILETIME),
            ctypes.POINTER(_FILETIME),
            ctypes.POINTER(_FILETIME),
        ]
        kernel32.GetProcessTimes.restype = wt.BOOL
        total = 0.0
        for pid in _msedge_tree_pids(root_pid):
            handle = kernel32.OpenProcess(0x1000, False, pid)
            if not handle:
                continue
            try:
                created = _FILETIME()
                exited = _FILETIME()
                kernel = _FILETIME()
                user = _FILETIME()
                if kernel32.GetProcessTimes(
                    handle,
                    ctypes.byref(created),
                    ctypes.byref(exited),
                    ctypes.byref(kernel),
                    ctypes.byref(user),
                ):
                    total += _ft_seconds(kernel) + _ft_seconds(user)
            finally:
                kernel32.CloseHandle(handle)
        return total
    except Exception:  # noqa: BLE001 - CPU measurement is optional
        return None


def safe_error(exc) -> str:
    return str(exc).replace("\\", "/").replace("\n", " ")[:300]


def edge_version() -> str:
    result = subprocess.run([bs.edge_path(), "--version"], capture_output=True, text=True, check=False)
    return (result.stdout or "").strip()


def probe_manifest_name() -> str:
    with open(os.path.join(HARNESS, "manifest.json"), encoding="utf-8") as fh:
        return json.load(fh)["name"]


def load_catalog() -> dict:
    with open(os.path.join(HERE, "catalog.json"), encoding="utf-8") as fh:
        return json.load(fh)


def verify_weights(weights_dir: str, catalog: dict) -> None:
    by_id = {item["id"]: item for item in catalog["candidates"]}
    for model_id in models.CANDIDATE_IDS:
        entry = by_id[model_id]
        path = os.path.join(weights_dir, LOCAL_NAMES[model_id])
        if not os.path.isfile(path):
            raise SystemExit(f"FAIL missing research weight for {model_id}; run fetch_models.py first")
        if os.path.getsize(path) != entry["bytes"]:
            raise SystemExit(f"FAIL byte size mismatch for {model_id}")
        if models.sha256_file(path) != entry["sha256"]:
            raise SystemExit(f"FAIL SHA-256 mismatch for {model_id}")


def build_extension(root: str, weights_dir: str) -> str:
    ext = os.path.join(root, "research-extension")
    shutil.copytree(HARNESS, ext)
    shutil.copytree(os.path.join(BASE, "extension", "vendor", "ort"), os.path.join(ext, "ort"))
    os.makedirs(os.path.join(ext, "models"))
    for model_id in models.CANDIDATE_IDS:
        shutil.copyfile(
            os.path.join(weights_dir, LOCAL_NAMES[model_id]),
            os.path.join(ext, "models", LOCAL_NAMES[model_id]),
        )
    return ext


async def open_probe(browser, expected_name: str):
    await browser.connect()
    ext_id, _worker, _worker_session = await browser.find_extension(expected_name)
    created = await browser.send(
        "Target.createTarget", {"url": f"chrome-extension://{ext_id}/probe.html"}
    )
    target_id = created["targetId"]
    session = await browser.attach(target_id)
    for _ in range(160):
        await asyncio.sleep(0.25)
        try:
            ready = bool(
                await browser.evaluate(
                    "Boolean(window.__research && window.__research.ready)",
                    session,
                    await_promise=False,
                )
            )
        except Exception:  # noqa: BLE001
            ready = False
        if ready:
            return session
    raise RuntimeError("research probe page did not become ready")


async def js_classify(browser, session, model_id: str, image_b64: str, mime: str) -> dict:
    expression = (
        f"window.__classifyB64({json.dumps(model_id)}, "
        f"{json.dumps(image_b64)}, {json.dumps(mime)})"
    )
    return await browser.evaluate(expression, session)


async def benchmark_run(
    model_id: str,
    ext_dir: str,
    expected_name: str,
    run_root: str,
    warm_count: int = 10,
    cpu_batch: int = 20,
) -> dict:
    browser = bs.new_browser(run_root, ext_dir, True, True)
    result = {
        "ok": False,
        "error": None,
        "timings": {},
        "output": {},
        "peak_memory_mb": None,
        "working_set_mb": None,
        "js_heap_used_mb": None,
        "memory_status": "NOT MEASURED",
        "cpu": {"status": "NOT MEASURED"},
    }
    try:
        session = await open_probe(browser, expected_name)
        b64_640 = await browser.evaluate("window.__perfImage(640, 480, 1)", session)
        b64_wide = await browser.evaluate("window.__perfImage(1280, 720, 2)", session)
        b64_tall = await browser.evaluate("window.__perfImage(300, 500, 3)", session)

        cold = await js_classify(browser, session, model_id, b64_640, "image/jpeg")
        warm = []
        warm_inference = []
        for _ in range(warm_count):
            one = await js_classify(browser, session, model_id, b64_640, "image/jpeg")
            warm.append(float(one["ms"]))
            warm_inference.append(float(one.get("inference_ms", one["ms"])))
        wide = await js_classify(browser, session, model_id, b64_wide, "image/jpeg")
        tall = await js_classify(browser, session, model_id, b64_tall, "image/jpeg")

        memory = process_tree_memory(browser.process.pid)
        cpu_before = process_tree_cpu_seconds(browser.process.pid)
        batch = await browser.evaluate(
            f"window.__batch({json.dumps(model_id)}, {json.dumps(b64_640)}, 'image/jpeg', {cpu_batch})",
            session,
        )
        cpu_after = process_tree_cpu_seconds(browser.process.pid)
        if cpu_before is not None and cpu_after is not None and batch.get("elapsed_ms", 0) > 0:
            delta = max(0.0, cpu_after - cpu_before)
            wall_s = batch["elapsed_ms"] / 1000.0
            result["cpu"] = {
                "status": "MEASURED",
                "method": "sum of kernel+user CPU seconds of live msedge processes in the browser tree during a warm batch",
                "batch_scans": int(batch.get("count", cpu_batch)),
                "wall_ms": batch.get("elapsed_ms"),
                "cpu_seconds": round(delta, 3),
                "cores_used_avg": round(delta / wall_s, 2) if wall_s > 0 else None,
                "cpu_ms_per_scan": round(delta * 1000 / max(1, int(batch.get("count", cpu_batch))), 1),
            }

        sums = [float(x["sum"]) for x in (cold, wide, tall)]
        risks = [float(x["risk_score"]) for x in (cold, wide, tall)]
        result["timings"] = {
            "cold_ms": float(cold["ms"]),
            "model_load_ms": cold.get("model_load_ms"),
            "warm_median_ms": round(statistics.median(warm), 2) if warm else None,
            "warm_max_ms": round(max(warm), 2) if warm else None,
            "wide_ms": float(wide["ms"]),
            "tall_ms": float(tall["ms"]),
            "cold_inference_ms": cold.get("inference_ms"),
            "warm_median_inference_ms": round(statistics.median(warm_inference), 2)
            if warm_inference
            else None,
        }
        result["output"] = {
            "labels": cold.get("labels"),
            "cold_probabilities": [round(v, 6) for v in cold.get("probabilities", [])],
            "cold_risk_score": round(risks[0], 6),
            "wide_risk_score": round(risks[1], 6),
            "tall_risk_score": round(risks[2], 6),
            "probability_sums": [round(v, 6) for v in sums],
            "sums_valid": all(abs(v - 1.0) <= 1e-3 for v in sums),
            "risks_in_range": all(0.0 <= v <= 1.0 for v in risks),
        }
        result["peak_memory_mb"] = memory.get("peak_working_set_mb")
        result["working_set_mb"] = memory.get("working_set_mb")
        result["memory_status"] = memory.get("status")
        result["js_heap_used_mb"] = (
            round(batch["heap_after"] / (1024 * 1024), 2)
            if isinstance(batch.get("heap_after"), (int, float))
            else None
        )
        result["ok"] = bool(
            result["output"]["sums_valid"]
            and result["output"]["risks_in_range"]
            and all(isinstance(result["timings"].get(k), (int, float)) for k in ("cold_ms", "warm_median_ms", "warm_max_ms", "wide_ms", "tall_ms"))
        )
        if not result["ok"]:
            result["error"] = "output or timing validation failed"
    except Exception as exc:  # noqa: BLE001
        result["error"] = safe_error(exc)
    finally:
        bs.stop(browser)
    return result


async def stability_run(
    model_id: str, ext_dir: str, expected_name: str, run_root: str, scans: int
) -> dict:
    browser = bs.new_browser(run_root, ext_dir, True, True)
    try:
        session = await open_probe(browser, expected_name)
        b64 = await browser.evaluate("window.__perfImage(640, 480, 1)", session)
        batch = await browser.evaluate(
            f"window.__batch({json.dumps(model_id)}, {json.dumps(b64)}, 'image/jpeg', {scans})",
            session,
        )
        times = sorted(float(v) for v in (batch.get("times") or []))
        heap_before = batch.get("heap_before")
        heap_after = batch.get("heap_after")
        heap_growth = None
        if isinstance(heap_before, (int, float)) and isinstance(heap_after, (int, float)):
            heap_growth = round((heap_after - heap_before) / (1024 * 1024), 2)
        return {
            "requested_scans": scans,
            "completed_scans": len(times),
            "errors": batch.get("errors"),
            "flips": batch.get("flips"),
            "first_label": batch.get("first_label"),
            "elapsed_ms": batch.get("elapsed_ms"),
            "warm_median_ms": round(statistics.median(times), 1) if times else None,
            "warm_max_ms": round(times[-1], 1) if times else None,
            "heap_growth_mb": heap_growth,
            "heap_status": "MEASURED" if heap_growth is not None else "NOT MEASURED",
        }
    except Exception as exc:  # noqa: BLE001
        return {"requested_scans": scans, "error": safe_error(exc)}
    finally:
        bs.stop(browser)


def _threshold_row(records: list[dict], key: str, threshold: float) -> dict:
    valid = [record for record in records if record["runs"][0] is not None]
    fp = sum(1 for record in valid if float(record["runs"][0][key]) >= threshold)
    total = len(valid)
    fpr = round(fp / total, 4) if total else None
    return {
        "threshold": threshold,
        "items": total,
        "fp": fp,
        "tn": total - fp,
        "fpr": fpr,
        "fpr_ci95": metrics.wilson_interval(fp, total) if total else None,
        "illustrative_only": True,
    }


def _score_summary(records: list[dict], key: str) -> dict | None:
    values = sorted(
        float(record["runs"][0][key])
        for record in records
        if record["runs"][0] is not None
    )
    if not values:
        return None
    index90 = min(len(values) - 1, int(round(0.9 * (len(values) - 1))))
    return {
        "items": len(values),
        "min": round(values[0], 6),
        "median": round(statistics.median(values), 6),
        "p90": round(values[index90], 6),
        "max": round(values[-1], 6),
        "mean": round(statistics.mean(values), 6),
        "items_at_or_above_0_5": sum(1 for v in values if v >= 0.5),
    }


def _aggregate_fixtures(records_per_model: dict, runs: int, errors: dict) -> dict:
    results = {}
    for model_id in models.CANDIDATE_IDS:
        records = records_per_model[model_id]
        item_count = len(records)
        stable = 0
        for record in records:
            states = []
            for one in record["runs"]:
                if one is None:
                    states.append(None)
                else:
                    states.append(tuple(round(float(p), 6) for p in one["probabilities"]))
            if all(state is not None for state in states) and len(set(states)) == 1:
                stable += 1
        valid = [record for record in records if record["runs"][0] is not None]
        group_names = sorted({record["group"] for record in records})
        groups = {}
        for group in group_names:
            subset = [record for record in valid if record["group"] == group]
            fp = sum(1 for record in subset if float(record["runs"][0]["risk"]) >= 0.5)
            groups[group] = {
                "items": len(subset),
                "fp_at_0_5": fp,
                "fpr_at_0_5": round(fp / len(subset), 4) if subset else None,
                "small_slice": len(subset) < 20,
            }
        results[model_id] = {
            "items": item_count,
            "runs": runs,
            "errors": errors.get(model_id, 0),
            "valid_items": len(valid),
            "positive_class": "NOT MEASURED",
            "precision": "NOT MEASURED",
            "recall": "NOT MEASURED",
            "tp": "NOT MEASURED",
            "fn": "NOT MEASURED",
            "fnr": "NOT MEASURED",
            "note": (
                "Harmless synthetic fixtures only. Risk scores are classifier probabilities; "
                "they are not comparable to NudeNet detector thresholds. Thresholds shown "
                "are illustrative, not approved product settings. No acceptance target exists."
            ),
            "risk_score_summary": _score_summary(records, "risk"),
            "combined_risk_score_summary": _score_summary(records, "risk_combined")
            if model_id == "owen-xs"
            else None,
            "threshold_table_risk": [_threshold_row(records, "risk", t) for t in THRESHOLDS],
            "threshold_table_combined": [_threshold_row(records, "risk_combined", t) for t in THRESHOLDS]
            if model_id == "owen-xs"
            else None,
            "stability": {
                "runs": runs,
                "stable_items": stable,
                "unstable_items": item_count - stable,
                "stable_fraction": round(stable / item_count, 4) if item_count else None,
                "definition": "all 3 runs return identical rounded probabilities",
            },
            "slices_at_threshold_0_5": groups,
            "fixture_groups_total": len(group_names),
        }
    return results


async def fixtures_run(ext_dir: str, expected_name: str, runs: int) -> dict:
    data_dir = tempfile.mkdtemp(prefix="pg-model-research-fixtures-")
    dataset.require_outside_repo(data_dir)
    errors = {model_id: 0 for model_id in models.CANDIDATE_IDS}
    records = {model_id: [] for model_id in models.CANDIDATE_IDS}
    manifest = synthetic.generate(data_dir)
    browser = None
    try:
        loaded = dataset.load_manifest(data_dir)
        edge_root = os.path.join(data_dir, "edge")
        os.makedirs(edge_root, exist_ok=True)
        browser = bs.new_browser(edge_root, ext_dir, True, True)
        session = await open_probe(browser, expected_name)
        for index, item in enumerate(loaded["items"]):
            if item.get("expected") == "skip":
                continue
            with open(os.path.join(data_dir, item["file"]), "rb") as fh:
                b64 = base64.b64encode(fh.read()).decode("ascii")
            for model_id in models.CANDIDATE_IDS:
                runs_out = []
                for _ in range(runs):
                    try:
                        answer = await js_classify(browser, session, model_id, b64, item["mime"])
                        runs_out.append(
                            {
                                "risk": float(answer["risk_score"]),
                                "risk_combined": float(
                                    answer.get("risk_score_combined", answer["risk_score"])
                                ),
                                "probabilities": [float(v) for v in answer["probabilities"]],
                            }
                        )
                    except Exception:  # noqa: BLE001
                        errors[model_id] += 1
                        runs_out.append(None)
                records[model_id].append({"group": item["group"], "runs": runs_out})
            if (index + 1) % 20 == 0 or index + 1 == len(loaded["items"]):
                print(f"  scored {index + 1}/{len(loaded['items'])} fixtures", flush=True)
    finally:
        if browser is not None:
            bs.stop(browser)
        dataset.delete_fixture_dir(data_dir)
    summary = _aggregate_fixtures(records, runs, errors)
    summary["provenance"] = {
        "items": manifest.get("count"),
        "generator": manifest.get("generator"),
        "seed": manifest.get("seed"),
        "licence": manifest.get("licence"),
        "source": "generated by code; no people; no photos; no explicit material",
        "temporary_folder_deleted": True,
    }
    return summary


def baseline_reference() -> dict:
    path = os.path.join(EVAL, "perf_report.json")
    if not os.path.isfile(path):
        return {"status": "NOT AVAILABLE"}
    try:
        with open(path, encoding="utf-8") as fh:
            data = json.load(fh)
        summary = data.get("versions", {}).get("v0.14.1", {}).get("summary", {})
        return {
            "status": "REFERENCE FROM M4 REPORT",
            "source": "tools/eval/perf_report.json",
            "date": data.get("date"),
            "browser": data.get("browser"),
            "runs_per_version": data.get("runs_per_version"),
            "model_sha256": data.get("baseline", {}).get("model_sha256"),
            "summary": summary,
            "stability_scans": data.get("stability_scans"),
            "method_note": (
                "M4 measured the production offscreen.js path with its own probe page. "
                "Candidate values come from the isolated research probe page. Same machine "
                "and Edge version, but the measurement code path differs, so comparison is approximate."
            ),
        }
    except Exception as exc:  # noqa: BLE001
        return {"status": "NOT AVAILABLE", "detail": safe_error(exc)}


def main() -> int:
    parser = argparse.ArgumentParser(description="Edge feasibility and performance research (NOT production)")
    parser.add_argument("--weights-dir", default=DEFAULT_WEIGHTS)
    parser.add_argument("--runs", type=int, default=3)
    parser.add_argument("--warm", type=int, default=10)
    parser.add_argument("--scans", type=int, default=100)
    parser.add_argument("--skip-fixtures", action="store_true")
    parser.add_argument("--out", default=DEFAULT_OUT)
    args = parser.parse_args()
    if args.runs < 1:
        parser.error("--runs must be at least 1")
    if args.warm < 1:
        parser.error("--warm must be at least 1")

    weights_dir = dataset.require_outside_repo(args.weights_dir)
    catalog = load_catalog()
    verify_weights(weights_dir, catalog)
    expected_name = probe_manifest_name()

    work_root = tempfile.mkdtemp(prefix="pg-model-research-")
    try:
        ext_dir = build_extension(work_root, weights_dir)
        report = {
            "schema": "pornguard-edge-feasibility-report/1",
            "date": time.strftime("%Y-%m-%d %H:%M:%S"),
            "browser": edge_version(),
            "os": f"{sys.platform} {os.environ.get('PROCESSOR_IDENTIFIER', '')}".strip(),
            "note": (
                "Research only. NOT PRODUCTION. Harmless synthetic fixtures only. "
                "Precision, recall, TP, FN and FNR are NOT MEASURED. "
                "Classifier thresholds shown are illustrative, not approved settings."
            ),
            "research_extension": {
                "name": expected_name,
                "isolated": True,
                "shipped": False,
                "production_files_changed": False,
            },
            "method": {
                "profile": "new temporary Edge profile and new Edge process for every benchmark run, headless",
                "browser_flags": "same flags as tools/browser_smoke.py; all DNS names mapped to 127.0.0.1; background networking disabled",
                "runtime": "ONNX Runtime Web 1.31.1 WASM, one thread, no WebGPU, no proxy",
                "picture": "canvas-drawn 640x480 gradient and shapes (same generator as tools/eval/perf_probe.js), plus 1280x720 and 300x500",
                "cold_start": "first classification in a fresh browser process: model fetch + ONNX session create + decode + preprocess + inference",
                "warm": f"median and max of {args.warm} repeated classifications in the same process",
                "memory": "sum of per-process PeakWorkingSetSize for the Edge process tree; JS heap from performance.memory when available",
                "cpu": "sum of kernel+user CPU seconds for live msedge processes in the browser tree during a warm batch of 20 scans; approximate",
                "stability": f"one fresh process, {args.scans} repeated scans; counts verdict flips, errors and heap growth",
                "benign_fixtures": "120 harmless synthetic drawings, 3 runs each; false-positive counts at illustrative thresholds",
                "preprocessing": {
                    "owen-xs": "canvas direct resize 224x224, RGB 0..255, smoothing quality low (bilinear intent); graph has normalisation and softmax",
                    "marqo-384": "canvas direct resize 384x384, RGB, (pixel/255-0.5)/0.5, smoothing quality high (Catmull-Rom/bicubic intent); softmax applied after logits",
                },
                "limitations": [
                    "Different probe page and wrapper code than M4 baseline; comparison with the archived baseline is approximate.",
                    "Browser canvas resize filters are not identical to PIL/OpenCV/torchvision filters; exported preprocessing specs can differ slightly.",
                    "For Marqo the third-party export resizes directly to 384x384 (Catmull-Rom intent) rather than the original timm center crop; results may differ from the original source model on non-square images.",
                    "Only harmless synthetic drawings are used; recall, precision, TP, FN and FNR are NOT MEASURED.",
                    "CPU measurement is process-tree aggregate and approximate; it includes browser overhead outside ONNX inference.",
                ],
            },
            "models": {},
            "catalog": {
                "redistribution_status": {
                    item["id"]: item["redistribution_status"] for item in catalog["candidates"]
                },
                "licence_note": "See V015_MODEL_LICENSE_AUDIT.md. No candidate is cleared for shipment.",
            },
            "baseline_reference": baseline_reference(),
            "feasibility": {},
            "benign_fixtures": None,
        }
        by_id = {item["id"]: item for item in catalog["candidates"]}
        for model_id in models.CANDIDATE_IDS:
            entry = by_id[model_id]
            report["models"][model_id] = {
                "display_name": entry["display_name"],
                "source_repo": entry["source_repo"],
                "source_revision": entry["source_revision"],
                "sha256": entry["sha256"],
                "bytes": entry["bytes"],
                "opset": entry["opset"],
                "model_type": entry["model_type"],
                "redistribution_status": entry["redistribution_status"],
            }

        for model_id in models.CANDIDATE_IDS:
            runs = []
            print(f"benchmark {model_id}: {args.runs} runs", flush=True)
            for index in range(args.runs):
                run_root = tempfile.mkdtemp(prefix=f"pg-research-{model_id}-{index}-", dir=work_root)
                result = asyncio.run(
                    benchmark_run(model_id, ext_dir, expected_name, run_root, warm_count=args.warm)
                )
                result["run"] = index + 1
                runs.append(result)
                print(
                    f"  run {index + 1}/{args.runs}: ok={result['ok']} "
                    f"cold={result['timings'].get('cold_ms')} "
                    f"warm_med={result['timings'].get('warm_median_ms')} "
                    f"peak_mb={result.get('peak_memory_mb')} error={result.get('error')}",
                    flush=True,
                )
                shutil.rmtree(run_root, ignore_errors=True)

            flat = []
            for run in runs:
                timings = run.get("timings") or {}
                flat.append(
                    {
                        **timings,
                        "peak_memory_mb": run.get("peak_memory_mb"),
                        "working_set_mb": run.get("working_set_mb"),
                        "js_heap_used_mb": run.get("js_heap_used_mb"),
                    }
                )
            summary = models.aggregate_runs(
                flat,
                (
                    "cold_ms",
                    "model_load_ms",
                    "warm_median_ms",
                    "warm_max_ms",
                    "wide_ms",
                    "tall_ms",
                    "peak_memory_mb",
                    "working_set_mb",
                    "js_heap_used_mb",
                ),
            )
            cpu_flat = [
                {
                    "cores_used_avg": (run.get("cpu") or {}).get("cores_used_avg"),
                    "cpu_ms_per_scan": (run.get("cpu") or {}).get("cpu_ms_per_scan"),
                }
                for run in runs
            ]
            cpu_summary = models.aggregate_runs(cpu_flat, ("cores_used_avg", "cpu_ms_per_scan"))
            stability = {"requested_scans": 0, "status": "SKIPPED"}
            if args.scans > 0:
                scan_root = tempfile.mkdtemp(prefix=f"pg-research-scan-{model_id}-", dir=work_root)
                print(f"stability {model_id}: {args.scans} scans", flush=True)
                stability = asyncio.run(
                    stability_run(model_id, ext_dir, expected_name, scan_root, args.scans)
                )
                print(
                    f"  scans={stability.get('completed_scans')} flips={stability.get('flips')} "
                    f"errors={stability.get('errors')} heap_growth_mb={stability.get('heap_growth_mb')}",
                    flush=True,
                )
                shutil.rmtree(scan_root, ignore_errors=True)

            report["feasibility"][model_id] = {
                "edge_load_and_inference": "PASS" if all(run.get("ok") for run in runs) else "FAIL",
                "all_runs_ok": all(bool(run.get("ok")) for run in runs),
                "runs": runs,
                "timing_summary": summary,
                "cpu_summary": cpu_summary,
                "stability": stability,
                "unsupported_operators": "NONE ENCOUNTERED (no load error in ONNX Runtime Web WASM test)"
                if all(run.get("ok") for run in runs)
                else "LOAD OR RUN ERROR - see run error text",
            }

        if not args.skip_fixtures:
            print("benign fixture phase: 120 harmless synthetic drawings, 3 runs per model", flush=True)
            try:
                report["benign_fixtures"] = asyncio.run(
                    fixtures_run(ext_dir, expected_name, runs=3)
                )
            except Exception as exc:  # noqa: BLE001 - keep benchmark results if fixtures fail
                report["benign_fixtures"] = {"status": "FAILED", "error": safe_error(exc)}
                print(f"  fixture phase FAILED: {safe_error(exc)}", flush=True)
    finally:
        shutil.rmtree(work_root, ignore_errors=True)

    report_writer.write_reports(report, args.out)

    print("\nmodel        load    cold_ms  warm_med_ms  warm_max_ms  peak_mb  state")
    for model_id in models.CANDIDATE_IDS:
        block = report["feasibility"][model_id]
        summary = block["timing_summary"]
        print(
            f"{model_id:<12} {block['edge_load_and_inference']:<6} "
            f"{str((summary.get('cold_ms') or {}).get('median')):<8} "
            f"{str((summary.get('warm_median_ms') or {}).get('median')):<12} "
            f"{str((summary.get('warm_max_ms') or {}).get('max')):<12} "
            f"{str((summary.get('peak_memory_mb') or {}).get('median')):<8} "
            f"{block['edge_load_and_inference']}"
        )
    print(f"report: {os.path.relpath(args.out, os.path.dirname(HERE))}")
    all_ok = all(report["feasibility"][m]["edge_load_and_inference"] == "PASS" for m in models.CANDIDATE_IDS)
    return 0 if all_ok else 1


if __name__ == "__main__":
    sys.exit(main())
