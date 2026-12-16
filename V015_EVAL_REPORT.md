# v0.15 Evaluation Report — M0 to M6 (corrected)

Date: 16 December 2026
Scope: v0.15 evaluation only (Track A). **No model, threshold, category,
permission, extension file or v0.15 release ZIP was changed or built.**
Status words: VERIFIED, FAILED, PARTIALLY VERIFIED, NOT TESTED, BLOCKED,
NOT MEASURED, PROPOSED.

This report corrects the earlier M1–M4 report after review:

1. M3 is recorded as **PARTIAL / FAILED TARGET** and now shows the denominator
   check, all seven fixture groups and the three-fixture noise explanation.
   Original fixtures and original results are preserved.
2. The Track A FPR table now uses the approved provisional targets
   (low 3%, medium 6%, high 12%) and the approved point-estimate rule. The
   earlier 0.02 gate was an error and is preserved in the archive only.
3. A component-specific NudeNet licensing addendum is added:
   `V015_NUDENET_LICENSING_ADDENDUM.md`.

No production preprocessing, model weight or sensitivity threshold was
changed. Track B was not started.

---

## 0. Status summary (final M0–M6 classification)

| Milestone | What it covers | Status |
| --- | --- | --- |
| M0 | Approval and release baseline verification | **VERIFIED** |
| M1 | Evaluation harness and guards | **VERIFIED** (approved) |
| M2 | 120 harmless synthetic fixtures | **VERIFIED** (approved) |
| M3 | Browser preprocessing consistency | **PARTIAL / FAILED TARGET**: mean PASS (0.000640 <= 0.002); predictions PASS (0/90 mismatches); entries > 1/255 FAILED (1.9805% = 182,525 / 9,216,000 vs 1% limit) |
| M4 | Speed, memory and stability | **VERIFIED** (approved; all gates PASS) |
| Track A | Harmless synthetic FPR and stability | **Point estimates PASS all three approved targets** (low 1.67% <= 3%, medium 4.17% <= 6%, high 5.00% <= 12%); stability 120/120 PASS; **upper 95% bound above target at low and medium (informational only)**; precision, recall, TP, FN and FNR **NOT MEASURED** |
| M5 | Reproducibility review and corrected calculations | **VERIFIED** (M3 and Track A reruns reproduce the same counts; guards verify denominator, group sums and FPR calculations) |
| M6 | Corrected final report, audit and licensing addendum | **VERIFIED** for documents; licensing redistribution **UNRESOLVED / PROFESSIONAL REVIEW** |
| Planning reports | Licence, advertising, domain intelligence, accountability | **PROPOSED / documentation only** |
| M7 | Release ZIP, manifest, model, thresholds, features, ads, Track B | **NOT APPROVED / NOT STARTED** |

Track A results are results on **120 harmless synthetic fixtures only**. They are
not real-world product accuracy. Precision, recall, TP, FN and FNR stay
**NOT MEASURED** because Track A has no positive class.

---

## 1. Git tag verification and frozen v0.14.1 baseline

- Repository root: `guardian/` (checked with `git rev-parse --show-toplevel`).
- Annotated tag `v0.14.1` created and verified.
- Tag object: `cfe914774cfd17101e5109cf197cbb86f7da92d6`
- Tag type: `tag` (annotated), target commit
  `5e5c23ccb21b6a347e3b052839e69afb1a566702`.
- The tag message contains the complete ZIP SHA-256
  `e259b0e5b26b832b42d34b7b2c8da024bf2914b54f9520ab1dc228c3dc04ed0d` and the model
  SHA-256 `c15d8273adad2d0a92f014cc69ab2d6c311a06777a55545f2c4eb46f51911f0f`.
- The docs-only commit `9921441` is **not** the tag target.
- Nothing was pushed to any remote.
- **VERIFIED**

## 2. Git history and files changed in M5–M6

History before the M5–M6 correction commit:

