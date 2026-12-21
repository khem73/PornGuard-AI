# AI Engine Defect Register

**Project:** PornGuard AI
**Sprint:** 31
**Branch:** fix/sprint29-final-ai-release-candidate
**Starting SHA:** fc732a5541114bf97c99d3bb9bf1965ea7901cbd
**Report date:** 2026-12-21

## D-01 — Video capability reporting inconsistency (Medium, Fixed)

- **Description:** The capability dashboard reported "Video poster scanning: Unavailable" and "Video frame sampling: Unavailable" even when the model was ready and rules worked. The diagnostics report disagreed (showed them as true). The AI acceptance test "all capabilities available when model ready and rules work" failed (1 of 100 checks).
- **Reproduction:** Run `python tools/browser_ai_acceptance_test.py --headless`; observe the single failure.
- **Root cause:** `extension/ai_status.js` derives `videoPosterScanning` and `videoFrameSampling` from `engine.videoCapabilities`, but `extension/offscreen.js` never reported `videoCapabilities` in its status response. So the value was always undefined → false. Meanwhile `extension/content.js` implements both (scanPoster, startVideoSamples), so the feature worked but was under-reported.
- **Affected components:** extension/offscreen.js (status handler), extension/ai_status.js (consumer), tools/browser_ai_acceptance_test.py (test).
- **Proposed fix:** Add `videoCapabilities: { poster: true, frameSampling: true }` to the offscreen status response when the model is ready (and null otherwise). No change to ai_status.js semantics.
- **Verification test:** Re-run browser_ai_acceptance_test.py; expect 100/100 pass.
- **Final status:** Fixed and verified (100/100).

## D-02 — ONNX input tensor not disposed (Low, Fixed)

- **Description:** In `extension/model_notsosafety.js`, the input `ort.Tensor` created for inference was never disposed. This could leak memory across repeated inferences.
- **Reproduction:** Code inspection of the classify function.
- **Root cause:** `const tensor = new ort.Tensor(...)` followed by `model.run(...)` with no `tensor.dispose()` call.
- **Affected components:** extension/model_notsosafety.js (classify).
- **Proposed fix:** Wrap `model.run` in try/finally and call `tensor.dispose()` in the finally block.
- **Verification test:** Chrome and Edge smoke tests (selftest) still pass.
- **Final status:** Fixed and verified.

## D-03 — ONNX output tensor not disposed (Low, Fixed)

- **Description:** The output tensor returned by `model.run` was read (Array.from(result.data)) but never disposed.
- **Reproduction:** Code inspection.
- **Root cause:** Missing `result.dispose()` after reading scores.
- **Affected components:** extension/model_notsosafety.js (classify).
- **Proposed fix:** Call `result.dispose()` after `Array.from(result.data)`.
- **Verification test:** Chrome and Edge smoke tests still pass.
- **Final status:** Fixed and verified.

## D-04 — Secondary classifier not wired (Low, By design)

- **Description:** `ai_orchestrator.js` supports a secondary classifier, but offscreen passes `secondary: null`. Only the primary runs.
- **Root cause:** Intentional single-model design. No secondary model is bundled.
- **Final status:** Not a defect. No change. Documented.

## D-05 — Thread count limited to 1 (Low, Environmental)

- **Description:** `threadCount()` returns 1 because `crossOriginIsolated` is not active.
- **Root cause:** The offscreen document is not cross-origin isolated (no COOP/COEP headers).
- **Final status:** Not a code defect. Would require header changes and performance validation. Out of scope for this sprint.

## D-06 — Timeout recovery not exercised (Low, Not a defect)

- **Description:** The timeout → stalledProvider → retireProvider path is implemented but not exercised by tests.
- **Final status:** No code change. Test gap documented.

## D-07 — Suspension/recovery not tested (Low, Not a defect)

- **Description:** Service worker suspension and offscreen page recreation not directly tested.
- **Final status:** No code change. Test gap documented.

## D-08 — Memory and CPU not measured (Low, Not a defect)

- **Description:** No browser memory/CPU profiling performed.
- **Final status:** No code change. Measurement gap documented.

## Summary

- Defects reproduced: D-01 (via acceptance test), D-02/D-03 (via code inspection).
- Defects fixed: D-01, D-02, D-03.
- Defects by design/environmental: D-04, D-05.
- Test gaps documented: D-06, D-07, D-08.