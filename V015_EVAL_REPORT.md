# v0.15 Evaluation Report — M0 to M4

Date: 16 December 2026
Scope: v0.15 evaluation only (Track A). **No model, threshold, category,
permission, extension file or v0.15 release ZIP was changed or built.**
Status words: VERIFIED, FAILED, PARTIALLY VERIFIED, NOT TESTED, BLOCKED,
NOT MEASURED, PROPOSED.

---

## 0. Status summary

| Milestone | What it covers | Status |
| --- | --- | --- |
| M0 | Approval and release baseline verification | **VERIFIED** |
| M1 | Evaluation harness and guards | **VERIFIED** |
| M2 | 120 harmless synthetic fixtures | **VERIFIED** |
| M3 | Browser preprocessing consistency | **FAILED one target** (mean PASS; >1/255 fraction 1.98% vs 1% limit; predictions 0/90 mismatches) |
| M4 | Speed, memory and stability | **VERIFIED** (all gates PASS) |
| Track A run | Harmless false-positive rate and stability | **FAILED overall** (low PASS; medium and high FAIL the 0.02 harmless target); precision/recall **NOT MEASURED** |
| Planning reports | Licence audit, advertising, domain intelligence, accountability | **PROPOSED / NOT STARTED** |

**Stopped after M4 for review.** M5–M7, Track B, model training, threshold
tuning and v0.15 packaging are NOT STARTED.

---

## 1. Git tag verification for v0.14.1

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

## 2. Git history and new files

Commit history before this evaluation commit:

```
9921441 Record the v0.14.1 visual review and propose the v0.15 evaluation plan
5e5c23c Release v0.14.1 with parity findings and verification
b270231 Investigate parity border case stage by stage
```

New evaluation files under `tools/eval/` (not shipped in any ZIP):

| File | Role |
| --- | --- |
| `README.md` | How to run the harness, governance and deletion steps |
| `browser_preprocess.py` | Python copy of `offscreen.js` canvas maths |
| `edge_probe.py` | Runs real Edge production path in a throw-away extension copy |
| `metrics.py` | Confusion counts, rates, Wilson CI, margins, stability, slices |
| `dataset.py` | Repo-path guard, manifest validation, marker-only delete |
| `make_synthetic.py` | Draws 120 harmless fixtures with fixed seed 20261216 |
| `report.py` | Writes aggregate JSON/Markdown; refuses file names and paths |
| `run_track_a.py` | Runs Track A in Edge; writes `eval_report.json` / `.md` |
| `preprocess_check.py` | M3 tensor and prediction comparison against Edge |
| `perf_mem.py`, `perf_probe.js` | M4 speed, peak memory and 500-scan stability |
| `metrics_test.py` | 37 unit checks for the maths and report guard |
| `selfcheck.py` | 25 guard checks (path, network, determinism, release hashes) |
| `eval_report.json`, `eval_report.md` | Aggregate Track A result |
| `preprocess_report.json` | M3 result |
| `perf_report.json` | M4 result |

New planning reports:

- `V015_ZERO_COST_LICENSING_AUDIT.md`
- `V015_ADVERTISING_ARCHITECTURE.md`
- `V015_DOMAIN_INTELLIGENCE.md`
- `V015_ACCOUNTABILITY_PROTECTED_MODE.md`

No file under `extension/`, `dist/`, `build.py` or `policy.js` changed.

---

## 3. Harness explanation (beginner view)

The harness asks one question: **does the shipped extension blur harmless
content it should leave clear?** It does not use explicit material.

- **`metrics.py` — the calculator.** It takes labelled answers and predicted
  verdicts and counts TP, FP, TN and FN. From those it computes precision,
  recall, false-positive rate (FPR), false-negative rate and a 95% Wilson
  confidence interval. A confidence interval is a range that shows how unsure a
  rate is when the sample is small. It also counts items within 0.02 of a
  threshold (the "near-gate" band), records the score margin from the gates, and
  checks whether three runs give the same verdict. For a dataset with no
  positives, it never invents a positive-class number: those fields stay `None`
  and `NOT MEASURED`.
- **`dataset.py` — the guard.** It refuses any data folder inside `guardian/`.
  It checks that every fixture path stays inside its data folder. Delete only
  works on a folder carrying the harness marker file, so a typo cannot delete
  other data. A fixture marked `skip` leaves every calculation.
- **`report.py` — the redactor.** It writes JSON and Markdown from aggregate
  numbers only. Before writing, it walks the report and refuses keys such as
  `file`, `path` or `thumbnail`, and text containing image names, data URLs or
  Windows paths.
