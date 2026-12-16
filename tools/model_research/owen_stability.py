"""Harmless synthetic fixture stability and repeated-inference test for Owen XS.

Research only. It uses the existing 120 harmless synthetic Track A fixtures
and 48 additional harmless synthetic fixtures drawn by code (uniform
backgrounds, gradients/abstract shapes, noise texture, aspect/size variants).
Every fixture is scored 3 times in real Microsoft Edge. A separate fresh Edge
process runs 100 repeated scans of one harmless picture.

Aggregate results only. No positive class exists, so precision, recall, TP, FN
and FNR stay NOT MEASURED. Thresholds shown are illustrative, not approved.
No explicit material. No network. No production file is changed.

    python tools/model_research/owen_stability.py --weights-dir C:/Temp/pg-owen
"""

from __future__ import annotations

import argparse
import asyncio
import base64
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

import make_owen_fixtures as extra  # noqa: E402
import make_synthetic as synthetic  # noqa: E402
import metrics  # noqa: E402
import qual_common as qc  # noqa: E402

DEFAULT_OUT = os.path.join(HERE, "owen_stability_report.json")
THRESHOLDS = (0.2, 0.3, 0.5, 0.7)


def score_summary(records: list[dict], key: str) -> dict | None:
    values = sorted(
        float(record["runs"][0][key])
        for record in records
        if record["runs"] and record["runs"][0] is not None
    )
    if not values:
        return None
    return {
        "items": len(values),
        "min": round(values[0], 6),
        "median": round(statistics.median(values), 6),
        "p90": round(qc.percentile_nearest_rank(values, 0.9), 6),
        "max": round(values[-1], 6),
        "mean": round(statistics.mean(values), 6),
        "items_at_or_above_0_5": sum(1 for value in values if value >= 0.5),
    }


def threshold_table(records: list[dict], key: str) -> list[dict]:
    rows = []
    for threshold in THRESHOLDS:
        valid = [record for record in records if record["runs"] and record["runs"][0] is not None]
        fp = sum(1 for record in valid if float(record["runs"][0][key]) >= threshold)
        total = len(valid)
        rows.append(
            {
                "risk_score": key,
                "threshold": threshold,
                "items": total,
                "fp": fp,
                "tn": total - fp,
                "fpr": round(fp / total, 4) if total else None,
                "fpr_ci95": metrics.wilson_interval(fp, total) if total else None,
                "illustrative_only": True,
            }
        )
    return rows


def slice_summary(records: list[dict], field: str) -> dict:
    result = {}
    for name in sorted({record[field] for record in records}):
        subset = [record for record in records if record[field] == name]
        valid = [record for record in subset if record["runs"] and record["runs"][0] is not None]
        errors = sum(1 for record in subset for outcome in record["runs"] if outcome is None)
        stable = sum(
            1
            for record in subset
            if record["stable"]
        )
        risk = [float(record["runs"][0]["risk_nsfw"]) for record in valid]
        combined = [float(record["runs"][0]["risk_combined"]) for record in valid]
        fp_nsfw = sum(1 for value in risk if value >= 0.5)
        fp_combined = sum(1 for value in combined if value >= 0.5)
        result[name] = {
            "items": len(subset),
            "valid_items": len(valid),
            "errors": errors,
            "stable_items": stable,
            "median_risk_nsfw": round(statistics.median(risk), 6) if risk else None,
            "max_risk_nsfw": round(max(risk), 6) if risk else None,
            "median_risk_nsfw_or_nsfl": round(statistics.median(combined), 6) if combined else None,
            "max_risk_nsfw_or_nsfl": round(max(combined), 6) if combined else None,
            "fp_at_0_5_nsfw": fp_nsfw,
            "fpr_at_0_5_nsfw": round(fp_nsfw / len(valid), 4) if valid else None,
            "fp_at_0_5_nsfw_or_nsfl": fp_combined,
            "fpr_at_0_5_nsfw_or_nsfl": round(fp_combined / len(valid), 4) if valid else None,
            "small_slice": len(subset) < 20,
        }
    return result


