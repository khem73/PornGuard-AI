# AI Performance Benchmark

**Project:** PornGuard AI
**Sprint:** 30
**Branch:** fix/sprint29-final-ai-release-candidate
**Report date:** 2026-12-21

## 1. Method

Benchmarks run inside the real browser runtime via the extension selftest page (tools/browser_selftest.js), invoked by tools/browser_smoke.py. Measurements are taken with performance.now() in the offscreen document. No mocked values. No invented measurements.

Harness: tools/browser_smoke.py (phase one, with model). Synthetic JPEG images (640x480 gradient + shapes, no people) used as input. 10 warm runs after one cold run.

Machine-readable results: tools/browser_smoke_chrome_report.json, tools/browser_smoke_edge_report.json, tools/browser_ai_acceptance_report.json.

## 2. Model initialization time

| Browser | Init ms | Outcome | Notes |
|---|---|---|---|
| Chrome 159.0.8154.113 | 359 | success | From AI acceptance test runtime metrics |
| Edge 159.0.4402.72 | not separately reported | success | Warm-up included in cold run |

## 3. Cold-start latency (load + decode + resize + inference)

| Browser | Cold ms |
|---|---|
| Chrome | 179.6 |
| Edge | 97.3 |

Cold start includes model load, image decode, resize to 256x256, and inference.

## 4. Warm inference latency

| Browser | Median (ms) | Max (ms) | Min (ms) | Samples |
|---|---|---|---|---|
| Chrome | 198.55 | 216.9 | not reported | 10 |
| Edge | 100.25 | 107.7 | 93.5 | 10 |

P50/P95/P99: with only 10 samples per browser, P95 and P99 are not statistically meaningful. Reported median as P50 proxy. For better percentile data, the offscreen latencySamples array (max 500 samples) accumulates across the page lifetime but is not persisted.

## 5. Additional image sizes

| Browser | Wide picture (ms) | Tall picture (ms) |
|---|---|---|
| Chrome | 223 | not recorded |
| Edge | 100.4 | 90.9 |

## 6. AI acceptance test runtime (Edge, single session)

- Inference completed: 3
- Inference failed: 1
- Average inference: 182 ms
- Max inference: 285 ms
- Timeouts: 0
- Queue failures: 0
- Latency samples: 3, total 553 ms, max 289 ms, last 142 ms

## 7. Memory consumption

Not measured. No browser memory profiler was invoked in this sprint. The offscreen page closes after 5 minutes of idle time (IDLE_CLOSE_MS = 5 min) to release model memory. provider.dispose() is called on pagehide. Limitation documented.

## 8. CPU utilization

Not measured. No CPU profiling tool was invoked. Limitation documented.

## 9. Queue wait time

- Queue max: 8 (MAX_QUEUE)
- Queue wait count, total ms, max ms, and average tracked in runtimeMetrics().
- In the smoke test, 20 concurrent requests were sent; busy answers returned for overflow. No queue wait data captured in the report files. Limitation: queue wait metrics are in-memory only and reset when the offscreen page closes.

## 10. Error and timeout rates

- Timeouts: 0 (all tests)
- Inference failures: 1 (AI acceptance test, intentional invalid input)
- Queue failures: 0
- Error rate: 1 failure out of 4 inference attempts in the AI acceptance session (25%). This failure was a deliberately invalid image input (junk bytes / cross-origin capture), not a model error.

## 11. Recovery behavior

- Invalid input (junk bytes) returns an error, not a safe verdict. Verified.
- Missing model reports ai-unavailable, never safe. Verified.
- Timed-out inference marks the provider as stalled; further inference refused until settled. Not exercised by tests (no artificial delay injected). Code path reviewed.
- Late results after timeout are dropped and the provider is retired. Code path reviewed.

## 12. Reproducibility

- Run Chrome: python tools/browser_smoke.py --browser chrome
- Run Edge: python tools/browser_smoke.py --browser edge
- Run AI acceptance: python tools/browser_ai_acceptance_test.py --headless
- Run model-free: python tools/browser_model_free_test.py
- Results written to tools/browser_smoke_*_report.json and tools/browser_ai_acceptance_report.json.

## 13. Limitations

- P95/P99 not computed (insufficient samples: 10 per browser).
- Memory and CPU not measured.
- No cross-machine or cross-hardware comparison.
- Measurements from a single machine (Windows, x86-64). Not generalizable.