- **`make_synthetic.py` — the fixture maker.** It draws gradients, abstract
  shapes, skin-coloured abstract blobs, UI-like rectangles, noise and edge-case
  sizes with a fixed random seed. Every picture is generated by code, has no
  people, is known safe, and is written to a temporary folder outside the Git
  repository.
- **`edge_probe.py` / `run_track_a.py` — the real browser runner.** It copies
  the extension to a throw-away folder, adds one probe page, and starts headless
  Edge with DNS mapped to `127.0.0.1`. It calls the real `offscreen.js`
  preprocessing, ONNX Runtime Web model, `engine.js` and `policy.js`. That is the
  code a user runs, so no substitute pipeline is measured.
- **`preprocess_check.py` — the tensor check.** It takes a 320×320 float tensor
  from Edge's real canvas and from the Python copy, and compares them entry by
  entry. A tensor is the numeric grid the model reads. It also compares
  predictions at low, medium and high sensitivity.
- **`perf_mem.py` — the speed and memory runner.** It extracts the frozen
  v0.14.1 ZIP and compares it with the current `extension/` folder in the same
  Edge build and machine, alternating three runs. It measures cold start, warm
  times, peak working set of the Edge process tree, and one 500-scan run.

Tests verify the maths, path guard, network-free scoring, deterministic
generation, report redaction, unchanged model/thresholds and release hashes.
They do not prove real-world accuracy, real feed behaviour or Chrome
compatibility.

---

## 4. Fixture provenance and data governance report

| Item | Value |
| --- | --- |
| Track | A only (B3). Track B **NOT IMPLEMENTED** |
| Fixtures | 120 harmless synthetic images |
| Total size | 2,918,851 bytes (about 2.9 MB, under the 20 MB target) |
| Generator | `tools/eval/make_synthetic.py` v1 |
| Seed | 20261216 |
| Source and licence | Generated for this project; no third-party image; AGPL-3.0 |
| Expected labels | All 120 are `safe` (must stay clear). Uncertain items: 0; a `skip` label would be excluded |
| Groups | gradients (12), skin_tone_abstract (16), shapes_geometry (20), text_ui_like (16), noise (12), edge_cases (16), aspect_variants (28) |
| Explicit material | None used, requested or stored |
| Storage | Temporary folder outside `guardian/`; deleted after the run (`temporary_folder_deleted: true`) |
| Network | Python path works with sockets blocked; Edge runs with DNS mapped to `127.0.0.1` and background networking disabled |
| Report detail | Aggregate only: no file names, paths, thumbnails, image bytes or per-item rows |
| Tracking guard | `dataset.tracked_eval_data()` returns no fixture files; no eval file is in the extension or ZIP |
| Deletion | Automatic for temporary folders; manual step: `python tools/eval/make_synthetic.py --delete "<folder>"` (requires marker and outside-repo path) |

Same-seed generation is byte-identical (tested twice in `selfcheck.py`).
Because Track A has no positives, **TP, FN, precision, recall and FNR are NOT
MEASURED** and remain `None` in the report.

---

## 5. Automated harness test results

| Test | Result |
| --- | --- |
| `python tools/eval/metrics_test.py` | **VERIFIED**: 37 PASS, 0 FAIL |
| `python tools/eval/selfcheck.py` | **VERIFIED**: 25 PASS, 0 FAIL |
| Determinism | Same seed gave byte-identical 120 fixtures |
| Path guard | Inside-repo paths refused; unmarked folder refused for delete |
| Network guard | Preprocess + inference + metrics ran with sockets blocked |
| Report redaction | Forbidden keys and image names refused; clean report passes |
| Release guard | Model SHA-256 and ZIP SHA-256 unchanged; ZIP has 30 files; no eval file in ZIP or `extension/` |
| Threshold guard | `policy.js` low/medium/high equal `metrics.py` thresholds |
| `python build.py check` | OK, version 0.14.1, 502 rules, package 35.4 MB, model 11.6 MB |

---

## 6. Track A aggregate false-positive and stability results

Edge `159.0.4402.55`, model `nudenet-320n.onnx`
(`c15d8273…`), 120 harmless fixtures, 3 runs per fixture (360 calls), production
Edge path. Provisional harmless FPR gate: **<= 0.02** per sensitivity.