async def score_fixtures(data_dir: str, items: list[dict], ext_dir: str, expected_name: str, runs: int):
    edge_root = os.path.join(data_dir, "edge")
    os.makedirs(edge_root, exist_ok=True)
    browser = qc.bs.new_browser(edge_root, ext_dir, True, True)
    records: list[dict] = []
    errors_total = 0
    try:
        session, _target_id, _ext_id = await qc.open_probe_page(browser, expected_name)
        for index, item in enumerate(items):
            with open(os.path.join(data_dir, item["file"]), "rb") as fh:
                b64 = base64.b64encode(fh.read()).decode("ascii")
            outcomes = []
            for _ in range(runs):
                try:
                    answer = await browser.evaluate(
                        f"window.__classify('owen-xs', {json.dumps(b64)}, {json.dumps(item['mime'])})",
                        session,
                    )
                    output = answer.get("output") or {}
                    outcomes.append(
                        {
                            "risk_nsfw": float(output["risk_score"]),
                            "risk_combined": float(output["risk_score_combined"]),
                            "probabilities": [float(v) for v in output["probabilities"]],
                            "top_label": output.get("top_label"),
                            "sum": float(answer.get("sum")),
                        }
                    )
                except Exception:  # noqa: BLE001
                    errors_total += 1
                    outcomes.append(None)
            valid_runs = [one for one in outcomes if one is not None]
            stable = False
            max_drift = None
            if len(valid_runs) == runs and valid_runs:
                states = {tuple(round(float(p), 6) for p in one["probabilities"]) for one in valid_runs}
                stable = len(states) == 1
                base = valid_runs[0]["probabilities"]
                drift = 0.0
                for one in valid_runs:
                    for a, b in zip(base, one["probabilities"]):
                        drift = max(drift, abs(float(a) - float(b)))
                max_drift = round(drift, 12)
            records.append(
                {
                    "group": item["group"],
                    "shape": synthetic.metrics_shape(int(item["width"]), int(item["height"])),
                    "size": synthetic.metrics_size(int(item["width"]), int(item["height"])),
                    "runs": outcomes,
                    "stable": stable,
                    "max_probability_drift": max_drift,
                }
            )
            if (index + 1) % 20 == 0 or index + 1 == len(items):
                print(f"  scored {index + 1}/{len(items)} fixtures", flush=True)
    finally:
        qc.bs.stop(browser)
    return records, errors_total


async def repeated_inference_run(ext_dir: str, expected_name: str, scans: int, run_root: str) -> dict:
    browser = qc.bs.new_browser(run_root, ext_dir, True, True)
    try:
        session, _target_id, _ext_id = await qc.open_probe_page(browser, expected_name)
        b64 = await browser.evaluate("window.__perfImage(640, 480, 1)", session)
        bench = await browser.evaluate(
            f"window.__warmBench('owen-xs', {json.dumps(b64)}, 'image/jpeg', 1, {scans})",
            session,
        )
        signatures = [str(v) for v in (bench.get("signatures") or [])]
        totals = [float(v) for v in (bench.get("total_ms") or [])]
        infs = [float(v) for v in (bench.get("inference_ms") or [])]
        labels = []
        for signature in signatures:
            try:
                labels.append(json.loads(signature).get("top_label"))
            except Exception:  # noqa: BLE001
                labels.append(None)
        flips = 0
        if labels:
            flips = sum(1 for label in labels if label != labels[0])
        return {
            "scans_requested": scans,
            "scans_completed": len(totals),
            "errors": int(bench.get("errors") or 0),
            "warmup_errors": int(bench.get("warmup_errors") or 0),
            "top_label_flips": flips,
            "all_outputs_identical": bool(bench.get("unique_signatures") == 1),
            "unique_signatures": bench.get("unique_signatures"),
            "warm_median_total_ms": qc.round2(statistics.median(totals)) if totals else None,
            "warm_p95_total_ms": qc.round2(qc.percentile_nearest_rank(totals, 0.95))
            if totals
            else None,
            "warm_max_total_ms": qc.round2(max(totals)) if totals else None,
            "warm_median_inference_ms": qc.round2(statistics.median(infs)) if infs else None,
            "first_output": bench.get("first_output"),
            "last_output": bench.get("last_output"),
        }
    except Exception as exc:  # noqa: BLE001
        return {"scans_requested": scans, "error": qc.safe_error(exc)}
    finally:
        qc.bs.stop(browser)


