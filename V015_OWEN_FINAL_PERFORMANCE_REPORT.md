# v0.15 Owen XS Final Performance and Memory Report

Date: 16 December 2026
Browser: Microsoft Edge 159.0.4402.55 (headless)
OS reported by the runner: `win32 Intel64 Family 6 Model 154 Stepping 3`
Runtime: ONNX Runtime Web WASM from the frozen v0.14.1 package, one thread,
no WebGPU, no proxy
Status: **RESEARCH PROBE MEASUREMENTS. NOT PRODUCTION. NO GUARANTEED SPEEDUP.**
Evidence: `owen_benchmark_report.json` (5 alternating repetitions per model,
0 errors) and `owen_memory_profile_report.json` (3 repetitions, 200 scans
each, 0 errors).

No production file changed. No threshold was chosen. Owen XS remains
**LICENSING REVIEW REQUIRED**.

---

## 1. What problem is being investigated

This is a concise final summary of cold loading, first inference, warm
latency, peak Edge memory and JavaScript heap behaviour. It also explains how
the candidate whole-image classifier differs from the frozen NudeNet object
detector. It answers whether the numbers support a guaranteed speed
improvement: **no**. They are research-probe observations on one machine and
one harmless synthetic picture.

## 2. Programming concepts involved

- **Cold model load:** read local model bytes and create the ONNX session.
  No image is classified yet.
- **First inference:** first classification after loading. It includes decode,
  preprocessing, ONNX run and postprocessing.
- **Warm scan:** classification with the session already loaded.
- **Warm median:** middle value of measured warm scans.
- **Warm p95:** nearest-rank 95th percentile of warm scans.
- **Peak Edge process-tree memory:** sum of per-process peak working set for
  live `msedge` processes. Includes browser, renderer, GPU and test harness.
- **Incremental model working set:** process-tree working set after model load
  minus the probe page before load. Includes renderer overhead, not model
  bytes alone.
- **JavaScript (JS) heap:** memory used by JavaScript objects in the probe
  page, read with browser DevTools `Runtime.getHeapUsage`.

## 3. Final measured comparison (median of 5 alternating repetitions)

| Metric | v0.14.1 detector | Owen XS classifier | Owen / baseline (information only) |
| --- | ---: | ---: | ---: |
| Cold model load | 378.2 ms | 395.5 ms | 1.046× |
| Owen load: local fetch / session create | not separately measured | 24.7 ms / 370.2 ms | — |
| First inference total | 181.7 ms | 136.1 ms | 0.749× |
| First inference ONNX portion | 172.8 ms | 128.9 ms | 0.746× |
| Warm median total | 120.6 ms | 93.7 ms | 0.777× |
| Warm median ONNX portion | 116.6 ms | 91.1 ms | 0.781× |
| Warm p95 total | 144.8 ms | 108.0 ms | 0.746× |
| Warm p95 ONNX portion | 141.0 ms | 105.6 ms | 0.749× |
| Warm max total (median of run maxima) | 160.2 ms | 108.9 ms | 0.680× |
| Peak total process-tree memory | 1063.1 MB | 985.2 MB | 0.927× |
| Settled working set after warm scans | 929.0 MB | 943.6 MB | — |
| Incremental model working set after load | 103.3 MB | 108.4 MB | 1.049× |
| Incremental model private bytes after load | 106.4 MB | 108.1 MB | 1.016× |
| Incremental working set after warm scans | 118.9 MB | 135.5 MB | — |
| JS heap after warm scans | 2.61 MB | 2.68 MB | — |
| Errors across 5 runs | 0 | 0 | — |
| Output identical within and across runs | Yes | Yes | — |

Baseline adapter parity with production `classifyImage()` passed 5/5.
Owen outputs were identical across all five fresh runs.

### Memory profile stages (median of 3 runs)

| Stage | Edge working set | Private bytes | JS heap |
| --- | ---: | ---: | ---: |
| Edge only, no extension/model | 788.2 MB | 408.5 MB | not measured |
| Probe page, no model | 805.9 MB | 441.1 MB | 0.60 MB |
| Model loaded | 916.2 MB | 551.8 MB | 2.43 MB |
| After first inference | 972.2 MB | 579.0 MB | 2.77 MB |
| After 200 scans (5 rounds) | 762.4 MB | 427.5 MB | 2.70 MB |

The earlier 947.8 MB figure was the sum of per-process peak working set for
the whole Edge tree, not the model footprint. Model load added about 110 MB
working set and 111 MB private bytes above the page before load on this
machine. Across 5 rounds of 40 scans, JS heap stayed about 2.6–2.8 MB with no
growth trend (+0.2 MB first to last round). Later working-set drop matched
Edge helper processes exiting (15–16 to 12 processes), not model shrinking.
`InferenceSession.release()` was supported and called.