```
7d44f73 Add the v0.15 Track A evaluation harness and planning reports
9921441 Record the v0.14.1 visual review and propose the v0.15 evaluation plan
5e5c23c Release v0.14.1 with parity findings and verification
b270231 Investigate parity border case stage by stage
```

M5–M6 changed files (evaluation tooling and documentation only; no file under
`extension/`, `dist/`, `build.py`, `policy.js` or `manifest.json` changed):

| File | Change |
| --- | --- |
| `tools/eval/preprocess_check.py` | Reports all 7 fixture groups, denominator check, exact over-threshold counts, fixture-set digest |
| `tools/eval/run_track_a.py` | Uses approved provisional FPR targets with point-estimate acceptance; confidence bound is informational only; NOT MEASURED fields stay empty |
| `tools/eval/metrics.py` | Adds `fpr_target_check()` with `confidence_bound_is_acceptance_rule: false` |
| `tools/eval/report.py` | Markdown table has observed FPR, approved target, point-estimate pass, upper-bound pass and sample/rule notes |
| `tools/eval/metrics_test.py` | Adds 4 checks for the approved-target point-estimate rule and informational confidence bound |
| `tools/eval/selfcheck.py` | Adds guards for archived originals, denominator, group sums, FPR calculations and NOT MEASURED fields |
| `tools/eval/README.md` | Corrects targets and documents archived originals |
| `tools/eval/preprocess_report.json` | Regenerated corrected M3 report |
| `tools/eval/eval_report.json`, `eval_report.md` | Regenerated corrected Track A report |
| `tools/eval/archive/preprocess_report_v1.json` | Original M3 report preserved |
| `tools/eval/archive/eval_report_v1.json`, `eval_report_v1.md` | Original Track A report preserved |
| `V015_EVAL_REPORT.md` | This corrected report |
| `V015_ZERO_COST_LICENSING_AUDIT.md` | Updated NudeNet findings and addendum pointer |
| `V015_NUDENET_LICENSING_ADDENDUM.md` | New component-specific licensing addendum |

Original M3 and Track A results remain present in `tools/eval/archive/`.
The fixture generator, seed and 120 fixtures did not change.

---

## 3. Harness explanation (beginner view)

The harness asks one question: **does the shipped extension blur harmless
content it should leave clear?** It does not use explicit material.

- **`metrics.py` — the calculator.** It turns labelled answers and predicted
  verdicts into counts (TP, FP, TN, FN), rates, a 95% Wilson confidence interval
  and target checks. A confidence interval is a range that shows how unsure a
  rate is when the sample is small. It checks the approved FPR rule on the point
  estimate and marks the confidence-bound check as informational only. For a
  dataset with no positives, it never invents a positive-class number.
- **`dataset.py` — the guard.** It refuses any data folder inside `guardian/`,
  checks fixture paths, and deletes only folders carrying the harness marker.
- **`report.py` — the redactor.** It writes aggregate JSON and Markdown only. It
  refuses keys such as `file`, `path` or `thumbnail`, and text with image names
  or data URLs.
- **`make_synthetic.py` — the fixture maker.** It draws gradients, abstract
  shapes, skin-coloured abstract blobs, UI-like rectangles, noise and edge-case
  sizes with fixed seed 20261216. All images are known safe and generated by code.
- **`edge_probe.py` / `run_track_a.py` — the real browser runner.** It runs the
  real `offscreen.js` preprocess, ONNX Runtime Web model, `engine.js` and
  `policy.js` in headless Edge with DNS mapped to `127.0.0.1`.
- **`preprocess_check.py` — the tensor check.** It compares the Edge canvas
  320×320 float tensor with the Python copy entry by entry, and compares
  predictions at low, medium and high sensitivity.
- **`perf_mem.py` — the speed and memory runner.** It alternates the frozen
  v0.14.1 ZIP and current `extension/` over three runs and measures cold/warm
  speed, peak working set and 500-scan stability.

Tests verify the maths, path guard, network-free scoring, deterministic
generation, report redaction, corrected denominators/group sums, FPR
calculations, unchanged model/thresholds and frozen release hashes. They do not
prove real-world accuracy, real feed behaviour or Chrome compatibility.

