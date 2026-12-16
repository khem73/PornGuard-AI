"""Write the aggregate evaluation report as JSON and a short Markdown table.

Aggregate-only by design: the report holds counts, rates, intervals and slice
totals. It never holds file names, file paths, thumbnails, image data or
per-item classifications.
"""

from __future__ import annotations

import json
import os

FORBIDDEN_KEYS = ("file", "path", "filename", "thumbnail", "image_data", "data_url")


def check_aggregate_only(report: dict) -> list[str]:
    """Return a list of problems. Empty list means the report is aggregate-only."""
    problems: list[str] = []

    def walk(node, trail: str) -> None:
        if isinstance(node, dict):
            for key, value in node.items():
                low = str(key).lower()
                if low in FORBIDDEN_KEYS:
                    problems.append(f"forbidden key at {trail}: {key}")
                walk(value, f"{trail}.{key}")
        elif isinstance(node, list):
            for index, value in enumerate(node):
                walk(value, f"{trail}[{index}]")
        elif isinstance(node, str):
            low = node.lower()
            if "data:image" in low or ".png" in low or ".jpg" in low or "\\" in node and ":\\" in node:
                problems.append(f"image name or path in text at {trail}")

    walk(report, "report")
    return problems


def write_reports(report: dict, json_path: str, md_path: str | None = None) -> None:
    problems = check_aggregate_only(report)
    if problems:
        raise ValueError("report is not aggregate-only: " + "; ".join(problems[:5]))
    os.makedirs(os.path.dirname(os.path.abspath(json_path)), exist_ok=True)
    with open(json_path, "w", encoding="utf-8", newline="\n") as fh:
        json.dump(report, fh, indent=2)
        fh.write("\n")
    if md_path:
        with open(md_path, "w", encoding="utf-8", newline="\n") as fh:
            fh.write(to_markdown(report))


def _fmt_rate(value) -> str:
    return "NOT MEASURED" if value is None else f"{value:.4f}"


def _fmt_ci(ci) -> str:
    if not ci:
        return "-"
    return f"[{ci['low']:.3f}, {ci['high']:.3f}]"


def to_markdown(report: dict) -> str:
    lines: list[str] = []
    lines.append("# Track A evaluation report (harmless synthetic fixtures)")
    lines.append("")
    lines.append(f"Date: {report.get('date', '')}")
    lines.append(f"Items: {report.get('provenance', {}).get('items', 0)}")
    lines.append(f"Runs per item: {report.get('runs_per_item', 3)}")
    lines.append("")
    lines.append("Track A has safe fixtures only. Precision, recall and false-negative rate are **NOT MEASURED**.")
    lines.append("")
    lines.append("Approved point-estimate rule: observed FPR <= approved provisional target, and 100% of items keep the same verdict across 3 runs. The 95% confidence bound is shown for information only and is **NOT** an acceptance rule.")
    lines.append("")
    lines.append("Sample: 120 harmless synthetic drawings, not real-world product accuracy. Small sample; the upper 95% bound is wider than the point estimate.")
    lines.append("")
    lines.append("| Sensitivity | Items | FP | TN | Observed FPR | Approved target | Point estimate passes | 95% Wilson CI | Upper 95% bound passes | Near-gate (0.02) | Stable items | Status |")
    lines.append("|---|---:|---:|---:|---:|---:|---|---:|---|---:|---:|---|")
    for sensitivity in ("low", "medium", "high"):
        row = report.get("sensitivity_results", {}).get(sensitivity, {})
        target = row.get("approved_fpr_target", row.get("provisional_fpr_target"))
        point_ok = row.get("point_estimate_meets_target")
        upper_ok = row.get("upper_95_bound_meets_target")
        point_label = "NOT MEASURED" if point_ok is None else ("Yes" if point_ok else "No")
        upper_label = "NOT MEASURED" if upper_ok is None else ("Yes" if upper_ok else "No")
        lines.append(
            f"| {sensitivity} | {row.get('items', 0)} | {row.get('fp', 0)} | {row.get('tn', 0)} | "
            f"{_fmt_rate(row.get('fpr'))} | {_fmt_rate(target)} | {point_label} | "
            f"{_fmt_ci(row.get('fpr_ci95'))} | {upper_label} | "
            f"{row.get('near_gate_items', 0)} | {row.get('stability', {}).get('stable_items', 0)} "
            f"of {row.get('items', 0)} | {row.get('status', '')} |"
        )
    lines.append("")
    gates = report.get("gates")
    if gates:
        lines.append("## Provisional gates")
        lines.append("")
        lines.append("| Gate | Target | Measured | Status |")
        lines.append("|---|---|---|---|")
        for gate in gates:
            lines.append(
                f"| {gate['name']} | {gate['target']} | {gate['measured']} | {gate['status']} |"
            )
        lines.append("")
    lines.append("## Breakdown by fixture group (run 1)")
    lines.append("")
    lines.append("| Group | Items | " + " | ".join(f"{s} FPR" for s in ("low", "medium", "high")) + " |")
    lines.append("|---|---:|" + "---:|" * 3)
    groups = set()
    for sensitivity in ("low", "medium", "high"):
        groups.update(report.get("sensitivity_results", {}).get(sensitivity, {}).get("slices", {}).get("group", {}).keys())
    for group in sorted(groups):
        cells = []
        small = False
        count = 0
        for sensitivity in ("low", "medium", "high"):
            slice_row = report["sensitivity_results"][sensitivity]["slices"]["group"].get(group, {})
            count = slice_row.get("items", 0)
            small = small or bool(slice_row.get("small_slice"))
            cells.append(_fmt_rate(slice_row.get("fpr")))
        mark = " (small slice)" if small else ""
        lines.append(f"| {group}{mark} | {count} | " + " | ".join(cells) + " |")
    lines.append("")
    lines.append("Small slices (under 20 items) are shown for information and carry no claim.")
    lines.append("")
    return "\n".join(lines)
