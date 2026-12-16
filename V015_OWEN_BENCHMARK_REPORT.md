# v0.15 Owen XS Comparable Benchmark Report

Date: 16 December 2026
Browser: Microsoft Edge 159.0.4402.55 (headless)
OS reported by the runner: `win32 Intel64 Family 6 Model 154 Stepping 3`
Runtime: ONNX Runtime Web from the frozen v0.14.1 package, WASM, one thread,
no WebGPU, no proxy
Status: **MEASURED IN ISOLATED RESEARCH PROBE. NOT PRODUCTION. NOT A PRODUCT
SPEEDUP CLAIM.**
Evidence: `tools/model_research/owen_benchmark_report.json`
(5 alternating repetitions per model, 0 errors, status PASS).

No production file changed. No threshold was chosen. Owen XS remains
**LICENSING REVIEW REQUIRED**.

---

## 1. What problem is being investigated

The earlier phase compared Owen XS against the archived M4 baseline. That
baseline was measured with a different probe page and wrapper. The comparison
was approximate. This task repeats **both** models with:

- the same hardware and OS;
- the same Edge build and ONNX Runtime Web build;
- the same warm-up protocol;
- the same harmless synthetic picture set;
- the same measurement script;
- **5 alternating benchmark repetitions** in fresh Edge processes.

It also separates **model loading** from **inference latency**, and reports
peak total memory and incremental model memory separately.

## 2. Programming concepts involved

- **Cold model load:** loading the model file from the local extension and
  creating the ONNX Runtime session. No picture is classified in this step.
- **First inference:** the first classification after the model is loaded:
  decode image, preprocess to tensor, run ONNX, postprocess result.
- **Warm scan:** a later classification with the model already loaded.
- **Median:** the middle value when sorted. It is less affected by one slow or
  fast run than the mean.
- **p95 (95th percentile):** a high value near the slow end. This report uses
  the nearest-rank method over the 25 measured warm scans per run, then takes
  the median of the five run p95 values.
- **Maximum:** the slowest measured warm scan in a run; the report shows the
  median of the five run maxima.
- **Alternating order:** repetition 1 runs baseline then Owen; repetition 2
  runs Owen then baseline; and so on. This reduces drift bias from machine
  state changing over time.
- **Peak total process-tree memory:** sum of per-process `PeakWorkingSetSize`
  for the whole Edge tree. It is **not** model-only memory.
- **Incremental memory:** working-set or private-byte delta after model load
  minus the probe page before load. It still includes renderer overhead.

## 3. How the measurement works

`tools/model_research/owen_benchmark.py` builds a temporary research extension
outside the repository. It contains:

- the research manifest `PornGuard Owen Qualification Probe (NOT PRODUCTION)`
  with no permissions;
- the qualification probe page (`qual_harness/`);
- the frozen v0.14.1 `engine.js`, `policy.js`, `offscreen.js`, `vendor/ort/`
  and `nudenet-320n.onnx` extracted read-only from
  `dist/pornguard-ai-0.14.1.zip` (ZIP hash verified);
- the pinned Owen ONNX file (hash and size verified);
- a temporary instrumentation line appended to the **temporary copy** of
  `offscreen.js` to export `loadSession` and `preprocess` for timing. The
  parity check compares the baseline adapter with the real production
  `classifyImage()` output on the same picture; it passed in all 5 runs.

Protocol for each model in each repetition:

1. New temporary Edge profile and new Edge process, headless, same flags as
   `tools/browser_smoke.py` (DNS mapped to 127.0.0.1, background networking
   disabled).
2. Open probe page, wait 0.5 s, measure process-tree memory before model load.
3. Load model only; measure `model_load_ms` inside JavaScript around local
   extension fetch + byte read + ONNX session create.
4. Run one classification; record first inference total time and ONNX run
   portion.
5. Run **5 warm-up scans** (discarded), then **25 measured warm scans**.
6. Record working set, private bytes and JS heap.
7. For v0.14.1, run production parity check after timing/memory capture.

Picture: one harmless canvas-drawn 640x480 gradient and shapes, same
generator and seed as `tools/eval/perf_probe.js` (seed 1, JPEG quality 0.85).
No people, no photos, no explicit material. No network during inference.

## 4. Measured results (median of 5 alternating repetitions)

### 4.1 Model load and first inference (clearly separated)

