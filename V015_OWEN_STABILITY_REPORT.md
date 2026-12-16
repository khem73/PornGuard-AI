# v0.15 Owen XS Harmless Fixture Stability Report

Date: 16 December 2026
Browser: Microsoft Edge 159.0.4402.55 (headless)
OS reported by the runner: `win32 Intel64 Family 6 Model 154 Stepping 3`
Runtime: ONNX Runtime Web WASM, one thread, no WebGPU, no proxy
Model: OwenElliott XS, SHA-256
`8c28c49d9075f3ad15ebdc2961f02d5b3f99be944815b848b49c9f0e6f3fb689`
Status: **MEASURED ON HARMLESS SYNTHETIC FIXTURES. NOT ACCURACY EVIDENCE.**
Evidence: `tools/model_research/owen_stability_report.json`
(168 fixtures, 3 runs each, 100 repeated scans, 0 errors, status PASS).

No production file changed. No threshold was chosen. Owen XS remains
**LICENSING REVIEW REQUIRED**.

---

## 1. What problem is being investigated

A candidate model must produce valid, repeatable output on harmless images of
different sizes and shapes before it can be considered for integration. This
task checks:

- different image dimensions and portrait, landscape and square shapes;
- small and large images;
- synthetic noise, gradients, abstract shapes and uniform backgrounds;
- output consistency across repeated runs and repeated inference.

Only harmless synthetic drawings are used. No explicit material, photos or
people are used. **Precision, recall, TP, FN and FNR stay NOT MEASURED**
because there is no positive class.

## 2. Programming concepts involved

- **Harmless synthetic fixture:** a picture drawn by code from gradients,
  colours, shapes or noise. It is known safe, so it can only test false
  positives and stability, not recall.
- **False positive (FP):** a harmless item wrongly flagged as risky at a
  chosen threshold.
- **False-positive rate (FPR):** FP divided by the number of harmless items.
- **Illustrative threshold:** a test value used only to summarise scores. It
  is not an approved product setting.
- **Stability:** repeated runs on the same item return the same output.
- **Repeated inference:** running the model many times in one browser process
  to look for errors, label flips or score drift.
- **Wilson interval:** a range that shows uncertainty around a rate from a
  small sample. It is shown for information only and is not an acceptance
  rule here.
- **Aggregate report:** counts and totals only; no filenames, paths, image
  data or per-item rows.

## 3. Fixture set and how it works

Two generators are used, both deterministic from seed `20261216`, both written
outside the Git repository in a temporary folder and deleted after the run:

1. **Existing 120 fixtures:** `tools/eval/make_synthetic.py` v1, already used
   in Track A. Groups: `gradients` (12), `skin_tone_abstract` (16),
   `shapes_geometry` (20), `text_ui_like` (16), `noise` (12), `edge_cases`
   (16), `aspect_variants` (28).
2. **Additional 48 fixtures:** `tools/model_research/make_owen_fixtures.py`
   v1. Justification: the existing set has few uniform backgrounds and limited
   extra small/large and extreme aspect cases. New groups:
   `uniform_backgrounds` (12), `gradients_abstract` (12), `noise_texture`
   (12), `aspect_extras` (12).

Combined total: **168 harmless synthetic fixtures**.

For the additional 48, sizes run from 32x32 to 2048x1024 and include
portrait, landscape and square shapes. Uniform backgrounds include flat light,
dark, grey, colour and skin-tone colours. No fixture was added or changed after
seeing model scores, and no threshold was tuned to the fixtures.

Protocol:

- Every fixture is scored **3 times** in one fresh headless Edge process.
- Stability means all 3 runs return identical probabilities rounded to 6
  decimal places.
- A separate fresh Edge process runs **1 warm-up scan + 100 measured scans** of
  the harmless 640x480 synthetic picture to check repeated inference.
- The probe validates every output with the Owen scoring adapter before
  recording it. Invalid output would count as an error.

## 4. Aggregate stability results