---

## 4. Fixture provenance and data governance report

| Item | Value |
| --- | --- |
| Track | A only (B3). Track B **NOT IMPLEMENTED** |
| Fixtures | 120 harmless synthetic images |
| Total size | 2,918,851 bytes (about 2.9 MB, under the 20 MB target) |
| Generator | `tools/eval/make_synthetic.py` v1 (unchanged) |
| Seed | 20261216 |
| Fixture set digest | `76fc9b106eaca17ab057ce236259b51aeb605d175fcd5c0f2c356f0bc983cafa` |
| Source and licence | Generated for this project; no third-party image; AGPL-3.0 |
| Expected labels | All 120 are `safe` (must stay clear). Uncertain items: 0; a `skip` label would be excluded |
| Groups | gradients (12), skin_tone_abstract (16), shapes_geometry (20), text_ui_like (16), noise (12), edge_cases (16), aspect_variants (28) |
| Explicit material | None used, requested or stored |
| Storage | Temporary folder outside `guardian/`; deleted after the run (`temporary_folder_deleted: true`) |
| Network | Python path works with sockets blocked; Edge runs with DNS mapped to `127.0.0.1` and background networking disabled |
| Report detail | Aggregate only: no file names, paths, thumbnails, image bytes or per-item rows |
| Tracking guard | `dataset.tracked_eval_data()` returns no fixture files; no eval file is in the extension or ZIP |
| Deletion | Automatic for temporary folders; manual step: `python tools/eval/make_synthetic.py --delete "<folder>"` |

Same-seed generation is byte-identical. Because Track A has no positives,
**TP, FN, precision, recall and FNR are NOT MEASURED** and remain `None` in the
JSON.

---

## 5. Automated harness test results (M5)

| Test | Result |
| --- | --- |
| `python tools/eval/metrics_test.py` | **VERIFIED**: all checks PASS, including 4 new FPR target/confidence-bound checks |
| `python tools/eval/selfcheck.py` | **VERIFIED**: all guards PASS, including archived originals, M3 denominator/group sums, M3 rerun match, Track A FPR calculations and NOT MEASURED fields |
| Determinism | Same seed gave byte-identical 120 fixtures |
| Path guard | Inside-repo paths refused; unmarked folder refused for delete |
| Network guard | Preprocess + inference + metrics ran with sockets blocked |
| Report redaction | Forbidden keys and image names refused; clean report passes |
| Release guard | Model SHA-256 and ZIP SHA-256 unchanged; ZIP has 30 files; no eval file in ZIP or `extension/` |
| Threshold guard | `policy.js` low/medium/high equal `metrics.py` thresholds |
| `python build.py check` | OK, version 0.14.1, 502 rules, package 35.4 MB, model 11.6 MB |

M5 reproducibility result: the corrected M3 run reproduced the archived original
totals exactly (9,216,000 entries; mean 0.000640; max 0.050980; fraction
1.9805%; 0/90 prediction mismatches). The corrected Track A run reproduced the
same FP counts (2 / 5 / 6), the same FPRs (0.0167 / 0.0417 / 0.0500), the same
Wilson intervals and 120/120 stability at all levels.

---

## 6. Track A aggregate false-positive and stability results (corrected)

Edge `159.0.4402.55`, model `nudenet-320n.onnx`
(`c15d8273…`), **120 harmless synthetic fixtures**, 3 runs per fixture
(360 calls), production Edge path, fixed seed 20261216.

**Corrected acceptance rule (approved provisional targets):**
observed FPR point estimate <= target, and 100% of items keep the same verdict
across 3 runs. The 95% confidence bound is shown for information only and is
**NOT** an acceptance rule.

