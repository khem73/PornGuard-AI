# v0.15 Owen XS Memory Profile

Date: 16 December 2026
Browser: Microsoft Edge 159.0.4402.55 (headless)
OS reported by the runner: `win32 Intel64 Family 6 Model 154 Stepping 3`
Runtime: ONNX Runtime Web WASM, one thread, no WebGPU, no proxy
Model: OwenElliott XS, SHA-256
`8c28c49d9075f3ad15ebdc2961f02d5b3f99be944815b848b49c9f0e6f3fb689`
Status: **MEASURED IN ISOLATED RESEARCH PROBE. NOT PRODUCTION.**
Evidence: `tools/model_research/owen_memory_profile_report.json`
(3 repetitions, 5 rounds of 40 scans, 0 errors, status PASS).

No production file changed. No threshold was chosen. Owen XS remains
**LICENSING REVIEW REQUIRED**.

---

## 1. What problem is being investigated

The earlier phase reported Owen XS peak memory as **947.8 MB**. That number
must be explained. It could mean:

- total Edge process memory;
- incremental memory added by the model;
- WASM memory;
- JavaScript heap;
- canvas buffers;
- other test-harness resources.

A beginner might think 947.8 MB is the size of the model. That would be wrong.
The model file is only about 13.1 MB. This profile separates total browser
memory from incremental memory and checks whether repeated processing causes
growth.

## 2. Programming concepts involved

- **Process:** a running program with its own memory. Edge starts several
  `msedge` child processes (browser, renderer, GPU, network, extension).
- **Working set:** physical memory pages currently associated with a process.
  Shared pages can be counted in more than one process when we sum across a
  process tree.
- **Private bytes:** private committed memory of a process. This is usually a
  better clue for memory owned by a page than working set alone.
- **Peak working set:** the highest working set a process reached since it
  started. Adding per-process peaks for all Edge processes does **not** give
  the model size; it gives a whole-browser high-water mark.
- **Incremental memory:** the difference between two measurements, such as
  after model load minus before model load. Deltas still include browser
  noise, but they show the added cost better than a total browser number.
- **JS heap:** memory used by JavaScript objects. CDP `Runtime.getHeapUsage`
  measured it for the probe page.
- **WASM linear memory:** memory used by WebAssembly code. It lives inside the
  renderer process and is not shown as a separate value by the browser API.
- **Session release:** ONNX Runtime Web has `InferenceSession.release()`. It
  asks the runtime to free session resources. The browser or OS may keep some
  memory for later reuse.

## 3. How the measurement works

`tools/model_research/owen_memory_profile.py` builds a temporary research
extension outside the repository. It starts a **new temporary Edge profile
and new Edge process for each repetition** and measures:

1. **Edge only:** about:blank with no extension loaded, settled 2 seconds.
2. **Page no model:** research extension and probe page open, no model.
3. **Model loaded:** after fetching the local extension model bytes and
   creating the ONNX session (no inference yet).
4. **After first inference:** one classification of a harmless 640x480
   synthetic picture.
5. **After repeated inference:** 5 rounds of 40 scans (200 scans total),
   measured after each round.
6. **After dispose before GC:** `InferenceSession.release()` and clearing JS
   references.
7. **After dispose after GC:** forced `window.gc()` when the browser exposes it
   and a settle wait.
8. **After page close:** closing the probe page target and a settle wait.

Browser flags: same base flags as `tools/browser_smoke.py` plus
`--enable-precise-memory-info` and `--js-flags=--expose-gc`; all DNS names map
to `127.0.0.1`; background networking is disabled.

Memory metric: sum over live `msedge` processes in the browser process tree
of `WorkingSetSize`, `PrivateUsage` and per-process `PeakWorkingSetSize`.
JS heap: CDP `Runtime.getHeapUsage` for the probe page.

## 4. Measured results (median of 3 runs)

### 4.1 Total Edge process-tree memory (includes browser overhead)

| Stage | Working set (MB) | Private bytes (MB) | Peak total (MB) | Processes | JS heap used (MB) |
| --- | ---: | ---: | ---: | ---: | ---: |
| Edge only (no extension) | 788.2 | 408.5 | 806.6 | 16 | not measured |
| Page open, no model | 805.9 | 441.1 | 819.8 | 15 | 0.60 |
| Model loaded (no inference) | 916.2 | 551.8 | 980.5 | 15 | 2.43 |
| After first inference | 972.2 | 579.0 | 1005.1 | 16 | 2.77 |
| After 200 scans (5 rounds) | 762.4 | 427.5 | 815.4 | 12 | 2.70 |
| After dispose, before GC | 762.8 | 427.8 | 815.4 | 12 | 2.80 |
| After dispose, after GC | 755.6 | 420.1 | 815.4 | 12 | 2.60 |
| After closing probe page | 760.6 | 454.5 | 818.4 | 12 | not measured |

**Important:** the whole Edge tree already uses about 788 MB working set with
no extension and no model. That is browser overhead, not model memory.

### 4.2 Incremental memory (median deltas)

| Delta | Working set (MB) | Private bytes (MB) | JS heap (MB) |
| --- | ---: | ---: | ---: |
| Extension + probe page vs Edge only | +21.9 | +38.7 | not measured |
| Model load vs page before load | **+110.3** | **+110.7** | +1.8 |
| After first inference vs page before load | +166.5 | +137.9 (derived) | +2.2 (derived) |
| After repeated inference vs page before load | -43.3 | -8.9 | +2.1 |
| First to last repeated round | -194.2 | -127.4 | +0.2 |
| Dispose after GC vs model loaded | -160.6 (derived) | -131.7 (derived) | +0.2 |
| Page close vs page before load | -45.1 | +15.9 | not measured |

