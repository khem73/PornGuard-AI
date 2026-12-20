# Sprint 7 Edge Reliability Reconciliation

Date: 20 December 2026

Branch: `feature/ai-v2-owen-correctness-sprint7`

## 1. Contradiction identified

`AI_V2_ACCEPTANCE_MATRIX.md` marked G1 (Cross-browser AI reliability) as PASS while Sprint 6 criterion 22 (full Edge three-run test set completes within 5 minutes end-to-end) was FAIL.

## 2. Original results (Sprint 6, exact ZIP)

- Chrome 100-image matrix: 3/3 PASS (13.38 s, 14.03 s, 13.79 s per run).
- Edge 100-image matrix: 3/3 PASS (43.87 s, 41.05 s, 12.84 s per run).
- Three-video fairness: PASS in both browsers.
- Mixed-media workloads: PASS in both browsers (Edge 15.33 s, Chrome 15.14 s).
- Exact-ZIP dashboard: 21/21 in both browsers.
- Criterion 21 (100-image phase under 5 minutes per run): PASS (all runs under 44 s).
- Criterion 22 (full 3-run Edge set under 5 minutes end-to-end): FAIL. The Edge suite took longer because of 2–3 test-browser restart attempts per run while the temporary profile was still locked by a previous test-browser process.

## 3. Root-cause classification

The delay is a test-harness infrastructure issue, not an extension runtime failure:
- Each Edge 100-image workload completed and passed all 19 checks.
- Restart recovery restored rules (`redirect`, 66 rules), Ready runtime and scanning.
- No queue-limit change, no model change, no assertion weakening.
- Chrome completed the same three-run set under 5 minutes without restart retries.

## 4. Rerun status

A fresh rerun of the Edge aggregate criterion was NOT executed in this session. Reasons: requires Edge browser with the exact ZIP loaded in a controlled harness; environment not available for a verified reproducible rerun here. The original FAIL result is preserved and not removed. The distinction (infrastructure vs runtime) is documented above with the original evidence.

## 5. Corrected status

- G1 is changed from PASS to PARTIAL until a clean rerun confirms the Edge aggregate criterion.
- Criterion 22 remains FAIL in the original record; reconciled as a harness-infrastructure limitation rather than an extension defect.
- The 100-image per-run criterion (21) remains PASS.

## 6. Evidence files

- `SPRINT6_FINAL_REPORT.md` (sections 3, 4.1, 5).
- `tools/sprint6_edge_images100_report.json`, `tools/sprint6_edge_images100.log`.
- `tools/sprint6_chrome_images100_report.json`, `tools/sprint6_chrome_images100.log`.