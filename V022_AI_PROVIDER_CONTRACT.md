# PornGuard AI V022 — AI Provider Contract

Date: 17 December 2026
Status: RESEARCH / ARCHITECTURE. No production code changed. No model integrated.

## 1. Purpose

This contract defines a common AI provider boundary so a future model can be
connected through an adapter without rewriting the content pipeline,
background processing, shared policy, or user interface.

It supports:
1. Object detectors (e.g. NudeNet 320n).
2. Three-class classifiers (e.g. Owen XS: NSFL/NSFW/SFW).
3. Multilabel classifiers (e.g. NotSoSafety Nano: 4 labels).
4. Future models with different input dimensions, output formats, class structures.

## 2. Architecture overview

```
Content script
   -> background.js (applyRules, storage, queue, messages)
        -> offscreen.js (provider-neutral runtime, queue, messages)
             -> provider adapter (model-specific)
                  -> ONNX Runtime Web (WASM)
             <- normalized evidence
        <- shared policy (policy.js) validates
   <- protection response (verdict + score)
Caching: media memory (versioned records)
```

Separation:
- Provider adapter: model-specific load, preprocess, infer, interpret, dispose.
- Shared policy (policy.js): thresholds, verdict, validation. Never parses model output.
- Offscreen runtime: provider-neutral queue, messages, disposal, idle close.
- Background: rules, storage, aiMode, messages to content.
- Content: state, chip, blur, video sampling.

## 3. Provider lifecycle

Operations:
- createProvider(): factory, returns provider object. No I/O.
- load(): initialize session/resources. Idempotent; reentrant calls share one loading promise. Returns session. Throws on failure.
- isReady(): boolean ready state.
- isLoading(): boolean loading state.
- classify(message): run inference, return normalized result or throw.
- dispose(): release resources; idempotent and safe to repeat.
- reset/reinit: after error, load() may be called again.

States: uninitialized -> loading -> ready | error -> (dispose) -> disposed -> (load) -> ready.

Error recovery: on load failure, state=error, unavailable reason set; later load() retries.

Repeated initialization: must reuse the session; initCount must not grow unbounded; no resource leak.

Repeated disposal: safe; second call is a no-op.

## 4. Input contract

Accepted image representation:
- Bytes (Uint8Array) plus mime type, OR a data URL decoded by the caller.
- The adapter owns decode to a bitmap/canvas.

Input validation:
- Decode failure -> error, never safe.
- Empty/oversized image -> error.
- Dimensions below minimum -> error.

Preprocessing ownership:
- Each adapter owns its preprocessing. The shared layer must not assume a fixed size.
- NudeNet: 320x320, pad to square black, BGR, /255.
- Owen XS: 224x224, RGB, 0..255, NCHW.
- NotSoSafety: 256x256, letterbox bicubic, pad 128, (byte/255-0.5)/0.5, optional tiling.

Color format, data type, dimensions are adapter-defined and documented per adapter.

Invalid image handling: fail closed (error), never safe.

## 5. Output contract

Separate stages:
1. Raw model output: tensor/array from ONNX Runtime.
2. Model-specific interpretation: adapter converts raw output to normalized evidence.
3. Class identities: adapter-defined labels (NudeNet 18, Owen 3, Nano 4).
4. Score validation: finite, in [0,1], correct shape, sum tolerance where applicable.
5. Normalized evidence: { verdict?, explicit_score, suggestive_score, ... } or { error }.
6. Shared policy input: validateFreshResult and verdictFromScores.

Shared policy must not depend on native class labels. Adapters map to the shared score fields.

## 6. Shared safety boundary

Verdict vocabulary:
- SAFE: explicitly validated safe result.
- EXPLICIT: valid result interpreted as explicit.
- SUGGESTIVE: valid result interpreted as suggestive.
- UNKNOWN: insufficient or ambiguous evidence.
- ERROR: failed or invalid processing.

Never convert to SAFE:
- Missing outputs.
- NaN or Infinity.
- Scores outside expected range.
- Invalid tensor dimensions.
- Unknown classes.
- Malformed output.
- Timeout.
- Provider failure.
- Unsupported result format.

All adapters pass through shared result validation (validateFreshResult) and policy (verdictFromScores, rememberedVerdict).

No production thresholds are invented in this phase; existing thresholds remain unchanged.

## 7. Normalized result shape

Success (NudeNet-style):
```
{ verdict: "safe"|"explicit"|"suggestive", score, explicit_score, suggestive_score, sensitivity, reasons, labels, ms }
```

Error:
```
{ error: "ai-unavailable"|"ai-failed"|"invalid-..." , reason? }
```

Cached (remembered):
```
{ verdict, score, explicit_score, suggestive_score, sensitivity, reasons, memory: true }
```

## 8. Queue and concurrency

- MAX_QUEUE = 8. 9th request returns { error: "busy" }.
- Serial execution through a promise chain.
- Stale results: a generation counter prevents an older async result from overwriting newer protection state.

## 9. Caching and state

- mediaMemory stores verdict, score, timestamp, model_id, model_sha256, policy_version, schema_version.
- On model change, old records are ignored and rescanned.
- Cached results must pass rememberedVerdict validation; invalid records are rejected, never treated as safe.

## 10. Disposal and resources

- dispose() releases the session and canvas.
- Offscreen page closes after 5 idle minutes.
- pagehide disposes.
- close message disposes then closes window.

## 11. Example request/response

Request (offscreen):
```
{ target: "offscreen", type: "classifyBytes", bytes64, mime, sensitivity }
```

Response success:
```
{ verdict: "explicit", score: 0.9, explicit_score: 0.9, suggestive_score: 0.1, sensitivity: "medium", reasons: [...], labels: [...], ms: 12.3 }
```

Response unavailable:
```
{ error: "ai-unavailable", reason: "model-not-bundled", modelFree: true }
```

Response busy:
```
{ error: "busy" }
```

## 12. Compatibility notes

- Provider id stored in AI_CONFIG.provider.
- Model-free build sets provider "none" and returns unavailable before any fetch.
- Adding a new provider means: new adapter module, AI_CONFIG entry, and offscreen dynamic import branch. Shared policy unchanged.