| Metric | v0.14.1 baseline | Owen XS | Owen / baseline (information only) |
| --- | ---: | ---: | ---: |
| **Cold model load** (`model_load_ms`) | **378.2 ms** | **395.5 ms** | 1.046× |
| Owen load: local fetch part | not separately measured | 24.7 ms (range 21.7–27.1) | — |
| Owen load: session create part | not separately measured | 370.2 ms (range 368.7–383.9) | — |
| **First inference, total** (decode + preprocess + ONNX + postprocess) | **181.7 ms** | **136.1 ms** | 0.749× |
| First inference, ONNX run portion only | 172.8 ms | 128.9 ms | 0.746× |

Model loading and inference are different costs. Loading is about 0.38–0.40 s
for both models on this machine. After loading, one classification is faster
than loading.

### 4.2 Warm inference latency

| Metric | v0.14.1 baseline | Owen XS | Owen / baseline (information only) |
| --- | ---: | ---: | ---: |
| Warm median, total | **120.6 ms** | **93.7 ms** | 0.777× |
| Warm median, ONNX run portion | 116.6 ms | 91.1 ms | 0.781× |
| Warm p95, total | **144.8 ms** | **108.0 ms** | 0.746× |
| Warm p95, ONNX run portion | 141.0 ms | 105.6 ms | 0.749× |
| Warm maximum, total (median of run maxima) | **160.2 ms** | **108.9 ms** | 0.680× |
| Warm maximum, ONNX run portion | 157.4 ms | 106.0 ms | 0.673× |

Run-to-run ranges:

| Metric | v0.14.1 baseline | Owen XS |
| --- | ---: | ---: |
| Model load | 355.5–431.0 ms | 391.9–411.0 ms |
| First inference total | 162.5–192.8 ms | 124.7–144.0 ms |
| Warm median total | 77.6–122.0 ms | 85.1–95.5 ms |
| Warm p95 total | 132.3–163.7 ms | 101.2–111.2 ms |
| Warm max total | 136.3–171.0 ms | 103.5–112.6 ms |
| Peak total memory | 1058.1–1095.0 MB | 980.7–991.0 MB |
| Incremental model working set | 99.3–104.7 MB | 107.2–116.1 MB |

The baseline had one faster repetition (run 5 warm median 77.6 ms) and slower
repetitions around 121–122 ms. The range is shown, not hidden. The median is
used for the table above.

### 4.3 Memory

| Metric | v0.14.1 baseline | Owen XS |
| --- | ---: | ---: |
| Peak total Edge process-tree memory (sum of per-process peaks) | 1063.1 MB | 985.2 MB |
| Settled working set after warm scans | 929.0 MB | 943.6 MB |
| Incremental working set after model load | 103.3 MB | 108.4 MB |
| Incremental private bytes after model load | 106.4 MB | 108.1 MB |
| Incremental working set after warm scans | 118.9 MB | 135.5 MB |
| Incremental private bytes after warm scans | 111.2 MB | 128.9 MB |
| JS heap after warm scans (CDP) | 2.61 MB | 2.68 MB |

**Caution:** the peak total and settled working set include Edge browser,
renderer, GPU, network, extension and test-harness memory. They are not model
footprints. Incremental values still include renderer overhead. See
`V015_OWEN_MEMORY_PROFILE.md` for the stage profile.

### 4.4 Errors and output consistency

| Item | v0.14.1 baseline | Owen XS |
| --- | ---: | ---: |
| Repetitions | 5 | 5 |
| Load errors | 0 | 0 |
| First inference errors | 0 | 0 |
| Warm-up errors | 0 | 0 |
| Measured warm errors | 0 | 0 |
| Baseline adapter parity check | 5/5 PASS | not applicable |
| Output identical within each run | Yes (5/5) | Yes (5/5) |
| Output identical across fresh runs | Yes | Yes |
| Maximum difference across runs | 0.0 (scores) | 0.0 (probabilities) |
| First output | verdict `safe` | top label `SFW`, probabilities identical |

Owen output signatures use probabilities rounded to 8 decimals plus top label.
The baseline uses verdict plus explicit/suggestive scores. All five fresh runs
returned the same first output.

### 4.5 Alternating order used

| Repetition | Order |
| ---: | --- |
| 1 | v0.14.1 → Owen XS |
| 2 | Owen XS → v0.14.1 |
| 3 | v0.14.1 → Owen XS |
| 4 | Owen XS → v0.14.1 |
| 5 | v0.14.1 → Owen XS |

## 5. Important comparison with the earlier phase

This phase did **not** reproduce the archived M4 baseline numbers:

| Baseline measurement | Archived M4 (`tools/eval/perf_report.json`) | This same-script run |
| --- | ---: | ---: |
| Cold start (load + first inference) | 2156.3 ms | 378.2 ms load + 181.7 ms first inference |
| Warm median | 279.1 ms | 120.6 ms |
| Peak total memory | 1051.3 MB | 1063.1 MB |

The earlier phase compared Owen XS (research probe) against the archived M4
baseline and got approximate ratios (for example 0.29× warm median). That
cross-probe comparison was not a same-script comparison. Today, with one
script and alternating runs:

- Owen load is about **1.05×** baseline load (about 4.6% higher).
- Owen first inference is about **0.75×** baseline first inference.
- Owen warm median is about **0.78×** baseline warm median.
- Owen warm p95 is about **0.75×** baseline warm p95.
- Owen warm maximum is about **0.68×** baseline warm maximum.
- Owen peak total process-tree memory is about **0.93×** baseline.
- Owen incremental model working set is about **1.05×** baseline.

These are research-probe ratios for information only. They are **not** a
product speedup claim. The difference between archived M4 and today's baseline
shows why the earlier comparison was approximate. Machine load, warm-up count
or probe wrapper could contribute; this run did not test those causes.

No production acceptance rule was approved in this phase. The earlier
provisional 20% reference was for a production change, not for a new model.
Use these numbers as evidence for review, not as a release gate.

## 6. What changed in the research code

Created (all under `tools/model_research/`, research only):

- `qual_harness/` — isolated research extension with:
  - `owen_scoring.js` — model-specific output validation and score conversion;
  - `qual_probe.js` — common probe with load/classify/warm bench/dispose;
  - `baseline_adapter.js` — instrumented wrapper around frozen v0.14.1
    `offscreen.js` and `engine.js`, plus parity check;
  - manifest says NOT PRODUCTION and has no permissions.
- `qual_common.py` — temp extension builder, Edge launch, probe control,
  process-tree memory snapshots, CDP heap, statistics and report checks.
- `owen_benchmark.py` — 5-repetition alternating benchmark and aggregate
  report `owen_benchmark_report.json`.
- `owen_tests.py` — checks report schema, repetition count, both models, zero
  errors, parity, load/inference separation, p95 presence and output
  consistency.

No production file changed. No model binary is tracked in Git.

## 7. How the tests work

Run from `guardian/`:

```bash
python tools/model_research/owen_benchmark.py --weights-dir "C:/Users/<you>/AppData/Local/Temp/pg_owen_qualification_weights"
python tools/model_research/owen_tests.py
```

The benchmark runner:

- verifies the frozen ZIP hash, baseline model hash and Owen hash/size;
- asserts at least 5 repetitions (command-line check);
- alternates model order every repetition;
- records every run, not only the aggregate;
- checks the baseline adapter against production `classifyImage()` on the same
  picture and fails the run if parity is not PASS;
- checks warm-up errors, measured errors and output signatures;
- writes only aggregate data (no filenames, paths or image data).

What the tests prove: both models ran in the same Edge build and runtime with
the same script and protocol; no errors; output was consistent; the baseline
adapter matched production output. What they do not prove: real-world
performance on user pages, long-session behaviour, accuracy or legal
clearance.

## 8. What remains uncertain

- **Research probe, not production path:** this measures a probe page, not the
  production offscreen message queue or real page loads.
- **No production speedup claim:** an approved integration must be benchmarked
  on the production path before any speedup is claimed.
- **Single machine and Edge version:** Microsoft Edge 159.0.4402.55, one
  Windows machine, one-thread WASM, no WebGPU.
- **One harmless synthetic picture:** real images with different sizes,
  formats and content may behave differently. Wide/tall images, real video,
  real social feeds, Chrome and WebGPU are **NOT TESTED** in this phase.
- **Noisy baseline:** run 5 was much faster than runs 1–4; five runs are the
  minimum requested and still show variance.
- **Memory attribution:** process-tree totals include browser overhead;
  incremental memory includes renderer overhead and cannot isolate WASM memory
  exactly.
- **Accuracy:** precision, recall, TP, FN and FNR are **NOT MEASURED**.
- **Thresholds:** no approved classifier threshold exists; none was chosen.
- **Licensing:** weight licence MIT and base Apache-2.0, but training-data
  rights unresolved. Overall status remains **LICENSING REVIEW REQUIRED**.
- **Warm-up effect:** 5 warm-up scans were discarded by protocol; different
  warm-up counts could change absolute times.