The negative repeated-inference delta is **not** evidence that the model shrank
or unloaded. The number of `msedge` processes fell from 15-16 to 12 during the
repeated rounds (Edge helper processes exited). A smaller process tree lowers
the summed working set. The useful observations are:

- Session load added about **110 MB working set and 110 MB private bytes**
  on this machine (model bytes, WASM runtime, ONNX session buffers, renderer
  overhead).
- First inference added more transient buffers, reaching about **166 MB above
  the page before load** working set.
- Across the 5 rounds (200 scans), working set and private bytes did **not
  grow**; the JS heap stayed about 2.6–2.8 MB (first-to-last round +0.2 MB).
- The repeated rounds show no memory growth trend on this short run. The
  working-set drop in rounds 4–5 matches the process-count drop.

### 4.3 Round memory curve (median of 3 runs)

| Round | Cumulative scans | Working set (MB) | Private bytes (MB) | JS heap (MB) |
| ---: | ---: | ---: | ---: | ---: |
| 1 | 40 | 960.1 | 559.8 | 2.56 |
| 2 | 80 | 959.6 | 517.7 | 2.73 |
| 3 | 120 | 953.4 | 510.6 | 2.63 |
| 4 | 160 | 764.2 | 432.6 | 2.70 |
| 5 | 200 | 762.4 | 427.5 | 2.73 |

The process-count change happened between rounds 3 and 4. JS heap was stable.

### 4.4 Disposal

- `InferenceSession.release()` is supported by the vendored ONNX Runtime Web
  build and was called by the probe.
- After release and optional forced GC, process-tree working set and private
  bytes were lower than at model load. Part of that drop also matches the
  smaller process tree (12 vs 15 processes), so it cannot be attributed to the
  session alone.
- Closing the probe page did not return all memory to the OS immediately:
  private bytes rose compared with the page-open stage. Browser memory
  management is not deterministic.
- No JS reference to the session, canvas or context was kept after dispose.

## 5. Answer to the 947.8 MB question

**The earlier 947.8 MB was the whole Edge process-tree peak working set (sum
of per-process `PeakWorkingSetSize`) at the end of a benchmark run. It was not
the model's memory footprint.** It included Edge browser, renderer, GPU,
network, extension and test-harness overhead. The new profile confirms that
Edge without any model uses about 788 MB working set on this machine. The
incremental memory after loading Owen XS was about **110 MB working set /
110 MB private** in this probe; after first inference about **166 MB working
set** above the page before load; JS heap stayed under 3 MB.

## 6. What is inside the renderer and not separately measurable

The following live inside the renderer process and are not exposed as separate
standard browser API counters:

- ONNX Runtime Web WASM linear memory and session buffers;
- the ONNX model bytes / runtime copies;
- the 224x224 input tensor: `3 * 224 * 224 * 4 = 602,112 bytes` (0.574 MB);
- the 224x224 RGBA canvas buffer: `224 * 224 * 4 = 200,704 bytes` (0.191 MB);
- image decode buffers and base64 test transport buffers;
- garbage-collection slack.

The incremental working-set and private-byte deltas above include these items
plus renderer overhead. They should not be read as exact model-only numbers.

## 7. What changed in the research code

- Added `tools/model_research/qual_harness/` (isolated qualification probe,
  no permissions, manifest says NOT PRODUCTION) with `owen_scoring.js`,
  `qual_probe.js`, `baseline_adapter.js`, `qual_probe.html`, `sw.js`,
  `manifest.json`.
- Added `tools/model_research/qual_common.py` for temp-extension build, Edge
  launch, probe control, process-tree memory/private/peak snapshots and CDP
  heap readings.
- Added `tools/model_research/owen_memory_profile.py`, which writes the
  aggregate report `owen_memory_profile_report.json`.
- No production file changed. The temporary extension is built outside the
  repository and deleted after the run.

## 8. How the tests work

Run from `guardian/`:

```bash
python tools/model_research/owen_memory_profile.py --weights-dir "C:/Users/<you>/AppData/Local/Temp/pg_owen_qualification_weights"
python tools/model_research/owen_tests.py
```

The memory profile itself checks:

- the frozen v0.14.1 ZIP hash and baseline model hash before building;
- the Owen ONNX hash and byte size;
- that every run completes and the probe output validates;
- that repeated rounds return zero errors and identical output signatures;
- that report keys are aggregate-only (no filenames, paths or image data).

`owen_tests.py` checks the memory report schema, status, all stage names, delta
presence and the explanation text.

What the tests prove: the measurement pipeline runs, memory stages are
recorded, the probe returns valid output, and reports are aggregate-only.
What they do not prove: a long-session leak-free guarantee or that 110 MB is a
universal model cost on every computer.

## 9. What remains uncertain

- **Single machine and Edge version:** Microsoft Edge 159.0.4402.55, one
  Windows machine, one-thread WASM. Other machines and GPUs may differ.
- **Browser process count changes:** Edge helper processes can start/exit.
  That changes process-tree sums and makes deltas noisy.
- **Short growth test only:** 200 scans per repetition, 3 repetitions. A
  multi-hour session or browser restart leak test was **NOT TESTED**.
- **WASM memory isolation:** standard browser APIs do not expose WASM linear
  memory separately from the renderer process.
- **Forced GC:** `window.gc()` was exposed by the browser flag; a normal user
  browser does not expose it, so disposal timing in real use may differ.
- **Real content:** only one harmless synthetic 640x480 picture was used.
  Real images/video may use larger decode buffers.
- **No production claim:** this is a research probe, not the production
  offscreen message path.
- **Licensing:** Owen XS remains **LICENSING REVIEW REQUIRED**.
- **Accuracy:** precision, recall, TP, FN and FNR are **NOT MEASURED**.