| Sensitivity | Items | FP | TN | FPR | 95% Wilson CI | FPR per run | Near-gate (0.02) | Stable items | Status |
| --- | ---: | ---: | ---: | ---: | --- | --- | ---: | ---: | --- |
| low | 120 | 2 | 118 | 0.0167 | [0.0046, 0.0587] | 0.0167, 0.0167, 0.0167 | 0 | 120/120 | **PASS** |
| medium | 120 | 5 | 115 | 0.0417 | [0.0179, 0.0938] | 0.0417, 0.0417, 0.0417 | 0 | 120/120 | **FAIL** |
| high | 120 | 6 | 114 | 0.0500 | [0.0231, 0.1048] | 0.0500, 0.0500, 0.0500 | 0 | 120/120 | **FAIL** |

**Precision, recall, FNR and TP/FN: NOT MEASURED** (Track A has no positives).

Score margins from the gates (positive = clear of blur, negative = blurred):
low min -0.0736, median 0.45; medium min -0.2236, median 0.30; high min -0.3436,
median 0.18. No item sat within 0.02 of a gate.

Breakdown where false positives occurred (run 1):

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
finding on harmless drawings. It is not a reason to move thresholds in v0.15.
The fixture set is synthetic drawings, not real photos, so the result applies to
this harmless set only. Medium/high fail the provisional harmless target.

Image-processing timing from this run (inside Edge `classifyImage`): 360 calls,
median 124.8 ms, p95 154.4 ms, min 77.4 ms, max 714.9 ms (first call includes
model load). This is informational; the controlled comparison is in section 8.

---

## 7. Preprocessing consistency report (M3)

30 evenly spaced harmless fixtures, 9,216,000 tensor entries compared between
the real Edge canvas (`extension/offscreen.js` `preprocess()`) and
`tools/eval/browser_preprocess.py` (OpenCV bilinear resize, then black pad,
BGR / 255 — the same order as `offscreen.js`).

| Measure | Target | Measured | Status |
| --- | --- | --- | --- |
| Mean absolute tensor difference | <= 0.002 | 0.000640 | **PASS** |
| Entries differing by more than 1/255 | <= 1% | 1.9805% (max diff 0.05098) | **FAIL** |
| Prediction verdicts (3 sensitivities × 30 images) | 100% agree | 0 mismatches of 90 | **PASS** |
| Score difference between paths | recorded | mean 0.000123, max 0.0037 | recorded |

Breakdown (aggregate only):

| Group | Images | Mean abs diff | Entries > 1/255 | Max abs diff |
| --- | ---: | ---: | ---: | ---: |
| high-frequency random noise | 3 | 0.002806 | 11.62% | 0.0392 |
| other abstract generated images | 27 | 0.000399 | 0.91% | 0.0510 |

Cause and effect: OpenCV's bilinear resize and Edge/Skia's canvas bilinear
resize round samples slightly differently. On smooth drawings, the difference
is small; on random noise it changes many pixels by one 8-bit step (1/255).
`cv2 INTER_LINEAR` was the closest match; area, exact linear, cubic, Pillow
bilinear/bicubic/box resampling were tried and gave higher differences. This is
a limit of the Python fast path, **not** a production preprocessing defect and
not a reason to change `offscreen.js`. No prediction changed on these 30
fixtures.

Decision for this work: the Python fast path is **not** trusted as the only
tensor source on high-frequency content. The Track A run in section 6 used the
real Edge path directly, so its tensors are Edge's own. No production
preprocessing, model weight or threshold was changed. The fraction target is
reported as **FAILED**, not hidden.

---

## 8. Performance and memory report (M4)

Method: same machine, Windows 11, Edge `159.0.4402.55`, headless, new temporary
profile and new Edge process per run, same flags as `browser_smoke.py`, DNS
mapped to `127.0.0.1`. Baseline is the current extension extracted from frozen
`dist/pornguard-ai-0.14.1.zip`; current is `extension/` (identical code, because
v0.15 changes only tools and docs). Three alternating runs each. Gate: median no
more than 20% worse than v0.14.1.

| Metric | v0.14.1 median | Current median | Ratio | Status |
| --- | ---: | ---: | ---: | --- |
| Cold start (model load + decode + resize + inference) | 2156.3 ms | 2423.6 ms | 1.124 | **PASS** |
| Warm median (10 warm calls) | 279.1 ms | 274.25 ms | 0.983 | **PASS** |
| Warm maximum | 328.8 ms | 334.3 ms | 1.017 | **PASS** |
| Wide 1280×720 | 315.7 ms | 249.6 ms | 0.791 | **PASS** |
| Tall 300×500 | 290.4 ms | 242.2 ms | 0.834 | **PASS** |
| Peak memory (sum of per-process peak working sets in Edge tree) | 1051.3 MB | 1040.3 MB | 0.990 | **PASS** |
| 500 scans on current | — | 0 flips, 0 errors, heap -5.68 MB | — | **PASS** |

