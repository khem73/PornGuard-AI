# v0.15 Model Performance Report

Date: 16 December 2026
Status: **MEASURED IN ISOLATED RESEARCH PROBE — NOT PRODUCTION, NOT A SPEEDUP
CLAIM.** Same machine and Edge version as the frozen baseline reference.
Baseline numbers come from the archived M4 report
`tools/eval/perf_report.json`; candidate numbers come from
`tools/model_research/edge_feasibility_report.json`.
Production extension, model, thresholds, manifest and ZIPs unchanged.

---

## 1. Measurement method

| Item | Baseline reference (M4) | Candidates (R4, this report) |
| --- | --- | --- |
| Browser | Microsoft Edge 159.0.4402.55, headless | Microsoft Edge 159.0.4402.55, headless |
| Runtime | ONNX Runtime Web WASM, 1 thread | ONNX Runtime Web WASM, 1 thread, no WebGPU |
| Probe | Production `offscreen.js` path in a temporary copy | Standalone research probe extension (no permissions) |
| Picture | Canvas-drawn 640×480 gradient/shapes (same generator); 1280×720 and 300×500 variants | Same generator and sizes, copied from `perf_probe.js` |
| Runs | 3 runs, new Edge process and profile per run | 3 runs, new Edge process and profile per run |
| Cold start | First classification in a fresh process (model load + decode + resize + inference) | Same definition |
| Warm | Median/max of 10 repeated classifications | Median/max of 10 repeated classifications |
| Memory | Sum of per-process PeakWorkingSetSize for the Edge process tree | Same method |
| CPU | NOT MEASURED in M4 | Approximate process-tree CPU for a 20-scan warm batch |
| Stability | 500 scans on current extension | 100 scans per candidate |
| Isolation | DNS mapped to 127.0.0.1, background networking disabled | Same |

**Why the comparison is imperfect:**

1. Baseline numbers were produced by the production `offscreen.js` path with
   its own probe page; candidates used the isolated research probe. Same
   machine, Edge version and picture generator, but different wrapper code and
   slightly different measurement points (for example Marqo applies softmax
   after the graph; NudeNet runs NMS in `engine.js`).
2. Baseline stability used 500 scans; candidates used 100 scans.
3. Baseline CPU was not measured.
4. Memory is the whole Edge process tree, which includes browser overhead, not
   the model alone.
5. CPU is approximate and includes browser work outside ONNX inference.
6. Single machine, single Edge version, synthetic picture. Results may differ
   on other computers or image content.

---

## 2. Summary (median of 3 runs)

| Metric | NudeNet 320n baseline | OwenElliott XS | Owen ratio vs baseline | Marqo 384 | Marqo ratio vs baseline |
| --- | ---: | ---: | ---: | ---: | ---: |
| Model file size | 12,150,158 B | 13,137,569 B | 1.08× | 22,450,633 B | 1.85× |
| Model session load | NOT SEPARATELY REPORTED | 378.1 ms | — | 406.7 ms | — |
| Cold start | 2156.3 ms | 543.3 ms | 0.25× | 922.7 ms | 0.43× |
| Warm median | 279.1 ms | 80.25 ms | 0.29× | 452.85 ms | 1.62× |
| Warm maximum (median of run maxima) | 328.8 ms | 108.0 ms | 0.33× | 508.5 ms | 1.55× |
| Wide 1280×720 | 315.7 ms | 86.1 ms | 0.27× | 427.6 ms | 1.35× |
| Tall 300×500 | 290.4 ms | 75.8 ms | 0.26× | 396.7 ms | 1.37× |
| Peak Edge process-tree memory | 1051.3 MB | 947.8 MB | 0.90× | 1014.4 MB | 0.97× |
| Working set | 992.9 MB | 889.3 MB | 0.90× | 968.4 MB | 0.97× |
| JS heap (`performance.memory`) | 6.81 MB (M4 point) | 28.29 MB | not directly comparable | 18.47 MB | not directly comparable |
| CPU per warm scan (approx.) | NOT MEASURED | 87.5 ms | — | 504.7 ms | — |
| Average cores used (warm batch) | NOT MEASURED | 1.06 | — | 1.01 | — |

