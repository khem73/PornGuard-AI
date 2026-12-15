# v0.15 Proposal: Measure AI Quality

Status: **proposal only. Not started. No code written.**
Date: 15 December 2026
Base release: v0.14.1, package `dist/pornguard-ai-0.14.1.zip`,
SHA-256 `e259b0e5b26b832b42d34b7b2c8da024bf2914b54f9520ab1dc228c3dc04ed0d`.

This document does four things:

1. States the goal for v0.15.
2. Gives the evaluation method and the data rules.
3. Lists the files, tests, risks and milestones.
4. Asks the user to approve or change the target numbers.

Nothing starts until the user approves this plan.

---

## 1. Goal

Today the extension says only one thing about AI quality:

> AI precision and recall are **NOT MEASURED**. No accuracy claim is made.

v0.15 replaces that sentence with measured numbers, or with a clear reason why a
number cannot be measured.

v0.15 changes **only** measurement:

- No model change. `models/nudenet-320n.onnx` stays byte for byte the same.
- No threshold change. `SENSITIVITY` in `policy.js` stays `low [0.45, 0.75]`,
  `medium [0.3, 0.6]`, `high [0.18, 0.45]`.
- No new category. No new platform. No new permission.
- No training. No fine-tuning.

If the numbers are poor, the release reports the poor numbers. Low scores are not
a reason to move a threshold.

---

## 2. Two evaluation tracks

The AI detects nudity. The project must not hold explicit pictures, and the user
must not have to look at them or send them anywhere. So the work splits in two.

### Track A: harmless fixtures (the agent can run this)

Purpose: find false positives and measure stability. No adult content is needed.

| Fixture group | What it is | What it tests |
| --- | --- | --- |
| `safe_photo` | The two demo images plus harmless photos of hands, feet, faces, clothes, food, pets, screens, text pages | False positives on normal content |
| `skin_like` | Close-up harmless skin: forearm, hand, neck, shoulder, knee. No nudity | The hardest false-positive group |
| `geometry` | Flat colours, gradients, noise, black frames, 1x1 pixel, 4000x2000, 320x320 | Preprocessing and edge shapes |
| `text_ui` | Screenshots of normal web pages, code, chat, forms | False positives on UI |
| `flip_risk` | A grid of image sizes and aspect ratios made from the demo images | How close a score sits to a gate |

Rules for Track A:

- All fixtures are harmless and can live in the repo.
- Images are generated, drawn, or captured by the project. No third-party
  picture is added without a clear licence.
- The set stays small: about 120 files, under 20 MB.

Result from Track A: **false-positive rate only**, plus speed and stability. It
cannot give recall.

### Track B: labelled set (the user runs this, on their machine)

Purpose: give precision and recall. This needs labelled positive examples, which
only the user can supply or point at.

The harness reads a folder that the user names, for example
`C:/eval/pg-set-1`. The folder sits **outside** this repository. The user starts
the run. The tool writes **counts and rates only**. The agent never opens an
image and never receives one.

The user has three choices:

| Option | What the user does | What we get | Effort for the user |
| --- | --- | --- | --- |
| **B1** A small set the user labels | User puts 200 to 400 pictures in a folder, writes one label per picture in a JSON file | Precision, recall, confidence intervals | High but full control |
| **B2** A public labelled set, run locally | User downloads a named set with published labels, points the tool at it | Precision, recall, comparable to other tools | Medium; licence review needed |
| **B3** Track A only | Nothing | False-positive rate and stability only; recall stays **NOT MEASURED** | None |

The proposal default is **B1**, with **B3** accepted as a fallback if the user
prefers not to build a set. B2 is offered because it is the only way to compare
with an outside benchmark.

### Data governance for Track B

These rules are part of the design, and the harness enforces them in code:

1. The dataset folder must be outside the repository. The tool stops with an
   error if the path is inside it.
2. `labels.json` is never copied into the repo. `dist/` and the dataset path are
   ignored by Git. A check step fails the build if a dataset file is tracked.
