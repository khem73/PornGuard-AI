# PornGuard AI V025 — Provider Performance Report

Date: 18 December 2026
Status: SYNTHETIC MOCK MEASUREMENTS ONLY. No model benchmark run.
No weights downloaded.

Tool: `tools/v025_perf_probe.mjs` -> `tools/v025_perf_report.json`.
Environment: Bun 1.4.2 on Windows x64 (user machine), mock conformance
provider with a 1 ms synthetic delay, JavaScript heap only. These numbers
measure orchestration overhead, not model inference and not Edge process
memory.

## Results (one run, 18 December 2026)

Initialization / lifecycle (5 repetitions, milliseconds):

| Metric | Average |
|---|---|
| Initialization | 0.073 ms |
| Reinitialization | 0.005 ms |
| Disposal | 0.012 ms |

200-request queue workload:

| Metric | Value |
|---|---|
| Requests completed | 200 |
| Rejected | 0 |
| Total elapsed | 380.4 ms |
| Queue wait avg / p95 | 6.47 ms / 12.72 ms |
| Processing avg / p95 | 1.88 ms / 2.43 ms |
| Completion avg / p95 | 8.35 ms / 14.89 ms |
| Queue length after drain | 0 |
| Provider calls | 200 |
| Heap before / after / delta | 1.16 MB / 1.55 MB / +0.39 MB |

Queue saturation check: `busy` returned = true; queue length after drain = 0.

## Interpretation

- Queue wait is the main part of completion time because the shared queue
  is serial, as designed. Processing includes the mock 1 ms delay.
- Heap delta after 200 chained mock requests is small (+0.39 MB). This is
  JavaScript heap in Bun, not browser memory.
- No model weights, WASM runtime, or Edge processes were measured in this
  probe. Real model initialization/inference numbers stay in the existing
  research reports (`V016_NOTSOSAFETY_NANO_EXPERIMENT.md`,
  `owen_benchmark_report.json`, `V021_PERFORMANCE_RESULTS.md`) and are not
  compared here because environments and methods differ.
- Edge process-tree memory from earlier research includes browser overhead
  and must not be described as model-only memory.
