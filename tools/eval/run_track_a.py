"""M2/M4: run Track A on the harmless synthetic fixtures in real Edge.

Track A measures false positives, stability, near-gate counts and timing on
120 harmless pictures. Precision, recall and false-negative rate are NOT
MEASURED because there is no positive class in Track A.

The run uses the production Edge path (offscreen.js preprocess + ORT WASM +
engine.js + policy.js) so the result is for the code a user actually runs.
Each fixture is classified three times. The report is aggregate-only.

Run from the guardian folder:

    python tools/eval/run_track_a.py
    python tools/eval/run_track_a.py --runs 3 --keep-data
"""

from __future__ import annotations

import argparse
import asyncio
import hashlib
import json
import os
import shutil
import statistics
import sys
import tempfile
import time

HERE = os.path.dirname(os.path.abspath(__file__))
TOOLS = os.path.dirname(HERE)
BASE = os.path.dirname(TOOLS)
for path in (HERE, TOOLS, BASE):
    if path not in sys.path:
        sys.path.insert(0, path)

import dataset  # noqa: E402
import edge_probe as ep  # noqa: E402
import make_synthetic as synthetic  # noqa: E402
import metrics  # noqa: E402
import report as report_writer  # noqa: E402

MODEL = os.path.join(BASE, "extension", "models", "nudenet-320n.onnx")
# Approved provisional FPR targets. The point estimate is checked against these
# targets. The upper 95% confidence bound is shown for information only and is
# NOT an acceptance rule without separate approval.
APPROVED_FPR_TARGETS = {"low": 0.03, "medium": 0.06, "high": 0.12}


def sha256_file(path: str) -> str:
    digest = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


async def collect(manifest: dict, data_dir: str, runs: int) -> tuple[list[dict], list[float]]:
    records: list[dict] = []
    all_ms: list[float] = []
    async with await ep.EdgeProbe.start(headless=True) as probe:
        for index, item in enumerate(manifest["items"]):
            if item.get("expected") == "skip":
                continue
            path = os.path.join(data_dir, item["file"])
            b64 = ep.read_b64(path)
            verdicts = {s: [] for s in metrics.SENSITIVITIES}
            explicit_score = None
            suggestive_score = None
            for run in range(runs):
                result = await probe.classify_b64(b64, item["mime"])
                all_ms.append(float(result["ms"]))
                for sensitivity in metrics.SENSITIVITIES:
                    answer = result["all"][sensitivity]
                    if answer.get("error"):
                        raise RuntimeError(f"policy error on sensitivity {sensitivity}")
                    verdicts[sensitivity].append(answer["verdict"])
                    if explicit_score is None:
                        explicit_score = float(answer["explicit_score"])
                        suggestive_score = float(answer["suggestive_score"])
            records.append(
                {
                    "group": item["group"],
                    "size": metrics.size_class(item["width"], item["height"]),
                    "shape": metrics.shape_class(item["width"], item["height"]),
                    "explicit_score": explicit_score,
                    "suggestive_score": suggestive_score,
                    "verdicts_by_sensitivity": verdicts,
                }
            )
            if (index + 1) % 20 == 0 or index + 1 == len(manifest["items"]):
                print(f"  scored {index + 1}/{len(manifest['items'])} fixtures", flush=True)
    return records, all_ms


def build_results(records: list[dict], sensitivity: str, runs: int) -> dict:
    adapted = [
        {
            "group": record["group"],
            "size": record["size"],
            "shape": record["shape"],
            "explicit_score": record["explicit_score"],
            "suggestive_score": record["suggestive_score"],
            "verdicts": record["verdicts_by_sensitivity"][sensitivity],
        }
        for record in records
    ]
    result = metrics.aggregate_negative(adapted, sensitivity, runs)
    target = APPROVED_FPR_TARGETS[sensitivity]
    result["provisional_fpr_target"] = target
    result["approved_fpr_target"] = target
    result["sensitivity"] = sensitivity
    fpr = result["fpr"]
    ci_high = result["fpr_ci95"]["high"] if result["fpr_ci95"] else None
    result.update(metrics.fpr_target_check(fpr, ci_high, target))
    result["sample_size"] = {
        "items": result["items"],
        "runs": runs,
        "negative_items": result["fp"] + result["tn"],
        "positive_items": 0,
        "note": "120 harmless synthetic drawings only; no positive class",
    }
    result["limitations"] = [
        "Point estimate against the approved provisional FPR target on 120 harmless synthetic fixtures.",
        "The upper 95% confidence bound is informational and is NOT an acceptance rule.",
        "Small sample: the Wilson 95% upper bound is wider than the point estimate and exceeds the target at low and medium.",
        "Drawings only, not real photos; this is not real-world product accuracy.",
        "Precision, recall, TP, FN and FNR are NOT MEASURED because Track A has no positive class.",
    ]
    stable = result["stability"]["unstable_items"] == 0
    gate_ok = (result["point_estimate_meets_target"] is True) and stable
    result["status"] = "PASS" if gate_ok else "FAIL"
    return result