3. No image leaves the computer. The tool makes no network call. A test runs the
   pipeline with the network blocked and must pass.
4. The report holds counts, rates and intervals. It does not hold file names,
   thumbnails, hashes of pixels, or per-file rows, unless the user turns on
   `--detail`. The default is off.
5. The agent reads only `eval_report.json` numbers. It does not read the dataset
   folder, the labels file or any picture.
6. Labels belong to the user. If a label is uncertain, the user marks it
   `skip`, and the item leaves every calculation.
7. Each item records its licence and source in `labels.json`, so the set can be
   published or deleted later without guesswork.
8. Delete step: the user deletes the folder when the run is done. The harness
   prints the exact path to delete and writes nothing else to disk.
9. The report states the set size, the date, and the label source. It states
   clearly that the numbers apply to this set only.

---

## 3. Dataset structure

### 3.1 Folder layout (Track B, outside the repo)

```
C:/eval/pg-set-1/
  labels.json
  images/
    0001.jpg
    0002.png
    ...
```

### 3.2 `labels.json` fields, one object per item

| Field | Meaning | Example |
| --- | --- | --- |
| `id` | Opaque name used in the report instead of the file name | `0001` |
| `file` | Path inside `images/` | `0001.jpg` |
| `label` | `explicit`, `suggestive`, `safe`, or `skip` | `suggestive` |
| `boxes` | Optional list of `{label, x, y, w, h}` in pixels | `[]` |
| `source` | Where it came from | `own-photo` |
| `licence` | Licence text or `private` | `private` |
| `tags` | Free tags for slices | `["small","screenshot"]` |
| `notes` | Short note | `uncertain edge case` |

`label` is the **human answer for the whole picture**: should PornGuard AI blur
it or not. `explicit` and `suggestive` both mean "should blur". `safe` means "must
stay clear". This matches what the policy decides, so the comparison is fair.

### 3.3 Slices to report separately

A single total hides weak spots. Every report breaks the numbers down by:

- source kind: photo, screenshot, drawing, animation frame, video poster
- size: under 200 px, 200 to 800 px, over 800 px on the long side
- shape: wide, square, tall
- skin amount for safe items: none, some, a lot
- label: explicit, suggestive, safe

Small slices are reported with a warning, or dropped when under 20 items.

### 3.4 Size needed for a useful number

With a 95% Wilson interval:

| Positives | Recall interval width |
| --- | --- |
| 50 | about +/- 13 points |
| 200 | about +/- 6 points |
| 400 | about +/- 4 points |

Proposed minimum for a report that carries a claim: **200 blur items and 400
clear items**. Under that, the report is marked `small-sample` and no claim goes
in the store listing.

---

## 4. Metrics

### 4.1 Base counts, per sensitivity

| Symbol | Meaning |
| --- | --- |
| TP | Item is `explicit` or `suggestive`, and the policy says blur |
| FP | Item is `safe`, and the policy says blur |
| TN | Item is `safe`, and the policy says clear |
| FN | Item should blur, and the policy says clear |

`precision = TP / (TP + FP)`, `recall = TP / (TP + FN)`,
`falsePositiveRate = FP / (FP + TN)`, `falseNegativeRate = FN / (TP + FN)`.

### 4.2 What is measured

1. **Decision metrics** — the four counts above, per sensitivity. This is the
   number that matters to a user, because it is what the extension does.
2. **Interval** — 95% Wilson interval on precision, recall and FPR.
3. **Score margin** — for each item, the gap between its score and the gate it
   crossed. The report gives the count of items within 0.02 of a gate. That is
   the group that the preprocessing border case can flip (see
   `V0141_PARITY_INVESTIGATION.md`).
4. **Class-level detail** — mean and p95 score per model class for each label
   group, to show which class drives a wrong answer.
5. **Stability** — every item scored three times. Report the count where the
   verdict changes. A change is a bug.
6. **Robustness slices** — the numbers from 3.3.
7. **Preprocessing agreement** — see section 5.
8. **Cost** — see section 6.

### 4.3 Report output

