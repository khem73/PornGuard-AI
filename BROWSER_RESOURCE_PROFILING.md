# Browser Resource Profiling

**Project:** PornGuard AI
**Sprint:** 36
**Branch:** fix/sprint29-final-ai-release-candidate
**Report date:** 2026-12-21

## 1. Available measurements

| Metric | Chrome | Edge |
|---|---|---|
| Cold start (ms) | 179.6 | 97.3 |
| Warm median (ms) | 198.55 | 100.25 |
| Warm max (ms) | 216.9 | 107.7 |
| AI init (ms) | not measured | 359 |
| Inference avg (ms) | not measured | 182 |
| Inference max (ms) | not measured | 285 |
| Timeouts | 0 | 0 |
| Queue failures | 0 | 0 |

## 2. Not measured

- Memory consumption: not measured (no instrumentation).
- CPU utilization: not measured.
- P95/P99: not computed (insufficient samples).
- Queue wait time: not reported.
- Resource consumption during video sampling: not measured.

## 3. Instrumentation overhead

Not assessed. The existing perf test (browser_perf_test.py) measures wall-clock timing only.

## 4. Acceptance

NOT MET for full resource profiling. Memory, CPU, P95/P99, and video sampling resources remain unmeasured. These are P2 blockers.