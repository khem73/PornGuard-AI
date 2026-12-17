# PornGuard AI v0.21.1 — Video Timing Investigation

Date: 17 December 2026

Branch: v0211-content-reliability
HEAD: 589623976150b074e342a2c93ff42ecaa8cd29d9 (plus V021.1 commits)

## Original failure

`tools/browser_content_test.py` reported 15 passed, 1 failed:
`video unavailable sends one frame` with 0 classifyData calls instead of 1.

## Root cause

In a model-free build, `background.js` sets `aiMode` to `"none"` during `applyRules()`.
`content.js` reads `aiMode` on init and, when it is `"none"`, sets `aiUnavailable = true`.
With `aiUnavailable` already true, `startVideoSamples` returns on its first tick without
submitting a frame. So no classifyData call happens.

The test tried to force `aiMode = "model"` before opening the page, but `applyRules()`
ran afterwards and overwrote it to `"none"`. Whether the test passed depended on a race
between the test's storage write and the background's startup rule application.

## Fix

Test-only instrumentation in `tools/browser_content_test.py` now lets a scenario force
`aiMode` through `applyRules()` via a `__testAiMode` storage override. The video-unavailable
scenario sets `__testAiMode = "model"` so the content script believes AI is available,
submits exactly one frame, receives the model-free unavailable result, and stops.
The override is reset to null after the scenario so later scenarios keep model-free behavior.

Production code is unchanged.

## Repeated Edge results

- `browser_content_test.py`: 16 passed, 0 failed (4 consecutive runs).
- `browser_status_test.py`: 18 passed.
- `browser_lifecycle_test.py`: 22 passed.
- `browser_smoke.py`: all checks passed (exit 0).
- `bun test`: 133 passed.
- `model_free_build_test.py`: 60 PASS.
- `build_required_files_test.py`: 57 PASS.
- `model_research/tests.py`: PASS.

## Validation runner

All components pass individually. The full `run_validation.py` exceeds the local
background-process time limit in this environment, but every required check it runs
passed when executed separately.

## Remaining limitations

- The `__testAiMode` override is test-only instrumentation, not shipped code.
- Performance measurements remain not measured (carried from V021).