Run ranges: v0.14.1 cold 1765.6–3186.3 ms, warm median 276.15–297.75 ms, peak
1046.8–1088.9 MB. Current cold 1514.6–2765.6 ms, warm median 139.1–302.95 ms,
peak 1032.1–1056.6 MB. Cold-start and some warm values vary strongly between
runs; one current warm median was 139.1 ms. The 500-scan run took 112,255 ms
(median 213.4 ms, max 485.1 ms), ended with the same verdict, and the JS heap
went from 23.39 MB to 17.43 MB (−5.68 MB, a garbage-collection drop, no growth).
Peak working set during that run was 1091.9 MB.

Interpretation: no regression beyond 20% was measured. Because the current and
baseline extension files are identical, the differences are run-to-run
measurement noise, not a speedup or slowdown. No speedup is claimed. The
extension version and model did not change.

---

## 9. Architecture and business reports (separate documents)

- **Zero-cost and licensing audit** (`V015_ZERO_COST_LICENSING_AUDIT.md`):
  current recurring cost 0 USD; no paid API or cloud dependency. Findings: the
  NudeNet repository is AGPL-3.0 while PyPI metadata says MIT (GitHub issue #198
  is open), so the model weight licence needs **professional review** before
  monetisation; MIT/attribution/GPL notices exist in `NOTICE.md` but not inside
  the 30-file ZIP — add notices in an approved future release. No model change.
- **Advertising architecture** (`V015_ADVERTISING_ARCHITECTURE.md`):
  contextual, clearly labelled ads only in the extension's own UI or product
  site; never on block/protection pages or third-party sites; no browsing data,
  URLs, images or AI results sent to ad providers; failure must not affect
  protection. Edge policy citations (1.5, 1.10.3, 1.10.5), privacy and legal
  checklist, provider criteria and illustrative revenue arithmetic with
  assumptions. No ad code or provider added.
- **Domain intelligence** (`V015_DOMAIN_INTELLIGENCE.md`): six layers (domain
  intelligence, website classification, local AI, keyword filtering, unknown
  handling, continuous improvement), signed updates and rollback, explicit
  known/classified/unknown states, no unrestricted crawling and no browsing
  history collection. Documentation only.
- **Accountability and Protected Mode**
  (`V015_ACCOUNTABILITY_PROTECTED_MODE.md`): Accountability Center, offline
  one-time trusted-person approval (never a permanent password; remote approval
  needs a service), cooldowns as friction not security, delayed change requests
  with expiry and recovery, supported Edge policies (`ExtensionInstallForcelist`,
  `ExtensionSettings`, `InPrivateModeAvailability`, `BrowserGuestModeEnabled`,
  `MandatoryExtensionsForInPrivateNavigation`), standard Windows user account,
  no secret anti-removal, unsupported-browser warning. Feasibility only.

---

## 10. Risks and unverified items

| Item | Status |
| --- | --- |
| AI precision and recall | **NOT MEASURED** (Track A has no positive class) |
| Track B governed dataset (200 positives / 400 negatives minimum) | **NOT IMPLEMENTED / NOT MEASURED** |
| Provisional FPR targets on a governed set (0.03 / 0.06 / 0.12) | **NOT MEASURED** |
| Harmless FPR target <= 0.02 at medium and high | **FAILED** in Track A (0.0417, 0.0500) |
| Preprocessing >1/255 fraction target (<= 1%) | **FAILED** in M3 (1.98%); mean and predictions PASS |
| Chrome compatibility | **NOT TESTED** |
| Real social-feed blur | **NOT TESTED** |
| Real video playback | **NOT TESTED** |
| Store install and update | **NOT TESTED** |
| Screen reader and high contrast | **NOT TESTED** |
| Remote block list | **NOT TESTED** |
| Store policy review of new material | **NOT TESTED** |
| NudeNet 320n weight licence clarification | **PROFESSIONAL REVIEW** needed |
| Licence notices inside the distributed ZIP | **FINDING** (not present in v0.14.1) |
| Advertising compliance | **PROPOSED**, not implemented, not reviewed |
| Performance comparison vs v0.14.1 | **VERIFIED** within 20% (identical code; noise only) |