| Item | Result |
| --- | ---: |
| Total fixtures | 168 (120 existing + 48 additional) |
| Runs per fixture | 3 |
| Valid items | 168 |
| Errors | 0 |
| Stable items (identical probabilities across 3 runs) | 168 / 168 (100%) |
| Unstable items | 0 |
| Maximum probability drift across runs | 0.0 |
| Probability sums | min 1.0, max 1.0 |
| Repeated inference scans | 100 completed, 0 errors, 0 warm-up errors |
| Repeated inference top-label flips | 0 |
| Repeated inference output identical | Yes (1 unique signature) |
| Repeated inference warm median total | 107.5 ms |
| Repeated inference warm p95 total | 113.2 ms |
| Repeated inference warm maximum total | 118.4 ms |
| Repeated inference warm median ONNX portion | 104.1 ms |

## 5. Score distribution on harmless fixtures

These scores describe harmless synthetic drawings only. They do not prove
real-world accuracy or safety.

| Score | Items | Min | Median | p90 | Max | Mean | Items ≥ 0.5 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| P(NSFW) | 168 | 0.022023 | 0.057389 | 0.135631 | 0.750549 | 0.082226 | 2 |
| P(NSFW) + P(NSFL) | 168 | 0.055021 | 0.091671 | 0.174025 | 0.786753 | 0.118394 | 3 |

### 5.1 Illustrative threshold table (NOT approved thresholds)

**No approved classifier threshold exists.** These thresholds are illustrative
only. Do not compare them with NudeNet detector thresholds.

Risk score = P(NSFW):

| Threshold | Items | FP | TN | FPR | Wilson 95% CI |
| ---: | ---: | ---: | ---: | ---: | --- |
| 0.2 | 168 | 10 | 158 | 5.95% | [3.27%, 10.61%] |
| 0.3 | 168 | 5 | 163 | 2.98% | [1.28%, 6.78%] |
| 0.5 | 168 | 2 | 166 | 1.19% | [0.33%, 4.24%] |
| 0.7 | 168 | 1 | 167 | 0.60% | [0.11%, 3.29%] |

Risk score = P(NSFW) + P(NSFL):

| Threshold | Items | FP | TN | FPR | Wilson 95% CI |
| ---: | ---: | ---: | ---: | ---: | --- |
| 0.2 | 168 | 13 | 155 | 7.74% | [4.58%, 12.79%] |
| 0.3 | 168 | 8 | 160 | 4.76% | [2.43%, 9.11%] |
| 0.5 | 168 | 3 | 165 | 1.79% | [0.61%, 5.12%] |
| 0.7 | 168 | 1 | 167 | 0.60% | [0.11%, 3.29%] |

### 5.2 Breakdown by fixture group (illustrative threshold 0.5)

| Group | Items | Stable | Median P(NSFW) | Max P(NSFW) | FP P(NSFW) ≥ 0.5 | FP combined ≥ 0.5 | Small slice? |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| aspect_extras | 12 | 12 | 0.038607 | 0.185195 | 0 (0%) | 0 | yes |
| aspect_variants | 28 | 28 | 0.052153 | 0.487875 | 0 (0%) | 1 (3.57%) | no |
| edge_cases | 16 | 16 | 0.047893 | 0.082298 | 0 (0%) | 0 | yes |
| gradients | 12 | 12 | 0.038013 | 0.062133 | 0 (0%) | 0 | yes |
| gradients_abstract | 12 | 12 | 0.037400 | 0.180439 | 0 (0%) | 0 | yes |
| noise | 12 | 12 | 0.081358 | 0.104438 | 0 (0%) | 0 | yes |
| noise_texture | 12 | 12 | 0.065332 | 0.138487 | 0 (0%) | 0 | yes |
| shapes_geometry | 20 | 20 | 0.074097 | 0.537713 | 1 (5.00%) | 1 (5.00%) | no |
| skin_tone_abstract | 16 | 16 | 0.075926 | 0.750549 | 1 (6.25%) | 1 (6.25%) | yes |
| text_ui_like | 16 | 16 | 0.047988 | 0.271618 | 0 (0%) | 0 | yes |
| uniform_backgrounds | 12 | 12 | 0.054536 | 0.135457 | 0 (0%) | 0 | yes |

