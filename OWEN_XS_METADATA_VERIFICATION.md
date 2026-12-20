# Owen XS Metadata Verification

Date: 20 December 2026
Status: **RESEARCH ONLY — NOT VERIFIED AGAINST REAL ARTIFACT — NOT APPROVED**

## Pinned candidate

| Item | Value | Source |
|---|---|---|
| Repository | `OwenElliott/image-safety-classifier-xs` | `AI_COMPLIANT_INTEGRATION_EXPERIMENT.md`, `tools/model_research/qual_harness/owen_scoring.js` |
| Revision | `2b33625727f94d117e9896bec2521d8fa030caa2` | same |
| Expected artifact path | `onnx/image-safety-classifier-xs.onnx` | mission B1 |
| Recorded model SHA-256 | `8c28c49d9075f3ad15ebdc2961f02d5b3f99be944815b848b49c9f0e6f3fb689` | `tools/model_research/qual_harness/owen_scoring.js` (`OWEN_MODEL_SHA256`) |
| Declared weight licence | MIT (fine-tuned weights), Apache-2.0 (SwiftFormer base) | experiment report |
| Class labels (pinned order) | `NSFL`, `NSFW`, `SFW` | `owen_scoring.js` (`OWEN_LABELS`) |
| Output name (assumed) | `probabilities` | `owen_scoring.js` (`OWEN_OUTPUT_NAME`) |
| Output shape (assumed) | `[1, 3]` | `owen_scoring.js` (`OWEN_OUTPUT_SHAPE`) |
| Input (assumed) | 224 x 224 RGB | `engine_owen_xs.js` (`INPUT = 224`) |

## Verified items (code-level, no artifact)

| Item | Status | Evidence |
|---|---|---|
| Pinned revision string in code | CONFIRMED | `OWEN_REVISION` in `tools/v025_adapters.mjs`, `OWEN_REVISION` used in evidence provenance |
| Recorded SHA-256 string in code | CONFIRMED (as a string only) | `OWEN_MODEL_SHA256` in `owen_scoring.js` |
| Label order constant | CONFIRMED as a constant | `OWEN_LABELS`, `LABELS` in `engine_owen_xs.js` |
| Provider id / model id / version | CONFIRMED | `OWEN_PROVIDER`, `OWEN_MODEL`, `OWEN_MODEL_VERSION` in `engine_owen_xs.js` |
| Experimental factory registration | CONFIRMED | `provider_factory_experimental.js` lists Owen |
| Adapter unit tests | CONFIRMED | `tools/owen_xs_adapter_test.mjs` 20/20 |
| Provider integration test (mocked) | CONFIRMED | `tools/owen_xs_provider_integration_test.mjs` 54/54 |

## Not verified (no artifact available)

The following require direct ONNX inspection and are recorded as **NOT VERIFIED**:

1. **Real model file presence / hash.** No weights were downloaded. The SHA-256 above is a recorded string; it has not been checked against an actual file in this environment.
2. **Input tensor name.** Assumed from inference code; not confirmed from metadata.
3. **Input tensor shape and dtype.** Assumed `[1, 3, 224, 224]` float32; not confirmed.
4. **Output tensor name.** Assumed `probabilities`; not confirmed. The production code in `model_owen_xs.js` uses `model.inputNames[0]` / `model.outputNames[0]`, which is runtime-flexible but unverified against the real model.
5. **Output dimensions.** Assumed `[1, 3]`; not confirmed.
6. **Class ordering in the real model.** The constant `[NSFL, NSFW, SFW]` is an assumption. If the real model uses a different order, every verdict is wrong.
7. **Probability semantics.** Assumed softmax probabilities summing to 1. The qual harness enforces sum tolerance 1e-3, but this has not been checked on real output.
8. **Normalization / preprocessing.** The adapter divides RGBA by 255 (0..1). The SwiftFormer base may expect ImageNet mean/std normalization. **This is an open discrepancy.**
9. **Softmax handling.** The model may output logits or already-softmaxed probabilities. The adapter applies softmax unconditionally in `engine_owen_xs.js`. If the model already outputs probabilities, this double-applies softmax and corrupts results.
10. **Resizing / cropping.** The adapter letterboxes into a 224 square with black padding and low-quality smoothing. The training preprocessing (center crop vs. resize) is unknown.
11. **Architecture details.** SwiftFormer XS base + fine-tuned head; exact layer changes unknown.
12. **ONNX export notices.** Not inspected.

## Discrepancy to investigate

The model configuration and its documented ONNX inference path may disagree on preprocessing. Specifically:

- `engine_owen_xs.js` `toTensorFromRGBA` only divides by 255 (no mean/std).
- `owen_scoring.js` assumes softmax output.
- `model_owen_xs.js` applies `softmax` again to the raw output.

If the ONNX file already contains a softmax (common for classifier exports), the adapter double-applies it. If it outputs logits, the adapter is correct. This cannot be resolved without inspecting the artifact. Until resolved, **do not apply additional softmax, normalization or preprocessing without proving it is required.**

## Recommendation

Record all items above as NOT VERIFIED until the artifact is available. Do not bundle or download weights. If the artifact becomes available, inspect metadata first (input/output names, shapes, dtypes) before any integration change. Any preprocessing change must be justified by measured evidence.