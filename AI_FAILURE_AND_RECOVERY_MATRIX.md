# AI Failure and Recovery Matrix

**Project:** PornGuard AI
**Sprint:** 30
**Branch:** fix/sprint29-final-ai-release-candidate
**Report date:** 2026-12-21

## 1. Purpose

Documents how the AI engine handles failures and recovers. Each row: failure mode, detection, response, recovery, verification status.

## 2. Matrix

| # | Failure mode | Detection | Response | Recovery | Verified? |
|---|---|---|---|---|---|
| 1 | Model file missing | getProvider throws on load | Reports ai-unavailable, modelFree handling in content.js | None needed; build is model-free | Yes (smoke phase_two) |
| 2 | Model load fails (corrupt weights) | getProvider catch block | initOutcome=failed, initError set, unavailable set | Retry on next request (providerLoading reset) | Code path reviewed |
| 3 | Inference timeout (>10s) | classifyWithDeadline timer | Returns {error: inference-timeout}; stalledProvider set; further inference refused | Provider retired (retireProvider) when late result settles; next request creates new provider | Code path reviewed |
| 4 | Late result after timeout | done flag check | Result dropped (rejectedLateResults++); provider retired | New provider created on next request | Code path reviewed |
| 5 | Stale provider (generation mismatch) | token !== requestSerial or generation mismatch | Returns {error: stale-provider} | Caller retries with fresh provider | Code path reviewed |
| 6 | Invalid image input (junk bytes) | Provider classify throws or returns error | Returns error, not safe; noteFailure in content.js | Next image processed normally | Yes (smoke selftest) |
| 7 | Empty/null input | hasBytes/hasBytes64 check in offscreen | Returns {error: invalid-request} | Caller handles; no inference attempted | Code path reviewed |
| 8 | Oversized input (>12 MB raw, >20 MB base64) | Size check in offscreen | Returns {error: invalid-request} | Caller handles | Code path reviewed |
| 9 | Invalid evidence from provider | checkProviderResult + validateEvidence | Returns {error: ai-failed, reason: invalid-evidence:*} | No safe verdict; content.js notes failure | Code path reviewed |
| 10 | Provider/model/version mismatch | checkProviderResult | Returns {error: ai-failed, reason: *-mismatch} | No safe verdict | Code path reviewed |
| 11 | Missing evidence object | checkProviderResult | Returns {error: ai-failed, reason: missing-evidence} | No safe verdict | Code path reviewed |
| 12 | Malformed result (non-object) | checkProviderResult | Returns {error: ai-failed, reason: malformed-result} | No safe verdict | Code path reviewed |
| 13 | Queue overflow (>8 concurrent) | queue.enqueue returns busy | Returns {error: busy}; queueFailures++ | Caller retries or skips | Yes (smoke queue check) |
| 14 | Cross-origin frame capture failure | canvas drawImage throws | Counted as unavailableCaptures; not scanned/clean | Next frame attempted at next interval | Yes (AI acceptance test) |
| 15 | AI becomes unavailable at runtime | isUnavailableResult in content.js | markAiUnavailable; stops all video timers; no new sampling | Remains unavailable until page reload or provider recovery | Yes (AI acceptance test) |
| 16 | Provider stale during load (disposed while loading) | startedGeneration !== providerGeneration | initOutcome=failed, initError=provider-stale; created provider disposed | Next request retries load | Code path reviewed |
| 17 | Offscreen page idle close (5 min) | setInterval idle check | disposeProvider then window.close() | Page recreated on next classifyBytes (chrome.offscreen.createDocument) | Code path reviewed |
| 18 | Sender not extension origin | sender.url check in offscreen | Message ignored (returns false) | None; security boundary | Code path reviewed |
| 19 | Secondary classifier (none in production) | N/A (secondary: null) | Cascade runs primary only; fusion has single contributor | N/A | By design |
| 20 | WebGPU unavailable | webgpuAvailable() returns false | Falls back to WASM (executionProvider=wasm) | No recovery needed; WASM is default | Yes (runtime metrics show wasm) |

## 3. Recovery guarantees

- No failure mode returns a "safe" verdict. All errors propagate as explicit error objects.
- Failures are counted separately (failedInference, unavailableCaptures, notScanned) and never added to imagesScanned or videoFramesScanned.
- successfulScanRate drops below 100% after a failure. Verified in AI acceptance test.

## 4. Untested recovery paths

- Actual timeout injection (no test forces a >10s inference).
- Provider retirement after late result (no test waits for late settle).
- Suspension/resume of service worker (Chrome may stop the worker after 30s; offscreen page persists but worker reconnection not tested).
- Memory pressure / OOM handling.

## 5. Remaining engineering blockers

1. Video capability reporting inconsistency (status dashboard shows unavailable, diagnostics shows true, content.js implements scanning).
2. Secondary classifier not wired (single-model cascade; consensus fusion has one contributor).
3. Thread count limited to 1 (crossOriginIsolated not active).
4. No per-file/per-block provenance tracking.
5. Accuracy not measured (no labelled evaluation set).
6. WebGPU path not exercised or verified.
7. Timeout recovery path not exercised by tests.
8. Suspension/recovery not directly tested.
9. Memory and CPU not measured.
10. Hardened and model-free build zips not present in this environment (package_content_test partial failure).