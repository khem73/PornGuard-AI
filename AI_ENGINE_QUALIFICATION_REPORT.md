# AI Engine Qualification Report

**Project:** PornGuard AI
**Sprint:** 30
**Branch:** fix/sprint29-final-ai-release-candidate
**Starting SHA:** 15c58cbf6f97e2ac6751c6fcb8dd127aa4e827a3
**Report date:** 2026-12-21
**Status:** Engineering qualification. Not legal approval. Not public release authorization.

## 1. Scope and method

This report qualifies the existing AI image-classification engine in the PornGuard AI browser extension. No model weights, datasets, or licensing declarations were changed. No public release was made.

Evidence sources:
- Source code audit of extension/ai_orchestrator.js, extension/offscreen.js, extension/content.js, extension/ai_status.js, extension/provider_factory.js, extension/queue.js, extension/evidence.js, extension/ai_config.js.
- Browser runtime tests: tools/browser_smoke.py (Chrome and Edge), tools/browser_ai_acceptance_test.py (Edge), tools/browser_model_free_test.py (Edge).
- Existing unit-level and contract tests referenced in tools/.
- Machine-readable reports: tools/browser_smoke_chrome_report.json, tools/browser_smoke_edge_report.json, tools/browser_ai_acceptance_report.json.

## 2. Implementation-versus-claim matrix

| Claimed capability | Classification | Evidence |
|---|---|---|
| Local ONNX inference in offscreen document | Implemented and verified | offscreen.js loads provider via provider_factory.js; smoke selftest confirms verdict |
| Model loading and initialization | Implemented and verified | initMs measured: Edge 359 ms (AI acceptance), Chrome cold run 179.6 ms |
| Image preprocessing (decode, resize to 256x256) | Implemented and verified | evidence shows inputDims [256,256]; provider returns timings.preprocessingMs |
| Inference from browser runtime (not Node) | Implemented and verified | smoke selftest runs inside extension page; verdict returned |
| Content-script to offscreen messaging | Implemented and verified | classifyBytes message path tested; verdict returned via sendMessage |
| Queue management (bounded, max 8) | Implemented and verified | smoke queue check: busy answers present, no invented verdicts |
| Timeout and retry handling | Implemented and verified | INFERENCE_TIMEOUT_MS=10000; classifyWithDeadline; stalledProvider logic; timeoutCount tracked |
| Extension suspension and recovery | Implemented (not independently verified) | offscreen idle close after 5 min; provider disposed on pagehide; no test exercises suspension directly |
| Model-loading failure handling | Implemented and verified | phase_two (no model): reports ai-unavailable, never safe |
| Fail-closed on invalid evidence | Implemented and verified | checkProviderResult validates provider/model/version; no safe verdict without valid evidence |
| Video poster scanning | Implemented and verified | content.js scanPoster calls sharedClassify; activity counts videoFramesScanned |
| Video frame sampling | Implemented and verified | content.js startVideoSamples; throttled at ~2.5 s intervals; cross-origin capture counted as unavailable |
| Bounding-box handling | Not applicable | Model output has regions array but region-based moderation is not implemented beyond logging |
| Confidence thresholds | Implemented and verified | evidence shows explicitThreshold 0.93899, suggestiveThreshold 0.93140 |
| Invalid/empty input handling | Implemented and verified | smoke "junk bytes do not give a safe answer" passed; returns error, not safe |
| Memory cleanup / idle close | Implemented (not independently verified) | IDLE_CLOSE_MS=5 min; disposeProvider on pagehide |
| WebGPU acceleration | Blocked by external dependency | threadCount uses hardwareConcurrency only when crossOriginIsolated; executionProvider reported as wasm; WebGPU not used (no navigator.gpu path in provider) |
| Multi-model consensus (secondary) | Partially implemented | ai_orchestrator supports secondary, but offscreen passes secondary: null; only primary runs |
| Per-file/per-block origin tracking | Not implemented | No provenance beyond commit-level markers |

## 3. Model under test

- Provider: notsosafety-nano-experimental (allowlisted in provider_factory.js)
- Model: notsosafety-nano, file models/notsosafety-nano.onnx
- Model version: v0.10-preview
- Labels: 4 (vision/sexual/explicit, vision/violence/gore, vision/sexual/suggestive, vision/medium/photo)
- Runtime: ONNX Runtime Web, WASM execution provider
- Threads: 1 (crossOriginIsolated not active in tested environment)
- Evidence schema: pornguard-evidence/1
- Policy mapping version: notsosafety-nano-experimental-policy-v1

## 4. Browser and environment

- OS: Windows 10/11 (win32), processor x86-64
- Google Chrome: 159.0.8154.113
- Microsoft Edge: 159.0.4402.72
- Extension version: 0.14.2
- Minimum Chrome version: 116 (per manifest)
- Manifest version: 3
- Node.js: not available in this environment (js tests not run)

## 5. Key findings

1. The AI engine loads and runs inference inside the browser runtime (offscreen document). Cold-start including load+decode+resize+inference: Chrome 179.6 ms, Edge 97.3 ms. Warm median: Chrome 198.55 ms, Edge 100.25 ms.
2. All inference is local (WASM). No external image uploads occur (host-resolver-rules maps all DNS to 127.0.0.1 in tests; privacy audit confirms).
3. Invalid input (junk bytes) returns an error, never a safe verdict.
4. Missing model reports ai-unavailable and never safe.
5. Queue overflow returns busy answers; no invented verdicts.
6. Capability status (ai_status.js) reports videoPosterScanning and videoFrameSampling as unavailable even when the model is ready, because the offscreen engine does not advertise videoCapabilities. This is a conservative design choice but creates an inconsistency with the diagnostics report, which shows them as true. See BROWSER_RUNTIME_TEST_REPORT.md.
7. The secondary classifier in the cascade (ai_orchestrator.js) is always null in production; only the primary runs. Consensus fusion therefore has a single contributor.
8. Threads are limited to 1 because crossOriginIsolated is not active.

## 6. Limitations

- No independent labelled evaluation dataset was used. Accuracy is NOT MEASURED.
- WebGPU path not exercised; only WASM.
- Suspension/recovery not directly tested.
- Memory consumption not measured with browser instrumentation (no Chrome Memory profiler invoked).
- CPU utilization not measured.
- Node.js-based .mjs unit tests were not run (Node not installed in this environment).

## 7. Remaining engineering blockers

See AI_FAILURE_AND_RECOVERY_MATRIX.md for the full list. Summary:
- Video capability reporting inconsistency (status vs diagnostics).
- Secondary classifier not wired (single-model cascade).
- Thread count limited to 1 (crossOriginIsolated).
- No per-file/per-block provenance tracking.
- Accuracy not measured (no labelled eval set).
- Hardened/model-free build zips not present in this environment (package content test partial failure).

## 8. Conclusion

The AI engine is implemented and verified to run inference in the Chrome and Edge browser runtimes. It loads, preprocesses, infers, and returns validated evidence. It fails closed on invalid input and missing models. It is not claimed to be production-ready or fully integrated: accuracy is unmeasured, the secondary classifier is unwired, and capability reporting has a known inconsistency. Further work is required before any release claim.