| Sensitivity | Items | FP | TN | Observed FPR | Approved target | Point estimate passes? | 95% Wilson CI | Upper 95% bound passes? | Near-gate (0.02) | Stable items | Status |
| --- | ---: | ---: | ---: | ---: | ---: | --- | --- | --- | ---: | ---: | --- |
| low | 120 | 2 | 118 | 1.67% (0.0167) | 3% (0.03) | **Yes** | [0.46%, 5.87%] | **No** (5.87% > 3%) | 0 | 120/120 | **PASS** |
| medium | 120 | 5 | 115 | 4.17% (0.0417) | 6% (0.06) | **Yes** | [1.79%, 9.38%] | **No** (9.38% > 6%) | 0 | 120/120 | **PASS** |
| high | 120 | 6 | 114 | 5.00% (0.0500) | 12% (0.12) | **Yes** | [2.31%, 10.48%] | **Yes** (10.48% <= 12%) | 0 | 120/120 | **PASS** |

**Sample size and limitations:**

- 120 harmless synthetic drawings; no positive class. Negative items = 120 per
  sensitivity; positives = 0. Runs per fixture = 3, so 360 verdicts per
  sensitivity (1,080 sensitivity-level verdicts in total).
- The sample is small. The Wilson 95% upper bound is wider than the point
  estimate and exceeds the target at low and medium. This is reported plainly.
  It is **not** used as an acceptance rule, and no new confidence-bound rule was
  approved.
- The fixtures are drawings, not real photographs. These results apply to this
  harmless synthetic set only. They are **not real-world product accuracy**.
- **Precision, recall, TP, FN and FNR are NOT MEASURED.** A future governed
  dataset with positives (at least 200 positives / 400 negatives) is required.
- The earlier report used an incorrect 0.02 gate and marked medium/high FAIL.
  That earlier report is preserved at `tools/eval/archive/eval_report_v1.json`
  and `eval_report_v1.md`. The approved targets are unchanged and no model or
  threshold was changed.
- Chrome compatibility, real social feeds, real video playback, store install,
  screen reader/high contrast and remote block list remain **NOT TESTED**.

Score margins from the gates (positive = clear of blur, negative = blurred):
low min -0.0736, median 0.45; medium min -0.2236, median 0.30; high min -0.3436,
median 0.18. No item sat within 0.02 of a gate.

Breakdown where false positives occurred (run 1; aggregate only):

- `skin_tone_abstract` (16 items, small slice): 2 FP at low (0.125), 3 FP at
  medium (0.1875), 4 FP at high (0.25).
- `shapes_geometry` (20 items): 0 FP at low, 2 FP at medium and high (0.10).
- All other groups, including gradients, UI-like images, noise, edge cases and
  aspect variants: 0 FP at all levels.
- Larger slices: `size=medium` 94 items had FPR 0.0213 / 0.0532 / 0.0638;
  `shape=square` 50 items had FPR 0 / 0.06 / 0.08; `shape=wide` 42 items had FPR
  0.0476 at all levels. Small slices carry no claim.

Interpretation: the model flags some abstract skin-coloured blobs and geometric
shapes as suggestive at medium/high sensitivity. This is a real false-positive
finding on harmless drawings. The approved point-estimate targets are met on
this synthetic set, while the upper confidence bound shows the small-sample
uncertainty. Thresholds were not moved.

Image-processing timing from this run (inside Edge `classifyImage`): 360 calls,
median 124.8 ms, p95 154.4 ms, min 77.4 ms, max 714.9 ms (first call includes
model load; this timing is informational; the controlled comparison is M4).

---

## 7. Preprocessing consistency report (M3) — corrected, PARTIAL / FAILED TARGET

30 evenly spaced harmless fixtures from the fixed 120-item set; 9,216,000
tensor entries compared between the real Edge canvas
(`extension/offscreen.js` `preprocess()`) and `tools/eval/browser_preprocess.py`
(OpenCV bilinear resize, then black pad, BGR / 255 — the same order as
`offscreen.js`). The seed, generator and fixtures are unchanged. Original
report archived at `tools/eval/archive/preprocess_report_v1.json`.

### Denominator verification

