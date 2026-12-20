#!/usr/bin/env python3
"""PornGuard AI model benchmark harness (Sprint 18).

Measures real ONNX inference when an approved local artifact is available.
Does not fabricate measurements when the artifact or runtime is missing.
"""

import argparse
import json
import statistics
import time
from pathlib import Path

try:
    import numpy as np
except Exception as exc:  # pragma: no cover
    np = None
    _NP_ERR = str(exc)
else:
    _NP_ERR = None

try:
    import onnxruntime as ort
except Exception as exc:  # pragma: no cover
    ort = None
    _ORT_ERR = str(exc)
else:
    _ORT_ERR = None


def _mem_mb():
    try:
        import ctypes
        from ctypes import wintypes
        kernel32 = ctypes.windll.kernel32
        psapi = ctypes.windll.psapi
        class PROCESS_MEMORY_COUNTERS(ctypes.Structure):
            _fields_ = [
                ("cb", wintypes.DWORD),
                ("PageFaultCount", wintypes.DWORD),
                ("PeakWorkingSetSize", ctypes.c_size_t),
                ("WorkingSetSize", ctypes.c_size_t),
                ("QuotaPeakPagedPoolUsage", ctypes.c_size_t),
                ("QuotaPagedPoolUsage", ctypes.c_size_t),
                ("QuotaPeakNonPagedPoolUsage", ctypes.c_size_t),
                ("QuotaNonPagedPoolUsage", ctypes.c_size_t),
                ("PagefileUsage", ctypes.c_size_t),
                ("PeakPagefileUsage", ctypes.c_size_t),
            ]
        pmc = PROCESS_MEMORY_COUNTERS()
        pmc.cb = ctypes.sizeof(pmc)
        kernel32.GetCurrentProcess.restype = wintypes.HANDLE
        psapi.GetProcessMemoryInfo.argtypes = [wintypes.HANDLE, ctypes.POINTER(PROCESS_MEMORY_COUNTERS), wintypes.DWORD]
        psapi.GetProcessMemoryInfo.restype = wintypes.BOOL
        handle = kernel32.GetCurrentProcess()
        if psapi.GetProcessMemoryInfo(handle, ctypes.byref(pmc), pmc.cb):
            return round(pmc.WorkingSetSize / (1024 * 1024), 2)
    except Exception:
        pass
    try:
        import resource
        return round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024.0, 2)
    except Exception:
        return None


