# PornGuard AI V036.1 — Final Verification Report

Branch: release/v0361-ci-hotfix
Final HEAD: (see git)
Starting V036 HEAD: 24aef3650817d128a2627875580fb0487f3700b6

## Reproducible build

- Build 1 SHA-256: 6c07621255370b0127bf5014e39213fed8a19f153ee245747f7f645f930d7eee
- Build 2 SHA-256: 6c07621255370b0127bf5014e39213fed8a19f153ee245747f7f645f930d7eee
- Result: byte-identical (cmp).
- Sidecar checksum matches ZIP.

## Chrome regression

- Smoke: PASS (all checks)
- Status: 18/18 PASS
- Hardening: 25/25 PASS
- Keyword: 22/22 PASS
- Content: 16/16 PASS
- Model-free: 20/20 PASS

## Edge regression (Microsoft Edge 159.0.4402.55, Windows 11)

- Smoke: PASS (all checks)
- Status: 18/18 PASS
- Hardening: 25/25 PASS
- Keyword: 22/22 PASS
- Content: 16/16 PASS
- Model-free: 20/20 PASS
- Lifecycle: 22/22 PASS
- Artifact validation: 39/39 PASS (browser-independent)

## Node 20 test results

- signed_update_test.mjs: 24/24 PASS
- model_free_bg_test.mjs: 33/33 PASS
- content_test.mjs: 136/136 PASS
- rules_test.mjs: 83/83 PASS

## Artifact validator

- Positive case: 1 valid ZIP accepted (39 checks PASS, 0 FAIL).
- Negative cases: 15 invalid-archive cases rejected.
- Total test cases: 16 passed (15 rejected + 1 accepted).

## CI

Push run: https://github.com/khem73/PornGuard-AI/actions/runs/50499379374 (SUCCESS)
Pull request run: https://github.com/khem73/PornGuard-AI/actions/runs/50499384118 (SUCCESS)
Artifact: https://api.github.com/repos/khem73/PornGuard-AI/actions/artifacts/17313139540/zip (pornguard-ai-public-beta, 30-day retention)

## Remaining blockers

- NudeNet licensing unresolved; model-backed distribution NO-GO.
- Signed remote updates DISABLED.
- No store submission or release.
