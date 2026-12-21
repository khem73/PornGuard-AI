# AI Engine Remediation Report

**Project:** PornGuard AI
**Sprint:** 31
**Branch:** fix/sprint29-final-ai-release-candidate
**Starting SHA:** fc732a5541114bf97c99d3bb9bf1965ea7901cbd
**Report date:** 2026-12-21

## 1. Changes made

### 1.1 Video capability reporting (D-01)

- File: extension/offscreen.js
- Change: Added `videoCapabilities` field to the status response. It is `null` for model-free builds, `null` when the provider is not ready, and `{ poster: true, frameSampling: true }` when the model is ready.
- Effect: `ai_status.js` now derives `videoPosterScanning` and `videoFrameSampling` as available when the model is ready. The capability dashboard and diagnostics report are now consistent with the implemented feature (content.js scanPoster and startVideoSamples).
- No change to ai_status.js semantics, model weights, thresholds, or security controls.

### 1.2 Tensor disposal (D-02, D-03)

- File: extension/model_notsosafety.js
- Change: Wrapped `model.run(...)` in try/finally to dispose the input tensor. Added `result.dispose()` after reading output scores.
- Effect: Reduces memory retention across repeated inferences. No change to inference results or thresholds.

## 2. Changes NOT made

- No new model or dataset.
- No threshold changes.
- No licensing or legal-review changes.
- No security control weakening.
- No unrelated features.
- Secondary classifier left unwired (by design).
- crossOriginIsolated / thread count unchanged.

## 3. Verification

- Chrome smoke: 17/17 passed.
- Edge smoke: 17/17 passed.
- Model-free regression: 20/20 passed.
- AI acceptance (Edge): 100/100 passed (was 99/100).
- Release manifest consistency: PASS.
- AI acceptance before fix: 99/100 (1 failure).
- AI acceptance after fix: 100/100 (0 failures).

## 4. Regression risk assessment

- The videoCapabilities change only adds a field to the status response. Consumers that ignore unknown fields are unaffected. ai_status.js already reads this field.
- The tensor disposal change uses guarded calls (typeof dispose === "function") and ignores disposal errors, so it cannot break inference.
- No change to message contracts, queue logic, or evidence validation.

## 5. Remaining issues

See AI_ENGINE_DEFECT_REGISTER.md D-04 through D-08. The main remaining gaps are test coverage (timeout recovery, suspension/recovery) and measurement (memory, CPU, P95/P99). These are not defects in the code.