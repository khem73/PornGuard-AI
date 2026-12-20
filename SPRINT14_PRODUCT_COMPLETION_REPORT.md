# Sprint 14 — Model-Independent Product Completion Report

Date: 20 December 2026

Branch: `feature/sprint14-model-independent-product-completion`

Starting SHA: `ff3757608cdf3ba19bf250fcf18d954db68e9d66`

Status: **IMPLEMENTATION AND VERIFICATION IN PROGRESS. PUBLIC MODEL-CONTAINING RELEASE REMAINS BLOCKED.**

## 1. Code changes

- `extension/model_notsosafety.js`
  - Added the missing `NOTSOSAFETY_EXPECTED_SIZE` import from `notsosafety_manifest.js`.
  - Changed execution-provider reporting from capability detection to an explicit unverified label.
- `extension/notsosafety_policy.js`
  - `notsosafetyVerdict` now rejects a missing, null, NaN or non-numeric photo score instead of converting it to zero.
- `extension/.gitignore`
  - Added `extension/models/*.onnx`.
- Removed tracked copies of `dist/pornguard-ai-0.17.0-private-ai-preview.zip` and `extension/models/nudenet-320n.onnx` from the Git index without deleting working files.

## 2. New regression tests

- `tools/sprint14_notsosafety_policy_test.mjs` — 7 passed.
- `tools/sprint14_notsosafety_manifest_test.mjs` — 7 passed.

## 3. Existing regression tests run

- `tools/policy_test.mjs` — 127 passed.
- `tools/model_free_bg_test.mjs` — 33 passed.
- `tools/v022_mock_provider_test.mjs` — passed in prior validation; not rerun in this session.

## 4. Browser evidence

- Edge smoke: 17 checks passed.
- Chrome smoke: 17 checks passed.
- Edge provider pipeline: 32 checks passed.
- Chrome provider pipeline: 32 checks passed.

Reports:
- `tools/browser_smoke_report.json`
- `tools/browser_smoke_chrome_report.json`
- `tools/sprint14_provider_pipeline_report.json`
- `tools/browser_provider_pipeline_chrome_report.json`

## 5. Remaining blockers

- No disputed model weights are cleared for redistribution.
- NotSoSafety training-data rights and commercial redistribution remain unconfirmed.
- NudeNet / Ultralytics rights remain unresolved.
- Desert Ant MV3, API-key, privacy and counting questions remain unresolved.
- Project copyright holder and contributor ownership records are not documented.
- Accuracy evaluation remains blocked or not run.