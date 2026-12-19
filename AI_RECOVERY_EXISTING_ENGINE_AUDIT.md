# AI Recovery — Existing Engine Audit

Date: 2026-12-19
Scope: The on-device AI pipeline in `guardian/extension/` (model-backed build profile).

## 1. Model artifact

- Model file: `models/nudenet-320n.onnx` (relative to extension root).
- Provider: `nudenet-320n`; model id `nudenet-320n`; version `v0.14.1`.
- Source: NudeNet v3.4 weights release (GitHub `notAI-tech/NudeNet`, tag `v3.4-weights`). Based on Ultralytics YOLOv8n.
- SHA-256: referenced in `tools/verify_final_dev_build.py` and `tools/final_dev_build_verification.json`; exact value stored in the verification tooling (not reproduced here).
- Architecture: YOLOv8n object detector, 18 classes (see engine.js LABELS), input 320x320, output `[1, 4+18, rows]`.
- ONNX Runtime: `onnxruntime-web` (WASM provider), vendored under `vendor/ort/`.
- Build includes ONNX Runtime Web files and the model only in the model-backed profile (`build.py` dev/profile). The public profile strips them.

## 2. Pipeline components

| Component | File | Status |
|-----------|------|--------|
| Provider config | `ai_config.js` | Functional (model-backed) |
| Model-specific inference | `model_nudenet.js` | Functional: loads ONNX, preprocesses, runs, postprocesses |
| Shared engine (scoring, NMS, tensor) | `engine.js` | Functional; parity-tested with Python |
| Policy (thresholds/verdict) | `policy.js` | Functional |
| Evidence normalisation | `evidence.js` | Functional |
| Queue/concurrency | `queue.js` + offscreen | Functional, bounded (MAX_QUEUE=8) |
| Offscreen runtime | `offscreen.js` | Functional, provider-neutral |
| Provider factory | `provider_factory.js` | Functional, allowlist-based |
| Background worker bridge | `background.js` | Functional (warmUp, classify, status) |
| Content script integration | `content.js` | Functional (image/video scanning) |
| UI (dashboard/popup/options) | various | Functional, with honest status |
| Python detector (desktop) | `detector.py` (nudenet) | Functional but separate |

## 3. Preprocessing

- Image bytes -> Blob -> createImageBitmap.
- Pad to square with black on right/bottom (cv2.copyMakeBorder equivalent).
- Resize to 320x320 with bilinear smoothing.
- RGBA -> NCHW float32 tensor, BGR channel order, divided by 255.
- Matches Python detector output for parity.

## 4. Inference

- ORT InferenceSession with WASM execution provider, graphOptimizationLevel "all".
- Single thread (`ort.env.wasm.numThreads = 1`, proxy false).
- Input tensor float32 [1,3,320,320]; output [1,22,rows].
- Postprocess: per-row best class, threshold 0.2, NMS (score 0.25, IoU 0.45, class-agnostic).
- Scoring: explicit/suggestive class sets, sensitivity (low/medium/high), verdictFromScores.

## 5. Video processing

- Content script scans video posters and samples frames every 2.5s.
- First explicit frame pauses and blurs the video.
- Results cached in mediaMemory (local, up to 5000 entries, 30 days).

## 6. Concurrency, queue, timeouts

- Bounded queue (MAX_QUEUE=8).
- Inference deadline 10s (INFERENCE_TIMEOUT_MS).
- Timed-out call marks provider stalled; further inference refused until settled.
- Provider retired after late settlement.
- Idle close after 5 min quiet.

## 7. Failure handling

- Model load failure -> unavailable state, no "safe" answer.
- Invalid evidence -> error, never safe.
- Timeout -> explicit error, never a verdict.
- Provider staleness rejected.
- No image uploaded; fetch from original media host may send cookies.

## 8. UI integration

- Dashboard AI Protection panel: build type, runtime state, capabilities, performance table, warm-up button.
- Popup: status text, stats, "Clear media memory".
- Onboarding: step 1 describes AI scanning (model-backed only).
- Options: sensitivity, block style, reveal (AI-gated).

## 9. Tests

- `tools/parity_test.py`: compares JS engine output to Python detector on same model output.
- `tools/browser_selftest.js`, `browser_timeout_recovery_test.py`, `browser_page_text_test.py`: real Edge integration tests.
- `tools/v026_provider_factory_test.mjs`: provider factory checks.
- `tools/model_free_build_test.py`: verifies model-free build excludes model/runtime.
- `tools/verify_final_dev_build.py`: full dev build verification (31 checks; the earlier "110 checks" figure was incorrect).

## 10. Known limitations

- Only Edge verified; Chrome not tested.
- AI precision/recall not measured.
- Real social-feed blur and video playback not tested.
- Single WASM thread (no cross-origin isolation assumed).
- 10s inference timeout may be too tight or too loose for some hardware.
- No GPU acceleration (WASM only).
- Model rights unresolved (AGPL).
- Training data provenance unresolved (CSAM findings).