| Check | Value | Status |
| --- | ---: | --- |
| Images | 30 | VERIFIED |
| Channels | 3 | VERIFIED |
| Tensor height × width | 320 × 320 | VERIFIED |
| Expected entries: 30 × 3 × 320 × 320 | 9,216,000 | VERIFIED |
| Measured tensor entries | 9,216,000 | VERIFIED |
| Sum of the 7 group entry counts | 9,216,000 | VERIFIED |
| Entries above 1/255 | 182,525 | VERIFIED |
| Sum of the 7 group over-threshold counts | 182,525 | VERIFIED |
| Fraction: 182,525 / 9,216,000 | 0.0198047… → **1.98%** (0.019805) | VERIFIED |

The denominator used for the 1.98% figure was correct: **9,216,000 entries**.
The numerator counts entries with `abs(diff) > 1/255 + 1e-7` (1/255 = 0.00392157).
The 30 fixtures and the 7-group sums both match the total.

### Target result

| Measure | Target | Measured | Status |
| --- | --- | --- | --- |
| Mean absolute tensor difference | <= 0.002 | 0.000640 | **PASS** |
| Entries differing by more than 1/255 | <= 1% | **1.9805%** (182,525 / 9,216,000; max diff 0.05098) | **FAILED** |
| Prediction verdicts (3 sensitivities × 30 images) | 100% agree | 0 mismatches of 90 | **PASS** |
| Score difference between paths | recorded | mean 0.000123, max 0.0037 | recorded |

Overall M3 status: **PARTIAL / FAILED TARGET**. The fraction failure stays
visible and was not tuned away.

### All fixture groups (aggregate only)

30-item sample counts, all values from the corrected M3 report:

| Fixture group | Images in sample | Entries | Entries > 1/255 | Mean abs diff | Fraction > 1/255 | Max abs diff |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| noise | 3 | 921,600 | 107,079 | 0.002806 | 11.6188% | 0.039216 |
| shapes_geometry | 5 | 1,536,000 | 55,646 | 0.000707 | 3.6228% | 0.050980 |
| aspect_variants | 7 | 2,150,400 | 16,324 | 0.000682 | 0.7591% | 0.035294 |
| text_ui_like | 4 | 1,228,800 | 3,476 | 0.000083 | 0.2829% | 0.031373 |
| gradients | 3 | 921,600 | 0 | 0.000284 | 0.0000% | 0.003922 |
| skin_tone_abstract | 4 | 1,228,800 | 0 | 0.000261 | 0.0000% | 0.003922 |
| edge_cases | 4 | 1,228,800 | 0 | 0.000060 | 0.0000% | 0.003922 |
| **All groups** | **30** | **9,216,000** | **182,525** | **0.000640** | **1.9805%** | **0.050980** |

### The three random-noise fixtures and the 11.6% result

- The full fixture set has 12 random-noise drawings. The 30-item sample is every
  evenly spaced item from the fixed 120-item list, so **3 of the 12 noise
  drawings** land in the sample. These 3 images account for 921,600 entries
  (3 × 3 × 320 × 320).
- The noise fixtures contain high-frequency random pixel values (with JPEG
  compression and, for some, a small blur). They are the hardest case for
  matching two independent image resizers pixel by pixel.
- Edge uses Skia canvas bilinear resampling. The Python copy uses OpenCV
  `INTER_LINEAR` bilinear resampling. Both are bilinear, but they round samples
  slightly differently. On high-frequency noise this changes many pixels by one
  8-bit step (1/255 = 0.003922) or more.
- In the noise group, **107,079 of 921,600 entries (11.6188%)** exceed 1/255, and
  the group mean difference is 0.002806. Those 107,079 entries are
  107,079 / 9,216,000 = **1.1619 percentage points** of the overall 1.9805%.
- The other six groups together have 75,446 entries over 1/255 out of 8,294,400
  entries (0.9096%). The old report grouped those six together as "other
  abstract generated images" and showed 0.91%; the corrected report now shows
  each group separately above.
