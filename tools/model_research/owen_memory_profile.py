"""Profile memory used by Owen XS in real Microsoft Edge (headless).

Research only. It measures total Edge process-tree memory at separate stages,
reports incremental memory separately from total browser memory, and tracks
growth across repeated inference rounds and after releasing the ONNX session.
Writes tools/model_research/owen_memory_profile_report.json (aggregate only).

Stages:
  1. Edge open without the research extension or model.
  2. Extension and probe page open, model not loaded.
  3. After ONNX session load.
  4. After first inference.
  5. After repeated inference rounds.
  6. After disposing session resources and optional forced GC.
  7. After closing the probe page.

Harmless synthetic picture only. No network. No production file is changed.

    python tools/model_research/owen_memory_profile.py --weights-dir C:/Temp/pg-owen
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

DEFAULT_OUT = os.path.join(HERE, "owen_memory_profile_report.json")
MEMORY_FLAGS = ("--enable-precise-memory-info", "--js-flags=--expose-gc")


def flatten_state(state: dict) -> dict:
    tree = state.get("process_tree") or {}
    heap = state.get("js_heap") or {}
    return {
        "working_set_mb": tree.get("working_set_mb"),
        "private_mb": tree.get("private_mb"),
        "peak_total_mb": tree.get("peak_working_set_total_mb"),
        "processes": tree.get("processes"),
        "js_heap_used_mb": heap.get("used_mb"),
        "js_heap_total_mb": heap.get("total_mb"),
    }


async def state_now(browser, session=None) -> dict:
    tree = qc.process_tree_snapshot(browser.process.pid)
    heap = await qc.cdp_heap(browser, session) if session else {"status": "NOT_MEASURED"}
    return {"process_tree": tree, "js_heap": heap}


def delta(a, b, _key=""):
    if isinstance(a, (int, float)) and isinstance(b, (int, float)):
        return round(float(b) - float(a), 1)
    return None


async def edge_only_run(run_root: str) -> dict:
    browser = qc.launch_browser(run_root, None, True, MEMORY_FLAGS)
    try:
        await browser.connect()
        await asyncio.sleep(2.0)
        tree = qc.process_tree_snapshot(browser.process.pid)
        return {"ok": tree.get("status") == "MEASURED", "process_tree": tree}
    except Exception as exc:  # noqa: BLE001
        return {"ok": False, "error": qc.safe_error(exc)}
    finally:
        qc.bs.stop(browser)


async def staged_run(
    run_root: str,
    ext_dir: str,
    expected_name: str,
    rounds: int,
    scans_per_round: int,
    settle: float,
) -> dict:
    browser = qc.launch_browser(run_root, ext_dir, True, MEMORY_FLAGS)
    stages: dict = {}
    round_records: list[dict] = []
    try:
        session, target_id, _ext_id = await qc.open_probe_page(browser, expected_name)
        await asyncio.sleep(0.6)
        stages["page_no_model"] = await state_now(browser, session)
        page_info = await browser.evaluate("window.__memoryInfo()", session, await_promise=False)

        load_info = await browser.evaluate("window.__loadModel('owen-xs')", session)
        await asyncio.sleep(0.3)
        stages["model_loaded"] = await state_now(browser, session)

        b64 = await browser.evaluate("window.__perfImage(640, 480, 1)", session)
        first = await browser.evaluate(
            f"window.__classify('owen-xs', {json.dumps(b64)}, 'image/jpeg')", session
        )
        await asyncio.sleep(0.2)
        stages["after_first_inference"] = await state_now(browser, session)

        total_errors = 0
        for index in range(rounds):
            batch = await browser.evaluate(
                f"window.__warmBench('owen-xs', {json.dumps(b64)}, 'image/jpeg', 0, {scans_per_round})",
                session,
            )
            total_errors += int(batch.get("errors") or 0)
            totals = [float(v) for v in (batch.get("total_ms") or [])]
            state = await state_now(browser, session)
            flat = flatten_state(state)
            round_records.append(
                {
                    "round": index + 1,
                    "completed": batch.get("completed"),
                    "errors": batch.get("errors"),
                    "warm_median_ms": qc.round1(statistics.median(totals)) if totals else None,
                    "warm_max_ms": qc.round1(max(totals)) if totals else None,
                    "unique_signatures": batch.get("unique_signatures"),
                    "state": flat,
                }
            )
        stages["after_repeated_inference"] = await state_now(browser, session)

        dispose = await browser.evaluate("window.__dispose('owen-xs')", session)
        await asyncio.sleep(settle)
        stages["after_dispose_before_gc"] = await state_now(browser, session)
        gc_called = bool(
            await browser.evaluate("window.__gcIfAvailable()", session, await_promise=False)
        )
        await asyncio.sleep(1.0)
        stages["after_dispose_after_gc"] = await state_now(browser, session)

        await browser.send("Target.closeTarget", {"targetId": target_id})
        await asyncio.sleep(settle)
        stages["after_page_close"] = await state_now(browser, None)

        flat_stages = {name: flatten_state(state) for name, state in stages.items()}
        base = flat_stages["page_no_model"]
        loaded = flat_stages["model_loaded"]
        repeated = flat_stages["after_repeated_inference"]
        disposed = flat_stages["after_dispose_after_gc"]
        closed = flat_stages["after_page_close"]
        first_round = round_records[0]["state"] if round_records else {}
        last_round = round_records[-1]["state"] if round_records else {}
        deltas = {
            "extension_page_vs_edge_only_ws_mb": None,
            "extension_page_vs_edge_only_private_mb": None,
            "model_load_ws_delta_mb": delta(base.get("working_set_mb"), loaded.get("working_set_mb"), ""),
            "model_load_private_delta_mb": delta(base.get("private_mb"), loaded.get("private_mb"), ""),
            "model_load_heap_delta_mb": delta(
                base.get("js_heap_used_mb"), loaded.get("js_heap_used_mb"), ""
            ),
            "first_inference_ws_delta_mb": delta(
                base.get("working_set_mb"),
                flat_stages["after_first_inference"].get("working_set_mb"),
                "",
            ),
            "repeated_inference_ws_delta_mb": delta(
                base.get("working_set_mb"), repeated.get("working_set_mb"), ""
            ),
            "repeated_inference_private_delta_mb": delta(
                base.get("private_mb"), repeated.get("private_mb"), ""
            ),
            "repeated_inference_heap_delta_mb": delta(
                base.get("js_heap_used_mb"), repeated.get("js_heap_used_mb"), ""
            ),
            "first_to_last_round_ws_delta_mb": delta(
                first_round.get("working_set_mb"), last_round.get("working_set_mb"), ""
            ),
            "first_to_last_round_private_delta_mb": delta(
                first_round.get("private_mb"), last_round.get("private_mb"), ""
            ),
            "first_to_last_round_heap_delta_mb": delta(
                first_round.get("js_heap_used_mb"), last_round.get("js_heap_used_mb"), ""
            ),
            "dispose_after_gc_ws_delta_mb": delta(loaded.get("working_set_mb"), disposed.get("working_set_mb"), ""),
            "dispose_after_gc_private_delta_mb": delta(
                loaded.get("private_mb"), disposed.get("private_mb"), ""
            ),
            "page_close_ws_delta_mb": delta(base.get("working_set_mb"), closed.get("working_set_mb"), ""),
            "page_close_private_delta_mb": delta(base.get("private_mb"), closed.get("private_mb"), ""),
        }
        return {
            "ok": True,
            "first_inference": {
                "total_ms": first.get("total_ms"),
                "inference_ms": first.get("inference_ms"),
                "top_label": (first.get("output") or {}).get("top_label"),
                "probability_sum": (first.get("output") or {}).get("probability_sum"),
            },
            "load": load_info,
            "page_memory_hint": page_info,
            "stages": flat_stages,
            "rounds": round_records,
            "errors": total_errors,
            "dispose": dispose,
            "gc_called": gc_called,
            "deltas": deltas,
            "output_errors": 0 if first.get("output") else 1,
        }
    except Exception as exc:  # noqa: BLE001
        return {"ok": False, "error": qc.safe_error(exc), "stages": stages, "rounds": round_records}
    finally:
        qc.bs.stop(browser)


def summarize_stages(runs: list[dict], stage_names: list[str]) -> dict:
    summary = {}
    for stage in stage_names:
        values = {
            "working_set_mb": [],
            "private_mb": [],
            "peak_total_mb": [],
            "processes": [],
            "js_heap_used_mb": [],
            "js_heap_total_mb": [],
        }
        for run in runs:
            flat = (run.get("stages") or {}).get(stage) or {}
            for key in values:
                if isinstance(flat.get(key), (int, float)):
                    values[key].append(flat[key])
        summary[stage] = {key: qc.value_stats(entries, 1) for key, entries in values.items()}
    return summary


def main() -> int:
    parser = argparse.ArgumentParser(description="Owen XS Edge memory profile (research only)")
    parser.add_argument("--weights-dir", default=qc.DEFAULT_WEIGHTS)
    parser.add_argument("--out", default=DEFAULT_OUT)
    parser.add_argument("--repetitions", type=int, default=3)
    parser.add_argument("--rounds", type=int, default=5)
    parser.add_argument("--scans-per-round", type=int, default=40)
    parser.add_argument("--settle", type=float, default=1.5)
    args = parser.parse_args()
    if args.repetitions < 1 or args.rounds < 1 or args.scans_per_round < 1:
        parser.error("repetitions, rounds and scans-per-round must be at least 1")

    qc.verify_owen_weights(args.weights_dir)
    expected_name = qc.probe_manifest_name()
    work_root = tempfile.mkdtemp(prefix="pg-owen-memory-")
    edge_runs: list[dict] = []
    staged_runs: list[dict] = []
    try:
        ext_dir = qc.build_qual_extension(work_root, args.weights_dir)
        for index in range(args.repetitions):
            edge_root = tempfile.mkdtemp(prefix=f"pg-mem-edge-{index}-", dir=work_root)
            print(f"edge only {index + 1}/{args.repetitions}", flush=True)
            edge_runs.append(asyncio.run(edge_only_run(edge_root)))
            shutil.rmtree(edge_root, ignore_errors=True)

            run_root = tempfile.mkdtemp(prefix=f"pg-mem-stage-{index}-", dir=work_root)
            print(f"staged memory run {index + 1}/{args.repetitions}", flush=True)
            run = asyncio.run(
                staged_run(
                    run_root,
                    ext_dir,
                    expected_name,
                    args.rounds,
                    args.scans_per_round,
                    args.settle,
                )
            )
            run["run"] = index + 1
            # Add extension-page overhead compared with Edge-only reference.
            edge_run = edge_runs[-1]
            if run.get("ok") and edge_run.get("ok"):
                tree = edge_run.get("process_tree") or {}
                base = (run.get("stages") or {}).get("page_no_model") or {}
                run["deltas"]["extension_page_vs_edge_only_ws_mb"] = delta(
                    tree.get("working_set_mb"), base.get("working_set_mb"), ""
                )
                run["deltas"]["extension_page_vs_edge_only_private_mb"] = delta(
                    tree.get("private_mb"), base.get("private_mb"), ""
                )
            staged_runs.append(run)
            print(
                f"  ok={run.get('ok')} model_load_ws_delta={((run.get('deltas') or {}).get('model_load_ws_delta_mb'))} "
                f"repeated_ws_delta={((run.get('deltas') or {}).get('repeated_inference_ws_delta_mb'))} "
                f"errors={run.get('errors')}",
                flush=True,
            )
            shutil.rmtree(run_root, ignore_errors=True)
    finally:
        shutil.rmtree(work_root, ignore_errors=True)

    stage_names = [
        "page_no_model",
        "model_loaded",
        "after_first_inference",
        "after_repeated_inference",
        "after_dispose_before_gc",
        "after_dispose_after_gc",
        "after_page_close",
    ]
    delta_keys = [
        "extension_page_vs_edge_only_ws_mb",
        "extension_page_vs_edge_only_private_mb",
        "model_load_ws_delta_mb",
        "model_load_private_delta_mb",
        "model_load_heap_delta_mb",
        "first_inference_ws_delta_mb",
        "repeated_inference_ws_delta_mb",
        "repeated_inference_private_delta_mb",
        "repeated_inference_heap_delta_mb",
        "first_to_last_round_ws_delta_mb",
        "first_to_last_round_private_delta_mb",
        "first_to_last_round_heap_delta_mb",
        "dispose_after_gc_ws_delta_mb",
        "dispose_after_gc_private_delta_mb",
        "page_close_ws_delta_mb",
        "page_close_private_delta_mb",
    ]
    delta_summary = qc.summarize_runs(
        [run.get("deltas") or {} for run in staged_runs], tuple(delta_keys), 1
    )
    edge_summary = {
        "working_set_mb": qc.value_stats(
            [(run.get("process_tree") or {}).get("working_set_mb") for run in edge_runs], 1
        ),
        "private_mb": qc.value_stats(
            [(run.get("process_tree") or {}).get("private_mb") for run in edge_runs], 1
        ),
        "peak_total_mb": qc.value_stats(
            [(run.get("process_tree") or {}).get("peak_working_set_total_mb") for run in edge_runs],
            1,
        ),
        "processes": qc.value_stats(
            [(run.get("process_tree") or {}).get("processes") for run in edge_runs], 1
        ),
    }
    round_curve = []
    for round_index in range(args.rounds):
        ws_values = []
        private_values = []
        heap_values = []
        for run in staged_runs:
            rounds = run.get("rounds") or []
            if round_index < len(rounds):
                state = rounds[round_index].get("state") or {}
                if isinstance(state.get("working_set_mb"), (int, float)):
                    ws_values.append(state["working_set_mb"])
                if isinstance(state.get("private_mb"), (int, float)):
                    private_values.append(state["private_mb"])
                if isinstance(state.get("js_heap_used_mb"), (int, float)):
                    heap_values.append(state["js_heap_used_mb"])
        round_curve.append(
            {
                "round": round_index + 1,
                "scans_cumulative": (round_index + 1) * args.scans_per_round,
                "working_set_mb": round(statistics.median(ws_values), 1) if ws_values else None,
                "private_mb": round(statistics.median(private_values), 1) if private_values else None,
                "js_heap_used_mb": round(statistics.median(heap_values), 2) if heap_values else None,
                "working_set_runs": len(ws_values),
            }
        )

    all_ok = all(run.get("ok") for run in staged_runs) and all(run.get("ok") for run in edge_runs)
    errors_total = sum(int(run.get("errors") or 0) for run in staged_runs)
    report = {
        "schema": "pornguard-owen-memory-profile-report/1",
        "date": time.strftime("%Y-%m-%d %H:%M:%S"),
        "browser": qc.edge_version(),
        "os": f"{sys.platform} {os.environ.get('PROCESSOR_IDENTIFIER', '')}".strip(),
        "runtime": "ONNX Runtime Web WASM, one thread, no WebGPU, no proxy",
        "model": {
            "id": "owen-xs",
            "display_name": qc.owen_entry()["display_name"],
            "source_revision": qc.owen_entry()["source_revision"],
            "sha256": qc.OWEN_SHA,
            "bytes": qc.OWEN_BYTES,
            "redistribution_status": "LICENSING REVIEW REQUIRED",
        },
        "status": "PASS" if all_ok and errors_total == 0 else "FAIL",
        "all_runs_ok": all_ok,
        "errors_total": errors_total,
        "method": {
            "profile": "new temporary Edge profile and new Edge process for every run, headless",
            "browser_flags": (
                "same base flags as tools/browser_smoke.py plus "
                "--enable-precise-memory-info and --js-flags=--expose-gc; "
                "all DNS names mapped to 127.0.0.1; background networking disabled"
            ),
            "edge_only": "Edge about:blank open with no extension loaded, settled 2 s",
            "stages": [
                "page_no_model: extension loaded and probe page ready, no model session",
                "model_loaded: after fetch of local extension model bytes and InferenceSession.create",
                "after_first_inference: after one classification of a 640x480 harmless synthetic picture",
                "after_repeated_inference: after consecutive rounds of repeated classification",
                "after_dispose_before_gc: after InferenceSession.release() and clearing references",
                "after_dispose_after_gc: after forced window.gc() when the flag exposes it and a settle wait",
                "after_page_close: after closing the probe page target and a settle wait",
            ],
            "rounds": args.rounds,
            "scans_per_round": args.scans_per_round,
            "repetitions": args.repetitions,
            "memory_metric": (
                "sum over live msedge processes in the browser process tree of WorkingSetSize "
                "(current physical pages, shared pages may be counted more than once), "
                "PrivateUsage (private committed bytes) and per-process PeakWorkingSetSize"
            ),
            "js_heap_metric": "CDP Runtime.getHeapUsage for the probe page; performance.memory is only a hint",
            "release_api": "ONNX Runtime Web InferenceSession.release() if supported by the loaded build",
            "tensor_buffer_estimate": {
                "description": "input tensor and canvas buffer sizes are memory inside the renderer and are not separately exposed by browser APIs",
                "input_tensor_mb": round(3 * 224 * 224 * 4 / (1024 * 1024), 3),
                "canvas_rgba_mb": round(224 * 224 * 4 / (1024 * 1024), 3),
            },
            "limitations": [
                "Process-tree sums include browser, GPU, network, renderer and extension overhead; they are not the model alone.",
                "WASM linear memory, model bytes and canvas buffers live inside the renderer process and cannot be isolated with standard browser APIs.",
                "Working set and private bytes include garbage-collection slack; forced GC is best effort when the browser exposes window.gc().",
                "A browser restart or multi-hour leak test was not done; repeated rounds show short-run growth only.",
                "Only one harmless synthetic 640x480 picture is used for repeated inference.",
            ],
        },
        "interpretation": {
            "previous_947_8_mb_explanation": (
                "The earlier 947.8 MB figure was the sum of per-process PeakWorkingSetSize for the "
                "whole Edge process tree at the end of a benchmark run. It included browser, GPU, "
                "network, renderer and extension overhead. It was not the model footprint. This "
                "profile reports total process-tree memory and incremental memory separately."
            ),
            "not_a_model_footprint_claim": True,
        },
        "edge_only_summary": edge_summary,
        "stage_summary": summarize_stages(staged_runs, stage_names),
        "delta_summary": delta_summary,
        "round_memory_curve": round_curve,
        "runs": staged_runs,
        "edge_only_runs": edge_runs,
        "note": (
            "Research only. NOT PRODUCTION. Harmless synthetic picture only. "
            "Precision, recall, TP, FN and FNR are NOT MEASURED."
        ),
    }
    qc.write_aggregate_report(report, args.out)
    print(f"status: {report['status']}  report: {os.path.relpath(args.out, os.path.dirname(HERE))}")
    print("delta medians (MB):", json.dumps({k: (v or {}).get("median") for k, v in delta_summary.items()}))
    return 0 if report["status"] == "PASS" else 1


if __name__ == "__main__":
    sys.exit(main())
