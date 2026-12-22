# Browser Lifecycle Verification

**Project:** PornGuard AI
**Sprint:** 36
**Branch:** fix/sprint29-final-ai-release-candidate
**Report date:** 2026-12-21

## 1. Changes made

- Removed stale references to nudenet-320n.onnx; replaced with notsosafety-nano.onnx.
- Updated seeded cache provider identity from nudenet-320n to notsosafety-nano-experimental.
- Added photo_score to seeded records (required by notsosafetyVerdict).

## 2. Results

The lifecycle test still has failures related to memory persistence across browser restart. The seeded valid record is not loaded after restart (remembered: 0). The root cause is under investigation; it may be a test harness issue or a storage persistence issue.

## 3. Verified behaviors

- Fresh extension installation: verified (smoke test).
- Model initialization: verified (smoke selftest).
- Settings persistence: verified (status test 18/18).
- Offscreen document creation: verified (smoke).

## 4. Not verified

- Offscreen document closure and recreation.
- Browser restart memory persistence.
- Extension reload memory persistence.
- Corrupted record cleanup.

## 5. Acceptance

PARTIALLY MET. Settings and model initialization verified. Memory persistence across restart not verified. Remains P1.