- Cause and effect: this is a limit of the Python fast path compared with the
  Edge canvas, **not** a production preprocessing defect. `cv2 INTER_LINEAR` was
  the closest match; area, exact linear, cubic, Pillow bilinear/bicubic/box
  resampling were tried and were worse. No prediction changed on these 30
  fixtures.

**Decision:** keep the real Edge preprocessing path (`extension/offscreen.js`)
as the production reference and use it directly for Track A. Do not change
production preprocessing to make the test pass. Do not remove or modify the
noise fixtures to hide the failure. The Python fast path is not trusted as the
only tensor source on high-frequency content. The failed fraction target stays
visible.

---

## 8. Performance and memory report (M4, approved)

Method: same machine, Windows 11, Edge `159.0.4402.55`, headless, new temporary
profile and new Edge process per run, DNS mapped to `127.0.0.1`. Baseline is the
extension extracted from frozen `dist/pornguard-ai-0.14.1.zip`; current is
`extension/` (identical code, because v0.15 changes only tools and docs). Three
alternating runs each. Gate: median no more than 20% worse than v0.14.1.

| Metric | v0.14.1 median | Current median | Ratio | Status |
| --- | ---: | ---: | ---: | --- |
| Cold start (model load + decode + resize + inference) | 2156.3 ms | 2423.6 ms | 1.124 | **PASS** |
| Warm median (10 warm calls) | 279.1 ms | 274.25 ms | 0.983 | **PASS** |
| Warm maximum | 328.8 ms | 334.3 ms | 1.017 | **PASS** |
| Wide 1280×720 | 315.7 ms | 249.6 ms | 0.791 | **PASS** |
| Tall 300×500 | 290.4 ms | 242.2 ms | 0.834 | **PASS** |
| Peak memory (sum of per-process peak working sets in Edge tree) | 1051.3 MB | 1040.3 MB | 0.990 | **PASS** |
| 500 scans on current | — | 0 flips, 0 errors, heap -5.68 MB | — | **PASS** |

No speedup is claimed: current and baseline extension files are identical, so
differences are measurement noise. M4 was approved based on the reported tests.

---

## 9. NudeNet model licensing (component-specific addendum)

See `V015_NUDENET_LICENSING_ADDENDUM.md` for the full evidence and draft
clarification request. Key verified facts:

- Our model SHA-256 `c15d8273adad2d0a92f014cc69ab2d6c311a06777a55545f2c4eb46f51911f0f`
  (12,150,158 bytes) matches **exactly**:
  1. the GitHub release asset `320n.onnx` from `notAI-tech/NudeNet` tag
     `v3.4-weights` (downloaded through the GitHub release API);
  2. the upstream repository file `nudenet/320n.onnx` on branch `v3`;
  3. the bundled file `nudenet/320n.onnx` inside the PyPI `nudenet 3.4.2`
     wheel.
- The repository licence is **AGPL-3.0** (GitHub API and `LICENSE` file). The
  model's own ONNX metadata says `author: Ultralytics`,
  `version: 8.2.46`, and `license: AGPL-3.0 License
  (https://ultralytics.com/license)`. The NudeNet README says 320n is based on
  Ultralytics YOLOv8n. The wheel's `dist-info` contains AGPL-3.0 licence text,
  even though PyPI metadata and `setup.py` say MIT. The maintainer wrote in
  issue #177 (7 January 2026) that because YOLOv8 is used it has to be AGPL and
  that the PyPI MIT licence was from the older RetinaNet model.
- The PyPI MIT metadata does **not** reliably cover this exact model file. It
  conflicts with the wheel's own AGPL-3.0 licence files, the repository licence
  and the model metadata.
- Written clarification from the rights holder is **still missing**. Issues
  #198, #200 and #204 are open with no maintainer reply as of 16 December 2026.
  No direct written request was sent by this review; a draft is in the addendum.
- Redistribution of the model inside an advertising-supported extension is
  **UNRESOLVED / PROFESSIONAL REVIEW**. Do not publicly distribute a new package
  containing this model until the issue is resolved. The frozen v0.14.1 ZIP and
  model are unchanged.
