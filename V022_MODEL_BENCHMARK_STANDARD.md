# PornGuard AI V022 — Model Benchmark Standard

Date: 17 December 2026
Status: RESEARCH METHODOLOGY. No production code changed.

## 1. Purpose

Reusable benchmark methodology for future model candidates. All results must be
reproducible and comparable across runs and machines.

## 2. Measurements

For each candidate and precision variant, record:
- Cold loading (ms): first model load.
- First inference (ms): first classify after load.
- Warm median (ms): median of N warm runs.
- Warm P95 (ms): 95th percentile.
- Warm max (ms): maximum observed.
- Total Edge process-tree memory (MB): peak and settled working set.
- Incremental model memory (MB): only if reliably isolated; otherwise NOT MEASURED.
- JavaScript heap (MB): if available.
- Model initialization (ms).
- Model disposal (ms).
- Repeated initialization (ms, leak check).
- Repeated inference (N runs, errors, flips).
- Error count.
- Output stability (flips across runs).

## 3. Environment recording

Record for every run:
- Browser version (Edge/Chrome + exact build).
- ONNX Runtime version.
- OS and CPU family (no unnecessary personal info).
- Model revision (SHA-256, file size, upstream commit).
- Hardware summary (RAM, CPU cores) without personal identifiers.

## 4. Workload comparability

- Use the same input image set across candidates where dimensions allow.
- Document input dimensions and preprocessing per candidate.
- Warm-up: 10 warm scans before measurement.
- N >= 100 repeated scans for stability.
- Use alternating run order across candidates to avoid order effects.
- Repeat each benchmark at least 5 runs; report median and spread.
- Do not claim improvement from a single run.

## 5. Memory rules

- Report process-tree memory (includes browser overhead).
- Do not claim incremental model memory from total process memory alone.
- Isolate incremental memory only with a reliable method (before/after in same process, repeated).

## 6. Reproducible commands

Browser experiment pattern (from prior phases):
```
cd guardian
python <experiment_script.py>
```

Python analysis:
```
cd guardian
python tools/model_research/analyze_nano.py
python tools/model_research/tests.py
```

Bun unit tests:
```
cd guardian
"$FREEBUFF_BUN" test
```

## 7. Cross-hardware

Results from different hardware must not be falsely compared. Always label machine and browser. Mark cross-machine comparisons as informational only.