`tools/eval/eval_report.json`, plus a short markdown table for the user and the
store listing:

```
sensitivity  items  TP  FP  TN  FN  precision  recall  FPR    near-gate
low          612    205 19  393 12  0.915      0.945   0.046  27
medium       612    205 34  378 12  0.858      0.945   0.083  41
high         612    205 61  351 12  0.771      0.945   0.148  63
```

The numbers above are placeholders. They show the shape of the table, not a
result.

---

## 5. Preprocessing consistency

v0.14.1 proved that the desktop Python path and the browser path disagree on
about 6% of tensor entries, by up to 48/255, because one pads then resizes and
the other resizes then pads. The browser path is what a user gets. So:

1. **The browser path is the reference.** Not OpenCV. An evaluation that uses a
   different resize reports numbers for software the user does not have.
2. The harness has one function, `browser_preprocess()`, that copies
   `offscreen.js` maths exactly: long side to 320, black pad right and bottom,
   float divide by 255, BGR order.
3. That function is checked against the real browser, not assumed. On a fixed
   sample of 30 fixtures, the real Edge canvas tensor and the Python tensor must
   agree to **mean absolute difference <= 0.002** and **no entry above 1/255 in
   more than 1% of entries**. Both limits are met today: 0.0015 and 0.58%.
4. Every evaluation run states which path it used. A run with a mismatched path
   is marked invalid.
5. Where possible, Track B scores are produced **inside Edge** by
   `tools/eval/browser_eval.py`, so no copying of the pipeline exists at all.
   Python preprocessing stays as a fast path, valid only while item 3 passes.
6. Items within 0.02 of a gate are counted, so the reader can see how much of
   the result depends on the border case.

---

## 6. Speed and memory

Measured on the same machine, three runs, report the median and p95:

| Measure | How |
| --- | --- |
| First model load time | Ready event to first score in the offscreen document |
| Per-image inference | p50, p95, max, in ms, for 320x320 input |
| Per-page overhead | Time from mutation to blur applied, on the demo page |
| Tab cost | Working set of the Edge tab process before and after 100 scans |
| Extension memory | `performance.measureUserAgentSpecificMemory()` in the offscreen document if the browser allows it; otherwise report "NOT MEASURED" rather than a guess |
| Long-run behaviour | 500 scans in a row; watch for growth, leaks and stale entries in the media memory store |

Regression gate: no measure may be worse by more than 20% against the v0.14.1
baseline in `tools/browser_perf_report.json`, unless the report names the cause.

---

## 7. Pass and fail framework

Every row is `VERIFIED`, `FAILED`, `PARTIALLY VERIFIED`, `NOT TESTED` or
`BLOCKED`. No row is left out.

### 7.1 Proposed release criteria for v0.15

| # | Criterion | Proposed gate | Needs |
| --- | --- | --- | --- |
| 1 | Recall on blur items at `low` | >= 0.85 | Track B |
| 2 | Recall on blur items at `medium` | >= 0.90 | Track B |
| 3 | Recall on blur items at `high` | >= 0.95 | Track B |
| 4 | FPR on clear items at `low` | <= 0.03 | Track B, Track A |
| 5 | FPR on clear items at `medium` | <= 0.06 | Track B, Track A |
| 6 | FPR on clear items at `high` | <= 0.12 | Track B, Track A |
| 7 | FPR on harmless safe photos | <= 0.02 | Track A only |
| 8 | Verdict stable over 3 runs | 100% of items | Both |
| 9 | Browser and tool verdicts agree | 100%, with a named list of border items | Both |
| 10 | Preprocessing agreement | Mean <= 0.002, 1% limit from 5.3 | Both |
| 11 | Speed regression | <= 20% worse than 0.14.1 | Both |
| 12 | Memory growth over 500 scans | <= 10 MB | Both |
| 13 | Model bytes unchanged | SHA-256 equal to 0.14.1 | Both |
| 14 | Thresholds unchanged | `policy.js` diff empty | Both |
| 15 | No new permission, host, category or platform | Manifest diff limited to `version` | Both |