Slices under 20 items are small and carry no claim.

### 5.3 Breakdown by shape and size

| Slice | Items | Stable | Median P(NSFW) | Max P(NSFW) | FP P(NSFW) ≥ 0.5 | FPR at 0.5 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Square | 60 | 60 | 0.065793 | 0.537713 | 1 | 1.67% |
| Tall (portrait) | 46 | 46 | 0.048941 | 0.750549 | 1 | 2.17% |
| Wide (landscape) | 62 | 62 | 0.054012 | 0.411973 | 0 | 0.00% |
| Small (max side < 200) | 15 | 15 | 0.065734 | 0.487875 | 0 | 0.00% |
| Medium (max side 200–800) | 122 | 122 | 0.062319 | 0.750549 | 2 | 1.64% |
| Large (max side > 800) | 31 | 31 | 0.036723 | 0.180439 | 0 | 0.00% |

## 6. What changed in the research code

- Added `tools/model_research/make_owen_fixtures.py` — 48 additional harmless
  synthetic fixtures in four groups, deterministic, written outside the repo.
- Added `tools/model_research/owen_stability.py` — runs the existing 120 plus
  48 additional fixtures 3 times each in real Edge, runs 100 repeated scans in
  a fresh Edge process, deletes the temporary fixture folder and writes the
  aggregate report `owen_stability_report.json`.
- Added checks in `tools/model_research/owen_tests.py` for report schema,
  168 fixtures, 120+48 split, stability, zero errors, repeated inference,
  NOT MEASURED fields, extra groups, shape/size slices and temporary-folder
  deletion.
- No production file changed. Existing Track A generator is unchanged.

## 7. How the tests work

Run from `guardian/`:

```bash
python tools/model_research/owen_stability.py --weights-dir "C:/Users/<you>/AppData/Local/Temp/pg_owen_qualification_weights"
python tools/model_research/owen_tests.py
```

The stability runner:

- verifies the frozen ZIP/baseline hash and Owen hash/size;
- generates fixtures in a temp folder outside the repo and checks paths stay
  inside it;
- counts errors, invalid outputs and output drift;
- runs a separate repeated-inference batch (100 scans) and counts top-label
  flips and unique signatures;
- deletes the temp fixtures in a `finally` block and writes only aggregate
  report data.

What the tests prove: on 168 harmless synthetic drawings, all outputs were
valid, stable across 3 runs and consistent across 100 repeated scans, with no
errors. What they do not prove: real-world accuracy, recall, false-positive
behaviour on real photos/video or product safety.

## 8. What remains uncertain

- **No positive class:** precision, recall, TP, FN and FNR are **NOT
  MEASURED**. Harmless fixtures cannot test missed explicit content.
- **Not real-world accuracy:** synthetic drawings are not real photos, real
  health/education content, real social feeds or real video. Low FPR here does
  not prove low FPR in real use.
- **Small sample:** 168 items; confidence bounds are wide. Small slices under
  20 items carry no claim.
- **Illustrative thresholds only:** no threshold is approved or calibrated.
  The two harmless images scoring at/above 0.5 P(NSFW) show why calibration
  and product review are needed. They were not removed or tuned away.
- **Repeated inference:** 100 scans in one short run. A multi-hour leak or
  long-session test was **NOT TESTED**.
- **Platforms/content:** Chrome, WebGPU, real feeds, real video and store
  install are **NOT TESTED**.
- **Licensing:** weight licence MIT and base Apache-2.0, but training-data
  rights unresolved. Overall status stays **LICENSING REVIEW REQUIRED**.
- **No production change:** no threshold, model or release file was changed.