Range over runs:

| Metric | OwenElliott XS | Marqo 384 |
| --- | --- | --- |
| Cold start | 531.7–549.1 ms | 762.2–1032.5 ms |
| Warm median | 68.7–81.6 ms | 324.3–469.5 ms |
| Warm maximum (per-run max) | 101.8–108.5 ms | 334.2–526.4 ms |
| Wide 1280×720 | 72.3–105.7 ms | 339.2–513.3 ms |
| Tall 300×500 | 61.7–88.4 ms | 355.8–446.3 ms |
| Peak memory | 944.3–953.2 MB | 1006.2–1016.8 MB |
| CPU per warm scan | 87.5–93.8 ms | 474.2–587.5 ms |

The Marqo run 3 was noticeably faster than runs 1–2 (warm median 324.3 ms
versus 452.85 and 469.5 ms). That variance is shown, not hidden, and the
median still exceeds the baseline by a wide margin.

---

## 3. Reference limit check

The M4 evaluation used a provisional limit: a median must not be worse than
20% above the frozen v0.14.1 baseline. That limit was written for a change to
the existing extension. Applying it here is an **engineering reference check
only**, not an approved acceptance rule for new models.

| Metric | OwenElliott XS ratio | Reference result | Marqo 384 ratio | Reference result |
| --- | ---: | --- | ---: | --- |
| Cold start | 0.25× | PASS | 0.43× | PASS |
| Warm median | 0.29× | PASS | 1.62× | **FAIL** (+62%) |
| Warm maximum | 0.33× | PASS | 1.55× | **FAIL** (+55%) |
| Wide 1280×720 | 0.27× | PASS | 1.35× | **FAIL** (+35%) |
| Tall 300×500 | 0.26× | PASS | 1.37× | **FAIL** (+37%) |
| Peak memory | 0.90× | PASS | 0.97× | PASS |

Caveat: baseline reference and candidate measurements used different wrapper
pages. The direction and size of the Marqo gap (warm median about 1.6×
baseline) is much larger than that method difference, so the fail finding is
robust for this machine. The Owen numbers are faster than the archived
baseline in this research harness; this is **not** a measured product speedup.
A speedup may only be claimed after an approved production integration and a
same-path benchmark.

---

## 4. Stability

| Item | NudeNet baseline (M4) | OwenElliott XS | Marqo 384 |
| --- | ---: | ---: | ---: |
| Scans | 500 | 100 | 100 |
| Errors | 0 | 0 | 0 |
| Verdict flips | 0 | 0 | 0 |
| Warm median | 213.4 ms | 80.8 ms | 530.8 ms |
| Warm maximum | 485.1 ms | 111.9 ms | 683.8 ms |
| Heap growth | -5.68 MB | -8.89 MB | -10.06 MB |

No errors, no verdict flips and no memory growth were observed. Heap readings
come from `performance.memory`, are noisy, and are not a guarantee against
slow leaks. A browser restart or long-session leak test was not done.

---

## 5. Package size (arithmetic estimate, not a build)

| Scenario | Model bytes | Change vs frozen model | Estimated ZIP change |
| --- | ---: | ---: | ---: |
| Keep NudeNet 320n | 12,150,158 | 0 | 0 |
| Replace with OwenElliott XS | 13,137,569 | +987,411 B (+0.99 MB) | about +0.94 MiB |
| Replace with Marqo 384 ONNX | 22,450,633 | +10,300,475 B (+10.30 MB) | about +9.82 MiB |

Frozen v0.14.1 ZIP is 17,019,002 bytes (30 files). No new ZIP was built.

---

## 6. Limits

- Timing numbers are from the research probe; they are not a production
  regression result or a user-facing speed promise.
- CPU is approximate process-tree time, not isolated ONNX time.
- Single machine, single Edge build, single-thread WASM, no WebGPU.
- Synthetic picture only; real social feeds, video playback and image decoding
  variety are **NOT TESTED**.
- Accuracy, precision and recall are **NOT MEASURED**. Faster or slower says
  nothing about whether the model is accurate.