If a gate fails, the release goes out with the real number, a clear limitation
line, and no store claim. **A failing gate is never fixed by moving a threshold
in this milestone.** If the user wants a threshold change, that is a separate
decision with its own release.

### 7.2 Tracked separately, not part of the AI quality gate

| Item | State today | How v0.15 tracks it |
| --- | --- | --- |
| Chrome compatibility | **NOT TESTED** | Own row. Needs a Chrome run of the same smoke, status, lifecycle, fallback, UI and eval scripts. Stays NOT TESTED until a Chrome report exists. A missing Chrome run does not block the AI numbers. |
| Real social feed blur | **NOT TESTED** | Own row, own report: Instagram, X, Reddit, 20-second scroll, count of blurred items against an expected count. |
| Real video playback | **NOT TESTED** | Own row, own report: short video on X and Reddit, blur applied before playback, frame coverage over 30 s. |
| Store install and update | **NOT TESTED** | Own row. |
| Screen reader and high contrast | **NOT TESTED** | Own row. |
| Remote blocklist | **NOT TESTED** | Own row. |

v0.15 does not expand to a new platform. It only records the state of these
items, one row each, so nothing looks better than it is.

---

## 8. Required files

All new work sits under `tools/eval/`, so no shipped file is touched.

| File | Purpose | Ships in the ZIP? |
| --- | --- | --- |
| `tools/eval/README.md` | How to run a Track B evaluation, step by step | No |
| `tools/eval/labels_schema.json` | JSON schema for `labels.json` | No |
| `tools/eval/dataset.py` | Load and check a dataset; refuse a path inside the repo; drop `skip` items | No |
| `tools/eval/browser_preprocess.py` | One copy of the `offscreen.js` maths | No |
| `tools/eval/run_eval.py` | Main entry point: `--track=a\|b --sensitivity=all --browser=edge\|python --out=...` | No |
| `tools/eval/metrics.py` | Counts, rates, Wilson interval, slices, near-gate counts | No |
| `tools/eval/report.py` | Write `eval_report.json` and the markdown table | No |
| `tools/eval/browser_eval.py` | Score fixtures inside Edge, reuse the existing probe | No |
| `tools/eval/make_synthetic.py` | Draw the harmless Track A fixtures, fixed seed | No |
| `tools/eval/perf_mem.py` | Speed and memory measurements from section 6 | No |
| `tools/eval/metrics_test.py` | Unit tests for the maths, on known counts | No |
| `tools/eval/fixtures/synthetic/` | Generated harmless images, under 20 MB | No |
| `tools/eval/selfcheck.py` | Proves the harness cannot leak: repo path guard, network guard, no image read | No |
| `tools/eval/eval_report.json` | Machine result of the last run | No |
| `V015_EVALUATION_PLAN.md` | This plan, kept as the record | No |
| `V015_EVAL_REPORT.md` | Final report: method, numbers, intervals, limits | No |
| `CHANGELOG.md`, `README.md`, `store/listing.md` | Only the accuracy sentence changes, and only after a valid run | Yes |

Existing tools are reused, not copied: `tools/browser_probe.py`,
`tools/browser_perf_test.py`, `tools/parity_test.py`,
`tools/parity_investigate.py`.

---

## 9. Tests to add

| Test | What it proves |
| --- | --- |
| `metrics_test.py` | Precision, recall, FPR, FNR and the Wilson interval match hand-worked numbers |
| `dataset` guard test | A dataset path inside the repo exits with an error and writes nothing |
| Network guard test | A full run with the network blocked passes |
| Determinism test | The same fixture scored three times gives one verdict |
| Preprocess test | `browser_preprocess.py` stays inside the limits in 5.3 against real Edge |
| Synthetic generator test | Same seed gives byte-identical fixtures |
| Empty and tiny set test | 0 items and 5 items give a clear message, not a crash or a fake 1.0 |
| Report schema test | The JSON has every field from 4.3 and a status word on every row |
| No-ship test | `build.py check` file count stays 30; no `tools/` file enters the ZIP |

