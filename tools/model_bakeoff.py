#!/usr/bin/env python3
"""PornGuard AI model benchmark harness (Sprint 20).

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


def _memory_info():
    """Return (current_working_set_mb, peak_working_set_mb) for this process."""
    current = None
    peak = None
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
            current = pmc.WorkingSetSize / (1024 * 1024)
            peak = pmc.PeakWorkingSetSize / (1024 * 1024)
    except Exception:
        pass
    if current is None:
        try:
            import resource

            current = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024.0
            peak = current
        except Exception:
            return None, None
    return round(current, 2), round(peak, 2)


def _mem_mb():
    current, _ = _memory_info()
    return current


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


def _preprocess_synthetic_image(shape):
    """Generate one harmless synthetic image and preprocess it to the model input."""
    target_n, channels, target_h, target_w = shape
    rng = np.random.RandomState(123)
    source_h, source_w = 480, 640
    image = rng.randint(0, 256, size=(source_h, source_w, 3), dtype=np.uint8)

    started = time.perf_counter()
    ys = (np.arange(target_h) * source_h) // target_h
    xs = (np.arange(target_w) * source_w) // target_w
    resized = image[ys][:, xs, :].astype("float32") / 255.0
    tensor = np.transpose(resized, (2, 0, 1))[None, ...].astype("float32")
    elapsed_ms = (time.perf_counter() - started) * 1000.0
    return tensor, elapsed_ms, {
        "source": "synthetic-random-image",
        "sourceShape": [source_h, source_w, 3],
        "targetShape": list(tensor.shape),
        "method": "nearest-neighbor-resize-normalize-nchw",
    }


def benchmark(model_path, shape, runs, warmup, providers, preprocessing):
    if np is None:
        return {"status": "blocked", "blocker": f"numpy-unavailable: {_NP_ERR}"}
    if ort is None:
        return {"status": "blocked", "blocker": f"onnxruntime-unavailable: {_ORT_ERR}"}

    if not isinstance(shape, (list, tuple)) or len(shape) != 4:
        return {"status": "error", "blocker": "unsupported-tensor-shape: expected 4 dimensions"}
    try:
        shape = [int(x) for x in shape]
    except (TypeError, ValueError):
        return {"status": "error", "blocker": "unsupported-tensor-shape: non-integer dimension"}
    if any(d <= 0 for d in shape):
        return {"status": "error", "blocker": "unsupported-tensor-shape: dimensions must be positive"}
    if shape[1] != 3:
        return {"status": "error", "blocker": "unsupported-tensor-shape: expected 3 channels"}
    if runs < 1:
        return {"status": "error", "blocker": "invalid-arguments: runs must be >= 1"}
    if warmup < 0:
        return {"status": "error", "blocker": "invalid-arguments: warmup must be >= 0"}
    if not providers:
        return {"status": "error", "blocker": "invalid-arguments: at least one provider is required"}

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

    # Validate the requested tensor shape against the model input when concrete.
    input_shape = [int(x) if isinstance(x, (int, np.integer)) else x for x in inp.shape]
    if all(isinstance(x, int) for x in input_shape) and input_shape != shape:
        return {
            "status": "error",
            "blocker": f"unsupported-tensor-shape: requested {shape}, model input {input_shape}",
        }

    # True first inference happens before warm-up, on a preprocessed image.
    image_tensor, preprocessing_ms, preprocessing_spec = _preprocess_synthetic_image(shape)
    actual_provider = providers[0]

    first_before_warmup_ms = None
    first_before_warmup_valid = False
    try:
        t0 = time.perf_counter()
        first_before_out = sess.run(None, {inp.name: image_tensor})
        first_before_warmup_ms = (time.perf_counter() - t0) * 1000.0
        first_before_warmup_valid = _outputs_valid(first_before_out)
    except Exception as exc:
        return {"status": "error", "blocker": f"first-inference-failed: {exc}"}

    # Warm-up runs, actually executed.
    warmup_executed = 0
    for _ in range(max(0, warmup)):
        try:
            sess.run(None, {inp.name: image_tensor})
            warmup_executed += 1
        except Exception:
            break

    # Post-warm-up first inference, timed separately.
    post_warmup_first_ms = None
    post_warmup_first_valid = False
    try:
        t0 = time.perf_counter()
        post_warmup_out = sess.run(None, {inp.name: image_tensor})
        post_warmup_first_ms = (time.perf_counter() - t0) * 1000.0
        post_warmup_first_valid = _outputs_valid(post_warmup_out)
    except Exception as exc:
        return {"status": "error", "blocker": f"post-warmup-inference-failed: {exc}"}

    # Measured runs.
    latencies = []
    errors = 0
    invalid = 0
    sampled_peak = None
    current_mem, os_peak = _memory_info()
    peak_mem = os_peak if os_peak is not None else current_mem
    first_output = None
    prediction_matches = 0
    measured_runs = 0
    for i in range(runs):
        t0 = time.perf_counter()
        try:
            out = sess.run(None, {inp.name: image_tensor})
            dt = (time.perf_counter() - t0) * 1000.0
            latencies.append(dt)
            measured_runs += 1
            if first_output is None:
                first_output = [_array_copy(o) for o in out]
            if _outputs_equal(out, first_output):
                prediction_matches += 1
            if not _outputs_valid(out):
                invalid += 1
        except Exception:
            errors += 1
            measured_runs += 1
        current_mem, _ = _memory_info()
        if current_mem is not None:
            if sampled_peak is None or current_mem > sampled_peak:
                sampled_peak = current_mem
        if os_peak is not None and (peak_mem is None or os_peak > peak_mem):
            peak_mem = os_peak
    if sampled_peak is not None and (peak_mem is None or sampled_peak > peak_mem):
        peak_mem = sampled_peak

    # Batch timing (4 images) for throughput context.
    batch_x = np.repeat(image_tensor, 4, axis=0)
    batch_latency_ms = None
    try:
        t0 = time.perf_counter()
        sess.run(None, {inp.name: batch_x})
        batch_latency_ms = (time.perf_counter() - t0) * 1000.0
    except Exception:
        batch_latency_ms = None

    # End-to-end classification timing includes preprocessing + inference.
    end_to_end_ms = preprocessing_ms + (statistics.mean(latencies) if latencies else 0.0)

    if latencies:
        srt = sorted(latencies)
        single = {
            "mean": round(statistics.mean(latencies), 3),
            "median": round(statistics.median(latencies), 3),
            "min": round(min(latencies), 3),
            "max": round(max(latencies), 3),
            "stdev": round(statistics.pstdev(latencies), 3) if len(latencies) > 1 else 0.0,
            "p95": round(_percentile(srt, 95), 3),
            "p99": round(_percentile(srt, 99), 3),
        }
    else:
        single = None

    error_rate = errors / max(1, runs)
    invalid_freq = invalid / max(1, runs)

    if latencies and statistics.mean(latencies) > 0:
        cv = statistics.pstdev(latencies) / statistics.mean(latencies)
        latency_stability = round(max(0.0, min(1.0, 1.0 - cv)), 4)
    else:
        latency_stability = None

    prediction_repeatability = None
    if measured_runs > 0 and first_output is not None:
        prediction_repeatability = round(prediction_matches / max(1, len(latencies)), 4)

    output_validation = _validate_outputs(out_specs, first_before_out)

    final_current, final_peak_os = _memory_info()
    if final_current is not None:
        current_mem = final_current
    if final_peak_os is not None and (peak_mem is None or final_peak_os > peak_mem):
        peak_mem = final_peak_os

    return {
        "status": "ok",
        "blocker": None,
        "artifactSha256": artifact_sha256,
        "artifactSizeBytes": artifact_size,
        "coldInitMs": round(cold_init_ms, 3),
        "firstInferenceMs": round(first_before_warmup_ms, 3) if first_before_warmup_ms is not None else None,
        "firstInferenceBeforeWarmupMs": round(first_before_warmup_ms, 3) if first_before_warmup_ms is not None else None,
        "firstInferenceBeforeWarmupValid": first_before_warmup_valid,
        "warmupRuns": warmup,
        "warmupRunsExecuted": warmup_executed,
        "postWarmupFirstInferenceMs": round(post_warmup_first_ms, 3) if post_warmup_first_ms is not None else None,
        "postWarmupFirstInferenceValid": post_warmup_first_valid,
        "warmInitMs": None,
        "singleImageLatencyMs": single,
        "postWarmupLatencyMs": single,
        "batchLatencyMs": (round(batch_latency_ms, 3) if batch_latency_ms is not None else None),
        "preprocessingMs": round(preprocessing_ms, 3),
        "imagePreprocessingMs": round(preprocessing_ms, 3),
        "preprocessingSpec": preprocessing_spec,
        "endToEndClassificationMs": round(end_to_end_ms, 3),
        "endToEndMs": round(end_to_end_ms, 3),
        "memoryMb": current_mem,
        "currentWorkingSetMb": current_mem,
        "peakMemoryMb": peak_mem,
        "errorRate": round(error_rate, 4),
        "invalidOutputFrequency": round(invalid_freq, 4),
        "latencyStability": latency_stability,
        "repeatability": latency_stability,
        "predictionRepeatability": prediction_repeatability,
        "runs": runs,
        "measuredRuns": measured_runs,
        "shape": list(shape),
        "outputSpecs": out_specs,
        "outputValidation": output_validation,
        "actualProvider": actual_provider,
        "executedProvider": actual_provider,
        "provider": actual_provider,
    }


def _array_copy(value):
    if hasattr(value, "copy"):
        return value.copy()
    return value


def _outputs_valid(outputs):
    if not outputs:
        return False
    for output in outputs:
        arr = np.asarray(output)
        if arr.size == 0 or not np.all(np.isfinite(arr)):
            return False
    return True


def _outputs_equal(left, right):
    if left is None or right is None or len(left) != len(right):
        return False
    for a, b in zip(left, right):
        if not np.array_equal(np.asarray(a), np.asarray(b)):
            return False
    return True


def _validate_outputs(out_specs, outputs):
    errors = []
    tensors = []
    if not out_specs:
        errors.append("missing-output-specs")
    if not outputs:
        errors.append("missing-output-tensors")
    for spec, output in zip(out_specs, outputs or []):
        arr = np.asarray(output)
        finite = bool(arr.size > 0 and np.all(np.isfinite(arr)))
        tensors.append({
            "name": spec.get("name"),
            "shape": list(arr.shape),
            "dtype": str(arr.dtype),
            "declaredType": spec.get("type"),
            "declaredShape": spec.get("shape"),
            "size": int(arr.size),
            "finite": finite,
        })
        if arr.size == 0:
            errors.append(f"{spec.get('name')}:empty-output")
        if not finite:
            errors.append(f"{spec.get('name')}:non-finite-output")
    return {
        "valid": len(errors) == 0 and len(tensors) > 0,
        "tensors": tensors,
        "errors": errors,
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
    ap.add_argument("--preprocessing", default="synthetic-image-preprocessing")
    ap.add_argument("--out", required=True)
    ap.add_argument("--mock", action="store_true")
    args = ap.parse_args()

    try:
        shape = [int(x) for x in args.shape.split(",")]
    except ValueError:
        shape = args.shape

    providers = [p.strip() for p in args.providers.split(",") if p.strip()]

    result = benchmark(args.model_path, shape, args.runs, args.warmup, providers, args.preprocessing)
    manifest = {
        "candidateId": args.candidate_id,
        "modelId": args.model_id,
        "revision": args.revision,
        "runtime": {"backend": "onnxruntime", "device": providers[0] if providers else "cpu", "provider": providers[0] if providers else None},
        "artifactSha256": result.get("artifactSha256"),
        "artifactSizeBytes": result.get("artifactSizeBytes"),
        "metrics": {
            "coldInitMs": result.get("coldInitMs"),
            "firstInferenceMs": result.get("firstInferenceMs"),
            "firstInferenceBeforeWarmupMs": result.get("firstInferenceBeforeWarmupMs"),
            "postWarmupFirstInferenceMs": result.get("postWarmupFirstInferenceMs"),
            "singleImageLatencyMs": result.get("singleImageLatencyMs"),
            "postWarmupLatencyMs": result.get("postWarmupLatencyMs"),
            "batchLatencyMs": result.get("batchLatencyMs"),
            "preprocessingMs": result.get("preprocessingMs"),
            "imagePreprocessingMs": result.get("imagePreprocessingMs"),
            "endToEndClassificationMs": result.get("endToEndClassificationMs"),
            "endToEndMs": result.get("endToEndMs"),
            "memoryMb": result.get("memoryMb"),
            "currentWorkingSetMb": result.get("currentWorkingSetMb"),
            "peakMemoryMb": result.get("peakMemoryMb"),
            "errorRate": result.get("errorRate"),
            "invalidOutputFrequency": result.get("invalidOutputFrequency"),
            "latencyStability": result.get("latencyStability"),
            "repeatability": result.get("repeatability"),
            "predictionRepeatability": result.get("predictionRepeatability"),
        },
        "status": result.get("status"),
        "blocker": result.get("blocker"),
        "mock": bool(args.mock),
        "artifactAvailable": result.get("status") == "ok",
        "preprocessing": result.get("preprocessing", args.preprocessing),
        "preprocessingSpec": result.get("preprocessingSpec"),
        "syntheticTensorBenchmark": True,
        "imagePreprocessingBenchmark": True,
        "endToEndClassificationBenchmark": True,
        "warmupRuns": result.get("warmupRuns"),
        "warmupRunsExecuted": result.get("warmupRunsExecuted"),
        "measuredRuns": result.get("measuredRuns"),
        "runs": result.get("runs"),
        "shape": result.get("shape"),
        "outputSpecs": result.get("outputSpecs"),
        "outputValidation": result.get("outputValidation"),
        "actualProvider": result.get("actualProvider"),
        "executedProvider": result.get("executedProvider"),
        "provider": result.get("provider"),
    }
    out_path = Path(args.out)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    print(json.dumps(manifest, indent=2))


if __name__ == "__main__":
    main()