def benchmark(model_path, shape, runs, warmup, providers):
    if np is None:
        return {"status": "blocked", "blocker": f"numpy-unavailable: {_NP_ERR}"}
    if ort is None:
        return {"status": "blocked", "blocker": f"onnxruntime-unavailable: {_ORT_ERR}"}
    p = Path(model_path)
    if not p.is_file():
        return {"status": "blocked", "blocker": f"artifact-not-found: {model_path}"}

    cold_start = time.perf_counter()
    try:
        sess = ort.InferenceSession(str(p), providers=providers)
    except Exception as exc:
        return {"status": "error", "blocker": f"session-create-failed: {exc}"}
    cold_init_ms = (time.perf_counter() - cold_start) * 1000.0

    inp_name = sess.get_inputs()[0].name
    x = np.random.RandomState(42).randn(*shape).astype("float32")

    # warm init: re-create session to measure warm? We approximate warm by first run.
    warm_start = time.perf_counter()
    try:
        sess.run(None, {inp_name: x})
    except Exception as exc:
        return {"status": "error", "blocker": f"first-run-failed: {exc}"}
    warm_init_ms = (time.perf_counter() - warm_start) * 1000.0

    latencies = []
    errors = 0
    invalid = 0
    for _ in range(runs):
        t0 = time.perf_counter()
        try:
            out = sess.run(None, {inp_name: x})
            dt = (time.perf_counter() - t0) * 1000.0
            latencies.append(dt)
            # invalid output frequency: NaN/Inf or empty
            for o in out:
                arr = np.asarray(o)
                if arr.size == 0 or not np.all(np.isfinite(arr)):
                    invalid += 1
        except Exception:
            errors += 1

    mem_before = _mem_mb()
    # batch latency: batch size 4
    batch_x = np.random.RandomState(7).randn(4, *shape[1:]).astype("float32")
    t0 = time.perf_counter()
    try:
        sess.run(None, {inp_name: batch_x})
        batch_latency_ms = (time.perf_counter() - t0) * 1000.0
    except Exception:
        batch_latency_ms = None

    if latencies:
        single = {
            "mean": round(statistics.mean(latencies), 3),
            "median": round(statistics.median(latencies), 3),
            "min": round(min(latencies), 3),
            "max": round(max(latencies), 3),
            "stdev": round(statistics.pstdev(latencies), 3) if len(latencies) > 1 else 0.0,
        }
    else:
        single = None

    error_rate = (errors / max(1, runs))
    invalid_freq = (invalid / max(1, runs))

    # repeatability: coefficient of variation inverse-ish; report 1 - cv capped 0..1
    if latencies and statistics.mean(latencies) > 0:
        cv = statistics.pstdev(latencies) / statistics.mean(latencies)
        repeatability = round(max(0.0, min(1.0, 1.0 - cv)), 4)
    else:
        repeatability = None

    return {
        "status": "ok",
        "blocker": None,
        "providers": sess.get_providers() if hasattr(sess, "get_providers") else providers,
        "inputName": inp_name,
        "coldInitMs": round(cold_init_ms, 3),
        "warmInitMs": round(warm_init_ms, 3),
        "singleImageLatencyMs": single,
        "batchLatencyMs": (round(batch_latency_ms, 3) if batch_latency_ms is not None else None),
        "memoryMb": _mem_mb() if mem_before is None else mem_before,
        "errorRate": round(error_rate, 4),
        "invalidOutputFrequency": round(invalid_freq, 4),
        "repeatability": repeatability,
        "runs": runs,
        "shape": list(shape),
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--candidate-id", required=True)
    ap.add_argument("--model-id", required=True)
    ap.add_argument("--revision", default="unknown")
    ap.add_argument("--model-path", required=True)
    ap.add_argument("--shape", default="1,3,320,320")
    ap.add_argument("--runs", type=int, default=20)
    ap.add_argument("--warmup", type=int, default=3)
    ap.add_argument("--providers", default="CPUExecutionProvider")
    ap.add_argument("--out", required=True)
    ap.add_argument("--mock", action="store_true", help="Mark result as mock (not a real measurement)")
    args = ap.parse_args()

    shape = [int(x) for x in args.shape.split(",")]
    providers = [p.strip() for p in args.providers.split(",") if p.strip()]

    result = benchmark(args.model_path, shape, args.runs, args.warmup, providers)
    manifest = {
        "candidateId": args.candidate_id,
        "modelId": args.model_id,
        "revision": args.revision,
        "runtime": {"backend": "onnxruntime", "device": providers[0] if providers else "cpu"},
        "metrics": {
            "coldInitMs": result.get("coldInitMs"),
            "warmInitMs": result.get("warmInitMs"),
            "singleImageLatencyMs": result.get("singleImageLatencyMs"),
            "batchLatencyMs": result.get("batchLatencyMs"),
            "memoryMb": result.get("memoryMb"),
            "errorRate": result.get("errorRate"),
            "invalidOutputFrequency": result.get("invalidOutputFrequency"),
            "repeatability": result.get("repeatability"),
        },
        "status": result.get("status"),
        "blocker": result.get("blocker"),
        "mock": bool(args.mock),
        "artifactAvailable": result.get("status") == "ok",
    }
    out_path = Path(args.out)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    print(json.dumps(manifest, indent=2))


if __name__ == "__main__":
    main()