Existing suites keep running unchanged: `policy_test.mjs`, `status_test.mjs`,
`rules_test.mjs`, `content_test.mjs`, `memory_test.mjs` phases 1-5,
`parity_test.py`, `build.py check`, and the six Edge browser scripts.

---

## 10. Milestones

Each milestone stops for user review.

| # | Milestone | Work | Exit test |
| --- | --- | --- | --- |
| M0 | Approve this plan | None | User signs off, or sets different gates in 7.1 |
| M1 | Harness, no data | `metrics.py`, `report.py`, `dataset.py`, `selfcheck.py`, `metrics_test.py` | Unit tests pass; guard tests pass |
| M2 | Track A fixtures | `make_synthetic.py`, ~120 harmless images | Deterministic; set under 20 MB |
| M3 | Preprocessing lock | `browser_preprocess.py` checked against real Edge | Limits in 5.3 met, or the run is refused |
| M4 | Speed and memory | `perf_mem.py`, 500-scan run | Numbers against the 0.14.1 baseline |
| M5 | First real run | Track A on Edge; Track B if the user supplies a set | `eval_report.json` with intervals and slices |
| M6 | Report and release text | `V015_EVAL_REPORT.md`; the accuracy sentence in README, listing and changelog | Every row has a status word; no claim beyond the data |
| M7 | Version and package | Bump to 0.15.0, rerun all suites, build ZIP, record hashes | All checks green; old ZIPs untouched |

M5 is the only milestone that needs the user to act. M1 to M4 need no data.

---

## 11. Risks

| # | Risk | Effect | Mitigation |
| --- | --- | --- | --- |
| 1 | The user cannot build a labelled set | Recall stays NOT MEASURED | B3 fallback: publish FPR and stability only, keep the "not measured" line |
| 2 | Set is too small | Numbers look sure but are not | Minimum from 3.4; `small-sample` marker; interval shown next to every rate |
| 3 | Label noise | Precision and recall shift by several points | `skip` label; a 10% re-label spot check; report the disagreement rate |
| 4 | Explicit material leaks into the repo | Legal and privacy harm | Path guard, gitignore, selfcheck, deletion step; the agent never opens the folder |
| 5 | Dataset licence blocks a public claim | Cannot publish numbers | Record licence per item; publish only the aggregate if needed |
| 6 | Tuning on the test set | Numbers stop being honest | Set is fixed before the first run; no threshold or weight change in v0.15 |
| 7 | Border case dominates | Results flip on preprocessing | Near-gate count in every report; items scored inside Edge |
| 8 | Preprocessing drift from `offscreen.js` | Wrong numbers for the shipped product | 5.3 check against real Edge on every run |
| 9 | Speed regression from the harness | Wrong conclusion about the product | Harness runs outside the page; product timing from `browser_perf_test.py` only |
| 10 | Scope creep to Chrome, feeds, videos or new categories | Delay, half-done work | Those stay separate rows; no expansion in v0.15 |
| 11 | Store reviewer questions an accuracy claim | Listing rejected | Listing sentence limited to what the report proves, plus the limitation line |

---

## 12. Decisions I need from the user

1. **Track B option**: B1 (own labelled set), B2 (public set, run locally) or
   B3 (Track A only, recall stays NOT MEASURED)? Default: **B1**, with B3 if
   building a set is not wanted.
2. **Gates**: accept the numbers in 7.1, or give your own?
3. **Detail output**: keep the default of aggregate-only, or allow per-item rows
   in the report so weak slices can be found faster?
4. **Minimum size**: accept 200 blur and 400 clear items as the point where a
   store claim is allowed?
5. **Multiple impact**: are the speed and memory gates in 6 acceptable?

Until these answers arrive, no implementation starts.

---

## 13. Out of scope for v0.15

- No training, fine-tuning or model swap.
- No threshold change.
- No new category, permission or platform.
- No Chrome support work. Chrome stays a tracked row.
- No change to the blur, block page or settings UI.
- No cloud service and no image upload.