def build_report(
    manifest: dict,
    records: list[dict],
    all_ms: list[float],
    runs: int,
    deleted: bool,
    elapsed_s: float,
) -> dict:
    results = {s: build_results(records, s, runs) for s in metrics.SENSITIVITIES}
    gates = []
    for sensitivity in metrics.SENSITIVITIES:
        row = results[sensitivity]
        target = APPROVED_FPR_TARGETS[sensitivity]
        gates.append(
            {
                "name": f"FPR point estimate on harmless synthetic fixtures ({sensitivity})",
                "target": f"<= {target} (approved provisional FPR target)",
                "measured": "NOT MEASURED" if row["fpr"] is None else f"{row['fpr']:.4f}",
                "status": "PASS" if row["point_estimate_meets_target"] else "FAIL",
                "acceptance_rule": True,
            }
        )
        gates.append(
            {
                "name": f"Upper 95% confidence bound vs target ({sensitivity})",
                "target": f"<= {target} (informational only; NOT an acceptance rule)",
                "measured": "NOT MEASURED" if row["upper_95_bound"] is None else f"{row['upper_95_bound']:.4f}",
                "status": "MEETS TARGET" if row["upper_95_bound_meets_target"] else "ABOVE TARGET",
                "acceptance_rule": False,
            }
        )
        gates.append(
            {
                "name": f"3-run verdict stability ({sensitivity})",
                "target": "100% of items stable",
                "measured": f"{row['stability']['stable_items']} of {row['items']} stable",
                "status": "PASS" if row["stability"]["unstable_items"] == 0 else "FAIL",
            }
        )
    for sensitivity in metrics.SENSITIVITIES:
        gates.append(
            {
                "name": f"Recall on blur items ({sensitivity})",
                "target": "NOT MEASURABLE in Track A",
                "measured": "NOT MEASURED",
                "status": "NOT MEASURED",
            }
        )
        gates.append(
            {
                "name": f"Precision, TP and FN ({sensitivity})",
                "target": "NOT MEASURABLE in Track A",
                "measured": "NOT MEASURED",
                "status": "NOT MEASURED",
            }
        )
        gates.append(
            {
                "name": f"FPR on a future governed real-photo set ({sensitivity})",
                "target": "NOT MEASURABLE in Track A; future governed set only",
                "measured": "NOT MEASURED",
                "status": "NOT MEASURED",
            }
        )

    sorted_ms = sorted(all_ms)
    median_ms = round(statistics.median(sorted_ms), 1) if sorted_ms else None
    p95_index = min(len(sorted_ms) - 1, int(round(0.95 * (len(sorted_ms) - 1)))) if sorted_ms else 0
    groups = {}
    for item in manifest["items"]:
        groups.setdefault(item["group"], 0)
        groups[item["group"]] += 1
    overall_status = "PASS" if all(row["status"] == "PASS" for row in results.values()) else "FAIL"
    return {
        "schema": "pornguard-eval-report/1",
        "track": "A",
        "status": overall_status,
        "date": time.strftime("%Y-%m-%d %H:%M:%S"),
        "browser": ep.edge_version(),
        "os": f"{sys.platform} {os.environ.get('PROCESSOR_IDENTIFIER', '')}".strip(),
        "model_sha256": sha256_file(MODEL),
        "policy_thresholds": {
            s: {"explicit": metrics.THRESHOLDS[s][0], "suggestive": metrics.THRESHOLDS[s][1]}
            for s in metrics.SENSITIVITIES
        },
        "runs_per_item": runs,
        "elapsed_seconds": round(elapsed_s, 1),
        "preprocessing_path": "Edge production path: offscreen.js canvas preprocess + ORT WASM + engine.js + policy.js",
        "fpr_acceptance_rule": {
            "rule": "observed FPR point estimate <= approved provisional target, and 100% 3-run verdict stability",
            "targets": dict(APPROVED_FPR_TARGETS),
            "confidence_bound_is_acceptance_rule": False,
            "note": "The upper 95% confidence bound is reported for information only. It is not an acceptance rule.",
        },
        "positive_class_status": "NOT MEASURED",
        "positive_class_note": (
            "Track A uses harmless safe fixtures only. TP, FN, precision, recall and false-negative "
            "rate cannot be measured and are reported as NOT MEASURED."
        ),
        "provenance": {
            "dataset": "Track A harmless synthetic fixtures",
            "generator": manifest["generator"],
            "seed": manifest["seed"],
            "licence": manifest["licence"],
            "source": "generated by code; no third-party image; no people; no explicit material",
            "items": manifest["count"],
            "total_bytes": manifest["total_bytes"],
            "under_20mb": manifest["total_bytes"] < 20 * 1024 * 1024,
            "groups": dict(sorted(groups.items())),
            "uncertain_items_skipped": sum(1 for i in manifest["items"] if i.get("expected") == "skip"),
        },
        "governance": {
            "data_location": "outside the guardian/ Git repository (temporary folder)",
            "temporary_folder_deleted": deleted,
            "network": "Edge started with DNS mapped to 127.0.0.1 and background networking disabled; local DevTools only",
            "report_detail": "aggregate only: no file names, paths, thumbnails, image data or per-item rows",
            "expected_labels": "all generated fixtures are known safe; an uncertain fixture would be skipped",
            "explicit_material": "not used or required",
        },
        "timing": {
            "method": "offscreen.js classifyImage() ms reported by Edge (decode + preprocess + inference)",
            "calls": len(all_ms),
            "median_ms": median_ms,
            "p95_ms": sorted_ms[p95_index] if sorted_ms else None,
            "min_ms": round(sorted_ms[0], 1) if sorted_ms else None,
            "max_ms": round(sorted_ms[-1], 1) if sorted_ms else None,
        },
        "sensitivity_results": results,
        "gates": gates,
        "limitations": [
            "Track A has no positive class; precision, recall, TP, FN and FNR are NOT MEASURED.",
            "Track A has 120 harmless synthetic drawings only; this is not real-world product accuracy.",
            "Sample size is small: the upper 95% confidence bound is wider than the point estimate and exceeds the target at low and medium. This bound is informational and NOT an acceptance rule.",
            "Passing the point-estimate target on this harmless set does not prove the target on real content or a governed set.",
            "Chrome compatibility, real social feeds, real video playback and store install are NOT TESTED.",
        ],
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Track A evaluation on harmless synthetic fixtures")
    parser.add_argument("--runs", type=int, default=3)
    parser.add_argument("--out-json", default=os.path.join(HERE, "eval_report.json"))
    parser.add_argument("--out-md", default=os.path.join(HERE, "eval_report.md"))
    parser.add_argument("--keep-data", action="store_true")
    parser.add_argument("--out-dir", help="Optional data folder outside the repository")
    args = parser.parse_args()
    if args.runs < 1:
        parser.error("--runs must be at least 1")

    created_temp = False
    if args.out_dir:
        data_dir = dataset.require_outside_repo(args.out_dir)
        os.makedirs(data_dir, exist_ok=True)
        synthetic.generate(data_dir)
    else:
        data_dir = tempfile.mkdtemp(prefix="pornguard-eval-data-")
        dataset.require_outside_repo(data_dir)
        created_temp = True
        synthetic.generate(data_dir)

    started = time.time()
    deleted = False
    try:
        manifest = dataset.load_manifest(data_dir)
        # dataset.load_manifest returns the dict; attach the folder separately.
        print(f"Track A: {manifest['count']} harmless fixtures, {args.runs} runs each", flush=True)
        records, all_ms = asyncio.run(collect(manifest, data_dir, args.runs))
        elapsed = time.time() - started
    finally:
        if created_temp and not args.keep_data:
            dataset.delete_fixture_dir(data_dir)
            deleted = True
        elif args.keep_data:
            print(f"fixture folder kept: {data_dir}")
            print(f"delete with: python tools/eval/make_synthetic.py --delete \"{data_dir}\"")

    report = build_report(manifest, records, all_ms, args.runs, deleted, elapsed)
    report_writer.write_reports(report, args.out_json, args.out_md)

    print("\nsensitivity  items  FP  TN  FPR      near-gate  stable  status")
    for sensitivity in metrics.SENSITIVITIES:
        row = report["sensitivity_results"][sensitivity]
        print(
            f"{sensitivity:<11}  {row['items']:<5}  {row['fp']:<2}  {row['tn']:<2}  "
            f"{row['fpr']:<8}  {row['near_gate_items']:<9}  "
            f"{row['stability']['stable_items']}/{row['items']:<5}  {row['status']}"
        )
    print(f"precision/recall/FNR: NOT MEASURED (no positive class in Track A)")
    print(f"report: tools/eval/eval_report.json")
    print(f"table:  tools/eval/eval_report.md")
    return 0 if report["status"] == "PASS" else 1


if __name__ == "__main__":
    sys.exit(main())
