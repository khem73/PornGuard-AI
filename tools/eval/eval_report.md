# Track A evaluation report (harmless synthetic fixtures)

Date: 2026-12-16 09:20:09
Items: 120
Runs per item: 3

Track A has safe fixtures only. Precision, recall and false-negative rate are **NOT MEASURED**.

| Sensitivity | Items | FP | TN | FPR | 95% Wilson CI | Near-gate (0.02) | Stable items | Status |
|---|---:|---:|---:|---:|---|---:|---:|---|
| low | 120 | 2 | 118 | 0.0167 | [0.005, 0.059] | 0 | 120 of 120 | PASS |
| medium | 120 | 5 | 115 | 0.0417 | [0.018, 0.094] | 0 | 120 of 120 | FAIL |
| high | 120 | 6 | 114 | 0.0500 | [0.023, 0.105] | 0 | 120 of 120 | FAIL |

## Provisional gates

| Gate | Target | Measured | Status |
|---|---|---|---|
| FPR on harmless safe fixtures (low) | <= 0.02 | 0.0167 | PASS |
| 3-run verdict stability (low) | 100% of items stable | 120 of 120 stable | PASS |
| FPR on harmless safe fixtures (medium) | <= 0.02 | 0.0417 | FAIL |
| 3-run verdict stability (medium) | 100% of items stable | 120 of 120 stable | PASS |
| FPR on harmless safe fixtures (high) | <= 0.02 | 0.0500 | FAIL |
| 3-run verdict stability (high) | 100% of items stable | 120 of 120 stable | PASS |
| Recall on blur items (low) | NOT MEASURABLE in Track A | NOT MEASURED | NOT MEASURED |
| Provisional FPR target (low) | <= 0.03 (future governed set) | NOT MEASURED on a governed set; Track A FPR is harmless fixtures only | NOT MEASURED |
| Recall on blur items (medium) | NOT MEASURABLE in Track A | NOT MEASURED | NOT MEASURED |
| Provisional FPR target (medium) | <= 0.06 (future governed set) | NOT MEASURED on a governed set; Track A FPR is harmless fixtures only | NOT MEASURED |
| Recall on blur items (high) | NOT MEASURABLE in Track A | NOT MEASURED | NOT MEASURED |
| Provisional FPR target (high) | <= 0.12 (future governed set) | NOT MEASURED on a governed set; Track A FPR is harmless fixtures only | NOT MEASURED |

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
