# PornGuard AI v0.21 — Known Issues

Date: 17 December 2026

## KI-1: Flaky browser content test

- Test: tools/browser_content_test.py
- Case: "video unavailable sends one frame"
- Symptom: classifyData call count is 0 instead of 1.
- Classification: PARTIALLY VERIFIED / environment timing.
- Impact: Does not affect production code paths directly; test reliability only.
- Status: UNRESOLVED.

## KI-2: No global lock for concurrent imports

- Classification: UNRESOLVED limitation.
- Impact: Two imports started close together may race; last write wins.

## KI-3: No browser-level failure injection

- Classification: NOT TESTED.
- Impact: Storage and DNR failure paths are verified in code but not through natural browser failures.

## KI-4: Performance not measured

- Classification: NOT MEASURED.

## KI-5: Manual Edge walkthroughs incomplete

- Classification: PARTIALLY VERIFIED.