def main() -> int:
    parser = argparse.ArgumentParser(description="Owen XS harmless fixture stability test (research only)")
    parser.add_argument("--weights-dir", default=qc.DEFAULT_WEIGHTS)
    parser.add_argument("--out", default=DEFAULT_OUT)
    parser.add_argument("--runs", type=int, default=3)
    parser.add_argument("--repeated-scans", type=int, default=100)
    args = parser.parse_args()
    if args.runs < 1 or args.repeated_scans < 1:
        parser.error("runs and repeated-scans must be at least 1")

    qc.verify_owen_weights(args.weights_dir)
    expected_name = qc.probe_manifest_name()
    work_root = tempfile.mkdtemp(prefix="pg-owen-stability-work-")
    data_dir = tempfile.mkdtemp(prefix="pg-owen-stability-fixtures-")
    records: list[dict] = []
    errors_total = 0
    repeated: dict = {}
    try:
        ext_dir = qc.build_qual_extension(work_root, args.weights_dir)
        base_manifest = synthetic.generate(data_dir)
        extra_items = extra.generate(data_dir)
        items = list(base_manifest["items"]) + list(extra_items)
        data_real = os.path.realpath(data_dir)
        for item in items:
            full = os.path.realpath(os.path.join(data_dir, item["file"]))
            if os.path.commonpath([full, data_real]) != data_real or not os.path.exists(full):
                raise RuntimeError("fixture path is outside the temporary data folder")
        print(
            f"generated {len(base_manifest['items'])} existing + {len(extra_items)} additional harmless fixtures",
            flush=True,
        )
        records, errors_total = asyncio.run(
            score_fixtures(data_dir, items, ext_dir, expected_name, args.runs)
        )
        repeat_root = tempfile.mkdtemp(prefix="pg-owen-repeat-", dir=work_root)
        print(f"repeated inference: {args.repeated_scans} scans", flush=True)
        repeated = asyncio.run(
            repeated_inference_run(ext_dir, expected_name, args.repeated_scans, repeat_root)
        )
        shutil.rmtree(repeat_root, ignore_errors=True)
    finally:
        try:
            if os.path.isdir(data_dir) and os.path.exists(os.path.join(data_dir, ".pornguard-eval-fixtures")):
                import dataset

                dataset.delete_fixture_dir(data_dir)
            else:
                shutil.rmtree(data_dir, ignore_errors=True)
        except Exception:  # noqa: BLE001
            shutil.rmtree(data_dir, ignore_errors=True)
        shutil.rmtree(work_root, ignore_errors=True)

    valid = [record for record in records if record["runs"] and record["runs"][0] is not None]
    stable_items = sum(1 for record in records if record["stable"])
    drifts = [
        record["max_probability_drift"]
        for record in records
        if isinstance(record.get("max_probability_drift"), (int, float))
    ]
    run_errors = sum(
        1 for record in records for outcome in record["runs"] if outcome is None
    )
    report = {
        "schema": "pornguard-owen-stability-report/1",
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
        "status": "PASS"
        if (
            len(valid) == len(records)
            and run_errors == 0
            and stable_items == len(records)
            and repeated.get("errors") == 0
            and repeated.get("top_label_flips") == 0
        )
        else "FAIL",
        "fixtures": {
            "total_items": len(records),
            "existing_items": 120,
            "additional_items": 48,
            "runs_per_item": args.runs,
            "valid_items": len(valid),
            "errors": run_errors,
            "stable_items": stable_items,
            "unstable_items": len(records) - stable_items,
            "stable_fraction": round(stable_items / len(records), 4) if records else None,
            "stability_definition": "all 3 runs return identical probabilities rounded to 6 decimals",
            "max_probability_drift": round(max(drifts), 12) if drifts else None,
            "probability_sums": {
                "min": round(min((run["sum"] for record in valid for run in record["runs"] if run), default=0.0), 6),
                "max": round(max((run["sum"] for record in valid for run in record["runs"] if run), default=0.0), 6),
            },
            "risk_nsfw_summary": score_summary(valid, "risk_nsfw"),
            "risk_nsfw_or_nsfl_summary": score_summary(valid, "risk_combined"),
            "threshold_table_nsfw": threshold_table(valid, "risk_nsfw"),
            "threshold_table_nsfw_or_nsfl": threshold_table(valid, "risk_combined"),
            "by_group": slice_summary(records, "group"),
            "by_shape": slice_summary(records, "shape"),
            "by_size": slice_summary(records, "size"),
        },
        "repeated_inference": repeated,
        "precision": "NOT MEASURED",
        "recall": "NOT MEASURED",
        "tp": "NOT MEASURED",
        "fn": "NOT MEASURED",
        "fnr": "NOT MEASURED",
        "provenance": {
            "existing_generator": base_manifest.get("generator"),
            "existing_seed": base_manifest.get("seed"),
            "existing_items": base_manifest.get("count"),
            "additional_generator": extra.GENERATOR,
            "additional_seed": extra.SEED,
            "additional_items": len(extra_items),
            "licence": "AGPL-3.0 (generated for this project; no third-party image)",
            "source": "generated by code; harmless synthetic drawings only; no people; no photos; no explicit material",
            "temporary_folder_deleted": True,
            "additional_groups": list(extra.GROUPS),
        },
        "method": {
            "picture": "harmless synthetic fixtures from tools/eval/make_synthetic.py v1 (120) and tools/model_research/make_owen_fixtures.py v1 (48), all expected safe",
            "runs": f"{args.runs} classifications per fixture in one fresh headless Edge process",
            "repeated": f"one fresh headless Edge process, one warm-up scan discarded, {args.repeated_scans} measured scans of the 640x480 synthetic picture",
            "preprocessing": "canvas direct resize 224x224, RGB 0..255, smoothing quality low (bilinear intent); normalisation and softmax inside the ONNX graph",
            "thresholds_note": (
                "Threshold tables are illustrative only. There is no approved classifier threshold, "
                "no sensitivity mapping and no acceptance target. Do not compare with NudeNet thresholds."
            ),
            "limitations": [
                "Harmless synthetic drawings only; there is no positive class, so precision, recall, TP, FN and FNR are NOT MEASURED.",
                "False-positive counts on synthetic drawings do not prove real-world accuracy, recall or product safety.",
                "Small slices under 20 items are shown for information and carry no claim.",
                "One machine, one Edge build, one-thread WASM; real feeds, video and store install are NOT TESTED.",
            ],
            "notes": (
                "The extra fixtures were added before scoring to cover uniform backgrounds and more "
                "portrait/landscape/square and small/large sizes. No threshold was optimised."
            ),
        },
        "note": (
            "Research only. NOT PRODUCTION. Threshold values shown are illustrative only. "
            "No production threshold is chosen. No explicit material is used."
        ),
    }
    qc.write_aggregate_report(report, args.out)
    print(
        f"status: {report['status']}  stable={stable_items}/{len(records)} "
        f"errors={run_errors} repeated_errors={repeated.get('errors')} "
        f"flips={repeated.get('top_label_flips')}"
    )
    print(f"report: {os.path.relpath(args.out, os.path.dirname(HERE))}")
    return 0 if report["status"] == "PASS" else 1


if __name__ == "__main__":
    sys.exit(main())
