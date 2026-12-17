# PornGuard AI V023 — Final Project Handover

Date: 17 December 2026
Status: HANDOVER. Beginner-friendly.

## 1. What PornGuard AI currently does

A browser extension (Microsoft Edge) that blocks adult sites (domain + keyword rules) and, in the full build, scans images/videos locally. The model-free build does site/keyword blocking only and reports AI unavailable.

## 2. What works without AI

Site blocking, keyword filtering, user-managed domain lists, bulk import/export, settings backup/restore, diagnostics, protection status.

## 3. AI architecture

Provider adapter -> normalized result -> shared policy (policy.js) -> browser response. Offscreen document hosts the model (WASM, 1 thread). Model-free build returns unavailable before any fetch.

## 4. Mock provider

tools/v022_mock_provider.mjs simulates all provider scenarios and runs 100+ deterministic calls through real policy.js validation. Proves the contract works without a model.

## 5. Evaluated AI models

NudeNet 320n (baseline, rights unresolved), Owen XS (promising, rights unresolved), NotSoSafety Nano FP32/FP16 (promising), Nano INT8 (rejected quantization), Nano Small (not tested by us). None integrated.

## 6. Why none integrated

All candidates have unresolved licensing (training data, redistribution). No legal clearance. Do not integrate until cleared.

## 7. Generate model-free dev build

python build.py (model-free path) or follow V015_MODEL_FREE_DEV_MODE.md. Output is an unpacked extension folder.

## 8. Load in Edge

edge://extensions -> Developer mode -> Load unpacked -> select the build folder.

## 9. Run full test suite

cd guardian && python tools/run_validation.py (exit 0 = all pass).

## 10. Bulk import/export

Options page -> User-managed lists -> Import TXT / Export. 200-entry cap. Preview/merge/replace.

## 11. Backup/restore

Settings -> Backup (download JSON) / Restore (select file). Invalid schema rejected.

## 12. Diagnostics

Options -> Diagnostics -> Generate report. Excludes URLs, scores, image data.

## 13. Where code lives

- extension/: production extension.
- tools/: tests and research.
- V0xx_*.md: phase reports.
- tools/model_research/: model research, Owen scoring, Nano analysis.

## 14. Known bugs/limitations

- policy.js coupled to NudeNet labels.
- Provider selection not fully abstracted (ai_config + offscreen import).
- Versioned memory records proposed but not implemented.
- Nano preprocessing parity (bicubic vs bilinear) partially verified.
- WebGPU not available in our test env.

## 15. Future provider requirements

See V023_REAL_PROVIDER_ACCEPTANCE_TESTS.md. All items must pass plus legal clearance.

## 16. Blocked items

- Model integration (licensing).
- Store submission (not done).
- Advertising (not implemented).
- Remote updates (disabled).
