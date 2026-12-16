"""Comparable Edge benchmark: frozen v0.14.1 vs OwenElliott XS.

Research only. It alternates the two models in separate fresh Edge processes
and temporary profiles for at least five repetitions, using one probe script,
one warm-up protocol and one synthetic picture generator. Writes
tools/model_research/owen_benchmark_report.json (aggregate only).

Measured per run:
  * cold model load (local extension fetch + byte read + ONNX session create);
  * first inference after the model is loaded (total and ONNX run portion);
  * warm median, p95 (nearest-rank) and maximum over measured warm scans;
  * peak total Edge process-tree memory (sum of per-process peaks);
  * incremental model memory (process-tree working set and private delta vs
    the probe page before model load);
  * errors and output consistency (within and across runs).

Harmless synthetic picture only. No network. No production file is changed.
No acceptance threshold is approved here; ratios are information only.

    python tools/model_research/owen_benchmark.py --weights-dir C:/Temp/pg-owen
"""

from __future__ import annotations

import argparse
import asyncio
import json
import os
import shutil
import statistics
import sys
import tempfile
import time

HERE = os.path.dirname(os.path.abspath(__file__))
TOOLS = os.path.dirname(HERE)
EVAL = os.path.join(TOOLS, "eval")
for path in (HERE, EVAL, TOOLS):
    if path not in sys.path:
        sys.path.insert(0, path)

import qual_common as qc  # noqa: E402

DEFAULT_OUT = os.path.join(HERE, "owen_benchmark_report.json")
MODELS = ("v0.14.1", "owen-xs")


def number(value):
    return isinstance(value, (int, float)) and float(value) == float(value)


def max_pair_difference(values_a: list, values_b: list) -> float | None:
    if len(values_a) != len(values_b) or not values_a:
        return None
    return max(abs(float(a) - float(b)) for a, b in zip(values_a, values_b))


