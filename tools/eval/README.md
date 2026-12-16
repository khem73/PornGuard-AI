# v0.15 Evaluation Harness (Track A only)

This folder holds the v0.15 M1–M6 evaluation tools. It is **not** part of the
extension package. Nothing here is copied into `dist/pornguard-ai-*.zip`.

Track A uses ~120 harmless synthetic drawings. It can measure false positives,
stability, near-threshold counts, preprocessing agreement, speed and memory.
It **cannot** measure precision, recall or false-negative rate. Those stay
`NOT MEASURED` until a future governed labelled dataset exists (Track B, not
implemented here).

## Files

| File | Purpose |
| --- | --- |
| `browser_preprocess.py` | One Python copy of the `offscreen.js` canvas maths |
| `edge_probe.py` | Runs the real Edge production path in a throw-away extension copy |
| `metrics.py` | TP/FP/TN/FN, rates, Wilson 95% intervals, score margins, slices |
| `dataset.py` | Data governance guards: path outside repo, marker, delete step |
| `make_synthetic.py` | Draws 120 harmless fixtures with a fixed seed |
| `run_track_a.py` | Runs Track A in Edge, writes the aggregate report |
| `preprocess_check.py` | M3: compares Python and Edge tensors on 30 fixtures |
| `perf_mem.py` | M4: speed and memory against the frozen v0.14.1 ZIP |
| `report.py` | Writes JSON and Markdown, refuses file names or paths |
| `metrics_test.py` | Unit tests for the maths and report guard |
| `selfcheck.py` | Guard tests: repo path, network block, determinism, release hashes |

## Data governance

1. **No explicit material.** The generator draws gradients, colour blocks,
   abstract shapes, noise and UI-like rectangles. No people and no photos.
2. **Outside the repository.** Every data folder must be outside `guardian/`.
   The tools refuse a path inside it. Fixtures are generated in a temporary
   folder at runtime and are never committed.
3. **No network during scoring.** The Python path needs no socket. Edge is
   started with DNS mapped to `127.0.0.1` and background networking disabled;
   only the local DevTools connection is used.
4. **Aggregate-only report.** No file names, paths, thumbnails, image data or
   per-item classifications are written. `report.py` enforces this.
5. **Provenance and licence.** Every fixture in the manifest records the
   generator, seed, licence (AGPL-3.0, generated for this project) and that the
   expected label is `safe`.
6. **Uncertain fixtures are skipped.** A fixture that cannot be labelled with
   confidence gets `expected: "skip"` and leaves every calculation. The
   generator does not create uncertain fixtures.
7. **Deletion procedure.** Temporary folders are deleted automatically after a
   run. To delete a kept folder:
   `python tools/eval/make_synthetic.py --delete "<folder>"`.
   The delete step only removes a folder that has the harness marker file
   `.pornguard-eval-fixtures`, and it refuses a path inside the repository.

## Run

From `guardian/`:

```bash
python tools/eval/metrics_test.py
python tools/eval/selfcheck.py
python tools/eval/make_synthetic.py
python tools/eval/preprocess_check.py
python tools/eval/run_track_a.py
python tools/eval/perf_mem.py --runs 3
```

Outputs: `tools/eval/eval_report.json`, `tools/eval/eval_report.md`,
`tools/eval/preprocess_report.json`, `tools/eval/perf_report.json`.

Original M3 and Track A results (before the M5 correction) are preserved in
`tools/eval/archive/`: `preprocess_report_v1.json`, `eval_report_v1.json` and
`eval_report_v1.md`. The fixture generator and its seed did not change.

## Target limits (provisional)

- Preprocessing: mean tensor difference <= 0.002; at most 1% of entries above
  1/255. The current result is **FAILED** on the fraction (1.98% vs 1%); the
  target stays visible.
- Approved provisional FPR targets on harmless synthetic fixtures: low <= 0.03,
  medium <= 0.06, high <= 0.12. The observed point estimate is the acceptance
  check. The upper 95% confidence bound is reported for information only and is
  **NOT** an acceptance rule.
- Stability: 100% of items keep the same verdict across 3 runs.
- Speed and peak memory: median no more than 20% worse than v0.14.1.
- 500 scans: no verdict flip, no error, heap growth <= 10 MB.

A failed gate is reported as `FAIL`. Thresholds and model weights are not
changed to make a gate pass.