**JS heap behaviour:** in the benchmark, JS heap after warm scans was about
2.6–2.7 MB for both models. In the memory profile it stayed under 3 MB during
200 scans and after release. This is short-run stability only, not a
long-session leak guarantee.

### 3.1 Why the differences happen and what they do not prove

- **Cold load is slightly slower (395.5 ms vs 378.2 ms, about 1.046×).**
  Owen's load is mostly session creation (370.2 ms) plus local fetch (24.7 ms).
  The small difference can come from model graph/session setup, model size and
  run-to-run noise. It is not evidence that loading is always slower.
- **Warm inference is faster in this test (93.7 ms vs 120.6 ms median; 108.0 ms
  vs 144.8 ms p95).** Owen resizes to 224x224 (150,528 pixel values) with a
  smaller output (three probabilities), while the detector resizes to 320x320
  (307,200 pixel values) and does box decode, filtering, NMS and 18-label
  scoring. This is one synthetic probe on one machine. It does not prove Owen
  is faster on real pages, videos, different hardware or the production queue.
- **Total process-tree memory is not incremental model memory.** The 985.2 MB
  peak total includes Edge browser, renderer, GPU, network, extension and test
  harness overhead. The 108.4 MB incremental working set is only the change
  after model load compared with the probe page before load; it still includes
  renderer and WASM overhead. Neither number is the model file size alone.
- **The earlier 947.8 MB was not the model's own memory requirement.** It was
  the sum of per-process peak working set for the whole Edge tree at the end
  of a benchmark run. Edge with no model already used about 788 MB working set
  in the memory profile.
- **Older M4 benchmark numbers are not directly comparable.** The archived M4
  baseline reported 2156.3 ms cold start and 279.1 ms warm median with a
  different probe script. The latest controlled probe reports 378.2 ms load +
  181.7 ms first inference and 120.6 ms warm median for v0.14.1. Use only the
  same-script five-repetition comparison in this report.

## 4. Detector vs classifier differences that affect comparison

| Aspect | Frozen NudeNet 320n detector | Owen XS classifier |
| --- | --- | --- |
| Model file | 12,150,158 bytes | 13,137,569 bytes (+987,411 bytes) |
| Task | Object detection: boxes + 18 labels | Whole-image classification: 3 classes |
| Input | 320x320 padded, BGR convention | 224x224 direct resize, RGB 0..255 |
| Input pixels / tensor | 320×320×3 = 307,200 values | 224×224×3 = 150,528 values |
| Output | `[1, 22, 2100]` raw detector output | `[1, 3]` probabilities |
| Postprocessing | Box decode, filter, NMS, label scoring | Validate probabilities, keep three labels |
| Warm work per scan | Different resize and postprocess | Different resize and simple validation |
| Policy basis | Body-part label scores | Whole-image class probabilities |

The classifier has fewer input pixels and simpler output handling. That helps
explain the observed latency difference, but it is not a controlled
like-for-like workload: the tasks, inputs and outputs differ. Results come
from a research probe page, not the production offscreen message path or
real feeds/video. No production acceptance rule exists for a new model.

## 5. What changed in the research code

This final report adds no new Edge measurement code. It summarises the
existing `owen_benchmark.py` and `owen_memory_profile.py` aggregate reports.
Existing tests keep frozen ZIP/model hashes unchanged and check no production
files changed.

## 6. How the tests work

Run from `guardian/` (after placing pinned weights in a temporary folder):

```bash
python tools/model_research/owen_benchmark.py --weights-dir "<temp-weights>"
python tools/model_research/owen_memory_profile.py --weights-dir "<temp-weights>"
python tools/model_research/owen_tests.py
```

Tests check report schemas, 5 repetitions, zero errors, baseline parity,
load/inference separation, p95 presence, output consistency, memory stages,
process-tree accounting, heap readings and aggregate-only reports. Existing
reports were accepted in the prior phase; no new Edge run was needed for this
summary.

## 7. What remains uncertain

- **No guaranteed speedup:** one harmless synthetic picture, one machine, one
  Edge version, one-thread WASM. Real photo/video/feed workloads, Chrome,
  WebGPU, other hardware and the production queue path are **NOT TESTED**.
- **Noise:** baseline warm median varied from 77.6 to 122.0 ms across
  repetitions; five repetitions show variance.
- **Memory attribution:** process-tree totals include browser overhead;
  incremental values include renderer/WASM overhead and cannot be isolated
  exactly. WASM linear memory is not separately exposed.
- **Long sessions:** 200 scans per run in the memory profile; multi-hour leak
  and browser restart tests were **NOT TESTED**.
- **Accuracy:** precision, recall, TP, FN and FNR are **NOT MEASURED**.
  Performance numbers do not prove product quality or safety.
- **Licensing:** training-data rights unresolved; status remains
  **LICENSING REVIEW REQUIRED**.
- **Acceptance rule:** no product performance budget is approved for a model
  migration. Do not use these ratios as a release gate.