async def benchmark_single(
    model_id: str,
    ext_dir: str,
    expected_name: str,
    run_root: str,
    warmup: int,
    warm_count: int,
) -> dict:
    browser = qc.bs.new_browser(run_root, ext_dir, True, True)
    result = {"model_id": model_id, "ok": False, "error": None}
    try:
        session, _target_id, _ext_id = await qc.open_probe_page(browser, expected_name)
        await asyncio.sleep(0.5)
        page_tree = qc.process_tree_snapshot(browser.process.pid)
        page_heap = await qc.cdp_heap(browser, session)
        b64 = await browser.evaluate("window.__perfImage(640, 480, 1)", session)

        load_info = await browser.evaluate(f"window.__loadModel({json.dumps(model_id)})", session)
        await asyncio.sleep(0.2)
        loaded_tree = qc.process_tree_snapshot(browser.process.pid)
        loaded_heap = await qc.cdp_heap(browser, session)

        first = await browser.evaluate(
            f"window.__classify({json.dumps(model_id)}, {json.dumps(b64)}, 'image/jpeg')",
            session,
        )
        await asyncio.sleep(0.1)
        first_tree = qc.process_tree_snapshot(browser.process.pid)
        first_heap = await qc.cdp_heap(browser, session)

        bench = await browser.evaluate(
            f"window.__warmBench({json.dumps(model_id)}, {json.dumps(b64)}, 'image/jpeg', {warmup}, {warm_count})",
            session,
        )
        await asyncio.sleep(0.2)
        warm_tree = qc.process_tree_snapshot(browser.process.pid)
        warm_heap = await qc.cdp_heap(browser, session)

        parity = None
        if model_id == "v0.14.1":
            parity = await browser.evaluate(
                f"window.__verifyBaselineParity({json.dumps(b64)}, 'image/jpeg')", session
            )

        totals = [float(v) for v in (bench.get("total_ms") or [])]
        infs = [float(v) for v in (bench.get("inference_ms") or [])]
        signatures = [str(v) for v in (bench.get("signatures") or [])]
        errors = {
            "load": 0,
            "first_inference": 0,
            "warmup": int(bench.get("warmup_errors") or 0),
            "measured": int(bench.get("errors") or 0),
            "parity": 0 if (parity is None or parity.get("status") == "PASS") else 1,
        }
        errors_count = sum(errors.values())
        first_output = first.get("output") or {}
        warm_first_signature = signatures[0] if signatures else None
        warm_last_signature = signatures[-1] if signatures else None
        memory_ok = (
            page_tree.get("status") == "MEASURED"
            and loaded_tree.get("status") == "MEASURED"
            and warm_tree.get("status") == "MEASURED"
        )

        def mem_delta(a, b):
            if memory_ok and number(a) and number(b):
                return round(float(b) - float(a), 1)
            return None

        result.update(
            {
                "ok": bool(
                    bench.get("completed") == warm_count
                    and errors_count == 0
                    and len(totals) == warm_count
                    and len(infs) == warm_count
                    and number(load_info.get("load_ms"))
                    and number(first.get("total_ms"))
                ),
                "errors": errors,
                "errors_count": errors_count,
                "load": {
                    "load_ms": load_info.get("load_ms"),
                    "fetch_ms": load_info.get("fetch_ms"),
                    "session_create_ms": load_info.get("session_create_ms"),
                    "total_ms": load_info.get("total_ms"),
                    "input_names": load_info.get("input_names"),
                    "output_names": load_info.get("output_names"),
                },
                "first_inference": {
                    "total_ms": first.get("total_ms"),
                    "inference_ms": first.get("inference_ms"),
                    "decode_ms": first.get("decode_ms"),
                    "preprocess_ms": first.get("preprocess_ms"),
                    "postprocess_ms": first.get("postprocess_ms"),
                    "output": first_output,
                    "signature": first.get("signature"),
                },
                "warm": {
                    "warmup": warmup,
                    "requested": warm_count,
                    "completed": bench.get("completed"),
                    "errors": bench.get("errors"),
                    "total_ms": totals,
                    "inference_ms": infs,
                    "unique_signatures": bench.get("unique_signatures"),
                    "first_signature": warm_first_signature,
                    "last_signature": warm_last_signature,
                    "first_output": bench.get("first_output"),
                    "last_output": bench.get("last_output"),
                    "median_total_ms": qc.round2(statistics.median(totals)) if totals else None,
                    "p95_total_ms": qc.round2(qc.percentile_nearest_rank(totals, 0.95))
                    if totals
                    else None,
                    "max_total_ms": qc.round2(max(totals)) if totals else None,
                    "median_inference_ms": qc.round2(statistics.median(infs)) if infs else None,
                    "p95_inference_ms": qc.round2(qc.percentile_nearest_rank(infs, 0.95))
                    if infs
                    else None,
                    "max_inference_ms": qc.round2(max(infs)) if infs else None,
                },
                "memory": {
                    "page_no_model": {"process_tree": page_tree, "js_heap": page_heap},
                    "after_model_load": {"process_tree": loaded_tree, "js_heap": loaded_heap},
                    "after_first_inference": {"process_tree": first_tree, "js_heap": first_heap},
                    "after_warm": {"process_tree": warm_tree, "js_heap": warm_heap},
                    "incremental_model_ws_mb": mem_delta(
                        page_tree.get("working_set_mb"), loaded_tree.get("working_set_mb")
                    ),
                    "incremental_model_private_mb": mem_delta(
                        page_tree.get("private_mb"), loaded_tree.get("private_mb")
                    ),
                    "incremental_warm_ws_mb": mem_delta(
                        page_tree.get("working_set_mb"), warm_tree.get("working_set_mb")
                    ),
                    "incremental_warm_private_mb": mem_delta(
                        page_tree.get("private_mb"), warm_tree.get("private_mb")
                    ),
                    "peak_total_process_tree_mb": warm_tree.get("peak_working_set_total_mb"),
                    "settled_working_set_mb": warm_tree.get("working_set_mb"),
                    "settled_private_mb": warm_tree.get("private_mb"),
                    "js_heap_after_warm_mb": (
                        warm_heap.get("used_mb") if warm_heap.get("status") == "MEASURED" else None
                    ),
                },
                "parity": parity,
                "model_load_ms": load_info.get("load_ms"),
                "first_inference_total_ms": first.get("total_ms"),
                "first_inference_onnx_ms": first.get("inference_ms"),
                "warm_median_total_ms": qc.round2(statistics.median(totals)) if totals else None,
                "warm_p95_total_ms": qc.round2(qc.percentile_nearest_rank(totals, 0.95))
                if totals
                else None,
                "warm_max_total_ms": qc.round2(max(totals)) if totals else None,
                "warm_median_inference_ms": qc.round2(statistics.median(infs)) if infs else None,
                "warm_p95_inference_ms": qc.round2(qc.percentile_nearest_rank(infs, 0.95))
                if infs
                else None,
                "warm_max_inference_ms": qc.round2(max(infs)) if infs else None,
                "peak_total_process_tree_mb": warm_tree.get("peak_working_set_total_mb"),
                "settled_working_set_mb": warm_tree.get("working_set_mb"),
                "incremental_model_ws_mb": mem_delta(
                    page_tree.get("working_set_mb"), loaded_tree.get("working_set_mb")
                ),
                "incremental_model_private_mb": mem_delta(
                    page_tree.get("private_mb"), loaded_tree.get("private_mb")
                ),
                "incremental_warm_ws_mb": mem_delta(
                    page_tree.get("working_set_mb"), warm_tree.get("working_set_mb")
                ),
                "incremental_warm_private_mb": mem_delta(
                    page_tree.get("private_mb"), warm_tree.get("private_mb")
                ),
                "js_heap_after_warm_mb": (
                    warm_heap.get("used_mb") if warm_heap.get("status") == "MEASURED" else None
                ),
                "run_consistent": bool(
                    (bench.get("unique_signatures") == 1)
                    and (first.get("signature") == warm_first_signature)
                ),
            }
        )
        if model_id == "v0.14.1" and parity and parity.get("status") != "PASS":
            result["ok"] = False
            result["error"] = "baseline adapter parity check failed"
    except Exception as exc:  # noqa: BLE001
        result["error"] = qc.safe_error(exc)
        result["ok"] = False
    finally:
        qc.bs.stop(browser)
    return result


