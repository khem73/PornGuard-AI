# v0.14 Performance Report

Date: 15 December 2026
Browser: Microsoft Edge 159.0.4402.55, headless, Windows 11, Intel64 Family 6 Model 154.
Evidence: `tools/browser_perf_report.json`, `tools/browser_smoke_report.json`.

---

## 1. Questions to answer

1. What is the measurement method?
2. Are the latest timings comparable with earlier measurements?
3. Is v0.14 slower or faster than v0.13?

## 2. Measurement method

`tools/browser_perf_test.py` controls the comparison:

- v0.13.0 comes from the preserved `dist/pornguard-ai-0.13.0.zip`, extracted to a
  temporary folder. Current code comes from `extension/`.
- Both copies use the same test-only selftest page. The test page draws a synthetic
  640 x 480 canvas picture. No real picture or network request is used.
- Each run starts a new Edge process with a new temporary profile, headless, with
  the same flags and window size as the smoke test. Runs alternate order:
  0.13, current, current, 0.13, 0.13, current.
- One cold classification runs first. It includes model load, decode, resize and
  inference. Then ten warm classifications of the same bytes run. Wide (1280 x 720)
  and tall (300 x 500) pictures run once each.
- The timer is `performance.now()` inside `offscreen.js` `classifyImage()`.
- Three runs per version were made.
- Both packages use the same model hash:
  `c15d8273adad2d0a92f014cc69ab2d6c311a06777a55545f2c4eb46f51911f0f`.

The selftest's last status check can see `queue: 1` while the last message answer
is still being delivered. It is recorded as `failed_steps` in the JSON. The timing
gate requires the four timing steps and numeric timings to pass. All three runs
per version pass the timing gate.

## 3. Controlled comparison: v0.13.0 against current code

All values are milliseconds. Summary uses the median of the 3 run values unless
noted.

| Metric | v0.13.0 | Current (0.14 code) | Difference |
| --- | --- | --- | --- |
| Cold, run median | 594.4 | 589.5 | -0.8% |
| Cold, mean | 602.2 | 593.3 | -1.5% |
| Cold, range | 592.4 to 619.8 | 585.3 to 605.2 | Overlap |
| Warm median, run median | 146.6 | 140.9 | -3.9% |
| Warm median, mean | 145.8 | 145.8 | 0.0% |
| Warm median, range | 133.6 to 157.2 | 135.1 to 161.3 | Overlap |
| Warm max, mean | 166.0 | 166.3 | +0.2% |
| Wide picture, run median | 112.5 | 146.7 | Single sample per run, high noise |
| Tall picture, run median | 119.9 | 144.0 | Single sample per run, high noise |

Raw run values are in `tools/browser_perf_report.json`.

**Result:** the controlled comparison shows no measurable difference between
v0.13.0 and the current code. The cold and ten-run warm results overlap. The
single-sample wide and tall values move in both directions and are noisy. The
model file is identical, and the inference code path is unchanged except the
policy split, which uses the same formula. Do not claim a speedup.

## 4. Latest smoke test timings and comparability with earlier runs

Latest smoke run on the final code (15 December 2026 10:03:07):

| Metric | Value |
| --- | --- |
| Cold run (model already warmed by the earlier queue step in the same browser session) | 354.4 ms |
| Warm, 10 runs | median 154.2 ms, min 105.3 ms, max 183.2 ms |
| Wide 1280 x 720 | 117.8 ms |
| Tall 300 x 500 | 105.8 ms |
| Message path verdict | 120.9 ms |

Earlier recorded measurements:

| Source | Cold | Warm median | Note |
| --- | --- | --- | --- |
| ROADMAP_REVIEW §10.5, 14 December, 0.13 smoke | 1216 ms | 292 ms | Earlier run, different machine/load conditions |
| Commit 5 smoke report, 15 December 09:41 | 334 ms | 153.6 ms | Before final UI fixes; same smoke method |
| Final smoke report, 15 December 10:03 | 354.4 ms | 154.2 ms | Final code |
| Controlled perf harness, current | about 590 ms cold | about 141 to 146 ms warm | Fresh profile with no earlier warm-up |

**Comparability:**
- The two smoke values from 15 December are comparable and close. The small
  difference (334 to 354 ms cold, 153.6 to 154.2 ms warm median) is normal run noise.
- The 14 December 0.13 numbers (1216 / 292 ms) are **not directly comparable** with
  the 15 December smoke numbers. They come from a different day and machine load.
  They are kept as historical evidence, not as a speed comparison.
- The smoke test warms the engine with the queue check before the selftest. Its
  "cold" number is therefore not a true first-load number. The controlled harness
  opens selftest directly, so its cold number (about 590 ms) includes a full model
  load with no earlier warm-up. Do not compare the two cold numbers as if they used
  the same start condition.
- Use only the controlled comparison in §3 to judge v0.13 against v0.14, because
  both versions ran under the same harness on the same machine in alternating order.

## 5. Limits

| Item | Status |
| --- | --- |
| Google Chrome timings | NOT TESTED |
| Other hardware, GPU, WebGPU or multi-thread mode | NOT TESTED |
| Real camera photos and real social feeds | NOT TESTED |
| AI precision and recall | NOT MEASURED |
| More than 3 runs per version | NOT TESTED; 3 runs give noisy single-sample wide/tall values |
