# PornGuard AI V022 — Developer Learning Guide

Date: 17 December 2026
Status: RESEARCH/EDUCATION. Beginner-friendly.

## 1. What an AI provider is

A provider is the piece of code that loads a model, runs inference on an image, and returns a result. In PornGuard, the provider lives in the offscreen document (offscreen.js) and is implemented by an adapter (model_nudenet.js). The rest of the extension talks to the provider through messages, not directly.

## 2. Classifier vs object detector

- Classifier: returns one or more probabilities for the whole image (Owen XS: NSFL/NSFW/SFW; NotSoSafety: 4 labels).
- Object detector: returns bounding boxes plus class scores (NudeNet: 18 labels + boxes). PornGuard blurs whole elements, so boxes are used for scoring only.

## 3. What a model adapter does

An adapter converts between the model's native format and the shared contract:
- load() the ONNX session.
- preprocess() the image into the model's expected tensor.
- run inference.
- interpret raw output into normalized evidence.
- dispose() resources.
- Never applies thresholds (those belong to policy).

## 4. What inference means

Inference is running the trained model on one image to produce scores. It is local (WASM in the browser). No image leaves the device.

## 5. What preprocessing means

Preprocessing turns a JPEG/PNG into the exact tensor the model expects: resize, pad, color order (RGB vs BGR), normalization (0..1 or [-1,1]), layout (NCHW). Each model needs its own preprocessing. Getting it wrong makes every verdict wrong.

## 6. Why model output must be validated

Models can produce NaN, Infinity, out-of-range scores, wrong shapes, or unknown classes. The adapter must reject these. The shared policy (validateFreshResult, rememberedVerdict) provides a second check.

## 7. Why UNKNOWN and ERROR must never become SAFE

A missing or invalid result is not evidence of safety. Converting it to SAFE would fail open and show explicit content. Fail closed: invalid -> error/unknown, never safe.

## 8. What ONNX Runtime Web does

ONNX Runtime Web runs the model in the browser using WebAssembly (1 thread here, no WebGPU). It loads the .onnx file and executes the graph.

## 9. What the offscreen document does

A service worker stops after ~30s and runs WASM poorly. The offscreen document is a hidden page that hosts the model, the queue, and disposal logic. It answers messages from the background script.

## 10. How the shared policy works

policy.js contains thresholds (SENSITIVITY), verdictFromScores, scoreVerdict (NudeNet box scoring), validateFreshResult (fresh scan), rememberedVerdict (cached scan). It is pure JS (no browser API) so it runs under Bun for tests.

## 11. How a future model could connect

1. Add an adapter module (e.g. model_owen.js) implementing createProvider().
2. Set AI_CONFIG.provider to the new id.
3. Add a dynamic import branch in offscreen.js getProvider().
4. Keep policy.js unchanged; adapter maps to normalized scores.
5. Add versioned memory records; ignore old records.

## 12. What the mock provider teaches us

The mock provider (tools/v022_mock_provider.mjs) simulates success, explicit, suggestive, unavailable, init failure, inference failure, timeout, delayed, malformed, invalid score, wrong verdict, NaN, queue saturation, repeated init, disposal, recovery, and stale results. It runs 100+ deterministic calls through the real policy.js validation boundary, proving the contract works without a model.
