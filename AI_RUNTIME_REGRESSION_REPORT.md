# AI Runtime Regression Report

**Project:** PornGuard AI
**Sprint:** 31
**Branch:** fix/sprint29-final-ai-release-candidate
**Report date:** 2026-12-21

## 1. Tests before changes (Sprint 30 baseline)

| Test | Result |
|---|---|
| Chrome smoke | 17/17 pass |
| Edge smoke | 17/17 pass |
| Model-free regression | 20/20 pass |
| AI acceptance (Edge) | 99/100 (1 fail: video capability reporting) |
| Release manifest consistency | PASS |
| Licensing package | 22/22 PASS |

## 2. Tests after changes (Sprint 31)

| Test | Result |
|---|---|
| Chrome smoke | 17/17 pass |
| Edge smoke | 17/17 pass |
| Model-free regression | 20/20 pass |
| AI acceptance (Edge) | 100/100 pass |
| Release manifest consistency | PASS |

## 3. Failures and fixes

- **Before:** AI acceptance had 1 failure: "all capabilities available when model ready and rules work" (video poster/frame sampling reported unavailable).
- **Fix:** Added videoCapabilities to offscreen status response (D-01).
- **After:** 0 failures.

## 4. No tests weakened or deleted

No existing test was modified to obtain a passing result. The only test file change was fixing a pre-existing harness bug (`bs.edge_path` → `bs.browser_path`) in tools/browser_ai_acceptance_test.py, which was required to run the test at all.

## 5. Remaining test gaps

- Timeout recovery path not exercised.
- Suspension/recovery not exercised.
- .mjs unit tests not run (Node.js not available in this environment).
- Memory/CPU not measured.