def consistency_summary(runs: list[dict], model_id: str) -> dict:
    valid = [run for run in runs if run.get("ok") and run.get("first_inference")]
    within = bool(valid) and all(bool(run.get("run_consistent")) for run in valid)
    first_signatures = [str((run.get("first_inference") or {}).get("signature")) for run in valid]
    unique_first = len(set(first_signatures))
    max_probability_difference = None
    max_score_difference = None
    top_labels = []
    verdicts = []
    if valid:
        outputs = [run["first_inference"]["output"] for run in valid]
        if model_id == "owen-xs":
            vectors = [out.get("probabilities") or [] for out in outputs]
            for i in range(len(vectors)):
                for j in range(i + 1, len(vectors)):
                    diff = max_pair_difference(vectors[i], vectors[j])
                    if diff is not None:
                        max_probability_difference = max(
                            max_probability_difference or 0.0, diff
                        )
            top_labels = [out.get("top_label") for out in outputs]
            across = (
                unique_first == 1
                and all(label == top_labels[0] for label in top_labels)
                and (max_probability_difference is None or max_probability_difference <= 1e-6)
            )
        else:
            for key in ("explicit_score", "suggestive_score"):
                values = [float(out.get(key, 0.0)) for out in outputs]
                span = max(values) - min(values) if values else 0.0
                max_score_difference = max(max_score_difference or 0.0, span)
            verdicts = [out.get("verdict") for out in outputs]
            across = unique_first == 1 and all(v == verdicts[0] for v in verdicts)
    else:
        across = False
    return {
        "within_run_identical": within,
        "across_runs_identical": bool(across),
        "unique_first_signatures": unique_first,
        "max_probability_difference_across_runs": (
            round(max_probability_difference, 12)
            if max_probability_difference is not None
            else None
        ),
        "max_score_difference_across_runs": (
            round(max_score_difference, 12) if max_score_difference is not None else None
        ),
        "first_top_labels": sorted({str(v) for v in top_labels}) if top_labels else None,
        "first_verdicts": sorted({str(v) for v in verdicts}) if verdicts else None,
        "definition": (
            "same signature within each run (rounded probabilities to 8 decimals for Owen; "
            "verdict and scores for v0.14.1); across fresh runs same first signature and "
            "probability difference <= 1e-6 for Owen or identical verdict/scores for v0.14.1"
        ),
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Comparable Owen XS vs v0.14.1 Edge benchmark")
    parser.add_argument("--weights-dir", default=qc.DEFAULT_WEIGHTS)
    parser.add_argument("--out", default=DEFAULT_OUT)
    parser.add_argument("--repetitions", type=int, default=5)
    parser.add_argument("--warmup", type=int, default=5)
    parser.add_argument("--warm", type=int, default=25)
    args = parser.parse_args()
    if args.repetitions < 5:
        parser.error("use at least 5 alternating repetitions")
    if args.warmup < 1 or args.warm < 1:
        parser.error("warmup and warm must be at least 1")

    qc.verify_owen_weights(args.weights_dir)
    expected_name = qc.probe_manifest_name()
    work_root = tempfile.mkdtemp(prefix="pg-owen-benchmark-")
    runs = {model: [] for model in MODELS}
    order_log = []
    try:
        ext_dir = qc.build_qual_extension(work_root, args.weights_dir)
        for index in range(args.repetitions):
            order = list(MODELS) if index % 2 == 0 else list(reversed(MODELS))
            order_log.append({"repetition": index + 1, "order": order})
            for model_id in order:
                run_root = tempfile.mkdtemp(
                    prefix=f"pg-bench-{model_id.replace('.', '')}-{index}-", dir=work_root
                )
                print(f"repetition {index + 1}/{args.repetitions}: {model_id}", flush=True)
                result = asyncio.run(
                    benchmark_single(
                        model_id,
                        ext_dir,
                        expected_name,
                        run_root,
                        args.warmup,
                        args.warm,
                    )
                )
                result["run"] = index + 1
                result["order_position"] = order.index(model_id) + 1
                runs[model_id].append(result)
                print(
                    f"  ok={result.get('ok')} load={result.get('model_load_ms')} "
                    f"first={result.get('first_inference_total_ms')} "
                    f"warm_med={result.get('warm_median_total_ms')} "
                    f"p95={result.get('warm_p95_total_ms')} "
                    f"peak_mb={result.get('peak_total_process_tree_mb')} "
                    f"error={result.get('error')}",
                    flush=True,
                )
                shutil.rmtree(run_root, ignore_errors=True)
    finally:
        shutil.rmtree(work_root, ignore_errors=True)

    summary_keys = (
        "model_load_ms",
        "first_inference_total_ms",
        "first_inference_onnx_ms",
        "warm_median_total_ms",
        "warm_p95_total_ms",
        "warm_max_total_ms",
        "warm_median_inference_ms",
        "warm_p95_inference_ms",
        "warm_max_inference_ms",
        "peak_total_process_tree_mb",
        "settled_working_set_mb",
        "incremental_model_ws_mb",
        "incremental_model_private_mb",
        "incremental_warm_ws_mb",
        "incremental_warm_private_mb",
        "js_heap_after_warm_mb",
        "errors_count",
    )
    summaries = {
        model: qc.summarize_runs(runs[model], summary_keys, 2) for model in MODELS
    }
    consistency = {
        model: consistency_summary(runs[model], model) for model in MODELS
    }
    metrics = (
        "model_load_ms",
        "first_inference_total_ms",
        "first_inference_onnx_ms",
        "warm_median_total_ms",
        "warm_p95_total_ms",
        "warm_max_total_ms",
        "warm_median_inference_ms",
        "warm_p95_inference_ms",
        "warm_max_inference_ms",
        "peak_total_process_tree_mb",
        "incremental_model_ws_mb",
        "incremental_model_private_mb",
    )
    comparison = {}
    for key in metrics:
        base = (summaries["v0.14.1"].get(key) or {}).get("median")
        owen = (summaries["owen-xs"].get(key) or {}).get("median")
        ratio = None
        if number(base) and number(owen) and abs(float(base)) >= 0.1:
            ratio = round(float(owen) / float(base), 3)
        comparison[key] = {
            "v0_14_1_median": base,
            "owen_xs_median": owen,
            "owen_over_baseline_ratio": ratio,
            "information_only": True,
            "note": "Research probe values. No production acceptance rule is approved.",
        }

    all_ok = all(run.get("ok") for model in MODELS for run in runs[model])
    errors_total = sum(int(run.get("errors_count") or 0) for model in MODELS for run in runs[model])
    report = {
        "schema": "pornguard-owen-benchmark-report/1",
        "date": time.strftime("%Y-%m-%d %H:%M:%S"),
        "browser": qc.edge_version(),
        "os": f"{sys.platform} {os.environ.get('PROCESSOR_IDENTIFIER', '')}".strip(),
        "runtime": "ONNX Runtime Web from the frozen v0.14.1 package, WASM, one thread, no WebGPU, no proxy",
        "status": "PASS" if all_ok and errors_total == 0 else "FAIL",
        "all_runs_ok": all_ok,
        "errors_total": errors_total,
        "repetitions": args.repetitions,
        "alternating_order": order_log,
        "models": {
            "v0.14.1": {
                "source": "frozen dist/pornguard-ai-0.14.1.zip extracted to a temporary research folder",
                "model_sha256": qc.BASELINE_MODEL_SHA,
                "model_bytes": qc.BASELINE_MODEL_BYTES,
                "model_type": "object detector (frozen baseline)",
            },
            "owen-xs": {
                "display_name": qc.owen_entry()["display_name"],
                "source_revision": qc.owen_entry()["source_revision"],
                "artifact": qc.owen_entry()["artifact"],
                "model_sha256": qc.OWEN_SHA,
                "model_bytes": qc.OWEN_BYTES,
                "model_type": "image classifier (3 classes)",
                "redistribution_status": "LICENSING REVIEW REQUIRED",
            },
        },
        "method": {
            "profile": "new temporary Edge profile and new Edge process for every model repetition, headless",
            "browser_flags": (
                "same flags as tools/browser_smoke.py; all DNS names mapped to 127.0.0.1; "
                "background networking disabled"
            ),
            "measurement_script": (
                "one qualification probe page and wrapper for both models; frozen v0.14.1 "
                "engine.js, policy.js and offscreen.js run from a temporary copy with only "
                "two extra exports for timing; parity against production classifyImage is checked"
            ),
            "picture": "canvas-drawn 640x480 gradient and shapes (same generator and seed as tools/eval/perf_probe.js)",
            "model_load": (
                "local extension fetch + byte read + ONNX InferenceSession.create before any "
                "inference; measured separately from inference"
            ),
            "first_inference": (
                "first classification after the model is loaded: decode + preprocess + ONNX run "
                "+ postprocess; total and ONNX run portion reported separately"
            ),
            "warm_protocol": (
                f"{args.warmup} warm-up classifications discarded, then {args.warm} measured "
                "classifications; median, nearest-rank p95 and maximum reported per run"
            ),
            "order": "models alternate order every repetition: baseline then Owen, then reversed, and so on",
            "memory": (
                "process-tree WorkingSetSize and PrivateUsage before load / after load / after warm; "
                "peak total is the sum of per-process PeakWorkingSetSize for live msedge processes; "
                "incremental model memory is the working set or private delta after session load "
                "relative to the probe page before load; all values include browser overhead"
            ),
            "output_consistency": (
                "within each run and across fresh runs; Owen XS probabilities to 8 decimals and "
                "top label; v0.14.1 verdict and explicit/suggestive scores"
            ),
            "limitations": [
                "Research probe, not the production offscreen message path; this is not a product speedup claim.",
                "Memory values include Edge browser, renderer, GPU and extension overhead; only deltas approximate added model memory.",
                "One harmless synthetic 640x480 picture; real photo/video behaviour is NOT TESTED.",
                "One machine, one Edge build, one-thread WASM, no WebGPU.",
                "Precision, recall, TP, FN and FNR are NOT MEASURED.",
                "No approved classifier threshold exists; no threshold is chosen or compared here.",
            ],
        },
        "summary": summaries,
        "output_consistency": consistency,
        "comparison_information_only": comparison,
        "runs": runs,
        "note": (
            "Research only. NOT PRODUCTION. Timings are research measurements, not a production "
            "speedup claim. Both models ran on the same hardware, OS, Edge build, runtime, warm-up "
            "protocol and measurement script."
        ),
    }
    qc.write_aggregate_report(report, args.out)
    print(f"status: {report['status']}  report: {os.path.relpath(args.out, os.path.dirname(HERE))}")
    for model in MODELS:
        s = summaries[model]
        print(
            f"{model}: load={((s.get('model_load_ms') or {}).get('median'))} ms, "
            f"first={((s.get('first_inference_total_ms') or {}).get('median'))} ms, "
            f"warm median={((s.get('warm_median_total_ms') or {}).get('median'))} ms, "
            f"p95={((s.get('warm_p95_total_ms') or {}).get('median'))} ms, "
            f"max={((s.get('warm_max_total_ms') or {}).get('median'))} ms, "
            f"peak total={((s.get('peak_total_process_tree_mb') or {}).get('median'))} MB, "
            f"incremental={((s.get('incremental_model_ws_mb') or {}).get('median'))} MB"
        )
    return 0 if report["status"] == "PASS" else 1


if __name__ == "__main__":
    sys.exit(main())