- Current v0.14.1 ZIP has no `LICENSE` or `NOTICE.md` inside its 30 files. The
  addendum lists the licence texts, source notices and attribution that must
  travel with a future distribution.

---

## 10. Architecture and business planning reports (separate documents)

- **Zero-cost and licensing audit** (`V015_ZERO_COST_LICENSING_AUDIT.md`):
  current recurring cost 0 USD; no paid API or cloud dependency. NudeNet
  findings are updated to point to the addendum.
- **NudeNet licensing addendum** (`V015_NUDENET_LICENSING_ADDENDUM.md`): exact
  origin, release, hashes, licences, redistribution question, required notices,
  legal questions and draft clarification request.
- **Advertising architecture** (`V015_ADVERTISING_ARCHITECTURE.md`): contextual,
  clearly labelled ads only in the extension's own UI or product site; never on
  block/protection pages or third-party sites; no browsing data, URLs, images or
  AI results sent to ad providers; failure must not affect protection. Edge
  policy citations (1.5, 1.10.3, 1.10.5), privacy and legal checklist, provider
  criteria and illustrative revenue arithmetic with assumptions. No ad code or
  provider added.
- **Domain intelligence** (`V015_DOMAIN_INTELLIGENCE.md`): six layers, signed
  updates and rollback, explicit known/classified/unknown states, no
  unrestricted crawling and no browsing history collection. Documentation only.
- **Accountability and Protected Mode**
  (`V015_ACCOUNTABILITY_PROTECTED_MODE.md`): Accountability Center, offline
  one-time trusted-person approval (never a permanent password; remote approval
  needs a service), cooldowns as friction not security, delayed change requests
  with expiry and recovery, supported Edge policies, standard Windows user
  account, no secret anti-removal, unsupported-browser warning. Feasibility only.

---

## 11. Risks and unverified items

| Item | Status |
| --- | --- |
| AI precision and recall | **NOT MEASURED** (Track A has no positive class) |
| Track B governed dataset (200 positives / 400 negatives minimum) | **NOT IMPLEMENTED / NOT MEASURED** |
| FPR targets on a governed set (0.03 / 0.06 / 0.12) | **NOT MEASURED** on real photos |
| Track A harmless synthetic FPR point estimates vs approved targets | low 1.67% <= 3% **PASS**; medium 4.17% <= 6% **PASS**; high 5.00% <= 12% **PASS** |
| Track A upper 95% confidence bound vs approved target | low 5.87% > 3% above target; medium 9.38% > 6% above target; high 10.48% <= 12% meets target (informational only) |
| Preprocessing >1/255 fraction target (<= 1%) | **FAILED** in M3 (1.9805%, 182,525 / 9,216,000); mean 0.000640 and predictions 0/90 PASS |
| Chrome compatibility | **NOT TESTED** |
| Real social-feed blur | **NOT TESTED** |
| Real video playback | **NOT TESTED** |
| Store install and update | **NOT TESTED** |
| Screen reader and high contrast | **NOT TESTED** |
| Remote block list | **NOT TESTED** |
| Store policy review of new material | **NOT TESTED** |
| NudeNet 320n weight licence clarification | **PROFESSIONAL REVIEW / BLOCKED** for a new public package containing the model |
| Licence notices inside the distributed ZIP | **FINDING** (not present in v0.14.1; unchanged) |
| Advertising compliance | **PROPOSED**, not implemented, not reviewed |
| Performance comparison vs v0.14.1 | **VERIFIED** within 20% (identical code; noise only) |

Track A fixtures are drawings, not real photographs. Passing the point-estimate
targets on drawings does not prove the targets on real photos, and the upper
confidence bounds show that the sample is too small for a precise claim. Real
content numbers need the future governed Track B evaluation.

---

## 12. Frozen v0.14.1 confirmation

