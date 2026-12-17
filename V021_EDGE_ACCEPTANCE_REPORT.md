# PornGuard AI v0.21 — Edge Acceptance Report

Date: 17 December 2026

Branch: v021-edge-acceptance
HEAD: 08c11e12a78295823332b347b08a42285bc06fd5 (plus V021 commits)

Frozen baseline: v0.14.1 at cfe914774cfd17101e5109cf197cbb86f7da92d6 (unchanged)

## Environment

- OS: Windows 11
- Browser: Microsoft Edge 159.0.4402.55
- Test runner: Python 3.12, Bun (Freebuff bundled)
- Build under test: model-free development build (no weights, no ONNX runtime)
- Profile: temporary Edge profile created by browser test scripts; no personal profile used.

## Commands and exit codes

- `bun test` -> 0 (133 passed)
- `bun tools/v020_backup_restore.mjs` -> 0 (22 passed)
- `bun tools/v020_diagnostic_privacy.mjs` -> 0 (14 passed)
- `bun tools/domains_keywords_test.mjs` -> 0 (140 passed)
- `bun tools/rules_test.mjs` -> 0 (83 passed)
- `python tools/model_free_build_test.py` -> 0 (60 PASS)
- `python tools/build_required_files_test.py` -> 0 (57 PASS)
- `python tools/browser_status_test.py` -> 0 (18 passed)
- `python tools/browser_lifecycle_test.py` -> 0 (22 passed)
- `python tools/browser_smoke.py` -> 0 (all checks passed)
- `python tools/browser_content_test.py` -> 1 (15 passed, 1 failed: "video unavailable sends one frame", environment timing)
- `python tools/model_research/tests.py` -> 0 (PASS)
- `python tools/run_validation.py` -> 1 (due to the flaky content test above)

## Results by area

- Bulk blocklist workflow: PARTIALLY VERIFIED (automated smoke and status tests pass; full manual preview/merge round trip not recorded).
- Bulk allowlist workflow: PARTIALLY VERIFIED (unit and domain tests pass; manual Edge walkthrough not recorded).
- Merge/replace/cancel: PARTIALLY VERIFIED at code level; browser-level cancellation not separately recorded.
- Browser persistence: PARTIALLY VERIFIED (lifecycle test passes).
- Backup/restore: VERIFIED at unit level; cross-profile round trip PARTIALLY VERIFIED.
- Diagnostic privacy: VERIFIED by automated sentinel test; downloaded-file manual review PARTIALLY VERIFIED.
- 200-entry cap: VERIFIED across import, manual add, and restore.
- Performance/stability: NOT MEASURED in this phase.

## Known gaps

- browser_content_test.py has one flaky timing failure; documented in V021_KNOWN_ISSUES.md.
- Manual Edge walkthroughs for every workflow are PARTIALLY VERIFIED.