#!/usr/bin/env python3
"""PornGuard AI model benchmark harness (Sprint 19).

Measures real ONNX inference when an approved local artifact is available.
Does not fabricate measurements when the artifact or runtime is missing.
"""

import argparse
import hashlib
import json
import statistics
import time
from pathlib import Path

try:
    import numpy as np
except Exception as exc:
    np = None
    _NP_ERR = str(exc)
else:
    _NP_ERR = None

try:
    import onnxruntime as ort
except Exception as exc:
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


def _sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def _percentile(sorted_vals, p):
    if not sorted_vals:
        return None
    if len(sorted_vals) == 1:
        return sorted_vals[0]
    k = (len(sorted_vals) - 1) * (p / 100.0)
    f = int(k)
    c = min(f + 1, len(sorted_vals) - 1)
    if f == c:
        return sorted_vals[f]
    return sorted_vals[f] + (sorted_vals[c] - sorted_vals[f]) * (k - f)


def benchmark(model_path, shape, runs, warmup, providers, preprocessing):
    if np is None:
        return {"status": "blocked", "blocker": f"numpy-unavailable: {_NP_ERR}"}
    if ort is None:
        return {"status": "blocked", "blocker": f"onnxruntime-unavailable: {_ORT_ERR}"}
    p = Path(model_path)
    if not p.is_file():
        return {"status": "blocked", "blocker": f"artifact-not-found: {model_path}"}

    artifact_sha256 = _sha256_file(str(p))
    artifact_size = p.stat().st_size

    cold_start = time.perf_counter()
    try:
        sess = ort.InferenceSession(str(p), providers=providers)
    except Exception as exc:
        return {"status": "error", "blocker": f"session-create-failed: {exc}"}
    cold_init_ms = (time.perf_counter() - cold_start) * 1000.0

    inp = sess.get_inputs()[0]
    out_specs = [{"name": o.name, "shape": list(o.shape), "type": o.type} for o in sess.get_outputs()]
    rng = np.random.RandomState(42)
    x = rng.randn(*shape).astype("float32")

    # Warmup runs (actually executed).
    for _ in range(max(0, warmup)):
        try:
            sess.run(None, {inp.name: x})
        except Exception:
            pass

    # First inference (post-warmup) timed separately.
    t0 = time.perf_counter()
    try:
        first_out = sess.run(None, {inp.name: x})
        first_inference_ms = (time.perf_counter() - t0) * 1000.0
    except Exception as exc:
        return {"status": "error", "blocker": f"first-inference-failed: {exc}"}

    first_output_valid = True
    for o in first_out:
        arr = np.asarray(o)
        if arr.size == 0 or not np.all(np.isfinite(arr)):
            first_output_valid = False

    latencies = []
    errors = 0
    invalid = 0
    peak_mem = _mem_mb()
    for _ in range(runs):
        t0 = time.perf_counter()
        try:
            out = sess.run(None, {inp.name: x})
            dt = (time.perf_counter() - t0) * 1000.0
            latencies.append(dt)
            for o in out:
                arr = np.asarray(o)
                if arr.size == 0 or not np.all(np.isfinite(arr)):
                    invalid += 1
        except Exception:
            errors += 1
        m = _mem_mb()
        if m is not None and (peak_mem is None or m > peak_mem):
            peak_mem = m

    # batch latency
    batch_x = np.random.RandomState(7).randn(4, *shape[1:]).astype("float32")
    t0 = time.perf_counter()
    try:
        sess.run(None, {inp.name: batch_x})
        batch_latency_ms = (time.perf_counter() - t0) * 1000.0
    except Exception:
        batch_latency_ms = None

    if latencies:
        srt = sorted(latencies)
        single = {
            "mean": round(statistics.mean(latencies), 3),
            "median": round(statistics.median(latencies), 3),
            "min": round(min(latencies), 3),
            "max": round(max(latencies), 3),
            "stdev": round(statistics.pstdev(latencies), 3) if len(latencies) > 1 else 0.0,
            "p95": round(_percentile(srt, 95), 3) if len(latencies) >= 20 else None,
            "p99": round(_percentile(srt, 99), 3) if len(latencies) >= 20 else None,
        }
    else:
        single = None

    error_rate = (errors / max(1, runs))
    invalid_freq = (invalid / max(1, runs))

    if latencies and statistics.mean(latencies) > 0:
        cv = statistics.pstdev(latencies) / statistics.mean(latencies)
        repeatability = round(max(0.0, min(1.0, 1.0 - cv)), 4)
    else:
        repeatability = None

    return {
        "status": "ok",
        "blocker": None,
        "artifactSha256": artifact_sha256,
        "artifactSizeBytes": artifact_size,
        "providers": sess.get_providers() if hasattr(sess, "get_providers") else providers,
        "inputName": inp.name,
        "inputShape": list(inp.shape),
        "outputSpecs": out_specs,
        "preprocessing": preprocessing,
        "syntheticTensorBenchmark": True,
        "imagePreprocessingBenchmark": "not-run",
        "coldInitMs": round(cold_init_ms, 3),
        "firstInferenceMs": round(first_inference_ms, 3),
        "firstOutputValid": first_output_valid,
        "warmupRuns": warmup,
        "warmInitMs": None,
        "singleImageLatencyMs": single,
        "batchLatencyMs": (round(batch_latency_ms, 3) if batch_latency_ms is not None else None),
        "memoryMb": _mem_mb(),
        "peakMemoryMb": peak_mem,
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
    ap.add_argument("--warmup", type=int, default=5)
    ap.add_argument("--providers", default="CPUExecutionProvider")
    ap.add_argument("--preprocessing", default="random-normal-tensor")
    ap.add_argument("--out", required=True)
    ap.add_argument("--mock", action="store_true")
    args = ap.parse_args()

    shape = [int(x) for x in args.shape.split(",")]
    providers = [p.strip() for p in args.providers.split(",") if p.strip()]

    result = benchmark(args.model_path, shape, args.runs, args.warmup, providers, args.preprocessing)
    manifest = {
        "candidateId": args.candidate_id,
        "modelId": args.model_id,
        "revision": args.revision,
        "runtime": {"backend": "onnxruntime", "device": providers[0] if providers else "cpu"},
        "artifactSha256": result.get("artifactSha256"),
        "artifactSizeBytes": result.get("artifactSizeBytes"),
        "metrics": {
            "coldInitMs": result.get("coldInitMs"),
            "firstInferenceMs": result.get("firstInferenceMs"),
            "singleImageLatencyMs": result.get("singleImageLatencyMs"),
            "batchLatencyMs": result.get("batchLatencyMs"),
            "memoryMb": result.get("memoryMb"),
            "peakMemoryMb": result.get("peakMemoryMb"),
            "errorRate": result.get("errorRate"),
            "invalidOutputFrequency": result.get("invalidOutputFrequency"),
            "repeatability": result.get("repeatability"),
        },
        "status": result.get("status"),
        "blocker": result.get("blocker"),
        "mock": bool(args.mock),
        "artifactAvailable": result.get("status") == "ok",
        "preprocessing": result.get("preprocessing"),
        "syntheticTensorBenchmark": result.get("syntheticTensorBenchmark", False),
        "imagePreprocessingBenchmark": result.get("imagePreprocessingBenchmark"),
        "warmupRuns": result.get("warmupRuns"),
        "outputSpecs": result.get("outputSpecs"),
    }
    out_path = Path(args.out)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    print(json.dumps(manifest, indent=2))


if __name__ == "__main__":
    main()