| Item | Value | Status |
| --- | --- | --- |
| Release commit | `5e5c23ccb21b6a347e3b052839e69afb1a566702` | unchanged |
| Annotated tag | `v0.14.1` → release commit | VERIFIED |
| `dist/pornguard-ai-0.14.1.zip` | 17,019,002 bytes, 30 files, SHA-256 `e259b0e5b26b832b42d34b7b2c8da024bf2914b54f9520ab1dc228c3dc04ed0d` | unchanged |
| `extension/models/nudenet-320n.onnx` | 12,150,158 bytes, SHA-256 `c15d8273adad2d0a92f014cc69ab2d6c311a06777a55545f2c4eb46f51911f0f` | unchanged |
| Older ZIPs 0.12.0 / 0.13.0 / 0.14.0 | sizes 17,014,656 / 17,016,738 / 17,017,190 bytes, original dates | untouched |
| Thresholds | low [0.45, 0.75], medium [0.30, 0.60], high [0.18, 0.45] | unchanged |
| Manifest version | 0.14.1 | unchanged |
| v0.15 release ZIP | none built | not approved |

---

## 13. Beginner notes: what changed, why and what remains unverified

| Change | Concept | Why it is needed | How it works | What tests verify | What remains unverified |
| --- | --- | --- | --- | --- | --- |
| M3 full group report | Aggregate breakdown | Shows which fixture groups cause the failed 1% target | Counts over-threshold entries per group and sums them; checks denominator 9,216,000 | `selfcheck.py`: 7 groups, sums match totals, denominator matches, rerun matches archive | Real photos and other browsers |
| M3 archived originals | Preservation | Keeps the original result visible and untuned | Original JSON/Markdown copied to `tools/eval/archive/` before regeneration | Archive presence and original 1.98% / FAIL values checked | Files outside Git backup |
| Track A approved target table | Correct acceptance rule | Earlier 0.02 gate was not the approved target | Checks point estimate <= 0.03 / 0.06 / 0.12 and stability; shows upper 95% bound separately as informational | `metrics_test.py` and `selfcheck.py` compare FPR, target, CI bound and status for each level | Real-world accuracy and governed-set FPR |
| NOT MEASURED guards | Honest metrics | Prevents fake positive-class numbers | Precision/recall/TP/FN/FNR stay `None`; selfcheck asserts this | Selfcheck checks all three sensitivities | A future governed labelled dataset |
| NudeNet addendum | Component licence evidence | Resolves AGPL vs MIT question with primary sources | Records exact hashes, release, wheel, metadata, contributor comment and legal questions | Hashes reproduced from upstream release, repo and PyPI wheel; source metadata read from model file | Written rights-holder confirmation and qualified legal advice |
| Corrected docs | Clear status | M5–M6 require clear classifications | Status table separates VERIFIED, FAILED, PARTIAL, NOT MEASURED, PROPOSED, BLOCKED | Read against JSON reports and selfcheck | Legal/compliance review of future plans |

---

## 14. Stopping point and open items

M7 is **NOT APPROVED**. No v0.15 ZIP was built; `manifest.json` stayed 0.14.1;
no model or threshold changed; no categories, features, Chrome/Windows/mobile
expansion, advertisements or Track B were added. The evaluation tooling stays
under `tools/eval/` and is separate from the shipped extension.

Open items for user review:

1. **M3**: accepted as PARTIAL / FAILED TARGET; Edge remains the only reference
   path. Decide later whether to change the sample/target in a separate approved
   change (do not hide or tune the failure).
2. **Track A**: point estimates meet approved targets on 120 harmless synthetic
   fixtures; upper confidence bounds at low/medium exceed targets because the
   sample is small. Decide whether to keep this as a synthetic-fixture result
   and wait for a governed real-photo set.
3. **Licensing**: decide on sending the draft clarification request to the
   NudeNet maintainer/rights holder and obtain qualified legal review before any
   public package containing the model is distributed.
4. **Track B**: not implemented; needs user-supplied governed data and approval.
5. **Notice files**: add `LICENSE` / third-party notices inside a future
   approved package or link them clearly; do not modify frozen v0.14.1.