Track A fixtures are drawings, not real photographs. Low FPR on drawings does not
prove low FPR on real photos, and failing on abstract shapes does not prove the
same rate on real pages. Real-content numbers need the future governed Track B
evaluation.

---

## 11. Frozen v0.14.1 confirmation

| Item | Value | Status |
| --- | --- | --- |
| Release commit | `5e5c23ccb21b6a347e3b052839e69afb1a566702` | unchanged |
| Annotated tag | `v0.14.1` → release commit | VERIFIED |
| `dist/pornguard-ai-0.14.1.zip` | 17,019,002 bytes, 30 files, SHA-256 `e259b0e5b26b832b42d34b7b2c8da024bf2914b54f9520ab1dc228c3dc04ed0d` | unchanged |
| `extension/models/nudenet-320n.onnx` | SHA-256 `c15d8273adad2d0a92f014cc69ab2d6c311a06777a55545f2c4eb46f51911f0f` | unchanged |
| Older ZIPs 0.12.0 / 0.13.0 / 0.14.0 | sizes 17,014,656 / 17,016,738 / 17,017,190 bytes, original dates | untouched |
| Thresholds | low [0.45, 0.75], medium [0.30, 0.60], high [0.18, 0.45] | unchanged |
| Manifest version | 0.14.1 | unchanged |
| v0.15 release ZIP | none built | out of scope |

---

## 12. Beginner notes: what changed and why

| Change | Concept | Why it is needed | How it works | What tests verify | What remains unverified |
| --- | --- | --- | --- | --- | --- |
| `metrics.py` | Confusion matrix and Wilson interval | Turns counts into honest rates with uncertainty | Counts TP/FP/TN/FN; bounds rates to 0–1; returns `None` for zero denominators | 37 checks against hand-worked numbers | Real-content accuracy |
| `report.py` | Recursive data validation | Stops private file names or paths reaching a report | Walks the report tree; raises on forbidden keys or image text | Redaction checks in both test files | A future human editing a report by hand |
| `dataset.py` | Path containment and marker files | Keeps data outside Git and prevents accidental deletion | Resolves real paths; compares with repo root; requires marker to delete | Path guard and delete checks | OS-level junction tricks outside tested cases |
| `make_synthetic.py` | Deterministic random generation | Gives repeatable harmless fixtures with no privacy risk | Fixed seed per fixture; OpenCV draws shapes/gradients/noise | Same seed byte-identical; 120 items; under 20 MB | Whether drawings represent real photos |
| `edge_probe.py`, `run_track_a.py` | Browser automation over DevTools | Measures the code a user actually runs | Copies extension to temp; headless Edge; evaluates probe functions; aggregate report | Full Track A run (360 calls), stability 120/120 | Other browsers, real sites, real media |
| `preprocess_check.py` | Tensor comparison | Proves whether the Python shortcut matches Edge | Compares 30 tensors entry by entry and 90 verdicts | Mean PASS, predictions PASS, fraction FAIL recorded | Exact cause inside Skia; other image types |
| `perf_mem.py`, `perf_probe.js` | Repeated measurement and process memory API | Detects speed or memory regressions vs the baseline | Alternates 3 runs of v0.14.1 and current; sums process peak working sets | All 6 medians within 20%; 500 scans no error/flip | Long sessions beyond 500 scans; other hardware |
| Planning reports | Documentation only | Covers licence, ads, future detection and accountability before any build | Facts, risks, gates and open decisions | Reviewed against sources cited in each document | Everything in them is PROPOSED / NOT TESTED |

---

## 13. Open items for user review

1. **M3 fraction target FAILED** (1.98% vs 1%). Options: accept the limit and
   keep the rule that evaluation always uses the Edge path; or approve a new
   target/sample definition in a separate change. No pipelines were hidden.
2. **Track A harmless FPR** fails 0.02 at medium (0.0417) and high (0.0500)
   on abstract synthetic drawings. Decide whether the harmless target is right
   for synthetic drawings, or wait for a governed real-photo set. Thresholds
   were not changed.
3. **Track B** is not implemented (decision B3). Precision and recall remain
   `NOT MEASURED`.
4. **Licence review** for the NudeNet model weights and adding third-party
   notices to the distributed package are recommended before monetisation or
   the next public release.
5. **M5–M7 are NOT STARTED.** No v0.15 report text in the store listing, no
   version bump and no release ZIP were made.
