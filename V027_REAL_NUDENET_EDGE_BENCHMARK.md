# V027 Real NudeNet Edge Benchmark

Tool: `tools/browser_real_nudenet_bench.py`
Command: `python tools/browser_real_nudenet_bench.py --runs 5 --warm 25`
Report: `tools/v027_benchmark_report.json`
Result: exit 0, 5 independent runs, 25 warm inferences per run.

Environment: Microsoft Edge 159.0.4402.55, Windows 11 AMD64, date 2026-12-18.
Real temporary Edge profile per run; throw-away full extension copy with real
`model_nudenet.js`, real bundled `models/nudenet-320n.onnx` and real ONNX
Runtime Web 1.31.1 WASM. Harmless synthetic JPEG fixtures only. Other Edge
activity existed on the host during this run set, so absolute numbers reflect
these conditions.

## What was measured

- **Provider load ms**: reported by offscreen `warmUp`. It covers factory
  creation + local model fetch + ONNX Runtime session creation (not offscreen
  document creation).
- **Cold to ready wall ms**: probe `warmUp` wall time including offscreen
  document creation and messaging.
- **First inference ms**: provider `classify` time for the first request after
  load (decode + resize/preprocess + ONNX run + evidence).
- **Warm inference ms**: provider `classify` time for 25 sequential requests
  cycling through 8 synthetic fixtures. Median, P95 and max are computed per
  run.
- **Total Edge process-tree memory**: sum of `WorkingSetSize` for all processes
  in the Edge browser PID tree (PowerShell `Win32_Process`).
- **JS heap**: CDP `Runtime.getHeapUsage` per target session.
- **Output stability**: per-fixture verdict/explicit/suggestive signature over
  repeated warm runs.

## Per-run results

| Run | Provider load ms | Cold to ready wall ms | First inference provider ms | Warm median ms | Warm P95 ms | Warm max ms | Total Edge working set MB | Offscreen JS heap used MB |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | 1067 | 1186.7 | 403.5 | 266.7 | 466.6 | 519.1 | 788.9 | 3.37 |
| 2 | 1089 | 1213.1 | 726.5 | 285.3 | 305.9 | 319.8 | 978.7 | 3.37 |
| 3 | 1048 | 1226.2 | 632.4 | 247.5 | 303.4 | 316.4 | 804.7 | 3.87 |
| 4 | 1131 | 1204.2 | 766.1 | 288.0 | 519.4 | 573.4 | 769.7 | 3.47 |
| 5 | 998 | 1150.7 | 766.0 | 259.1 | 295.2 | 296.9 | 923.3 | 3.61 |

## Summary

| Metric | Min | Median | Max |
| --- | ---: | ---: | ---: |
| Provider load ms | 998 | 1067 | 1131 |
| Cold to ready wall ms | 1150.7 | 1204.2 | 1226.2 |
| First inference (provider) ms | 403.5 | 726.5 | 766.1 |
| Warm median ms | 247.5 | 266.7 | 288.0 |
| Warm P95 ms | 295.2 | 305.9 | 519.4 |
| Warm max ms | 296.9 | 319.8 | 573.4 |
| Total Edge working set MB | 769.7 | 804.7 | 978.7 |
| Offscreen JS heap used MB | 3.37 | 3.5 | 3.87 |

- Warm errors across all runs: **0**.
- Output stability: **stable in all 5 runs** (one signature per fixture).
- Verdicts: all `safe` on harmless synthetic fixtures (no accuracy claim).

## Memory notes and limits

- Total Edge process-tree working set includes the browser baseline, renderer
  processes, extension pages, JavaScript heaps, WASM memory and shared GPU
  memory. Baseline vs loaded delta in this run set ranged from **-101 MB to
  +144 MB** because the Edge process count changed (12-17 processes) between
  snapshots. **Incremental model memory is not reliably measurable from these
  numbers and is not claimed.**
- CDP `Runtime.getHeapUsage` reported the offscreen and probe targets with
  identical values (3.37-3.87 MB used), which suggests the tool measured the
  same shared extension renderer isolate/heap context. Treat this as an
  approximate extension-page JS heap figure. It does not include the ONNX WASM
  linear memory.
- Worker JS heap used was about 0.45 MB in each run.

## Timeout choice rationale

The production inference deadline is `INFERENCE_TIMEOUT_MS = 10000` in
`extension/offscreen.js`. It wraps `provider.classify()` only, after
`getProvider()` has loaded the model. In this run set:

- 10,000 ms is about **17x** the largest observed warm inference (573.4 ms);
- about **13x** the largest observed first inference after load (766.1 ms);
- about **37x** the median warm inference (266.7 ms).

This is a bounded safety deadline, not a claim that slow but valid inference
should be killed. It is not a user-facing setting.

## Comparison with historical measurements

Existing smoke/selftest measurements on the same machine used a different
method (in-page direct `classifyImage`, different fixture set, different host
load and no separate model-load step). Host load and process activity changed
between V027 benchmark runs, so a direct numeric comparison with the historical
selftest numbers is not sufficiently controlled and is not made here.
