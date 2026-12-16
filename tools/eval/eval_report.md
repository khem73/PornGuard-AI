# Track A evaluation report (harmless synthetic fixtures)

Date: 2026-12-16 09:36:41
Items: 120
Runs per item: 3

Track A has safe fixtures only. Precision, recall and false-negative rate are **NOT MEASURED**.

Approved point-estimate rule: observed FPR <= approved provisional target, and 100% of items keep the same verdict across 3 runs. The 95% confidence bound is shown for information only and is **NOT** an acceptance rule.

Sample: 120 harmless synthetic drawings, not real-world product accuracy. Small sample; the upper 95% bound is wider than the point estimate.

| Sensitivity | Items | FP | TN | Observed FPR | Approved target | Point estimate passes | 95% Wilson CI | Upper 95% bound passes | Near-gate (0.02) | Stable items | Status |
|---|---:|---:|---:|---:|---:|---|---:|---|---:|---:|---|
| low | 120 | 2 | 118 | 0.0167 | 0.0300 | Yes | [0.005, 0.059] | No | 0 | 120 of 120 | PASS |
| medium | 120 | 5 | 115 | 0.0417 | 0.0600 | Yes | [0.018, 0.094] | No | 0 | 120 of 120 | PASS |
| high | 120 | 6 | 114 | 0.0500 | 0.1200 | Yes | [0.023, 0.105] | Yes | 0 | 120 of 120 | PASS |

## Provisional gates

| Gate | Target | Measured | Status |
|---|---|---|---|
| FPR point estimate on harmless synthetic fixtures (low) | <= 0.03 (approved provisional FPR target) | 0.0167 | PASS |
| Upper 95% confidence bound vs target (low) | <= 0.03 (informational only; NOT an acceptance rule) | 0.0587 | ABOVE TARGET |
| 3-run verdict stability (low) | 100% of items stable | 120 of 120 stable | PASS |
| FPR point estimate on harmless synthetic fixtures (medium) | <= 0.06 (approved provisional FPR target) | 0.0417 | PASS |
| Upper 95% confidence bound vs target (medium) | <= 0.06 (informational only; NOT an acceptance rule) | 0.0938 | ABOVE TARGET |
| 3-run verdict stability (medium) | 100% of items stable | 120 of 120 stable | PASS |
| FPR point estimate on harmless synthetic fixtures (high) | <= 0.12 (approved provisional FPR target) | 0.0500 | PASS |
| Upper 95% confidence bound vs target (high) | <= 0.12 (informational only; NOT an acceptance rule) | 0.1048 | MEETS TARGET |
| 3-run verdict stability (high) | 100% of items stable | 120 of 120 stable | PASS |
| Recall on blur items (low) | NOT MEASURABLE in Track A | NOT MEASURED | NOT MEASURED |
| Precision, TP and FN (low) | NOT MEASURABLE in Track A | NOT MEASURED | NOT MEASURED |
| FPR on a future governed real-photo set (low) | NOT MEASURABLE in Track A; future governed set only | NOT MEASURED | NOT MEASURED |
| Recall on blur items (medium) | NOT MEASURABLE in Track A | NOT MEASURED | NOT MEASURED |
| Precision, TP and FN (medium) | NOT MEASURABLE in Track A | NOT MEASURED | NOT MEASURED |
| FPR on a future governed real-photo set (medium) | NOT MEASURABLE in Track A; future governed set only | NOT MEASURED | NOT MEASURED |
| Recall on blur items (high) | NOT MEASURABLE in Track A | NOT MEASURED | NOT MEASURED |
| Precision, TP and FN (high) | NOT MEASURABLE in Track A | NOT MEASURED | NOT MEASURED |
| FPR on a future governed real-photo set (high) | NOT MEASURABLE in Track A; future governed set only | NOT MEASURED | NOT MEASURED |

## Breakdown by fixture group (run 1)

| Group | Items | low FPR | medium FPR | high FPR |
|---|---:|---:|---:|---:|
| aspect_variants | 28 | 0.0000 | 0.0000 | 0.0000 |
| edge_cases (small slice) | 16 | 0.0000 | 0.0000 | 0.0000 |
| gradients (small slice) | 12 | 0.0000 | 0.0000 | 0.0000 |
| noise (small slice) | 12 | 0.0000 | 0.0000 | 0.0000 |
| shapes_geometry | 20 | 0.0000 | 0.1000 | 0.1000 |
| skin_tone_abstract (small slice) | 16 | 0.1250 | 0.1875 | 0.2500 |
| text_ui_like (small slice) | 16 | 0.0000 | 0.0000 | 0.0000 |

Small slices (under 20 items) are shown for information and carry no claim.
