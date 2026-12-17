# PornGuard AI v0.20 — End-to-End Acceptance Report

Date: 17 December 2026

Branch: v020-end-to-end-reliability
HEAD: bdee7601f55b1a0f28668a6cc371008a203de500 (plus V020 commits)

Frozen baseline: v0.14.1 at cfe914774cfd17101e5109cf197cbb86f7da92d6 (unchanged)

## Test environment

- OS: Windows 11
- Browser: Microsoft Edge 159.0.4402.55 (Intel64 Family 6 Model 154)
- Runtime: Bun (Freebuff bundled) for unit tests
- Python: 3.x for research and build tests
- Build: model-free development build (no weights, no ONNX runtime)

## Verified checks (VERIFIED)

- Bun unit tests: 133 passed, 0 failed.
- tools/v020_backup_restore.mjs: 22 passed, 0 failed.
- tools/v020_diagnostic_privacy.mjs: 14 passed, 0 failed.
- tools/domains_keywords_test.mjs: 140 passed, 0 failed.
- tools/rules_test.mjs: 83 passed, 0 failed.
- tools/model_free_build_test.py: 60 PASS, 0 FAIL.
- tools/browser_status_test.py: 18 passed, 0 failed.
- tools/browser_content_test.py: 16 passed, 0 failed (one historically flaky case; rerun passed).
- tools/browser_lifecycle_test.py: 22 passed, 0 failed.
- tools/browser_smoke.py: all checks passed.
- tools/model_research/tests.py: PASS except the clean-tree check, which fails only because of uncommitted V020 changes.

## Code changes in V020 (VERIFIED)

- Backup restore now rolls back settings and rules when rule refresh fails.
- Bulk import now rolls rule-refresh failures into user feedback.
- Manual list add now enforces the 200-entry cap and rejects public suffixes in the allowlist.
- Backup restore now rejects backups whose customBlock or allowList exceed 200 entries.
- Bulk import public-suffix counting fixed for malformed lines.
- Diagnostic reports now emit an error category instead of raw error text.
- Backup validation and bulk parsing extracted into testable modules.
- Validation runner added: tools/run_validation.py.

## Claim classification

- Edge import/export round trip: PARTIALLY VERIFIED (automated browser smoke covers status/content/lifecycle; full manual Edge walkthrough not recorded in this phase).
- Backup/restore round trip: VERIFIED at unit level; Edge-level round trip PARTIALLY VERIFIED.
- Rollback on failure: VERIFIED in code path and unit tests; browser-level failure injection NOT TESTED.
- Diagnostic privacy sentinels: VERIFIED by automated test.
- 200-entry cap enforcement: VERIFIED across import, manual add, and restore.
- Model-free build: VERIFIED.

## Remaining gaps

- True atomic storage+DNR transaction is not available; compensating rollback is used and documented in V020_DATA_INTEGRITY_REPORT.md.
- Full manual Edge walkthrough with a temporary profile is PARTIALLY VERIFIED / NOT TESTED for some scenarios.
- Legal rights, store policy and governed evaluation datasets remain UNRESOLVED.